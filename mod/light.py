"""Ray-traced lighting, worked out ahead of time. Every neon sign, window and lamp sends
light through a 3D grid of points covering the level; rays that hit a building are blocked,
and lit walls and ground pass light on again (one bounce). The result is kept in a small file."""
import hashlib, math, os
import numpy as np

VERSION = 6
STEP = np.array((24.0, 22.0, 24.0))          # grid spacing: along, up, towards you


def grid(level, line_at, ZS):
    wall, front = level["wall"], level["front"]
    lo = np.array((wall[0][0] - 24, 0, min(p[1] for p in wall) * ZS - 72), float)
    hi = np.array((wall[-1][0] + 24, 330, level.get("lit_to", max(p[1] for p in front) * ZS + 60)), float)
    n = np.ceil((hi - lo) / STEP).astype(int) + 1
    return lo, n


def bake(level, lamps, line_at, ZS, say=print):
    """lamps: rows of x, y, z, nx, ny, nz, r, g, b, power."""
    rng = np.random.default_rng(1)
    lo, n = grid(level, line_at, ZS)
    span = np.arange(int(lo[0]) - 400, int(lo[0] + n[0] * STEP[0]) + 400)
    face = np.array([line_at(level["wall"], x, True) for x in span], np.float32) * ZS
    near = np.array([line_at(level["front"], x) for x in span], np.float32) * ZS
    roof = np.full(len(span), 134.0, np.float32)
    for r in level.get("roofs", ()): roof[max(0, r[0] - span[0]):r[1] - span[0]] = r[2]
    far = np.zeros(len(span), bool)
    for a, b, *_ in level["far_side"]: far[max(0, a - span[0]):b - span[0]] = True
    at = lambda x: np.clip((x - span[0]).astype(np.int32), 0, len(span) - 1)

    def clear(a, b):
        """Fraction of the way light gets from points a to points b (0 blocked, 1 open)."""
        ok = np.ones(np.broadcast_shapes(a.shape, b.shape)[:-1], bool)
        for t in (.12, .26, .4, .54, .68, .82, .93):
            p = a + (b - a) * np.float32(t); i = at(p[..., 0])
            ok &= ~((p[..., 2] < face[i] - 5) & (p[..., 1] < roof[i])) & ~(far[i] & (p[..., 2] > near[i] + 5) & (p[..., 1] < 400))
        return ok

    ix = np.stack(np.meshgrid(*(np.arange(k) for k in n), indexing="ij"), -1).reshape(-1, 3)
    P = (lo + ix * STEP).astype(np.float32)
    i = at(P[:, 0])                                  # points inside a wall borrow the light just outside it
    P[:, 2] = np.maximum(P[:, 2], face[i] + 7)
    P[:, 2] = np.where(far[i], np.minimum(P[:, 2], near[i] - 7), P[:, 2]); P[:, 1] = np.maximum(P[:, 1], 4)

    def gather(points, src, normals=None, soft=500.0):
        """Light arriving at points from src; also its main direction."""
        total, way = np.zeros((len(points), 3), np.float32), np.zeros((len(points), 3), np.float32)
        S = src.astype(np.float32)
        for k in range(0, len(points), 4000):
            p = points[k:k + 4000, None]
            for m in range(0, len(S), 60):
                s = S[m:m + 60]; d = s[None, :, :3] - p; r2 = (d * d).sum(-1); w = d / np.sqrt(r2 + 1)[..., None]
                out = np.clip(-(w * s[None, :, 3:6]).sum(-1), 0, 1); flat = np.abs(s[:, 3:6]).sum(-1) < .1
                out = np.where(flat[None], 1, out * .85 + .15 * (out > 0))
                e = s[:, 9] * out / (r2 + soft)
                if normals is not None: e = e * np.clip((w * normals[k:k + 4000, None]).sum(-1), 0, 1)
                e = np.where(e > 2e-4, e, 0)
                hit = e > 0
                if hit.any():
                    a = np.broadcast_to(p, d.shape)[hit]; b = np.broadcast_to(s[None, :, :3], d.shape)[hit]
                    e[hit] *= clear(a, b)
                total[k:k + 4000] += e @ s[:, 6:9]; way[k:k + 4000] += (e[..., None] * w).sum(1)
        return total, way

    lamps = np.array(lamps, np.float32)
    direct, way = gather(P, lamps)
    # one bounce: patches of ground and wall light each other up
    patches, normals, tint = [], [], []
    size = 56.0
    for x in np.arange(lo[0] + 20, lo[0] + n[0] * STEP[0], size):
        j = at(np.array([x]))[0]; f, g = face[j], near[j]
        for z in np.arange(f + size / 2, g, size): patches.append((x, 1, z)); normals.append((0, 1, 0)); tint.append(level.get("ground", (.12, .42, .36)))
        for h in np.arange(size / 2, roof[j], size):
            patches.append((x, h, f + 3)); normals.append((0, 0, 1)); tint.append(level.get("walls", (.34, .22, .18)))
        if far[j]:
            for h in np.arange(size / 2, 300, size): patches.append((x, h, g - 3)); normals.append((0, 0, -1)); tint.append(level.get("walls", (.34, .22, .18)))
    patches, normals = np.array(patches, np.float32), np.array(normals, np.float32)
    lit, _ = gather(patches, lamps, normals)
    glow = lit * np.array(tint, np.float32) * size * size / math.pi
    power = glow.max(1); keep = power > power.max() * .004
    src = np.concatenate((patches, normals, glow / np.maximum(power, 1e-6)[:, None], power[:, None]), 1)[keep]
    second, way2 = gather(P, src, soft=size * size / 3)
    light = direct + second; way = way + way2
    way /= np.maximum(np.linalg.norm(way, axis=1), 1e-6)[:, None]
    say(f"  {len(P)} points, {len(lamps)} lamps, {len(src)} glowing patches")
    shape = (*n, 3)
    return lo, light.reshape(shape), way.reshape(shape)


def load(name, level, lamps, line_at, ZS):
    """From the saved file when nothing changed, otherwise traced again (a few seconds)."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "light")
    mark = hashlib.md5(repr((VERSION, [(k, level.get(k)) for k in ("wall", "front", "roofs", "far_side", "ground", "walls")],
                             np.round(np.array(lamps, float), 2).tolist())).encode()).hexdigest()
    path = os.path.join(here, name + ".npz")
    try:
        d = np.load(path)
        if str(d["mark"]) == mark: return d["lo"].astype(float), d["light"].astype(np.float32), d["way"].astype(np.float32) / 127
    except (OSError, KeyError, ValueError): pass
    print(f"Tracing the light for '{name}' (only when the level changes)...")
    lo, light, way = bake(level, lamps, line_at, ZS)
    try:
        os.makedirs(here, exist_ok=True)
        np.savez_compressed(path, mark=mark, lo=lo, light=light.astype(np.float16), way=np.round(way * 127).astype(np.int8))
    except OSError: pass
    return lo, light, way
