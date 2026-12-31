"""New scenery that the 1992 game never had: upper storeys, roofs, neon, the far side of
the street. Everything here is drawn by code, in the Mega Drive's colour steps, and only
goes where the original art stops."""
import math, random
import numpy as np

FONT = {k: bytes.fromhex(v) for k, v in dict(
    A="7E1111117E", B="7F49494936", C="3E41414122", D="7F4141221C", E="7F49494941", F="7F09090901",
    G="3E4149497A", H="7F0808087F", I="00417F4100", J="2040413F01", K="7F08142241", L="7F40404040",
    M="7F020C027F", N="7F0408107F", O="3E4141413E", P="7F09090906", Q="3E4151215E", R="7F09192946",
    S="4649494931", T="01017F0101", U="3F4040403F", V="1F2040201F", W="3F4038403F", X="6314081463",
    Y="0708700807", Z="6151494543").items()}
FONT.update({"1": bytes.fromhex("00427F4000"), "3": bytes.fromhex("2141454B31"), "5": bytes.fromhex("2745454539"), "9": bytes.fromhex("064949291E"), "7": bytes.fromhex("0171090503"), "4": bytes.fromhex("1814127F10"),
             "2": bytes.fromhex("4261514946"), "0": bytes.fromhex("3E5149453E"), " ": bytes(5)})

SOLID = 255
PINK, CYAN, YEL, GRN, RED, ORG, BLU = ((252, 108, 252), (72, 252, 252), (252, 252, 36), (36, 252, 72),
                                       (252, 36, 36), (252, 144, 36), (72, 108, 252))
BRICK, BRICK2, MORTAR = (72, 36, 36), (108, 72, 36), (36, 0, 0)
STONE, STONE2, STONE3 = (108, 108, 72), (72, 72, 36), (36, 36, 0)
TEAL, TEAL2, NIGHT = (0, 108, 108), (0, 36, 36), (0, 0, 0)


def sheet(w, h, col=None):
    a = np.zeros((h, w, 4), np.uint8)
    if col is not None: a[..., :3] = col; a[..., 3] = SOLID
    return a
def fill(a, x0, y0, x1, y1, col, glow=SOLID): a[max(0, y0):y1, max(0, x0):x1] = (*col, glow)
def glyph(a, ch, x, y, s, col, glow):
    for i, bits in enumerate(FONT[ch]):
        for j in range(7):
            if bits >> j & 1: fill(a, x + i * s, y + j * s, x + (i + 1) * s, y + (j + 1) * s, col, glow)

def bricks(w, h, rng, a=BRICK, b=BRICK2):
    s = sheet(w, h, MORTAR)
    for y in range(0, h, 8):
        for x in range(-8 * (y // 8 % 2), w, 16):
            c = a if rng.random() < .75 else b
            fill(s, x, y, x + 15, y + 7, c)
            s[y + 1:y + 7:2, max(0, x + 1):x + 15:3, :3] = np.array(c) * .6
    return s

def window(kind):
    s = sheet(30, 46, TEAL2)
    fill(s, 1, 1, 29, 40, TEAL); fill(s, 3, 3, 27, 39, NIGHT)
    if kind in ("lit", "half", "blind"):
        for y in range(3, 39): fill(s, 3, y, 27, y + 1, (252, 180, 72) if y < 9 else (216, 108, 0) if y < 30 else (180, 72, 0))
        s[9:13:2, 3:27:2, :3] = (252, 180, 72); s[30:36:2, 4:27:2, :3] = (216, 108, 0)
    if kind == "half": fill(s, 3, 3, 27, 20, NIGHT)
    if kind == "blind":
        for y in range(4, 28, 3): fill(s, 3, y, 27, y + 2, (108, 72, 36))
    if kind == "dark":
        for k in range(16): fill(s, 5 + k, 30 - k, 7 + k, 31 - k, (0, 72, 72))
    fill(s, 14, 3, 16, 39, TEAL2); fill(s, 3, 20, 27, 22, TEAL2)
    fill(s, 0, 40, 30, 46, STONE2); fill(s, 0, 40, 30, 42, STONE)
    return s

def tall_sign(text, col, edge, group):
    s = sheet(24, len(text) * 17 + 12, (0, 0, 36)); g = 200 + group
    h = s.shape[0]
    for x0, y0, x1, y1 in ((1, 1, 23, 3), (1, h - 3, 23, h - 1), (1, 1, 3, h - 1), (21, 1, 23, h - 1)): fill(s, x0, y0, x1, y1, edge, g + 1)
    for i, ch in enumerate(text): glyph(s, ch, 7, 8 + i * 17, 2, col, g)
    return s

def wide_sign(text, col, edge, group, k=2):
    w = len(text) * 6 * k + 18; s = sheet(w, 7 * k + 16, (0, 0, 0)); g = 200 + group; h = s.shape[0]
    for y in range(3, h - 3, 3): fill(s, 3, y, w - 3, y + 1, tuple(c // 3 for c in edge), g + 1)
    fill(s, 0, 0, w, 2, edge, g + 1); fill(s, 0, h - 2, w, h, edge, g + 1); fill(s, 0, 0, 2, h, edge, g + 1); fill(s, w - 2, 0, w, h, edge, g + 1)
    fill(s, 6, 6, w - 6, h - 6, (0, 0, 0))
    for i, ch in enumerate(text): glyph(s, ch, 10 + i * 6 * k, 8, k, col, g)
    return s

def arrow(col, group):
    s = sheet(36, 30)
    for i in range(4):
        for t in range(15): fill(s, 2 + i * 8 + t // 2, t, 6 + i * 8 + t // 2, t + 1, col, 200 + (group + i) % 4); fill(s, 2 + i * 8 + t // 2, 29 - t, 6 + i * 8 + t // 2, 30 - t, col, 200 + (group + i) % 4)
    return s

def poster():
    """Rooftop billboard: a sunset over the bay for a made-up radio station."""
    s = sheet(150, 64, (36, 0, 72))
    for y in range(4, 40): fill(s, 4, y, 146, y + 1, ((72, 0, 108), (144, 36, 108), (216, 72, 72), (252, 144, 36))[min(3, (y - 4) // 9)])
    for y in range(-20, 21):
        if (y + 20) % 7 < 5 or y < 0: w = int(math.sqrt(400 - y * y)); fill(s, 112 - w, max(4, 32 + y), min(146, 112 + w), 33 + y, (252, 216, 72)) if 32 + y < 40 else None
    fill(s, 4, 40, 146, 60, (0, 0, 72))
    for y in range(42, 60, 4): fill(s, 96 - (y - 40), y, 128 + (y - 40), y + 1, (252, 144, 36))
    for i, ch in enumerate("NIGHT"): glyph(s, ch, 10 + i * 12, 9, 2, (252, 252, 252), 203)
    for i, ch in enumerate("FM 99"): glyph(s, ch, 10 + i * 12, 44, 2, CYAN, 203)
    for x0, y0, x1, y1 in ((0, 0, 150, 3), (0, 61, 150, 64), (0, 0, 3, 64), (147, 0, 150, 64)): fill(s, x0, y0, x1, y1, STONE)
    return s

def tank():
    s = sheet(44, 62)
    for x in (6, 20, 35): fill(s, x, 36, x + 3, 62, (72, 36, 0))
    for k in range(18): fill(s, 8 + k, 42 + k, 10 + k, 43 + k, (72, 36, 0)); fill(s, 34 - k, 42 + k, 36 - k, 43 + k, (72, 36, 0))
    fill(s, 4, 12, 40, 38, (108, 72, 36))
    for x in range(4, 40, 4): fill(s, x, 12, x + 1, 38, (72, 36, 0))
    fill(s, 4, 17, 40, 19, (36, 36, 36)); fill(s, 4, 32, 40, 34, (36, 36, 36))
    for k in range(12): fill(s, 21 - k * 2, k, 23 + k * 2, k + 1, (72, 72, 72))
    return s

def escape():
    s = sheet(46, 58); c, d = (108, 72, 72), (72, 36, 36)
    fill(s, 0, 54, 46, 58, d); fill(s, 0, 53, 46, 54, c); fill(s, 0, 32, 46, 34, c)
    for x in range(0, 46, 5): fill(s, x, 34, x + 1, 54, c)
    for k in range(32): fill(s, 8 + k, k, 11 + k, k + 1, d if k % 4 else c)
    fill(s, 0, 32, 2, 54, c); fill(s, 44, 32, 46, 54, c)
    return s

def cooler():
    s = sheet(24, 17, (108, 108, 108)); fill(s, 1, 1, 23, 16, (144, 144, 144)); fill(s, 3, 3, 16, 14, (36, 36, 36))
    for y in range(4, 14, 2): fill(s, 3, y, 16, y + 1, (72, 72, 72))
    fill(s, 18, 4, 21, 6, GRN, 200); return s

def cornice():
    s = sheet(64, 14, STONE2); fill(s, 0, 0, 64, 2, (0, 216, 108)); fill(s, 0, 2, 64, 6, STONE); fill(s, 0, 12, 64, 14, STONE3)
    for x in range(0, 64, 8): fill(s, x, 7, x + 5, 11, STONE)
    return s

def railing():
    s = sheet(64, 40); c, d = (108, 72, 252), (72, 36, 144)
    fill(s, 0, 3, 64, 6, c); fill(s, 0, 6, 64, 7, d); fill(s, 0, 32, 64, 34, d)
    for x in range(4, 64, 8): fill(s, x, 6, x + 1, 33, (0, 108, 108))
    fill(s, 0, 0, 5, 40, d); fill(s, 1, 0, 4, 40, c); fill(s, 0, 0, 5, 3, ORG); return s

def concrete(rng):
    s = sheet(64, 64, (52, 56, 60)); spots = rng.random((32, 32)).repeat(2, 0).repeat(2, 1)
    s[spots < .12, :3] = (40, 44, 50); s[spots > .93, :3] = (68, 72, 76); fill(s, 0, 0, 64, 1, (30, 34, 38)); fill(s, 0, 0, 1, 64, (30, 34, 38))
    return s

class Atlas:
    def __init__(self, size=2048):
        self.img, self.at, self.x, self.y, self.row = np.zeros((size, size, 4), np.uint8), {}, 0, 0, 0
        self.size = size
    def add(self, name, a):
        h, w = a.shape[:2]
        if self.x + w > self.size: self.x, self.y, self.row = 0, self.y + self.row + 1, 0
        if self.y + h > self.size: raise RuntimeError("scenery atlas is full")
        self.img[self.y:self.y + h, self.x:self.x + w] = a
        self.at[name] = (self.x, self.y, w, h); self.x += w + 1; self.row = max(self.row, h)

SIGNS = dict(  # name: (words, letter colour, edge colour, flicker group)
    hotel=("HOTEL", PINK, CYAN, 0), arcade=("ARCADE", YEL, RED, 2), jazz=("JAZZ", CYAN, PINK, 4), noodles=("NOODLES", RED, YEL, 0),
    gym=("GYM", GRN, ORG, 2), club=("CLUB 9", PINK, BLU, 4), pawn=("PAWN", YEL, GRN, 6), diner=("DINER", ORG, CYAN, 2), bowl=("BOWL", CYAN, RED, 0))
BANNERS = dict(tattoo=("TATTOO", RED, CYAN, 4), records=("RECORDS", CYAN, PINK, 0), karate=("KARATE", YEL, RED, 2), late=("OPEN LATE", GRN, PINK, 6), pool=("POOL HALL", ORG, GRN, 4))

def make_atlas():
    rng, a = np.random.default_rng(92), Atlas()
    import props, signs, street, scenes, places, ruins, harbour
    street.pictures(a); props.pictures(a); signs.pictures(a); scenes.pictures(a); places.pictures(a); ruins.pictures(a); harbour.pictures(a)
    a.add("brick", bricks(128, 128, rng)); a.add("brickb", bricks(128, 128, rng, (40, 44, 66), (30, 32, 44))); a.add("brickc", bricks(128, 128, rng, (74, 30, 32), (54, 26, 34))); a.add("poster", poster()); a.add("board1_x", signs.broken(signs.cola(), 4))
    for n, v in SIGNS.items(): a.add(n, tall_sign(*v)); a.add(n + "_x", signs.broken(tall_sign(*v), len(n)))
    for n, v in BANNERS.items(): a.add(n, wide_sign(*v))
    for k in ("lit", "dark", "half", "blind"): a.add("win_" + k, window(k))
    a.add("escape", escape()); a.add("tank", tank()); a.add("cooler", cooler()); a.add("cornice", cornice())
    a.add("concrete", concrete(rng)); a.add("rail", railing()); a.add("arrow", arrow(YEL, 0)); a.add("black", sheet(8, 8, (3, 5, 9))); a.add("roof", sheet(8, 8, (20, 22, 26))); a.add("lamp", sheet(8, 8, (200, 240, 252)))
    return a


def build(level, atlas, line_at, ZS):
    """Quads as rows of x, y, z, u, v, shade; and soft light pools as x, y, z, r, g, b, a.
    Returns what is always drawn, what is only drawn when you stand inside, the light pools,
    the roadway, and the lamps for the light tracer."""
    import signs, street
    wall, front, always, inside, light, lamps, road, moving, over, gate = level["wall"], level["front"], [], [], [], [], [], [], [], []
    out = always
    def quad(p, name, shade, u=(0, 1), v=(0, 1), px=None, corners=None):
        x, y, w, h = atlas.at[name]
        if px: u0, v0, u1, v1 = x + px[0], y + px[1], x + px[2], y + px[3]
        else: u0, u1, v0, v1 = x + u[0] * w, x + u[1] * w, y + v[0] * h, y + v[1] * h
        sh = shade if isinstance(shade, tuple) else (shade,) * 4
        for q, uv, s in zip(p, [(x + i, y + j) for i, j in corners] if corners else ((u0, v0), (u1, v0), (u1, v1), (u0, v1)), sh): out.append((*q, *uv, s))
    def tiled(p, q, h0, h1, name, shade, w=128, tall=128):
        """Upright wall from ground point p to q, covered in repeats of one picture."""
        (x0, z0), (x1, z1) = p, q; n = math.hypot(x1 - x0, z1 - z0)
        if n < 1 or h1 <= h0: return
        at = lambda d: (x0 + (x1 - x0) * d / n, z0 + (z1 - z0) * d / n)
        d = 0
        while d < n:
            e = min(n, d + w); (ax, az), (bx, bz) = at(d), at(e); h = h0
            while h < h1:
                t = min(h1, h + tall)
                quad([(ax, t, az), (bx, t, bz), (bx, h, bz), (ax, h, az)], name, shade, px=(0, tall - (t - h), e - d, tall)); h = t
            d = e
    face = lambda x: line_at(wall, x) * ZS
    for x0, x1, top, start, _, *look in level["roofs"]:     # storeys above the original shops
        tiled((x0, face(x0)), (x1, face(x1)), start, top, look[0] if look else "brick", 1)

    # ---- roofs, gable ends and cornices for every building
    roofs = level["roofs"]
    for i, (x0, x1, top, *_) in enumerate(roofs):
        fa, fb = line_at(wall, x0, True) * ZS, line_at(wall, x1) * ZS
        deep = 170
        quad([(x0, top, fa - deep), (x1, top, fb - deep), (x1, top, fb), (x0, top, fa)], "roof", 1)
        for x, f, other in ((x0, fa, roofs[i - 1][2] if i and roofs[i - 1][1] == x0 else 0),
                            (x1, fb, roofs[i + 1][2] if i + 1 < len(roofs) and roofs[i + 1][0] == x1 else 0)):
            tiled((x, f - deep), (x, f), other, top, (*roofs[i][5:], "brick")[0], .5)
        if x1 - x0 < 30: continue
        x = x0
        while x < x1:
            n = min(x1, x + 64)
            za, zb = line_at(wall, x, True) * ZS, line_at(wall, n) * ZS
            quad([(x, top + 4, za + 9), (n, top + 4, zb + 9), (n, top - 10, zb + 9), (x, top - 10, za + 9)], "cornice", 1, px=(0, 0, n - x, 14))
            quad([(x, top - 10, za), (n, top - 10, zb), (n, top - 10, zb + 9), (x, top - 10, za + 9)], "black", 1)
            quad([(x, top + 4, za - 4), (n, top + 4, zb - 4), (n, top + 4, zb + 9), (x, top + 4, za + 9)], "cornice", 1.1, px=(0, 2, n - x, 5))
            quad([(x, top + 4, za - 4), (n, top + 4, zb - 4), (n, top, zb - 4), (x, top, za - 4)], "cornice", .5, px=(0, 7, n - x, 11))
            x = n

    # ---- things on walls. side +1 faces the street from the buildings, -1 from across it
    def plate(name, x, h, d, side=1, shade=1.0, thick=True, flip=False):
        _, _, w, t = atlas.at[name]
        z = lambda q: (line_at(wall, q) * ZS + d) if side > 0 else (line_at(front, q) * ZS - d)
        a, b = (x, x + w) if side > 0 else (x + w, x)
        quad([(a, h + t, z(a)), (b, h + t, z(b)), (b, h, z(b)), (a, h, z(a))], name, shade, u=(1, 0) if flip else (0, 1))
        if thick:
            for e in (a, b): quad([(e, h + t, z(e) - side * d), (e, h + t, z(e)), (e, h, z(e)), (e, h, z(e) - side * d)], "black", 1)
            for y in (h, h + t): quad([(a, y, z(a) - side * d), (b, y, z(b) - side * d), (b, y, z(b)), (a, y, z(a))], "black", 1)
        return (x + w / 2, h + t / 2, z(x + w / 2))
    def halo(at, axis, w, h, col, a=.30):
        x, y, z = at; dx, dz = axis; N = 10
        for k in range(N):
            p0, p1 = (k * 2 * math.pi / N, (k + 1) * 2 * math.pi / N)
            rim = [(x + dx * math.cos(p) * w, y + math.sin(p) * h, z + dz * math.cos(p) * w) for p in (p0, p1)]
            c = [q / 255 for q in col]
            light.extend([(*at, *c, a), (*at, *c, a), (*rim[1], *c, 0), (*rim[0], *c, 0)])
    def blade(name, x, h, side=1, k=1.0, broken=False):
        """A sign that sticks out over the pavement so you can read it walking along."""
        w, t = (q * k for q in atlas.at[name][2:])
        base = line_at(wall, x) * ZS if side > 0 else line_at(front, x) * ZS
        z0, z1 = (base + 8, base + 8 + w) if side > 0 else (base - 8 - w, base - 8)
        if broken:                                           # hanging by one bracket, most of it dark
            g = w * .20; pic = name + "_x"
            quad([(x - 1, h + t, z0), (x + 5, h + t - g, z1), (x + 5, h - g, z1), (x - 1, h, z0)], pic, 2); quad([(x + 6, h + t - g, z1), (x, h + t, z0), (x, h, z0), (x + 6, h - g, z1)], pic, 2)
            quad([(x, h + t * .8 + 2, base), (x, h + t * .8 + 2, z0 + 3), (x, h + t * .8, z0 + 3), (x, h + t * .8, base)], "cornice", .7, px=(0, 3, 8, 5)); quad([(x, h + t + 26, base), (x, h + t - g * .5, z0 + w * .6), (x, h + t - g * .5 - 1.4, z0 + w * .6), (x, h + t + 24.6, base)], "black", 1)
            return
        quad([(x - 3, h + t, z0), (x - 3, h + t, z1), (x - 3, h, z1), (x - 3, h, z0)], name, 2)
        quad([(x + 3, h + t, z1), (x + 3, h + t, z0), (x + 3, h, z0), (x + 3, h, z1)], name, 2)
        for z in (z0, z1): quad([(x - 3, h + t, z), (x + 3, h + t, z), (x + 3, h, z), (x - 3, h, z)], "black", 1)
        for y in (h, h + t): quad([(x - 3, y, z0), (x + 3, y, z0), (x + 3, y, z1), (x - 3, y, z1)], "black", 1)
        for y in (h + t * .2, h + t * .8):
            quad([(x - 1, y + 2, base), (x - 1, y + 2, z0 if side > 0 else z1), (x - 1, y, z0 if side > 0 else z1), (x - 1, y, base)], "cornice", .7, px=(0, 3, 8, 5))
        col = SIGNS[name][1] if name in SIGNS else signs.LOGOS[name][1]; power = min(3400, t * w * 1.05)
        for sx in (-1, 1): lamps.append((x + sx * 8, h + t / 2, (z0 + z1) / 2, sx, 0, 0, *(c / 255 for c in col), power))
        halo((x, h + t / 2, (z0 + z1) / 2), (0, 1), w * .7 + 12, t * .75, col, .16)
        halo((x, h + t / 2, base + side * 1.5), (1, 0), 46, t * .7, col, .22)
    def banner(name, x, h, side=1):
        at = plate(name, x, h, 7, side, 2); w, t = atlas.at[name][2:]
        lamps.append((at[0], at[1], at[2] + side * 8, 0, 0, side, *(c / 255 for c in BANNERS[name][1]), w * 22))
        halo((at[0], at[1], at[2] - side * 5.5), (1, 0), w * .8, t * 1.5, BANNERS[name][1], .28)

    for item in level["city"]:
        kind, side = item[0], 1
        if kind.startswith("~"): kind, side, out = kind[1:], -1, inside     # across the street
        else: out = always
        if kind == "windows":
            _, xs, floors, seed = item; rng = random.Random(seed)      # same windows on every PC
            for h in floors:
                for x in xs:
                    k = rng.choice(["lit", "dark", "dark", "half", "blind", "lit"])
                    at = plate("win_" + k, x, h, 3, side)
                    if k != "dark": lamps.append((at[0], at[1], at[2] + side * 8, 0, 0, side, 1, .62, .2, 260 if k == "lit" else 150))
                    if rng.random() < .16: plate("cooler", x + 3, h - 12, 13, side, .8)
        elif kind == "ruined":
            import ruins
            _, xs, floors, seed = item; rng = random.Random(seed); k = None
            for h in floors:
                for x in xs:
                    k = ruins.choose(rng, k); at = plate(f"old_{k}{rng.randrange(2)}", x, h, 3, side)
                    if k == "lit": lamps.append((at[0], at[1], at[2] + 8, 0, 0, 1, 1, .62, .2, 200))
        elif kind == "blade": blade(item[1], item[2], item[3], side, *item[4:])
        elif kind == "banner": banner(item[1], item[2], item[3], side)
        elif kind == "escape":
            for h in item[2]: plate("escape", item[1], h, 20, side, .9, thick=False)
        elif kind == "garage":
            x0, x1, deep, tall = item[1:]; z = face((x0 + x1) / 2)
            x0, x1 = x0 + 1, x1 - 1
            for x in range(x0, x1, 64):                        # concrete floor and ceiling
                n = min(x1, x + 64)
                for k in range(0, deep, 64):
                    m = min(deep, k + 64)
                    quad([(x, .3, z - m), (n, .3, z - m), (n, .3, z - k), (x, .3, z - k)], "concrete", 1, px=(0, 0, n - x, m - k))
                    quad([(x, tall - .5, z - m), (n, tall - .5, z - m), (n, tall - .5, z - k), (x, tall - .5, z - k)], "concrete", .7, px=(0, 0, n - x, m - k))
            tiled((x0, z - deep), (x1, z - deep), 0, tall, "brick", 1)
            tiled((x0, z), (x0, z - deep), 0, tall, "brick", .9); tiled((x1, z - deep), (x1, z), 0, tall, "brick", .9)
            for x in range(x0 + 24, x1 - 40, 74):              # strip lights
                quad([(x, tall - 2, z - deep * .5 - 3), (x + 44, tall - 2, z - deep * .5 - 3), (x + 44, tall - 2, z - deep * .5 + 3), (x, tall - 2, z - deep * .5 + 3)], "lamp", 2)
            lamps.append(((x0 + x1) / 2, tall - 20, z + 14, 0, 0, 1, .55, .9, 1, 2200))
        elif kind == "arrow": plate("arrow", item[1], item[2], 6, side, 2, thick=False, flip=len(item) > 3)
        elif kind in ("poster", "tank", "board1", "board2"):
            _, x, h = item; w, t = atlas.at[kind][2:]; z = face(x + w / 2) - (70 if kind == "tank" else 14)
            quad([(x, h + t + 10, z), (x + w, h + t + 10, z), (x + w, h + 10, z), (x, h + 10, z)], kind, 1.0)
            if kind != "tank":
                quad([(x, h + t + 10, z - 3), (x + w, h + t + 10, z - 3), (x + w, h + 10, z - 3), (x, h + 10, z - 3)], "black", 1)
                for q in (x + 14, x + w - 20): quad([(q, h + 10, z), (q + 5, h + 10, z), (q + 5, h, z), (q, h, z)], "cornice", .6, px=(0, 3, 5, 6))
            else:
                quad([(x + w / 2, h + t + 10, z - w / 2), (x + w / 2, h + t + 10, z + w / 2), (x + w / 2, h + 10, z + w / 2), (x + w / 2, h + 10, z - w / 2)], kind, .7)
    if "ruins" in level:
        import ruins
        out = always; top_at = lambda x: next((r[2] for r in level["roofs"] if r[0] <= x < r[1]), 0)
        ruins.build(level, lambda p, name, shade, px: quad(p, name, shade, px=px), face, top_at)
    # ---- the road, the cars and the far side
    if "street" in level or "scene" in level:
        def onto(target, *a, **k):
            nonlocal out
            keep, out = out, target; quad(*a, **k); out = keep
        def wall_onto(target, *a, **k):
            nonlocal out
            keep, out = out, target; tiled(*a, **k); out = keep
        if "scene" in level: import scenes
        (scenes if "scene" in level else street).build(level, atlas, onto, wall_onto, halo, (road, always, inside, moving, over, gate) if "scene" in level else (road, always, inside), light, lamps)
    # ---- railing where the original street simply stops
    out = always
    for (x0, y0), (x1, y1) in level["rails"]:
        n = math.hypot(x1 - x0, (y1 - y0) * ZS); d = 0
        while d < n:
            e = min(n, d + 64); p = [(x0 + (x1 - x0) * k / n, (y0 + (y1 - y0) * k / n) * ZS) for k in (d, e)]
            quad([(p[0][0], 40, p[0][1]), (p[1][0], 40, p[1][1]), (p[1][0], 0, p[1][1]), (p[0][0], 0, p[0][1])], "rail", 1, px=(0, 0, e - d, 40)); d = e
    # ---- the end of the opposite wall
    out = inside
    for x0, x1, *_ in level["far_side"]:
        z = line_at(front, x0) * ZS; tiled((x0, z), (x0, z + 170), 0, level.get("far_height", 408), "brick", .5)
        quad([(x0, 408, z), (x1, 408, line_at(front, x1) * ZS), (x1, 408, line_at(front, x1) * ZS + 170), (x0, 408, z + 170)], "roof", 1)
    return always, inside, light, road, moving, over, gate, lamps
