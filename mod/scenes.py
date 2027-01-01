"""The open places: round 3's beachfront and round 4's long bridge. Everything here is new scenery
drawn by code around the original street; z grows towards you (the street is about 290 to 480)."""
import math, random
import numpy as np

HORIZON = 57                                                # eye height: where sea and sky meet
RED = (255, 60, 50); WARM = (255, 214, 140)


# ---------------- pictures
def pictures(atlas):
    from city import sheet, fill, glyph, SOLID
    rng = np.random.default_rng(34); add = atlas.add
    def mottled(w, h, *cols, odds):
        s = sheet(w, h, cols[0]); r = rng.random((h, w)); lo = 0
        for c, p in zip(cols[1:], odds): s[(r >= lo) & (r < lo + p), :3] = c; lo += p
        return s
    add("grass", mottled(128, 128, (16, 52, 28), (24, 70, 36), (10, 38, 24), (36, 88, 44), odds=(.22, .22, .05)))
    for i, (wall, lit, dim, odds) in enumerate((((10, 14, 44), (72, 140, 232), (22, 34, 78), .34), ((16, 20, 58), (108, 180, 244), (28, 42, 92), .22),
                                                ((8, 10, 34), (48, 104, 200), (18, 26, 62), .42), ((20, 18, 52), (232, 200, 132), (30, 32, 70), .10))):
        s = sheet(64, 64, wall); r = np.random.default_rng(60 + i)      # round 3's city: blocks of flats, whole windows on a 16 grid
        for y in range(0, 64, 16):
            for x in range(0, 64, 16): fill(s, x + 4, y + 4, x + 12, y + 12, lit if r.random() < odds else dim)
        add(f"block{i}", s)
    add("sand", mottled(128, 128, (142, 110, 108), (108, 76, 76), (160, 132, 118), (120, 116, 92), odds=(.22, .16, .06)))
    s = sheet(128, 64, (92, 88, 92))                         # promenade slabs
    for y in range(0, 64, 16):
        fill(s, 0, y, 128, y + 1, (54, 50, 60))
        for x in range(8 if y % 32 else 0, 128, 32): fill(s, x, y, x + 1, y + 16, (54, 50, 60)); fill(s, x + 1, y + 1, x + 32, y + 2, (108, 104, 108))
    s[rng.random((64, 128)) < .1, :3] = (76, 72, 80); add("slabs", s)
    s = sheet(32, 64, (76, 62, 64))                          # palm bark: rough rings
    for y in range(0, 64, 6):
        for x in range(32):
            e = y + (x * 7 // 5) % 3; s[e % 64, x, :3] = (30, 24, 32); s[(e + 1) % 64, x, :3] = (112, 100, 98)
    s[rng.random((64, 32)) < .16, :3] = (48, 62, 66); add("bark", s)
    s = sheet(96, 40)                                        # one palm leaf: a rib and its fingers
    for x in range(96):
        rib = 20; long = int(18 * math.sin(min(1.0, (x + 8) / 40) * math.pi / 2) * (1 - (x / 100) ** 3))
        if x % 4 != 3:
            for side in (-1, 1):
                for k in range(long):
                    xx = x + k // 2
                    if xx < 96: s[rib + side * k, xx] = (*((30, 100, 52) if k < long * .45 else (20, 74, 44) if x % 8 < 4 else (14, 56, 38)), SOLID)
        fill(s, x, rib - 1, x + 1, rib + 1, (92, 120, 60))
    add("leaf", s)
    s = sheet(64, 64, (52, 38, 32))                          # weathered planks
    for y in range(0, 64, 8): fill(s, 0, y, 64, y + 7, ((88, 66, 52), (76, 58, 48), (96, 74, 56))[y // 8 % 3]); fill(s, 0, y, 64, y + 1, (112, 88, 66)); fill(s, (y * 5) % 64, y, (y * 5) % 64 + 1, y + 7, (40, 28, 26))
    s[rng.random((64, 64)) < .08, :3] = (58, 44, 40); add("planks", s)
    s = sheet(64, 64, (128, 14, 14))                         # riveted plates
    s[rng.random((64, 64)) < .10, :3] = (100, 8, 12); fill(s, 0, 0, 64, 2, (196, 52, 44)); fill(s, 0, 62, 64, 64, (62, 0, 6)); fill(s, 0, 0, 2, 64, (172, 36, 34)); fill(s, 62, 0, 64, 64, (62, 0, 6)); fill(s, 0, 31, 64, 33, (84, 4, 10))
    for x in range(5, 64, 9):
        for y in (6, 27, 37, 57): fill(s, x, y, x + 3, y + 3, (186, 60, 50)); fill(s, x + 1, y + 1, x + 3, y + 3, (76, 0, 8))
    add("plate", s)
    s = sheet(64, 64); red, dk = (140, 16, 16), (70, 0, 8)    # cross bracing you can see through
    for k in range(64):
        for d in range(-4, 5):
            for x in (k + d, 63 - k + d):
                if 0 <= x < 64: s[k, x] = (*(red if d < 2 else dk), SOLID)
    fill(s, 0, 0, 64, 7, red); fill(s, 0, 57, 64, 64, red); fill(s, 0, 7, 64, 9, dk); fill(s, 0, 57, 64, 58, (196, 60, 50)); fill(s, 0, 0, 7, 64, red); fill(s, 57, 0, 64, 64, dk); add("lattice", s)
    s = sheet(64, 8, (96, 100, 108))                         # twisted steel rope
    for x in range(64):
        for y in range(8):
            if (x + y) % 5 == 0: s[y, x, :3] = (40, 44, 54)
    fill(s, 0, 0, 64, 1, (140, 146, 152)); add("rope", s)
    def text(words, w, h, col, back, k=2):
        s = sheet(w, h, back); fill(s, 2, 2, w - 2, 4, col); fill(s, 2, h - 4, w - 2, h - 2, col); fill(s, 2, 2, 4, h - 2, col); fill(s, w - 4, 2, w - 2, h - 2, col)
        for i, line in enumerate(words):
            x = (w - len(line) * 6 * k) // 2
            for c in line:
                if c != " ": glyph(s, c, x, 10 + i * 9 * k, k, col, SOLID)
                x += 6 * k
        return s
    add("way_city", text(("CITY CENTRE", "2 MILES"), 160, 50, (220, 228, 220), (8, 70, 48))); add("way_dock", text(("HARBOUR", "KEEP LEFT"), 130, 50, (220, 228, 220), (8, 70, 48)))
    add("surf", text(("SURF BAR",), 116, 32, (72, 252, 252), (24, 12, 52))); add("ices", text(("ICES",), 74, 32, (252, 144, 200), (48, 12, 40))); add("tacos", text(("TACOS",), 84, 32, (252, 220, 72), (72, 20, 12)))
    s = sheet(64, 24)                                        # striped canvas
    for x in range(64): fill(s, x, 0, x + 1, 20 + (3 if x % 8 in (2, 3, 4, 5) else 1), (196, 188, 176) if x // 8 % 2 else (172, 36, 40))
    add("awning", s)
    s = sheet(48, 40, (22, 18, 24)); fill(s, 2, 4, 46, 26, (236, 160, 72)); fill(s, 2, 4, 46, 8, (252, 220, 140))     # a lit counter
    for x, c in ((6, (60, 100, 60)), (11, (150, 50, 40)), (16, (60, 100, 60)), (30, (120, 90, 170)), (36, (150, 50, 40))): fill(s, x, 16, x + 3, 26, c)
    fill(s, 0, 26, 48, 30, (150, 110, 78)); fill(s, 0, 30, 48, 40, (70, 50, 46)); add("counter", s)
    s = sheet(48, 64)                                        # a sail
    for y in range(64): fill(s, 0, y, max(1, int(46 * (y / 64) ** .9)), y + 1, (170, 178, 190) if y % 12 else (116, 122, 140))
    add("sail", s)
    for name, c in (("bulb_r", RED), ("bulb_y", (255, 220, 120)), ("bulb_b", (90, 200, 255)), ("bulb_p", (255, 110, 230)), ("bulb_g", (110, 255, 140))): add(name, sheet(8, 8, c))
    s = sheet(64, 16, (150, 146, 140)); s[rng.random((16, 64)) < .2, :3] = (112, 108, 106); fill(s, 0, 0, 64, 2, (190, 186, 178)); fill(s, 0, 14, 64, 16, (70, 68, 70))
    for x in range(-16, 64, 32):
        for y in range(4, 13): fill(s, x + y, y, x + y + 14, y + 1, (196, 150, 36))
    add("barrier", s)


def sky(kind):
    """The whole way round, once: a quarter of the way along is straight out to sea (towards you), three
    quarters is the city side. The bottom part is the haze that the water fades into."""
    W, H = 2048, 256; rng = np.random.default_rng(5); img = np.zeros((H, W, 4), np.uint8); img[..., 3] = 255
    line = int((620 - HORIZON) / 680 * H); top, low, haze = (np.array(c) for c in (((3, 4, 20), (14, 20, 48), HAZE[kind]) if kind == "beach" else ((6, 1, 5), (38, 6, 6), HAZE[kind]) if kind == "ship" else ((3, 3, 18), (30, 20, 36), HAZE[kind])))
    for y in range(H): k = min(1.0, y / line) ** 2.4; img[y, :, :3] = haze if y >= line else top + (low - top) * k
    for y in range(max(0, line - 14), line): img[y, :, :3] = img[y, :, :3] + (haze - img[y, :, :3].astype(float)) * ((y - line + 14) / 14) ** 2
    for _ in range(900):
        y, x = int(rng.integers(0, line - 14)), int(rng.integers(0, W)); b = rng.random(); img[y, x, :3] = (46, 54, 84) if b < .7 else (110, 122, 160) if b < .95 else (220, 224, 240)
    mx, my = int(MOON[kind][0] / math.tau * W), MOON[kind][1]     # the moon, with its seas and a soft ring
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - mx, yy - my); glow = np.clip(1 - r / 70, 0, 1) ** 3 * .5
    img[..., :3] = np.clip(img[..., :3] + glow[..., None] * np.array((120, 130, 160)), 0, 255); img[r < 13, :3] = (226, 226, 206); img[(r < 13) & (np.hypot(xx - mx + 4, yy - my + 4) > 14.5), :3] = (176, 180, 176)
    for dx, dy, q in ((-4, -3, 3.4), (3, 2, 2.6), (-2, 6, 2.2), (6, -5, 1.8)): img[np.hypot(xx - mx - dx, yy - my - dy) < q, :3] = (184, 186, 176)
    for x in range(0, W, 3):                                 # far shores: only lights
        a = x / W; land = a < .06 or a > .44 or kind == "tower"
        if land and rng.random() < .5: img[line - 1 - int(rng.integers(0, 3)), x:x + 2, :3] = ((220, 150, 70), (150, 170, 200), (200, 80, 60))[int(rng.integers(0, 3))]
    if kind == "tower":                                      # up here the city goes on to the horizon, all the way round
        for low, high, col, odds in ((14, 46, (12, 16, 42), .16), (6, 28, (7, 9, 26), .24)):
            x = 0
            while x < W:
                w, h = int(rng.integers(8, 26)), int(rng.integers(low, high) * (1.35 if rng.random() < .12 else 1)); b = min(W, x + w); img[line - h:line + 3, x:b, :3] = col
                for wy in range(line - h + 2, line, 3):
                    for wx in range(x + 1, b - 1, 2):
                        if rng.random() < odds: img[wy, wx, :3] = ((190, 150, 80), (96, 130, 170), (200, 180, 130))[int(rng.integers(0, 3))]
                if h > 40: img[line - h - 5:line - h, (x + b) // 2, :3] = (50, 50, 80); img[line - h - 6, (x + b) // 2, :3] = (230, 50, 40)
                x += w + int(rng.integers(-2, 7))
    return img

HAZE = dict(beach=(10, 16, 34), bridge=(14, 12, 24), ship=(28, 6, 6), tower=(14, 16, 36))
MOON = dict(beach=(math.tau * .165, 96), bridge=(math.tau * .10, 84), ship=(math.tau * .93, 80), tower=(math.tau * .60, 70))


# ---------------- shapes shared by both places
class Kit:
    def __init__(self, quad, tiled, halo, out, light, lamps):
        self.quad, self.tiled, self.halo, (self.road, self.always, self.inside, self.moving, self.over, self.gate), self.light, self.lamps = quad, tiled, halo, out, light, lamps
    def ground(self, to, a, b, z0, z1, y, name, w, shade=1.0, d=None):
        d = d or w; x = a
        while x < b:
            n = min(b, x + w); z = z0
            while z < z1: m = min(z1, z + d); self.quad(to, [(x, y, z), (n, y, z), (n, y, m), (x, y, m)], name, shade, px=(0, 0, n - x, m - z)); z = m
            x = n
    def box(self, to, x0, x1, y0, y1, z0, z1, name, shade=1.0, w=64, tall=64):
        """A closed box covered in repeats of one picture."""
        def side(p, u, v, sh):
            """p(s, t): the corner at s along and t up."""
            s = 0
            while s < u:
                e = min(u, s + w); t = 0
                while t < v: f = min(v, t + tall); self.quad(to, [p(s, f), p(e, f), p(e, t), p(s, t)], name, sh * shade, px=(0, tall - (f - t), e - s, tall)); t = f
                s = e
        L, T, D = x1 - x0, y1 - y0, z1 - z0
        for z in (z0, z1): side(lambda s, t: (x0 + s, y0 + t, z), L, T, 1)
        for x in (x0, x1): side(lambda s, t: (x, y0 + t, z0 + s), D, T, .75)
        for y, sh in ((y0, .5), (y1, 1.15)): side(lambda s, t: (x0 + s, y, z0 + t), L, D, sh)
    def tube(self, to, pts, name, w, n=6, shade=1.0, size=None):
        """A pipe through points of (x, y, z, radius)."""
        for (x0, y0, z0, r0), (x1, y1, z1, r1) in zip(pts, pts[1:]):
            for j in range(n):
                p, q = j * math.tau / n, (j + 1) * math.tau / n
                self.quad(to, [(x1 + math.cos(p) * r1, y1, z1 + math.sin(p) * r1), (x1 + math.cos(q) * r1, y1, z1 + math.sin(q) * r1), (x0 + math.cos(q) * r0, y0, z0 + math.sin(q) * r0), (x0 + math.cos(p) * r0, y0, z0 + math.sin(p) * r0)],
                          name, shade, px=(j * w // n, 0, (j + 1) * w // n, size or 24))
    def bulb(self, to, x, y, z, r=2.5, name="bulb_y"):
        for dx, dz in ((r, 0), (0, r)): self.quad(to, [(x - dx, y + r, z - dz), (x + dx, y + r, z + dz), (x + dx, y - r, z + dz), (x - dx, y - r, z - dz)], name, 2)
    def beam(self, x, h, z, ground, r=118, a=.055, warm=(1, .86, .55), pool=True):
        for j in range(14):
            (c0, s0), (c1, s1) = ((math.cos(q * math.tau / 14), math.sin(q * math.tau / 14)) for q in (j, j + 1))
            self.light.extend([(x + c0 * 5, h, z + s0 * 5, *warm, a), (x + c1 * 5, h, z + s1 * 5, *warm, a), (x + c1 * r * .72, ground, z + s1 * r * .72, *warm, 0), (x + c0 * r * .72, ground, z + s0 * r * .72, *warm, 0)])
            if pool: self.light.extend([(x, ground + .9, z, *warm, a * 8.5)] * 2 + [(x + c1 * r, ground + .9, z + s1 * r, *warm, 0), (x + c0 * r, ground + .9, z + s0 * r, *warm, 0)])
        for axis in ((1, 0), (0, 1)): self.halo((x, h - 1, z), axis, 26, 17, (255, 226, 160), .55)


def build(level, atlas, quad, tiled, halo, out, light, lamps):
    k = Kit(quad, tiled, halo, out, light, lamps); k.size = lambda n: atlas.at[n][2:]; k.has = lambda n: n in atlas.at; import places; dict(beach=beach, bridge=bridge, ship=places.ship, factory=places.factory, tower=places.elevator, palace=places.palace)[level["scene"]](level, k)


# ---------------- round 3
def beach(level, k):
    x0, x1 = level["across"]; q, always, inside = k.quad, k.always, k.inside; rng = random.Random(3); END = level["wall"][-1][0]
    for a, b in ((x0, 0), (END, x1)):                        # the beach goes on past both ends
        k.ground(always, a, b, 288, 470, 0, "sand", 128); k.box(always, a, b, 0, 9, 280, 288, "kerbstone", 1, 64, 16)
        for x in range(int(a), int(b), 64): q(always, [(x, 40, 286), (x + 64, 40, 286), (x + 64, 0, 286), (x, 0, 286)], "rail", .8, px=(0, 0, 64, 40))
    # behind the fence: a promenade, then the park
    k.box(always, 0, END, 0, 8.6, 276, 287, "kerbstone", 1, 64, 16)
    k.ground(always, x0, x1, 150, 278, 6, "slabs", 128, 1, 64); k.ground(always, x0, x1, -620, 146, 6, "grass", 128); k.box(always, x0, x1, 4, 10, 144, 151, "kerbstone", 1, 64, 16)

    def palm(x, z, y, tall, lean, seed, to=always):
        r = random.Random(seed); a = r.uniform(0, math.tau); bend = lambda t: (x + math.cos(a) * lean * t * t, y + tall * t, z + math.sin(a) * lean * t * t)
        rad = lambda t: 5.4 + 5.5 * max(0, 1 - t * 9) - 1.6 * t; steps = [0, .04, .1] + [i / 8 for i in range(1, 9)]; steps = sorted(set(steps))
        for t0, t1 in zip(steps, steps[1:]):
            k.tube(to, [(*bend(t0), rad(t0)), (*bend(t1), rad(t1))], "bark", 32, 7, 1, min(64, max(4, int(tall * (t1 - t0) * .9))))
        cx, cy, cz = bend(1); n = 11
        for i in range(n):
            p = i * math.tau / n + r.uniform(-.2, .2); long = r.uniform(70, 88); up = r.uniform(.15, .75) if i % 3 else 1.1; wide = 17; c, s = math.cos(p), math.sin(p)
            at = lambda f: (long * (f - .12 * f * f) * math.cos(up * .6), 26 * up * math.sin(f * 2.1) - 62 * f ** 2.3 * (1.25 - up * .5))
            for e in range(4):
                (d0, h0), (d1, h1) = at(e / 4), at((e + 1) / 4); tip = lambda d, h, w: (cx + c * d - s * w, cy + h, cz + s * d + c * w)
                for m in (-1, 1):                            # folded along the rib, like the real thing
                    q(to, [tip(d0, h0, 0), tip(d1, h1, 0), tip(d1, h1 - 6, wide * m), tip(d0, h0 - 6, wide * m)], "leaf", 1.05 if m > 0 else .8, px=(e * 24, 20, e * 24 + 24, 0 if m < 0 else 40))
        for i in range(4): b = i * 1.7 + seed; k.bulb if 0 else k.tube(to, [(cx + math.cos(b) * 5, cy - 9, cz + math.sin(b) * 5, 1), (cx + math.cos(b) * 5, cy - 5, cz + math.sin(b) * 5, 3.6), (cx + math.cos(b) * 5, cy - 1, cz + math.sin(b) * 5, 1)], "bark", 32, 5, .7)
    for i, x in enumerate(level["palms"]): palm(x + 2, 309, 0, 206 + 34 * ((i * 7) % 5) / 4, 20, i)
    for a, b in ((x0, -40), (END + 40, x1)):
        for x in range(int(a), int(b), 190): palm(x + rng.randrange(60), 305, 0, rng.randrange(200, 240), 22, x)
    for i in range(int((x1 - x0) / 150)):                    # the park
        x = x0 + i * 150 + rng.randrange(110); palm(x, rng.choice((108, 60, -20, -110, -230, -340)), 6, rng.randrange(170, 250), 26, i + 100, always)

    for i, (x, z) in enumerate((x, 262) for x in level["posts"]):          # promenade lamps
        k.tube(always, [(x, 6, z, 6), (x, 14, z, 5), (x, 18, z, 2.4), (x, 150, z, 1.9)], "steel", 8, 7, 1, 8)
        for s in (-1, 1): k.box(always, x - 1, x + 1, 148, 151, z, z + s * 16, "steel", 1) if s > 0 else k.box(always, x - 1, x + 1, 148, 151, z - 16, z, "steel", 1); k.box(always, x - 5, x + 5, 142, 147, z + s * 17 - 5, z + s * 17 + 5, "lamp", 2)
        k.beam(x, 142, z + 17, 6, 112, .05); k.halo((x, 144, z - 17), (1, 0), 20, 14, (255, 226, 160), .4)
    for x in range(int(x0) + 90, int(x1), 330):              # benches looking out to sea
        for y, z, d in ((22, 214, 12),): k.box(always, x, x + 58, y, y + 3, z, z + d, "planks", 1.1)
        for y in (30, 37): k.box(always, x, x + 58, y, y + 5, 211, 213, "planks", 1.1)
        for e in (x + 5, x + 50): k.box(always, e, e + 3, 6, 42, 209, 212, "steel", .8); k.box(always, e, e + 3, 6, 22, 222, 225, "steel", .8)
    for i, x in enumerate(level["huts"]):                    # beach bars on the promenade
        w, z, name, col = 128, 176, ("surf", "tacos", "ices")[i % 3], ((72, 252, 252), (252, 200, 72), (252, 120, 190))[i % 3]
        k.box(always, x, x + w, 6, 78, z - 70, z - 1, "planks", .9); k.box(always, x - 8, x + w + 8, 78, 84, z - 78, z + 8, "planks", .7)
        for j in range(0, w, 48): e = min(w, j + 48); q(always, [(x + j, 62, z), (x + e, 62, z), (x + e, 22, z), (x + j, 22, z)], "counter", 1.4, px=(0, 0, e - j, 40)); q(always, [(x + j, 58, z + .5), (x + e, 58, z + .5), (x + e, 36, z + .5), (x + j, 36, z + .5)], "counter", 2, px=(0, 4, e - j, 26))
        for j in range(0, w, 64): q(always, [(x + j, 76, z), (x + j + 64, 76, z), (x + j + 64, 62, z + 26), (x + j, 62, z + 26)], "awning", 1.1)
        k.box(always, x - 4, x + w + 4, 21, 25, z, z + 12, "planks", 1.2)
        sw, sh = 116 if name == "surf" else 84 if name == "tacos" else 74, 32; sx = x + (w - sw) / 2; q(always, [(sx, 86 + sh, z + 2), (sx + sw, 86 + sh, z + 2), (sx + sw, 86, z + 2), (sx, 86, z + 2)], name, 2); q(always, [(sx, 86 + sh, z - 1), (sx + sw, 86 + sh, z - 1), (sx + sw, 86, z - 1), (sx, 86, z - 1)], "black", 1)
        k.halo((x + w / 2, 102, z + 3), (1, 0), sw * .8, 40, col, .2); k.lamps.append((x + w / 2, 100, z + 14, 0, 0, 1, *(c / 255 for c in col), 5200)); k.lamps.append((x + w / 2, 50, z + 20, 0, -.2, 1, 1, .66, .3, 5200))
        for j in range(3):                                   # bar stools
            sx = x + 26 + j * 38; k.tube(always, [(sx, 6, z + 28, 4), (sx, 7, z + 28, 1), (sx, 21, z + 28, 1), (sx, 21.5, z + 28, 5), (sx, 24, z + 28, 5), (sx, 24.1, z + 28, .1)], "steel", 8, 7, .9, 8)
    line = sorted(level["posts"])                            # strings of coloured lights from lamp to lamp
    for a, b in zip(line, line[1:]):
        n = 15; at = lambda i: (a + (b - a) * i / n, 146 - 30 * (1 - (2 * i / n - 1) ** 2), 262)
        for i in range(n):
            (ax, ay, z), (bx, by, _) = at(i), at(i + 1); q(always, [(ax, ay + .7, z), (bx, by + .7, z), (bx, by - .3, z), (ax, ay - .3, z)], "black", 1)
            if i: k.bulb(always, ax, ay - 3, z, 2, ("bulb_r", "bulb_y", "bulb_b", "bulb_g", "bulb_p")[i % 5])

    # the city beyond the park: blocks of our own, some forward of others, sized to whole windows
    r = random.Random(33)
    def city(z, deep, low, high, shade):
        x = -1900
        while x < END + 1900:
            w, h, d = 16 * r.randrange(6, 12), 16 * r.randrange(low, high), 16 * r.randrange(0, deep)
            face = f"block{r.randrange(4)}"
            k.box(always, x, x + w, 0, h, z + d - 48, z + d, face, shade, 64, 64)
            k.box(always, x - 3, x + w + 3, h, h + 6, z + d - 51, z + d + 3, "black", 1)          # the roof's edge
            if r.random() < .45:                                   # a narrower top on some
                u = 16 * r.randrange(1, 3); k.box(always, x + u, x + w - u, h + 6, h + 6 + 16 * r.randrange(1, 4), z + d - 40, z + d - 8, face, shade * .9, 64, 64)
            elif r.random() < .3: k.bulb(always, x + w / 2, h + 12, z + d, 3, "bulb_r")
            x += w + 16 * r.choice((0, 0, 1))
    city(-760, 2, 14, 22, 1.0)                                     # behind, darker, fills the gaps
    city(-640, 6, 11, 24, 1.6)

    # out at sea
    def boat(x, z, long, seed, sail=True):
        r = random.Random(seed); n = 9; half = lambda t: 11 * math.sin(min(1, t * 1.5 + .28) * math.pi * .62) * (1 if t < .75 else 1 - (t - .75) * 3.4)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            for s in (-1, 1): q(inside, [(x + long * t0, 13 + 7 * t0 * t0, z + s * half(t0)), (x + long * t1, 13 + 7 * t1 * t1, z + s * half(t1)), (x + long * t1, 0, z + s * half(t1) * .5), (x + long * t0, 0, z + s * half(t0) * .5)], "kerbstone", 1.5, px=(0, 0, 8, 10))
            q(inside, [(x + long * t0, 11, z - half(t0)), (x + long * t1, 11, z - half(t1)), (x + long * t1, 11, z + half(t1)), (x + long * t0, 11, z + half(t0))], "planks", 1, px=(0, 0, 10, 20))
        k.box(inside, x + long * .3, x + long * .58, 11, 22, z - 6, z + 6, "kerbstone", 1.6, 64, 16); m = x + long * .62; k.tube(inside, [(m, 11, z, 1.1), (m, 150, z, .6)], "steel", 8, 5, 1, 8); k.bulb(inside, m, 152, z, 2, "bulb_r"); k.bulb(inside, x + long * .4, 25, z + 6.5, 1.6)
        if sail: q(inside, [(m - 1, 146, z), (x + 4, 146, z), (x + 4, 24, z), (m - 1, 24, z)], "sail", 1.2, px=(0, 0, 48, 64))
        k.halo((x + long * .4, 25, z), (1, 0), 16, 11, WARM, .4)
    for i, (x, z) in enumerate(((700, 1500), (1720, 1220), (2050, 2060), (3700, 1380), (4250, 2300), (5200, 1340), (6100, 1900))): boat(x, z, 88 + 14 * (i % 3), i, i % 3 != 1)
    X = level["pier"]                                        # the pier, with a big wheel at its end
    for z in range(520, 1500, 64): k.box(inside, X - 40, X + 40, 38, 43, z, z + 64, "planks", 1)
    for z in range(530, 1500, 120):
        for s in (-36, 36): k.tube(inside, [(X + s, 0, z, 4), (X + s, 40, z, 3.4)], "bark", 32, 6, .8); k.box(inside, X + s - 1, X + s + 1, 43, 62, z, z + 2, "steel", 1)
        k.tube(inside, [(X - 36, 43, z + 40, 1.5), (X - 36, 104, z + 40, 1.2)], "steel", 8, 5, 1, 8); k.bulb(inside, X - 36, 106, z + 40, 4); k.halo((X - 36, 106, z + 40), (1, 0), 24, 18, WARM, .5)
    for s in (-37, 37): k.box(inside, X + s - 1, X + s + 1, 60, 63, 520, 1500, "planks", 1)
    k.ground(inside, X - 260, X + 260, 1440, 1660, 43, "planks", 64)
    for sx in range(-250, 251, 100):
        for sz in (1450, 1640): k.tube(inside, [(X + sx, 0, sz, 5), (X + sx, 43, sz, 5)], "bark", 32, 6, .8)
    R, cy, cz = 340, 447, 1550; cols = ("bulb_p", "bulb_b", "bulb_y", "bulb_g", "bulb_r")
    for side in (-18, 18):
        for i in range(54):
            p, r = i * math.tau / 54, (i + 1) * math.tau / 54; e = lambda a, d: (X + math.cos(a) * d, cy + math.sin(a) * d, cz + side)
            q(inside, [e(p, R), e(r, R), e(r, R - 10), e(p, R - 10)], "steel", 1.7); q(inside, [e(p, R * .62), e(r, R * .62), e(r, R * .62 - 5), e(p, R * .62 - 5)], "steel", 1.7); k.bulb(inside, *e(p, R + 6), 7, cols[i % 5])
            if i % 3 == 0:
                w = (math.sin(p) * 2.8, -math.cos(p) * 2.8); a, b = e(p, 12), e(p, R); q(inside, [(a[0] - w[0], a[1] - w[1], a[2]), (a[0] + w[0], a[1] + w[1], a[2]), (b[0] + w[0], b[1] + w[1], b[2]), (b[0] - w[0], b[1] - w[1], b[2])], "steel", 1)
                for d in range(60, 330, 45): k.bulb(inside, *e(p, d), 4.6, cols[(i // 3 + d // 45) % 5])
        for s in (-1, 1): q(inside, [(X - 7, cy, cz + side * 1.6), (X + 7, cy, cz + side * 1.6), (X + 7 + s * 190, 43, cz + side * 3), (X - 7 + s * 190, 43, cz + side * 3)], "steel", 1.1)
    k.box(inside, X - 14, X + 14, cy - 14, cy + 14, cz - 30, cz + 30, "plate", 1.3)
    for i in range(18):                                      # the cabins: a floor, a door to lean on, a roof, a light inside
        p = i * math.tau / 18; x, y = X + math.cos(p) * R, cy + math.sin(p) * R; pic = ("plate", "planks", "barrier")[i % 3]
        k.box(inside, x - 1.5, x + 1.5, y - 14, y, cz - 18, cz + 18, "steel", 1); k.box(inside, x - 20, x + 20, y - 18, y - 13, cz - 16, cz + 16, pic, 1.4, 40, 16); k.box(inside, x - 18, x + 18, y - 50, y - 33, cz - 15, cz + 15, pic, 1.2, 40, 16)
        for u in (-17, 15): k.box(inside, x + u, x + u + 2, y - 33, y - 18, cz - 15, cz + 15, "steel", 1)
        k.bulb(inside, x, y - 21, cz, 3)
    for axis in ((1, 0),): k.halo((X, cy, cz - 24), axis, 500, 500, (200, 120, 220), .16)
    for i, x in enumerate(range(int(x0) + 300, int(x1), 640)): z = 1000 + 150 * (i % 4); k.tube(inside, [(x, -1, z, 7), (x, 10, z, 6), (x, 24, z, 2)], "plate", 48, 6); k.bulb(inside, x, 27, z, 2.6, "bulb_r"); k.halo((x, 27, z), (1, 0), 14, 14, RED, .4)
    for side, X2 in ((-1, x0 + 260), (1, x1 - 260)):         # rocks and a lighthouse close off each end
        r = random.Random(side)
        for i in range(34):
            x, z, s = X2 + r.uniform(-170, 170), 440 + i * 22, r.uniform(16, 44); pts = [[(x + math.cos(a * 1.05 + j) * s * w * r.uniform(.8, 1.2), h * s, z + math.sin(a * 1.05 + j) * s * w * r.uniform(.8, 1.2)) for a in range(7)] for j, (h, w) in enumerate(((-.1, 1.1), (.5, .95), (.9, .4)))]
            for lo, hi in zip(pts, pts[1:]):
                for a in range(6): b = (a + 1) % 6; q(inside, [hi[a], hi[b], lo[b], lo[a]], "kerbstone", .55 + .1 * (a % 3), px=(a * 8, 0, a * 8 + 8, 16))
            q(inside, [pts[2][0], pts[2][1], pts[2][3], pts[2][4]], "kerbstone", .8, px=(0, 0, 16, 16))
        z = 1240; k.tube(inside, [(X2, 0, z, 70), (X2, 26, z, 52)], "kerbstone", 64, 9, .8, 16)
        for j in range(6): k.tube(inside, [(X2, 24 + j * 40, z, 27 - j * 1.7), (X2, 64 + j * 40, z, 25.3 - j * 1.7)], ("kerbstone", "plate")[j % 2], 64, 12, 1.3 if j % 2 == 0 else 1.1, 14)
        k.tube(inside, [(X2, 264, z, 22), (X2, 268, z, 22)], "steel", 8, 12, 1, 8); k.tube(inside, [(X2, 268, z, 11), (X2, 290, z, 11)], "lamp", 8, 10, 2, 8); k.tube(inside, [(X2, 290, z, 16), (X2, 306, z, 1)], "plate", 60, 10); k.halo((X2, 279, z - 12), (1, 0), 90, 60, (255, 240, 200), .6); k.halo((X2, 279, z), (0, 1), 90, 60, (255, 240, 200), .6)


# ---------------- round 4
def bridge(level, k):
    x0, x1 = level["across"]; q, always, inside = k.quad, k.always, k.inside; END = level["wall"][-1][0]; deep = level["sea"]["y"]; rng = random.Random(4)
    A, B, C, F = 320, 480, 496, 900                          # the walkway, a kerb wall, the carriageway up to F
    for a, b in ((x0, 0), (END, x1)): k.ground(always, a, b, A, B, 0, "concrete", 64); k.box(always, a, b, 0, 32, A - 14, A, "kerbstone", .8, 64, 16)
    k.box(always, x0, x1, 0, 13, B - 1, C, "barrier", 1, 64, 13)
    k.ground(always, x0, x1, C, F, 0, "asphalt", 128, 1.1)
    for x in range(int(x0), int(x1), 64):
        for z in ((C + F) / 2 - 4, (C + F) / 2 + 4): q(always, [(x, .5, z - 1.6), (x + 64, .5, z - 1.6), (x + 64, .5, z + 1.6), (x, .5, z + 1.6)], "yellow", 1.3)
        if x // 64 % 2:
            for z in (C + 103, F - 103): q(always, [(x, .5, z - 1.8), (x + 56, .5, z - 1.8), (x + 56, .5, z + 1.8), (x, .5, z + 1.8)], "white", 1.2)
        for z in (C + 9, F - 9): q(always, [(x, .5, z - 1.4), (x + 64, .5, z - 1.4), (x + 64, .5, z + 1.4), (x, .5, z + 1.4)], "white", 1.1)
    # what carries the deck: plate girders along it, beams across it. You see them through the holes
    for z in (A - 10, B, 690, F + 4): k.box(always, x0, x1, -46, -3, z - 5, z + 5, "plate", .9, 64, 46)
    for x in range(int(x0), int(x1), 256): k.box(always, x - 8, x + 8, -40, -8, A - 10, F + 4, "plate", .8, 64, 32)
    k.ground(always, x0, x1, C, F, -3, "black", 256)
    for x0_, x1_, x2_, x3_ in level["holes"]:                # broken slab edges
        for (a, za), (b, zb) in (((x0_, 384), (x2_, 480)), ((x1_, 384), (x3_, 480)), ((x0_, 384), (x1_, 384))):
            n = max(1, int(math.hypot(b - a, zb - za) // 60))
            for i in range(n):
                p, r = ((a + (b - a) * e / n, za + (zb - za) * e / n) for e in (i, i + 1)); q(always, [(p[0], 0, p[1]), (r[0], 0, r[1]), (r[0], -12, r[1]), (p[0], -12, p[1])], "concrete", .9, px=(0, 0, 60, 12))
    # the far railing: posts, rails and the same red trusses as on your side
    k.box(inside, x0, x1, 0, 32, F, F + 14, "kerbstone", .8, 64, 16)
    def truss(a, b, z, to, low=32):
        """Uprights, diagonals and a top beam."""
        n = max(1, round((b - a) / 128)); step = (b - a) / n; top = 142
        k.box(to, a, b, top - 14, top, z - 7, z + 7, "plate", 1.1)
        for i in range(n + 1):
            x = a + i * step; k.box(to, x - 7, x + 7, low, top - 12, z - 6, z + 6, "plate", 1)
            if i < n:
                u, v = (x, x + step) if i % 2 else (x + step, x); w = 8 if u < v else -8
                for e in (-5, 5): q(to, [(v - w, top - 12, z + e), (v + w, top - 12, z + e), (u + w, low, z + e), (u - w, low, z + e)], "plate", 1, px=(0, 0, 16, 64))
    def rail(a, b, z, to):
        for y in (44, 58, 72): k.box(to, a, b, y, y + 3, z - 1.5, z + 1.5, "steel", 1)
        for x in range(int(a), int(b), 64): k.box(to, x - 2, x + 2, 32, 76, z - 2, z + 2, "steel", 1)
    x, i = x0, 0
    while x < x1: n = min(x1, x + 1024); (truss if i % 2 else rail)(x, n, F + 7, inside); x = n; i += 1
    for a, b in ((x0, -10), (END + 10, x1)): truss(a, b, A - 7, always)
    for a, b in level["trusses"]: k.box(always, a, b, 126, 142, A - 24, A - 10, "plate", 1.1)          # finishes the original's, which run off its screen
    # ---- the towers and the cables
    legs, peak, span = (A - 74, F + 74), 830, level["towers"]
    for x in span:
        for z in legs:
            for y0, y1, w in ((deep - 10, -60, 34), (-60, 330, 28), (330, peak, 23)): k.box(always if z < 500 else inside, x - w, x + w, y0, y1, z - w * .8, z + w * .8, "plate", 1.05)
            k.box(always if z < 500 else inside, x - 60, x + 60, deep - 20, deep + 26, z - 60, z + 60, "concrete", 1)
            k.box(always, x - 32, x + 32, peak, peak + 12, z - 28, z + 28, "plate", 1.2); k.tube(always, [(x, peak + 12, z, 3), (x, peak + 50, z, 1)], "steel", 8, 5, 1, 8); k.bulb(always, x, peak + 54, z, 7, "bulb_r")
            for axis in ((1, 0), (0, 1)): k.halo((x, peak + 54, z), axis, 60, 60, RED, .5)
            for s in (-1, 1): k.lamps.append((x + s * 40, 70, z + (24 if z < 500 else -24), s * .3, .2, 1 if z < 500 else -1, 1, .5, .3, 3800))
        for y0, y1 in ((286, 326), (560, 596), (770, 806)): k.box(always, x - 14, x + 14, y0, y1, legs[0], legs[1], "plate", 1)
        for y0 in (326, 596):                                # great crosses between the legs
            y1 = 560 if y0 == 326 else 770
            for e in (-6, 6):
                for a, b in (legs, legs[::-1]):
                    for j in range(8):
                        z0, z1, h0, h1 = a + (b - a) * j / 8, a + (b - a) * (j + 1) / 8, y0 + (y1 - y0) * j / 8, y0 + (y1 - y0) * (j + 1) / 8; q(always, [(x + e, h1 + 11, z1), (x + e, h0 + 11, z0), (x + e, h0 - 11, z0), (x + e, h1 - 11, z1)], "plate", .85, px=(0, 0, 64, 22))
        for z in range(A, F, 72): k.bulb(always, x, 283, z, 3); k.halo((x, 283, z), (0, 1), 20, 14, WARM, .35)
    ends = [span[0] - 1900, *span, span[-1] + 1900]
    for a, b in zip(ends, ends[1:]):
        mid, half, low = (a + b) / 2, (b - a) / 2, 172 if a in span and b in span else 172
        at = lambda x: low + (peak - low) * ((x - mid) / half) ** 2
        for z in legs:
            to = always if z < 500 else inside; n = 40
            for i in range(n):
                p, r = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                if r < x0 - 400 or p > x1 + 400: continue
                hp, hr = at(p), at(r); w = 6
                for dy, dz in ((w, 0), (0, w)): q(to, [(p, hp + dy, z + dz), (r, hr + dy, z + dz), (r, hr - dy, z - dz), (p, hp - dy, z - dz)], "rope", 1.1, px=(0, 0, 64, 8))
                if i % 2 == 0: k.bulb(to, p, hp + 9, z, 3.2); k.halo((p, hp + 9, z), (1, 0), 15, 12, WARM, .3)
                if hp > 60:
                    for dx, dz in ((1.3, 0), (0, 1.3)): q(to, [(p - dx, hp, z - dz), (p + dx, hp, z + dz), (p + dx, -10, z + dz), (p - dx, -10, z - dz)], "steel", 1)
                k.box(to, p - 5, p + 5, -14, -6, min(z, A - 10 if z < 500 else F), max(z, A - 10 if z < 500 else F), "plate", .9)
    # ---- lamps down the middle wall, one arm each way
    for x, h, z, *_ in level["lamps"]:
        if h < 150: continue
        s = 1 if z > 489 else -1
        if s < 0: k.tube(always, [(x, 0, 489, 6), (x, 26, 489, 5), (x, 27, 489, 3), (x, 212, 489, 2)], "steel", 8, 8, 1, 8)
        k.box(always, x - 1.4, x + 1.4, 207, 211, min(489, z), max(489, z), "steel", 1); k.box(always, x - 6, x + 6, 200, 206, z - 13, z + 13, "steel", .9); q(always, [(x - 5, 199.5, z - 12), (x + 5, 199.5, z - 12), (x + 5, 199.5, z + 12), (x - 5, 199.5, z + 12)], "lamp", 2); k.beam(x, 199, z, .2, pool=s > 0 or not any(h[2] - 90 < x < h[3] + 90 for h in level["holes"]))
    # ---- the road itself: signs over it, and what people left when the trouble started
    for i, x in enumerate(level["signs"]):
        for z in (C - 7, F + 7): k.tube(always, [(x, 0, z, 5), (x, 262, z, 4)], "steel", 8, 7, 1, 8)
        for y in (226, 256): k.box(always, x - 2, x + 2, y, y + 4, C - 7, F + 7, "steel", 1)
        for name, z, w in (("way_city", 590, 160), ("way_dock", 790, 130)):
            for e, (a, b) in ((-4, (z - w / 2, z + w / 2)), (4, (z + w / 2, z - w / 2))): q(always, [(x + e, 268, a), (x + e, 268, b), (x + e, 218, b), (x + e, 218, a)], name if e < 0 else "steel", 1.6 if e < 0 else .7) if e < 0 else q(always, [(x + e, 268, a), (x + e, 268, b), (x + e, 218, b), (x + e, 218, a)], "black", 1)
    import street
    for name, x, z, way in level["cars"]: street.car(lambda *a, **b: q(always, *a, **b), name, x, z, 0, way)
    for x in level["cones"]:                                 # road works round the damage
        for i in range(4): k.box(always, x + i * 74, x + i * 74 + 60, 10, 24, C + 30, C + 34, "barrier", 1.2, 64, 14); k.box(always, x + i * 74 + 6, x + i * 74 + 10, 0, 28, C + 30, C + 34, "steel", 1); k.box(always, x + i * 74 + 50, x + i * 74 + 54, 0, 28, C + 30, C + 34, "steel", 1); k.bulb(always, x + i * 74 + 8, 31, C + 32, 2.6, "bulb_r" if i % 2 else "bulb_y")
    # ---- small craft far below
    for i, (x, z) in enumerate(((900, -300), (2300, 1500), (3300, -500), (4600, 1700), (5400, -200))):
        L = 150; k.box(always, x, x + L, deep, deep + 16, z - 18, z + 18, "kerbstone", 1.3, 64, 16); k.box(always, x + 20, x + 66, deep + 16, deep + 38, z - 12, z + 12, "kerbstone", 1.6, 64, 16); k.bulb(always, x + 40, deep + 48, z, 4, "bulb_r"); k.bulb(always, x + 70, deep + 28, z, 4); k.halo((x + 60, deep + 32, z), (1, 0), 70, 40, WARM, .4)
