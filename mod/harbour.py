"""Round 5's far shore: a huge, sinister harbour. Furnaces, chimneys, gantries, cranes and moored
liners, in the few reds and oranges that the original's strip of background uses. Drawn by code,
and only there when you stand on the deck: the theatre screen and the flat game keep the original."""
import math, random
import numpy as np
from city import sheet, fill, SOLID

BLACK, OIL, WINE, RED, FIRE, FLAME, PALE, WHITE = (6, 3, 5), (36, 36, 0), (54, 10, 6), (108, 36, 0), (180, 36, 0), (216, 72, 0), (252, 144, 36), (252, 236, 180)
RAMP = (BLACK, WINE, RED, FIRE, FLAME, PALE, WHITE)

def glow(s, x, y, r, k=1.0):
    """A lamp: a white core, a star and a stepped orange ring."""
    h, w = s.shape[:2]
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = math.hypot(dx, dy)
            if not (0 <= x + dx < w and 0 <= y + dy < h) or d > r: continue
            star = dx == 0 or dy == 0; c = WHITE if d < 1.6 else PALE if d < 2.6 or star and d < r * .7 else FLAME if star else FIRE if d < r * .55 and (dx + dy) % 2 == 0 else None
            if c: s[y + dy, x + dx, :3] = c

def rise(s, x0, x1, y0, y1, hot=5.4, cold=.6, dither=True):
    """Heat from below: the ramp's steps, mixed with a chequer where they meet."""
    for y in range(max(0, y0), y1):
        v = cold + (hot - cold) * ((y - y0) / max(1, y1 - y0)) ** 1.7
        for x in range(x0, x1): s[y, x, :3] = RAMP[min(6, int(v + (.5 if dither and (x + y) % 2 else 0)))]

def furnace(rng):
    """A blast furnace behind its frame: a glowing throat, two lamps, flames along the foot."""
    s = sheet(96, 192, BLACK)
    for y in range(6, 192, 26): fill(s, 0, y, 96, y + 2, WINE); fill(s, 0, y + 2, 96, y + 3, RED)
    for x in (4, 88): fill(s, x, 0, x + 4, 192, RED); fill(s, x + 1, 0, x + 2, 192, FIRE)
    for y in range(0, 192, 26):
        for q in range(20):
            for x in (8 + q, 87 - q): fill(s, x, y + 6 + q, x + 1, y + 8 + q, WINE)
    for y in range(20, 192): w = int(12 + 7 * math.sin(y * .06) + (y > 110) * (y - 110) * .16); rise(s, 48 - w, 48 + w, y, y + 1, 1); s[y, 48 - w:48 + w, :3] = [RAMP[min(6, int(1.2 + 3.6 * (1 - abs(q) / w) * (.35 + y / 260) + (.5 if (q + y) % 2 else 0)))] for q in range(-w, w)]
    for y in (22, 74, 126): fill(s, 24, y, 72, y + 5, RED); fill(s, 24, y, 72, y + 1, FLAME); fill(s, 24, y + 5, 72, y + 7, BLACK)
    for x in range(0, 96):
        h = int(10 + 9 * abs(math.sin(x * .52)) + 5 * math.sin(x * .17) + rng.integers(0, 4)); rise(s, x, x + 1, 190 - h, 192, 6.4, 1.5)
    for x, y in ((25, 98), (70, 98), (48, 48), (14, 150), (81, 150)): glow(s, x, y, 7)
    return s

def hoods(rng):
    """The row of smelters: each a tall glowing hood between black columns."""
    s = sheet(96, 192, BLACK)
    for k in range(4):
        x = k * 24; fill(s, x, 0, x + 2, 192, RED); fill(s, x + 2, 0, x + 3, 192, WINE)
        for top in (12, 100):
            for y in range(top, top + 62):
                w = 2 + (y - top) * 8 // 62
                for q in range(-w, w + 1): s[y, x + 13 + q, :3] = RAMP[min(4, int(.7 + 3.2 * (y - top) / 62 * (1 - abs(q) / (w + 2)) + (.5 if (q + y) % 2 else 0)))]
            fill(s, x + 4, top - 5, x + 23, top - 2, RED); fill(s, x + 4, top + 63, x + 23, top + 66, FIRE); fill(s, x + 4, top + 66, x + 23, top + 68, WINE)
            for q in (7, 13, 19): fill(s, x + q, top - 2, x + q + 1, top + 4, FIRE)
        rise(s, x + 4, x + 23, 172, 192, 6.3, 1.2)
    return s

def works(rng, lit=.10):
    """A black slab of a building. A few windows burn, most don't."""
    s = sheet(128, 128, (10, 5, 7))
    for x in range(0, 128, 32): fill(s, x, 0, x + 2, 128, (26, 10, 8))
    for y in range(0, 128, 16):
        fill(s, 0, y, 128, y + 1, (34, 12, 8))
        for x in range(5, 126, 8):
            if rng.random() < lit: fill(s, x, y + 5, x + 5, y + 9, (FLAME, FIRE, PALE, (150, 150, 140))[int(rng.choice(4, p=(.4, .3, .2, .1)))])
            else: fill(s, x, y + 5, x + 5, y + 9, (20, 9, 10))
    for _ in range(3): x, y = int(rng.integers(8, 120)), int(rng.integers(4, 100)); fill(s, x, y, x + 2, 128, (40, 16, 8))
    return s

def chimney():
    s = sheet(32, 64, BLACK)
    for x, c in enumerate((BLACK,) * 4 + ((22, 12, 6),) * 5 + (OIL,) * 6 + ((66, 34, 6),) * 4 + (RED,) * 3 + ((66, 34, 6),) * 3 + ((22, 12, 6),) * 4 + (BLACK,) * 3): fill(s, x, 0, x + 1, 64, c)
    for y in (0, 32): fill(s, 0, y, 32, y + 3, (22, 8, 6)); fill(s, 12, y, 24, y + 1, FIRE)
    return s

def lattice(col=(90, 34, 10)):
    """See-through steelwork."""
    s = np.zeros((32, 32, 4), np.uint8); fill(s, 0, 0, 4, 32, col); fill(s, 28, 0, 32, 32, col); fill(s, 0, 0, 32, 3, col)
    for q in range(32): fill(s, max(0, q - 1), q, min(32, q + 2), q + 1, col); fill(s, max(0, 30 - q), q, min(32, 33 - q), q + 1, tuple(c * 2 // 3 for c in col))
    fill(s, 0, 0, 1, 32, FIRE); return s

def plates(rng, base, lit):
    s = sheet(128, 64, base); b = np.array(base)
    for y in range(0, 64, 16): fill(s, 0, y, 128, y + 1, tuple(int(c) for c in b * .5))
    for x in range(0, 128, 32): fill(s, x, 0, x + 1, 64, tuple(int(c) for c in b * .5))
    n = rng.random((64, 128)); s[n < .08, :3] = (b * .7).astype(int)
    for y in (8, 22):                                        # portholes, some of them lit
        for x in range(5, 128, 11): fill(s, x, y, x + 3, y + 3, (PALE, FLAME, FIRE)[int(rng.integers(3))] if rng.random() < .5 else BLACK)
    for y in range(64):                                      # firelight comes up off the water
        k = max(0, y - 30) / 34
        for x in range(128):
            if lit and (x * 7 + y * 3) % 10 < k * 9: s[y, x, :3] = RAMP[min(4, 1 + int(k * 3.2))]
    return s

def cabins(rng):
    """A liner's upper decks: rows of windows, half of them lit."""
    s = sheet(128, 48, (44, 28, 26))
    for y in range(0, 48, 16):
        fill(s, 0, y, 128, y + 2, (92, 48, 30)); fill(s, 0, y + 2, 128, y + 5, (16, 8, 10))
        for x in range(3, 126, 7): fill(s, x, y + 7, x + 4, y + 12, (PALE, FLAME, (252, 210, 130))[int(rng.integers(3))] if rng.random() < .30 else (18, 10, 14))
    return s

def crates(rng):
    s = sheet(128, 64, BLACK)
    for y in range(0, 64, 16):
        for x in range(-16 * int(rng.integers(0, 2)), 128, 32):
            c = ((84, 24, 10), (60, 34, 8), (40, 20, 22), (110, 44, 8), (28, 28, 34))[int(rng.integers(5))]; fill(s, x, y, x + 31, y + 15, c)
            for q in range(2, 30, 3): fill(s, x + q, y + 2, x + q + 1, y + 13, tuple(v * 2 // 3 for v in c))
            fill(s, x, y, x + 31, y + 1, tuple(min(255, v * 3 // 2) for v in c))
    return s

def fire():
    s = np.zeros((64, 32, 4), np.uint8)
    for y in range(64):
        k = y / 63; w = 13 * math.sin(min(1, k * 1.15) * math.pi * .62) ** 1.3; c = 16 + 3.5 * math.sin(y * .22) * (1 - k)
        for x in range(32):
            d = abs(x + .5 - c) / max(.6, w)
            if d < 1: s[y, x] = (*(WHITE if d < .32 and k > .5 else PALE if d < .58 and k > .25 else FLAME if d < .8 else FIRE), SOLID)
    return s

def pictures(a):
    rng = np.random.default_rng(55)
    a.add("h_furnace", furnace(rng)); a.add("h_hoods", hoods(rng)); a.add("h_works0", works(rng)); a.add("h_works1", works(rng, .16)); a.add("h_stack", chimney()); a.add("h_lattice", lattice())
    a.add("h_hull", plates(rng, (30, 14, 14), True)); a.add("h_red", plates(rng, (92, 22, 8), True)); a.add("h_cabins", cabins(rng)); a.add("h_crates", crates(rng)); a.add("h_fire", fire())
    s = sheet(64, 16, (22, 12, 10)); fill(s, 0, 0, 64, 2, FLAME); fill(s, 0, 2, 64, 3, RED); [fill(s, x, 5, x + 3, 16, (44, 16, 8)) for x in range(0, 64, 16)]; a.add("h_quay", s)
    s = sheet(16, 16, (34, 16, 12)); fill(s, 0, 0, 16, 2, RED); a.add("h_steel", s)


# ---------------- the shore itself
def build(k, deep, x0, x1):
    q, to = k.quad, k.always; rng = random.Random(505); LIT = 1.6; NEAR, BACK = -1500, -2350          # LIT: glows by itself
    def face(a, b, y0, y1, z, name, tall=None):
        """One wall, facing the ship; the picture is stretched to fit, in whole repeats."""
        w, h = k.size(name); tall = tall or (y1 - y0); q(to, [(a, y1, z), (b, y1, z), (b, y0, z), (a, y0, z)], name, LIT)
    def block(a, b, y0, y1, z, d, name, size=2.0):
        """A building: the front lit by its own windows, the ends and the top nearly black."""
        w, h = k.size(name); step, rise_ = w * size, h * size; x = a
        while x < b:
            n = min(b, x + step); y = y0
            while y < y1: m = min(y1, y + rise_); q(to, [(x, m, z), (n, m, z), (n, y, z), (x, y, z)], name, LIT, px=(0, h - (m - y) / size, (n - x) / size, h)); y = m
            x = n
        for e in (a, b):
            y = y0
            while y < y1: m = min(y1, y + rise_); u = min(w, d / size); q(to, [(e, m, z - d), (e, m, z), (e, y, z), (e, y, z - d)], name, 1.3, px=(0, h - (m - y) / size, u, h)); y = m
        q(to, [(a, y1, z - d), (b, y1, z - d), (b, y1, z), (a, y1, z)], "h_steel", .6)
    def stack(x, z, h, r, flame=False):
        """A chimney with its iron bands, a red lamp and smoke, or a flare burning off gas."""
        pts = [(x, deep + h * t, z, r * (1 - .38 * t)) for t in (0, .25, .5, .75, 1)]
        for a, b in zip(pts, pts[1:]): k.tube(to, [a, b], "h_stack", 32, 8, LIT, 64)
        top = deep + h; k.tube(to, [(x, top - 14, z, r * .74), (x, top + 4, z, r * .8)], "h_steel", 16, 8, 1.4, 16)
        if flame:
            t = r * 5.5
            for dx, dz in ((r * 2.2, 0), (r * 1.2, r * 1.6)): q(to, [(x - dx, top + t, z - dz), (x + dx, top + t, z + dz), (x + dx, top, z + dz), (x - dx, top, z - dz)], "h_fire", 2)
            k.halo((x, top + t * .45, z + 3), (1, 0), r * 9, r * 9, FLAME, .55); k.halo((x, top + t * .45, z + 2), (1, 0), r * 22, r * 16, FIRE, .16)
        else:
            k.bulb(to, x, top + 9, z + r, 7, "bulb_r"); k.halo((x, top + 9, z + r + 2), (1, 0), 40, 40, (255, 50, 20), .45); drift = 0
            for i in range(6): s = r * (1.5 + i * 1.1); drift += s * .75; k.halo((x + drift, top + 20 + i * r * 1.9, z + 4 + i), (1, 0), s * 1.7, s, (96, 34, 26), .30 - i * .04)
    def mast(x, y0, y1, z, w=30, name="h_lattice"):
        y = y0
        while y < y1:
            m = min(y1, y + w)
            for dz in (0, -w): q(to, [(x - w / 2, m, z + dz), (x + w / 2, m, z + dz), (x + w / 2, y, z + dz), (x - w / 2, y, z + dz)], name, 1.6)
            for dx in (-w / 2, w / 2): q(to, [(x + dx, m, z - w), (x + dx, m, z), (x + dx, y, z), (x + dx, y, z - w)], name, 1.2)
            y = m
    def beam(a, b, y, z, w=30, sag=0):
        x = a; n = max(1, round(abs(b - a) / w)); s = (b - a) / n
        for i in range(n):
            ya, yb = y + sag * i / n, y + sag * (i + 1) / n; p, r = a + s * i, a + s * (i + 1)
            for dz in (0, -w * .8): q(to, [(p, ya + w, z + dz), (r, yb + w, z + dz), (r, yb, z + dz), (p, ya, z + dz)], "h_lattice", 1.6)
    def crane(x, z, h, way=1):
        """A ship-to-shore crane: legs, a long boom out over the water, a hook."""
        y = deep + 34
        for dx in (-70, 70): mast(x + dx, y, y + h, z, 26)
        beam(x - 90, x + 90, y + h * .52, z, 26); beam(x - 260 * way, x + 330 * way, y + h, z, 34); mast(x, y + h + 34, y + h * 1.32, z, 22)
        for e, s in ((330, .98), (-260, .98)): q(to, [(x, y + h * 1.32, z), (x, y + h * 1.32 - 5, z), (x + e * way, y + h + 30, z), (x + e * way, y + h + 35, z)], "h_steel", 1.6)
        k.box(to, x + 120 * way - 20, x + 120 * way + 20, y + h - 34, y + h, z - 30, z + 4, "h_works1", 1.6, 40, 34); hook = x + 230 * way; q(to, [(hook - 2, y + h, z), (hook + 2, y + h, z), (hook + 2, y + h * .45, z), (hook - 2, y + h * .45, z)], "h_steel", 1.4)
        block(hook - 45, hook + 45, y + h * .45 - 40, y + h * .45, z + 20, 40, "h_crates", 1.4)
        for e in (330 * way, -260 * way, 0): k.bulb(to, x + e, y + h * (1.34 if not e else 1) + 40 * bool(e), z, 6, "bulb_r"); k.halo((x + e, y + h * (1.34 if not e else 1) + 40 * bool(e), z + 4), (1, 0), 34, 34, (255, 50, 20), .45)
        for e in (-70, 70): lamp(x + e, y + h * .55, z + 6)
    def lamp(x, y, z, s=1.0):
        k.bulb(to, x, y, z, 4.5 * s, "bulb_y"); k.halo((x, y, z + 3), (1, 0), 46 * s, 46 * s, FLAME, .5)
    def liner(x, z, long, decks, way=1):
        """A great ship tied up at the quay, its bow lit from below by the furnaces."""
        L = lambda t: x + (long * t if way > 0 else long * (1 - t)); y = deep; high = 150; N = 14
        half = lambda t: 62 * (1 if .12 < t < .72 else math.sin(max(.05, t / .12) * math.pi / 2) if t <= .12 else max(.02, math.cos((t - .72) / .28 * math.pi / 2)))
        sheer = lambda t: high + 70 * max(0, t - .7) ** 1.4 * 4 + 16 * max(0, .1 - t) * 8; rake = lambda t: 90 * max(0, t - .8) * 5 * way
        for i in range(N):
            a, b = i / N, (i + 1) / N
            for s in (1, -1): q(to, [(L(a) + rake(a), y + sheer(a), z + s * half(a)), (L(b) + rake(b), y + sheer(b), z + s * half(b)), (L(b), y, z + s * half(b) * .88), (L(a), y, z + s * half(a) * .88)], "h_red" if t_red(i, N) else "h_hull", LIT, px=(i % 2 * 64, 0, i % 2 * 64 + 64, 64))
            q(to, [(L(a) + rake(a), y + sheer(a) - 6, z - half(a)), (L(b) + rake(b), y + sheer(b) - 6, z - half(b)), (L(b) + rake(b), y + sheer(b) - 6, z + half(b)), (L(a) + rake(a), y + sheer(a) - 6, z + half(a))], "h_steel", 1)
            lamp(L((a + b) / 2) + rake(a), y + sheer(a) + 8, z + half(a) + 2, .55)
        t0, t1 = .10, .70
        for d in range(decks):
            a, b = sorted((L(t0 + d * .055), L(t1 - d * .014))); w = 46 - d * 2; block(a, b, y + high - (4 if d else 12) + d * 44, y + high + 40 + d * 44, z + w, w * 2, "h_cabins", .92); q(to, [(a - 8, y + high + 42 + d * 44, z + w + 6), (b + 8, y + high + 42 + d * 44, z + w + 6), (b + 8, y + high + 37 + d * 44, z + w + 6), (a - 8, y + high + 37 + d * 44, z + w + 6)], "h_quay", 1.6, px=(0, 0, 64, 5))
        # the funnels stand in a row along the middle of the top deck, whatever its length, each on its own casing
        up = y + high + (decks - 1) * 44 + 40; lo, hi = t0 + (decks - 1) * .055, t1 - (decks - 1) * .014; n = 2 + decks // 4
        for c in range(n):
            f = L(lo + (hi - lo) * (c + .5) / n); block(f - 40, f + 40, up - 4, up + 16, z + 33, 66, "h_quay", 1.25)
            k.tube(to, [(f, up + 10, z, 29), (f - 14 * way, up + 118, z, 26)], "h_stack", 32, 10, LIT, 64); k.tube(to, [(f - 9 * way, up + 80, z, 27.8), (f - 12 * way, up + 102, z, 27.2)], "h_red", 128, 10, LIT, 16)
            for i in range(5): k.halo((f - 14 * way + i * 30, up + 136 + i * 40, z + 4 + i), (1, 0), 44 + i * 22, 32 + i * 12, (90, 34, 28), .28 - i * .045)
        for t in (.06, .80): m = L(t); k.tube(to, [(m, y + high, z, 4), (m, up + 80, z, 2)], "h_steel", 16, 5, 1.5, 16); k.bulb(to, m, up + 84, z, 6, "bulb_r"); k.halo((m, up + 84, z + 3), (1, 0), 30, 30, (255, 60, 30), .45)
    t_red = lambda i, N: i >= N - 5                          # the bow burns red, as in the original
    # ---- the quay, all along
    x = x0
    while x < x1:
        n = min(x1, x + 256); q(to, [(x, deep + 34, NEAR + 40), (n, deep + 34, NEAR + 40), (n, deep - 4, NEAR + 40), (x, deep - 4, NEAR + 40)], "h_quay", LIT, px=(0, 0, 64, 16)); q(to, [(x, deep + 34, BACK - 300), (n, deep + 34, BACK - 300), (n, deep + 34, NEAR + 40), (x, deep + 34, NEAR + 40)], "h_steel", .7)
        if int(x) // 256 % 2: lamp(x, deep + 78, NEAR + 30, .8); q(to, [(x - 2, deep + 76, NEAR + 30), (x + 2, deep + 76, NEAR + 30), (x + 2, deep + 34, NEAR + 30), (x - 2, deep + 34, NEAR + 30)], "h_steel", 1.4)
        x = n
    # ---- far row: black works and a forest of chimneys against the red sky
    x = x0; i = 0
    while x < x1:
        w = rng.randrange(260, 620); h = rng.choice((330, 420, 520, 640, 760)); block(x, x + w, deep, deep + h, BACK, 160, f"h_works{i % 2}", 2.6)
        if i % 3 != 1: block(x + w * .2, x + w * .55, deep + h, deep + h + rng.randrange(60, 170), BACK - 20, 100, f"h_works{(i + 1) % 2}", 2.6)
        for c in range(rng.choice((1, 2, 2, 3))): stack(x + w * (.2 + .27 * c), BACK - 190 + c * 60, rng.randrange(900, 1560), rng.randrange(26, 44), rng.random() < .22)
        x += w + rng.choice((0, 0, 60, 150)); i += 1
    # ---- near row: furnaces, smelters, tanks, containers and cranes, with liners in front
    plan = ("furnace", "furnace", "works", "crane", "boxes", "hoods", "hoods", "tanks", "furnace", "crane", "boxes", "works", "hoods", "furnace", "tanks", "crane", "boxes"); x = x0; i = 0
    while x < x1:
        kind = plan[i % len(plan)]; z = NEAR - 40 - (i * 37) % 90; y = deep + 34
        if kind in ("furnace", "hoods"):
            n = 2 + i % 2; w, h = 210, 420 + (i * 53) % 130; name = "h_" + kind
            for c in range(n): a = x + c * w; face(a, a + w, y, y + h, z, name)
            for e in (x, x + n * w): q(to, [(e, y + h, z - 220), (e, y + h, z), (e, y, z), (e, y, z - 220)], name, 1.3)
            q(to, [(x, y + h, z - 220), (x + n * w, y + h, z - 220), (x + n * w, y + h, z), (x, y + h, z)], "h_steel", .7); beam(x - 10, x + n * w + 10, y + h, z + 4, 36)
            for c in range(n):
                m = x + c * w + w / 2
                k.halo((m, y + 40, z + 12), (1, 0), w * .75, 150, FLAME, .34)
                if kind == "furnace": k.tube(to, [(m, y + h, z - 110, 74), (m, y + h + 110, z - 110, 46), (m, y + h + 190, z - 110, 40)], "h_stack", 32, 10, LIT, 64); lamp(m, y + h + 200, z - 66)
                else: stack(m, z - 90, h + 270 + 60 * (c % 2), 20, c == 1)
            k.tube(to, [(x + n * w - 30, y + h + 40, z - 60, 12), (x + n * w + 1, y + h + 41, z - 60, 12)], "h_stack", 32, 6, LIT, 24); w *= n
        elif kind == "works": w = 520; h = 300 + (i * 71) % 200; block(x, x + w, y, y + h, z, 220, "h_works1", 2); [lamp(x + 60 + c * 130, y + 90, z + 8) for c in range(4)]; stack(x + 120, z - 100, h + 420, 30, i % 4 == 2); stack(x + 330, z - 120, h + 520, 34)
        elif kind == "tanks":
            w = 560
            for c in range(3):
                m, r = x + 95 + c * 185, 82; hh = 150 + 40 * (c % 2); k.tube(to, [(m, y, z - 90, r), (m, y + hh, z - 90, r), (m, y + hh + 26, z - 90, r * .55), (m, y + hh + 30, z - 90, 2)], "h_red" if c == 1 else "h_hull", 128, 14, LIT, 64); lamp(m, y + hh + 40, z - 60)
            beam(x, x + w, y + 210, z - 180, 30); stack(x + 280, z - 210, 980, 26, True)
        elif kind == "boxes":
            w = 520
            for c in range(4): block(x + c * 126, x + c * 126 + 118, y, y + (2 + (c * 5 + i) % 4) * 24, z + 30, 60, "h_crates", 1.0)
        else: w = 460; crane(x + 230, z + 40, 430 + (i * 41) % 90, 1 if i % 2 else -1)
        x += w + rng.choice((14, 30, 60)); i += 1
    for j, (x, long, decks, way) in enumerate(((-3300, 1300, 5, 1), (-900, 1500, 3, -1), (1250, 1650, 6, 1), (3500, 1350, 4, -1), (5400, 1700, 6, 1), (8000, 1400, 4, -1))): liner(x, NEAR + 190 + 20 * (j % 2), long, decks, way)
