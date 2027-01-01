"""Things lying about in the street, built as real 3D shapes instead of puffed-up pictures:
the phone box, weapons, food, money, crates. Shapes and surfaces are all drawn by code.

Each builder returns quads: four corners (x to the right, y up, z towards you, feet at 0,0,0),
a picture name, four picture positions and a brightness (2 = shines by itself)."""
import math
import numpy as np
from city import sheet, fill, glyph, SOLID
from street import speckle, crack

ITEM = 1.0                                                   # size of weapons and food; 1 = as in the original
WEAPONS, FOOD = {0x08, 0x09, 0x0A, 0x0B, 0x0C}, {0x3F, 0x40, 0x47, 0x4B}


# ---------------- surfaces
def glossy(col, w=32, h=16, shine=1.7, dark=.45):
    """A round, shiny surface: lit down one side, dark down the other."""
    s = sheet(w, h)
    for x in range(w):
        a = math.cos((x / w) * math.tau - .7); k = dark + (1 - dark) * max(0, a * .5 + .5)
        if a > .965: k = shine
        s[:, x] = (*(min(255, int(c * k + (40 if k > 1.2 else 0))) for c in col), SOLID)
    return s

def booth(rng):
    """One side: silver frame, open window (see-through), orange kick panel, as in the original."""
    s = sheet(48, 104, (104, 108, 120)); frame, dk, lt = (104, 108, 120), (48, 50, 60), (176, 180, 194)
    fill(s, 0, 0, 48, 16, (40, 42, 50)); fill(s, 0, 0, 48, 2, lt); fill(s, 0, 15, 48, 16, dk)
    s[19:63, 6:42] = 0                                       # the window: nothing there
    for a, b, c in ((4, 17, 44), (63, 63, 44)): fill(s, 4, b, 44, b + 2, lt if b < 30 else dk)
    fill(s, 4, 17, 6, 65, lt); fill(s, 42, 17, 44, 65, dk); fill(s, 6, 40, 42, 42, frame)
    fill(s, 5, 67, 43, 99, (72, 12, 0)); fill(s, 6, 68, 42, 98, (196, 52, 8)); fill(s, 6, 68, 42, 69, (240, 110, 36)); fill(s, 9, 72, 39, 94, (110, 30, 0)); fill(s, 10, 73, 38, 93, (150, 40, 4))
    for y in range(74, 92, 2): s[y, 11 + y // 2 % 2:37:2, :3] = (176, 52, 10)
    for x0, x1 in ((0, 4), (44, 48)): fill(s, x0, 16, x1, 104, frame); fill(s, x0, 16, x0 + 1, 104, lt); fill(s, x1 - 1, 16, x1, 104, dk)
    fill(s, 0, 100, 48, 104, dk)
    for _ in range(3): crack(s, rng, 8 + rng.random() * 32, 70 + rng.random() * 24, 14, (60, 16, 4))
    return s

def telephone():
    """The phone on the back wall."""
    s = sheet(20, 30, (30, 32, 40)); fill(s, 1, 1, 19, 29, (120, 124, 136)); fill(s, 2, 2, 18, 9, (30, 60, 30)); fill(s, 3, 3, 17, 7, (150, 210, 120))
    for i in range(3):
        for j in range(4): fill(s, 9 + i * 3, 11 + j * 4, 11 + i * 3, 13 + j * 4, (230, 230, 230))
    fill(s, 2, 10, 7, 28, (20, 20, 24)); fill(s, 2, 10, 7, 14, (54, 54, 62)); fill(s, 2, 24, 7, 28, (54, 54, 62)); return s

def planks(rng, plain=False):
    s = speckle(sheet(48, 48, (150, 88, 36)), rng, .12, .82, 1.15, 2)
    for x in range(6, 42, 9): fill(s, x, 0, x + 1, 48, (72, 36, 10)); [fill(s, x + 2 + int(rng.integers(5)), int(rng.integers(44)), x + 3 + int(rng.integers(5)), 47, (120, 66, 24)) for _ in range(2)]
    for a in (0, 42): fill(s, 0, a, 48, a + 6, (186, 116, 52)); fill(s, a, 0, a + 6, 48, (186, 116, 52))
    fill(s, 6, 6, 42, 7, (72, 36, 10)); fill(s, 6, 6, 7, 42, (72, 36, 10))
    for x in (2, 45):
        for y in (2, 45): fill(s, x, y, x + 1, y + 1, (40, 24, 12))
    if not plain: fill(s, 11, 18, 37, 30, (220, 216, 196)); [glyph(s, ch, 14 + i * 7, 21, 1, (170, 24, 24), SOLID) for i, ch in enumerate("TNT")]
    return s

def stripes(a, b, w=48, h=10):
    s = sheet(w, h, a)
    for y in range(h):
        for x in range(w):
            if (x + y) // 7 % 2: s[y, x, :3] = b
    return s

def meat():
    s = glossy((172, 84, 30), 32, 24, 1.35, .5)
    for k in range(4): fill(s, 3 + k * 8, 3, 5 + k * 8, 20, (96, 40, 12))
    return s

def money():
    s = glossy((196, 150, 84), 48, 32, 1.25, .5)
    for x in (2, 26): glyph(s, "S", x + 4, 11, 2, (30, 70, 20), SOLID); fill(s, x + 8, 8, x + 9, 27, (30, 70, 20))
    return s

def label(col, text, back):
    s = glossy(col, 48, 24, 1.8, .4)
    for x in range(48): k = .55 + .45 * max(0, math.cos(x / 48 * math.tau - .7)); s[7:20, x, :3] = np.array(back) * k
    for i, ch in enumerate(text * 2): glyph(s, ch, 2 + i * 6 + (i >= len(text)) * (24 - len(text) * 6), 10, 1, (150, 20, 20), SOLID)
    return s

def amber():
    """Brown glass for the small pictures: dark in the middle, glowing at the sides, a white streak."""
    s = sheet(32, 16)
    for x in range(32):
        k = abs(((x + 5) % 16) / 8 - 1) ** 2; c = [a + (b - a) * k for a, b in zip((104, 34, 4), (232, 124, 44))]
        s[:, x] = (*(int(v) for v in ((255, 246, 226) if x in (3, 4) else c)), SOLID)
    return s

def pictures(atlas):
    s = sheet(64, 32, (206, 206, 214))                       # table linen, with a lace hem
    for x in range(64):
        k = .80 + .22 * math.sin(x * math.tau / 16); s[:, x, :3] = [min(255, int(c * k)) for c in (250, 250, 255)]
        for y in range(26, 32):
            if (x + y) % 3 == 0: s[y, x, :3] = (120, 120, 140)
        s[25, x, :3] = (150, 150, 168); s[31, x, :3] = (108, 108, 130)
    atlas.add("p_cloth", s); atlas.add("p_dome", glossy((178, 186, 204), 32, 16, 1.9, .34)); atlas.add("p_water", glossy((108, 160, 180), 32, 16, 1.5, .6))
    rng = np.random.default_rng(64); add = atlas.add
    add("p_booth", booth(rng)); add("p_phone", telephone()); add("p_sign", (lambda s: ([glyph(s, ch, 4 + i * 6, 3, 1, (236, 236, 228), SOLID) for i, ch in enumerate("TELEPHONE")], s)[1])(sheet(61, 13, (34, 36, 44))))
    add("p_crate", planks(rng)); add("p_wood", planks(rng, True)); add("p_bar", stripes((210, 30, 24), (214, 214, 210)))
    for n, c in dict(p_glass=(150, 72, 20), p_bat=(196, 134, 70), p_steel=(170, 176, 188), p_red=(210, 24, 24), p_white=(226, 226, 222), p_leaf=(48, 150, 48), p_brown=(96, 54, 24), p_grey=(96, 100, 110),
                     p_black=(40, 42, 50), p_gold=(250, 186, 36), p_teal=(72, 140, 136), p_orange=(240, 90, 24)).items(): add(n, glossy(c))
    add("p_drum", speckle(glossy((186, 84, 24), 64, 48, 1.15, .5), rng, .14, .7, 1.12, 2)); add(GLASS, amber()); add("p_edge", sheet(8, 8, (255, 206, 140))); add("p_alu", glossy((150, 152, 158), *G, 1.7, .32)); add("p_lead", glossy((206, 208, 214), *G, 1.3, .34)); add("p_meat", meat()); add("p_money", money()); add("p_pepper", label((210, 30, 30), "HOT", (230, 230, 226)))
    add("p_shine", sheet(8, 8, (252, 190, 72)))


# ---------------- shapes
def turned(rings, pic, w, h, parts=12, shade=1.0, axis="y"):
    """Spin a profile (height, radius) into a round thing. The picture goes once around it."""
    out, top, low = [], max(r[0] for r in rings), min(r[0] for r in rings)
    for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
        for j in range(parts):
            p, q = j * math.tau / parts, (j + 1) * math.tau / parts
            e = lambda a, y, r: (math.sin(a) * r, y, math.cos(a) * r) if axis == "y" else (y, math.sin(a) * r, math.cos(a) * r)
            v = lambda y: (top - y) / max(.01, top - low) * (h - .1); u0, u1 = j / parts * w, (j + 1) / parts * w - .05
            out.append(([e(p, h1, r1), e(q, h1, r1), e(q, h0, r0), e(p, h0, r0)], pic, ((u0, v(h1)), (u1, v(h1)), (u1, v(h0)), (u0, v(h0))), shade))
    return out

def slab(x0, x1, y0, y1, z0, z1, pic, w, h, shade=1.0, lid=None):
    full = ((0, 0), (w, 0), (w, h), (0, h)); lid = lid or pic
    return [([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], pic, full, shade), ([(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], pic, full, shade * .9),
            ([(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], pic, full, shade * .9), ([(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], pic, full, shade * .9),
            ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], lid, full if lid == pic else ((0, 0), (8, 0), (8, 8), (0, 8)), shade * 1.15), ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "black", ((0, 0), (8, 0), (8, 8), (0, 8)), .5)]

def move(faces, dx=0, dy=0, dz=0, k=1.0, tilt=0.0, turn=0.0):
    """Tilt in the picture plane, turn about the upright, scale, shift."""
    c, s, ct, st = math.cos(tilt), math.sin(tilt), math.cos(turn), math.sin(turn); out = []
    for pts, *rest in faces:
        new = []
        for x, y, z in pts:
            x, y = x * c - y * s, x * s + y * c; x, z = x * ct + z * st, -x * st + z * ct; new.append((x * k + dx, y * k + dy, z * k + dz))
        out.append((new, *rest))
    return out

G = (32, 16)                                                 # size of a glossy surface
def _phone():
    out = slab(-15, 15, 0, 76, -13, 13, "p_booth", 48, 104)[:4] + slab(-16.5, 16.5, 76, 80, -14.5, 14.5, "p_grey", *G) + slab(-14.5, 14.5, 0, 1.2, -12.5, 12.5, "p_grey", *G, shade=.7)
    out += slab(-6, 6, 32, 53, -12.6, -8, "p_phone", 20, 30, shade=1.1) + slab(-11, 11, 28, 30, -12.6, -5, "p_grey", *G)
    s = ((0, 0), (61, 0), (61, 13), (0, 13))
    for z, f in ((13.3, 1), (-13.3, -1)): out.append(([(-14 * f, 75.4, z), (14 * f, 75.4, z), (14 * f, 67, z), (-14 * f, 67, z)], "p_sign", s, 1.45))
    for x, f in ((15.3, 1), (-15.3, -1)): out.append(([(x, 75.4, 12 * f), (x, 75.4, -12 * f), (x, 67, -12 * f), (x, 67, 12 * f)], "p_sign", s, 1.45))
    return out

def panes(x, z, up=0.0):
    """The phone box's windows, as see-through quads: x, y, z, r, g, b, a."""
    out = []; blue, shine = (.22, .36, .95), (.75, .88, 1)
    for a, b in (((-11.2, 13), (11.2, 13)), ((11.2, -13), (-11.2, -13)), ((15, 9.8), (15, -9.8)), ((-15, -9.8), (-15, 9.8))):
        at = lambda u, y: (x + a[0] + (b[0] - a[0]) * u, up + y, z + a[1] + (b[1] - a[1]) * u)
        out += [(*at(u, y), *blue, al) for u, y, al in ((0, 62, .34), (1, 62, .30), (1, 30, .20), (0, 30, .22))]
        for u, w in ((.12, .10), (.30, .04), (.66, .07)): out += [(*at(q, y), *shine, .30) for q, y in ((min(1, u + .3), 61), (min(1, u + .3 + w), 61), (u + w, 31), (u, 31))]
    return out
GLASS, BROKEN = "p_amber", 0x109                             # what is drawn see-through; a bottle after it has been smashed on someone
BODY = ((13.4, 3.4), (14.6, 3.1), (15.8, 2.2), (16.8, 1.4), (18, 1.1), (20.4, 1.02), (20.4, 1.4), (21.2, 1.4))       # its shoulder and neck
CAP = ((21.2, 1.25), (22.4, 1.25), (22.4, 0))
JAGS = (1.9, 5.2, 9.4, 6.0, 3.0, 7.6, 11.2, 8.4, 4.2, 2.3, 6.6, 10.6, 7.4, 5.4, 2.0, 4.6, 8.8, 12.0, 9.0, 3.6, 2.6, 7.0, 10.0, 6.2)       # how far up it is broken off, all the way round

def blown(rings, parts=24):
    """Something turned out of glass. Behind the four corners of a face come the same corners a hair further out: that says where the surface looks."""
    out = []; way = []
    for (h0, r0), (h1, r1) in zip(rings, rings[1:]): n = math.hypot(h1 - h0, r1 - r0) or 1; way.append(((h1 - h0) / n, (r0 - r1) / n))
    for i, ((h0, r0), (h1, r1)) in enumerate(zip(rings, rings[1:])):
        ends = []
        for o in (i - 1, i + 1):                             # smooth across a gentle bend
            a = way[i]; b = way[o] if 0 <= o < len(way) and a[0] * way[o][0] + a[1] * way[o][1] > .5 else a; ends.append((a[0] + b[0], a[1] + b[1]))
        for j in range(parts):
            p, q = j * math.tau / parts, (j + 1) * math.tau / parts; pts = []
            for far in (0, .01): pts += [(math.sin(a) * (r + n * far), h + up * far, math.cos(a) * (r + n * far)) for a, h, r, (n, up) in ((p, h1, r1, ends[1]), (q, h1, r1, ends[1]), (q, h0, r0, ends[0]), (p, h0, r0, ends[0]))]
            u0, u1 = j / parts * G[0], (j + 1) / parts * G[0] - .05; out.append((pts, GLASS, ((u0, 1), (u1, 1), (u1, 14), (u0, 14)), 1.0))
    return out

def _bottle(): return blown(((0, 0), (0, 2.9), (.6, 3.4), BODY[0]) + BODY[1:]) + turned(CAP, "p_white", *G)

def _broken():
    """What is left after the smash: neck, shoulder and long sharp teeth, their edges catching the light."""
    out, n, r = [], len(JAGS), 3.4
    for j in range(n):
        p, q, a, b = j * math.tau / n, (j + 1) * math.tau / n, JAGS[j], JAGS[(j + 1) % n]; pts = []
        for far in (0, .01): pts += [(math.sin(t) * (r + far), h, math.cos(t) * (r + far)) for t, h in ((p, 13.4), (q, 13.4), (q, b), (p, a))]
        u0, u1 = j / n * G[0], (j + 1) / n * G[0] - .05; out.append((pts, GLASS, ((u0, 1), (u1, 1), (u1, 14), (u0, 14)), 1.0))
        e = lambda t, h, k: (math.sin(t) * k, h, math.cos(t) * k)
        for k0, k1, up in ((r + .03, r - .24, 0), (r + .03, r + .03, .28)): out.append(([e(p, a, k0), e(q, b, k0), e(q, b + up, k1), e(p, a + up, k1)], "p_edge", ((2, 2), (6, 2), (6, 6), (2, 6)), 1.25 if j % 3 else 1.6))
    return out + blown(BODY) + turned(CAP, "p_white", *G)
def _knife():
    out = turned(((0, 0), (0, 1.1), (1, 1.3), (1.4, .9)), "p_white", *G, parts=8) + slab(-3, 3, 9, 10.3, -1.1, 1.1, "p_orange", *G)
    for k in range(5): out += slab(-1.05, 1.05, 1.4 + k * 1.52, 2.92 + k * 1.52, -.8, .8, "p_black" if k % 2 else "p_orange", *G)
    for z in (1, -1):                                        # a blade with an edge: thick at the back, sharp at the front
        for (xa, za), (xb, zb), sh in (((-1.5, .5), (.4, .45), 1.45), ((.4, .45), (1.7, 0), 1.0)): out.append(([(xa, 21, za * z), (xb if xb < 1 else 1.0, 21 if xb < 1 else 20.4, zb * z), (xb, 10.3, zb * z), (xa, 10.3, za * z)], "p_steel", ((2, 0), (6, 0), (6, 15), (2, 15)), sh))
        out.append(([(-1.5, 21, .5 * z), (-1.1, 24, 0), (-1.1, 24, 0), (1.0, 20.4, 0)], "p_steel", ((2, 0), (6, 0), (6, 4), (2, 4)), 1.4))
    return out + [([(-1.5, 21, .5), (-1.5, 21, -.5), (-1.5, 10.3, -.5), (-1.5, 10.3, .5)], "p_steel", ((2, 0), (6, 0), (6, 15), (2, 15)), .7)]
def _bat():
    out = turned(((0, 0), (0, 1.5), (.5, 1.75), (1.3, 1.75), (1.7, 1)), "p_white", *G)
    for k in range(5): y = 1.7 + k * 1.75; out += turned(((y, 1.02), (y + .3, 1.2), (y + 1.4, 1.2), (y + 1.75, 1.02)), "p_black", *G, shade=1.2)
    return out + turned(((10.4, 1.3), (11.6, 1.3)), "p_orange", *G, shade=1.4) + turned(((11.6, 1.05), (17, 1.25), (22, 1.7), (27, 2.15), (35.6, 2.3)), "p_alu", *G, parts=16) + turned(((35.6, 2.35), (36.8, 2.35), (37.6, 1.7), (38, 0)), "p_black", *G, parts=16)
def _pipe():
    out = turned(((0, .9), (0, 1.75)), "p_black", *G) + turned(((0, 1.75), (32.6, 1.75)), "p_lead", *G, parts=14) + turned(((32.6, 1.75), (32.6, 2.5), (33.2, 2.8), (36.4, 2.8), (37, 2.5), (37, 1.75)), "p_grey", *G, parts=14, shade=1.35) + turned(((37, 1.8), (39.6, 1.8)), "p_lead", *G, parts=14)
    n = 12; rings = []                                       # the elbow, bent round to one side
    for k in range(5):
        a = k / 4 * math.pi / 2; c, s = math.cos(a), math.sin(a); rings.append([(3 - 3 * c + math.cos(t) * 1.8 * c, 39.6 + 3 * s - math.cos(t) * 1.8 * s, math.sin(t) * 1.8) for t in (i * math.tau / n for i in range(n))])
    rings.append([(x + 1.6, y, z) for x, y, z in rings[-1]]); lip = [(x + .1, 42.6 + (y - 42.6) * 1.25, z * 1.25) for x, y, z in rings[-1]]; rings += [lip, [(x + 1.3, y, z) for x, y, z in lip]]
    for i, (p, q) in enumerate(zip(rings, rings[1:])):
        for j in range(n): e = (j + 1) % n; u = j / n * G[0]; out.append(([q[j], q[e], p[e], p[j]], "p_lead", ((u, 2), (u + 2.6, 2), (u + 2.6, 12), (u, 12)), 1.1))
    for j in range(n): e = (j + 1) % n; out.append(([rings[-1][j], rings[-1][e], (rings[-1][0][0] - .5, 42.6, 0), (rings[-1][0][0] - .5, 42.6, 0)], "p_black", ((1, 1), (3, 1), (3, 3), (1, 3)), .8))
    return out
def _pepper(): return turned(((0, 0), (0, 2.6), (.6, 2.8), (6.4, 2.1)), "p_glass", *G, shade=1.5) + turned(((1, 2.82), (4, 2.5)), "p_pepper", 48, 24) + turned(((6.4, 2.5), (8.6, 2.4)), "p_red", *G, shade=1.3) + turned(((8.6, 2.4), (10, 1.9), (10.6, 0)), "p_orange", *G, shade=1.4)
PLATE = turned(((0, 0), (0, 5), (1.2, 8.2), (1.6, 8), (1, 5), (1, 0)), "p_white", *G, shade=1.15)
def _apple(): return PLATE + move(turned(((0, 0), (.3, 2.6), (2.5, 5), (5.5, 5.6), (8.4, 4.6), (9.4, 2.5), (8.4, 0)), "p_red", *G, shade=1.15), dy=1) + move(turned(((0, .5), (3.6, .4)), "p_brown", *G, parts=5), dy=9.4) + \
    [([(0, 13, 0), (3, 14.6, 1), (5, 13, 1), (2.4, 12, 0)], "p_leaf", ((3, 0), (6, 0), (6, 9), (3, 9)), 1.2)]
def _beef(): return PLATE + move(turned(((-7, 0), (-6.6, 2.6), (-3, 5), (2, 4.9), (5, 3), (6.4, 1.4)), "p_meat", 32, 24, axis="x", shade=1.15), dy=5.4) + \
    move(turned(((6, 1.2), (10.4, 1.1), (10.6, 2), (12, 2), (12.2, 0)), "p_white", *G, axis="x", parts=8, shade=1.15), dy=5.4)
def _bag(): return turned(((0, 0), (0, 5), (1, 7), (5, 7.6), (9, 5.8), (11.6, 2.6)), "p_money", 48, 32, shade=1.1) + turned(((11.4, 2.9), (12.4, 2.9)), "p_red", *G) + turned(((12.4, 2.6), (15.4, 4), (14.6, 0)), "p_money", 48, 8)
def _gold():
    def bar(x, y):
        a, b, h, d0, d1 = 4.4, 3.2, 4.2, 3.4, 2.3
        g = lambda p, sh: (p, "p_gold", ((8, 1), (8.9, 1), (8.9, 14), (8, 14)), sh * 1.15)
        P = lambda sx, top, sz: (x + sx * (b if top else a), y + (h if top else 0), sz * (d1 if top else d0) * 2)
        return [g([P(-1, 1, s), P(1, 1, s), P(1, 0, s), P(-1, 0, s)], 1) for s in (1, -1)] + [g([P(s, 1, -1), P(s, 1, 1), P(s, 0, 1), P(s, 0, -1)], .6) for s in (1, -1)] + [g([P(-1, 1, -1), P(1, 1, -1), P(1, 1, 1), P(-1, 1, 1)], 1.35)]
    return bar(-4.8, 0) + bar(4.8, 0) + bar(0, 4.2)
def _crate(): return slab(-20, 20, 0, 44, -17, 17, "p_crate", 48, 48)[:4] + slab(-20, 20, 0, 44, -17, 17, "p_wood", 48, 48)[4:]
def _drum():
    out = turned(((0, 15), (17, 15), (17.4, 16), (18.6, 16), (19, 15), (35, 15), (35.4, 16), (36.6, 16), (37, 15), (53, 15), (53, 15.8), (55, 15.8), (55, 14.4), (53.4, 14.4), (53.4, 0)), "p_drum", 64, 48, parts=16)
    return out
def _tyres():
    out = []
    for k in range(4): y = k * 13.5; out += turned(((y + 1, 9), (y, 13), (y + 1.5, 18), (y + 4.5, 19.4), (y + 9, 19.4), (y + 12, 18), (y + 13.4, 13), (y + 12, 9), (y + 1, 9)), "p_black", *G, parts=16, shade=1.1)
    return out
def _cone(): return slab(-11, 11, 0, 2.5, -11, 11, "p_orange", *G, shade=.8) + turned(((2.5, 8), (12, 6.1)), "p_orange", *G) + turned(((12, 6.1), (20, 4.4)), "p_white", *G) + turned(((20, 4.4), (34, 1.6), (34, 0)), "p_orange", *G)
def _lamp():
    out = turned(((0, 5), (4, 5), (4.4, 1.7)), "p_grey", *G)
    for k in range(6): out += turned(((4.4 + k * 5, 1.7), (9.4 + k * 5, 1.7)), "p_red" if k % 2 else "p_white", *G, parts=8)
    return out + turned(((34.4, 2.6), (35.4, 3.6), (41, 3.4), (43, 2), (43.5, 0)), "p_shine", 8, 8, shade=2, parts=10)
def _barrier():
    out = slab(-20, 20, 24, 34, -1.5, 1.5, "p_bar", 48, 10) + slab(-20, 20, 13, 18, -1.5, 1.5, "p_bar", 48, 10)
    for x in (-17, 17):
        for s in (-1, 1):
            a, b = (x, 36, s * 1.5), (x, 0, s * 10); g = ((0, 0), (32, 0), (32, 16), (0, 16))
            out += [([(x - 1.3, 36, a[2]), (x + 1.3, 36, a[2]), (x + 1.3, 0, b[2]), (x - 1.3, 0, b[2])], "p_steel", g, .9), ([(x, 36, a[2] - 1.3), (x, 36, a[2] + 1.3), (x, 0, b[2] + 1.3), (x, 0, b[2] - 1.3)], "p_steel", g, .8)]
    return out
def _postbox():
    out = slab(-14, 14, 0, 38, -14, 14, "p_teal", *G); arc = [(math.cos(a) * 14, 38 + math.sin(a) * 14) for a in np.linspace(math.pi, 0, 9)]
    for (z0, y0), (z1, y1) in zip(arc, arc[1:]):
        out.append(([(-14, y0, z0), (14, y0, z0), (14, y1, z1), (-14, y1, z1)], "p_teal", ((2, 0), (9, 0), (9, 15), (2, 15)), 1.15))
        for x in (-14, 14): out.append(([(x, 38, z0), (x, y0, z0), (x, y1, z1), (x, 38, z1)], "p_teal", ((8, 0), (12, 0), (12, 15), (8, 15)), 1))
    out.append(([(-10, 44, 14.6), (10, 44, 14.6), (10, 39, 14.6), (-10, 39, 14.6)], "black", ((0, 0), (8, 0), (8, 8), (0, 8)), 1)); return out

def _table():
    """A round table: a cloth that hangs in folds, a silver dome on a tray."""
    out, n = [], 24
    def ring(h, r, wave): return [(math.sin(a * math.tau / n) * (r + wave * (1 if a % 2 else -1)), h, math.cos(a * math.tau / n) * (r + wave * (1 if a % 2 else -1))) for a in range(n)]
    rows = [ring(27, 17.5, 0), ring(25.5, 18.6, .3), ring(14, 19.2, 1.2), ring(.6, 20.6, 1.9)]
    for i, (hi, lo) in enumerate(zip(rows, rows[1:])):
        for a in range(n): b = (a + 1) % n; v0, v1 = ((0, 3), (3, 17), (17, 31.9))[i]; u = a % 8 * 8; out.append(([hi[a], hi[b], lo[b], lo[a]], "p_cloth", ((u, v0), (u + 7.9, v0), (u + 7.9, v1), (u, v1)), 1.45 if a % 2 else 1.0))
    for a in range(n): b = (a + 1) % n; out.append(([(0, 27, 0), (0, 27, 0), rows[0][b], rows[0][a]], "p_cloth", ((2, 1), (6, 1), (6, 4), (2, 4)), 1.48))
    return out + turned(((27.2, 0), (27.2, 11.5), (28, 12), (28.4, 11)), "p_steel", *G, parts=18) + turned(((28.2, 9.2), (31.5, 9), (34.6, 7), (36.6, 3.6), (37.2, 1.2), (38, 1.1), (39, 1.9), (40, 1.2), (40.3, 0)), "p_dome", 32, 16, parts=18, shade=1.45)


MAKERS = {0x45: _table, 0x11: _phone, 0x41: _crate, 0x19: _drum, 0x18: _tyres, 0x1B: _cone, 0x1C: _lamp, 0x1D: _barrier, 0x1F: _postbox,
          0x08: _knife, 0x09: _bottle, BROKEN: _broken, 0x0A: _bat, 0x0B: _pipe, 0x0C: _pepper, 0x3F: _bag, 0x40: _gold, 0x47: _beef, 0x4B: _apple}
LONG = {0x08: 24, 0x09: 22.4, BROKEN: 20.5, 0x0A: 38, 0x0B: 44.5, 0x0C: 10.6}                          # length of each model
REAL = {0x08: 17, 0x09: 19, BROKEN: 17.4, 0x0A: 37.5, 0x0B: 43, 0x0C: 8.5, 0x3F: .82, 0x40: .72, 0x47: .78, 0x4B: .78}      # length (weapons) or scale in the game
GRIP = {0x08: 5, 0x09: 18.6, BROKEN: 18.6, 0x0A: 5.6, 0x0B: 6, 0x0C: 4}

HOLD, LEAN = (-.6, -2.7), .42                                # in your own fist: where the handle runs, and how far it leans
NEAR = {0x08: .70, 0x09: .72, BROKEN: .72, 0x0A: .94, 0x0B: .84, 0x0C: .62}      # size there
THICK = {0x08: .84, 0x09: .82, BROKEN: .82, 0x0A: 1.14, 0x0B: 1.48, 0x0C: 1.74}  # radius of the handle there


def _rows(atlas, faces, whole=False):
    """Without an atlas: only what is made of glass, as x, y, z and where the surface looks."""
    rows = []
    if atlas is None: return np.array([(*p, *(b - a for a, b in zip(p, q))) for pts, pic, *_ in faces if pic == GLASS for p, q in zip(pts[:4], pts[4:])], np.float32).reshape(-1, 6)
    for pts, pic, uv, shade in faces:
        if pic == GLASS and not whole: continue
        x, y, _, _ = atlas.at[pic]
        for p, (u, v) in zip(pts, uv): rows.append((*p, x + u, y + v, shade))
    return np.array(rows, np.float32)

def in_fist(atlas, kind):
    """A weapon in your right hand: through the closed fingers, thumb side up, leaning forwards."""
    k = NEAR[kind]; c, s, g = math.cos(LEAN), math.sin(LEAN), GRIP[kind]; f = -1 if kind in (0x09, BROKEN) else 1; out = []
    for pts, *rest in MAKERS[kind]():                        # a bottle is held by the neck, upside down
        out.append(([(x * f * k + HOLD[0], (y - g) * f * k * c + z * k * s, -(y - g) * f * k * s + z * k * c + HOLD[1]) for x, y, z in pts], *rest))
    return _rows(atlas, out)

def measure(kind, im, pal):
    """Where a held weapon's grip and tip are in its original picture."""
    y, x = np.nonzero(im); p = np.stack((x + .5, y + .5), 1); mid = p.mean(0)
    if kind == 0x0C: return np.array((mid[0], y.max() + 1)), np.array((mid[0], y.min())), 1        # a shaker is always upright
    _, _, v = np.linalg.svd(p - mid, full_matrices=False); t = (p - mid) @ v[0]; w = np.abs((p - mid) @ v[1]); lo, hi = t.min(), t.max(); n = (hi - lo) * .3
    a, b = t < lo + n, t > hi - n
    if kind == 0x08: warm = pal[im[y, x]].astype(int); warm = warm[:, 0] - warm[:, 2]; low = warm[a].mean() > warm[b].mean()       # the wooden end
    else: low = w[a].mean() < w[b].mean()                                                                                       # the thin end
    g, e = (lo, hi) if low else (hi, lo)
    a, b, side = mid + v[0] * g, mid + v[0] * e, 1
    if kind == 0x0B:                                         # the straight part says where it points; the elbow, which way it is turned
        u = (b - a) / np.hypot(*(b - a)); t = (p - a) @ u; far = t.max(); s = p[t < far * .72]; m = s.mean(0); _, _, q = np.linalg.svd(s - m, full_matrices=False); u = q[0] if q[0] @ u > 0 else -q[0]
        t = (p - m) @ u; a, b = m + u * t.min(), m + u * t.max(); off = (p - m) @ np.array((-u[1], u[0])); side = 1 if off[t > t.max() - 5].mean() > 0 else -1
    return a, b, side

_made = {}                                                   # shaping a thing point by point is too slow to do every frame on a headset
def _once(key, make):
    if key not in _made: _made[key] = make()
    r = _made[key]
    return None if r is None else r.copy()


def wielded(atlas, kind, grip, tip, side=1):
    """A weapon in someone's hand, laid exactly over the original picture. Points are across, up."""
    d = tip - grip; n = float(np.hypot(*d)); k = n / LONG[kind]; ux, uy = d / max(n, .01); flip = kind in (0x09, BROKEN)
    out = _once(("laid", atlas, kind), lambda: _rows(atlas, MAKERS[kind]()))
    for at, here in ((0, 1),) + (((3, 0),) if atlas is None else ()):     # the points, then for glass where the surface looks
        x, y, z = (out[:, at + i].astype(np.float64) for i in range(3))
        q = LONG[0x09] * here - y if flip else y
        out[:, at] = grip[0] * here + ux * q * k + uy * x * k * side
        out[:, at + 1] = grip[1] * here + uy * q * k - ux * x * k * side
        out[:, at + 2] = z * k + 3 * here
    return out


def badge(atlas, kind):
    return _once(("badge", atlas, kind), lambda: _badge(atlas, kind))

def _badge(atlas, kind):
    """The thing seen from the front and a little above, filling -.7 to .7, furthest faces first."""
    if kind not in WEAPONS | FOOD | {BROKEN}: return None
    faces = MAKERS[kind](); a, b, lean = .5, .35, {0x0C: 0, 0x09: .45, BROKEN: .45}.get(kind, .8) if kind not in FOOD else 0
    if kind in FOOD: a = .3
    c, s, d, e, f, g = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(lean), math.sin(lean); out = []
    for pts, *rest in faces:
        new = []
        for x, y, z in pts:
            x, z = x * c + z * s, z * c - x * s; y, z = y * d - z * e, z * d + y * e; new.append((x * f + y * g, y * f - x * g, z))
        out.append((new, *rest))
    p = np.array([q for r in out for q in r[0]]); lo, hi = p.min(0), p.max(0); k = 1.4 / max(hi[0] - lo[0], hi[1] - lo[1]); m = (lo + hi) / 2
    out.sort(key=lambda r: sum(q[2] for q in r[0]) / len(r[0]))
    out = [r for r in out if (lambda q: (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]))(r[0]) != 0]
    return _rows(atlas, [([((x - m[0]) * k, (y - m[1]) * k, (z - m[2]) * k) for x, y, z in pts], *rest) for pts, *rest in out], True)


def press(atlas, up):
    """A stamping press's two plates and their rods, up into the head of the machine."""
    from places import PLATES
    out = []
    for dx, dz in PLATES:
        one = slab(-22, 22, 0, 13, -21, 21, "p_steel", *G, shade=1.1, lid="p_grey") + slab(-18, 18, 13, 18, -17, 17, "p_grey", *G) + slab(-23, 23, 3, 8, -22, 22, "p_bar", 48, 10, lid="p_grey")
        out += move(one + turned(((18, 9), (max(26, 178 - up), 9)), "p_steel", *G, shade=1.1) + turned(((18, 13), (26, 13), (26, 9)), "p_grey", *G), dx=dx, dz=dz)
    return _rows(atlas, out)


def drip(atlas, stage, up):
    """Water at the mouth of a gutter pipe: swelling (0, 1), falling (2), landing (3)."""
    if stage == 3:                                           # a small crown on the ground
        out = []
        for j in range(7):
            a = j * math.tau / 7; x, z = math.cos(a) * 5, math.sin(a) * 4; out += move(turned(((0, 0), (.9, .8), (2.4, 0)), "p_water", *G, parts=5, shade=1.7), dx=x, dz=z, dy=1.5 + j % 3)
        return _rows(atlas, out + turned(((.3, 6), (.7, 4), (.4, 3)), "p_water", *G, shade=1.4))
    k = (.55, .8, 1.0)[stage]
    return _rows(atlas, move(turned(((0, 0), (.7, 1.3), (2, 1.9), (3.6, 1.3), (6.5 if stage == 2 else 4.6, 0)), "p_water", *G, shade=1.7), dy=up, k=k))


def shape(atlas, kind, whole):
    return _once(("stood", atlas, kind), lambda: _shape(atlas, kind)) if whole else None

def _shape(atlas, kind):
    """Ready rows (x, y, z, u, v, shade) for one thing standing or lying in the street, or None to use
    the original picture."""
    make = MAKERS.get(kind)
    if make is None: return None
    faces = make()
    if kind in WEAPONS or kind == BROKEN: k = REAL[kind] / LONG[kind] * ITEM; faces = move(faces, k=k, tilt=math.radians(-84), turn=.45, dy=(3.9 if kind in (0x09, BROKEN) else 3) * k, dx=-REAL[kind] / 2 * ITEM)
    elif kind in FOOD: faces = move(faces, k=REAL[kind] * ITEM, turn=.3)
    return _rows(atlas, faces)
