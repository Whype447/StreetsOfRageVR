"""Where the original's intro and menus are shown: a rooftop at night, the picture on a frame at the
edge of the roof, tall buildings all round. Drawn with the street's own code-made pictures."""
import math, random
import numpy as np

FAR, TALL, WIDE = 150.0, 112.0, 112.0 * 1.36                 # the picture: how far off, how big
FLOOR = -57.0


# what is where, once each: across, along (steps of a block from where you stand), picture
HUNG = {(-2, -1): "diner_p", (2, 0): "club_p", (2, -2): "sushi_p", (0, 2): "gym_p", (-2, 1): "jazz_p"}          # on a wall
ROOFED = {(-2, -2): "hotel_p", (2, 2): "arcade_p", (3, -3): "noodles_p"}                                       # up on a roof
BOARDS = {(1, -4): "board1", (-4, -1): "poster", (4, 1): "board2"}
TOPS = {(-2, -1): 180, (2, 0): 200, (2, -2): 250, (0, 2): 190, (-2, 1): 170, (-2, -2): 90, (2, 2): 60, (3, -3): 230}
BAY = 96                                                     # two windows wide


def _face(gx, gz, x0, x1, z0, z1):
    """The wall of a block that looks at 0, 0: where its left end is, and which way it runs."""
    if abs(gz) >= abs(gx): return (x0, z1, 1, 0) if gz < 0 else (x1, z0, -1, 0)
    return (x1, z1, 0, -1) if gx < 0 else (x0, z0, 0, 1)


def build(atlas, stand=True):
    """Rows of x, y, z, u, v, shade around someone at 0, 0, 0 who looks along -z."""
    rng, out = random.Random(9), []
    def quad(p, name, shade, px=None):
        x, y, w, h = atlas.at[name]; u0, v0, u1, v1 = px or (0, 0, w, h)
        for q, (u, v) in zip(p, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))): out.append((*q, x + u, y + v, shade))
    def wall(p, q, low, high, name, shade):
        w, tall = atlas.at[name][2:]; n = math.dist(p, q); d = 0
        at = lambda e: (p[0] + (q[0] - p[0]) * e / n, p[1] + (q[1] - p[1]) * e / n)
        while d < n:
            e = min(n, d + w); (ax, az), (bx, bz) = at(d), at(e); y = high
            while y > low:
                b = max(low, y - tall); quad([(ax, y, az), (bx, y, bz), (bx, b, bz), (ax, b, az)], name, shade, (0, 0, e - d, y - b)); y = b
            d = e
    # ---- the city
    looks, k = ("deco", "office", "tower", "facade0", "facade1", "facade3", "facade4", "office", "deco"), 0
    for gx in range(-4, 5):
        for gz in range(-4, 5):
            if max(abs(gx), abs(gz)) < 2: continue
            x, z = gx * 400 + rng.uniform(-50, 50), gz * 400 + rng.uniform(-50, 50); w, d = (rng.choice((96, 144, 144)) for _ in 'wd'); ring = max(abs(gx), abs(gz))
            top = rng.choice((-40, 60, 130, 210, 320, 430)) * (1 + .22 * (ring - 2)); top = max(top, 150) if (gx, gz) in BOARDS else TOPS.get((gx, gz), top); look = looks[k % len(looks)]; k += 1; low = -700
            x0, x1, z0, z1 = x - w, x + w, z - d, z + d
            if z1 < 0: wall((x0, z1), (x1, z1), low, top, look, 1.35)
            if z0 > 0: wall((x1, z0), (x0, z0), low, top, look, 1.35)
            if x0 > 0: wall((x0, z0), (x0, z1), low, top, look, .95)
            if x1 < 0: wall((x1, z1), (x1, z0), low, top, look, .95)
            if top < 0: quad([(x0, top, z0), (x1, top, z0), (x1, top, z1), (x0, top, z1)], "roof", 1)
            ox, oz, dx, dz = _face(gx, gz, x0, x1, z0, z1)
            long = 2 * w if dx else 2 * d; nx, nz = -dz, dx                   # the wall that looks at you: its left end, along it, out of it
            on = lambda u, y, out_=0.0: (ox + dx * u + nx * out_, y, oz + dz * u + nz * out_)
            def slab(u0, u1, y0, y1, o0, o1, pic, shade, px=None):            # a box fixed to that wall
                quad([on(u0, y1, o1), on(u1, y1, o1), on(u1, y0, o1), on(u0, y0, o1)], pic, shade, px); small = px and (0, 0, 8, 8)
                for p, k in (([on(u0, y1, o0), on(u0, y1, o1), on(u0, y0, o1), on(u0, y0, o0)], .7), ([on(u1, y1, o1), on(u1, y1, o0), on(u1, y0, o0), on(u1, y0, o1)], .7), ([on(u0, y1, o0), on(u1, y1, o0), on(u1, y1, o1), on(u0, y1, o1)], 1.0), ([on(u0, y0, o1), on(u1, y0, o1), on(u1, y0, o0), on(u0, y0, o0)], .5)): quad(p, "steel", shade * k if pic == "steel" else k * .8)
            if (gx, gz) in BOARDS or (gx, gz) in ROOFED:                      # stands on the roof: feet, posts, braces, a walkway, then the sign
                board = (gx, gz) in BOARDS; n = BOARDS[gx, gz] if board else ROOFED[gx, gz]; e = 1.5 if board else 1.9; bw, bh = (q * e for q in atlas.at[n][2:]); m, foot = long / 2, top + 20
                for i in range(4):
                    u = m + bw * (i / 3 - .5) * .86; slab(u - 2, u + 2, top, foot + bh, -14, -10, "steel", .9); slab(u - 5, u + 5, top, top + 2.5, -17, -7, "steel", .7)
                    quad([on(u - 1.2, foot + bh * .8, -14), on(u + 1.2, foot + bh * .8, -14), on(u + 1.2, top, -52), on(u - 1.2, top, -52)], "steel", .7); quad([on(u + 1.2, foot + bh * .8, -14), on(u - 1.2, foot + bh * .8, -14), on(u - 1.2, top, -52), on(u + 1.2, top, -52)], "steel", .7)
                    if i < 3: v = u + bw / 3 * .86; quad([on(u, top + 3, -11), on(u, top + 5, -11), on(v, foot, -11), on(v, foot - 2, -11)], "steel", .8); quad([on(u, foot - 2, -11), on(u, foot, -11), on(v, top + 5, -11), on(v, top + 3, -11)], "steel", .8)
                slab(m - bw / 2 - 3, m + bw / 2 + 3, foot - 4, foot - 1.5, -12, 0, "steel", .8); slab(m - bw / 2, m + bw / 2, foot, foot + bh, -10, -5, n, 1.9)
            elif (gx, gz) in HUNG:                                            # bolted to a blank bay of brick that climbs the whole front: no window behind it
                n = HUNG[gx, gz]; e = 72 / atlas.at[n][2]; bw, bh = (q * e for q in atlas.at[n][2:]); left = (gx + gz) % 2; u0, u1 = (0, BAY) if left else (long - BAY, long); y = top
                while y > low:
                    b = max(low, y - 128); slab(u0, u1, b, y, 0, 6, "brickb", 1.25, (0, 0, BAY, y - b)); y = b
                slab(u0 - 2, u1 + 2, top, top + 7, -4, 10, "kerbstone", .9, (0, 0, 64, 7)); m, y = (u0 + u1) / 2, min(top - bh - 22, max(-20, top * .45))
                for h in (y + bh * .2, y + bh * .8): slab(m - bw * .3, m + bw * .3, h - 1.5, h + 1.5, 6, 12, "steel", 1)
                slab(m - bw / 2 - 1.5, m + bw / 2 + 1.5, y - 1.5, y + bh + 1.5, 12, 15.5, "steel", .9); quad([on(m - bw / 2, y + bh, 16), on(m + bw / 2, y + bh, 16), on(m + bw / 2, y, 16), on(m - bw / 2, y, 16)], n, 2)
    # ---- the roof you stand on
    R = 230; edge = -FAR - 26
    for x in range(-R, R, 64):
        for z in range(int(edge), R, 64): a, b = min(R, x + 64), min(R, z + 64); quad([(x, FLOOR, z), (a, FLOOR, z), (a, FLOOR, b), (x, FLOOR, b)], "concrete", .75, (0, 0, a - x, b - z))
    for p, q in (((-R, edge), (R, edge)), ((R, edge), (R, R)), ((R, R), (-R, R)), ((-R, R), (-R, edge))): wall(p, q, FLOOR, FLOOR + 20, "brickb", .8); 
    for a, b, c, d in ((-R, edge - 5, R, edge + 5), (-R, R - 5, R, R + 5), (-R - 5, edge, -R + 5, R), (R - 5, edge, R + 5, R)): quad([(a, FLOOR + 20, b), (c, FLOOR + 20, b), (c, FLOOR + 20, d), (a, FLOOR + 20, d)], "kerbstone", .8, (0, 0, 64, 10))
    if not stand: return np.array(out, np.float32)
    # ---- the picture's frame: a dark board behind it, a steel edge, two legs
    z, w, h = -FAR - 1.5, WIDE / 2, TALL / 2
    quad([(-w - 2, h + 2, z), (w + 2, h + 2, z), (w + 2, -h - 1, z), (-w - 2, -h - 1, z)], "black", 1)
    for a, b, c, d in ((-w - 3, h, w + 3, h + 3), (-w - 3, -h - 1, w + 3, -h), (-w - 3, -h, -w, h), (w, -h, w + 3, h)): quad([(a, d, z + 1.6), (c, d, z + 1.6), (c, b, z + 1.6), (a, b, z + 1.6)], "chrome", .8)
    for x in (-w - 6, w + 6): quad([(x - 3, h + 8, z), (x + 3, h + 8, z), (x + 3, FLOOR, z), (x - 3, FLOOR, z)], "steel", .9); quad([(x - 4, h + 10, z + 1), (x + 4, h + 10, z + 1), (x + 4, h + 8, z + 1), (x - 4, h + 8, z + 1)], "chrome", 1)
    return np.array(out, np.float32)


# ---- or, half the time, down in the street: one car, two lamps, two signs, and black beyond them
POSTS = (-122, -150), (124, -268)                            # the two lamps: across, away


def street(atlas):
    """The same picture on its legs in the middle of a quiet road. Much less of it than the roof."""
    import street as road_things
    rng, out = random.Random(4), []
    def lit(x, y, z, shade):
        """Black towards the sides and far off; brighter under a lamp."""
        if shade > 1.5: return shade
        fade = min(1.0, max(0.0, (330 - math.hypot(x * 1.25, z * .8)) / 150))
        pool = max(max(0.0, 1 - math.dist((x, z), (px * .8, pz)) / 120) * max(0.0, 1 - max(0.0, y - FLOOR) / 230) for px, pz in POSTS)
        return min(1.45, shade * fade * (.75 + 1.0 * pool))
    def quad(p, name, shade, px=None, corners=None):
        x, y, w, h = atlas.at[name]; u0, v0, u1, v1 = px or (0, 0, w, h)
        for q, (u, v) in zip(p, corners or ((u0, v0), (u1, v0), (u1, v1), (u0, v1))): out.append((*q, x + u, y + v, lit(*q, shade)))
    def flat(x0, x1, z0, z1, y, name, shade):                # small tiles, so the light falls off smoothly
        for x in range(x0, x1, 32):
            for z in range(z0, z1, 32): a, b = min(x1, x + 32), min(z1, z + 32); quad([(x, y, z), (a, y, z), (a, y, b), (x, y, b)], name, shade, (0, 0, a - x, b - z))
    def wall(p, q, low, high, name, shade):
        n = math.dist(p, q); d = 0; at = lambda e: (p[0] + (q[0] - p[0]) * e / n, p[1] + (q[1] - p[1]) * e / n)
        while d < n:
            e = min(n, d + 32); (ax, az), (bx, bz) = at(d), at(e); y = low
            while y < high:
                t = min(high, y + 32); u = d % 96; quad([(ax, t, az), (bx, t, bz), (bx, y, bz), (ax, y, az)], name, shade, (u, 0, u + e - d, t - y)); y = t
            d = e
    end, kerb, side = -352, 130, 190
    flat(-kerb, kerb, end, 256, FLOOR - 4, "asphalt", .9)
    for m in (-1, 1):
        flat(*sorted((m * kerb, m * side)), end, 256, FLOOR, "paving", .95)
        wall((m * kerb, end), (m * kerb, 256), FLOOR - 4, FLOOR, "kerbstone", .8)
        for z in range(-96, 160, 64): quad([(m * 3 - 1.5, FLOOR - 3.6, z), (m * 3 + 1.5, FLOOR - 3.6, z), (m * 3 + 1.5, FLOOR - 3.6, z + 34), (m * 3 - 1.5, FLOOR - 3.6, z + 34)], "yellow", 1.1)
        # a front on each side, and one across the end
        wall((m * side, end), (m * side, 128), FLOOR, 130 if m < 0 else 96, "brick" if m < 0 else "brickb", 1.1)
        for z in (-230, -140, -50, 40):
            for y in (10, 72) if m < 0 else (10,):
                w, h = atlas.at["win_dark"][2:]; name = "win_lit" if rng.random() < .22 else rng.choice(("win_dark", "win_dark", "win_blind"))
                quad([(m * (side - 2), y + h, z - w / 2), (m * (side - 2), y + h, z + w / 2), (m * (side - 2), y, z + w / 2), (m * (side - 2), y, z - w / 2)], name, 1.15)
    wall((-side, end), (side, end), FLOOR, 150, "brickc", 1.05)
    for name, x, z, y, across in (("diner_p", -side + 5, -150, 52, False), ("club_p", 148, end + 5, 44, True)):       # just two signs
        w, h = atlas.at[name][2:]; k = 56 / h; w, h = w * k / 2, h * k
        p = [(x - w, y + h, z), (x + w, y + h, z), (x + w, y, z), (x - w, y, z)] if across else [(x, y + h, z + w), (x, y + h, z - w), (x, y, z - w), (x, y, z + w)]
        quad(p, name, 1.9)
    for px, pz in POSTS:
        m = 1 if px > 0 else -1; head = px - m * 30
        for a, b in (((px - 2, pz), (px + 2, pz)), ((px, pz - 2), (px, pz + 2))): quad([(a[0], 94, a[1]), (b[0], 94, b[1]), (b[0], FLOOR, b[1]), (a[0], FLOOR, a[1])], "steel", 1.3)
        quad([(px, 96, pz), (head, 96, pz), (head, 92, pz), (px, 92, pz)], "steel", 1.3)
        quad([(head - 8, 92, pz - 5), (head + 8, 92, pz - 5), (head + 8, 92, pz + 5), (head - 8, 92, pz + 5)], "lamp", 2)
        quad([(head - 8, 92, pz), (head + 8, 92, pz), (head + 8, 87, pz), (head - 8, 87, pz)], "lamp", 2)
    cx, cz = 118, -215                                       # one car at the kerb, nose away from you
    def turned(p, name, shade, px=None, corners=None): quad([(cx + (z - cz), y, cz - (x - cx)) for x, y, z in p], name, shade, px, corners)
    road_things.car(turned, "wine", cx, cz, FLOOR - 4, 1)
    # ---- the picture's frame, as on the roof, standing on the road
    z, w, h = -FAR - 1.5, WIDE / 2, TALL / 2
    quad([(-w - 2, h + 2, z), (w + 2, h + 2, z), (w + 2, -h - 1, z), (-w - 2, -h - 1, z)], "black", 1)
    for a, b, c, d in ((-w - 3, h, w + 3, h + 3), (-w - 3, -h - 1, w + 3, -h), (-w - 3, -h, -w, h), (w, -h, w + 3, h)): quad([(a, d, z + 1.6), (c, d, z + 1.6), (c, b, z + 1.6), (a, b, z + 1.6)], "chrome", .8)
    for x in (-w - 6, w + 6): quad([(x - 3, h + 8, z), (x + 3, h + 8, z), (x + 3, FLOOR - 4, z), (x - 3, FLOOR - 4, z)], "steel", .9); quad([(x - 4, h + 10, z + 1), (x + 4, h + 10, z + 1), (x + 4, h + 8, z + 1), (x - 4, h + 8, z + 1)], "chrome", 1)
    return np.array(out, np.float32)


# ---- the cheats are unlocked: fireworks over the picture and the city, and a message in front of them
PARTY = 4.0                                                  # seconds
NEWS = "CONGRATULATIONS,", "YOU UNLOCKED CHEATS"
_COLOURS = (1, .30, .25), (1, .80, .25), (.35, 1, .45), (.35, .75, 1), (1, .42, 1), (1, 1, .85)
_ROCKETS = [(i * .19 - .40, (-52, 58, -6, 92, -96, 32, -34, 78, -74, 12, 100, -14, 50, -60, 24)[i], (36, 50, 64, 26, 42, 22, 58, 62, 14, 46, 52, 30, 12, 64, 66)[i],
             -(150, 135, 165, 145, 160, 125, 140, 170, 130, 150, 155, 130, 140, 160, 145)[i]) for i in range(15)]


def fireworks(t):
    """Everything in the air t seconds in, as quads (x, y, z, r, g, b, a) that add light."""
    out = []; fade = min(1.0, max(0.0, (PARTY - t) / .5))
    def spark(x, y, z, u, v, w, c, a):                       # a short streak from here back to there
        n = math.hypot(u - x, v - y) or 1; sx, sy = -(v - y) / n * w, (u - x) / n * w; ex, ey = (x - u) / n * w, (y - v) / n * w
        out.extend([(x + sx + ex, y + sy + ey, z, *c, a), (x - sx + ex, y - sy + ey, z, *c, a), (u - sx, v - sy, z, *c, 0), (u + sx, v + sy, z, *c, 0)])
    def glow(x, y, z, r, c, a):
        for k in range(14):
            p, q = k * math.pi / 7, (k + 1) * math.pi / 7
            out.extend([(x, y, z, *c, a), (x, y, z, *c, a), (x + math.cos(p) * r, y + math.sin(p) * r, z, *c, 0), (x + math.cos(q) * r, y + math.sin(q) * r, z, *c, 0)])
    for i, (start, x, y, z) in enumerate(_ROCKETS):
        age, rise, c, d = t - start, .45, _COLOURS[i % 6], _COLOURS[(i * 5 + 2) % 6]
        if age < 0: continue
        if age < rise:                                       # going up
            up = lambda q: y - 95 * (1 - q / rise) ** 2
            spark(x, up(age), z, x, up(max(0, age - .10)), .8, (1, .85, .55), .9 * fade); continue
        age -= rise; life = 1.45
        if age > life: continue
        if age < .22: glow(x, y, z, 30, c, (1 - age / .22) * .8 * fade)      # the pop
        left = 1 - age / life
        for k in range(84):                                  # spread evenly over a ball
            h = 1 - 2 * (k + .5) / 84; s = math.sqrt(1 - h * h); u = k * 2.39996 + i; way = s * math.cos(u), h, s * math.sin(u)
            far = lambda q: (46 if k % 3 else 30) * (1 - math.exp(-3.0 * q))
            at = lambda q: (x + way[0] * far(q), y + way[1] * far(q) - 13 * q * q)
            twinkle = 1 if left > .45 else .55 + .45 * math.sin(age * 38 + k * 2.1)
            p, q = at(age), at(max(0, age - .09 - .07 * left))
            spark(*p, z + way[2] * far(age), *q, (.26 + .34 * left), c if k % 3 else d, min(1, left * 1.7) * twinkle * fade)
    return out


def news(t):
    """The message at t seconds: how big it is and how clearly it shows."""
    grown = min(1.0, t / .35); big = 1 - (1 - grown) ** 3 * .75 + .10 * math.sin(grown * math.pi)
    return big, min(1.0, t / .2, max(0.0, (PARTY - t) / .4))
