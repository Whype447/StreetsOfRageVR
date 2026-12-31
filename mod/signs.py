"""Picture signs in neon tube, billboards and two more house fronts, all drawn by code."""
import math
import numpy as np
from city import sheet, fill, glyph, SOLID, PINK, CYAN, YEL, GRN, RED, ORG, BLU, STONE

WHITE = (252, 252, 252)


class Tube:
    """A dark board with a coloured edge that neon lines are bent on."""
    def __init__(self, w, h, edge, group, back=(8, 8, 26), frame="box"):
        self.s, self.g = sheet(w, h), 200 + group; self.y, self.x = np.mgrid[0:h, 0:w] + .5; s = self.s
        if frame == "round": d = np.hypot((self.x - w / 2) / (w / 2), (self.y - h / 2) / (h / 2)) - 1; inside = d < 0; rim = (d < -.5 / w) & (d > -5.2 / w)
        else:
            c = 6; d = np.minimum.reduce((self.x, w - self.x, self.y, h - self.y, (np.minimum(self.x, w - self.x) + np.minimum(self.y, h - self.y) - c) * .71)); inside = d > 0; rim = (d > .8) & (d < 2.9)
        s[inside] = (*back, SOLID); s[rim] = (*edge, self.g + 1)
    def _put(self, d, r, col, core):
        self.s[d < r] = (*col, self.g)
        if core: self.s[d < r * .38] = (*(np.array(col) * .35 + 165).astype(int), self.g)
    def line(self, pts, col, r=1.35, close=False, core=True):
        pts = list(pts); d = np.full(self.x.shape, 99.0)
        for (a, b), (c, e) in zip(pts, pts[1:] + (pts[:1] if close else [])) if close else zip(pts, pts[1:]):
            u, v = c - a, e - b; t = np.clip(((self.x - a) * u + (self.y - b) * v) / (u * u + v * v + 1e-6), 0, 1); d = np.minimum(d, np.hypot(self.x - a - t * u, self.y - b - t * v))
        self._put(d, r, col, core); return self
    def arc(self, cx, cy, rx, ry, a, b, col, r=1.35, n=18): return self.line([(cx + rx * math.cos(math.radians(a + (b - a) * k / n)), cy + ry * math.sin(math.radians(a + (b - a) * k / n))) for k in range(n + 1)], col, r)
    def blob(self, pts, col):
        inside = np.zeros(self.x.shape, bool); p = list(pts)
        for (a, b), (c, e) in zip(p, p[1:] + p[:1]):
            if b != e: inside ^= ((b > self.y) != (e > self.y)) & (self.x < (c - a) * (self.y - b) / (e - b) + a)
        self.s[inside] = (*(np.array(col) * .38).astype(int), self.g); return self.line(pts, col, close=True)
    def text(self, words, y, col, k=1):
        x = self.s.shape[1] // 2 - (len(words) * 6 - 1) * k // 2
        for i, ch in enumerate(words): glyph(self.s, ch, x + i * 6 * k, y, k, col, self.g)
        return self


def curve(pts, n=8):
    """A smooth line through the points."""
    p = [pts[0], *pts, pts[-1]]; out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out + [pts[-1]]

def gym():
    """A strong arm curling a dumbbell."""
    t = Tube(72, 68, ORG, 2)
    arm = curve([(7, 46), (18, 40), (27, 33), (36, 32), (42, 36), (45, 34), (43, 26), (42, 20)]) + curve([(53, 20), (55, 28), (56, 38), (53, 47), (45, 51), (34, 50), (22, 53), (8, 55)])
    t.blob(arm, YEL); t.line(curve([(29, 38), (35, 36.5), (40, 39.5)]), YEL, .8); t.line(curve([(46, 40), (48, 44), (45, 47)]), YEL, .8)
    t.line(((30, 14), (66, 14)), CYAN, 1.6)
    for x, h in ((24, 5), (29, 8), (61, 8), (66, 5)): t.line(((x, 14 - h), (x, 14 + h)), CYAN, 1.9)
    t.blob(((41, 9), (53, 9), (55, 13), (54, 20), (42, 20), (40, 14)), YEL)
    for x in (44.5, 47.5, 50.5): t.line(((x, 11), (x, 17)), YEL, .6)
    return t.text("GYM", 58, GRN).s

def bowl():
    t = Tube(50, 72, RED, 0)
    pin = curve([(20, 6), (16, 9), (15.5, 14), (18, 20), (17, 26), (13, 34), (12, 42), (15, 50), (18, 53)]); t.blob(pin + [(41 - x, y) for x, y in reversed(pin)], WHITE)
    t.line(((16.6, 18), (24.4, 18)), RED); t.line(((17, 21.4), (24, 21.4)), RED)
    t.blob([(33 + 11 * math.cos(a * math.tau / 20), 44 + 11 * math.sin(a * math.tau / 20)) for a in range(20)], CYAN)
    for x, y in ((31, 39), (36, 39), (33.5, 43)): t.line(((x, y), (x, y + .5)), WHITE, 1.1)
    return t.text("BOWL", 60, YEL).s

def diner():
    """A burger and a cup of coffee."""
    t = Tube(88, 58, CYAN, 2)
    t.blob(curve([(8, 24), (10, 16), (18, 10), (28, 9), (38, 11), (46, 17), (48, 24)]), ORG)
    for x, y in ((18, 15), (26, 13), (35, 15), (22, 19), (31, 19)): t.line(((x, y), (x + 1.5, y - .6)), YEL, .7)
    t.line(curve([(7, 28), (13, 31), (19, 28), (25, 31), (31, 28), (37, 31), (43, 28), (49, 30)]), GRN); t.line(((9, 34), (47, 34)), RED, 1.9); t.blob(((9, 38), (47, 38), (45, 43), (11, 43)), ORG)
    t.blob(((58, 24), (76, 24), (74, 40), (70, 43), (63, 43), (60, 40)), WHITE); t.arc(76, 31, 5, 5, -80, 95, WHITE)
    for x in (63, 70): t.line(curve([(x, 20), (x + 2, 16), (x - 1, 12), (x + 1, 8)]), PINK, .9)
    return t.text("DINER", 48, YEL).s

def jazz():
    """A saxophone and two notes."""
    t = Tube(56, 80, PINK, 4)
    t.line(curve([(14, 13), (19, 10), (24, 12), (25, 19), (25, 34), (25, 50), (29, 59), (37, 59), (42, 52), (43, 42)]), YEL, 2.6)
    t.blob(((36, 43), (39, 35), (50, 32), (48, 42), (46, 50), (39, 50)), YEL)
    for y in (24, 31, 38, 45): t.line(((29, y), (32, y)), ORG, 1.3)
    t.line(((9, 13), (14, 13)), WHITE, 1.2)
    t.line(((40, 24), (40, 12), (48, 10), (48, 21)), CYAN, 1.1); t.line(((37, 24), (40, 24)), CYAN, 1.8); t.line(((45, 21), (48, 21)), CYAN, 1.8)
    t.line(((13, 44), (13, 34), (17, 36)), CYAN, 1); t.line(((10.6, 44), (13, 44)), CYAN, 1.6)
    return t.text("JAZZ", 68, CYAN).s

def noodles():
    t = Tube(66, 64, YEL, 0, (30, 0, 6))
    t.blob([(9, 33), (57, 33)] + [(33 + 24 * math.cos(math.radians(a)), 33 + 20 * math.sin(math.radians(a))) for a in range(10, 180, 14)], RED); t.line(((22, 54), (44, 54)), RED, 1.8)
    for k in range(4): t.line(curve([(15 + k * 10, 32), (17 + k * 10, 27), (21 + k * 10, 27), (23 + k * 10, 32)]), YEL, 1.1)
    for a in (0, 5): t.line(((28 + a, 31), (52 + a, 7 + a * .6)), ORG, 1.1)
    for x in (13, 22, 31): t.line(curve([(x, 22), (x + 3, 17), (x - 2, 12), (x + 1, 7)]), WHITE, .9)
    for a in range(16, 52, 9): t.line(((a, 39), (a + 4, 39), (a + 4, 43), (a + 1, 43)), YEL, .6)
    return t.s

def pawn():
    t = Tube(48, 66, GRN, 6)
    t.line(((9, 10), (39, 10)), YEL, 1.6); t.line(((24, 5), (24, 24)), YEL)
    for x, y in ((12, 24), (36, 24), (24, 36)): t.line(((x, 10), (x, y - 7)), YEL, 1); t.blob([(x + 7.5 * math.cos(a * math.tau / 18), y + 7.5 * math.sin(a * math.tau / 18)) for a in range(18)], YEL)
    return t.text("PAWN", 52, WHITE).s

def club():
    """A cocktail glass."""
    t = Tube(58, 74, BLU, 4, (22, 0, 30))
    t.blob(((10, 14), (46, 14), (28, 36)), CYAN); t.blob(((16, 20), (40, 20), (28, 34)), PINK); t.line(((28, 36), (28, 53)), CYAN, 1.5); t.line(((17, 54), (39, 54)), CYAN, 1.8)
    t.line(((24, 28), (44, 6)), YEL, 1); t.line(((36, 15), (36.4, 15.2)), GRN, 3.4); t.arc(46, 14, 6, 6, 150, 400, ORG, 1.2)
    return t.text("CLUB 9", 62, PINK).s

def arcade():
    """A small invader."""
    t = Tube(60, 52, RED, 2, (0, 0, 20)); art = ("..X.....X..", "...X...X...", "..XXXXXXX..", ".XX.XXX.XX.", "XXXXXXXXXXX", "X.XXXXXXX.X", "X.X.....X.X", "...XX.XX...")
    for j, row in enumerate(art):
        for i, c in enumerate(row):
            if c == "X": fill(t.s, 8 + i * 4, 6 + j * 4, 11 + i * 4, 9 + j * 4, GRN, t.g)
    return t.text("ARCADE", 41, YEL).s

def hotel():
    """A sleeping moon."""
    t = Tube(60, 60, PINK, 0, frame="round"); t.blob(curve([(33, 9), (24, 12), (18, 20), (18, 30), (25, 38), (34, 40), (40, 37), (32, 34), (28, 26), (28, 17), (33, 9)], 5)[:-1], YEL)
    for x, y, k in ((36, 14, 1), (40, 23, 1)): t.line(((x, y), (x + 5 * k, y), (x, y + 6 * k), (x + 5 * k, y + 6 * k)), CYAN, .9)
    return t.text("HOTEL", 41, WHITE).s

def dragon():
    """A round board with a fish on it."""
    t = Tube(66, 66, RED, 6, (36, 4, 4), "round"); t.blob(curve([(12, 33), (20, 23), (34, 21), (45, 30), (55, 21), (54, 33), (56, 45), (45, 37), (34, 45), (20, 43), (12, 33)], 5)[:-1], ORG)
    t.line(((20, 31), (20.3, 31.2)), WHITE, 1.5); t.arc(20, 33, 8, 9, -55, 55, YEL, .9)
    for x in (33, 39): t.arc(x - 6, 33, 6, 6, -50, 50, YEL, .8)
    return t.text("SUSHI", 49, WHITE).s


# name: (drawing, light colour)
LOGOS = dict(gym_p=(gym, YEL), bowl_p=(bowl, CYAN), diner_p=(diner, ORG), jazz_p=(jazz, YEL), noodles_p=(noodles, RED), pawn_p=(pawn, YEL),
             club_p=(club, PINK), arcade_p=(arcade, GRN), hotel_p=(hotel, PINK), sushi_p=(dragon, ORG))


# ---------------- billboards
def _frame(s):
    h, w = s.shape[:2]
    for a in ((0, 0, w, 3), (0, h - 3, w, h), (0, 0, 3, h), (w - 3, 0, w, h)): fill(s, *a, STONE)
    return s

def cola():
    """A bottle pouring over a red sun."""
    s = sheet(150, 64, (120, 0, 10)); y, x = np.mgrid[0:64, 0:150]
    for k in range(12):
        a = np.arctan2(y - 32, x - 116); s[((a / math.tau * 24) % 2 < 1) & (x > 3)] = (160, 8, 14, SOLID)
    s[np.hypot(x - 116, y - 32) < 25] = (252, 216, 72, SOLID)
    b = np.abs((x - 116) * .94 + (y - 32) * .34); l = (y - 32) * .94 - (x - 116) * .34
    s[(l > -4) & (l < 26) & (b < 8)] = (70, 26, 8, SOLID); s[(l > -25) & (l <= -4) & (b < 3 + np.clip(l + 14, 0, 10) * .5)] = (70, 26, 8, SOLID); s[(l > 4) & (l < 17) & (b < 8)] = (240, 240, 240, SOLID); s[(l > -28) & (l < -23) & (b < 4)] = (200, 200, 200, SOLID)
    s[(l > -4) & (l < 26) & (b > 4.6) & (b < 6) & (x > 116)] = (190, 110, 50, SOLID)
    for i, ch in enumerate("FIZZ"): glyph(s, ch, 10 + i * 18, 11, 3, WHITE, 203)
    for i, ch in enumerate("ICE COLD"): glyph(s, ch, 12 + i * 8, 44, 1, (252, 216, 72), SOLID)
    return _frame(s)

def movie():
    """A film poster lying on its side: two fists and a skyline."""
    s = sheet(112, 84, (8, 12, 40)); rng = np.random.default_rng(5)
    for y in range(4, 60): fill(s, 3, y, 109, y + 1, (12 + y * 3, 8, 60 - y // 2))
    y, x = np.mgrid[0:84, 0:112]; s[(np.hypot(x - 56, y - 38) < 21)] = (252, 120, 30, SOLID); s[(np.hypot(x - 56, y - 38) < 17)] = (252, 190, 70, SOLID)
    for x0 in range(3, 109, 9): h = int(rng.integers(8, 26)); fill(s, x0, 60 - h, x0 + 8, 60, (10, 8, 24)); [fill(s, x0 + 2 + 3 * int(rng.integers(2)), q, x0 + 4 + 3 * int(rng.integers(2)), q + 1, (252, 200, 90)) for q in range(62 - h, 58, 4)]
    for f in (1, -1):                                        # two fighters face to face
        for a, b, c, d in ((18, 26, 26, 60), (17, 16, 25, 25), (26, 30, 39, 35), (12, 50, 20, 60), (24, 48, 32, 60)):
            a, c = (a + 5, c + 5) if f > 0 else (107 - c, 107 - a); fill(s, a, b, c, d, (6, 4, 14))
    fill(s, 3, 60, 109, 81, (6, 6, 12))
    for i, ch in enumerate("CITY HEAT"): glyph(s, ch, 6 + i * 11, 63, 2 if ch != " " else 1, (252, 60, 40), 203)
    return _frame(s)


def broken(s, seed):
    """A sign nobody has mended: most tubes dead, a stretch still flickering, a corner knocked out."""
    rng = np.random.default_rng(seed); h, w = s.shape[:2]; y, x = np.mgrid[0:h, 0:w]; s = s.copy()
    lit = (s[..., 3] >= 200) & (s[..., 3] < 208); a = int(rng.integers(0, max(1, h - h // 4))); alive = (y >= a) & (y < a + h // 4) if h > w else (x >= w * .55) & (x < w * .8)
    dead = lit & ~alive; c = s[..., :3].astype(float); c[dead] = c[dead] * .20 + 14; c[~lit] *= .55; s[..., :3] = c; s[dead, 3] = SOLID; s[lit & alive, 3] = 207
    k = min(h, w) * .42; cx = 0 if seed % 2 else w; edge = np.abs(x - cx) + np.abs(y - h) + 3 * np.sin(x * 1.7) + 2 * np.cos(y * 2.3); s[edge < k] = 0; s[(edge >= k) & (edge < k + 2.5) & (s[..., 3] > 0)] = (70, 66, 62, SOLID)
    for _ in range(3):
        p, q, t = rng.random() * w, rng.random() * h, rng.random() * 6.3
        for _ in range(int(max(h, w) * .5)):
            t += (rng.random() - .5) * .9; p += math.cos(t); q += math.sin(t)
            if 0 <= p < w and 0 <= q < h and s[int(q), int(p), 3]: s[int(q), int(p)] = (4, 5, 8, SOLID)
    return s


# ---------------- house fronts
def _lights(rng): r = rng.random(); return ((252, 190, 90), (220, 130, 30)) if r < .28 else ((80, 150, 180), (30, 70, 100)) if r < .36 else ((10, 16, 30), (6, 10, 20))

def deco(rng):
    """Pale stone with tall ribs, from the thirties."""
    s = sheet(192, 248, (70, 66, 58)); lt, dk = (104, 98, 84), (38, 36, 34)
    for x in range(0, 192, 32):
        fill(s, x, 0, x + 6, 248, lt); fill(s, x + 6, 0, x + 8, 248, dk)
        for f in range(4):
            y = 10 + f * 62; a, b = _lights(rng); fill(s, x + 10, y, x + 30, y + 40, dk)
            for u in (11, 21): fill(s, x + u, y + 1, x + u + 8, y + 20, a); fill(s, x + u, y + 20, x + u + 8, y + 39, b); fill(s, x + u, y + 12, x + u + 8, y + 13, dk)
            fill(s, x + 9, y + 42, x + 31, y + 50, (48, 58, 56)); [fill(s, x + 11 + q * 5, y + 43, x + 13 + q * 5, y + 49, (96, 116, 100)) for q in range(4)]
    n = rng.random((62, 48)).repeat(4, 0).repeat(4, 1); c = s[..., :3]; m = (n < .15)[..., None] & (c.max(-1, keepdims=True) < 110); s[..., :3] = np.where(m, c * .72, c)
    return s

def office(rng):
    """Dark concrete with rows of office glass, a few floors still working."""
    s = sheet(192, 248, (34, 38, 46))
    for f in range(8):
        y = 6 + f * 31; busy = rng.random() < .3; fill(s, 0, y - 6, 192, y - 4, (62, 68, 78)); fill(s, 0, y + 20, 192, y + 21, (16, 18, 24))
        for x in range(2, 190, 16):
            on = busy and rng.random() < .8 or rng.random() < .07; a = (196, 220, 200) if on else (14, 24, 40); fill(s, x, y, x + 14, y + 19, a)
            if on: fill(s, x, y, x + 14, y + 3, (240, 250, 230)); fill(s, x + int(rng.integers(0, 9)), y + 12, x + int(rng.integers(9, 14)), y + 19, (70, 80, 80))
            else: [fill(s, x + q, y + 16 - q, x + q + 3, y + 17 - q, (28, 48, 70)) for q in range(2, 10)]
    return s

def tower(rng):
    """Dark red brick with round-topped windows."""
    s = sheet(192, 248, (58, 26, 28))
    for y in range(0, 248, 4):
        fill(s, 0, y, 192, y + 1, (32, 14, 16)); s[y:y + 4, (y // 4 % 2) * 4::8, :3] = (38, 17, 19)
    for f in range(4):
        y = 14 + f * 62; fill(s, 0, y - 12, 192, y - 8, (92, 84, 70))
        for x in range(8, 190, 38):
            a, b = _lights(rng); w = 22
            edge = [max(0, int(11 - math.sqrt(max(0, 121 - (11 - q) ** 2)))) if q < 11 else 0 for q in range(40)]
            for q, e in enumerate(edge): fill(s, x + e - 2, y + q - 2, x + w - e + 2, y + q - 1, (100, 92, 76))
            for q, e in enumerate(edge): fill(s, x + e, y + q, x + w - e, y + q + 1, a if q < 18 else b)
            fill(s, x + 10, y, x + 12, y + 40, (30, 18, 18)); fill(s, x, y + 18, x + w, y + 20, (30, 18, 18)); fill(s, x - 3, y + 40, x + w + 3, y + 44, (92, 84, 70))
    return s


def pictures(atlas):
    rng = np.random.default_rng(77)
    for i, (k, (make, _)) in enumerate(LOGOS.items()): atlas.add(k, make()); atlas.add(k + "_x", broken(make(), i))
    atlas.add("board1", cola()); atlas.add("board2", movie())
    for n, f in (("deco", deco), ("office", office), ("tower", tower)): atlas.add(n, f(rng))
