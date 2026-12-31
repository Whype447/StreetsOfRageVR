"""The original's intro, title and menu screens, taken apart into the layers the video chip put together
(far picture, near picture, moving figures), so they can stand a little apart in 3D."""
import numpy as np

STEPS = 1.0, .90, .80                                        # the usual three layers, nearer and nearer


def _plane(g, base, wide, tall, xs, ys, lines, width):
    """One scrolling layer as colour numbers and priority, line by line."""
    v = g.vram; t = v[(base + np.arange(wide * tall * 2)) & 0xFFFF].reshape(-1, 2).astype(np.uint16) @ np.array((256, 1), np.uint16)
    x = (np.arange(width)[None] - xs[:, None]) % (wide * 8); y = (np.arange(lines)[:, None] + ys) % (tall * 8)
    n = t[(y >> 3) * wide + (x >> 3)]; px, py = x & 7, y & 7
    px = np.where(n & 0x800, 7 - px, px); py = np.where(n & 0x1000, 7 - py, py)
    b = v[((n & 0x7FF).astype(int) * 32 + py * 4 + (px >> 1)) & 0xFFFF]; c = np.where(px & 1, b & 15, b >> 4)
    return np.where(c > 0, c + (n >> 13 & 3) * 16, 0).astype(np.uint8), (n >> 15).astype(bool)


def _figures(g, lines, width, pick=lambda a: True):
    out, high = np.zeros((lines, width), np.uint8), np.zeros((lines, width), bool)
    tiles = np.stack((g.vram >> 4, g.vram & 15), 1).reshape(2048, 8, 8)
    for x, y, w, h, a in reversed(g.pieces):
        if not pick(a): continue
        t = tiles[((a & 0x7FF) + np.arange(w * h)) % 2048].reshape(w, h, 8, 8).transpose(1, 2, 0, 3).reshape(h * 8, w * 8)
        if a & 0x800: t = t[:, ::-1]
        if a & 0x1000: t = t[::-1]
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(width, x + w * 8), min(lines, y + h * 8)
        if x1 <= x0 or y1 <= y0: continue
        t = t[y0 - y:y1 - y, x0 - x:x1 - x]; on = t > 0
        out[y0:y1, x0:x1][on] = (t + (a >> 13 & 3) * 16)[on]; high[y0:y1, x0:x1][on] = bool(a & 0x8000)
    return out, high


def _heroes(g, pic, near, back, off):
    """The title picture: Adam and Blaze are figures behind Axel, who is part of the near layer. Each gets
    a sheet of their own, whole, so nobody has a piece missing when you look from the side.
    Returns (picture, how near, grown by, round which point) from far to near, or None."""
    lines, width = near.shape; duo = lambda a: a & 0xC000 == 0x4000
    if g.playing or sum(duo(p[4]) for p in g.pieces) < 20: return None
    axel, grown = np.zeros(near.shape, bool), 0; axel[200:] = near[200:] > 0
    while axel.sum() != grown:                               # everything joined to his legs
        grown = axel.sum()
        for _ in range(8):
            e = axel.copy(); e[1:] |= axel[:-1]; e[:-1] |= axel[1:]; e[:, 1:] |= axel[:, :-1]; e[:, :-1] |= axel[:, 1:]; axel = e & (near > 0)
    if grown < 4000: return None
    pair, _ = _figures(g, lines, width, duo); words, _ = _figures(g, lines, width, lambda a: not duo(a))
    for _ in range(14):                                      # carry their colours on a little way behind him
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            n = np.roll(pair, (dy, dx), (0, 1)); pair = np.where((pair == 0) & axel, n, pair)
    def sheet(c, on): im = np.zeros((lines, width, 4), np.uint8); im[..., :3] = g.pal[c]; im[..., 3] = on * 255; return im
    y, x = np.nonzero(axel); far = sheet(back, back > 0); far[back == 0, :3] = g.pal[g.reg[7] & 63]; far[..., 3] = 255
    odd = off & (back == 0) & (near == 0) & (pair == 0) & (words == 0); far[odd, :3] = pic[odd]
    if g.ours.stop: far[g.ours] = pic[g.ours]
    logo = np.where(axel, 0, near); top = np.where(words > 0, words, logo)
    return [(far, 1.0, 1, 0, 0), (sheet(pair, pair > 0), .94, 1, 0, 0), (sheet(near, axel), .85, 1.09, (x.min() + x.max() + 1) / 2 / width, 1.0), (sheet(top, top > 0), .80, 1, 0, 0)]


# The ending's four pictures are one flat drawing each. Where each thing in them stands is told here by
# outlines (in dots of the 144 x 96 picture), so the original drawing itself can stand apart in depth.
ENDING, AT = 0x26, (slice(56, 152), slice(88, 232))
HALL = [(.96, [(16, 17, 28, 17, 28, 45, 27, 59, 17, 59), (117, 35, 130, 35, 130, 64, 127, 82, 119, 80), (16, 0, 26, 0, 24, 12, 17, 12), (131, 16, 141, 16, 141, 32, 132, 32)]),
        (.93, [(53, 50, 72, 50, 72, 61, 66, 76, 54, 72)]), (.89, [(33, 57, 38, 57, 39, 64, 38, 72, 31, 72, 31, 66)]),
        (.84, [(31, 88, 50, 74, 57, 74, 57, 79, 47, 88, 44, 95, 33, 93)]),
        (.79, [(18, 66, 22, 66, 24, 78, 23, 91, 17, 91, 17, 78), (74, 66, 78, 66, 79, 78, 79, 92, 74, 92, 73, 78)])]
POLICE = [(.95, [(62, 34, 72, 34, 75, 37, 83, 37, 88, 40, 84, 31, 85, 28, 89, 29, 92, 35, 97, 38, 99, 50, 96, 64, 65, 64, 62, 60)]),
          (.91, [(7, 0, 28, 0, 28, 64, 144, 64, 144, 96, 0, 96, 0, 64, 7, 64), (118, 0, 139, 0, 139, 64, 118, 64)]),
          (.82, [(7, 50, 8, 42, 14, 27, 17, 21, 21, 21, 25, 28, 24, 32, 18, 41, 17, 52, 21, 52, 20, 47, 25, 42, 31, 41, 37, 45, 37, 60, 34, 66, 41, 65, 49, 66, 50, 81, 16, 92, 13, 80, 10, 63)]),
          (.75, [(2, 96, 20, 90, 40, 82, 46, 80, 46, 66, 48, 63, 52, 60, 63, 60, 69, 67, 69, 78, 83, 78, 83, 76, 88, 71, 94, 70, 104, 70, 112, 75, 114, 79, 135, 84, 144, 88, 144, 96)])]
FRIENDS = [(.88, [(0, 0, 144, 0, 144, 96, 0, 96)]), (.79, [(0, 0, 57, 0, 57, 42, 62, 43, 76, 43, 76, 58, 73, 66, 75, 86, 62, 91, 46, 91, 46, 96, 0, 96)])]
BRIDGE = [(.96, [(0, 0, 144, 0, 144, 72, 0, 72)]), (.86, [(34, 24, 50, 24, 50, 72, 34, 72), (57, 45, 73, 45, 73, 72, 57, 72), (91, 35, 107, 35, 107, 56, 91, 66)]),
          (.80, [(0, 34, 35, 70, 35, 72, 0, 72), (144, 13, 144, 72, 86, 72, 88, 70, 110, 47)]), (.74, [(0, 72, 144, 72, 144, 96, 0, 96)])]
CUTS = {(0x237, 0x23C): HALL, (0x393, 0x3A6): POLICE, (0x2F6, 0x2FB): FRIENDS, (0x162, 0x167): BRIDGE}
_drawn = {}


def _outline(flat):
    """The dots inside an outline."""
    if flat not in _drawn:
        q = np.array(flat, float).reshape(-1, 2); y, x = np.mgrid[:96, :144] + .5; on = np.zeros((96, 144), bool)
        for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
            if y0 != y1: on ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        _drawn[flat] = on
    return _drawn[flat]


def _grow(on):
    e = on.copy(); e[1:] |= on[:-1]; e[:-1] |= on[1:]; e[:, 1:] |= on[:, :-1]; e[:, :-1] |= on[:, 1:]
    return e


def _behind(im, has, room, far):
    """Carry a sheet's colours on a little way behind whatever stands nearer, from both sides along each line,
    so there is no hole and no double when you lean over. The dot right at the edge is left out: it is often
    the outline of what stands in front."""
    x = np.arange(has.shape[1])[None]; sure = has.copy()
    for d in ((-2, -1, 1, 2) if far > 20 else (-1, 1)): sure &= np.roll(has, d, 1)
    left = np.maximum.accumulate(np.where(sure, x, -999), 1); right = np.minimum.accumulate(np.where(sure, x, 9999)[:, ::-1], 1)[:, ::-1]
    use = np.where(x - left <= right - x, left, right); at = room & ~has & (np.abs(x - use) <= far)
    y, q = np.nonzero(at); im[y, q, :3] = im[y, use[y, q], :3]; has |= at


def _ending(g, pic, a, b, s):
    """One of the ending's pictures as sheets from far to near, or None when there is none on the screen."""
    if g.mode != ENDING or pic.shape[1] != 320: return None
    base = (g.reg[2] & 0x38) << 10; row = [base + (13 * 64 + c) * 2 for c in (11, 16)]
    cut = CUTS.get(tuple((int(g.vram[k]) << 8 | int(g.vram[k + 1])) & 0x7FF for k in row))
    if cut is None: return None
    c = a[AT]; who = np.zeros((96, 144), int)
    for k, (_, outlines) in enumerate(cut, 1):
        on = np.zeros((96, 144), bool)
        for o in outlines: on |= _outline(o)
        if cut is FRIENDS:                                   # the wall behind them: its two colours, from the edges inward
            wall = np.isin(c, (20, 30)); out = np.zeros_like(on); out[0] = out[-1] = out[:, 0] = out[:, -1] = True; out &= wall; was = 0
            while out.sum() != was:
                was = out.sum()
                for _ in range(8): out = _grow(out) & wall
            on &= ~out
        elif cut is BRIDGE and k == 1: on &= c > 0           # the skyline, in front of a sky that moves
        elif cut is BRIDGE and k == 2:                       # the three of them against the light
            body = c == 31; line = body.copy(); line[1:-1] &= ~(body[:-2] | body[2:]); body &= ~line
            on &= _grow(body) & np.isin(c, (25, 26, 27, 28, 29, 31))
        elif cut is BRIDGE: on &= c > 0
        who[on] = k
    whole = np.zeros(pic.shape[:2], int); whole[AT] = who; words = np.ones(whole.shape, bool); words[AT] = False
    near = [1.0] + [1 - (1 - n) * 1.3 for n, _ in cut] + [.66]; stack = []
    whole[words & (pic.max(-1) > 0)] = len(near) - 1
    for k, n in enumerate(near):
        on = whole == k; im = np.zeros((*whole.shape, 4), np.uint8); im[..., :3] = pic; has = on.copy()
        if k == 0 and cut is not BRIDGE: has &= ~words
        if on[AT].any(): _behind(im, has, whole > k, 70 if k == 0 else 10)
        im[..., 3] = 255 if k == 0 else has * 255
        if k == 0 or on.any(): stack.append((im, n, 1, 0, 0))
    return stack


class Snap:
    """What the video chip held at one moment, so it can be taken apart while the game runs on."""
    def __init__(self, g):
        self.vram, self.pal, self.reg, self.scroll, self.pieces, self.pic = g.vram, g.pal, g.reg, g.raw[g.VSRAM:g.VSRAM + 80].copy(), g._pieces(), g.picture()
        self.mode, self.playing = g.mode, g.playing       # the title has two modes: 6 after the story, 10 when Start skipped it
        self.ours = slice(103, 113) if g.mode == 0x12 else slice(0, 0)      # the CONTINUE line we write ourselves


def layers(g, pic):
    """Pictures with see-through parts (height, width, 4), from far to near, each with how near it stands,
    how much it is grown and round which point; or None when the screen can't be taken apart, for example
    in the middle of a fade."""
    lines, width = pic.shape[:2]; r = g.reg
    if width not in (256, 320) or lines < 200 or not r[1] & 0x40: return None
    wide, tall = (32, 64, 64, 128)[r[16] & 3], (32, 64, 64, 128)[r[16] >> 4 & 3]
    hs = g.vram[(((r[13] & 0x3F) << 10) + np.arange(1024)) & 0xFFFF].reshape(-1, 4).astype(int)
    way = {0: np.zeros(lines, int), 2: np.arange(lines) & ~7, 3: np.arange(lines)}.get(r[11] & 3, np.arange(lines) & 7)
    ha, hb = ((hs[way, k] << 8 | hs[way, k + 1]) & 0x3FF for k in (0, 2))
    vs = g.scroll.view("<u2").astype(int) & 0x7FF
    cols = (np.arange(width) >> 4) if r[11] & 4 else np.zeros(width, int)
    a, pa = _plane(g, (r[2] & 0x38) << 10, wide, tall, ha, vs[cols * 2][None], lines, width)
    b, pb = _plane(g, (r[4] & 7) << 13, wide, tall, hb, vs[cols * 2 + 1][None], lines, width)
    s, ps = _figures(g, lines, width)
    if r[17] & 31 or r[18] & 31:                             # the fixed strip covers part of layer A
        c, pc = _plane(g, (r[3] & (0x3C if width == 320 else 0x3E)) << 10, 64 if width == 320 else 32, 32, np.zeros(lines, int), np.zeros((1, width), int), lines, width)
        x, y = np.arange(width)[None] >> 4, np.arange(lines)[:, None] >> 3
        inside = (x >= (r[17] & 31) if r[17] & 0x80 else x < (r[17] & 31)) | (y >= (r[18] & 31) if r[18] & 0x80 else y < (r[18] & 31))
        a, pa = np.where(inside, c, a), np.where(inside, pc, pa)
    stack = _ending(g, pic, a, b, s)
    if stack: return stack
    top, who = np.zeros((lines, width), np.uint8), np.zeros((lines, width), np.uint8)
    for want in (False, True):
        for k, (c, p) in enumerate(((b, pb), (a, pa), (s, ps))):
            on = (c > 0) & (p == want); top[on] = c[on]; who[on] = k
    back = g.pal[r[7] & 63]; made = np.where(top[..., None] > 0, g.pal[top], back)
    off = np.abs(made.astype(int) - pic).max(-1) > 44
    if off.mean() > .06: return None
    title = _heroes(g, pic, a, b, off)
    if title: return title
    who[off] = 0; who[g.ours] = 0                                             # anything that doesn't match (our own CONTINUE line) stays on the far picture
    out = []
    for k, c in enumerate((b, a, s)):
        im = np.zeros((lines, width, 4), np.uint8)
        if k == 0: im[..., :3] = np.where((c > 0)[..., None], g.pal[c], back); im[..., 3] = 255
        else: im[..., :3] = g.pal[c]; im[..., 3] = (c > 0) * 255
        seen = who == k; im[seen, :3] = pic[seen]             # what shows is always the original's own picture
        if k: im[(who < k) | ~seen & (c > 0) & off, 3] = 0     # what a nearer thing in the original covers stays covered
        out.append((im, STEPS[k], 1, 0, 0))
    return out
