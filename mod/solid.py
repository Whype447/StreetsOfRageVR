"""Turns flat game sprites into shapes: rounded relief for fighters, turned (lathe) shapes
for round things, and cut-out blocks for square ones."""
import numpy as np

ROUND = {0x18, 0x19, 0x1B, 0x1C, 0x45}               # tyres, oil drum, traffic cone, warning lamp, table
BLOCK = {0x1D: 12, 0x41: 34, 0x54: 4, 0x42: 26, 0x4C: 5, 0x48: 5}               # road barrier, crate, roller shutter: thickness
ON_WALL = {0x54}                                    # belongs flat against the buildings
EFFECT = {0x05, 0x0E, 0x12, 0x14, 0x49, 0x96, 0x98}              # flashes, flames, slashes: flat pictures, flames shine by themselves
HIDDEN = {0x4A, 0x13}                                     # the game's flat shadow (we cast our own), a poster's loose corner


def compose(tiles, pieces):
    """Join sprite pieces into one picture of palette numbers. Returns it with its left, top."""
    x0 = min(p[0] for p in pieces); y0 = min(p[1] for p in pieces)
    x1 = max(p[0] + p[2] * 8 for p in pieces); y1 = max(p[1] + p[3] * 8 for p in pieces)
    im = np.zeros((min(128, y1 - y0), min(160, x1 - x0)), np.uint8)
    for x, y, w, h, a in reversed(pieces):
        t = tiles[((a & 0x7FF) + np.arange(w * h)) % 2048].reshape(w, h, 8, 8).transpose(1, 2, 0, 3).reshape(h * 8, w * 8)
        if a & 0x800: t = t[:, ::-1]
        if a & 0x1000: t = t[::-1]
        v = im[y - y0:y - y0 + h * 8, x - x0:x - x0 + w * 8]
        t = t[:v.shape[0], :v.shape[1]]
        np.copyto(v, t + ((a >> 13) & 3) * 16, where=t > 0)
    return im, x0, y0


def _inside(m, steps):
    """0..1: how far each point is from the edge of the shape, levelling off after `steps` pixels."""
    m = np.pad(m, 1); depth = m.astype(np.float32)
    for k in range(steps - 1):
        n = m.copy(); n[1:] &= m[:-1]; n[:-1] &= m[1:]; n[:, 1:] &= m[:, :-1]; n[:, :-1] &= m[:, 1:]
        if k % 2: n[1:, 1:] &= m[:-1, :-1]; n[:-1, :-1] &= m[1:, 1:]
        m = n; depth += m
    d = depth / steps
    return (np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * (depth > 0))[1:-1, 1:-1]


def relief(im, dark=None):
    """How far each pixel bulges towards you, 0-255. The whole body is rounded, and so is each
    arm, leg and muscle on its own, using the dark lines the artists drew between them."""
    m = im > 0
    d = _inside(m, 10)
    if dark is not None: d = d * .62 + _inside(m & ~dark[im], 5) * .38 * (d > 0)
    s = d.copy()                                     # soften the steps
    s[1:-1, 1:-1] = (d[1:-1, 1:-1] * 2 + d[:-2, 1:-1] + d[2:, 1:-1] + d[1:-1, :-2] + d[1:-1, 2:]) / 6
    return np.clip(np.where(m, np.maximum(s, .02), 0) * 255, 0, 255).astype(np.uint8)


def finer(im):
    """Twice the size, with stair-steps turned into clean diagonals (the Scale2x rule)."""
    p = np.pad(im, 1); up, down, left, right, c = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:], im
    out = np.empty((im.shape[0] * 2, im.shape[1] * 2), np.uint8)
    lu, ur, dl, rd, open_ = left == up, up == right, down == left, right == down, (left != right) & (up != down)
    out[::2, ::2] = np.where(lu & open_, left, c); out[::2, 1::2] = np.where(ur & open_, right, c)
    out[1::2, ::2] = np.where(dl & open_, left, c); out[1::2, 1::2] = np.where(rd & open_, right, c)
    return out


def sharper(im, light):
    """Four times the size. Clean diagonals like finer() twice over, but what the artists said with a single pixel
    stays: the white of an eye, a pupil, a tooth, a stud. Those are what a face is recognised by. Their
    chequered shading becomes a weave four times as fine. light: how bright each palette number is, 0-255."""
    H, W = im.shape; p = np.pad(im, 1); L = light[p].astype(np.int32); c = im; l = L[1:-1, 1:-1]
    near = [p[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))]; glow = [L[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))]
    inside = np.logical_and.reduce([n > 0 for n in near]) & (c > 0); same4 = sum((n == c).astype(int) for n in near[:4]); same8 = sum((n == c).astype(int) for n in near[4:])
    hi, lo = np.maximum.reduce(glow), np.minimum.reduce(glow)
    dot = inside & (same4 == 0) & (same8 <= 1) & ((l > hi + 34) | (l < lo - 34))                              # brighter or darker than all round it
    pair = inside & (same4 == 1) & (same8 == 0) & ((l > np.sort(glow, 0)[-2] + 60) | (l < np.sort(glow, 0)[1] - 60))         # two of them side by side
    a = finer(im); keep = np.repeat(np.repeat(dot | pair, 2, 0), 2, 1); big = np.repeat(np.repeat(im, 2, 0), 2, 1); a = np.where(keep, big, a); b = finer(a)
    # chequered shading
    other = near[0]; mesh = inside & (same4 == 0) & (sum((n == other).astype(int) for n in near[1:4]) == 3) & (same8 >= 2)
    grown = np.pad(mesh, 1); touch = mesh | (sum(grown[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx].astype(int) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))) >= 2) & (c > 0)
    if mesh.any():
        mate = np.where(mesh, other, 0)
        for n, (dy, dx) in zip(near[:4], ((-1, 0), (1, 0), (0, -1), (0, 1))): mate = np.where((mate == 0) & touch & grown[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx], n, mate)
        y, x = np.mgrid[0:H * 4, 0:W * 4]; T, M, C = (np.repeat(np.repeat(q, 4, 0), 4, 1) for q in (touch & (mate > 0), mate, im)); b = np.where(T, np.where((x + y) % 2 == 0, np.minimum(M, C), np.maximum(M, C)), b)
    return b


def _soften(a, times):
    """Blur a little, on a grid with room around the edge."""
    for _ in range(times):
        for ax in (0, 1): a = (np.roll(a, 1, ax) + 2 * a + np.roll(a, -1, ax)) / 4
    return a


def skin(im, dark, H, W):
    """What the smooth fighters are made of, as H x W x 4 bytes: colour number, bulges for the shading, height of the skin, and the outline."""
    h, w = im.shape; out = np.zeros((H, W, 4), np.uint8); full = np.zeros((H, W), np.uint8); full[:h, :w] = im
    r = np.zeros((H, W), np.float32); r[:h, :w] = relief(im, dark)
    m = full > 0; fold = np.zeros((H, W), np.float32)
    fold[:h, :w] = _inside(im > 0, 4) * .35 + _inside((im > 0) & ~dark[im], 3) * .65        # each limb, fold and muscle by itself
    out[..., 0] = full; out[..., 1] = _soften(fold, 1) * 255
    out[..., 2] = np.clip((_soften(r, 4) / 255 - .20) / .72, 0, 1) * 255; out[..., 3] = m * 255; return out


def lathe(im, mid, parts=14):
    """Spin the outline around its middle. Rows: offset x, up, z, picture x, y, normal x, y, z."""
    H, W = im.shape; m = im > 0
    has = m.any(1); left = m.argmax(1); right = W - m[:, ::-1].argmax(1)
    r = np.where(has, np.maximum(right - mid, mid - left), 0).astype(float)
    ys = np.arange(0, H + 1, 2); rr = np.array([r[min(H - 1, y)] if y < H else 0 for y in ys])
    a = np.linspace(0, 2 * np.pi, parts + 1); out = []
    for y0, y1, r0, r1 in zip(ys, ys[1:], rr, rr[1:]):
        if max(r0, r1) < 1: continue
        r1 = r1 if y1 < H else r0
        for a0, a1 in zip(a, a[1:]):
            for y, q, t in ((y0, r0, a0), (y0, r0, a1), (y1, r1, a1), (y1, r1, a0)):
                s, c = np.sin(t), np.cos(t)
                out.append((s * q, H - y, c * q, np.clip(mid + s * (q - .6), 0, W - .01), min(y, H - .01), s, .1, c))
    return np.array(out, np.float32).reshape(-1, 8)


def block(im, mid, thick):
    """Cut the outline out of a slab: front, back and all the edges."""
    H, W = im.shape; m = np.pad(im > 0, 1); z = thick / 2; out = []
    for s in (z, -z):
        out += [(-mid, H, s, 0, 0, 0, 0, np.sign(s)), (W - mid, H, s, W, 0, 0, 0, np.sign(s)),
                (W - mid, 0, s, W, H, 0, 0, np.sign(s)), (-mid, 0, s, 0, H, 0, 0, np.sign(s))]
    core = m[1:-1, 1:-1]
    def runs(line):
        e = np.flatnonzero(np.diff(np.concatenate(([0], line.astype(np.int8), [0]))))
        return zip(e[::2], e[1::2])
    for x in range(W):                               # left and right edges, in runs
        for side, edge in ((-1, core[:, x] & ~m[1:-1, x]), (1, core[:, x] & ~m[1:-1, x + 2])):
            if not edge.any(): continue
            px, u = x + (side > 0) - mid, x + .5
            for y0, y1 in runs(edge):
                for y, q in ((y0, z), (y0, -z), (y1, -z), (y1, z)): out.append((px, H - y, q, u, min(y, H - .01), side, 0, 0))
    for y in range(H):
        for side, edge in ((1, core[y] & ~m[y, 1:-1]), (-1, core[y] & ~m[y + 2, 1:-1])):
            if not edge.any(): continue
            py, v = H - y - (side < 0), y + .5
            for x0, x1 in runs(edge):
                for x, q in ((x0, z), (x0, -z), (x1, -z), (x1, z)): out.append((x - mid, py, q, min(x, W - .01), v, 0, side, 0))
    return np.array(out, np.float32).reshape(-1, 8)
