"""Faces only a dozen pixels wide in the original, which go wrong when they are made finer like the rest.
The heroes keep the original's own faces, made finer with more care. The whip woman's head is drawn by
code, in her own palette numbers, so it follows whatever colours the game gives her."""
import numpy as np

WHIP = 0x26
WHITE, DARK, BROWN, TAN, SKIN, HAIR, GREY, SHADE, BLACK = 1, 2, 3, 4, 5, 11, 12, 13, 15


def blob(a, pts, col):
    """Fill a polygon."""
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]] + .5; inside = np.zeros(a.shape, bool); p = list(pts)
    for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
        if y0 == y1: continue
        inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    a[inside] = col

def stroke(a, pts, col, r=.8):
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]] + .5
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
        a[np.hypot(x - x0 - t * dx, y - y0 - t * dy) < r] = col


_blob, _stroke = blob, stroke


def head():
    """88 x 80, facing left; the tip of the cap's peak is at (4, 30)."""
    a = np.zeros((80, 88), np.uint8); K = .80
    def blob(a, pts, col): _blob(a, [(4 + (x - 4) * K, 30 + (y - 30) * K) for x, y in pts], col)
    def stroke(a, pts, col, r=.8): _stroke(a, [(4 + (x - 4) * K, 30 + (y - 30) * K) for x, y in pts], col, max(.52, r * K))
    # long hair, falling behind her shoulder
    blob(a, ((34, 26), (50, 24), (59, 29), (63, 38), (64, 50), (68, 60), (66, 70), (59, 76), (60, 69), (55, 72), (54, 64), (49, 66), (47, 58), (41, 56), (34, 48)), HAIR)
    for p in (((44, 29), (55, 34), (58, 46), (60, 58), (63, 68)), ((40, 33), (49, 40), (52, 52), (56, 63)), ((38, 40), (44, 47), (48, 57))): stroke(a, p, SKIN, 1.1)
    for p in (((48, 28), (59, 36), (60, 48), (64, 60)), ((41, 30), (52, 37), (55, 50), (58, 62)), ((37, 37), (46, 44), (50, 56))): stroke(a, p, TAN, .7)
    stroke(a, ((44, 27), (53, 29.6), (58, 35)), WHITE, .7)
    # neck, then the face: forehead, small nose, lips, chin, jaw
    blob(a, ((22, 52), (34, 48), (37, 64), (21, 64)), SKIN); blob(a, ((23, 56), (33, 51), (34, 56), (25, 60)), TAN)
    blob(a, ((13, 32), (12.5, 37), (11, 40), (8.6, 43.5), (11.6, 45.4), (11, 47), (9.8, 48.4), (11.4, 49.7), (10.4, 51.2), (12.2, 53), (12.8, 56), (16, 58), (22, 57), (30, 52), (34.5, 46), (36, 36), (33, 31)), SKIN)
    blob(a, ((21, 47), (31, 43), (32, 47), (25, 52.5), (19, 53)), TAN); blob(a, ((26, 50), (33, 46), (30, 52), (23, 56)), TAN)          # cheek and jaw
    stroke(a, ((14, 35.6), (18, 34), (23, 34.6)), BROWN, .8)                                                                     # brow
    blob(a, ((13.6, 39.6), (17, 37.4), (21.6, 38.6), (18.5, 41.4), (15, 41.4)), WHITE); blob(a, ((14.6, 38.2), (17.6, 37.6), (17.8, 41.4), (15, 41.4)), DARK)
    stroke(a, ((12.4, 39.4), (16, 37), (20, 37.2), (24, 39.4)), DARK, .9); stroke(a, ((15, 42), (19, 41.8)), BROWN, .5)              # lashes
    stroke(a, ((10.6, 44.6), (13, 44.4)), TAN, .6)
    blob(a, ((9.4, 48.6), (12, 47), (15.6, 48.9), (13.4, 51.6), (10.2, 51.4)), BROWN); stroke(a, ((10, 49.6), (15, 49.2)), DARK, .45)
    blob(a, ((30, 38), (34, 37), (35, 43), (31, 45)), TAN); blob(a, ((31.4, 45), (33.4, 45), (33.6, 48), (31.4, 48)), WHITE)              # ear and earring
    stroke(a, ((35, 30), (31.5, 35), (31, 41)), HAIR, 1.5); stroke(a, ((37, 33), (34.5, 40), (36.5, 47)), HAIR, 1.8)
    # cap
    blob(a, ((12, 25), (8.5, 12), (12, 7), (20, 6), (34, 10), (50, 18), (56, 23), (52, 26), (36, 28)), BLACK)
    blob(a, ((13, 12), (21, 9), (34, 13), (47, 19), (36, 18), (22, 14)), DARK); stroke(a, ((13, 10), (22, 8), (35, 12)), SHADE, .7)
    blob(a, ((12, 24), (24, 21), (40, 25), (37, 30), (24, 27), (13, 30)), DARK); stroke(a, ((13, 24.6), (24, 22), (39, 26)), SHADE, .6)
    blob(a, ((2, 31), (12, 26), (25, 27), (30, 31), (20, 33), (8, 34)), BLACK); stroke(a, ((6, 30), (14, 27.4), (24, 28.4)), SHADE, .7)
    blob(a, ((13, 13), (17, 11.6), (20, 15), (17, 19.4), (13, 17)), HAIR); blob(a, ((14.6, 14), (17, 13.4), (18, 15.4), (16, 17.2)), WHITE)
    return a

HEAD = head()


# ---- the three heroes: their own faces from the original, only finer. Nothing is redrawn, so every frame of a move keeps the same face.
COLOURS = np.array(((0, 0, 0), (252, 252, 252), (36, 36, 36), (252, 180, 108), (216, 108, 36), (108, 36, 0), (216, 36, 0), (144, 0, 0), (216, 216, 216), (144, 180, 252), (108, 108, 252), (36, 36, 216), (144, 144, 144),
                    (72, 72, 72), (252, 252, 36), (252, 108, 0)), np.float32)              # fixed, so a fade to black can't confuse it
SKIN_, FACE_W, FACE_H = (3, 4, 5), 15, 15
# what a head looks like, as boxes of colour: which colours, rows, columns, how much they count for
HEADS = (
    (((14,), 0, 6, -6, 6, 2.6), ((9, 10, 11, 15), 1, 6, -5, 6, 1.0), (SKIN_, 6, 14, -4, 5, 1.0), ((14, 9, 10, 11, 12, 13), 8, 14, -4, 5, -1.2), (SKIN_, -4, 0, -5, 5, -.6)),                       # Axel
    (((2, 13), 0, 4, -5, 5, 2.6), (SKIN_, 4, 12, -4, 5, 1.0), ((2,), 6, 11, -3, 4, -1.6), ((14, 15, 12, 1), 0, 11, -5, 5, -1.5), (SKIN_, -3, 0, -5, 5, -1.2), ((14, 15), 12, 18, -7, 7, .8), (SKIN_, 0, 3, -4, 4, -1.5)),      # Adam
    (((2, 5), 0, 4, -6, 6, 1.6), ((2, 5), 2, 14, -11, -4, .35), ((2, 5), 2, 14, 5, 12, .35), ((6,), 4, 6, -4, 5, 1.6), ((3, 4, 1), 6, 13, -3, 4, 1.6), ((6, 7, 15), 7, 12, -3, 4, -1.6), ((3, 4, 1), 0, 4, -5, 5, -1.4), ((6, 7, 15), 0, 4, -5, 5, -1.2), ((6, 7, 15), 13, 18, -6, 6, .5)))   # Blaze


def who(n):
    """0 Axel, 1 Adam, 2 Blaze, told by their clothes."""
    c = np.bincount(n.ravel(), minlength=16); return int(np.argmax((c[9] + c[10] + c[11], c[14] + c[15] + c[12] + c[13], 1.5 * (c[6] + c[7]))))


def heads(n, hero, most=4):
    """The likeliest places for the head, best first: top row, middle column."""
    M = 20; h, w = n.shape; q = np.pad(n, M); S = -.35 * np.arange(-4, h - 6)[:, None] * np.ones((1, w)); sums = {}
    for cls, y0, y1, x0, x1, k in HEADS[hero]:
        if cls not in sums: sums[cls] = np.pad(np.isin(q, cls).astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        c = sums[cls]; y = np.arange(M - 4, M + h - 6)[:, None]; x = np.arange(M, M + w)[None]; S = S + k * (c[y + y1, x + x1] - c[y + y0, x + x1] - c[y + y1, x + x0] + c[y + y0, x + x0])
    out = []
    for _ in range(most):
        y, x = np.unravel_index(S.argmax(), S.shape)
        if out and S[y, x] < 45: break
        out.append((int(y) - 4, int(x))); S[max(0, y - 9):y + 10, max(0, x - 9):x + 10] = -1e9
    return out


def _spread(P, sig, k=4):
    """Each pixel's say over the finer pixels round it. P: H x W x C, with two spare rows and columns on every side."""
    W = [(lambda q: q / q.sum())(np.exp(-(np.arange(-2, 3) - (i + .5) / k + .5) ** 2 / (2 * sig * sig))) for i in range(k)]; H0, W0, C = P.shape; H0 -= 4; W0 -= 4
    A = np.zeros((H0 * k, W0 + 4, C), np.float32); B = np.zeros((H0 * k, W0 * k, C), np.float32)
    for i in range(k): A[i::k] = sum(W[i][j] * P[j:j + H0] for j in range(5))
    for i in range(k): B[:, i::k] = sum(W[i][j] * A[:, j:j + W0] for j in range(5))
    return B


def true(n):
    """Four times the size: the original's colours run into each other, and each finer pixel takes the nearest colour that is
    really there. Eyes, brows, a shout: whatever the artists said with one or two pixels stays where they put it."""
    n = np.pad(n, 2); ids = np.unique(n); P = (n[..., None] == ids).astype(np.float32); S = _spread(P, .42); col = COLOURS[ids]; full = 1 - S[..., ids == 0].sum(-1)
    d = np.sqrt((((S @ col) / np.maximum(full, .01)[..., None])[..., None, :] - col) ** 2 @ np.array(((.3,), (.59,), (.11,)), np.float32)[:, 0]) - 42 * S
    d[_spread(P, .8) <= .02] = 1e9; d[..., ids == 0] = 1e9; return np.where(full > .5, ids[d.argmin(-1)], 0).astype(np.uint8)


def hero(im, fine):
    n = np.where(im > 0, im & 15, 0).astype(np.uint8); base = int(im.max()) & 0xF0; H, W = im.shape
    for y, x in heads(n, who(n)):
        y0, y1, x0, x1 = max(0, y - 1), min(H, y + FACE_H), max(0, x - FACE_W // 2 - 1), min(W, x + FACE_W // 2 + 2)
        if y1 - y0 < 4 or x1 - x0 < 4: continue
        a, b, c, d = max(0, y0 - 2), min(H, y1 + 2), max(0, x0 - 2), min(W, x1 + 2); t = true(n[a:b, c:d])[(y0 - a) * 4:(y1 - a) * 4, (x0 - c) * 4:(x1 - c) * 4]
        fine[y0 * 4:y1 * 4, x0 * 4:x1 * 4] = np.where(t > 0, t | base, 0)
    return fine


def improve(kind, im, fine):
    """im: the original picture; fine: the same four times larger, changed in place."""
    if kind in (1, 0x58, 0x5A, 0x5B): return hero(im, fine)       # the twins wear Blaze's face in other colours
    if kind != WHIP or im.shape[0] < 52: return fine
    for flip in (False, True):
        a = im[:, ::-1] if flip else im; n = a & 15; n = np.where(a > 0, n, 0)
        for y in range(2, 18):
            row = n[y]
            for x in np.flatnonzero((row[:-4] == BROWN) & (row[1:-3] == BROWN) & (row[2:-2] == BROWN) & (row[3:-1] == DARK)):
                if (n[max(0, y - 6):y, x + 3:x + 12] >= 14).sum() < 8 or x < 1: continue       # her black cap must sit above it
                f = fine[:, ::-1] if flip else fine; base = a[y, x] & 0xF0
                top, left = y * 4 - 30, x * 4 - 4; f[:top + 54, left:left + 80] = 0; f[max(0, y * 4 - 4):y * 4 + 8, max(0, left - 14):left] = 0; f[top + 54:top + 58, left:left + 30] = 0
                y0, x0 = max(0, -top), max(0, -left); part = HEAD[y0:min(80, f.shape[0] - top), x0:min(88, f.shape[1] - left)]
                v = f[top + y0:top + y0 + part.shape[0], left + x0:left + x0 + part.shape[1]]; np.copyto(v, part | base, where=part > 0)
                return fine
    return fine
