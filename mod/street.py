"""The roadway, parked cars, street-lamp light, litter and the far side of the street.
Like city.py, everything is drawn by code in the Mega Drive's colour steps."""
import math, random
import numpy as np
from city import sheet, fill, glyph, SOLID, PINK, CYAN, YEL, GRN, RED, ORG, STONE, STONE2, STONE3

PAINTS = dict(blue=((0, 0, 72), (36, 36, 108), (72, 72, 144)), wine=((72, 0, 0), (108, 0, 36), (144, 36, 36)),
              moss=((36, 36, 36), (36, 72, 72), (72, 108, 108)), cab=((144, 72, 0), (216, 144, 0), (252, 180, 36)),
              burnt=((22, 18, 18), (50, 34, 26), (92, 52, 30)), smash=((62, 66, 60), (104, 108, 92), (138, 140, 118)))
CAR_SIZE, WHEELS, ARCH = .80, (35, 157), 17
SHOPS = (("LIQUOR", RED), ("VIDEO", CYAN), ("LAUNDRY", GRN), ("GAMES", PINK), ("CAFE", ORG), ("PAWN", YEL))


# ---------------- pictures
def speckle(s, rng, amount, dark=.7, light=1.25, size=2):
    """Uneven, worn surface."""
    h, w = s.shape[:2]; n = rng.random((h // size + 1, w // size + 1)).repeat(size, 0).repeat(size, 1)[:h, :w]
    c = s[..., :3].astype(float); c[n < amount] *= dark; c[n > 1 - amount * .6] *= light
    s[..., :3] = np.clip(c, 0, 255); return s

def crack(s, rng, x, y, n, col, glow=SOLID):
    h, w = s.shape[:2]; a = rng.random() * 6.3
    for _ in range(n):
        a += (rng.random() - .5) * 1.3; x += math.cos(a); y += math.sin(a)
        if 0 <= x < w and 0 <= y < h: s[int(y), int(x)] = (*col, glow)

def asphalt(rng):
    s = speckle(speckle(sheet(128, 128, (38, 40, 46)), rng, .22, .75, 1.3, 1), rng, .10, .7, 1.15, 4)
    fill(s, 70, 20, 112, 62, (24, 25, 30)); speckle(s[20:62, 70:112], rng, .2, .8, 1.3, 1)      # a repair
    for _ in range(7): crack(s, rng, rng.random() * 128, rng.random() * 128, 60, (14, 14, 18))
    return s

def kerbstone(rng):
    s = speckle(sheet(64, 16, (108, 108, 108)), rng, .2, .7, 1.15); fill(s, 0, 0, 1, 16, (36, 36, 36)); fill(s, 32, 0, 33, 16, (36, 36, 36))
    fill(s, 0, 11, 64, 16, (54, 54, 58)); return s

def paving(rng):
    s = speckle(sheet(64, 64, (62, 64, 66)), rng, .18, .75, 1.2)
    for k in (0, 32): fill(s, 0, k, 64, k + 1, (28, 28, 32)); fill(s, k, 0, k + 1, 64, (28, 28, 32))
    for _ in range(3): crack(s, rng, rng.random() * 64, rng.random() * 64, 30, (24, 24, 28))
    return s

def line(rng, col):
    s = sheet(64, 6, col); n = rng.random((6, 64)); s[n < .28] = 0; return speckle(s, rng, .2, .7, 1.1, 1)

def manhole():
    s = sheet(28, 28)
    for y in range(28):
        for x in range(28):
            r = math.hypot(x - 13.5, y - 13.5)
            if r < 14: s[y, x] = (*((24, 24, 28) if r > 12 else (92, 92, 96) if r > 10.5 or (x // 3 + y // 3) % 2 else (48, 48, 54)), SOLID)
    return s

def drain():
    s = sheet(34, 14, (72, 72, 76))
    for x in range(3, 32, 4): fill(s, x, 2, x + 2, 12, (6, 6, 10))
    return s

def paper(rng):
    s = sheet(16, 12, (180, 180, 168)); fill(s, 1, 1, 15, 3, (54, 54, 54)); fill(s, 1, 4, 7, 9, (108, 108, 104))
    for y in range(4, 11, 2): fill(s, 8, y, 15, y + 1, (108, 108, 104))
    s[0, :3] = s[11, 12:] = s[1, 0] = 0; return s

def flyer(col):
    s = sheet(9, 12, col); fill(s, 1, 1, 8, 4, (36, 0, 36)); fill(s, 2, 6, 7, 7, (36, 36, 36)); fill(s, 2, 8, 6, 9, (36, 36, 36)); s[11, 6:] = 0; return s

def bag(rng):
    s = sheet(32, 24, (30, 32, 40))
    for _ in range(16): crack(s, rng, rng.random() * 32, rng.random() * 24, 9, (84, 90, 104) if rng.random() < .5 else (8, 8, 12))
    return s

def card(rng):
    s = speckle(sheet(32, 24, (128, 88, 48)), rng, .15, .8, 1.1); fill(s, 0, 11, 32, 13, (92, 60, 30)); fill(s, 22, 3, 28, 8, (72, 44, 24)); return s

def tag(text, col, rng):
    """Spray paint: slanting letters, an outline and a few runs."""
    s = sheet(len(text) * 13 + 14, 30)
    for dx, dy, c in ((-1, 0, (12, 12, 20)), (1, 1, (12, 12, 20)), (0, -1, (12, 12, 20)), (0, 0, col)):
        for i, ch in enumerate(text): glyph(s, ch, 6 + i * 13 + dx, 6 + dy + int(rng.integers(0, 2) if dx == 0 == dy else i % 2), 2, c, SOLID)
    for y in range(30): s[y] = np.roll(s[y], (15 - y) // 4, 0)
    for _ in range(4):
        x = int(rng.integers(8, s.shape[1] - 8)); ys = np.flatnonzero(s[:, x, 3])
        if len(ys): fill(s, x, ys[-1], x + 1, min(30, ys[-1] + 6), col)
    return s

def facade(rng, base):
    """Four storeys of a tired apartment house; repeats upwards."""
    s = sheet(192, 248, base); b = np.array(base)
    for y in range(0, 248, 6):
        fill(s, 0, y, 192, y + 1, tuple((b * .6).astype(int)))
        for x in range((y // 6 % 2) * 6, 192, 12): s[y:y + 6, x, :3] = b * .7
    speckle(s, rng, .12, .72, 1.2, 3)
    for f in range(4):
        y = 14 + f * 62; fill(s, 0, f * 62, 192, f * 62 + 3, tuple((b * 1.35).clip(0, 255).astype(int)))
        for x in range(12, 190, 48):
            r = rng.random(); fill(s, x - 2, y - 2, x + 28, y + 42, (20, 22, 28)); fill(s, x, y, x + 26, y + 38, (6, 10, 22))
            if r < .30:
                for q in range(38): fill(s, x, y + q, x + 26, y + q + 1, (252, 180, 72) if q < 10 else (216, 126, 24) if q < 26 else (150, 84, 10))
                if rng.random() < .5: fill(s, x, y, x + 9, y + 38, (108, 54, 18)); fill(s, x + 18, y, x + 26, y + 38, (108, 54, 18))
                elif rng.random() < .35: fill(s, x + 9, y + 16, x + 17, y + 38, (24, 12, 12)); fill(s, x + 11, y + 10, x + 15, y + 16, (24, 12, 12))
            elif r < .37: fill(s, x, y, x + 26, y + 38, (20, 60, 92)); fill(s, x + 4, y + 20, x + 14, y + 28, (90, 150, 180))
            elif r < .45:
                for q in range(0, 38, 8): fill(s, x, y + q, x + 26, y + q + 6, (72, 48, 30))
            else:
                for q in range(12): fill(s, x + 4 + q, y + 26 - q, x + 7 + q, y + 27 - q, (24, 44, 64))
            fill(s, x + 12, y, x + 14, y + 38, (20, 22, 28)); fill(s, x, y + 18, x + 26, y + 20, (20, 22, 28))
            fill(s, x - 3, y + 40, x + 29, y + 44, tuple((b * 1.5).clip(0, 255).astype(int)))
            for q in range(3): fill(s, x + int(rng.integers(0, 26)), y + 44, x + int(rng.integers(0, 26)) + 2, y + 44 + int(rng.integers(3, 14)), tuple((b * .5).astype(int)))
            if rng.random() < .14: fill(s, x + 4, y + 26, x + 22, y + 38, (96, 98, 102)); [fill(s, x + 5, y + q, x + 21, y + q + 1, (48, 48, 52)) for q in range(28, 37, 2)]
    return s

def shopfront(rng, text, col, shut):
    s = speckle(sheet(192, 88, (34, 34, 40)), rng, .15); fill(s, 0, 0, 192, 3, STONE2)
    w = len(text) * 12; fill(s, 6, 5, 186, 27, (6, 6, 12)); fill(s, 6, 5, 186, 6, col, 201); fill(s, 6, 26, 186, 27, col, 201)
    for i, ch in enumerate(text): glyph(s, ch, 96 - w // 2 + i * 12, 9, 2, col, 202)
    if shut:
        for y in range(32, 88, 3): fill(s, 8, y, 126, y + 2, (72, 74, 78)); fill(s, 8, y + 2, 126, y + 3, (36, 36, 40))
        for i, ch in enumerate("ZED X"): glyph(s, ch, 26 + i * 17, 44 + i % 2 * 3, 3, (180, 36, 144) if i < 3 else (36, 180, 144), SOLID)
    else:
        for y in range(34, 82): fill(s, 10, y, 124, y + 1, (252, 180, 84) if y < 44 else (216, 120, 28) if y < 66 else (130, 66, 14))
        for x in range(16, 120, 13): h = int(rng.integers(8, 24)); fill(s, x, 80 - h, x + 9, 80, ((72, 24, 24), (24, 60, 60), (60, 48, 24), (40, 24, 60))[int(rng.integers(4))])
        for x in (46, 85): fill(s, x, 34, x + 3, 82, (20, 20, 26))
    fill(s, 134, 34, 176, 88, (18, 18, 24)); fill(s, 138, 38, 172, 70, (120, 66, 18) if not shut else (10, 14, 26)); fill(s, 166, 60, 169, 68, (144, 144, 144))
    fill(s, 0, 84, 134, 88, (20, 20, 24)); return s

def car_pictures(name, rng):
    """Side, top, tail and nose of one car, 80s saloon."""
    low, mid, high = PAINTS[name]; black, chrome, rust = (14, 14, 18), (168, 172, 180), (96, 48, 20)
    side = sheet(196, 40, mid)                               # row 0 = window line, row 39 = sill
    for y in range(40): side[y, :, :3] = high if y < 3 else mid if y < 17 else low if y > 21 else tuple((np.array(low) * .5 + np.array(mid) * .5).astype(int))
    fill(side, 0, 17, 196, 18, chrome); fill(side, 0, 18, 196, 21, black); fill(side, 0, 9, 196, 10, high)
    for x in (54, 92, 134): fill(side, x, 1, x + 1, 38, black)
    for x in (82, 122): fill(side, x, 6, x + 8, 9, chrome); fill(side, x, 9, x + 8, 10, black)
    fill(side, 42, 5, 49, 12, low); fill(side, 43, 6, 48, 11, mid)                             # fuel flap
    fill(side, 0, 11, 7, 16, RED, 207); fill(side, 187, 11, 194, 16, ORG)
    for cx in WHEELS:
        for y in range(40):
            for x in range(cx - 21, cx + 22):
                r = math.hypot(x - cx, (y - 33) * 1.0)
                if r < ARCH: side[y, x] = (*black, SOLID)
                elif r < ARCH + 2: side[y, x] = (*high, SOLID)
        for _ in range(26):
            x, y = cx + int(rng.integers(-26, 27)), int(rng.integers(26, 40))
            if math.hypot(x - cx, y - 33) > ARCH + 1: fill(side, x, y, x + 2, y + 1, rust)
    for x in range(196):
        if rng.random() < .5: fill(side, x, 40 - int(rng.integers(1, 7)), x + 1, 40, (48, 42, 36))
    top = sheet(96, 96, mid); fill(top, 0, 0, 96, 2, high); fill(top, 0, 47, 96, 49, high); speckle(top, rng, .05, .85, 1.12, 3)
    tail = sheet(92, 40, mid)
    for y in range(40): tail[y, :, :3] = high if y < 2 else mid if y < 9 else low
    fill(tail, 3, 9, 89, 24, black)
    for x in (4, 64):
        fill(tail, x, 10, x + 24, 23, (130, 0, 0)); fill(tail, x + 1, 11, x + 23, 15, RED, 207); fill(tail, x, 17, x + 24, 18, black)
        a = x + 16 if x < 40 else x; fill(tail, a, 18, a + 8, 23, (200, 110, 30)); b = x + 8 if x < 40 else x + 9; fill(tail, b, 18, b + 7, 23, (190, 190, 190))
    fill(tail, 34, 11, 58, 22, (200, 200, 180)); [glyph(tail, ch, 35 + i * 6, 13, 1, (30, 30, 90), SOLID) for i, ch in enumerate("R4G3"[:0] + "SOR9")]
    fill(tail, 30, 3, 33, 6, chrome); fill(tail, 0, 34, 92, 40, black); fill(tail, 12, 35, 20, 38, (90, 90, 90))
    nose = sheet(92, 40, mid)
    for y in range(40): nose[y, :, :3] = high if y < 2 else mid if y < 7 else low
    fill(nose, 3, 7, 89, 22, black)
    for x in (5, 71):
        for q in ((0, 8),): fill(nose, x, 8, x + 16, 21, chrome); fill(nose, x + 1, 9, x + 15, 20, (120, 128, 140)); fill(nose, x + 3, 10, x + 13, 14, (216, 224, 232))
    for x in range(24, 68, 3): fill(nose, x, 9, x + 1, 20, (110, 114, 122))
    fill(nose, 23, 8, 69, 9, chrome); fill(nose, 44, 10, 48, 15, chrome); fill(nose, 0, 34, 92, 40, black)
    for x in (6, 78): fill(nose, x, 23, x + 8, 27, ORG)
    pane = sheet(108, 26, low); g = (10, 14, 24)             # side windows with their pillars
    for x0, x1 in ((4, 38), (42, 77), (80, 104)): fill(pane, x0, 2, x1, 25, g)
    for x0 in (8, 48, 84):
        for k in range(14): fill(pane, x0 + k, 23 - k, x0 + 4 + k, 24 - k, (44, 62, 84)); fill(pane, x0 + 8 + k, 23 - k, x0 + 9 + k, 24 - k, (44, 62, 84))
    for x in (20, 60): fill(pane, x, 9, x + 9, 25, (26, 26, 30))                               # headrests and seats
    fill(pane, 0, 0, 108, 1, chrome); fill(pane, 0, 25, 108, 26, chrome)
    glass = sheet(84, 30, low); fill(glass, 3, 2, 81, 29, g)
    for k in range(22):
        for a, w in ((12, 6), (24, 2), (52, 9)): fill(glass, a + k, 26 - k, a + w + k, 27 - k, (44, 62, 84))
    fill(glass, 2, 28, 82, 30, black)
    made = dict(side=side, top=top, tail=tail, nose=nose, pane=pane, glass=glass)
    if name == "burnt":                                      # soot, bare rust, nothing left behind the windows
        for part, s in made.items():
            h, w = s.shape[:2]; n = rng.random((h // 4 + 1, w // 4 + 1)).repeat(4, 0).repeat(4, 1)[:h, :w] * .7 + rng.random((h, w)) * .3; c = s[..., :3].astype(float); grey = c.mean(-1, keepdims=True)
            c = grey * (.55, .42, .36) if part not in ("pane", "glass") else c * .25; c[n > .78] = c[n > .78] * .4 + (52, 27, 14) if part not in ("pane", "glass") else c[n > .78]; c[n < .28] *= .35; s[..., :3] = np.clip(c, 0, 255)
    if name == "smash":                                      # crazed glass, scrapes and a dead lamp
        for part in ("pane", "glass"):
            s = made[part]; h, w = s.shape[:2]
            for cx, cy in ((w * .24, h * .5), (w * .68, h * .4)):
                for k in range(13): crack(s, rng, cx, cy, int(rng.integers(8, 22)), (170, 190, 200))
                fill(s, int(cx) - 3, int(cy) - 3, int(cx) + 4, int(cy) + 4, (4, 6, 10))
        for part in ("side", "nose", "tail"):
            s = made[part]; h, w = s.shape[:2]
            for _ in range(9): x, y = int(rng.integers(0, w - 30)), int(rng.integers(3, 30)); fill(s, x, y, x + int(rng.integers(8, 30)), y + 1, (40, 40, 40) if rng.random() < .6 else (190, 190, 180))
            speckle(s, rng, .12, .6, 1.1, 3)
        fill(nose, 71, 8, 87, 21, (8, 8, 10)); fill(tail, 4, 10, 28, 23, (30, 6, 6))
    return made

def shutter():
    """A green roller shutter, 64 wide and 80 tall."""
    s = sheet(64, 80, (0, 108, 0))
    for y in range(0, 80, 8): fill(s, 0, y, 64, y + 1, (0, 36, 0)); fill(s, 0, y + 1, 64, y + 3, (36, 216, 36)); fill(s, 0, y + 3, 64, y + 6, (0, 144, 0)); fill(s, 0, y + 6, 64, y + 8, (0, 72, 0))
    fill(s, 0, 74, 64, 80, (72, 108, 72)); fill(s, 0, 74, 64, 75, (144, 180, 144)); fill(s, 26, 76, 38, 79, (18, 24, 18)); fill(s, 0, 0, 2, 80, (0, 36, 0)); fill(s, 62, 0, 64, 80, (0, 36, 0)); return s

def wheel():
    s = sheet(28, 28)
    for y in range(28):
        for x in range(28):
            r, a = math.hypot(x - 13.5, y - 13.5), math.degrees(math.atan2(y - 13.5, x - 13.5)) % 45
            if r < 14: s[y, x] = (*((16, 16, 20) if r > 9 else (150, 154, 162) if r > 7.6 else (110, 114, 122) if a < 24 and r > 3 else (56, 58, 66) if r > 3 else (170, 174, 180)), SOLID)
    return s

def leaves(rng):
    s = sheet(64, 40, (10, 32, 14))
    for _ in range(620):
        x, y = int(rng.integers(64)), int(rng.integers(40)); c = ((24, 84, 30), (40, 120, 40), (16, 54, 24), (84, 160, 60))[int(rng.choice(4, p=(.4, .25, .27, .08)))]
        fill(s, x, y, min(64, x + 3), min(40, y + 2), c); fill(s, x + 1, y + 2, min(64, x + 2), min(40, y + 3), c)
    return s

def pictures(atlas):
    rng = np.random.default_rng(1991); add = atlas.add
    add("asphalt", asphalt(rng)); add("kerbstone", kerbstone(rng)); add("paving", paving(rng))
    add("white", line(rng, (180, 180, 172))); add("yellow", line(rng, (200, 148, 36)))
    add("leaves", leaves(rng)); add("manhole", manhole()); add("drain", drain()); add("paper", paper(rng)); add("bag", bag(rng)); add("card", card(rng))
    for k, c in enumerate(((216, 180, 72), (72, 180, 180), (216, 108, 144))): add(f"flyer{k}", flyer(c))
    for k, (t, c) in enumerate((("VIPER", (216, 72, 180)), ("ZED", (72, 216, 180)), ("KROOK", (216, 180, 36)), ("NOVA", (108, 144, 252)))): add(f"tag{k}", tag(t, c, rng))
    for k, b in enumerate(((66, 40, 38), (52, 52, 60), (74, 58, 42), (40, 52, 60), (60, 36, 48))): add(f"facade{k}", facade(rng, b))
    for k, (t, c) in enumerate(SHOPS): add(f"shop{k}", shopfront(rng, t, c, k % 3 == 2))
    for n in PAINTS:
        for part, pic in car_pictures(n, rng).items(): add(f"{n}_{part}", pic)
    add("wheel", wheel()); add("shutter", shutter()); add("steel", sheet(8, 8, (64, 84, 80))); add("chrome", sheet(8, 8, (132, 136, 144))); add("rubber", sheet(8, 8, (16, 16, 20)))
    add("cabsign", (lambda s: ([glyph(s, ch, 3 + i * 6, 2, 1, (20, 20, 20), SOLID) for i, ch in enumerate("TAXI")], s)[1])(sheet(28, 11, (252, 216, 108))))


# ---------------- shapes
def car(quad, name, x0, z0, y0, way):
    """A saloon built up from cross-sections: s runs from tail to nose, c across."""
    k, wreck = CAR_SIZE, name in ("burnt", "smash")
    def at(s, y, c):
        if wreck:                                            # sagging on flat tyres, panels knocked about
            hit = max(0.0, (s - 128) / 68) if name == "smash" else .25; body = min(1.0, max(0.0, (y - 14) / 16))
            y -= body * (6 if name == "burnt" else 3 + 3 * (c > 0)) + hit * body * 5 * (1 + math.sin(c * .13 + s * .21)) * (y > 30); s -= hit * body * 9 * (1 + .6 * math.sin(c * .11)); c += hit * body * 4 * math.sin(s * .19 + y * .3)
        return (x0 + way * (s - 98) * k, y0 + max(y, .4) * k, z0 + way * c * k)
    def piece(pts, pic, shade, uv):
        """Any four corners with their own picture positions."""
        quad([at(*p) for p in pts], pic, shade, corners=uv)
    stops = (0, 3, 10, 24, 44, 70, 100, 130, 150, 170, 184, 192, 196)
    tall = lambda s: float(np.interp(s, (0, 3, 40, 60, 134, 184, 193, 196), (38, 41, 43, 44, 43, 38.5, 36, 33)))
    wide = lambda s: float(np.interp(s, (0, 4, 14, 100, 176, 190, 196), (40, 43.5, 45, 46, 44.5, 42, 38)))
    def ring(s): w, h = wide(s), tall(s); return (w - 5, 8), (w - 1, 13), (w, 25), (w - 1, h - 8), (w - 3.5, h - 2.5), (w - 9, h), (0, h + 1.5)
    def row(y, s): h = tall(s); return max(0.0, min(39.9, 40 * (1 - (y - 8) / (h - 8))))
    for a, b in zip(stops, stops[1:]):
        ra, rb = ring(a), ring(b)
        for m in (-1, 1):
            for j in range(6):
                (c0, y0_), (c1, y1) = ra[j], ra[j + 1]; (d0, v0), (d1, v1) = rb[j], rb[j + 1]
                pts = [(a, y1, m * c1), (b, v1, m * d1), (b, v0, m * d0), (a, y0_, m * c0)]
                if j < 5: piece(pts, name + "_side", (.55, .85, 1, 1.12, 1.3)[j], ((a, row(y1, a)), (b, row(v1, b)), (b, row(v0, b)), (a, row(y0_, a))))
                else: piece(pts, name + "_top", 1.15, ((a * .48, 48 - c1 * .9), (b * .48, 48 - d1 * .9), (b * .48, 48 - d0 * .9), (a * .48, 48 - c0 * .9)))
    for s, pic, sh in ((0, "_tail", 1.05), (196, "_nose", 1.05)):
        w, h = wide(s), tall(s); flip = 1 if s == 0 else -1
        piece([(s, h, -w * flip), (s, h, w * flip), (s, 8, (w - 4) * flip), (s, 8, -(w - 4) * flip)], name + pic, sh, ((0, 0), (92, 0), (92, 40), (0, 40)))
    for x in () if wreck else (6, 66):                       # tail lights glow
        w = 80 / 92; piece([(-.4, 28.7, (x - 46) * w), (-.4, 28.7, (x + 20 - 46) * w), (-.4, 26, (x + 20 - 46) * w), (-.4, 26, (x - 46) * w)], name + "_tail", 2, ((x, 12), (x + 20, 12), (x + 20, 15), (x, 15)))
    def block(s0, s1, y1, y2, c0, c1, pic, sh=1.0):
        quad([at(s0, y2, c0), at(s1, y2, c0), at(s1, y2, c1), at(s0, y2, c1)], pic, sh * 1.2)
        for s in (s0, s1): quad([at(s, y2, c0), at(s, y2, c1), at(s, y1, c1), at(s, y1, c0)], pic, sh)
        for c in (c0, c1): quad([at(s0, y2, c), at(s1, y2, c), at(s1, y1, c), at(s0, y1, c)], pic, sh * .9)
    for a, b in ((-6, 3), (193, 202)): block(a, b, 13, 21, -44, 44, "chrome"); block(a - .5, b + .5, 16, 18.5, -44.5, 44.5, "rubber")
    for m in (-1, 1): block(130, 135, 43, 49, m * 45, m * 52, name + "_top")
    # cabin
    top, (b0, b1), (r0, r1), base, roof = 67, (34, 144), (60, 112), 42, 32
    belt = lambda s: tall(s) - .5
    for m in (-1, 1):
        piece([(r0, top, m * roof), (r1, top, m * roof), (b1, belt(b1), m * base), (b0, belt(b0), m * base)], name + "_pane", 1, ((25, 0), (77, 0), (108, 26), (0, 26)))
        piece([(r0, top, m * roof), (r1, top, m * roof), (r1 - 2, top + 2, m * (roof - 6)), (r0 + 2, top + 2, m * (roof - 6))], name + "_top", 1.3, ((20, 20), (70, 20), (70, 24), (20, 24)))
    for r, b, q in ((r0, b0, 2), (r1, b1, -2)):
        piece([(r, top, -roof), (r, top, roof), (b, belt(b), base), (b, belt(b), -base)], name + "_glass", 1.05, ((10, 0), (74, 0), (84, 30), (0, 30)))
        piece([(r, top, -roof), (r, top, roof), (r + q, top + 2, roof - 6), (r + q, top + 2, -roof + 6)], name + "_top", 1.3, ((20, 20), (70, 20), (70, 24), (20, 24)))
    piece([(r0 + 2, top + 2, -roof + 6), (r1 - 2, top + 2, -roof + 6), (r1 - 2, top + 2, roof - 6), (r0 + 2, top + 2, roof - 6)], name + "_top", 1.15, ((8, 8), (88, 8), (88, 88), (8, 88)))
    if name == "cab":
        for c in (-5, 5): piece([(80, 78, c), (92, 78, c), (92, 69, c), (80, 69, c)], "cabsign", 2, ((0, 0), (28, 0), (28, 11), (0, 11)))
        for s in (80, 92): quad([at(s, 78, -5), at(s, 78, 5), at(s, 69, 5), at(s, 69, -5)], "cabsign", 1.4)
        quad([at(80, 78, -5), at(92, 78, -5), at(92, 78, 5), at(80, 78, 5)], "chrome", 1)
    for cx in WHEELS:
        for m in (-1, 1):
            w = 45.8
            for c, sh in ((w + .8, 1.1),): quad([at(cx - 13, 26, m * c), at(cx + 13, 26, m * c), at(cx + 13, 0, m * c), at(cx - 13, 0, m * c)], "wheel", sh)
            for j in range(12):
                p, q = j * math.pi / 6, (j + 1) * math.pi / 6; e = lambda a: (cx + math.cos(a) * 13, 13 + math.sin(a) * 13)
                quad([at(*e(p), m * (w + .8)), at(*e(q), m * (w + .8)), at(*e(q), m * (w - 10)), at(*e(p), m * (w - 10))], "rubber", 1)
    quad([at(2, 8.5, -40), at(194, 8.5, -40), at(194, 8.5, 40), at(2, 8.5, 40)], "rubber", .4)
    quad([at(-4, .4, -45), at(200, .4, -45), at(200, .4, 45), at(-4, .4, 45)], "black", .3)


def _dead_head(quad, x, z, k):
    """The arm and head of a street light that has gone out: smashed glass, a hanging head, or a bent arm."""
    drop, end = ((0, 0), (16, 34), (46, 30))[k % 3]          # how far the arm sags, and the head below it
    N = 4; arm = [(210 - drop * (i / N) ** 1.7, z - 44 * i / N * (.88 if drop > 20 else 1)) for i in range(N + 1)]
    for (y0, z0), (y1, z1) in zip(arm, arm[1:]):
        for s in (-2, 2): quad([(x + s, y0 + 1, z0), (x + s, y1 + 1, z1), (x + s, y1 - 4, z1), (x + s, y0 - 4, z0)], "steel", .9)
        for h, sh in ((1, 1.1), (-4, .5)): quad([(x - 2, y0 + h, z0), (x + 2, y0 + h, z0), (x + 2, y1 + h, z1), (x - 2, y1 + h, z1)], "steel", sh)
    (y, e), hang = arm[-1], end * math.pi / 180 * 2
    c, s = math.cos(hang), math.sin(hang); at = lambda a, h, d: (x + a, y - 3 + h * c - d * s, e + h * s + d * c)      # the head turns down round the end of the arm
    for a in (-6, 6): quad([at(a, 0, -2), at(a, 0, 22), at(a, -7, 22), at(a, -7, -2)], "steel", .8)
    for d in (-2, 22): quad([at(-6, 0, d), at(6, 0, d), at(6, -7, d), at(-6, -7, d)], "steel", .7)
    quad([at(-6, 0, -2), at(6, 0, -2), at(6, 0, 22), at(-6, 0, 22)], "steel", 1.1); quad([at(-5, -5, 0), at(5, -5, 0), at(5, -5, 20), at(-5, -5, 20)], "black", 1)
    for a, d, w in ((-5, 1, 4), (2, 0, 3), (-3, 17, 5), (3, 14, 3)): quad([at(a, -7, d), at(a + w, -7, d), at(a + w * .4, -11, d + 1), at(a + w * .4, -11, d + 1)], "glassbit", 1.3)      # what is left of the glass
    rng = random.Random(k)
    for _ in range(12):                                      # and the rest, on the pavement
        gx, gz, r = x + rng.uniform(-22, 22), e + rng.uniform(-14, 18), rng.uniform(1, 2.6); quad([(gx - r, .6, gz), (gx, .6, gz - r), (gx + r * .7, .6, gz), (gx, .6, gz + r)], "glassbit", 1.2)


def build(level, atlas, quad, tiled, halo, out, light, lamps):
    """out: the lists for the roadway, for what always shows, and for what shows from inside the street.
    quad(target, points, picture, shade, px / corners)."""
    st = level["street"]; road, always, inside = out
    x0, x1 = level["across"]; kerb, far, back, low = st["kerb"], st["far"], st["back"], st["low"]
    rng = random.Random(77)
    def ground(target, a, b, z0, z1, y, name, w, shade=1.0):
        x = a
        while x < b:
            n = min(b, x + w); z = z0
            while z < z1:
                m = min(z1, z + w); quad(target, [(x, y, z), (n, y, z), (n, y, m), (x, y, m)], name, shade, px=(0, 0, n - x, m - z)); z = m
            x = n
    def flat(target, name, x, z, y, w, h, turn=0.0, shade=1.0):
        c, s = math.cos(turn), math.sin(turn)
        quad(target, [(x + c * a - s * b, y, z + s * a + c * b) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], name, shade)
    ground(road, x0, x1, kerb + 6, far - 6, low, "asphalt", 128)
    for x in range(int(x0), int(x1), 64):                    # kerbs on both sides
        for a, b, face in ((kerb, kerb + 6, kerb + 6), (far - 6, far, far - 6)):
            quad(road, [(x, .2, a), (x + 64, .2, a), (x + 64, .2, b), (x, .2, b)], "kerbstone", 1.15, px=(0, 0, 64, 6))
            quad(always if face < far - 6 else inside, [(x, .2, face), (x + 64, .2, face), (x + 64, low, face), (x, low, face)], "kerbstone", .8, px=(0, 8, 64, 16))
    ground(inside, x0, x1, far, back, .2, "paving", 64)
    mid = (kerb + far) / 2
    for x in range(int(x0), int(x1), 64):
        for z in (mid - 5, mid + 5): quad(road, [(x, low + .3, z - 1.6), (x + 64, low + .3, z - 1.6), (x + 64, low + .3, z + 1.6), (x, low + .3, z + 1.6)], "yellow", 1.3)
    for x in range(int(x0) // 200 * 200, int(x1), 200):      # parking bays
        for a, b in ((kerb + 8, kerb + 96), (far - 96, far - 8)):
            for z in range(int(a), int(b), 30): quad(road, [(x - 1.5, low + .3, z), (x - 1.5, low + .3, min(b, z + 30)), (x + 1.5, low + .3, min(b, z + 30)), (x + 1.5, low + .3, z)], "white", 1.2)
    for x in range(int(x0) + 150, int(x1), 610): flat(road, "manhole", x, mid + 48 * rng.choice((-1, 1)), low + .4, 30, 30)
    for x in range(int(x0) + 90, int(x1), 512): flat(road, "drain", x, kerb + 14, low + .4, 34, 14)

    # ---- litter
    for _ in range(150):
        z = rng.choice((rng.uniform(296, 322), rng.uniform(300, kerb - 4), rng.uniform(kerb - 24, kerb), rng.uniform(kerb + 10, kerb + 60)))
        y = low + .5 if z > kerb + 6 else .5; name = rng.choice(("paper", "paper", "flyer0", "flyer1", "flyer2")); w, h = atlas.at[name][2:]
        flat(always, name, rng.uniform(40, x1 - 460), z, y, w * .8, h * .8, rng.uniform(0, 6.3), .9)
    def sack(x, z, r, base=0.0):
        rings = ((0, .80), (.35, 1.0), (.75, .88), (1.1, .45), (1.3, .12), (1.5, .26))
        for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
            for j in range(9):
                p, q = j * math.tau / 9, (j + 1) * math.tau / 9
                e = lambda a, h, k: (x + math.cos(a) * r * k * (1 + .12 * math.sin(a * 3 + x)), base + h * r, z + math.sin(a) * r * k * .85)
                quad(always, [e(p, h1, r1), e(q, h1, r1), e(q, h0, r0), e(p, h0, r0)], "bag", 1.1, px=(j * 3, int((1.5 - h1) * 14), j * 3 + 5, int((1.5 - h0) * 14) + 1))
    def carton(x, z, w, h, d):
        a, b = x - w / 2, x + w / 2; e, f = z - d / 2, z + d / 2
        quad(always, [(a, h, f), (b, h, f), (b, 0, f), (a, 0, f)], "card", 1); quad(always, [(a, h, e), (b, h, e), (b, h, f), (a, h, f)], "card", 1.2)
        for q in (a, b): quad(always, [(q, h, e), (q, h, f), (q, 0, f), (q, 0, e)], "card", .75)
    for x, how in st["rubbish"]:
        if how & 1: sack(x, 302, 11); sack(x + 19, 304, 9)
        if how & 2: carton(x + 40, 303, 20, 15, 16)
        if how & 4: sack(x - 10, kerb - 12, 10)
    for k, (x, h) in enumerate(st["tags"]):
        name = f"tag{k % 4}"; w, t = atlas.at[name][2:]; z = 289.2
        quad(always, [(x, h + t, z), (x + w, h + t, z), (x + w, h, z), (x, h, z)], name, 1.1)

    for a, b in st["hedges"]:                                # clipped hedges in low planters
        z, bits = kerb - 18, max(1, round((b - a) / 32)); xs = [a + (b - a) * i / bits for i in range(bits + 1)]
        for i, (p, q) in enumerate(zip(xs, xs[1:])):
            hp, hq = (30 + 3 * math.sin(v * .37) for v in (p, q)); u = i % 2 * 32; px = (u, 0, u + 32, 30)
            for zz, f in ((z + 11, 1), (z - 11, .85)): quad(always, [(p, hp, zz), (q, hq, zz), (q, 7, zz), (p, 7, zz)], "leaves", f, px=px); quad(always, [(p, 7, zz * 1.0 + (2 if f == 1 else -2)), (q, 7, zz + (2 if f == 1 else -2)), (q, 0, zz + (2 if f == 1 else -2)), (p, 0, zz + (2 if f == 1 else -2))], "kerbstone", .8 * f, px=(0, 0, 32, 10))
            quad(always, [(p, hp, z - 11), (q, hq, z - 11), (q, hq, z + 11), (p, hp, z + 11)], "leaves", 1.2, px=(u, 4, u + 32, 26)); quad(always, [(p, 7, z - 13), (q, 7, z - 13), (q, 7, z + 13), (p, 7, z + 13)], "kerbstone", 1, px=(0, 0, 32, 8))
        for e in (a, b): quad(always, [(e, 30, z - 11), (e, 30, z + 11), (e, 7, z + 11), (e, 7, z - 11)], "leaves", .8, px=(0, 0, 22, 23)); quad(always, [(e, 7, z - 13), (e, 7, z + 13), (e, 0, z + 13), (e, 0, z - 13)], "kerbstone", .7, px=(0, 0, 26, 8))

    # ---- cars at the kerb
    names = st.get("paint", ("blue", "wine", "blue", "moss", "cab"))
    for k, x in enumerate(st["cars"]): car(lambda *a, **q: quad(always, *a, **q), names[k % len(names)], x, kerb + 52, low, 1)
    if "far_cars" in st:
        for x, name in st["far_cars"]: car(lambda *a, **q: quad(inside, *a, **q), name, x, far - 52, low, -1)
    for k, x in enumerate(range(int(x0) + 120, int(x1), 400)):
        if k % 4 != 3 and "far_cars" not in st: car(lambda *a, **q: quad(inside, *a, **q), names[(k * 2 + 1) % len(names)], x, far - 52, low, -1)

    # ---- light you can see: a beam under every lamp and a pool on the ground
    warm = (1, .86, .55)
    def beam(x, h, z, ground_y, r=118, a=.055):
        N = 14; p = [(math.cos(j * math.tau / N), math.sin(j * math.tau / N)) for j in range(N + 1)]
        for (c0, s0), (c1, s1) in zip(p, p[1:]):
            light.extend([(x + c0 * 5, h, z + s0 * 5, *warm, a), (x + c1 * 5, h, z + s1 * 5, *warm, a),
                          (x + c1 * r * .72, ground_y, z + s1 * r * .72, *warm, 0), (x + c0 * r * .72, ground_y, z + s0 * r * .72, *warm, 0)])
            light.extend([(x, ground_y + .9, z, *warm, a * 8.5)] * 2 + [(x + c1 * r, ground_y + .9, z + s1 * r, *warm, 0), (x + c0 * r, ground_y + .9, z + s0 * r, *warm, 0)])
        for axis in ((1, 0), (0, 1)): halo((x, h - 1, z), axis, 26, 17, (255, 226, 160), .55)
    for x, h, z, *_ in level["lamps"]:
        beam(x, h, z, .2)
        quad(always, [(x - 9, h + 1, z - 4), (x + 9, h + 1, z - 4), (x + 9, h + 1, z + 4), (x - 9, h + 1, z + 4)], "lamp", 2)
    for k, x in enumerate(range(int(x0) + 60, int(x1), st["far_lamps"])):          # lamps across the road
        z = far + 8; q = lambda *a, **b: quad(inside, *a, **b); out_ = bool(st.get("dead")) and k % 15 in (1, 2, 4, 7, 8, 10, 13, 14)
        for a, b in (((x - 2.5, z), (x + 2.5, z)), ((x, z - 2.5), (x, z + 2.5))): q([(a[0], 212, a[1]), (b[0], 212, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], "steel", 1)
        q([(x, 214, z), (x, 214, z - 40), (x, 209, z - 40), (x, 209, z)], "steel", 1); q([(x - 5, 209, z - 44), (x + 5, 209, z - 44), (x + 5, 209, z - 24), (x - 5, 209, z - 24)], *(("black", 1) if out_ else ("lamp", 2)))
        if out_: continue
        beam(x, 208, z - 34, low, 105, .045)
        lamps.append((x, 200, z - 34, 0, -1, 0, 1, .86, .55, 7000))

    if st.get("posts"):                                      # this street has no lamps in the original: plain steel ones
        for x in st["posts"]:
            z = level["front"][0][1] * 2 + 10
            for j in range(8):
                p, q = j * math.tau / 8, (j + 1) * math.tau / 8
                for y0, y1, r0, r1 in ((0, 26, 4.5, 4), (26, 208, 2.6, 2)): quad(always, [(x + math.cos(a) * r, y, z + math.sin(a) * r) for a, y, r in ((p, y1, r1), (q, y1, r1), (q, y0, r0), (p, y0, r0))], "steel", 1)
            if x in st.get("dead", ()): _dead_head(lambda *a: quad(always, *a), x, z, st["dead"].index(x)); continue
            for a, b in ((-2, 2),): quad(always, [(x + a, 210, z), (x + b, 210, z), (x + b, 210, z - 44), (x + a, 210, z - 44)], "steel", 1); quad(always, [(x, 211, z), (x, 211, z - 44), (x, 206, z - 44), (x, 206, z)], "steel", .9)
            for a in (-6, 6): quad(always, [(x + a, 207, z - 46), (x + a, 207, z - 22), (x + a, 201, z - 22), (x + a, 201, z - 46)], "steel", .8)
            quad(always, [(x - 6, 207, z - 46), (x + 6, 207, z - 46), (x + 6, 207, z - 22), (x - 6, 207, z - 22)], "steel", 1.1)

    # ---- open ground behind a fence: the street is a bridge here, over another street far below
    for i, (a, b) in enumerate(st.get("gaps", ())):
        z = level["wall"][0][1] * 2; deep = -210; q = lambda *p, **k: quad(always, *p, **k)
        for e in (a, b): tiled(always, (e, z - 400), (e, z), deep, 0, "brickb", .45)
        tiled(always, (a, z - 2), (b, z - 2), deep, 40, "brickb", .3)
        ground(always, a - 500, b + 500, z - 620, z - 3, deep, "asphalt", 128, .8)
        for x in range(int(a) - 460, int(b) + 460, 64): q([(x, deep + .5, z - 236), (x + 40, deep + .5, z - 236), (x + 40, deep + .5, z - 232), (x, deep + .5, z - 232)], "white", 1.2)
        looks, x, k = ("office", "facade1", "deco", "facade4", "tower"), a - 420, i
        while x < b + 420:                                   # the backs of houses down there
            w, h = rng.randrange(110, 190), rng.choice((-70, -30, 10, 40)); tiled(always, (x, z - 420), (x + w, z - 420), deep, h, looks[k % 5], 1.0, 192, 248); q([(x, h, z - 520), (x + w, h, z - 520), (x + w, h, z - 420), (x, h, z - 420)], "roof", 1); x += w + rng.choice((0, 24)); k += 1
        for x in (a + 60, (a + b) / 2, b - 60):
            q([(x - 1.5, deep + 130, z - 170), (x + 1.5, deep + 130, z - 170), (x + 1.5, deep, z - 170), (x - 1.5, deep, z - 170)], "steel", 1.2); q([(x - 6, deep + 134, z - 168), (x + 6, deep + 134, z - 168), (x + 6, deep + 130, z - 168), (x - 6, deep + 130, z - 168)], "lamp", 2)
            halo((x, deep + 131, z - 166), (1, 0), 30, 22, (255, 200, 120), .5)
            for j in range(12): p, r = j * math.pi / 6, (j + 1) * math.pi / 6; light.extend([(x, deep + 1.2, z - 170, 1, .8, .5, .4)] * 2 + [(x + math.cos(r) * 90, deep + 1.2, z - 170 + math.sin(r) * 90, 1, .8, .5, 0), (x + math.cos(p) * 90, deep + 1.2, z - 170 + math.sin(p) * 90, 1, .8, .5, 0)])

    # ---- the buildings opposite. The original wall is borrowed for most ground floors (see render.build)
    import signs
    from city import SIGNS
    for k, (x, w, src, h, look, roof, sign, step) in enumerate(st["houses"]):
        z = back + step; wide, tall = atlas.at[look][2:]; brick = look.startswith("brick"); base = 112 if src else 88
        d = 0
        while d < w:
            e = min(w, d + wide); a, b = x + w - d, x + w - e       # read from the street, so right to left
            if not src:
                shop = (k * 5 + d) % 6
                quad(inside, [(a, 88, z), (b, 88, z), (b, 0, z), (a, 0, z)], f"shop{shop}", 1, px=(0, 0, e - d, 88))
                quad(inside, [(a, 82, z - .5), (b, 82, z - .5), (b, 60, z - .5), (a, 60, z - .5)], f"shop{shop}", 2, px=(0, 5, e - d, 28))
                lamps.append(((a + b) / 2, 62, z - 12, 0, 0, -1, *(c / 255 for c in SHOPS[shop][1]), 1100))
            y = base
            while y < h: t = min(h, y + tall); quad(inside, [(a, t, z), (b, t, z), (b, y, z), (a, y, z)], look, 1, px=(0, tall - (t - y), e - d, tall)); y = t
            for q in range(0, e - d, 64):
                n = min(e - d, q + 64); quad(inside, [(a - q, h + 6, z - 10), (a - n, h + 6, z - 10), (a - n, h - 14, z - 10), (a - q, h - 14, z - 10)], "cornice", .9, px=(0, 0, n - q, 14))
                quad(inside, [(a - q, h - 14, z - 10), (a - n, h - 14, z - 10), (a - n, h - 14, z), (a - q, h - 14, z)], "black", 1)
            d = e
        if src: lamps.append((x + w / 2, 60, z - 14, 0, 0, -1, *((1, .62, .3) if not st.get("posts") else (.7, .5, .4)), 1300 if not st.get("posts") else 500))
        if brick:                                            # the same windows, coolers and fire stairs as on your side
            n = max(1, (w - 24) // 46); gap = (w - n * 30) / (n + 1); near = lambda name, qx, qy, out, sh: (lambda sw, sh_: quad(inside, [(qx + sw, qy + sh_, z - out), (qx, qy + sh_, z - out), (qx, qy, z - out), (qx + sw, qy, z - out)], name, sh))(*atlas.at[name][2:])
            for f in range(134, h - 56, 62):
                for i in range(n):
                    kind = rng.choice(("lit", "dark", "dark", "half", "blind", "dark")); near("win_" + kind, x + gap + i * (30 + gap), f, 3, 1.1)
                    if rng.random() < .14: near("cooler", x + gap + i * (30 + gap) + 3, f - 12, 12, .8)
                if k % 2: near("escape", x + w * .5 - 23, f - 6, 18, .9)
        if look.startswith(("ruin", "slum")):                # the run-down street: same windows, ledges and piers as on your side
            import ruins
            def face_on(name, qx, qy, out, sh, px=None):
                sw, sh_ = (px[2] - px[0], px[3] - px[1]) if px else atlas.at[name][2:]
                quad(inside, [(qx + sw, qy + sh_, z - out), (qx, qy + sh_, z - out), (qx, qy, z - out), (qx + sw, qy, z - out)], name, sh, **(dict(px=px) if px else {}))
            for q in range(0, w, 64): face_on("ledge", x + q, 110 if src else 86, 7, 1, (0, 0, min(64, w - q), 12)); quad(inside, [(x + q, 122 if src else 98, z - 7), (x + min(w, q + 64), 122 if src else 98, z - 7), (x + min(w, q + 64), 122 if src else 98, z), (x + q, 122 if src else 98, z)], "ledge", 1.1, px=(0, 2, min(64, w - q), 8))
            if look.startswith("ruin"):
                n = max(1, (w - 50) // 72); gap = (w - 50 - n * 44) / (n + 1); kind = None
                for f in range(134, h - 70, 78):
                    for i in range(n): kind = ruins.choose(rng, kind); face_on(f"old_{kind}{rng.randrange(2)}", x + 25 + gap + i * (44 + gap), f, 3, 1.1)
                for q in (x, x + w - 24):
                    for f in range(122 if src else 98, h - 14, 128): n_ = min(128, h - 14 - f); face_on("pier", q, f, 9, .9, (0, 0, 24, n_)); [quad(inside, [(e, f + n_, z), (e, f + n_, z - 9), (e, f, z - 9), (e, f, z)], "pier", .6, px=(3, 0, 12, n_)) for e in (q, q + 24)]
        for q in (x, x + w): tiled(inside, (q, z), (q, z + 150), 0, h, look if brick or look.startswith("ruin") else "brick", .3)
        if roof == "tank":
            tw, th = atlas.at["tank"][2:]
            for a, b in (((x + 40, z + 60), (x + 40 + tw * 1.4, z + 60)), ((x + 40 + tw * .7, z + 60 - tw * .7), (x + 40 + tw * .7, z + 60 + tw * .7))): quad(inside, [(a[0], h + th * 1.4, a[1]), (b[0], h + th * 1.4, b[1]), (b[0], h, b[1]), (a[0], h, a[1])], "tank", .8)
        elif roof:
            tw, th = atlas.at[roof][2:]; s = 1.5 if w > 236 else 1.1
            quad(inside, [(x + 10 + tw * s, h + 16 + th * s, z + 6), (x + 10, h + 16 + th * s, z + 6), (x + 10, h + 16, z + 6), (x + 10 + tw * s, h + 16, z + 6)], roof, 1.7)
            for q in (x + 30, x + tw * s - 14): quad(inside, [(q, h + 16, z + 7), (q + 6, h + 16, z + 7), (q + 6, h, z + 7), (q, h, z + 7)], "steel", .6)
        if sign:                                             # neon standing out from the wall
            name, s, *bad = sign; bad = any(bad); col = SIGNS[name][1] if name in SIGNS else signs.LOGOS[name][1]; sw, sh = atlas.at[name][2:]; q = x + w * .5; y = 122 if brick else 130
            for e, flip in ((q - 2, 0), (q + 2, 1)):
                a, b = (z - 8, z - 8 - sw * s) if flip else (z - 8 - sw * s, z - 8)
                quad(inside, [(e, y + sh * s, a), (e, y + sh * s, b), (e, y, b), (e, y, a)] if not bad else [(e, y + sh * s - (sw * s * .2 if flip == 0 else 0), a), (e, y + sh * s - (sw * s * .2 if flip else 0), b), (e, y - (sw * s * .2 if flip else 0), b), (e, y - (sw * s * .2 if flip == 0 else 0), a)], name + ("_x" if bad else ""), 2)
            for yy in (y + sh * s * .25, y + sh * s * .75): quad(inside, [(q, yy + 3, z), (q, yy + 3, z - 10), (q, yy, z - 10), (q, yy, z)], "steel", .7)
            if bad: continue
            halo((q, y + sh * s / 2, z - 8 - sw * s / 2), (0, 1), sw * s * .9 + 16, sh * s * .8, col, .16); halo((q, y + sh * s / 2, z - 1), (1, 0), 80, sh * 1.2, col, .2)
            lamps.append((q, y + sh * s / 2, z - 30, 0, 0, -1, *(c / 255 for c in col), 2600))
