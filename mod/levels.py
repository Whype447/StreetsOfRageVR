"""How each round stands up in 3D. Only positions live here, no artwork: all original graphics
come from your ROM while it runs.

Units are the game's own pixels. wall: where the buildings meet the street, as (x, y) points.
front: the kerb on your side. blocks: parts of the wall that stick out (+) or sink in (-):
(x0, x1, low, high, depth), heights measured up from the street."""
import random
import ruins

END = 5376
# where each piece of the original art turns up along round 1
ALLEYS = (464, 1232, 1552, 2000, 2768, 3312, 3536, 4304, 4624, 5072)
WINDOWS = ((16, 104), (112, 200), (528, 584), (640, 696), (704, 744), (768, 824), (880, 936), (944, 1000), (1024, 1112), (1120, 1176),
           (1280, 1336), (1392, 1448), (1456, 1512), (1600, 1640), (1792, 1848), (1904, 1960), (2160, 2216), (2224, 2280), (2320, 2408),
           (2416, 2504), (2832, 2888), (2944, 3000), (3008, 3048), (3136, 3192), (3200, 3256), (3680, 3768), (3776, 3832), (3840, 3896),
           (3952, 4008), (4016, 4072), (4096, 4184), (4192, 4248), (4352, 4408), (4464, 4520), (4528, 4584), (4672, 4712), (4864, 4920),
           (4976, 5032), (5232, 5288), (5296, 5352))
PINK, CYAN, GREEN, ORANGE = (255, 110, 230), (90, 200, 255), (60, 255, 110), (255, 150, 50)
SIGNS = [(x, x + 160, PINK) for x in (32, 2336)] + [(x, x + 136, PINK) for x in (568, 2872)] + [(x - 16, x + 224, PINK) for x in (784, 3616, 3856)] + \
        [(x - 8, x + 152, GREEN) for x in (1032, 4104)] + [(x - 6, x + 86, GREEN) for x in (1336, 1848, 4408, 4920)]
CAFES = (128, 1856, 2432, 3600, 4928)
DOORS, DARK = (272, 2576, 3360), (352, 1680, 2656, 3440, 4752)
TRASH = (472, 1240, 1560, 2008, 2776, 3320, 3544, 4312, 4632, 5080)
SODA = (608, 848, 1872, 2912, 3664, 3920, 4944)
ART = 192                                                  # one lamp post in the original's front layer
LAMPS = tuple(range(192, 5376, 320))                       # the original's are 256 apart, which felt like too many
HYDRANTS = (32, 528, 1056, 1552, 2080, 2576, 3104, 3600, 4128, 4624, 5152)
CARS = (336, 816, 1360, 1840, 2384, 2864, 3408, 3888, 4432, 4912)
HEDGES = tuple((x, x + 160) for x in (544, 1568, 2592, 3616, 4640)) + tuple((x, x + 32) for x in (720, 1744, 2768, 3792, 4816))
SIGNPOSTS = (696, 1720, 2744, 3768, 4792)
KERB = 232


PICTURED = ("gym_p", "diner_p", "jazz_p", "bowl_p", "noodles_p", "club_p", "arcade_p", "pawn_p", "hotel_p", "sushi_p")
LETTERED = ("hotel", "arcade", "club", "jazz", "noodles", "diner")


def _town(seed, edges, tops, signs=.9, bricks=None, gaps=(), broken=0.0, ruins=False):
    """Buildings above the original wall, and what hangs on them. The same on every PC."""
    rng = random.Random(seed); roofs, items, top = [], [], 0
    turn, last = list(PICTURED), 0; rng.shuffle(turn)
    hung = 0
    for k, (x0, x1) in enumerate(zip(edges, edges[1:])):
        if any(x0 < (a + b) / 2 < x1 for a, b in gaps): continue          # nothing stands here
        top = rng.choice([h for h in tops if h != top]); roofs.append((x0, x1, top, 112, 16, *((ruins((x0 + x1) / 2),) if ruins else (bricks[k % len(bricks)],) if bricks else ())))
        high, wide = (78, 44) if ruins else (62, 30)
        floors = tuple(h for h in range(134, 500, high) if h + high < top)
        n = max(1, (x1 - x0 - 30) // (74 if ruins else 44)); gap = (x1 - x0 - n * wide) / (n + 1); at = [int(x0 + gap + i * (wide + gap)) for i in range(n)]
        if ruins:                                            # not where a pier or a gutter pipe comes down
            busy = [(p, p + 24) for p in PILLARS] + [(x - 8, x + 24) for x, *_ in PIPES2]
            at = [q for q in at if not any(q < b + 2 and q + wide > a - 2 for a, b in busy)]
        items.append(("ruined" if ruins else "windows", tuple(at), floors, k + seed % 7 + 1))
        if x1 - x0 > 150:
            if rng.random() < signs:                         # mostly pictures in different sizes, some lettering between them
                hung += 1; bad = (broken and hung % 10 not in (1, 5, 9),)       # seven in ten
                if rng.random() < .68: items.append(("blade", turn[last % len(turn)], x0 + 14, rng.choice((116, 122, 140)), rng.choice((.72, .9, 1.0, 1.15)), *bad)); last += 1
                else: items.append(("blade", rng.choice(LETTERED), x0 + 14, 118, rng.choice((.8, 1.0, 1.25)), *bad))
            if rng.random() < .55: items.append(("escape", x0 + rng.randrange(50, x1 - x0 - 60), tuple(h - 6 for h in floors)))
            r = rng.random()
            if r < .35: items.append(("tank", x0 + 40, top))
            elif r < .6 and x1 - x0 > 200: items.append((rng.choice(("poster", "board1", "board2")), x0 + 30, top))
    return roofs, items


def _edges():
    rng = random.Random(1991); edges = [-90]
    for a in ALLEYS:                                         # a building ends at each alley, long ones are split
        while a - edges[-1] > 420: edges.append(edges[-1] + rng.randrange(230, 330, 10))
        edges.append(a - 16)
    return edges + [END]


def _across(seed, busy, x0, x1, widths, plain=.25, *more, ruins=False, **kw):
    rows = _far_side(seed, busy, x0, x1, widths, plain, *more, **kw)
    if not ruins: return rows
    # every upper part goes with what is below it; the tall ones are blocks that stand nearly empty
    return [(x, w, src, top, f"slum{k % 3}" if top > 420 else ruins((src[0] + src[1]) / 2) if src else "ruin_red", *rest) for k, (x, w, src, top, look, *rest) in enumerate(rows)]

def _far_side(seed, busy, x0, x1, widths, plain=.25, signs=.58, boards=(None, "board1", "tank", None, "poster", None, None, "tank", "board2"), broken=False):
    """The far side of the road. Most of it borrows pieces of the original wall, never the piece it is
    facing. busy: stretches that must not be cut through. Rows of (x, width, borrowed from or None,
    height, upper storeys, on the roof, sign)."""
    rng = random.Random(seed); ok = [x for x in range(8, END, 8) if not any(a < x < b for a, b in busy)]
    pieces = [(a, b) for a in ok for b in ok if widths[0] <= b - a <= widths[1]]; used, out, x, k, before = [], [], x0, 0, None; hung = 0
    turn = list(PICTURED); rng.shuffle(turn)
    while x < x1:
        src = None
        if rng.random() > plain:
            for _ in range(200):
                a, b = rng.choice(pieces)
                if abs(a - x) > 700 and sum(min(b, q) - max(a, p) > 40 for p, q in used[-9:]) == 0: src = (a, b); break
        w = src[1] - src[0] if src else rng.choice((192, 240, 288)); used.append(src or (0, 0))
        tall = rng.random() < .5                             # about a third fewer of the really tall ones
        look = rng.choice([q for q in (("deco", "office", "tower", "facade0", "facade1", "facade3", "facade4") if tall else ("brick", "brickb", "brickc", "brick")) if q != before]); before = look
        top = rng.randrange(430, 860, 31) if tall else rng.choice((236, 298, 316, 360))
        roof = boards[k % len(boards)]
        sign = None if rng.random() < 1 - signs else (turn[k % len(turn)], rng.choice((1.3, 1.6, 1.9))) if rng.random() < .7 else (rng.choice(LETTERED), 1.5)
        if sign and broken: hung += 1; sign = (*sign, hung % 10 not in (0, 4, 8))
        out.append((x, w, src, top, look, roof, sign, rng.choice((0, 0, 10)))); x += w + rng.choice((0, 0, 0, 14)); k += 1
    return out


def _fewer(rows, is_sign, without, share=.3):
    """Leave out that share of the signs, spread evenly along the street."""
    out, n = [], 0
    for r in rows:
        if is_sign(r):
            n += 1
            if int(n * share + .5) > int((n - 1) * share + .5): r = without(r)
        if r is not None: out.append(r)
    return out

ROOFS, TOWN = _town(1991, _edges(), (206, 236, 292, 316, 346))
TOWN = _fewer(TOWN, lambda r: r[0] == "blade", lambda r: None); TOWN = _fewer(TOWN, lambda r: r[0] in ("poster", "board1", "board2"), lambda r: None)
BUSY = [(a - 4, b + 4) for a, b in WINDOWS] + [(a, b) for a, b, _ in SIGNS] + [(x, x + 48) for x in CAFES] + [(x, x + 64) for x in DOORS + DARK] + [(x - 20, x + 34) for x in ALLEYS]
FAR1 = _fewer(_across(77, BUSY, -420, END + 420, (184, 330)), lambda r: r[6], lambda r: (*r[:6], None, r[7]))
FAR1 = _fewer(FAR1, lambda r: r[5] in ("poster", "board1", "board2"), lambda r: (*r[:5], None, *r[6:]))
ROUND1 = dict(
    wall=[(0, 144), (END, 144)], front=[(0, KERB), (END, KERB)], road=246, reach=(161, 216), art_top=32,
    blocks=[(0, END, 63, 69, 5)] +                                                           # ledge over the shops
           [(a, b, 2, 62, -8) for a, b in WINDOWS] + [(x, x + 48, 28, 50, 3) for x in CAFES] +
           [(a, b, 81, 112, 9) for a, b, _ in SIGNS] + [(x, x + 64, 1, 63, -6) for x in DOORS] + [(x, x + 64, 0, 80, -70) for x in DARK] +
           [(x - 16, x + 8, 30, 112, -26) for x in ALLEYS] + [(x + 8, x + 31, 30, 112, 7) for x in ALLEYS],
    boxes=[], far_side=[], caps=[], shutters=(1680, 2656, 3440), shut=(352, 4752), roofs=ROOFS, across=(-420, END + 420), rails=[],
    city=TOWN,
    # the roadway: near kerb, far kerb, buildings opposite, how much lower the road is; cars, rubbish, graffiti
    street=dict(hedges=HEDGES, kerb=492, far=880, back=968, low=-5, cars=[x - 8 for x in CARS], houses=FAR1, far_lamps=425,
                rubbish=[(x + 32, k % 3 + 1 + 4 * (k % 2)) for k, x in enumerate(TRASH)], tags=[(x + 74, 10) for x in DARK] + [(x + 40, 116) for x in ALLEYS]),
    lit_to=984,
    # art that is really a round thing: middle x, bottom y, then rings of (height from, to, radius)
    cans=[(x + 8, 143, 288 + 12, ((0, 25, 10), (25, 30, 11))) for x in TRASH] + [(x + 8, 150, 296, ((0, 22, 7), (22, 32, 6))) for x in SODA],
    # the original's foreground layer, moved to the kerb: left, right, top, where, size, shape
    kerb=[(ART + 54, ART + 64, 55, x + 59, 1, "round") for x in LAMPS] + [(ART, ART + 56, 32, x + 28, 1, "flat") for x in LAMPS] +
         [(x - 8, x + 16, 184, x + 4, .62, "round") for x in HYDRANTS] +
         [(x - 10, x + 40, 120, x + 15, .8, "flat") for x in SIGNPOSTS],
    glow=[(a, b, 81, 112, c, .4) for a, b, c in SIGNS] + [(a, b, 2, 62, ORANGE, .3) for a, b in WINDOWS],
    lamps=[(x + 8, 196, KERB * 2 + 6, 0, -1, 0, 1, .86, .55, 34000) for x in LAMPS],
    light="round1", ambient=(.19, .23, .31), gain=1.7, gloss=.95, tone=(-.13, -.07, .38), ground=(.10, .36, .34), walls=(.22, .20, .22),
    sky=(2, 4, 12), fog=(3, 7, 12), fog_at=(420, 1800), skyline=True)


# ---- round 2: the back streets. The same wall comes round every 3072
def _twice(*xs): return tuple(x + k for k in (0, 3072) for x in xs if x + k < END - 20)
PILLARS = _twice(48, 448, 768, 1136, 1504, 1904, 2304, 2384, 2704, 3072)
GATES, PANES = _twice(1312, 1680, 2880), _twice(530, 658, 1586, 1810)
LEDGES = [(a + k, min(END, b + k), h) for k in (0, 3072) for a, b, h in ((80, 448, 37), (792, 1136, 37), (1928, 2304, 27), (2328, 2704, 41), (2728, 2880, 27), (2960, 3072, 27)) if a + k < END]
MESH = [(a + k, min(END, b + k), h) for k in (0, 3072) for a, b, h in ((792, 1136, 49), (2408, 2704, 55)) if a + k < END]
EDGES2 = [-90, 60, 460, 780, 1148, 1516, 1916, 2400, 2716, 3084, 3532, 3852, 4220, 4588, 4988, END]
OPEN2 = [(a - 12, b + 12) for a, b, _ in MESH]              # low walls with a fence on top: the street crosses open ground here, like a bridge
LAMPS2 = tuple(range(300, END, 440))
OUT2 = (0, 2, 5, 6, 8, 11, 12, 14)                          # of every fifteen lamps, these have gone out: over half
DEAD2 = tuple(x for i, x in enumerate(LAMPS2) if i % 15 in OUT2)
PIPES2 = [(x + k, low, how) for k in (0, 3072) for x, low, how in ((33, 0, "whole"), (427, 66, "broken"), (1489, 0, "whole"), (1667, 0, "whole"), (2357, 66, "bent")) if x + k < END]
# the flat drawings of those pipes give way to clean wall from nearby: rows, column, taken from
PATCH2 = [(4, r, c + k + i, d + i) for k in (0, 384) for r, c, n, d in ((18, 3, 3, 233), (11, 52, 3, 48), (18, 185, 3, 181), (18, 207, 3, 235), (18, 294, 4, 234)) for i in range(n)]
ROOFS2, TOWN2 = _town(1992, EDGES2, (296, 374, 452), .42, None, OPEN2, .5, ruins.stuff)
ROUND2 = dict(
    wall=[(0, 144), (END, 144)], front=[(0, KERB), (END, KERB)], road=246, reach=(161, 216), art_top=32,
    blocks=[(a, b, h, h + 11, 5) for a, b, h in LEDGES] + [(a, b, h, 112, 1) for a, b, h in MESH] + [(x, x + 44, 40, 112, -9) for x in PANES] +
           [(x + 6, x + 74, 16, 112, -8) for x in GATES] + [(x, x + 24, 0, 112, 16) for x in PILLARS],
    boxes=[(x, x + 80, 128, 157, 0) for x in GATES], far_side=[], caps=[], roofs=ROOFS2, across=(-420, END + 420), rails=[], city=TOWN2,
    street=dict(hedges=(), kerb=492, far=880, back=968, low=-5, cars=(1400, 3300, 4600), paint=("burnt", "moss", "wine"), far_cars=((560, "wine"), (1900, "smash"), (2900, "blue"), (4100, "moss"), (5000, "burnt")), gaps=OPEN2, far_lamps=520, posts=LAMPS2, dead=DEAD2,
                rubbish=[(x + 34, k % 7 + 1) for k, x in enumerate(PILLARS)], tags=(),
                houses=_across(78, [(x - 2, x + 26) for x in PILLARS] + [(x - 8, x + 88) for x in GATES] + [(x - 6, x + 50) for x in PANES] + [(a - 30, b + 30) for a, b, _ in MESH], -420, END + 420, (200, 380), .12, .28, (None, "tank", None, None, "board1_x", "tank", None, None, "poster", None, "tank"), True, ruins=ruins.stuff)),
    ruins=dict(piers=PILLARS, pipes=PIPES2), patched=PATCH2, drip=True,
    open=MESH, beyond=dict(rows=(30, 86), z=-620, size=4.4, low=8, span=(-900, END + 900)), poster=True,
    lit_to=984, lamps=[(x, 196, KERB * 2 + 4, 0, -1, 0, 1, .80, .50, 38000) for x in LAMPS2 if x not in DEAD2] + [(x + 40, 118, 316, 0, -1, 0, 1, .55, .25, 5200) for x in GATES],
    light="round2", ambient=(.24, .25, .35), gain=1.7, dusk=True, gloss=.8, ground=(.16, .30, .34), walls=(.20, .16, .22),
    sky=(1, 1, 4), fog=(9, 5, 17), fog_at=(420, 1800), skyline=True)

# ---- round 3: the beachfront. The sea on your side, a promenade, a park and the city behind the fence
def _every(n, *xs): return tuple(x + k for k in range(0, END, n) for x in xs if x + k < END - 20)
PALMS3 = _every(1536, 648, 696, 792, 920, 968, 1032, 1352, 1464)
LAMPS3 = tuple(range(-1230, END + 1300, 410))
ROUND3 = dict(
    wall=[(0, 144), (END, 144)], front=[(0, KERB), (END, KERB)], road=KERB, reach=(161, 216), art_top=32,
    blocks=[(0, END, 0, 8, 0)], boxes=[], far_side=[], caps=[], roofs=(), across=(-1300, END + 1300), rails=[], city=(), scene="beach",
    open=[(0, END, 8)], palms=PALMS3, posts=LAMPS3, huts=(1130, 2700, 4180), pier=3000,
    beyond=dict(rows=(32, 97), z=-640, size=4.2, low=0, span=(-1900, END + 1900), cut=True, pop=(0, 80, 35, 120, 0, 60, 100)),
    sea=dict(y=1.2, shore=414), rain=True, hide=(0x4E,), lit_to=984,
    lamps=[(x, 140, 262 + s * 17, 0, -1, 0, 1, .82, .52, 15000) for x in LAMPS3 for s in (-1, 1)] + [(x, 330, 560, 0, 0, -1, .55, .68, 1, 5200) for x in range(0, END, 420)],
    light="round3", ambient=(.44, .47, .58), gain=2.1, gloss=.27, ground=(.36, .28, .28), walls=(.10, .14, .14),
    sky=(3, 4, 20), fog=(10, 16, 34), fog_at=(700, 3400), skyline=True)


# ---- round 4: a very long bridge, high over the water
HOLES4 = ((-10, 352, -10, 448), (1672, 1760, 1652, 1856), (2248, 2304, 2228, 2400), (2504, 2560, 2484, 2656), (2760, 3424, 2740, 3520), (4744, 4832, 4724, 4928), (5320, END, 5300, END))
LAMPS4 = tuple(range(-1000, END + 1200, 400))
GLOW4 = (64, 192, 320, 1728, 2240, 2752, 2880, 3008, 3136, 3264, 3392, 4800, 5312)
ROUND4 = dict(
    wall=[(0, 160), (END, 160)], front=[(0, 240), (END, 240)], road=240, reach=(161, 216), art_top=32,
    blocks=[(0, END, 32, 128, -14)], boxes=[], far_side=[], caps=[], roofs=(), across=(-1500, END + 1500), rails=[], city=(), scene="bridge",
    open=[(0, END, 32)], holes=HOLES4, trusses=((0, 400), (2437, 3472)), towers=(1250, 3050, 4850), signs=(1960, 4200),
    cars=(("blue", 1500, 800, -1), ("smash", 2350, 620, 1), ("burnt", 3600, 760, -1), ("cab", 4450, 800, -1), ("wine", 700, 590, 1), ("moss", 5000, 600, 1)), cones=(2040, 3560),
    beyond=[dict(rows=(32, 118), z=-2900, size=12, low=-420 - 21 * 12, span=(-7600, END + 7600), cut=True), dict(rows=(32, 118), z=3500, size=12, low=-420 - 21 * 12, span=(-7600, END + 7600), cut=True)],
    sea=dict(y=-420, shore=None), lit_to=984,
    lamps=[(x, 196, z, 0, -1, 0, .96, .92, .78, 25000) for x in LAMPS4 for z in (440, 545)],
    glow=[(x - 26, x + 26, 2, 22, ORANGE, 1.6) for x in GLOW4],
    light="round4", ambient=(.21, .21, .32), gain=1.7, gloss=0, ground=(.30, .30, .32), walls=(.20, .26, .26),
    sky=(3, 3, 18), fog=(14, 12, 24), fog_at=(1100, 5600), skyline=True)

# ---- round 5: the ship. A long side deck, partly under a roof, the harbour burning across the water
ROOFED5 = ((0, 2368), (4352, 4992))
WINDOWS5 = tuple((160 + k * 256, 233 + k * 256) for k in range(5)) + tuple((1600 + k * 96, 1673 + k * 96) for k in range(8)) + ((4576, 4649), (4672, 4745), (4768, 4849), (4880, 4961))
LAMPS5 = tuple(range(-320, END + 400, 256))
ROUND5 = dict(
    wall=[(0, 147), (END, 147)], front=[(0, 235), (END, 235)], road=290, reach=(161, 216), art_top=32,
    blocks=[], boxes=[], far_side=[], caps=[], roofs=(), across=(-500, END + 420), rails=[], city=(), scene="ship",
    open=[(0, END, 0)], roofed=ROOFED5, windows=WINDOWS5, cleared=((4, 14, 2888, 3128), (4, 14, 3896, 4136)), boats=(2905, 3912), boats2=(2520, 3420, 5080),
    posts=tuple(range(60, END, 290)), funnels=(1450, 2650, 3750), masts=(500, 5000), bridge=(4300, 4950), craft=((1500, -400), (2700, -900), (3600, -300), (5200, -700)),
    harbour=(-4400, END + 4400),
    sea=dict(y=-150, shore=None, burn=2), lit_to=640,
    lamps=[(x, 120, 400, 0, -1, 0, 1, .82, .58, 11500) if any(a <= x < b for a, b in ROOFED5) else (x, 104, 624, 0, -.45, -.9, 1, .84, .55, 30000) for x in LAMPS5],
    light="round5", ambient=(.30, .27, .34), gain=1.7, gloss=.30, ground=(.40, .28, .16), walls=(.20, .30, .30),
    sky=(14, 3, 8), fog=(40, 9, 8), fog_at=(1500, 6400), skyline=True)

# ---- round 6: the factory. Fences and stamping presses, a hall full of machines on both sides
PRESSES6 = (240, 1776, 2576, 3632, 4464, 4720, 4848)
LAMPS6 = tuple(range(20, END, 384))
# conveyor belts: left end and length at the fence, and lanes as (from row, to row, which way it carries you).
# They lie slanted, like everything on this floor: one step right for each step towards you.
BELTS6 = ((983, 112, ((160, 320, -1),)), (2359, 112, ((160, 320, 1),)), (2775, 208, ((160, 192, 1), (192, 320, -1))), (3735, 112, ((160, 320, -1),)), (4151, 208, ((160, 320, 1),)))
# the flat channels drawn under the presses give way to plain floor: ours have a real bed
PATCH6 = [(24, 30, p // 8 + i, 250 + i) for p in PRESSES6 for i in range(-1, 21) if p // 8 + i < END // 8]
ROUND6 = dict(
    wall=[(0, 160)] + [q for p in PRESSES6 for q in ((p, 160), (p, 192), (p + 80, 192), (p + 80, 160))] + [(END, 160)], front=[(0, 240), (END, 240)], road=240, reach=(161, 216), art_top=32,
    blocks=[], boxes=[], far_side=[], caps=[], roofs=(), across=(-260, END + 260), rails=[], city=(), scene="factory",
    open=[(0, END, 0)], holes=True, presses=PRESSES6, belts=BELTS6, patched=PATCH6, cranes=(700, 2100, 3300, 4600),
    kerbs=tuple((max(0, a + 90), b - 52) for a, b in zip((-90,) + PRESSES6, PRESSES6 + (END + 52,)) if b - a > 150),
    beyond=[dict(rows=(64, 160), z=-242, size=2, low=0, span=(-260, END + 256), shade=1.0), dict(rows=(32, 64), z=2, size=1, low=97, span=(-256, END + 256), shade=1.0)],
    lit_to=700,
    lamps=[(x, 236, 432, 0, -1, 0, .84, .90, 1, 52000) for x in LAMPS6] + [(x + 190, 250, 190, 0, -1, 0, 1, .66, .36, 42000) for x in LAMPS6] + [(p + 40, 160, 500, 0, -.6, .5, 1, .25, .18, 5200) for p in PRESSES6],
    light="round6", ambient=(.26, .26, .36), gain=1.7, gloss=.22, ground=(.24, .24, .34), walls=(.22, .20, .20),
    sky=(5, 5, 12), fog=(12, 10, 18), fog_at=(900, 3600), skyline=False)

# Round 7: a freight elevator on the outside of the last tower. The original draws it slanted, so it really
# is a slanted platform here. The lift stands still and everything round it (k.moving) comes down.
ROUND7 = dict(
    wall=[(670, 213), (834, 131), (1088, 131)], front=[(670, 213), (928, 213), (1092, 131)], road=0, reach=(139, 200), art_top=32,
    blocks=[], boxes=[], far_side=[], caps=[], roofs=(), across=(670, 1090), rails=[], city=(), scene="tower",
    holes=True, see_through=True, cleared=[(0, 60, 0, 1280)], hide=(0x50, 0x51, 0x52), lift=1296, doors=(16, 272, 528, 784, 1040, 1296),
    lamps=[(852, 150, 284, .3, -.9, .3, .86, .94, 1, 26000), (1064, 150, 280, -.3, -.9, .3, .86, .94, 1, 26000), (700, 150, 408, .5, -.8, 0, 1, .84, .6, 22000), (916, 60, 420, 0, -.2, -1, 1, .5, .3, 5000)],
    light="round7", ambient=(.38, .39, .48), gain=1.6, gloss=0, ground=(.22, .18, .14), walls=(.16, .2, .2),
    sky=(4, 5, 18), fog=(12, 14, 34), fog_at=(1500, 4600), skyline=True)

# The wall between round 8's gallery and Mr. X's room: just past where the original holds you until the last fight is won.
DOOR8 = 112                                                  # how tall its double door is
gate8 = lambda z: 526 - (z - 326) * .06                      # where it stands
# Round 8: the syndicate's headquarters, played from right to left: a long red gallery, then Mr. X's room.
PILLARS8 = (592, 1296, 2048, 2832, 3104, 3296, 3584, 4064, 4352, 4688, 4816, 5104)
WINDOWS8 = (1376, 1600, 1824, 2368, 2896, 3648, 3856, 4448)
PANELS8 = ((622, 706), (726, 778), (798, 882), (902, 986), (1006, 1090), (1110, 1162), (1182, 1266), (1318, 1354), (1542, 1578), (1766, 1802), (1990, 2026), (2078, 2162), (2182, 2266), (2286, 2346), (2534, 2594), (2614, 2698), (2718, 2802),
           (3166, 3234), (3326, 3362), (3422, 3458), (3518, 3554), (4094, 4130), (4190, 4226), (4286, 4322), (4382, 4418), (4622, 4658), (4718, 4786), (4846, 4882), (4942, 4978), (5038, 5074))
SCONCES8 = (664, 840, 1048, 1224, 2120, 2760, 3136, 3264, 3392, 3488, 3824, 4160, 4256, 4912, 5008)
CROWNS8 = (760, 1080, 1400, 1720, 2050, 2370, 2690, 3010, 3330, 3650, 3970, 4290, 4610, 4930)       # chandeliers
ROUND8 = dict(
    wall=[(100, 154), (526, 154), (526, 164), (5120, 164)], front=[(100, 224), (5120, 224)], road=224, reach=(170, 216), art_top=32,
    blocks=[(a, b, 15, 126, -4) for a, b in PANELS8] + [(x + 49, x + 111, 39, 101, -14) for x in WINDOWS8], boxes=[], far_side=[], caps=[], roofs=(), across=(100, 5120), rails=[], city=(), scene="palace",
    street=dict(houses=((577, 0, (577, 5120), 0),), back=600), see_through=True, cleared=[(0, 60, 480, 576), (0, 60, 0, 128), (11, 21, 256, 320)], leaves=((gate8(352), 352), (gate8(576), 576)),
    pillars=PILLARS8, windows=WINDOWS8, sconces=SCONCES8, crowns=CROWNS8, pedestals=(944, 2220, 2652, 3196, 4752),
    beyond=[dict(rows=rows, cols=cols, z=z, size=11, low=low, span=(-4200, 9400), shade=1.7, **far) for z, far in ((-1200, dict(always=True)), (1900, {}))
            for rows, cols, low, far in (((50, 137), (640, 896), -498, far), ((50, 52), (700, 702), 458, dict(far, top=2600)), ((141, 143), (700, 702), -2200, dict(far, top=-497)))],
    lit_to=780,
    lamps=[(x, 150, 460, 0, 0, 0, 1, .82, .60, 6200) for x in CROWNS8] + [(x, 112, 354, 0, 0, 0, 1, .68, .34, 5200) for x in SCONCES8] + [(290, 190, 520, 0, 0, 0, 1, .86, .66, 22000), (290, 90, 330, 0, 0, 1, .7, .95, 1, 9000), (150, 110, 340, 0, 0, 0, 1, .7, .4, 6000), (430, 110, 340, 0, 0, 0, 1, .7, .4, 6000), (132, 30, 536, 0, 0, 0, 1, .5, .2, 9000)],
    light="round8", near_glow=349, ambient=(.25, .22, .25), gain=1.6, gloss=.34, ground=(.30, .07, .06), walls=(.34, .08, .06),
    sky=(6, 2, 6), fog=(16, 5, 8), fog_at=(1300, 5200), skyline=False)

LEVELS = {0: ROUND1, 1: ROUND2, 2: ROUND3, 3: ROUND4, 4: ROUND5, 5: ROUND6, 6: ROUND7, 7: ROUND8}


def plain(rnd, floor, width):
    """Rounds without their own entry yet: the original wall stood up behind a flat street, with the
    far layer behind it wherever the wall is see-through."""
    y = floor - 16
    return dict(wall=[(0, y), (width, y)], front=[(0, y + 88), (width, y + 88)], reach=(floor + 1, floor + 56), art_top=32,
                blocks=[], boxes=[], far_side=[], caps=[], see_through=True, backdrop=True, road=y + 96,
                sky=(3, 6, 16), fog=(3, 5, 12), fog_at=(500, 1700), skyline=False)
