"""Draws the game's world in 3D. The graphics card looks up the game's own tiles and
colours directly, so palette tricks (neon signs!) keep working and nothing is copied out."""
import concurrent.futures
import ctypes, functools, math, os
import numpy as np
os.environ.setdefault("PYOPENGL_ERROR_CHECKING", "0")
from OpenGL.GL import *
import city
import debug
import faces, places, scenes
import props
import font
import levels
import guide
import lobby, random
import screens
import light
import solid

ZS = 2.0          # how much one step "up the street" is stretched into depth
EYE = 57.0        # eye height in game pixels
SLICES = 7        # thickness of the fighters' pop-out

COMMON = """#version 130
uniform usampler2D u_tiles; uniform sampler2D u_pal;
vec4 tile(uint n, ivec2 p, int bank) {
    if ((n & 0x800u) != 0u) p.x = 7 - p.x;
    if ((n & 0x1000u) != 0u) p.y = 7 - p.y;
    int t = int(n & 0x7FFu) + (bank > 0 && (n & 0x8000u) != 0u ? 2048 : 0);
    uint c = texelFetch(u_tiles, ivec2((t & 63) * 8 + p.x, (t >> 6) * 8 + p.y), 0).r;
    if (c == 0u) return vec4(0.);
    return vec4(texelFetch(u_pal, ivec2(int(c) + 16 * int((n >> 13) & 3u), 0), 0).rgb, 1.);
}
uniform float u_linear;
uniform vec3 u_lo, u_hi;                    // the piece of world shown on the tabletop
bool outside(vec3 p) { return u_hi.x > u_lo.x && (any(lessThan(p, u_lo)) || any(greaterThan(p, u_hi))); }
vec3 finish(vec3 c) { return u_linear > .5 ? pow(c, vec3(2.2)) : c; }
"""
# smooth sampling: average the art over the area one screen pixel covers
AREA = """
vec4 area(vec2 uv) {
    vec2 dx = dFdx(uv), dy = dFdy(uv);
    int nx = int(clamp(ceil(length(dx) * 1.5), 2., 5.)), ny = int(clamp(ceil(length(dy) * 1.5), 2., 5.));
    vec4 sum = vec4(0.);
    for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++)
        sum += pick(uv + dx * ((float(i) + .5) / float(nx) - .5) + dy * ((float(j) + .5) / float(ny) - .5));
    sum /= float(nx * ny);
    return vec4(sum.rgb / max(sum.a, .001), sum.a);
}
"""
LIGHT = """
uniform sampler3D u_light, u_way; uniform vec3 u_llo, u_lstep, u_amb; uniform float u_gi, u_gain;
vec3 lamps(vec3 p, vec3 n) {                 // ray-traced light stored through the level
    if (u_gi < .5) return vec3(1.);
    vec3 q = ((p + n * 9. - u_llo) / u_lstep + .5) / vec3(textureSize(u_light, 0));
    vec3 l = texture(u_light, q).rgb * u_gain, w = texture(u_way, q).xyz;
    float d = dot(n, w);
    l *= .45 + .75 * max(d, 0.) + .15 * d;
    l = u_amb * (.85 + .3 * n.y) + l;
    return l / (1. + max(0., max(l.r, max(l.g, l.b)) - 1.) * .55);     // gentle shoulder, no burn-out
}
vec3 facing(vec3 rel) { vec3 n = normalize(cross(dFdx(rel), dFdy(rel))); return dot(n, rel) > 0. ? -n : n; }
"""
GRIT = """
uniform float u_grit;                        // dirt, stains and wear, worked out from where things are
float chance(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float cloud(vec2 p) {
    vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(chance(i), chance(i + vec2(1., 0.)), f.x), mix(chance(i + vec2(0., 1.)), chance(i + vec2(1.)), f.x), f.y);
}
float puddle(vec3 p) { return smoothstep(.60, .68, cloud(floor(p.xz) / vec2(58., 31.)) * .75 + cloud(floor(p.xz) / 13.) * .25); }
float worn(vec3 p, vec3 n, float away) {
    if (u_grit < .5) return 1.;
    float near = 1. - smoothstep(160., 520., away);
    if (abs(n.y) > .5) {
        vec2 q = floor(p.xz);
        float stain = smoothstep(.45, .78, cloud(q / 41.) * .6 + cloud(q / 11.) * .4), gum = step(.965, chance(floor(q / 3.)));
        return (1. - .42 * stain) * (1. - near * (.30 * gum + .22 * chance(q)));
    }
    vec2 q = floor(vec2(p.x + p.z, p.y));
    float runs = smoothstep(.5, .85, cloud(vec2(q.x / 4., q.y / 70.))), soot = smoothstep(.42, .8, cloud(q / 27.) * .65 + cloud(q / 8.) * .35);
    float foot = (1. - smoothstep(0., 30. + 14. * cloud(vec2(q.x / 9., 3.)), p.y)) * step(-6., p.y);
    return (1. - .34 * runs) * (1. - .34 * soot) * (1. - .42 * foot) * (1. - near * .14 * chance(q));
}
"""
WORLD_V = """#version 130
in vec3 a_pos; in vec3 a_uv; uniform mat4 u_mvp, u_model; uniform vec3 u_eye;
out vec2 uv; out float shade; out vec3 rel;
void main() { vec4 p = u_model * vec4(a_pos, 1.); gl_Position = u_mvp * p; uv = a_uv.xy; shade = a_uv.z; rel = p.xyz - u_eye; }
"""
WORLD_F = COMMON + """
uniform usampler2D u_map; uniform vec4 u_wrap; uniform vec3 u_fog, u_back; uniform vec2 u_range; uniform float u_cut, u_gleam;
uniform vec3 u_eye; in vec2 uv; in float shade; in vec3 rel; out vec4 frag;
vec4 pick(vec2 p) {
    if (u_wrap.z > 0.) p = u_wrap.xy + mod(p, u_wrap.zw);
    ivec2 i = ivec2(floor(p)), s = textureSize(u_map, 0) * 8;
    if (i.x < 0 || i.y < 0 || i.x >= s.x || i.y >= s.y) return vec4(0.);
    uint n = texelFetch(u_map, i >> 3, 0).r;
    if (n == 0xFFFFu) return vec4(0.);
    return tile(n, i & 7, 1);
}""" + AREA + LIGHT + GRIT + """
uniform vec3 u_tone;                         // the street's own colour, put right after warm lamp light
uniform float u_gloss;                       // wet ground: how much of the mirror image shows through
void main() {
    if (outside(rel + u_eye)) discard;
    vec4 c = area(uv);
    vec3 n = facing(rel);
    if (u_cut > 0.) { if (c.a < u_cut || u_cut > .45 && dot(c.rgb + pick(uv + vec2(7., 0.)).rgb + pick(uv - vec2(7., 0.)).rgb, vec3(1.)) < .1) discard; }
    else c = vec4(mix(u_back, c.rgb, c.a), 1.);
    float f = smoothstep(u_range.x, u_range.y, length(rel));
    vec3 rgb = shade > 1.5 ? c.rgb * 1.12 * u_gleam : c.rgb * shade * lamps(rel + u_eye, n) * worn(rel + u_eye, n, length(rel));
    rgb *= 1. + u_tone;
    if (u_gloss > 0.) {
        float wet = max(c.r, max(c.g, c.b)), side = 1. - abs(normalize(rel).y);
        c.a = 1. - u_gloss * (.45 + .55 * smoothstep(.1, .7, wet)) * (.40 + .60 * side * side) * (1. - f);
        float pool = u_grit * puddle(rel + u_eye); rgb *= 1. - .55 * pool; c.a = mix(c.a, .22 + .5 * f, pool * (.35 + .65 * side));
    }
    frag = vec4(finish(mix(rgb, u_fog, shade > 1.5 ? f * .6 : f)), c.a);
}"""
SPRITE_V = """#version 130
in vec3 a_pos; in vec3 a_prev; in vec3 a_off; in vec2 a_px; in vec4 a_info;
uniform mat4 u_mvp; uniform vec3 u_eye; uniform float u_t;
out vec2 px; out float shade; out vec3 rel; flat out vec4 info; flat out float fade;
void main() {
    vec3 at = mix(a_prev, a_pos, u_t);
    vec2 d = normalize(u_eye.xz - at.xz + vec2(0., .001));      // turn to face you
    vec3 p = at + vec3(d.y, 0., -d.x) * a_off.x + vec3(0., a_off.y, 0.) + vec3(d.x, 0., d.y) * a_off.z;
    gl_Position = u_mvp * vec4(p, 1.); rel = p - u_eye;
    px = a_px; info = a_info; shade = a_off.z > -.01 ? 1. : .55; fade = a_info.w;
}"""
SPRITE_F = COMMON + """
uniform vec3 u_fog, u_eye; uniform vec2 u_range;
in vec2 px; in float shade; in vec3 rel; flat in vec4 info; flat in float fade; out vec4 frag;
vec4 pick(vec2 p) {
    ivec2 s = ivec2(int(info.y) * 8, int(info.z) * 8), i = clamp(ivec2(floor(p)), ivec2(0), s - 1);
    uint attr = uint(info.x);
    uint n = (attr & 0x6000u) | ((attr + uint((i.x >> 3) * int(info.z) + (i.y >> 3))) & 0x7FFu);
    return tile(n, i & 7, 0);
}""" + AREA + """
void main() {
    if (outside(rel + u_eye)) discard;
    vec4 c = area(px);
    c.a *= fade;
    if (c.a < .3) discard;
    float f = smoothstep(u_range.x, u_range.y, length(rel));
    frag = vec4(finish(mix(c.rgb * shade, u_fog, f)), c.a);
}"""
FIG_V = """#version 130
in vec3 a_pos; in vec3 a_prev; in vec3 a_off; in vec2 a_px; in vec3 a_nrm; in vec4 a_info; in float a_fade;
uniform mat4 u_mvp; uniform vec3 u_eye; uniform float u_t;
out vec2 px; out vec3 rel, nrm; flat out vec4 info; flat out float fade; flat out vec3 side, ahead;
void main() {
    vec3 at = mix(a_prev, a_pos, u_t), p;
    vec2 d = normalize(u_eye.xz - at.xz + vec2(0., .001));
    side = vec3(d.y, 0., -d.x); ahead = vec3(d.x, 0., d.y);
    if (a_info.z < .5) p = at + side * a_off.x + vec3(0., a_off.y, 0.) + ahead * a_off.z;   // fighters turn to face you
    else p = at + a_off;                                                                    // things stay put
    gl_Position = u_mvp * vec4(p, 1.); rel = p - u_eye; px = a_px; nrm = a_nrm; info = a_info; fade = a_fade;
}"""
FIG_F = """#version 130
uniform usampler2D u_fig, u_fine; uniform vec2 u_size; uniform sampler2D u_pal; uniform float u_linear; uniform vec3 u_fog, u_eye, u_lo, u_hi; uniform vec2 u_range;
in vec2 px; in vec3 rel, nrm; flat in vec4 info; flat in float fade; flat in vec3 side, ahead; out vec4 frag;
float bulge(vec2 p) { return float(texelFetch(u_fig, ivec2(info.xy) + clamp(ivec2(floor(p)), ivec2(0), ivec2(159, 127)), 0).g) / 255.; }
vec4 pick(vec2 p) {
    if (p.x < 0. || p.y < 0.) return vec4(0.);
    if (info.z < .5) {                       // fighters: from the finer picture
        if (p.x >= u_size.x || p.y >= u_size.y) return vec4(0.);
        uint c = texelFetch(u_fine, (ivec2(info.xy) * 4) + ivec2(floor(p * 4.)), 0).r;
        return c == 0u ? vec4(0.) : vec4(texelFetch(u_pal, ivec2(int(c), 0), 0).rgb, 1.);
    }
    uvec4 t = texelFetch(u_fig, ivec2(info.xy) + min(ivec2(floor(p)), ivec2(159, 127)), 0);
    if (t.r == 0u || float(t.g) / 255. < info.w) return vec4(0.);
    return vec4(texelFetch(u_pal, ivec2(int(t.r), 0), 0).rgb, 1.);
}""" + AREA + LIGHT + """
void main() {
    vec3 p = rel + u_eye;
    if (u_hi.x > u_lo.x && (any(lessThan(p, u_lo)) || any(greaterThan(p, u_hi)))) discard;
    vec4 c = area(px); c.a *= fade;
    if (c.a < .3) discard;
    vec3 n = nrm;
    vec3 l;
    if (info.z < .5) {                       // muscles, folds and faces catch the light; the art keeps its own shading
        float gx = bulge(px + vec2(1., 0.)) - bulge(px - vec2(1., 0.)), gy = bulge(px + vec2(0., 1.)) - bulge(px - vec2(0., 1.));
        n = normalize(ahead - side * gx * 2.8 + vec3(0., gy * 2.8, 0.));
        vec4 e = pick(px + vec2(.4, 0.)), w = pick(px - vec2(.4, 0.)), s = pick(px + vec2(0., .4)), t = pick(px - vec2(0., .4));
        vec3 around = (mix(c.rgb, e.rgb, e.a) + mix(c.rgb, w.rgb, w.a) + mix(c.rgb, s.rgb, s.a) + mix(c.rgb, t.rgb, t.a)) * .25;
        c.rgb = clamp(c.rgb + (c.rgb - around) * .65, 0., 1.);                       // lines and folds a little crisper
        float solid_ = min(min(pick(px + vec2(.75, 0.)).a, pick(px - vec2(.75, 0.)).a), min(pick(px + vec2(0., .75)).a, pick(px - vec2(0., .75)).a));
        c.rgb *= .76 + .24 * solid_;                                                 // and a soft edge round the shape, so it stands out
        float here = bulge(px), round_ = (bulge(px + vec2(3., 0.)) + bulge(px - vec2(3., 0.)) + bulge(px + vec2(0., 3.)) + bulge(px - vec2(0., 3.))) * .25;
        c.rgb *= clamp(1. + (here - round_) * 1.1, .84, 1.12);                       // hollows in shade, swells catching light
        float rim = (1. - pick(px + vec2(1.6, -1.2)).a) * solid_;
        c.rgb = min(c.rgb * (1. + .22 * rim), vec3(1.));                             // a thin light along the upper edge
        l = lamps(p, n); l = mix(l, vec3(dot(l, vec3(.3, .5, .2))), .78);        // coloured light, but skin stays skin
        float most = max(l.r, max(l.g, l.b)); if (most > 1.0 && u_floor < 1.) l *= (1.0 + .10 * (1. - exp(-(most - 1.) * 2.))) / most;     // never washed out: the artists' own whites stay the brightest
        l = max(l, vec3(u_floor)) * (.87 + .46 * clamp(-gx * .7 + gy * 1.1, -.6, .8));
        vec2 q = floor(px * 4.); float grain = fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453), seen = length(fwidth(px)) * 4.;
        c.rgb *= 1. + (grain - .5) * .10 * (1. - smoothstep(.7, 1.6, seen));       // cloth and skin up close
        c.rgb = clamp(mix(vec3(dot(c.rgb, vec3(.33))), c.rgb, 1.02), 0., 1.);
    } else l = max(lamps(p, n), vec3(u_floor));
    float f = smoothstep(u_range.x, u_range.y, length(rel));
    vec3 rgb = mix(c.rgb * l, u_fog, f * min(1., 2. - u_floor));
    frag = vec4(u_linear > .5 ? pow(rgb, vec3(2.2)) : rgb, c.a);
}"""
FIG_F = FIG_F.replace("u_linear;", "u_linear, u_floor;", 1)
# Fighters: one smooth, closed skin pulled over the picture's own bulges, front and back.
BODY_V = """#version 130
in vec3 a_grid;                              // picture x, y; which side
uniform usampler2D u_fig; uniform mat4 u_mvp; uniform vec3 u_eye, u_at, u_off; uniform vec4 u_cell; uniform vec2 u_size, u_thick; uniform float u_fade;
out vec2 px; out vec3 rel, nrm; flat out vec4 info; flat out float fade; flat out vec3 side, ahead;
void main() {
    vec2 g = min(a_grid.xy, u_size);
    float h = float(texelFetch(u_fig, ivec2(u_cell.xy) + min(ivec2(g), ivec2(159, 127)), 0).b) / 255.;
    vec2 d = normalize(u_eye.xz - u_at.xz + vec2(0., .001));
    side = vec3(d.y, 0., -d.x); ahead = vec3(d.x, 0., d.y);
    vec3 p = u_at + side * (u_off.x + g.x) + vec3(0., u_off.y - g.y, 0.) + ahead * h * (a_grid.z > 0. ? u_thick.x : -u_thick.y);
    gl_Position = u_mvp * vec4(p, 1.); rel = p - u_eye; px = g; nrm = ahead; info = vec4(u_cell.xy, 0., 0.); fade = u_fade;
}"""
FLAT_V = """#version 130
in vec3 a_pos; in vec4 a_col; uniform mat4 u_mvp; out vec4 col; out vec3 pos;
void main() { gl_Position = u_mvp * vec4(a_pos, 1.); col = a_col; pos = a_pos; }"""
FLAT_F = """#version 130
in vec4 col; in vec3 pos; out vec4 frag; uniform float u_linear; uniform vec4 u_tint; uniform vec3 u_lo, u_hi;
void main() {
    if (u_hi.x > u_lo.x && (any(lessThan(pos, u_lo)) || any(greaterThan(pos, u_hi)))) discard;
    vec4 c = col * u_tint; frag = vec4(u_linear > .5 ? pow(c.rgb, vec3(2.2)) : c.rgb, c.a);
}"""
GLASS_V = """#version 130
in vec3 a_pos, a_nrm; uniform mat4 u_mvp, u_model; out vec3 pos, nrm;
void main() { vec4 p = u_model * vec4(a_pos, 1.); gl_Position = u_mvp * p; pos = p.xyz; nrm = mat3(u_model) * a_nrm; }"""
GLASS_F = """#version 130
in vec3 pos, nrm; out vec4 frag; uniform float u_linear, u_far, u_lit; uniform vec3 u_eye, u_lo, u_hi;
void main() {                            // brown glass: dark to look through, glowing at the edges, a hard white streak down the side
    if (u_hi.x > u_lo.x && (any(lessThan(pos, u_lo)) || any(greaterThan(pos, u_hi)))) discard;
    vec3 n = normalize(nrm), v = normalize(u_eye - pos); float f = dot(n, v);
    if ((f < 0.) != (u_far > .5)) discard;
    f = 1. - abs(f);
    vec3 side = normalize(cross(vec3(0., 1., 0.), v)), d = normalize(side * -.62 + cross(v, side) * .78); float w1 = atan(dot(n, d), abs(dot(n, v)));      // how far round the side, standing or lying
    vec3 c = mix(vec3(.36, .11, .01), vec3(.93, .46, .13), smoothstep(.34, .86, f)); float a = mix(.66, .95, smoothstep(.3, .8, f));
float s = smoothstep(.07, .03, abs(w1 - .46)), w = smoothstep(.10, .02, abs(w1 + .52)) * .45 + smoothstep(.16, .05, abs(w1 - .50)) * .35;
    if (u_far > .5) { c *= .75; a *= .8; s = 0.; w = 0.; }
    c = mix(mix(c, vec3(1., .74, .42), w) * u_lit, vec3(1., .97, .9), s); a = max(a, s);
    frag = vec4(u_linear > .5 ? pow(c, vec3(2.2)) : c, a);
}"""
CITY_F = """#version 130
uniform float u_gloss;
uniform sampler2D u_art; uniform vec3 u_fog, u_eye, u_lo, u_hi; uniform vec2 u_range, u_rise; uniform float u_linear, u_time, u_lit;
in vec2 uv; in float shade; in vec3 rel; out vec4 frag;
vec4 pick(vec2 p) {                      // alpha 200-207 marks neon tubes that pulse in groups
    vec4 c = texelFetch(u_art, ivec2(floor(p)), 0); int a = int(c.a * 255. + .5);
    if (a >= 200 && a < 208) {
        float t = u_time * .9 + float(a - 200) * .37;
        c.rgb *= fract(t) < .12 ? .55 : 1.;
    }
    return vec4(c.rgb, a > 0 ? 1. : 0.);
}""" + AREA + LIGHT + GRIT + """
void main() {
    vec3 p = rel + u_eye;
    if (u_hi.x > u_lo.x && (any(lessThan(p, u_lo)) || any(greaterThan(p, u_hi)))) discard;
    vec4 c = area(uv);
    if (c.a < .4) discard;
    bool neon = shade > 1.5; vec3 n = facing(rel);
    float f = smoothstep(u_range.x, u_range.y, length(rel)) * (neon ? .55 : 1.);
    float own = smoothstep(.62, .8, c.r) * step(c.b, .5);               // lit window panes shine by themselves
    vec3 rgb = c.rgb * (neon ? vec3(1.) : max(shade * lamps(p, n) * worn(p, n, length(rel)), vec3(own * .95)));
    if (u_rise.y > 0.) {                     // the tower and the city that sink past: the dirt sinks along with them
        vec3 q = p - vec3(0., u_rise.x, 0.); float along = q.x + q.z;
        rgb = c.rgb * (neon ? vec3(mix(1., worn(q, n, length(rel)), (shade > 2.1 ? .95 : .45) * (1. - .7 * own))) : max(shade * lamps(p, n) * worn(q, n, length(rel)), vec3(own * .8)));
        if (!neon || shade > 2.1) {
            float rust = smoothstep(.56, .80, cloud(floor(vec2(along / 5., q.y / 46.))* .5) * .6 + cloud(floor(vec2(along, q.y)) / 34.) * .4) * step(abs(n.y), .5) * (1. - own);
            rgb = mix(rgb, vec3(1.15, .62, .36) * dot(rgb, vec3(.3, .5, .2)), rust * u_rise.y);
        }
    }
    if (u_gloss > 0.) {                      // the wet road
        float side = 1. - abs(normalize(rel).y), pool = u_grit * puddle(p);
        c.a = 1. - u_gloss * .55 * (.30 + .70 * side * side) * (1. - f);
        rgb *= 1. - .55 * pool; c.a = mix(c.a, .22 + .5 * f, pool * (.35 + .65 * side));
    }
    rgb = mix(rgb * u_lit, u_fog, f);
    frag = vec4(u_linear > .5 ? pow(rgb, vec3(2.2)) : rgb, c.a);
}"""
SEA_V = """#version 130
// The surface: a slow swell further out, and the rows of waves that roll in and lie down on the sand.
in vec3 a_pos; in vec3 a_uv; uniform mat4 u_mvp; uniform vec3 u_eye; uniform float u_time, u_shore, u_deep;
out vec2 uv; out float shade; out vec3 rel; out float v_high;
float rise(vec2 p) {
    float t = u_time, h = 0., calm = 1.;
    if (u_shore > -1e5) {
        float edge = u_shore + 9. * sin(p.x * .0245) + 5. * sin(p.x * .061 + 1.) + 9. * sin(t * .55 + p.x * .006), d = p.y - edge;
        calm = smoothstep(40., 420., d);
        for (int i = 0; i < 3; i++) {
            float go = fract(t * .042 + float(i) / 3.), from = mix(360., 4., go) + 15. * sin(p.x * .0105 + float(i) * 2.) + 8. * sin(p.x * .031 + float(i)), e = d - from - 6.;
            float w = e < 0. ? 11. : 24.;                    // steep in front, long behind
            h += mix(3., 12., smoothstep(0., .75, go)) * smoothstep(1., .88, go) * smoothstep(0., .12, go) * (.75 + .25 * sin(p.x * .019 + float(i) * 4.)) * exp(-e * e / (w * w));
        }
    }
    h += calm * u_deep * (.50 * sin(p.y * .036 + p.x * .008 + t * .9) + .30 * sin(p.x * .027 - p.y * .015 + t * .7) + .20 * sin(p.x * .049 + p.y * .058 + t * 1.3));
    return h;
}
void main() {
    vec4 p = vec4(a_pos, 1.); float h = rise(p.xz), away = length(p.xz - u_eye.xz), k = 1. - smoothstep(1500., 2600., away);
    p.y += h * k; v_high = (h + (rise(p.xz + vec2(0., 9.)) - h) * 1.6) * k;      // bright where it is high, and on the side that faces the land
    gl_Position = u_mvp * p; uv = a_uv.xy; shade = a_uv.z; rel = p.xyz - u_eye;
}"""
# Rain that really falls: streaks in a box that goes where you go, and little splashes on the ground.
RAIN_V = """#version 130
in vec3 a_pos; in vec3 a_uv;                 // where in the box (0 to 1); side, along the streak (or 2: a splash), which one of all (0 to 1)
uniform mat4 u_mvp; uniform vec3 u_eye, u_mid; uniform float u_time, u_wet;
out float v_a; out vec3 rel;
float one(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
void main() {
    vec3 size = vec3(820., 340., 820.); float t = u_time, on = step(a_uv.z, u_wet); vec3 p; float a;
    if (a_uv.y < 1.5) {
        float speed = 560. + 260. * one(a_uv.z + 3.) + 160. * u_wet; vec3 fall = vec3(-.20 - .16 * u_wet, -1., .05);
        p = a_pos * size + fall * speed * t; p.y = mod(p.y, size.y); p.xz = mod(p.xz - u_mid.xz, size.xz) - size.xz * .5 + u_mid.xz;
        vec3 way = normalize(fall), to = p - u_eye, side = normalize(cross(way, to)); float d = length(to), far = length(p.xz - u_mid.xz);
        p += way * (a_uv.y - .5) * (17. + 15. * u_wet + 8. * one(a_uv.z)) + side * a_uv.x * max(.24, d * .0011);
        a = smoothstep(16., 60., d) * (1. - smoothstep(260., 405., far)) * (.30 + .16 * u_wet) * (a_uv.y < .5 ? 1. : .35);
    } else {
        float n = t * (1.7 + one(a_uv.z)) + a_uv.z * 71., k = floor(n), f = fract(n);
        p = vec3(one(k + a_uv.z * 13.) , 0., one(k * 1.7 + a_uv.z * 29.)); p.xz = mod(p.xz * size.xz - u_mid.xz, size.xz) - size.xz * .5 + u_mid.xz;
        p.y = 1.7; float c = a_uv.y - 3., grow = 1. + 3.6 * f; vec3 to = p - u_eye, side = normalize(vec3(to.z, 0., -to.x));
        p += side * a_uv.x * grow + vec3(0., (c + 1.) * (1.6 + 2.2 * sin(f * 3.14)), 0.) * step(0., c); on *= step(f, .34) * step(292., p.z); a = .42 * (1. - f / .34) * (1. - smoothstep(200., 400., length(p.xz - u_mid.xz)));
    }
    v_a = a * on; rel = p - u_eye; gl_Position = on > 0. ? u_mvp * vec4(p, 1.) : vec4(2., 2., 2., 1.);
}"""
RAIN_F = """#version 130
in float v_a; in vec3 rel; out vec4 frag; uniform float u_linear, u_lit;
void main() { vec3 c = vec3(.62, .74, .98) * u_lit; frag = vec4(u_linear > .5 ? pow(c, vec3(2.2)) : c, v_a); }"""
# Water: worked out for every spot from where it is and the time, in the original's own few blues.
SEA_F = """#version 130
uniform vec3 u_fog, u_eye, u_lo, u_hi; uniform vec2 u_moon; uniform float u_linear, u_time, u_lit, u_shore, u_town;
in vec2 uv; in float shade; in vec3 rel; in float v_high; out vec4 frag;
""" + GRIT + """
void main() {
    vec3 p = rel + u_eye; float t = u_time, away = length(rel);
    if (u_hi.x > u_lo.x && (any(lessThan(p, u_lo)) || any(greaterThan(p, u_hi)))) discard;
    float s = exp2(max(0., floor(log2(away / 420.)))), k = pow(s, .8);
    vec2 c = floor(p.xz / s) * s;
    float edge = u_shore + 9. * sin(c.x * .0245) + 5. * sin(c.x * .061 + 1.) + 9. * sin(t * .55 + c.x * .006), d = c.y - edge;
    if (d < 0.) discard;
    float a = cloud(vec2(c.x / (52. * k) + t * .10, c.y / (15. * k) - t * .45)), b = cloud(vec2(c.x / (15. * k) - t * .22, c.y / (6. * k) - t * .35)), h = a * .62 + b * .38;
    vec3 col = h < .36 ? vec3(.012, .062, .135) : h < .52 ? vec3(.024, .115, .215) : h < .68 ? vec3(.055, .185, .31) : vec3(.15, .33, .43);
    float foam = 0.;
    if (u_shore > -1e5) {
        float f = d + 9. * (cloud(c / 9.) - .5);
        foam = f < 5. ? 1. : f < 26. && cloud(c / 5. + vec2(t * .25, 0.)) > .60 ? .55 : 0.;
        for (int i = 0; i < 3; i++) {                       // rows of waves rolling in
            float go = fract(t * .042 + float(i) / 3.), from = mix(360., 4., go) + 15. * sin(c.x * .0105 + float(i) * 2.) + 8. * sin(c.x * .031 + float(i)), w = mix(2., 11., go), e = d - from;
            if (e > 0. && e < w && cloud(c / 6. + float(i) * 5.) > mix(.62, .22, go)) foam = max(foam, .5 + .5 * go);
            if (e > -12. && e < 0.) col *= mix(1., .62, go);
        }
    }
    vec2 v = normalize(rel.xz + vec2(.001)); float line = dot(v, u_moon);
    float spark = smoothstep(.90, 1., line) * step(.60, b + .25 * (line - .9)) * smoothstep(60., 500., away) * smoothstep(.45, .1, abs(normalize(rel).y));
    col += vec3(.55, .60, .62) * spark;
    bool burn = u_town > 1.5; float over = burn ? smoothstep(-200., 1100., abs(rel.z)) : smoothstep(500., 2600., abs(rel.z));        // the city's lights drawn out on the water
    if (burn) col = mix(col, h < .42 ? vec3(.10, .03, .04) : h < .54 ? vec3(.36, .10, .04) : h < .66 ? vec3(.62, .25, .06) : vec3(.92, .52, .16), over * (step(.30, chance(vec2(floor(c.x / 34.), sign(rel.z)))) * .55 + .35));      // the harbour in flames of light, as in the original
    else if (u_town > 0.) col += vec3(.62, .36, .10) * over * step(.55, chance(vec2(floor(c.x / 34.), sign(rel.z)))) * step(.42, h) * u_town;
    col *= clamp(1. + floor(v_high * 1.1 + .5) * .085, .55, 2.2);          // light on the crests, dark in the hollows
    col = mix(col, vec3(.62, .74, .78), foam);
    float side = 1. - abs(normalize(rel).y), solid = u_shore > -1e5 ? mix(.45, .93, smoothstep(0., 70., d)) : 1.;
    solid = max(solid - (u_shore > -1e5 ? .30 * side : 0.), foam);
    float f = smoothstep(900., 3700., away);
    vec3 rgb = mix(col * u_lit, u_fog, f);
    frag = vec4(u_linear > .5 ? pow(rgb, vec3(2.2)) : rgb, max(solid, f));
}"""
PIC_V = """#version 130
in vec3 a_pos; in vec2 a_uv; uniform mat4 u_mvp; out vec2 uv;
void main() { gl_Position = u_mvp * vec4(a_pos, 1.); uv = a_uv; }"""
PIC_F = """#version 130
in vec2 uv; out vec4 frag; uniform sampler2D u_pic; uniform float u_linear;
void main() {
    vec2 s = vec2(textureSize(u_pic, 0)), p = uv * s, w = fwidth(p);   // crisp pixels, soft edges
    vec2 q = floor(p) + clamp((fract(p) - .5) / max(w, .001) + .5, 0., 1.) ;
    q = mix(p, floor(p - .5) + .5 + clamp((fract(p - .5) - .5) / max(w, .001) + .5, 0., 1.), step(w, vec2(1.)));
    vec4 c = texture(u_pic, q / s);
    frag = vec4(u_linear > .5 ? pow(c.rgb, vec3(2.2)) : c.rgb, c.a);
}"""


def program(vs, fs, names):
    p = glCreateProgram()
    for kind, src in ((GL_VERTEX_SHADER, vs), (GL_FRAGMENT_SHADER, fs)):
        s = glCreateShader(kind); glShaderSource(s, src); glCompileShader(s)
        if not glGetShaderiv(s, GL_COMPILE_STATUS):
            raise RuntimeError(glGetShaderInfoLog(s).decode())
        glAttachShader(p, s)
    for i, n in enumerate(names): glBindAttribLocation(p, i, n)
    glLinkProgram(p)
    if not glGetProgramiv(p, GL_LINK_STATUS): raise RuntimeError(glGetProgramInfoLog(p).decode())
    return p


class Mesh:
    """Rows of floats drawn as quads."""
    def __init__(self, sizes):
        self.sizes, self.stride, self.n = sizes, sum(sizes) * 4, 0
        self.buf = int(glGenBuffers(1))

    def set(self, data):
        data = np.asarray(data, np.float32).reshape(-1, self.stride // 4)
        self.n = len(data)
        glBindBuffer(GL_ARRAY_BUFFER, self.buf)
        glBufferData(GL_ARRAY_BUFFER, max(4, data.nbytes), data if self.n else None, GL_DYNAMIC_DRAW)

    def draw(self, n=None):
        if not self.n: return
        glBindBuffer(GL_ARRAY_BUFFER, self.buf)
        at = 0
        for i, s in enumerate(self.sizes):
            glEnableVertexAttribArray(i)
            glVertexAttribPointer(i, s, GL_FLOAT, False, self.stride, ctypes.c_void_p(at)); at += s * 4
        glDrawArrays(GL_QUADS, 0, self.n if n is None else n)
        for i in range(len(self.sizes)): glDisableVertexAttribArray(i)
        glBindBuffer(GL_ARRAY_BUFFER, 0)


# ---------------- matrices (column vectors)
def translate(x, y, z):
    m = np.eye(4); m[:3, 3] = x, y, z; return m
def scale(s): return np.diag([s, s, s, 1.0])
def turn_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1.0]])
def turn_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1.0]])
def turn_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])
def frustum(l, r, b, t, n, f):
    return np.array([[2 * n / (r - l), 0, (r + l) / (r - l), 0], [0, 2 * n / (t - b), (t + b) / (t - b), 0],
                     [0, 0, -(f + n) / (f - n), -2 * f * n / (f - n)], [0, 0, -1, 0]])


# ---------------- building the level
def line_at(pts, x, right=False):
    """Height of a polyline at x; `right` picks the later piece at a step."""
    segs = [(a, b) for a, b in zip(pts, pts[1:]) if b[0] > a[0]]
    for (ax, ay), (bx, by) in (reversed(segs) if right else segs):
        if ax <= x <= bx: return ay + (by - ay) * (x - ax) / (bx - ax)
    return pts[0][1] if x < pts[0][0] else pts[-1][1]


def build(level, table, bg_rows, pixels):
    """Turn the flat level art into walls, recesses, ledges and street."""
    wall, front = level["wall"], level["front"]
    out, floor, opened = [], [], []; fences = level.get("open", ())
    shining = level.get("glow", ())
    def quad(pts, uvs, shade):
        sh = shade if isinstance(shade, tuple) else (shade,) * 4
        for p, u, s in zip(pts, uvs, sh): out.append((*p, *u, s))

    x_min, x_max = max(0, wall[0][0]), min(wall[-1][0], table.shape[1] * 8)
    blocks, roofs, borrow = level["blocks"], (), ()             # upper storeys come from city.py
    houses = level.get("street", {}).get("houses", ())
    xs = sorted({x for h in houses if h[2] for x in h[2]} | {x for b in list(blocks) + list(shining) for x in b[:2] if x_min <= x <= x_max} |
                {p[0] for p in wall + front if x_min <= p[0] <= x_max} |
                {x for r in list(roofs) + list(borrow) for x in r[:2] if x_min <= x <= x_max} |
                set(range(x_min, x_max + 1, 128)) | {x_min, x_max})
    base_hs = {h for b in list(blocks) + list(shining) for h in b[2:4] if h <= 400} | {0, 400}
    top_row = lambda x: level["art_top"]          # the status bar covers what is above
    ramps = {(a, b): (h, d) for a, b, h, d in level.get("ramps", ())}

    def column(a, b):
        """One upright strip of wall: its pieces as (low, high, depth, shift along, shift up)."""
        mid = (a + b) / 2
        roof = next((r for r in roofs if r[0] <= mid < r[1]), None)
        lend = next((q for q in borrow if q[0] <= mid < q[1]), None)
        fa, fb = line_at(wall, a, True), line_at(wall, b)
        have = min(fa, fb) - top_row(mid)                      # how high the original art goes here
        hs = set(base_hs) | ({have} if not roof else set())
        if roof:
            top, start, step = roof[2:5]; hs.add(top)
            hs |= set(range(start, top, step)) | ({lend[2]} if lend else set())
        else: top = max(fa, fb) - top_row(mid)
        hs = sorted(h for h in hs if 0 <= h <= top) + ([top] if not roof else [])
        got = []
        for h0, h1 in zip(hs, hs[1:]):
            if h1 <= h0: continue
            d = 0
            for x0, x1, b0, b1, e in blocks:
                if x0 <= a and b <= x1 and b0 <= h0 and h1 <= b1: d = e
            du = up = 0; room = have
            if lend and h0 >= lend[2]:
                du = lend[3]; d = 0
                room = min(line_at(wall, a + du, True), line_at(wall, b + du)) - top_row(mid + du)
                for x0, x1, b0, b1, e in blocks:
                    if x0 <= a + du and b + du <= x1 and b0 <= h0 and h1 <= b1: d = e
            if roof:
                while h1 - up > room and h0 - up >= start: up += step
                if up and not any(x0 <= a and b <= x1 and b1 >= 400 for x0, x1, b0, b1, e in blocks):
                    for x0, x1, b0, b1, e in blocks:           # recesses repeat with the art
                        if step > 20 and x0 <= a + du and b + du <= x1 and b0 <= h0 - up and h1 - up <= b1: d = e
            got.append((h0, h1, d, du, up))
        return fa, fb, got

    cells, solid_ = [(a, b, *column(a, b)) for a, b in zip(xs, xs[1:]) if b > a], out
    for i, (a, b, fa, fb, parts) in enumerate(cells):
        ramp = next((r for (p, q), r in ramps.items() if p <= a and b <= q), None)
        nxt = cells[i + 1][4] if i + 1 < len(cells) else ()
        for j, (h0, h1, d, du, up) in enumerate(parts):
            out = opened if any(p <= a and b <= q and h0 >= h for p, q, h in fences) else solid_      # wire you can see through
            ta = lambda h: (line_at(wall, a + du, True) if du else fa) - (h - up)
            tb = lambda h: (line_at(wall, b + du) if du else fb) - (h - up)
            u0, u1 = a + du, b + du
            if not roofs: a1, b1 = min(h1, fa - top_row(a + 1)), min(h1, fb - top_row(b - 1))
            else: a1 = b1 = h1
            if ramp and h1 <= ramp[0]:       # floor drawn behind the pillars: lay it down
                k0, k1 = ramp[1] * h0 / ramp[0], ramp[1] * h1 / ramp[0]
                quad([(a, h1 * .02, fa * ZS + k1), (b, h1 * .02, fb * ZS + k1), (b, h0 * .02, fb * ZS + k0), (a, h0 * .02, fa * ZS + k0)],
                     [(a, fa - h1), (b, fb - h1), (b, fb - h0), (a, fa - h0)], .9)
                continue
            if any(q[0] <= a and b <= q[1] and q[2] <= h0 and h1 <= q[3] for q in level.get("hidden", ())): pass
            else: quad([(a, a1, fa * ZS + d), (b, b1, fb * ZS + d), (b, h0, fb * ZS + d), (a, h0, fa * ZS + d)],
                 [(u0, ta(a1)), (u1, tb(b1)), (u1, tb(h0)), (u0, ta(h0))],
                 2 if any(q[0] <= a and b <= q[1] and q[2] <= h0 and h1 <= q[3] for q in shining) else 1.0 if d >= 0 else .82)
            above = parts[j + 1] if j + 1 < len(parts) else None      # tops and undersides
            if above and above[2] != d:
                e = above[2]; hi = d > e
                (m0, m1, _, eu, ep) = (h0, h1, d, du, up) if hi else above
                w = min(abs(e - d), 5, m1 - m0)
                va = (line_at(wall, a + eu, True) if eu else fa) - (h1 - ep); vb = (line_at(wall, b + eu) if eu else fb) - (h1 - ep)
                far, near = (w, 0) if hi else (0, -w)
                quad([(a, h1, fa * ZS + e), (b, h1, fb * ZS + e), (b, h1, fb * ZS + d), (a, h1, fa * ZS + d)],
                     [(a + eu, va + far), (b + eu, vb + far), (b + eu, vb + near), (a + eu, va + near)], 1.1 if hi else .4)
            if h0 == 0 and d < 0:                                    # ground inside doorways
                k = min(-d / ZS, 12)
                quad([(a, 0, fa * ZS + d), (b, 0, fb * ZS + d), (b, 0, fb * ZS), (a, 0, fa * ZS)],
                     [(a, fa + k), (b, fb + k), (b, fb + 1), (a, fa + 1)], (.3, .3, .8, .8))
            for (n0, n1, e, eu, ep) in nxt:                          # side faces between neighbours
                lo, hi2 = max(h0, n0), min(h1, n1)
                if hi2 <= lo or e == d: continue
                fr = line_at(wall, b, True)
                w = min(abs(e - d), 10)
                if d > e: u_in, u_out, vf, vb2 = b + du, b + du - w, tb(lo), tb(hi2)
                else:
                    f2 = line_at(wall, b + eu, True) if eu else fr
                    u_in, u_out, vf, vb2 = b + eu, b + eu + w, f2 - (lo - ep), f2 - (hi2 - ep)
                ul, ur = (u_in, u_out) if d > e else (u_out, u_in)
                quad([(b, hi2, fb * ZS + d), (b, hi2, fr * ZS + e), (b, lo, fr * ZS + e), (b, lo, fb * ZS + d)],
                     [(ul, vb2), (ur, vb2), (ur, vf), (ul, vf)], .55)
        out = solid_
        ga, gb = line_at(front, a, True), line_at(front, b)          # the street
        keep, out = out, floor
        quad([(a, 0, fa * ZS), (b, 0, fb * ZS), (b, 0, gb * ZS), (a, 0, ga * ZS)],
             [(a, fa), (b, fb), (b, gb), (a, ga)], 1.0)
        v = ga                                                        # the road goes on past the kerb, in the same stones
        while v < level["road"]:
            n = min(level["road"], v + 48); up = (v - ga) // 48 % 2
            quad([(a, 0, v * ZS), (b, 0, v * ZS), (b, 0, n * ZS), (a, 0, n * ZS)],
                 [(a, fa + 88 - 48 * up), (b, fb + 88 - 48 * up), (b, fb + 40 + 48 * up), (a, fa + 40 + 48 * up)], .8); v = n
        out = keep

    across, near = [], np.array(out, np.float32).reshape(-1, 4, 6)   # the same wall again, turned round, on the far side of the road
    lo, hi = near[:, :, 0].min(1), near[:, :, 0].max(1)
    for x, w, src, *_, step in houses:
        if not src: continue
        part = near[(lo >= src[0] - .1) & (hi <= src[1] + .1)].copy()
        part[:, :, 0] = x + src[1] - part[:, :, 0]; part[:, :, 2] = level["street"]["back"] + step - (part[:, :, 2] - fa * ZS)
        across.append(part.reshape(-1, 6))
    across = np.concatenate(across) if across else []
    for x0, x1, y0, y1, d in level["boxes"]:                         # free-standing street furniture
        z, h = y1 * ZS, y1 - y0
        quad([(x0, h, z), (x1, h, z), (x1, 0, z), (x0, 0, z)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 1)
        for x, u in ((x0, x0 + 1), (x1, x1 - 1)):
            quad([(x, h, z - 24), (x, h, z), (x, 0, z), (x, 0, z - 24)], [(u, y0 + 3), (u + .01, y0 + 3), (u + .01, y1 - 4), (u, y1 - 4)], .6)
        quad([(x0, h, z - 24), (x1, h, z - 24), (x1, h, z), (x0, h, z)], [(x0, y0 + 1), (x1, y0 + 1), (x1, y0 + 3), (x0, y0 + 3)], 1.1)

    def plain_wall(start, end, u0, u1, v0, v1, at, shade):           # repeat a patch of brick along a line
        x, w = start, u1 - u0
        while x < end:
            n = min(end, x + w)
            for k in range(3):                                       # stack storeys, fading into the night
                s = [max(.05, shade * q) for q in ((1, .85, .65, .5)[k:k + 2])]
                hh = v1 - v0
                quad([at(x, hh * (k + 1)), at(n, hh * (k + 1)), at(n, hh * k), at(x, hh * k)],
                     [(u0, v0), (u0 + n - x, v0), (u0 + n - x, v1), (u0, v1)], (s[1], s[1], s[0], s[0]))
            x = n
    for x, y, z, rings in level.get("cans", ()):                     # dustbins and drinks: round, in front of the wall
        for h0, h1, r in rings:
            for k in range(12):
                p, q = (math.pi * 2 * (k + e) / 12 for e in (0, 1)); u = lambda a: x + math.sin(a) * (r - 1)
                quad([(x + math.sin(p) * r, h1, z + math.cos(p) * r), (x + math.sin(q) * r, h1, z + math.cos(q) * r),
                      (x + math.sin(q) * r, h0, z + math.cos(q) * r), (x + math.sin(p) * r, h0, z + math.cos(p) * r)],
                     [(u(p), y - h1), (u(q), y - h1), (u(q), y - h0), (u(p), y - h0)], .95)
                if h1 == rings[-1][1]: quad([(x, h1, z), (x, h1, z), (x + math.sin(q) * r, h1, z + math.cos(q) * r), (x + math.sin(p) * r, h1, z + math.cos(p) * r)],
                                            [(x, y - h1 + 3)] * 2 + [(u(q), y - h1 + 1), (u(p), y - h1 + 1)], 1.1)
    standing, out = out, []
    base, z = bg_rows * 8, (front[0][1] + 5) * ZS                    # the foreground layer, standing along the kerb
    for u0, u1, top, x, size, how in level.get("kerb", ()):
        w, tall = (u1 - u0) / 2 * size, (240 - top) * size
        uv = [(u0, base + top), (u1, base + top), (u1, base + 240), (u0, base + 240)]
        if how == "flat":
            tall0 = (240 - top) * size; cut = 64 if top == 32 else 240; h0 = (240 - cut) * size       # lamp heads are only the top 32 rows
            art = pixels[top:cut, u0:u1]; mid = (u1 - u0) / 2; thick = 5 if top == 32 else 4
            for px, py, pz, u, v, nx, ny, nz in solid.block(art, mid, thick).reshape(-1, 4, 8).swapaxes(0, 0).reshape(-1, 8): out.append((x + px * size, h0 + py * size, z + pz, u0 + u, base + top + v, .62 if nx else .9 if ny > 0 else .4 if ny < 0 else 1))
        elif how == "round":
            seen = pixels[top:240, u0:u1] > 0; mid = (u0 + u1) / 2
            cols = np.flatnonzero(seen.any(0))
            if not len(cols): continue
            mid = u0 + (cols[0] + cols[-1] + 1) / 2; rows = []
            for y in range(0, 240 - top, 3):
                c = np.flatnonzero(seen[y:y + 3].any(0)); rows.append((c[-1] - c[0] + 1) / 2 if len(c) else 0)
            for i, r in enumerate(rows):
                if r <= 0: continue
                h1, h0, v = tall - i * 3 * size, max(0, tall - (i + 1) * 3 * size), base + top + i * 3 + 1.5
                n = rows[i + 1] if i + 1 < len(rows) and rows[i + 1] > 0 else r
                for k in range(10):
                    p, q = (math.pi * 2 * (k + e) / 10 for e in (0, 1)); at = lambda a, g: (x + math.sin(a) * g * size, z + math.cos(a) * g * size)
                    (ax, az), (bx, bz), (cx, cz), (dx, dz) = at(p, r), at(q, r), at(q, n), at(p, n); m = max(.2, r - 1)
                    quad([(ax, h1, az), (bx, h1, bz), (cx, h0, cz), (dx, h0, dz)],
                         [(mid + math.sin(p) * m, v), (mid + math.sin(q) * m, v), (mid + math.sin(q) * m, v), (mid + math.sin(p) * m, v)], .95)
    away = level.get("beyond") or ()                                 # the original's own far layer, a real distance behind the street
    for far in away if isinstance(away, (list, tuple)) else (away,):
        (r0, r1), z, k = far["rows"], wall[0][1] * ZS + far["z"], far["size"]; x, x1 = far["span"]; sh = far.get("shade", 1.6); wide = min(512, table.shape[1] * 8); n = 0
        if "cols" in far:
            c0, c1 = far["cols"]; low, top = far["low"], far.get("top", far["low"] + (r1 - r0) * k); u0, u1 = (c1, c0) if z > 1000 else (c0, c1); long = x1 - x if "top" in far else (c1 - c0) * k
            while x < x1: opened += [(x, top, z, u0, base + r0, sh), (x + long, top, z, u1, base + r0, sh), (x + long, low, z, u1, base + r1, sh), (x, low, z, u0, base + r1, sh)]; x += long
            continue
        if far.get("cut"):                                           # leave its flat sky out, so that ours shows behind the rooftops
            art = pixels[r0:r1, :wide]; blue = np.bincount(art[0]).argmax(); tops = [int(np.argmax((art[:, i:i + 2] != blue).any(1))) if (art[:, i:i + 2] != blue).any() else r1 - r0 for i in range(0, wide, 2)]
            flip = z > 1000
            if far.get("pop"):                                       # some of the buildings stand forward of the rest, with sides to them
                starts = [0]
                for i in range(1, len(tops)):
                    if abs(tops[i] - tops[i - 1]) >= 3 and i - starts[-1] >= 5: starts.append(i)
                while x < x1:
                    for n, (i, j) in enumerate(zip(starts, starts[1:] + [len(tops)])):
                        near = z + far["pop"][n % len(far["pop"])]
                        for c in range(i, j):
                            top = tops[c]
                            if top >= r1 - r0: continue
                            a, b, h = x + c * 2 * k, x + (c * 2 + 2) * k, far["low"] + (r1 - r0 - top) * k
                            opened += [(a, h, near, c * 2, base + r0 + top, sh), (b, h, near, c * 2 + 2, base + r0 + top, sh), (b, far["low"], near, c * 2 + 2, base + r1, sh), (a, far["low"], near, c * 2, base + r1, sh)]
                        if near == z: continue
                        for c, edge in ((i, i), (j - 1, j)):          # its two sides, dimmer than its front
                            top = tops[c]
                            if top >= r1 - r0: continue
                            a, h = x + edge * 2 * k, far["low"] + (r1 - r0 - top) * k
                            opened += [(a, h, z, c * 2, base + r0 + top, .9), (a, h, near, c * 2 + 2, base + r0 + top, .9), (a, far["low"], near, c * 2 + 2, base + r1, .9), (a, far["low"], z, c * 2, base + r1, .9)]
                    x += wide * k
                continue
            while x < x1:
                for i, top in enumerate(tops):
                    if top < r1 - r0:
                        a, b = x + i * 2 * k, x + (i * 2 + 2) * k; u, v = (wide - i * 2, wide - i * 2 - 2) if flip else (i * 2, i * 2 + 2)
                        if flip: top = tops[-1 - i]
                        opened += [(a, far["low"] + (r1 - r0 - top) * k, z, u, base + r0 + top, sh), (b, far["low"] + (r1 - r0 - top) * k, z, v, base + r0 + top, sh), (b, far["low"], z, v, base + r1, sh), (a, far["low"], z, u, base + r1, sh)]
                x += wide * k
        while x < x1:
            opened += [(x, far["low"] + (r1 - r0) * k, z, 0, base + r0, sh), (x + wide * k, far["low"] + (r1 - r0) * k, z, wide, base + r0, sh), (x + wide * k, far["low"], z, wide, base + r1, sh), (x, far["low"], z, 0, base + r1, sh)]; x += wide * k
    return standing, across, out, floor, opened


def _steps(first, grow, end):
    at = 0.0
    while at < end: yield at; at += first; first = min(first * grow, 160)
    yield end


def skyline(dusk=False):
    """A dim, made-up night skyline for beyond the rooftops. dusk: a dark purple glow off the city,
    fading up into black."""
    rng = np.random.default_rng(7)
    img = np.zeros((96, 512, 4), np.uint8); img[..., 3] = 255
    for y in range(96): img[y, :, :3] = np.array((1, 1, 4)) + np.array((70, 24, 100)) * min(1.0, y / 72) ** 1.7 if dusk else np.array((3, 6, 16)) + np.array((6, 16, 22)) * (y / 95) ** 2
    for _ in range(150):
        y, x = int(rng.integers(0, 50)), int(rng.integers(0, 512)); img[y, x, :3] = (40, 48, 72) if rng.random() < .8 else (110, 120, 150)
    for layer, (lo, hi, col) in enumerate(((30, 66, (7, 15, 28)), (14, 40, (4, 9, 17)))):
        x = 0
        while x < 512:
            w, h = int(rng.integers(14, 34)), int(rng.integers(lo, hi))
            img[96 - h:, x:x + w, :3] = col
            for wy in range(96 - h + 3, 94, 4):
                for wx in range(x + 2, min(512, x + w) - 2, 4):
                    if rng.random() < .10: img[wy, wx:wx + 2, :3] = ((120, 86, 30), (24, 84, 84))[rng.random() < .4]
            x += w + int(rng.integers(0, 5))
    return img


# ---------------- hands
def box(out, x0, x1, y0, y1, z0, z1, col):
    c = [np.clip(np.array(col) * s, 0, 1) for s in (1.12, .5, .8, .72, .62, .95)]
    f = [((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
         ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
         ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))]
    for pts, k in zip(f, c):
        for p in pts: out.append((*p, *k, 1.0))

SKIN = ((108, 36, 0), (216, 108, 36), (252, 180, 108), (255, 232, 204))        # the colours the original draws them in, dark to light
CLOTH = ((22, 22, 24), (36, 36, 38), (72, 72, 74), (112, 112, 116))
HEROES = (dict(skin=-.02, bands=(((24, 24, 120), (36, 36, 216), (108, 108, 252)), ((190, 120, 10), (252, 210, 30), (252, 252, 60)), ((120, 16, 0), (216, 36, 0), (252, 108, 0))), slim=1.0),     # Axel
          dict(skin=-.21, bands=(CLOTH,), slim=1.0),                                                                             # Adam
          dict(skin=.03, bands=(), slim=.78, sleeve=((92, 0, 0), (144, 0, 0), (216, 36, 0), (252, 108, 0))))                      # Blaze: bare arms below a red sleeve
TEXEL = .30                                                  # one dot of the original's drawing style, on your own hands
SUN = np.array((-.22, .90, .36)) / np.linalg.norm((-.22, .90, .36))

GLINT = np.array((-.48, .83, .28)) / np.linalg.norm((-.48, .83, .28))      # where the wet highlight sits

def dots(out, p, n, at, ramp, bias, wet=0.0):
    """Little squares, each in one of the few colours the original would use there. p: corners (rows, columns, 3)
    n: which way the middle of each looks, at: rows and columns, for the odd chequered edge between two colours."""
    f = np.clip(.42 + .30 * (n @ SUN) - .16 * np.abs(n[..., 0]) + bias + wet * (n @ GLINT + .012 * ((at[0] // 2 + at[1]) % 3) > .972), 0, .999) * len(ramp); k = f.astype(int)
    k = np.clip(k + ((f - k > .88) & (ramp is SKIN) & ((at[0] + at[1]) % 2 == 0)), 0, len(ramp) - 1); c = np.array(ramp, np.float32)[k] / 255
    q = np.stack((p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]), 2); a = np.ones((*q.shape[:3], 7), np.float32)
    a[..., :3] = q; a[..., 3:6] = c[:, :, None]; out.append(a.reshape(-1, 7))

def soft(out, x0, x1, y0, y1, z0, z1, ramp, bias=0.0, r=.8, hide=()):
    """A box with its edges rounded off, by r of what its thinnest side allows."""
    lo, hi = np.array((x0, y0, z0), float), np.array((x1, y1, z1), float); r = (hi - lo).min() / 2 * r
    for d in range(3):
        u, v = (d + 1) % 3, (d + 2) % 3; nu, nv = (max(2, math.ceil((hi[e] - lo[e]) / TEXEL)) for e in (u, v))
        def skin_at(a, b, side):
            q = np.zeros((len(b), len(a), 3)); q[..., d] = side; q[..., u] = a[None]; q[..., v] = b[:, None]; mid = np.clip(q, lo + r, hi - r); n = q - mid; n /= np.maximum(1e-6, np.linalg.norm(n, axis=-1, keepdims=True)); return mid + n * r, n
        a, b = np.linspace(lo[u], hi[u], nu + 1), np.linspace(lo[v], hi[v], nv + 1); at = np.arange(nv)[:, None], np.arange(nu)[None]
        for side in (lo[d], hi[d]):
            if (d, side == hi[d]) in hide: continue           # inside the hand: never seen
            dots(out, skin_at(a, b, side)[0], skin_at((a[1:] + a[:-1]) / 2, (b[1:] + b[:-1]) / 2, side)[1], at, ramp, bias)

def tube(out, z0, z1, r0, r1, ramp, bias=0.0, flat=.92, bulge=0.0):
    """A rounded length of arm. bulge: the muscle in it."""
    if z1 - z0 < .01: return
    m, n = max(10, round(math.tau * max(r0, r1) / TEXEL / 1.25)), max(1, round((z1 - z0) / TEXEL / (1.2 if z1 - z0 < 5 else 2))); a, z = np.arange(m + 1) * math.tau / m, np.linspace(z0, z1, n + 1); t = (z - z0) / (z1 - z0)
    r = r0 + (r1 - r0) * t + bulge * np.sin(np.clip(t * 1.6, 0, 1) * math.pi); p = np.stack((np.cos(a)[None] * r[:, None], np.sin(a)[None] * r[:, None] * flat, np.repeat(z[:, None], m + 1, 1)), 2)
    b, w = a[:-1] + math.pi / m, (z[1:] + z[:-1]) / 2; q = np.stack((np.cos(b), np.sin(b), b * 0), 1)[None].repeat(n, 0)
    dots(out, p, q, (np.arange(n)[:, None], np.arange(m)[None]), ramp, bias + (.07 * np.sin(w[:, None] * .95 + 2.2 * np.sin(b)[None]) if bulge else 0), .25)

def forearm(out, h, arm):
    """From the wrist back: the end of the glove, wrist bands, skin, and Blaze's rolled-up sleeve."""
    fair = h["skin"]; tube(out, 1.3, 2.7, 1.55, 1.42, CLOTH, .02); z = 2.7
    for c in h["bands"]: n = 2.4 / len(h["bands"]); tube(out, z, z + n, 1.56, 1.60, c, .06); z += n
    if "sleeve" in h: tube(out, z, z + 5.4, 1.32, 1.72, SKIN, fair, bulge=.10); z += 5.4; tube(out, z, z + .7, 2.2, 2.3, h["sleeve"], .10); tube(out, z + .7, max(z + 1.5, arm), 2.2, 2.7, h["sleeve"], bulge=.1)
    else: tube(out, z, max(z + 4, min(arm, z + 11)), 1.46, 2.2, SKIN, fair, bulge=.22); tube(out, max(z + 4, min(arm, z + 11)), max(z + 4.5, arm), 2.2, 2.4, SKIN, fair)

@functools.lru_cache(None)
def gripping(arm, hero, r):
    """Your right hand closed round a handle of radius r that leans forwards: palm behind it, four fingers
    round the front and back along the left, the thumb over them."""
    h = HEROES[hero]; fair, out, m = h["skin"], [], h["slim"]; (cx, cz), tall = props.HOLD, 1.86
    R, L, F, B = cx + r + .02, cx - r - .02, cz - r - .02, cz + r + .02      # just clear of the handle: right, left, front, back
    soft(out, cx - .5, R + 1.25, -tall, tall, B, 1.8, CLOTH, .02, .7)                                                        # palm and back of the hand
    for k in range(4):
        y = tall - (k + 1) * .93 + .045; q = y + .88; o = .16 * (k in (1, 2)) - .12 * (k == 3)
        soft(out, R, R + 1.12 + o, y, q, F - .5, B + .35, SKIN, fair + .05)                                                  # from the knuckle forwards
        soft(out, L - .4, R + 1.02 + o, y + .02, q - .02, F - 1.0 - o, F, SKIN, fair)                                        # across the front
        soft(out, L - .98, L, y + .04, q - .04, F - .9 - o, min(B - .3, F + 2.1), SKIN, fair - .03)                          # and back along the left
    soft(out, L - .5, cx + .6, tall - .6, tall + .62, B - .3, 1.3, CLOTH, .03); soft(out, L - 1.15, L - .1, tall - .35, tall + .58, F - .1, B + .4, CLOTH, .03)
    soft(out, L - 1.12, cx + r * .6, tall - .32, tall + .53, F - 1.0, F + .1, SKIN, fair + .04)                              # thumb, over the first finger
    a = np.concatenate(out); a[:, 1] *= m; a[:, 2] -= math.tan(props.LEAN) * a[:, 1] * np.clip((1.7 - a[:, 2]) / 2, 0, 1); a[:, 0] -= (1 - m) * .3; out = []
    forearm(out, h, arm); b = np.concatenate(out); b[:, 0] = b[:, 0] * m + .1; b[:, 1] *= .5 + m / 2
    return np.concatenate((a, b))


@functools.lru_cache(None)
def fist(side, arm=13, hero=0):
    """A fist in fingerless gloves, pointing along -z. side: -1 left, 1 right."""
    h = HEROES[hero]; fair, out, m = h["skin"], [], h["slim"]; t = -side
    soft(out, -1.82, 1.82, -1.3, 1.55, -2.15, 1.8, CLOTH, .02, .7, hide=((2, False),))                          # palm and back of the hand
    for k in range(4):
        x, o, w = -1.86 + k * .93, .22 * (k in (1, 2)) - .08 * (k == (0 if side < 0 else 3)), .92
        soft(out, x, x + w, .05, 1.46 + o * .5, -3.15 - o, -1.75, SKIN, fair + .04, hide=((2, True),))                           # knuckle and first joint
        soft(out, x + .02, x + w - .02, -1.35, .55, -3.25 - o, -2.2, SKIN, fair, hide=((2, True),))                                             # second joint
        soft(out, x + .04, x + w - .04, -1.6, -.8, -2.9, -.9, SKIN, fair - .1, hide=((1, True),))                                               # finger tips curled in
    soft(out, min(t * 1.4, t * 2.4), max(t * 1.4, t * 2.4), -.95, .5, -1.7, 1.0, CLOTH, .03)                                  # thumb
    soft(out, min(t * 1.5, t * 2.35), max(t * 1.5, t * 2.35), -1.05, -.05, -3.1, -1.4, SKIN, fair + .03); soft(out, min(t * .6, t * 2.1), max(t * .6, t * 2.1), -1.1, -.25, -3.75, -2.95, SKIN, fair + .03)
    forearm(out, h, arm); a = np.concatenate(out); a[:, 0] *= m; a[:, 1] *= .5 + m / 2
    return a


PX_HAND = .30
FIG = (3, 3, 3, 2, 3, 4, 1)
CELL_W, CELL_H, CELLS = 160, 128, 24      # room for each fighter's picture
BULGE = 8.5                               # how far the fighters bulge towards you
LURK = 62                                                    # how far inside a garage someone waits behind the shutter
FINE = 4                                  # their pictures are redrawn this much finer, with clean diagonals
WOMEN = {0x26, 0x5A, 0x5B}                # slimmer figures
BROKEN_OFF = {0x11, 0x18, 0x19, 0x1B, 0x1C, 0x1D, 0x1F, 0x41, 0x45}      # things that break into pieces of the same kind

def skin_grid(step=2):
    """A sheet of small squares over one fighter's picture, front and back, row by row."""
    x, y = np.arange(0, CELL_W, step), np.arange(0, CELL_H, step); out = []
    for v in y:
        for s in (1, -1):
            q = np.zeros((len(x), 4, 3), np.float32); q[..., 0] = x[:, None] + np.array((0, step, step, 0)); q[..., 1] = v + np.array((0, 0, step, step)); q[..., 2] = s; out.append(q.reshape(-1, 3))
    return np.concatenate(out)


class Renderer:
    def __init__(self, game, linear=False, arm=13):
        self.g, self.linear = game, linear
        self.world = program(WORLD_V, WORLD_F, ("a_pos", "a_uv"))
        self.sprite = program(SPRITE_V, SPRITE_F, ("a_pos", "a_prev", "a_off", "a_px", "a_info"))
        self.city = program(WORLD_V, CITY_F, ("a_pos", "a_uv"))
        self.fall = program(RAIN_V, RAIN_F, ("a_pos", "a_uv"))
        self.sea = program(SEA_V, SEA_F, ("a_pos", "a_uv")); self.sea_mesh, self.domes = Mesh((3, 3)), {}
        self.fig = program(FIG_V, FIG_F, ("a_pos", "a_prev", "a_off", "a_px", "a_nrm", "a_info", "a_fade"))
        self.skin = program(BODY_V, FIG_F, ("a_grid",))
        self.flat = program(FLAT_V, FLAT_F, ("a_pos", "a_col"))
        self.pane = program(GLASS_V, GLASS_F, ("a_pos", "a_nrm"))
        self.pic = program(PIC_V, PIC_F, ("a_pos", "a_uv"))
        self.locs = {}
        self.solid, self.far, self.front, self.hudq, self.rain, self.open, self.below = (Mesh((3, 3)) for _ in range(7))
        self.gate, self.leaf = Mesh((3, 3)), (Mesh((3, 3)), Mesh((3, 3)))      # the wall before the last room, and its doors
        self.over = Mesh((3, 3))                             # roofs, for the views from outside
        self.moving, self.rise = Mesh((3, 3)), (0.0, 0.0)
        self.town, self.town_far, self.glow, self.lines = Mesh((3, 3)), Mesh((3, 3)), Mesh((3, 4)), Mesh((3, 4))
        self.box, self.lit, self.brightest, self.kept = None, 1.0, {}, {}
        self.people, self.props, self.loose = Mesh(FIG), Mesh((3, 3)), Mesh((3, 3, 3, 2, 4))
        self.glass = Mesh((3, 4)); self.bottles, self.arm_glass = Mesh((3, 3)), []
        self.arms, self.arm_mesh, self.sized, self.arm_was = [], [], {}, {}
        self.wardrobe = debug.Wardrobe(game.rom)
        self.roof, self.roof2, self.stack, self.worker, self.job = Mesh((3, 3)), Mesh((3, 3)), None, None, None
        self.t_stack = [int(t) for t in glGenTextures(8)]
        self.party = None                                    # when the fireworks began
        for t in self.t_stack:
            glBindTexture(GL_TEXTURE_2D, t)
            for k, v in ((GL_TEXTURE_MIN_FILTER, GL_LINEAR), (GL_TEXTURE_MAG_FILTER, GL_LINEAR), (GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE), (GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)): glTexParameteri(GL_TEXTURE_2D, k, v)
        self.bodies, self.grid = [], Mesh((3,)); self.grid.set(skin_grid())
        self.road, self.gritty = Mesh((3, 3)), False
        self.road_set, self.on_street, self.lobby_at = Mesh((3, 3)), False, -999
        self.floor, self.lines2, self.said, self.see = Mesh((3, 3)), Mesh((3, 4)), None, 0
        self.cells, self.shapes, self.show_letters, self.fancy, self.lit_by, self.volumes = {}, {}, False, True, None, {}
        self.shadows, self.hands, self.in_hand = Mesh((3, 4)), {}, {}
        self.arm = arm
        self.pics, self.badge = Mesh((3, 2)), Mesh((3, 3))
        self.t_tiles, self.t_pal, self.t_map, self.t_hud, self.t_sky, self.t_pic, self.t_art, self.t_fig, self.t_fine = (int(t) for t in glGenTextures(9))
        for t in (self.t_tiles, self.t_pal, self.t_map, self.t_hud, self.t_sky, self.t_pic, self.t_art, self.t_fig, self.t_fine):
            glBindTexture(GL_TEXTURE_2D, t)
            f = GL_LINEAR if t in (self.t_pic, self.t_sky) else GL_NEAREST
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, f)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, f)
            wrap = GL_REPEAT if t == self.t_sky else GL_CLAMP_TO_EDGE
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, wrap)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
        glBindTexture(GL_TEXTURE_2D, self.t_sky); s = skyline()
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 512, 96, 0, GL_RGBA, GL_UNSIGNED_BYTE, s)
        glBindTexture(GL_TEXTURE_2D, self.t_fig)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8UI, CELL_W * 6, CELL_H * 4, 0, GL_RGBA_INTEGER, GL_UNSIGNED_BYTE, np.zeros((CELL_H * 4, CELL_W * 6, 4), np.uint8))
        glBindTexture(GL_TEXTURE_2D, self.t_fine)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_R8UI, CELL_W * 6 * FINE, CELL_H * 4 * FINE, 0, GL_RED_INTEGER, GL_UNSIGNED_BYTE, None)
        self.finer = {}
        self.atlas = city.make_atlas()
        glBindTexture(GL_TEXTURE_2D, self.t_art)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, self.atlas.size, self.atlas.size, 0, GL_RGBA, GL_UNSIGNED_BYTE, self.atlas.img)
        self.map_key, self.table, self.level, self.vram_seen = None, None, None, None
        self.bank, self.seen, self.map_age, self.dark = np.zeros((4096, 8, 8), np.uint8), None, 0, np.zeros(256, bool)
        self.epoch = -1
        self._forget()

    ajar = 0.0; cam_last, arrived, sea_at, wet = 0, {}, None, 0.0
    def _forget(self): self.broke = {}; self.rolled = {}; self.frozen, self.changes, self.patch = {}, np.zeros(2048, int), None

    def _keep_art(self, now):
        """The game overwrites artwork it has finished with. Places you can still see, or walk
        back to, keep the pictures they had."""
        if self.seen is None or self.table is None or self.map_age < 150: return
        used = np.zeros(2048, bool); used[(self.table[self.table != 0xFFFF] & 0x7FF)] = True
        ids = np.flatnonzero((now != self.seen).any((1, 2)) & used)
        if not len(ids): return
        self.changes[ids] += 1
        if self.patch is None: self.patch = np.zeros(self.table.shape, np.uint16)
        reach = np.zeros(self.table.shape, bool); reach[:, :(self.g.cam[0] + self.g.width + 48) // 8] = True
        reach[self.rows:, :] = True
        for i in ids.tolist():
            at = (self.table & 0x7FF) == i
            if self.changes[i] > 2: self.patch[at] = 0; continue      # keeps changing: an animation, leave it alone
            if i in self.frozen or len(self.frozen) >= 2047: continue
            k = 2048 + len(self.frozen); self.frozen[i] = k; self.bank[k] = self.seen[i]
            self.patch[at & reach & (self.table != 0xFFFF)] = k
        self._send_map()

    def _send_map(self):
        t = np.where(self.table == 0xFFFF, 0xFFFF, self.table & 0x7FFF).astype(np.uint16)
        if self.patch is not None:                            # top bit: look in the bank of kept pictures
            t = np.where(self.patch > 0, (t & 0x7800) | (self.patch & 0x7FF) | 0x8000, t).astype(np.uint16)
        glBindTexture(GL_TEXTURE_2D, self.t_map)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_R16UI, t.shape[1], t.shape[0], 0, GL_RED_INTEGER, GL_UNSIGNED_SHORT, np.ascontiguousarray(t))

    def u(self, prog, name):
        k = (prog, name)
        if k not in self.locs: self.locs[k] = glGetUniformLocation(prog, name)
        return self.locs[k]

    # ------------ after every game tick
    def _tiles(self):
        """Send the game's pictures and colours to the graphics card."""
        g = self.g
        if self.vram_seen is None or not np.array_equal(g.vram, self.vram_seen):
            self.vram_seen = g.vram.copy()
            now = np.stack((g.vram >> 4, g.vram & 15), 1).reshape(2048, 8, 8)
            self._keep_art(now)
            self.tiles = self.seen = now; self.bank[:2048] = now
            t = self.bank.reshape(64, 64, 8, 8).swapaxes(1, 2).reshape(512, 512)
            glBindTexture(GL_TEXTURE_2D, self.t_tiles)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_R8UI, 512, 512, 0, GL_RED_INTEGER, GL_UNSIGNED_BYTE, np.ascontiguousarray(t))
        glBindTexture(GL_TEXTURE_2D, self.t_pal)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB8, 64 + len(self.wardrobe.pal), 1, 0, GL_RGB, GL_UNSIGNED_BYTE, np.concatenate((g.pal, self.wardrobe.pal)))

    def update(self, screen=False):
        g = self.g
        if screen or not g.playing:
            img = g.picture(); self.pic_size = img.shape[1], img.shape[0]
            glBindTexture(GL_TEXTURE_2D, self.t_pic)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB8, *self.pic_size, 0, GL_RGB, GL_UNSIGNED_BYTE, np.ascontiguousarray(img))
        if not g.playing:
            self._take_apart(); return
        if g.epoch != self.epoch: self.epoch = g.epoch; self.map_key = self.table = None; self._forget()
        self.map_age += 1
        level = levels.LEVELS.get(g.scene[0])
        if g.cam[0] < self.cam_last - 700: self.rolled = {}    # started again: every shutter is down
        self.cam_last = g.cam[0]
        key = (g.scene[0], id(level) if level else g.floor)
        if key != self.map_key: self._forget()
        if g.calling and g.trip == 1:                         # the original borrows colours and pictures for its police car: keep the street as it was
            self.map_age = 0; return
        self._tiles()
        self.light_of = np.zeros(256, np.int32); self.light_of[:64] = g.pal.astype(np.int32) @ np.array((77, 150, 29)) >> 8; self.light_of[64:64 + len(self.wardrobe.pal)] = self.wardrobe.pal.astype(np.int32) @ np.array((77, 150, 29)) >> 8
        self.dark = np.zeros(256, bool); self.dark[:64] = g.pal.max(1) < 60; self.dark[64:64 + len(self.wardrobe.pal)] = self.wardrobe.pal.max(1) < 60
        glow, k = float(g.pal.sum()), g.scene
        self.brightest[k] = max(self.brightest.get(k, 17500.0), glow); self.lit = min(1.0, glow / self.brightest[k] * 1.08)
        if key != self.map_key or g.tick % 12 == 0: self._load_map(level, key)
        g.street = self.street; self.wet += ((1.0 if g.storm else 1 / 3) - self.wet) * .03
        if "lift" in self.level: y = self.level["lift"] - g.lift; self.rise = (self.rise[1] if abs(y - self.rise[1]) < 20 else y, y)
        self._people(); self._hud()
        if self.level.get("backdrop"): self._backdrop()

    def _take_apart(self):
        """Split the original's screen into its layers, on another processor core."""
        if self.worker is None: self.worker = concurrent.futures.ThreadPoolExecutor(1)
        if self.job is not None:
            if not self.job.done(): return
            self.stack = self.job.result(); self.job = None
            for t, (im, *_) in zip(self.t_stack, self.stack or ()):
                glBindTexture(GL_TEXTURE_2D, t); glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
                glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, im.shape[1], im.shape[0], 0, GL_RGBA, GL_UNSIGNED_BYTE, np.ascontiguousarray(im))
        snap = screens.Snap(self.g); self.job = self.worker.submit(screens.layers, snap, snap.pic)

    def lobby(self, mvp, eye=(0, 0, 0), stand=True):
        """The intro and menus, their layers standing apart, on a rooftop in the night."""
        if stand:                                            # a fresh toss each time the intro comes up: the roof, or the street
            if not 0 <= self.g.tick - self.lobby_at <= 60: self.on_street = random.random() < .5
            self.lobby_at = self.g.tick
        roof = (self.road_set if self.on_street else self.roof) if stand else self.roof2
        if not roof.n: roof.set(lobby.street(self.atlas) if stand and self.on_street else lobby.build(self.atlas, stand))
        glDisable(GL_CULL_FACE); glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST)
        rows, level, self.level, lit, self.lit = [], self.level, dict(fog=(5, 7, 20), fog_at=(500, 2300)), self.lit, 1.0
        by, self.lit_by = self.lit_by, None
        for k in range(32):
            p, q = ((eye[0] + math.cos(a) * 900, eye[2] + math.sin(a) * 900) for a in (k * math.pi / 16, (k + 1) * math.pi / 16))
            rows += [(p[0], 520, p[1], k / 16, 0), (q[0], 520, q[1], (k + 1) / 16, 0), (q[0], -160, q[1], (k + 1) / 16, 1), (p[0], -160, p[1], k / 16, 1)]
        self._common(self.pic, mvp, eye); glBindTexture(GL_TEXTURE_2D, self.t_sky); self.pics.set(rows); self.pics.draw()
        glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); self._common(self.city, mvp, eye); roof.draw()
        self.level, self.lit_by, self.lit = level, by, lit
        if not stand: return
        self._common(self.pic, mvp, eye); glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE)
        for t, (_, near, big, cx, cy) in zip(self.t_stack, self.stack) if self.stack else ((self.t_pic, (0, 1.0, 1, 0, 0)),):
            w, h, z = lobby.WIDE / 2 * near, lobby.TALL / 2 * near, -lobby.FAR * near      # from where you stand they line up exactly
            glBindTexture(GL_TEXTURE_2D, t); x0, x1, y0, y1 = ((q - c) * big + c for q, c in ((0, cx), (1, cx), (0, cy), (1, cy)))
            self.pics.set([(w * (2 * x0 - 1), h * (1 - 2 * y0), z, 0, 0), (w * (2 * x1 - 1), h * (1 - 2 * y0), z, 1, 0), (w * (2 * x1 - 1), h * (1 - 2 * y1), z, 1, 1), (w * (2 * x0 - 1), h * (1 - 2 * y1), z, 0, 1)]); self.pics.draw()
        glDisable(GL_BLEND)
        if self.party is not None: self._party(mvp)

    def celebrate(self): self.party = self.g.tick

    def _party(self, mvp):
        """The cheats have been unlocked: fireworks, and the message in front of them."""
        t = (self.g.tick - self.party) / 60
        if not 0 <= t < lobby.PARTY: self.party = None; return
        big, clear = lobby.news(t); w, h, z = lobby.WIDE / 2 * .64, lobby.TALL / 2 * .64, -lobby.FAR * .64
        self.draw_flat(mvp, [(-w, h, z, 0, 0, 0, .8 * clear), (w, h, z, 0, 0, 0, .8 * clear), (w, -h, z, 0, 0, 0, .8 * clear), (-w, -h, z, 0, 0, 0, .8 * clear)], True, True)
        glDisable(GL_DEPTH_TEST); glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE, GL_ZERO, GL_ONE)
        self._common(self.flat, mvp, (0, 0, 0)); self.lines.set(lobby.fireworks(t)); self.lines.draw(); glDisable(GL_BLEND)
        out = []
        for dx, dy, c, z in ((.7, -.7, (.25, .02, .30), -92.5), (0, 0, (1, .93, .45), -92)):       # its shadow, then the letters
            for j, line in enumerate(lobby.NEWS):
                s = (.62, .52)[j] * big; col = c if j == 0 or c[0] < .5 else (1, 1, 1)
                for x0, y0, x1, y1 in font.strokes(-len(line) * 4 + 1.5, (-11, 4)[j], line):
                    q = [((x + dx) * s, (-y + dy) * s, z, *col, clear) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; out += q
        self.draw_flat(mvp, out, True, True)

    def _load_map(self, level, key):
        table, rows = self.g.level_map()
        if table is None:
            if self.table is not None: return
            table, rows = np.full((60, 64), 0xFFFF, np.uint16), 30
        table = table.copy(); table[:4][:rows] = 0xFFFF       # behind the status bar
        if level and level.get("poster"):                    # the game sticks a flapping corner on each poster; ours have it for good
            for r, c in zip(*np.nonzero(table[:rows] == table[9, 157])): table[r:r + 3, c - 1] = 0x611E, 0x6121, 0x6122
        if level and level.get("palms"):                     # flat pieces of palm trees give way to clean fence and sand; ours are real
            table[4:12] = 0xFFFF
            for x in level["palms"]:
                for c in range((x - 16) // 8, (x + 40) // 8):
                    if 0 <= c < table.shape[1]: table[12:20, c] = table[12:20, 76 + c % 2]
        for r0, r1, c, d in level.get("patched", ()) if level else ():
            if c < table.shape[1]: table[r0:r1, c] = table[r0:r1, d]
        for r0, r1, a, b in level.get("cleared", ()) if level else (): table[r0:r1, a // 8:b // 8] = 0xFFFF       # flat drawings of things that are real objects now
        same = self.table is not None and table.shape == self.table.shape and np.array_equal(table, self.table)
        if same and key == self.map_key: return
        if self.table is None or table.shape != self.table.shape or key != self.map_key: self.patch, self.map_age = None, 0
        self.table, self.rows, self.map_key = table, rows, key
        self._send_map()
        self.level = level or levels.plain(self.g.scene[0], self.g.floor, table.shape[1] * 8)
        blank = (table[::32, ::32] == 0xFFFF).tobytes()
        if (key, blank) != self.kept.get("now"):              # the shape only changes with the place
            made = self.kept.get((key, blank))
            if made is None:
                made = [np.array(m, np.float32).reshape(-1, 6) for m in build(self.level, table[:rows], rows, self._layer_pixels(table[rows:]))]
                *town, lamps = city.build(self.level, self.atlas, line_at, ZS) if "city" in self.level else ([], [], [], [], [], [], [], [])
                town = [np.array(m, np.float32) for m in town]; q = town[0].reshape(-1, 4, 6); under = q[:, :, 1].min(1) < -20       # what lies below street level
                made += [q[under].reshape(-1, 6), q[~under].reshape(-1, 6), *town[1:]]
                made.append(self._trace(self.level, lamps))
                if level: self.kept[key, blank] = made
            self.see = .4 if self.level.get("see_through") else 0
            for mesh, data in zip((self.solid, self.far, self.front, self.floor, self.open, self.below, self.town, self.town_far, self.glow, self.road, self.moving, self.over, self.gate), made): mesh.set(data)
            self.lit_by = made[-1]
            self.kept["now"] = (key, blank)

    def _trace(self, level, lamps):
        """Load (or work out) the light for this place and put it on the graphics card."""
        if "light" not in level: return None
        lamps = list(lamps) + [tuple(l) for l in level.get("lamps", ())]
        for x0, x1, h0, h1, col, power in level.get("glow", ()):        # signs and windows in the original art
            x = (x0 + x1) / 2; f = line_at(level["wall"], x) * ZS
            lamps.append((x, (h0 + h1) / 2, f + 10, 0, 0, 1, *(c / 255 for c in col), power * (x1 - x0) * (h1 - h0)))
        lo, lit, way = light.load(level["light"], level, lamps, line_at, ZS)
        texs = [int(t) for t in glGenTextures(2)]
        for t, d in zip(texs, (lit, way)):
            glBindTexture(GL_TEXTURE_3D, t)
            for k, v in ((GL_TEXTURE_MIN_FILTER, GL_LINEAR), (GL_TEXTURE_MAG_FILTER, GL_LINEAR), (GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE),
                         (GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE), (GL_TEXTURE_WRAP_R, GL_CLAMP_TO_EDGE)): glTexParameteri(GL_TEXTURE_3D, k, v)
            glTexImage3D(GL_TEXTURE_3D, 0, GL_RGB16F, d.shape[0], d.shape[1], d.shape[2], 0, GL_RGB, GL_FLOAT,
                         np.ascontiguousarray(d.transpose(2, 1, 0, 3).astype(np.float32)))
        glBindTexture(GL_TEXTURE_3D, 0)
        return texs[0], texs[1], lo, level.get("ambient", (.4, .4, .45)), level.get("gain", 1.0)

    def street(self, x):
        """Where people can stand at x, as (nearest the wall, nearest you); None: the ends of the map."""
        if x is None: return self.level["wall"][0][0] + 30, self.level["wall"][-1][0] - 24
        return self.level["reach"]

    def _layer_pixels(self, table):
        """The second layer as one picture of colour numbers, to see where things are."""
        t = self.tiles[table & 0x7FF].copy(); f = (table & 0x800) > 0; t[f] = t[f][:, :, ::-1]; f = (table & 0x1000) > 0; t[f] = t[f][:, ::-1]
        t[table == 0xFFFF] = 0
        return t.transpose(0, 2, 1, 3).reshape(table.shape[0] * 8, table.shape[1] * 8)

    def _backdrop(self):
        """What is far behind the street in rounds without their own 3D entry: each strip of the
        original's back layer slides at its own speed, as it always did."""
        g = self.g; z = self.level["wall"][0][1] * ZS - 170; base, f = self.rows * 8, self.level["wall"][0][1]
        cx, out, big = g.cam[0] + g.width / 2, [], 1.9
        for y0, tall, x in g.strips:
            top, low = (f - y0) * big, (f - y0 - tall) * big
            if top <= 0: continue
            u = x + g.width / 2
            for k in range(-4, 4):                           # the map repeats, so wrap each slice inside it
                wide = 320; a = u + k * wide; m = self.table.shape[1] * 8; a0 = a % m; n = min(wide, m - a0)
                out += [(cx + k * wide * big, top, z, a0, base + y0, 1.2), (cx + (k * wide + n) * big, top, z, a0 + n, base + y0, 1.2),
                        (cx + (k * wide + n) * big, max(low, -20), z, a0 + n, base + y0 + min(tall, (top + 20) / big), 1.2), (cx + k * wide * big, max(low, -20), z, a0, base + y0 + min(tall, (top + 20) / big), 1.2)]
        self.far.set(out); self.front.set([])

    @staticmethod
    def _piece(p):
        x, y, w, h, attr = p
        W, H = w * 8, h * 8
        l, r = (W, 0) if attr & 0x800 else (0, W)
        t, b = (H, 0) if attr & 0x1000 else (0, H)
        return x, y, W, H, ((l, t), (r, t), (r, b), (l, b)), (attr & 0x67FF, w, h)

    def _cell(self, slot, picture, soft=False, kind=0):
        """Put a fighter's picture on the graphics card, if it changed. Returns its corner."""
        got = self.cells.get(slot)
        if got is None:
            used = {c[0] for c in self.cells.values()}
            free = next((k for k in range(CELLS) if k not in used), None)
            if free is None: return None
            got = self.cells[slot] = [free, None]
        x, y = got[0] % 6 * CELL_W, got[0] // 6 * CELL_H
        mark = picture.tobytes()
        if got[1] != mark:
            got[1] = mark
            made = self.finer.get((mark, picture.shape, soft))
            if made is None:                                  # each pose is only worked out once
                if soft: made = solid.skin(picture, self.dark, CELL_H, CELL_W), faces.improve(kind, picture, solid.sharper(picture, self.light_of))
                else: im = np.zeros((CELL_H, CELL_W, 4), np.uint8); H, W = picture.shape; im[:H, :W, 0] = picture; im[:H, :W, 1] = solid.relief(picture, self.dark); made = im, None
                if len(self.finer) > 500: self.finer.clear()
                self.finer[mark, picture.shape, soft] = made
            im, fine = made
            if fine is not None:
                glBindTexture(GL_TEXTURE_2D, self.t_fine); glTexSubImage2D(GL_TEXTURE_2D, 0, x * FINE, y * FINE, fine.shape[1], fine.shape[0], GL_RED_INTEGER, GL_UNSIGNED_BYTE, np.ascontiguousarray(fine))
            glBindTexture(GL_TEXTURE_2D, self.t_fig)
            glTexSubImage2D(GL_TEXTURE_2D, 0, x, y, CELL_W, CELL_H, GL_RGBA_INTEGER, GL_UNSIGNED_BYTE, im)
        return x, y

    def _picture(self, t):
        """How something looks now; guests from other rounds bring their own pictures and colours."""
        g = self.g; who = g.guests.get(t.slot) or (debug.PARTS.get(t.kind) if g.guests else None)
        if not who or who not in g.guests.values(): return solid.compose(self.tiles, t.pieces)
        im, x, y = solid.compose(self.wardrobe.tiles(who) if debug.WHO[who][1] else self.tiles, t.pieces)
        return np.where(im > 0, (im & 15) + self.wardrobe.row[who], 0).astype(np.uint8), x, y

    def _leaves(self):
        """Round 8's double door: shut until the original sends you on to the boss, and shut again behind you."""
        g = self.g; me = g.player; want = 1.0 if g.scene[1] >= 6 and me and me.x > 400 else 0.0
        self.ajar = want if abs(self.ajar - want) < .025 else self.ajar + (.02 if want > self.ajar else -.02); both = []
        (ax, az), (bx, bz) = self.level["leaves"]; n = math.hypot(bx - ax, bz - az); w = n / 2 - .4; base = math.atan2(bz - az, bx - ax); swing = self.ajar * self.ajar * (3 - 2 * self.ajar) * 1.6; tall = levels.DOOR8
        for hx, hz, a in ((ax, az, base + swing), (bx, bz, base + math.pi - swing)):
            c, s = math.cos(a), math.sin(a); out = []
            def slab(d0, d1, y0, y1, o0, o1, pic, sh):       # a box in the leaf's own terms: along it, up it, out of it
                x, y, pw, ph = self.atlas.at[pic]; at = lambda d, o: (hx + c * d - s * o, hz + s * d + c * o)
                for (p, q), k in ((((d0, o1), (d1, o1)), 1), (((d1, o0), (d0, o0)), 1), (((d0, o0), (d0, o1)), .8), (((d1, o1), (d1, o0)), .8)):
                    (px, pz), (qx, qz) = at(*p), at(*q); out.extend([(px, y1, pz, x, y, sh * k), (qx, y1, qz, x + pw, y, sh * k), (qx, y0, qz, x + pw, y + ph, sh * k), (px, y0, pz, x, y + ph, sh * k)])
                for h, k in ((y1, 1.15), (y0, .6)): out.extend([(*(lambda e: (e[0], h, e[1]))(at(d, o)), x + 1 + 2 * (d > d0), y + 1 + 2 * (o > o0), sh * k) for d, o in ((d0, o0), (d1, o0), (d1, o1), (d0, o1))])
            slab(0, w, 0, tall, -2, 2, "g_leaf", 1); mid = (w - 6) / 2
            for f in (-1, 1):
                side = lambda a, b: (min(f * a, f * b), max(f * a, f * b))
                for d0, d1 in ((5, mid - 1), (mid + 4, w - 11)):
                    for y0, y1 in ((9, 42), (50, tall - 8)): slab(d0, d1, y0, y1, *side(2, 2.9), "g_mould", 1); slab(d0 + 2.5, d1 - 2.5, y0 + 2.5, y1 - 2.5, *side(2.9, 3.4), "g_panel", 1.1)
                slab(1, w - 1, 1.5, 6.5, *side(2, 2.8), "g_mould", 1.1); slab(w - 7.5, w - 3, 38, 60, *side(2, 2.9), "g_gild", 1.2); slab(w - 6.2, w - 4.2, 41, 57, *side(4.6, 6.4), "g_gild", 1.6)
                for y in (41, 55): slab(w - 6.2, w - 4.2, y, y + 2, *side(2.6, 5), "g_gild", 1.4)
            both.append(np.array(out, np.float32))
        return both

    def _shutters(self):
        """Roller shutters: shut until the game rolls them up. It only has them while they are near the screen; you can see further."""
        out = []
        for X in self.level.get("shutters", ()) + self.level.get("shut", ()):
            slabs = [t.height for t in self.g.things if t.kind == 0x54 and abs(t.x - X) < 8]
            if slabs: self.rolled[X] = max(0.0, min(slabs) - 34)
            low = self.rolled.get(X, 0.0) + 1; z = line_at(self.level["wall"], X) * ZS - 3; x, y, w, h = self.atlas.at["shutter"]; top = 81 - low
            for zz, sh in ((z, .95), (z - 3, .6)): out += [(X, 81, zz, x, y + h - top, sh), (X + 64, 81, zz, x + w, y + h - top, sh), (X + 64, low, zz, x + w, y + h, sh), (X, low, zz, x, y + h, sh)]
            out += [(X, low, z - 3, x, y + h - 3, .5), (X + 64, low, z - 3, x + w, y + h - 3, .5), (X + 64, low, z, x + w, y + h, .5), (X, low, z, x, y + h, .5)]
        return [np.array(out, np.float32)] if out else []

    def _people(self):
        g = self.g
        cx, cy = g.cam
        rows, made, glass, shade, bottles = [], [], [], [], []; self.bodies, self.arms = [], []
        for slot in [k for k in self.cells if k not in {t.slot for t in g.things}]: del self.cells[slot]
        for slot in [k for k in self.arrived if k not in {t.slot for t in g.things}]: del self.arrived[slot]
        for t in g.things:
            if t.slot != 0xB800 and not t.pieces: continue
            me = t.slot == 0xB800
            if t.kind in solid.HIDDEN: continue
            behind = 0
            at, was = ((q[0], behind, (q[2] + behind) * ZS + min(behind, 3)) for q in (t.pos, t.prev))
            if "lift" in self.level and t.foe:                 # they walk out of the tower's door, not out of thin air
                age = self.arrived.setdefault(t.slot, (g.tick, t.x < 775))
                if age[1] and g.tick - age[0] < 26: n = g.tick - age[0]; a, b = (LURK * .8 * max(0, 1 - v / 25) for v in (n, max(0, n - 1))); at, was = (at[0] - a, at[1], at[2] - a), (was[0] - b, was[1], was[2] - b)
            if self.g.lurking(t): at, was = ((q[0], -q[1], q[2] * ZS - LURK * min(1, q[1] / 18)) for q in (t.pos, t.prev if t.prev[1] <= 18 else t.pos))      # in the garage, and out of it
            if t.kind == 0x54 and self.level.get("shutters") or t.kind in self.level.get("hide", ()): continue             # see _shutters
            thing = t.kind in solid.ROUND or t.kind in solid.BLOCK
            if t.kind in solid.ON_WALL: at, was = ((q[0], q[1] - q[2] + line_at(self.level["wall"], t.x), line_at(self.level["wall"], t.x) * ZS - 3) for q in (t.pos, t.prev))
            edge = min(t.x - cx, cx + g.width - t.x)
            whole = edge > 44
            up, frame = max(0.0, t.height), g.w(t.slot + 8) & 0xFFFD
            if t.kind in props.WEAPONS and t.pieces and up >= 3:          # held or flying: laid over the original picture, turning with whoever holds it
                im, x0, y0 = solid.compose(self.tiles, t.pieces)
                holder = next((q for q in g.things if q.slot == g.holder(t.slot)), t)
                kind = g.looks(t); mark = kind, im.tobytes(), im.shape
                if (im > 0).sum() < 6: continue
                if mark not in self.sized: self.sized[mark] = props.measure(t.kind, im, g.pal)
                grip, tip = (np.array((x0 + cx - holder.x + q[0], holder.ground - (y0 + cy) - q[1])) for q in self.sized[mark][:2]); you = holder.slot == 0xB800; now = tuple(props.wielded(a, kind, grip, tip, self.sized[mark][2]) for a in (self.atlas, None))
                # your own picture is streamed in and shows a tick late: so does what you hold, or it would jump out of your hand
                late = self.arm_was.get(t.slot); self.arm_was[t.slot] = (g.tick, t.kind, now) if you else None
                if you and late and late[1] == t.kind and 0 <= g.tick - late[0] <= 2: now = late[2]
                self.arms.append((you, holder, now)); continue
            if t.kind == 0x14 and self.level.get("drip"):       # water: from the mouth of the real pipe, down past the wall
                stage = min(3, max(0, (t.pieces[0][4] & 0x7FF) - 0xDE)); model = props.drip(self.atlas, stage, max(2, up - 16 - 5)).copy()
                model[:, 0] += t.x + 4; model[:, 2] += line_at(self.level["wall"], t.x) * ZS + 7; made.append(model); continue
            if t.kind == 0x43 and self.level.get("presses"): continue       # the rest of a press's rods: part of the one below
            if t.kind == 0x11 and not g.w(t.slot) & 0x10 and g.w(t.slot + 0x30) >> 8 >= 3:      # a phone box that has been hit: it flies off, flashing
                since, way = self.broke.setdefault(t.slot, (g.tick, -1 if g.player and g.player.x > t.x else 1)); n = g.tick - since
                if n % 6 < 3:
                    model = props.shape(self.atlas, 0x11, True).copy(); half = model[:, 1].max() / 2; a = -way * n * .11; k = min(1.0, n / 36)
                    x, y = model[:, 0].copy(), model[:, 1] - half
                    model[:, 0] = x * math.cos(a) - y * math.sin(a) + t.x + way * n * 2.6; model[:, 1] = x * math.sin(a) + y * math.cos(a) + half + 150 * k * (1 - k) + 10 * k; model[:, 2] += t.ground * ZS
                    made.append(model)
                continue
            self.broke.pop(t.slot, None)
            debris = g.w(t.slot) & 0x10 and t.kind in BROKEN_OFF        # splinters are only ever their own picture
            model = None if t.foe or me or debris or not t.pieces else props.shape(self.atlas, g.looks(t), frame == 0 or t.kind in props.WEAPONS)
            if t.kind == 0x42 and self.level.get("presses"):
                model = props.press(self.atlas, up).copy(); model[:, 0] += t.x; model[:, 1] += up; model[:, 2] += t.ground * ZS; made.append(model)
                shade += [((t.x + dx, 0, t.ground + dz / ZS), 26, .75 - up / 400, False) for dx, dz in places.PLATES]; continue
            if model is not None:                             # phone box, weapons, food: proper models
                x0 = min(p[0] for p in t.pieces); x1 = max(p[0] + p[2] * 8 for p in t.pieces); X = (x0 + x1) / 2 + cx
                model[:, 0] += X; model[:, 1] += up; model[:, 2] += t.ground * ZS
                if t.kind == 0x11: glass += props.panes(X, t.ground * ZS, up)
                if t.kind == 0x09: clear = props.shape(None, g.looks(t), True); clear[:, :3] += X, up, t.ground * ZS; bottles.append(clear)
                made.append(model); shade.append(((X, 0, t.ground), min(30, float(np.ptp(model[:, 0])) / 2 + 3), .6, False))
                continue
            if thing:                                         # bins, tables, machines: real shapes
                known = self.shapes.get((t.slot, t.kind))
                if t.pieces and (whole or known is None):
                    im, x0, y0 = solid.compose(self.tiles, t.pieces)
                    if known is None or known[0] != im.tobytes():
                        cols = np.flatnonzero((im > 0).any(0))
                        if len(cols):
                            if t.kind in solid.ROUND: mid = (cols[0] + cols[-1] + 1) / 2; v = solid.lathe(im, mid)
                            else: mid = (cols[0] + cols[-1] + 1) / 2; v = solid.block(im, mid, solid.BLOCK[t.kind])
                            known = self.shapes[t.slot, t.kind] = (im.tobytes(), im, v, x0 + mid + cx - t.x, t.ground - t.height - (y0 + cy) - im.shape[0])
                if known is None: continue
                _, im, v, dx, dy = known
                cell = self._cell(t.slot, im)
                if cell is None: continue
                q = np.empty((len(v), 19), np.float32)
                q[:, :3], q[:, 3:6] = at, was
                q[:, 6], q[:, 7], q[:, 8] = v[:, 0] + dx, v[:, 1] + max(0, dy + t.height) * (t.kind not in solid.ON_WALL) + (t.kind in solid.ON_WALL) * dy, v[:, 2]
                q[:, 9:11], q[:, 11:14] = v[:, 3:5], v[:, 5:8]
                q[:, 14:18], q[:, 18] = (*cell, 1, 0), 1
                rows.append(q); r = min(34, (v[:, 0].max() - v[:, 0].min()) / 2 + 4)
                if t.kind not in solid.ON_WALL: shade.append((t.pos, r, .6, False))
                continue
            fade, known = 1.0, self.shapes.get((t.slot, t.kind))
            if me or t.sure or edge > 60:
                if not t.pieces: continue
                im, x0, y0 = self._picture(t)
                if not t.sure and not me: self.shapes[t.slot, t.kind] = (im, x0 + cx - t.x, t.ground - t.height - (y0 + cy))
            elif known and len(known) == 3:      # bosses just out of shot
                im, dx, dy = known; x0, y0 = dx - cx + t.x, t.ground - t.height - dy - cy
            else:
                if not t.pieces: continue
                fade = max(0.0, min(1.0, (edge + 24) / 40)); im, x0, y0 = self._picture(t)
            cell = self._cell(t.slot, im, True, t.kind)
            if cell is None: continue
            H, W = im.shape; dx, top = x0 + cx - t.x, t.ground - (y0 + cy)
            flash = t.kind in solid.EFFECT and not me
            self.bodies.append((me, at, was, (dx, top, 0), (*cell, 0, 0), W, H, (.6, .6) if flash else (BULGE * .94, BULGE * .66) if t.kind in WOMEN or (g.hero if me else g.partner if t.slot == 0xB880 else 0) == 2 else (BULGE * 1.32, BULGE * .82), fade, t.kind == 0x0E or t.kind == 0x49, t.kind == 0x49))
            if flash: continue
            if not behind: shade.append(((at[0], 0, at[2] / ZS), 15, .55 * fade * max(.3, 1 - t.height / 160), me))
        for f in g.flying:                                    # what you threw, turning over as it goes
            model = props.shape(self.atlas, f["item"]["look"], True)
            if model is None: model = props.shape(self.atlas, 0x3F, True)
            model = model.copy(); half = (model[:, 1].max() + model[:, 1].min()) / 2; a = f["age"] * .75
            x, y = model[:, 0].copy(), model[:, 1] - half
            model[:, 0] = x * math.cos(a) - y * math.sin(a) + f["x"]; model[:, 1] = x * math.sin(a) + y * math.cos(a) + f["up"] + 4; model[:, 2] += f["ground"] * ZS
            made.append(model); shade.append(((f["x"], 0, f["ground"]), 12, .5, False))
        made += self._shutters()
        for mesh, rows_ in zip(self.leaf, self._leaves() if "leaves" in self.level else ()): mesh.set(rows_)
        if "belts" in self.level: made.append(places.belts(self.level, self.atlas, g.tick, (g.cam[0] - 1100, g.cam[0] + 1500)))
        self.people.set(np.concatenate(rows) if rows else np.zeros((0, 19)))
        self.props.set(np.concatenate(made) if made else np.zeros((0, 6))); self.glass.set(glass); self.bottles.set(np.concatenate(bottles) if bottles else [])
        while len(self.arm_mesh) < len(self.arms): self.arm_mesh.append(Mesh((3, 3))); self.arm_glass.append(Mesh((3, 3)))
        for m, c, (*_, rows_) in zip(self.arm_mesh, self.arm_glass, self.arms): m.set(rows_[0]); c.set(rows_[1])
        s = []
        for (x, h, y), r, al, me in shade:
            z = y * ZS
            for k in range(12):
                a0, a1 = k * math.pi / 6, (k + 1) * math.pi / 6
                s += [(x, .4, z, 0, 0, 0, al), (x, .4, z, 0, 0, 0, al),
                      (x + math.cos(a0) * r, .4, z + math.sin(a0) * r * .6, 0, 0, 0, al * .1),
                      (x + math.cos(a1) * r, .4, z + math.sin(a1) * r * .6, 0, 0, 0, al * .1)]
        self.shadows.set(s)

    def _hud(self):
        g = self.g
        t = g.hud()
        glBindTexture(GL_TEXTURE_2D, self.t_hud)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_R16UI, t.shape[1], t.shape[0], 0, GL_RED_INTEGER, GL_UNSIGNED_SHORT, np.ascontiguousarray(t))
        w, h = g.width, t.shape[0] * 8
        self.hudq.set([(0, 0, 0, 0, 0, 1), (w, 0, 0, w, 0, 1), (w, -h, 0, w, h, 1), (0, -h, 0, 0, h, 1)])
        rows = []
        for p in reversed(g.loose + (g.letters if self.show_letters else [])):
            x, y, W, H, px, info = self._piece(p)
            for (ox, oy), uv in zip(((x, -y), (x + W, -y), (x + W, -y - H), (x, -y - H)), px):
                rows.append((0, 0, 0, 0, 0, 0, ox, oy, 0, *uv, *info, 1))
        self.loose.set(rows)

    # ------------ drawing
    def _bottles(self, mesh, mvp, model=np.eye(4), lit=.9):
        """Things made of glass, the far side first. Blending must be on, and the rest drawn already."""
        if not mesh.n: return
        p = self.pane; self._common(p, mvp, None); m = mvp[[0, 1, 3]]
        glUniformMatrix4fv(self.u(p, "u_model"), 1, GL_TRUE, np.asarray(model, np.float32)); glUniform3f(self.u(p, "u_eye"), *np.linalg.solve(m[:, :3], -m[:, 3])); glUniform1f(self.u(p, "u_lit"), lit)
        for far in (1, 0): glUniform1f(self.u(p, "u_far"), far); mesh.draw()

    def _common(self, prog, mvp, eye):
        glUseProgram(prog)
        glUniformMatrix4fv(self.u(prog, "u_mvp"), 1, GL_TRUE, mvp.astype(np.float32))
        glUniform1f(self.u(prog, "u_linear"), float(self.linear))
        lo, hi = self.box or ((0, 0, 0), (0, 0, 0))
        if prog != self.pic: glUniform3f(self.u(prog, "u_lo"), *lo); glUniform3f(self.u(prog, "u_hi"), *hi)
        if prog in (self.world, self.city): glUniformMatrix4fv(self.u(prog, "u_model"), 1, GL_TRUE, np.eye(4, dtype=np.float32))
        if prog == self.flat: glUniform4f(self.u(prog, "u_tint"), 1, 1, 1, 1)
        if prog == self.city:
            glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, self.t_art); glUniform1i(self.u(prog, "u_art"), 0)
            glUniform1f(self.u(prog, "u_time"), self.g.tick / 60 % 1000); glUniform1f(self.u(prog, "u_lit"), self.lit)
        if prog in (self.world, self.city, self.fig, self.skin):
            on = self.lit_by is not None and self.level is not None
            glUniform1f(self.u(prog, "u_gi"), float(on))
            if on:
                a, b, lo, amb, gain = self.lit_by
                for i, (n, t) in enumerate((("u_light", a), ("u_way", b))):
                    glActiveTexture(GL_TEXTURE4 + i); glBindTexture(GL_TEXTURE_3D, t)
                glActiveTexture(GL_TEXTURE0)
                glUniform3f(self.u(prog, "u_llo"), *lo); glUniform3f(self.u(prog, "u_lstep"), *light.STEP)
                glUniform3f(self.u(prog, "u_amb"), *amb); glUniform1f(self.u(prog, "u_gain"), gain)
            glUniform1i(self.u(prog, "u_light"), 4); glUniform1i(self.u(prog, "u_way"), 5)
            if prog not in (self.fig, self.skin): glUniform1f(self.u(prog, "u_gloss"), 0); glUniform1f(self.u(prog, "u_grit"), float(self.gritty))
            if prog == self.world: glUniform1f(self.u(prog, "u_gleam"), 1)
            if prog in (self.fig, self.skin):
                glUniform1f(self.u(prog, "u_floor"), .42 if on else 1)
                for i, (n, t) in enumerate((("u_fig", self.t_fig), ("u_pal", self.t_pal), ("u_fine", self.t_fine))):
                    glActiveTexture(GL_TEXTURE0 + i); glBindTexture(GL_TEXTURE_2D, t); glUniform1i(self.u(prog, n), i)
                glActiveTexture(GL_TEXTURE0)
        if prog in (self.world, self.sprite, self.city, self.fig, self.skin):
            if prog in (self.world, self.sprite):
              for i, (n, t) in enumerate((("u_tiles", self.t_tiles), ("u_pal", self.t_pal))):
                glActiveTexture(GL_TEXTURE0 + i); glBindTexture(GL_TEXTURE_2D, t); glUniform1i(self.u(prog, n), i)
            glActiveTexture(GL_TEXTURE0)
            glUniform3f(self.u(prog, "u_eye"), *eye)
            fog, at = (self.level["fog"], self.level["fog_at"]) if self.level and not self.box else ((0, 0, 0), (1e6, 2e6))
            glUniform3f(self.u(prog, "u_fog"), *(c / 255 for c in fog)); glUniform2f(self.u(prog, "u_range"), *at)

    def _map(self, tex, cut, wrap=(0, 0, 0, 0)):
        p = self.world
        glActiveTexture(GL_TEXTURE2); glBindTexture(GL_TEXTURE_2D, tex); glUniform1i(self.u(p, "u_map"), 2)
        glActiveTexture(GL_TEXTURE0)
        glUniform1f(self.u(p, "u_cut"), cut); glUniform4f(self.u(p, "u_wrap"), *wrap)
        glUniform3f(self.u(p, "u_back"), *(c / 255 for c in self.g.backdrop.tolist()))

    def clear(self, colour=None, alpha=1):
        c = colour if colour else self.level["sky"] if self.g.playing and self.level else (0, 0, 0)
        c = [(v / 255) ** (2.2 if self.linear else 1) for v in c]
        glDepthMask(True); glClearColor(*c, alpha); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    def scene(self, mvp, eye, t, show_me):
        """The level and everyone in it. eye is in game space; t is how far we are
        between two game ticks."""
        glDisable(GL_CULL_FACE); glDisable(GL_BLEND); self.gritty = True
        if self.level["skyline"] and not self.box:
            glDisable(GL_DEPTH_TEST)
            rows, art = [], self.level.get("scene"); turns = 32 if art else 16
            for k in range(32):
                a0, a1 = k * math.pi / 16, (k + 1) * math.pi / 16
                p0, p1 = ((eye[0] + math.cos(a) * 900, eye[2] + math.sin(a) * 900) for a in (a0, a1))
                rows += [(p0[0], 620, p0[1], k / turns, 0), (p1[0], 620, p1[1], (k + 1) / turns, 0),
                         (p1[0], -60, p1[1], (k + 1) / turns, 1), (p0[0], -60, p0[1], k / turns, 1)]
            self._common(self.pic, mvp, eye); glBindTexture(GL_TEXTURE_2D, self._dome(art) if art else self._dusk() if self.level.get("dusk") else self.t_sky)
            self.pics.set(rows); self.pics.draw()
        glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL)
        gloss = self.level.get("gloss", 0) if self.fancy and not self.box else 0
        if gloss:                                             # the world upside down, seen through the wet ground
            flip = np.diag([1, -1, 1, 1.0])
            self._solids(mvp @ flip, (eye[0], -eye[1], eye[2]), t, True, not show_me, True); glClear(GL_DEPTH_BUFFER_BIT)      # the mirror image only colours the floor: nothing real may lose to it
            glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE)
        self._common(self.world, mvp, eye); self._map(self.t_map, .5 if self.level.get("holes") else 0)
        glUniform1f(self.u(self.world, "u_gloss"), gloss); glUniform3f(self.u(self.world, "u_tone"), *self.level.get("tone", (0, 0, 0)))
        self.floor.draw(); glUniform1f(self.u(self.world, "u_gloss"), 0); glUniform3f(self.u(self.world, "u_tone"), 0, 0, 0)
        if self.road.n:
            self._common(self.city, mvp, eye); glUniform1f(self.u(self.city, "u_gloss"), gloss * .85); self.road.draw()
        if self.level.get("sea"): self._sea(mvp, eye, t)
        glDisable(GL_BLEND)
        self._solids(mvp, eye, t, show_me, not show_me)
        glEnable(GL_BLEND); glDepthMask(False)
        self._common(self.flat, mvp, eye)
        if self.glow.n:                                       # neon light spilling onto the walls
            glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE, GL_ZERO, GL_ONE)
            near = show_me and self.level.get("near_glow")      # seen from the open side, the lamps on that side aren't drawn, so neither is their glow
            if near: low, high = self.box or ((-1e6,) * 3, (1e6,) * 3); glUniform3f(self.u(self.flat, "u_lo"), *low); glUniform3f(self.u(self.flat, "u_hi"), *high[:2], near)
            glUniform4f(self.u(self.flat, "u_tint"), *(self.lit,) * 4); self.glow.draw()
            if near: low, high = self.box or ((0,) * 3, (0,) * 3); glUniform3f(self.u(self.flat, "u_lo"), *low); glUniform3f(self.u(self.flat, "u_hi"), *high)
            glUniform4f(self.u(self.flat, "u_tint"), 1, 1, 1, 1)
        glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); self.shadows.draw(); self.glass.draw(); self._bottles(self.bottles, mvp)
        for _, clear, model in self._held(eye, t, show_me): self._bottles(clear, mvp, model)
        glDepthMask(True); glDisable(GL_BLEND)
        self.gritty = False
        if self.level.get("rain") and not self.box: self._rain(mvp, eye, t, show_me)

    def _dome(self, kind):
        if kind not in self.domes:
            t = self.domes[kind] = int(glGenTextures(1)); im = scenes.sky(kind); glBindTexture(GL_TEXTURE_2D, t)
            for k, v in ((GL_TEXTURE_MIN_FILTER, GL_LINEAR), (GL_TEXTURE_MAG_FILTER, GL_LINEAR), (GL_TEXTURE_WRAP_S, GL_REPEAT), (GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)): glTexParameteri(GL_TEXTURE_2D, k, v)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, im.shape[1], im.shape[0], 0, GL_RGBA, GL_UNSIGNED_BYTE, im)
        return self.domes[kind]

    def _dusk(self):
        if "dusk" not in self.domes:
            t = self.domes["dusk"] = int(glGenTextures(1)); im = skyline(True); glBindTexture(GL_TEXTURE_2D, t)
            for k, v in ((GL_TEXTURE_MIN_FILTER, GL_LINEAR), (GL_TEXTURE_MAG_FILTER, GL_LINEAR), (GL_TEXTURE_WRAP_S, GL_REPEAT), (GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)): glTexParameteri(GL_TEXTURE_2D, k, v)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, im.shape[1], im.shape[0], 0, GL_RGBA, GL_UNSIGNED_BYTE, im)
        return self.domes["dusk"]

    def _sea(self, mvp, eye, t):
        """The water, out to the horizon."""
        s = self.level["sea"]; y, near, far = s["y"], s["shore"], 3900; p = self.sea; angle = scenes.MOON[self.level["scene"]][0]
        z0 = near - 30 if near else eye[2] - far
        self._common(p, mvp, eye); glUniformMatrix4fv(self.u(p, "u_model"), 1, GL_TRUE, np.eye(4, dtype=np.float32)); glUniform3f(self.u(p, "u_eye"), *eye)
        glUniform1f(self.u(p, "u_time"), ((self.g.tick + t) / 60) % 3600); glUniform1f(self.u(p, "u_lit"), self.lit); glUniform1f(self.u(p, "u_shore"), near or -1e6); glUniform1f(self.u(p, "u_town"), 0 if near else s.get("burn", 1))
        glUniform2f(self.u(p, "u_moon"), math.cos(angle), math.sin(angle)); glUniform3f(self.u(p, "u_fog"), *(c / 255 for c in self.level["fog"]))
        glUniform1f(self.u(p, "u_deep"), 6 if near else 13)
        x0, zz = round(eye[0] / 24) * 24, near or round(eye[2] / 24) * 24
        if (x0, zz, y) != self.sea_at:                       # close together near you, further apart further off
            self.sea_at = x0, zz, y; line = lambda first, grow, end: np.array(list(_steps(first, grow, end)), np.float32)
            side = line(16, 1.045, far); xs = np.concatenate((-side[:0:-1], side)) + x0
            zs = zz - 30 + line(7, 1.03, far) if near else np.concatenate((-side[:0:-1], side)) + zz
            X, Z = np.meshgrid(xs, zs, indexing="ij"); P = np.stack((X, np.full_like(X, y), Z, X * 0, X * 0, X * 0 + 1), -1).astype(np.float32)
            self.sea_mesh.set(np.stack((P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]), 2).reshape(-1, 6))
        self.sea_mesh.draw()

    def _solids(self, mvp, eye, t, me, inside, mirrored=False):
        """Everything that stands up: walls, scenery, fence, things, people."""
        self._common(self.world, mvp, eye); self._map(self.t_map, self.see)
        if self.level.get("backdrop") or inside: self.far.draw()
        self.solid.draw()
        if self.town.n:
            self._common(self.city, mvp, eye); self.town.draw()
            if inside: self.town_far.draw()
            elif not self.box: self.over.draw()               # the table model stays open at the top
            if self.gate.n:
                line = lambda x, z: x - levels.gate8(z); p = self.g.player; here = line(eye[0], eye[2]) > 0
                if inside or self.box or not p or here == (line(p.x, p.pos[2] * ZS) > 0):       # from the open side it is left out for the moment it stands between you and yourself
                    self.gate.draw(); self.leaf[0].draw()
                    if inside or here or self.ajar < .3: self.leaf[1].draw()
            if not mirrored: self.below.draw()
            if self.moving.n:                                 # the city sinks past while the lift goes up
                a, b = self.rise; glUniformMatrix4fv(self.u(self.city, "u_model"), 1, GL_TRUE, translate(0, -(a + (b - a) * t), 0).astype(np.float32)); glUniform2f(self.u(self.city, "u_rise"), -(a + (b - a) * t), .6 if self.gritty else 0); self.moving.draw(); glUniform2f(self.u(self.city, "u_rise"), 0, 0)
            self._common(self.world, mvp, eye)
        glEnable(GL_SAMPLE_ALPHA_TO_COVERAGE); glEnable(GL_SAMPLE_ALPHA_TO_ONE)
        self._map(self.t_map, .4); self.open.draw()
        if not self.box: self.front.draw()      # the model leaves the fence off
        self._common(self.fig, mvp, eye); glUniform1f(self.u(self.fig, "u_t"), t)
        self.people.draw()
        glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE); glDisable(GL_SAMPLE_ALPHA_TO_ONE)
        if self.props.n or self.arms:
            self._common(self.city, mvp, eye); self.props.draw()
            for mesh, _, model in self._held(eye, t, me): glUniformMatrix4fv(self.u(self.city, "u_model"), 1, GL_TRUE, model); mesh.draw()
        glEnable(GL_SAMPLE_ALPHA_TO_COVERAGE); glEnable(GL_SAMPLE_ALPHA_TO_ONE)
        self._common(self.skin, mvp, eye); p, own = self.skin, None
        for you, at, was, off, cell, W, H, thick, fade, shines, over in sorted(self.bodies, key=lambda b: b[-1]):
            if you and not me: continue
            if over: glDepthFunc(GL_ALWAYS)                  # the bang of a blow: nobody stands in front of it
            if own != shines: own = shines; glUniform1f(self.u(p, "u_floor"), 1.15 if shines else .42 if self.lit_by is not None else 1)
            glUniform3f(self.u(p, "u_at"), *(a + (b - a) * t for a, b in zip(was, at))); glUniform3f(self.u(p, "u_off"), *off); glUniform4f(self.u(p, "u_cell"), *cell)
            glUniform2f(self.u(p, "u_size"), W, H); glUniform2f(self.u(p, "u_thick"), *thick); glUniform1f(self.u(p, "u_fade"), fade)
            self.grid.draw(min(self.grid.n, (H + 1) // 2 * CELL_W // 2 * 8))
        glDepthFunc(GL_LEQUAL); glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE); glDisable(GL_SAMPLE_ALPHA_TO_ONE)

    def _held(self, eye, t, me):
        """What people hold, turned towards you like their pictures."""
        for (you, who, _), mesh, clear in zip(self.arms, self.arm_mesh, self.arm_glass):
            if you and not me: continue
            x, h, z = (a + (b - a) * t for a, b in zip(who.prev, who.pos)); z *= ZS; d = math.hypot(eye[0] - x, eye[2] - z) or 1; c, s = (eye[2] - z) / d, (eye[0] - x) / d
            yield mesh, clear, np.array([[c, 0, s, x], [0, 1, 0, 0], [-s, 0, c, z], [0, 0, 0, 1]], np.float32)

    def _rain(self, mvp, eye, t, show_me):
        """Light rain all the time; three times as much while the original has its cloudburst."""
        p = self.fall; most = 5400
        if not self.rain.n:
            rng = np.random.default_rng(3); at = rng.random((most, 3)); n = rng.permutation(most) / most; rows = []
            for a, m in zip(at, n): rows += [(*a, -1, 0, m), (*a, 1, 0, m), (*a, 1, 1, m), (*a, -1, 1, m)]
            for m in range(700): rows += [(0, 0, 0, u, v, m / 700) for u, v in ((-1, 2), (1, 2), (1, 3), (-1, 3))]
            self.rain.set(rows)
        me = self.g.player; mid = eye if not show_me or not me else [(a + b) / 2 for a, b in zip(eye, (me.pos[0], 0, me.pos[2] * ZS))]
        glUseProgram(p); glUniformMatrix4fv(self.u(p, "u_mvp"), 1, GL_TRUE, mvp.astype(np.float32)); glUniform3f(self.u(p, "u_eye"), *eye); glUniform3f(self.u(p, "u_mid"), *mid)
        glUniform1f(self.u(p, "u_time"), ((self.g.tick + t) / 60) % 600); glUniform1f(self.u(p, "u_wet"), self.wet); glUniform1f(self.u(p, "u_linear"), float(self.linear)); glUniform1f(self.u(p, "u_lit"), self.lit)
        glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); glDepthMask(False)
        self.rain.draw(); glDepthMask(True); glDisable(GL_BLEND)

    def tabletop(self, mvp, eye, t, lo, hi):
        """A model of the street cut out along a box, on a wooden base."""
        self.box = (lo, hi)
        self.scene(mvp, eye, t, True)
        self._behind_fences(mvp, eye, lo, hi)
        self.box = None
        out = []; (x0, _, z0), (x1, _, z1) = lo, hi
        top = self.level["street"]["low"] - 1.2 if "street" in self.level else -1.2      # under the roadway, where there is one
        box(out, x0 - 6, x1 + 6, -16, top, z0 - 6, z1 + 6, (.26, .15, .08))
        box(out, x0 - 9, x1 + 9, -20, -15, z0 - 9, z1 + 9, (.15, .08, .05))
        self.draw_flat(mvp, out)

    def _behind_fences(self, mvp, eye, lo, hi):
        """On the table, the night sky and its buildings stand just behind whatever can be seen through. Nowhere
        else: the room round the model stays as it was."""
        if not self.level or not self.level.get("skyline"): return
        rows = []
        for a, b, low, *_ in self.level.get("open", ()):
            a, b = max(a, lo[0]), min(b, hi[0])
            if b <= a: continue
            z, top = lo[2] + 1, 126.0
            u, v0, v1 = (lambda x: x / 700), .22, 1.0
            rows += [(a, top, z, u(a), v0), (b, top, z, u(b), v0), (b, low, z, u(b), v1), (a, low, z, u(a), v1)]
        if not rows: return
        self._common(self.pic, mvp, eye); glEnable(GL_DEPTH_TEST); glDisable(GL_BLEND)
        glBindTexture(GL_TEXTURE_2D, self._dusk() if self.level.get("dusk") else self.t_sky)
        self.pics.set(rows); self.pics.draw()

    def draw_flat(self, mvp, rows, see_through=False, on_top=False):
        """Plain coloured quads: x, y, z, r, g, b, a."""
        (glDisable if on_top else glEnable)(GL_DEPTH_TEST)
        if see_through: glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE)
        else: glDisable(GL_BLEND)
        self._common(self.flat, mvp, (0, 0, 0)); self.lines.set(rows); self.lines.draw(); glDisable(GL_BLEND)

    def vignette(self, lens, dark, all_of_it=False):
        """Narrow the view while moving; or black it out entirely for a blink."""
        rows, a, b = [], math.tan(math.radians(20)), math.tan(math.radians(36))
        if all_of_it: rows = [(-9, 9, -1, 0, 0, 0, dark), (9, 9, -1, 0, 0, 0, dark), (9, -9, -1, 0, 0, 0, dark), (-9, -9, -1, 0, 0, 0, dark)]
        else:
            for k in range(32):
                p, q = k * math.pi / 16, (k + 1) * math.pi / 16
                at = lambda r, u: (math.cos(u) * r, math.sin(u) * r, -1, 0, 0, 0)
                rows += [(*at(a, p), 0), (*at(a, q), 0), (*at(b, q), dark), (*at(b, p), dark),
                         (*at(b, p), dark), (*at(b, q), dark), (*at(12, q), dark), (*at(12, p), dark)]
        self.draw_flat(lens, rows, True, True)

    def on_face(self, lens, rows):
        """See-through shapes fixed to your eyes, over everything."""
        self.draw_flat(lens, rows, True, True)

    def pickup(self, mvp):
        """A ring on the ground round something you can pick up from where you stand."""
        t = self.g.pickup
        if not t or self.g.paused: return
        x, z, ring = t.x, t.ground * ZS, []
        for i in range(20):
            p, q = i * math.pi / 10, (i + 1) * math.pi / 10; at = lambda a, r, al: (x + math.cos(a) * r, .8, z + math.sin(a) * r, 1, .84, .22, al)
            ring += [at(p, 15, .9), at(q, 15, .9), at(q, 13, .9), at(p, 13, .9), at(p, 13, .30), at(q, 13, .30), at(q, 6, 0), at(p, 6, 0)]
        self.draw_flat(mvp, ring, True)

    def item(self, mvp, size):
        """A badge with a picture of what you would pick up, centred, `size` units from middle to edge."""
        t = self.g.pickup
        if not t or self.g.paused: return
        def slab(e, col, a=1.0): return [(-e, e, 0, *col, a), (e, e, 0, *col, a), (e, -e, 0, *col, a), (-e, -e, 0, *col, a)]
        beat = .75 + .25 * math.sin(self.g.tick * .15)
        self.draw_flat(mvp, slab(size, (beat, .84 * beat, .22 * beat)) + slab(size * .92, (.03, .05, .13)) + slab(size * .80, (.08, .13, .28)), True, True)
        rows = props.badge(self.atlas, self.g.looks(t))
        if rows is not None:
            self._common(self.city, mvp @ np.diag([size, size, 1e-3, 1.0]), (0, 0, 0)); glDisable(GL_DEPTH_TEST); glDisable(GL_BLEND)
            glUniform1f(self.u(self.city, "u_gi"), 0); glUniform1f(self.u(self.city, "u_grit"), 0); self.badge.set(rows); self.badge.draw(); return
        im, _, _ = solid.compose(self.tiles, t.pieces); H, W = im.shape; k = 1.44 * size / max(H, W); out = []      # the rest: straight from the game
        for y, x in zip(*np.nonzero(im)):
            a, b, c = x - W / 2, H / 2 - y, self.g.pal[im[y, x]] / 255.0
            out += [(a * k, b * k, 0, *c, 1), ((a + 1) * k, b * k, 0, *c, 1), ((a + 1) * k, (b - 1) * k, 0, *c, 1), (a * k, (b - 1) * k, 0, *c, 1)]
        if out: self.draw_flat(mvp, out, False, True)

    def words(self, mvp, lines):
        """Text: (x, y, text) with 8 units a letter, y downwards."""
        if self.said != lines:
            self.said, rows = lines, []
            for x, y, text in lines:
                for x0, y0, x1, y1 in font.strokes(x, y, text):
                    rows += [(x0, -y0, 0, 1, 1, 1, 1), (x1, -y0, 0, 1, 1, 1, 1), (x1, -y1, 0, 1, 1, 1, 1), (x0, -y1, 0, 1, 1, 1, 1)]
            self.lines2.set(rows)
        glDisable(GL_DEPTH_TEST); glDisable(GL_BLEND)
        self._common(self.flat, mvp, (0, 0, 0)); self.lines2.draw()

    def menu(self, mvp, menu):
        """Any menu page, centred, one unit per pixel."""
        if menu.page == "guide": return self.draw_flat(mvp, guide.page(menu.tab, menu.vr), True, True)
        rows = menu.rows(); wide = menu.width; note = menu.note
        tall = 40 + len(rows) * 14 + (12 if note else 0); x, y = -wide / 2, tall / 2
        def slab(x0, y0, x1, y1, c, a=1): return [(x0, y1, 0, *c, a), (x1, y1, 0, *c, a), (x1, y0, 0, *c, a), (x0, y0, 0, *c, a)]
        self.draw_flat(mvp, slab(x - 3, -y - 3, -x + 3, y + 3, (1, .42, 1)) + slab(x - 1, -y - 1, -x + 1, y + 1, (.02, .02, .09))
                       + slab(x + 5, y - 38 - menu.at * 14, -x - 5, y - 25 - menu.at * 14, (.10, .26, .50)), on_top=True)
        lines = [(-len(menu.title) * 4, -y + 8, menu.title)]
        for i, (_, name, value) in enumerate(rows):
            lines.append((x + 10, -y + 27 + i * 14, name)); lines.append((-x - 10 - len(value) * 8, -y + 27 + i * 14, value))
        if note: lines.append((-len(note) * 4, y - 14, note))
        self.words(mvp, lines)

    def radar(self, mvp, size, yaw, on_top=True):
        """Map of who is around you, centred, `size` units in radius. Up is where you look."""
        g, lv = self.g, self.level
        if not g.player or not lv or g.talking: return
        far, broad = 330.0, 1.84; k = size / far; px, _, py = g.player.pos; c, s = math.cos(yaw), math.sin(yaw)
        def spot(x, y): dx, dz = x - px, (y - py) * ZS * broad; return (dx * s + dz * c) * k, (dx * c - dz * s) * k
        out = []
        def dot(x, y, r, col, a=1.0): out.extend([(x - r, y + r, 0, *col, a), (x + r, y + r, 0, *col, a), (x + r, y - r, 0, *col, a), (x - r, y - r, 0, *col, a)])
        def ring(r0, r1, col, a, cx=0, cy=0, n=28):
            for i in range(n):
                p, q = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
                out.extend([(cx + math.cos(u) * r, cy + math.sin(u) * r, 0, *col, a) for u, r in ((p, r1), (q, r1), (q, r0), (p, r0))])
        ring(0, size, (.01, .03, .08), .82); ring(size * .95, size, (.28, 1, 1), .95)
        for i in range(8):                                    # what you can see ahead
            p, q = math.radians(45 + i * 11.25), math.radians(56.25 + i * 11.25)
            out.extend([(0, 0, 0, .3, .8, 1, .30), (0, 0, 0, .3, .8, 1, .30), (math.cos(q) * size * .93, math.sin(q) * size * .93, 0, .3, .8, 1, .05), (math.cos(p) * size * .93, math.sin(p) * size * .93, 0, .3, .8, 1, .05)])
        for line, col in ((lv["wall"], (1, .55, .2)), (lv["front"], (.5, .4, 1))):      # the street's edges
            for i in range(-14, 14):
                a, b = (spot(x, line_at(line, x)) for x in (px + i * 30, px + i * 30 + 30))
                if max(math.hypot(*a), math.hypot(*b)) > size * .93: continue
                n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; ux, uy = -(b[1] - a[1]) / n * size * .018, (b[0] - a[0]) / n * size * .018
                out.extend([(a[0] + ux, a[1] + uy, 0, *col, .8), (b[0] + ux, b[1] + uy, 0, *col, .8), (b[0] - ux, b[1] - uy, 0, *col, .8), (a[0] - ux, a[1] - uy, 0, *col, .8)])
        for x, y, age, _ in g.foes:
            a, b = spot(x, y); r = math.hypot(a, b); away = r > size * .86
            if away: a, b = a / r * size * .86, b / r * size * .86
            if age < 100: ring(size * (.10 + .10 * (age % 25) / 25), size * (.14 + .10 * (age % 25) / 25), (1, 1, .2), 1 - (age % 25) / 25, a, b, 12)
            if abs(x - px) <= 62 and abs(y - py) <= 36: ring(size * .11, size * .15, (.4, 1, .4), .95, a, b, 14)       # close enough to hit
            dot(a, b, size * (.05 if away else .075), (1, .55, .1) if away else (1, .12, .12))
        t = size * .10
        out.extend([(0, t * 1.3, 0, 1, 1, 1, 1), (t, -t, 0, 1, 1, 1, 1), (0, -t * .5, 0, 1, 1, 1, 1), (-t, -t, 0, 1, 1, 1, 1)])
        self.draw_flat(mvp, out, True, on_top)

    def hand(self, side, mvp, reach=None):
        """One of your own hands, with what is in it. reach: a longer arm, for taking hold of someone."""
        glEnable(GL_DEPTH_TEST); glDisable(GL_BLEND)
        g = self.g; arm = reach or self.arm
        kind = (g.in_right() if side else g.in_left()) if g.playing else None
        weapon = kind if kind in props.WEAPONS or kind == props.BROKEN else None
        key = side, g.hero, weapon, arm
        if key not in self.hands:
            if weapon:
                made = gripping(arm, g.hero, props.THICK[weapon])
                if not side: made = made.copy(); made[:, 0] *= -1
            else: made = fist(1 if side else -1, arm, g.hero)
            self.hands[key] = Mesh((3, 4)); self.hands[key].set(made)
        self._common(self.flat, mvp, (0, 0, 0)); self.hands[key].draw()
        if not kind: return
        if weapon:
            if kind not in self.in_hand: self.in_hand[kind] = Mesh((3, 3)), Mesh((3, 3)); self.in_hand[kind][0].set(props.in_fist(self.atlas, kind)); self.in_hand[kind][1].set(props.in_fist(None, kind))
            solid_, glass = self.in_hand[kind]; m = mvp if side else mvp @ np.diag([-1.0, 1, 1, 1])
        else:                                                 # something you only carry: food, money
            if kind not in self.in_hand:
                made = props.shape(self.atlas, kind, True); self.in_hand[kind] = Mesh((3, 3)), None
                if made is None: made = props.shape(self.atlas, 0x3F, True)
                self.in_hand[kind][0].set(made)
            solid_, glass = self.in_hand[kind]; m = mvp @ translate(0, 1.4, -2.6) @ scale(.34)
        self._common(self.city, m, (0, 0, 0)); glUniform1f(self.u(self.city, "u_gi"), 0); glUniform1f(self.u(self.city, "u_grit"), 0); solid_.draw()
        if glass is not None:
            glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); self._bottles(glass, m, lit=1); glDisable(GL_BLEND)

    def hud(self, mvp):
        """Score and health bars; one unit = one game pixel, y down is negative."""
        glDisable(GL_DEPTH_TEST); glDisable(GL_BLEND)
        far = (1e6, 2e6)
        self._common(self.world, mvp, (0, 0, 0)); glUniform2f(self.u(self.world, "u_range"), *far); glUniform1f(self.u(self.world, "u_gi"), 0)
        self._map(self.t_hud, .4); self.hudq.draw()
        # pieces face +z here
        self._common(self.sprite, mvp, (0, 0, 1e5)); glUniform2f(self.u(self.sprite, "u_range"), *far)
        glUniform1f(self.u(self.sprite, "u_t"), 1); self.loose.draw()

    def cutaway(self, mvp):
        """The police car's part of the special, framed, with nothing else over it."""
        b, h = .5 * 1.36 + .015, .515
        self.draw_flat(mvp, [(-b, h, 0, .01, .01, .02, 1), (b, h, 0, .01, .01, .02, 1), (b, -h, 0, .01, .01, .02, 1), (-b, -h, 0, .01, .01, .02, 1)], True, True); self.screen(mvp)

    def screen(self, mvp):
        """Menus and cutscenes on a flat screen of height 1, centred."""
        glDisable(GL_DEPTH_TEST); glDisable(GL_BLEND)
        w = .5 * 1.36
        self._common(self.pic, mvp, (0, 0, 0)); glBindTexture(GL_TEXTURE_2D, self.t_pic)
        self.pics.set([(-w, .5, 0, 0, 0), (w, .5, 0, 1, 0), (w, -.5, 0, 1, 1), (-w, -.5, 0, 0, 1)]); self.pics.draw()


class Canvas:
    """Off-screen picture with smooth edges, copied to the window or headset."""
    def __init__(self, samples=4):
        self.samples = min(samples, int(glGetIntegerv(GL_MAX_SAMPLES)))
        self.fbo, self.size, self.bufs = int(glGenFramebuffers(1)), None, glGenRenderbuffers(2)

    def begin(self, w, h):
        glBindFramebuffer(GL_FRAMEBUFFER, self.fbo)
        if self.size != (w, h):
            self.size = (w, h)
            for b, fmt, at in ((self.bufs[0], GL_RGBA8, GL_COLOR_ATTACHMENT0),
                               (self.bufs[1], GL_DEPTH_COMPONENT24, GL_DEPTH_ATTACHMENT)):
                glBindRenderbuffer(GL_RENDERBUFFER, b)
                glRenderbufferStorageMultisample(GL_RENDERBUFFER, self.samples, fmt, w, h)
                glFramebufferRenderbuffer(GL_FRAMEBUFFER, at, GL_RENDERBUFFER, b)
            if glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE:
                raise RuntimeError("graphics card refused the off-screen buffer")
        glViewport(0, 0, w, h); glEnable(GL_MULTISAMPLE)

    def end(self, target=0):
        w, h = self.size
        glBindFramebuffer(GL_READ_FRAMEBUFFER, self.fbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, target)
        glBlitFramebuffer(0, 0, w, h, 0, 0, w, h, GL_COLOR_BUFFER_BIT, GL_NEAREST)
        glBindFramebuffer(GL_FRAMEBUFFER, target)
