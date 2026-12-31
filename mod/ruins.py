"""Round 2's street carried on upwards: the same broken stone, brick and windows as the original
wall below, in the same colours, with real pipes, and most of the lights out."""
import math, random
import numpy as np
from city import sheet, fill, SOLID

BLACK, COAL, GREY, NAVY, PINE, SAGE, FROST = (0, 0, 0), (36, 36, 36), (72, 72, 72), (36, 36, 72), (36, 72, 72), (72, 108, 108), (180, 216, 216)
RUST, CLAY, STEEL, LILAC = (108, 36, 36), (144, 72, 36), (36, 72, 108), (180, 108, 216)
KINDS = ("cracked", "smashed", "boarded", "sheet", "bricked", "dark", "lit")
STUFF = ((0, 460, "ruin_blue"), (460, 780, "ruin_red"), (780, 1148, "ruin_blue"), (1148, 1516, "ruin_orange"), (1516, 1916, "ruin_blue"), (1916, 2400, "ruin_red"), (2400, 3072, "ruin_blue"))

def stuff(x):
    """What the original wall is made of at x (it repeats every 3072)."""
    x %= 3072; return next(n for a, b, n in STUFF if a <= x < b)

def blocks(rng, high, mid, low, gone=.10, w=128, h=128):
    """Big rough blocks, lit from the top left; some have crumbled away in clusters."""
    s = sheet(w, h, BLACK); lost = rng.random((h // 8, w // 16)) < gone
    for r, c in zip(*np.nonzero(lost.copy())):               # what is missing takes a neighbour or two along
        for dr, dc in ((0, 1), (1, 0), (1, 1)):
            if rng.random() < .5: lost[(r + dr) % (h // 8), (c + dc) % (w // 16)] = True
    for r in range(h // 8):
        fill(s, 0, r * 8 + 7, w, r * 8 + 8, NAVY)
        for c in range(w // 16):
            x0, y0 = c * 16 + r % 2 * 8, r * 8
            for y in range(7):
                for x in range(15):
                    d = (x + y) % 2
                    if lost[r, c]: col = COAL if (x // 2 * 7 + y * 5 + r * 3 + c) % 9 < 3 and 0 < y < 6 else BLACK
                    elif y == 0 or x == 0: col = SAGE if (x + r) % 5 and x < 12 else GREY
                    elif y == 6: col = low if d else BLACK
                    elif x > 12: col = COAL if d else low
                    elif y < 3: col = high if d or y == 1 else mid
                    else: col = mid if d or y == 3 else low
                    s[y0 + y, (x0 + x) % w, :3] = col
            if not lost[r, c]: s[y0:y0 + 7, (x0 + 15) % w, :3] = GREY
    return s

def small(rng, w=128, h=128):
    """The thin red bricks, with places where the face has fallen off."""
    s = sheet(w, h, RUST)
    for r in range(h // 4):
        fill(s, 0, r * 4 + 3, w, r * 4 + 4, GREY); fill(s, 0, r * 4, w, r * 4 + 1, (92, 34, 36))
        for x in range(r % 2 * 8, w, 16): fill(s, x, r * 4, x + 1, r * 4 + 3, SAGE)
    for _ in range(5): crumble(s, rng, rng.integers(0, w), rng.integers(8, h - 8), rng.integers(7, 15))
    return s

def crumble(s, rng, cx, cy, r):
    """A hole in the face of the wall: dark rubble with a few pale chips."""
    h, w = s.shape[:2]; k = rng.random(4) * 6.3
    for y in range(-r, r + 1):
        for x in range(-r * 2, r * 2 + 1):
            a = math.atan2(y, x / 2); edge = r * (.62 + .22 * math.sin(3 * a + k[0]) + .16 * math.sin(7 * a + k[1])); d = math.hypot(x / 2, y)
            if d < edge and 0 <= cy + y < h:
                n = (x * 13 + y * 29 + x * y) % 17
                s[cy + y, (cx + x) % w, :3] = COAL if n < 8 else GREY if n < 11 else BLACK if n < 16 or d > edge * .8 else SAGE
            elif d < edge + 1 and y < 0 and 0 <= cy + y < h and (x + y) % 3 == 0: s[cy + y, (cx + x) % w, :3] = FROST

def pier(rng):
    s = sheet(24, 128, GREY)
    n = rng.random((128, 24)); s[n < .07, :3] = SAGE; s[n > .95, :3] = NAVY; s[(n > .5) & (n < .52), :3] = BLACK
    fill(s, 0, 0, 1, 128, LILAC); fill(s, 1, 0, 3, 128, COAL); fill(s, 22, 0, 23, 128, COAL); fill(s, 23, 0, 24, 128, RUST)
    for y in (22, 86): crumble(s, rng, 4, y, 6)
    for y in (54, 110): crumble(s, rng, 21, y, 4)
    return s

def ledge(rng):
    s = sheet(64, 12, PINE); fill(s, 0, 0, 64, 1, SAGE); s[1, ::2, :3] = FROST; fill(s, 0, 10, 64, 12, BLACK)
    n = rng.random((7, 64)); s[2:9][n < .3, :3] = SAGE; s[2:9][n > .93, :3] = COAL
    for x in (13, 47): fill(s, x, 6, x + 5, 10, COAL); fill(s, x + 1, 5, x + 3, 7, BLACK)
    return s

def window(kind, rng):
    """The original's arched sash window, in the states a street like this leaves them."""
    s = np.zeros((66, 44, 4), np.uint8)
    for y, a in enumerate((12, 6, 3, 1, 1, 0)): fill(s, a, y, 44 - a, y + 1, BLACK)
    fill(s, 0, 6, 44, 66, BLACK)
    for y, a in enumerate((13, 8, 5, 3)): fill(s, a, y + 1, 44 - a, y + 2, FROST if y < 3 else PINE)
    fill(s, 2, 4, 42, 8, PINE); s[5:7, 4:40:3, :3] = RUST; s[4, 2:42:2, :3] = SAGE
    fill(s, 1, 9, 6, 58, PINE); fill(s, 38, 9, 43, 58, PINE); fill(s, 1, 9, 2, 58, CLAY); fill(s, 42, 9, 43, 58, CLAY); fill(s, 4, 9, 5, 58, SAGE); fill(s, 39, 9, 40, 58, SAGE)
    fill(s, 7, 10, 37, 58, NAVY); fill(s, 8, 34, 36, 36, STEEL); fill(s, 8, 55, 36, 58, STEEL); fill(s, 8, 36, 9, 56, STEEL); fill(s, 35, 36, 36, 56, STEEL)
    panes = ((11, 13, 33, 33), (11, 37, 33, 54))
    for k, (x0, y0, x1, y1) in enumerate(panes):
        fill(s, x0, y0, x1, y1, BLACK); cx, cy = (x0 + x1) // 2 + int(rng.integers(-4, 5)), (y0 + y1) // 2 + int(rng.integers(-3, 4))
        if kind == "lit":
            for y in range(y0, y1): fill(s, x0, y, x1, y + 1, (180, 108, 36) if y < y0 + 5 else (144, 72, 36) if y < y0 + 13 else (108, 54, 28))
            fill(s, x0, y0, x0 + 6, y1, (72, 36, 24)); fill(s, x1 - 4, y0, x1, y1, (72, 36, 24))
        if kind in ("dark", "sheet", "boarded"):
            for q in range(9): fill(s, x0 + 3 + q, y0 + 13 - q, x0 + 6 + q, y0 + 14 - q, NAVY)
        if kind == "cracked" or kind == "lit" and k:         # a star of cracks round where the stone went in
            for q in range(9):
                a = q * math.tau / 9 + rng.random() * .5; n = int(rng.integers(6, 13)); x, y = float(cx), float(cy)
                for j in range(n):
                    a += (rng.random() - .5) * .5; x += math.cos(a); y += math.sin(a)
                    if x0 <= x < x1 and y0 <= y < y1: s[int(y), int(x), :3] = FROST if j < n * .5 and q % 2 else SAGE if j < n * .8 else PINE
            if kind == "cracked": fill(s, cx - 1, cy - 1, cx + 2, cy + 1, FROST)
        if kind == "smashed":                                # only teeth of glass left along the frame
            for side in range(4):
                n = x1 - x0 if side < 2 else y1 - y0; q = 0
                while q < n:
                    w, t = int(rng.integers(3, 7)), int(rng.integers(2, 8))
                    for i in range(w):
                        for j in range(int(t * (1 - abs(i - w / 2) / (w / 2 + .5)))):
                            x, y = ((x0 + q + i, y0 + j), (x0 + q + i, y1 - 1 - j), (x0 + j, y0 + q + i), (x1 - 1 - j, y0 + q + i))[side]
                            if x0 <= x < x1 and y0 <= y < y1: s[y, x, :3] = COAL if (i + j) % 3 else SAGE if i else FROST
                    q += w + int(rng.integers(0, 4))
    if kind == "bricked":
        for r in range(12):
            y = 11 + r * 4; fill(s, 8, y, 36, y + 4, COAL)
            for x in range(8 - r % 2 * 5, 36, 10): fill(s, max(8, x), y, min(36, x + 9), y + 3, GREY if (r * 3 + x) % 4 else SAGE); fill(s, max(8, x), y + 2, min(36, x + 9), y + 3, (54, 54, 58))
    if kind == "sheet":                                      # a sheet of ply, gone grey at the edges
        fill(s, 7, 12, 37, 57, (86, 58, 36)); fill(s, 7, 12, 37, 13, CLAY); fill(s, 7, 56, 37, 57, (36, 24, 16))
        for y in range(14, 56, 3):
            x = int(rng.integers(8, 24)); fill(s, x, y, min(36, x + int(rng.integers(5, 13))), y + 1, (66, 44, 28))
        for x in (9, 34):
            for y in (15, 34, 53): fill(s, x, y, x + 1, y + 1, FROST)
        for x, y, c in ((12, 44, LILAC), (13, 40, LILAC), (15, 37, LILAC), (17, 40, LILAC), (18, 44, LILAC), (22, 38, LILAC), (24, 42, LILAC), (26, 38, LILAC), (24, 46, LILAC)): fill(s, x, y, x + 2, y + 3, c)
    if kind == "boarded":
        for y, tilt in ((15, .10), (25, -.07), (36, .05), (47, -.12)):
            tone = ((108, 72, 36), (86, 58, 36), (98, 62, 30))[int(rng.integers(3))]
            for x in range(3, 41):
                c = int(y + (x - 22) * tilt); fill(s, x, c, x + 1, c + 7, tone); fill(s, x, c, x + 1, c + 1, (144, 100, 60)); fill(s, x, c + 6, x + 1, c + 7, (36, 24, 16))
                if (x * 5 + y) % 11 < 4: s[c + 3, x, :3] = (66, 44, 28)
            for x in (5, 38): c = int(y + (x - 22) * tilt); fill(s, x, c + 2, x + 1, c + 4, FROST)
    fill(s, 1, 59, 43, 65, PINE); fill(s, 1, 59, 43, 60, SAGE); fill(s, 3, 60, 41, 61, FROST); s[62:64, 9:35:4, :3] = RUST; fill(s, 1, 65, 43, 66, BLACK)
    return s

def slum(rng, base):
    """Six by four windows of a tall, nearly empty block; repeats upwards."""
    b = np.array(base); s = base_wall(rng, b); pics = {k: window(k, rng) for k in KINDS}
    for f in range(4):
        fill(s, 0, f * 78 + 74, 192, f * 78 + 76, PINE); fill(s, 0, f * 78 + 76, 192, f * 78 + 78, BLACK)
        for c in range(4):
            k = rng.choice(KINDS, p=(.20, .22, .20, .06, .08, .19, .05)); p = pics[k]; x, y = 3 + c * 48, 5 + f * 78
            on = p[..., 3] > 0; s[y:y + 66, x:x + 44][on] = p[on]
            if rng.random() < .3: s[y + 66:y + 71, x + 6:x + 38:3, :3] = b * .5                 # what runs down from the sill
    return s

def base_wall(rng, b):
    s = sheet(192, 312, tuple(int(q) for q in b))
    for y in range(0, 312, 4):
        fill(s, 0, y + 3, 192, y + 4, tuple((b * .55).astype(int)))
        for x in range(y // 4 % 2 * 6, 192, 12): s[y:y + 3, x, :3] = b * .7
    for _ in range(9): crumble(s, rng, int(rng.integers(0, 192)), int(rng.integers(10, 300)), int(rng.integers(6, 13)))
    return s

def pipe():
    """Across: the half of the pipe that you see. Rust runs from the joints."""
    s = sheet(10, 48, PINE)
    for x, c in enumerate((NAVY, SAGE, FROST, FROST, FROST, SAGE, SAGE, PINE, PINE, NAVY)): fill(s, x, 0, x + 1, 48, c)
    for x, y, n in ((1, 4, 9), (2, 4, 5), (6, 30, 8), (1, 34, 6)): fill(s, x, y, x + 1, y + n, CLAY)
    return s

def pictures(a):
    rng = np.random.default_rng(88)
    a.add("ruin_blue", blocks(rng, PINE, NAVY, COAL, .11)); a.add("ruin_orange", blocks(rng, CLAY, RUST, COAL, .07)); a.add("ruin_red", small(rng))
    a.add("pier", pier(rng)); a.add("ledge", ledge(rng)); a.add("gutter", pipe()); a.add("glassbit", sheet(4, 4, SAGE))
    for k in KINDS:
        for n in (0, 1): a.add(f"old_{k}{n}", window(k, rng))
    for k, b in enumerate(((78, 34, 34), (40, 44, 66), (58, 56, 58))): a.add(f"slum{k}", slum(rng, b))


def choose(rng, before=None):
    """Nearly all dark; never the same twice in a row."""
    k = rng.choices(KINDS, (20, 22, 24, 7, 7, 14, 6))[0]
    return choose(rng, before) if k == before and k != "dark" else k

def tube(quad, line, r, col="black"):
    """A pipe along a line of points."""
    N = 8
    for (x0, y0, z0), (x1, y1, z1) in zip(line, line[1:]):
        d = np.array((x1 - x0, y1 - y0, z1 - z0), float); long = np.linalg.norm(d); d /= long
        side = np.cross(d, (0, 0, 1)) if abs(d[2]) < .9 else np.array((1., 0, 0)); side /= np.linalg.norm(side); out = np.cross(side, d); out = out if out[2] >= 0 else -out
        at = lambda e, a: tuple(np.array(e) + (side * math.cos(a) + out * math.sin(a)) * r)
        done = 0.0
        while done < long:
            n = min(long, done + 48); p, q = np.array((x0, y0, z0)) + d * done, np.array((x0, y0, z0)) + d * n
            for j in range(N):
                a, b = j * math.tau / N, (j + 1) * math.tau / N
                u = lambda w: 10 * (1 - math.cos(w)) / 2 if w <= math.pi + .01 else 0
                quad([at(p, a), at(p, b), at(q, b), at(q, a)], "gutter", 1.0 if j < N // 2 else .5, (u(a), 0, u(b) if j < N // 2 else 1, n - done))
            done = n

def build(level, quad, face, top_at):
    """Piers, ledges and pipes over the original wall. quad(points, picture, shade, px)."""
    R = level["ruins"]
    def strip(x0, x1, h0, h1, z, name, px, shade=1.0): quad([(x0, h1, z), (x1, h1, z), (x1, h0, z), (x0, h0, z)], name, shade, px)
    for a, b, top, *_ in level["roofs"]:
        z = face((a + b) / 2)
        x = a
        while x < b:
            n = min(b, x + 64); strip(x, n, 110, 122, z + 7, "ledge", (0, 0, n - x, 12)); quad([(x, 122, z), (n, 122, z), (n, 122, z + 7), (x, 122, z + 7)], "ledge", 1.1, (0, 2, n - x, 9)); quad([(x, 110, z), (n, 110, z), (n, 110, z + 7), (x, 110, z + 7)], "black", .5, (0, 0, 1, 1)); x = n
    for x in R["piers"]:
        top = top_at(x + 12); z = face(x + 12)
        if not top: continue
        h = 112
        while h < top - 10:
            n = min(top - 10, h + 128); strip(x, x + 24, h, n, z + 16, "pier", (0, 128 - (n - h), 24, 128))
            for q in (x, x + 24): quad([(q, n, z), (q, n, z + 16), (q, h, z + 16), (q, h, z)], "pier", .7, (3, 128 - (n - h), 19, 128))
            h = n
        quad([(x, 112, z), (x + 24, 112, z), (x + 24, 112, z + 16), (x, 112, z + 16)], "pier", .4, (3, 0, 20, 10))
    q = lambda p, name, shade, px: quad(p, name, shade, px)
    def collar(x, y, z, r=4.2):
        tube(q, [(x, y - 2, z), (x, y + 2, z)], r + 1.3); quad([(x - 1.5, y + 1, z), (x + 1.5, y + 1, z), (x + 1.5, y + 1, z - 9), (x - 1.5, y + 1, z - 9)], "black", 1, (0, 0, 2, 2))
        quad([(x - 7, y + 3, z - 6.6), (x + 7, y + 3, z - 6.6), (x + 7, y - 3, z - 6.6), (x - 7, y - 3, z - 6.6)], "gutter", .6, (0, 0, 10, 6))
    for x, low, how in R["pipes"]:
        z = face(x) + 7; top = (top_at(x) or 126) - 12
        if how == "whole": line = [(x, top, z), (x, 13, z), (x, 7, z + 4), (x, 4, z + 11)]           # ends in a shoe over the pavement
        elif how == "broken": line = [(x, top, z), (x, low, z)]                                  # the rest has gone: this one drips
        else: line = [(x, top, z), (x, low + 14, z), (x + 3, low + 10, z), (x + 7, low + 7, z), (x + 9, low, z)]
        tube(q, line, 4)
        end = line[-1]
        for h in range(int(line[-2][1] if how != "broken" else low) + 20, int(top), 58): collar(x, h, z)
        quad([(end[0] - 3, end[1] + .3, end[2] + 3), (end[0] + 3, end[1] + .3, end[2] + 3), (end[0] + 3, end[1] + .3, end[2] - 3), (end[0] - 3, end[1] + .3, end[2] - 3)], "black", 1, (0, 0, 2, 2))
        if how == "bent":
            tube(q, [(x + 16, top, z - 1), (x + 16, low + 26, z - 1), (x + 16, low + 25, z - 8)], 4); collar(x + 16, low + 40, z - 1)
        if top > 130: quad([(x - 9, top + 4, z + 6), (x + 9, top + 4, z + 6), (x + 5, top - 8, z + 5), (x - 5, top - 8, z + 5)], "gutter", .9, (0, 0, 10, 12)); [quad([(x + s * 9, top + 4, z + 6), (x + s * 9, top + 4, z - 6), (x + s * 5, top - 8, z - 6), (x + s * 5, top - 8, z + 5)], "gutter", .6, (0, 0, 10, 12)) for s in (-1, 1)]
