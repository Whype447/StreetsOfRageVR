"""Our own pictures on flat panels: the controls and how-it-works pages of the pause menu, and the card that says
what a trigger would do with the thing you point at. All drawn from plain shapes, in the colours of the game's own
status bar. One unit is one pixel of the menu; y goes up."""
import math
import font

INK, PANEL, GOLD = (1.0, 1.0, 1.0), (.045, .045, .06), (.99, .86, .10)
RED, BLOOD, YELLOW = (.86, .10, .06), (.75, .02, .02), (1.0, .82, .10)
SHELL, SHADE, DIM = (.24, .24, .30), (.15, .15, .19), (.62, .64, .72)


# ---------------- shapes
def quad(a, b, c, d, col, al=1.0): return [(p[0], p[1], 0, *col, al) for p in (a, b, c, d)]
def box(x0, y0, x1, y1, col, al=1.0): return quad((x0, y0), (x1, y0), (x1, y1), (x0, y1), col, al)


def disc(x, y, r, col, al=1.0, n=20, r0=0.0):
    out = []
    for i in range(n):
        p, q = i * math.tau / n, (i + 1) * math.tau / n
        out += quad((x + math.cos(p) * r0, y + math.sin(p) * r0), (x + math.cos(p) * r, y + math.sin(p) * r),
                    (x + math.cos(q) * r, y + math.sin(q) * r), (x + math.cos(q) * r0, y + math.sin(q) * r0), col, al)
    return out


def line(x0, y0, x1, y1, col, wide=1.0, al=1.0):
    n = math.hypot(x1 - x0, y1 - y0) or 1; u, v = -(y1 - y0) / n * wide / 2, (x1 - x0) / n * wide / 2
    return quad((x0 + u, y0 + v), (x1 + u, y1 + v), (x1 - u, y1 - v), (x0 - u, y0 - v), col, al)


def text(x, y, words, col=INK, size=1.0, align="left"):
    """y: the top of the letters."""
    wide = (len(words) * 8 - 3) * size; x -= wide / 2 if align == "centre" else wide if align == "right" else 0
    out = []
    for a, b, c, d in font.strokes(0, 0, words): out += box(x + a * size, y - d * size, x + c * size, y - b * size, col)
    return out


def frame(x0, y0, x1, y1, al=.93):
    """A box like the one round your score: gold edge, black inside."""
    return box(x0 - 3, y0 - 3, x1 + 3, y1 + 3, (0, 0, 0), al) + box(x0 - 2, y0 - 2, x1 + 2, y1 + 2, GOLD) + box(x0, y0, x1, y1, PANEL, al)


def star(x, y, r, col, core):
    out = []
    for ring, c in ((1.0, col), (.55, core)):
        for i in range(12):
            a = i * math.tau / 12; reach = r * ring * (1.0 if i % 2 else .68)
            out += quad((x, y), (x + math.cos(a - .27) * r * ring * .42, y + math.sin(a - .27) * r * ring * .42),
                        (x + math.cos(a) * reach, y + math.sin(a) * reach), (x + math.cos(a + .27) * r * ring * .42, y + math.sin(a + .27) * r * ring * .42), c)
    return out


def arrow(x, y, ux, uy, col, s=1.0):
    vx, vy = -uy, ux; at = lambda f, w: (x + (ux * f + vx * w) * s, y + (uy * f + vy * w) * s)
    return quad(at(7, 0), at(0, 6), at(0, -6), at(7, 0), col) + quad(at(0, 2.4), at(0, -2.4), at(-6, -2.4), at(-6, 2.4), col)


def fist(x, y, r, col, al=1.0):
    out = []
    for k in range(4): out += box(x + r * (-.50 + .26 * k), y + r * .06, x + r * (-.28 + .26 * k), y + r * .46, col, al)
    return out + box(x - r * .50, y - r * .36, x + r * .50, y - r * .01, col, al) + box(x - r * .30, y - r * .58, x + r * .30, y - r * .38, col, al)


def circle(x, y, r, col):
    return disc(x, y, r, col, .22) + disc(x, y, r, col, 1.0, r0=r * .80) + fist(x, y, r * .85, col)


def person(x, y, edge=None):
    """A brawler 44 units tall, feet at y. edge: the colour of the line round them."""
    parts = ((-5, 34, 5, 44), (-9, 20, 9, 34), (-13, 22, -9, 32), (9, 22, 13, 32), (-8, 0, -2, 20), (2, 0, 8, 20))
    out = []
    if edge:
        for a, b, c, d in parts: out += box(x + a - 2, y + b - 2, x + c + 2, y + d + 2, edge)
    for k, (a, b, c, d) in enumerate(parts): out += box(x + a, y + b, x + c, y + d, (.86, .58, .40) if k in (0, 2, 3) else (.20, .34, .62) if k == 1 else (.28, .30, .44))
    return out


def shield(x, y, r, col):
    return quad((x - r, y + r), (x + r, y + r), (x + r, y), (x - r, y), col) + quad((x - r, y), (x + r, y), (x, y - r * 1.2), (x, y - r * 1.2), col)


def chip(x, y, label, col=INK):
    """A button's name in a lozenge; x: its left. Returns the shapes and its width."""
    w = len(label) * 8 + 7
    return box(x + 2, y - 7, x + w - 2, y + 7, col) + box(x, y - 5, x + w, y + 5, col) + text(x + 4, y + 3.5, label, PANEL), w


# ---------------- the card in the street
NAMES = {0x08: "KNIFE", 0x09: "BOTTLE", 0x109: "BROKEN BOTTLE", 0x0A: "BASEBALL BAT", 0x0B: "LEAD PIPE", 0x0C: "PEPPER",
         0x3F: "MONEY", 0x40: "GOLD", 0x47: "BEEF", 0x48: "FOOD", 0x4B: "APPLE", 0x4C: "EXTRA LIFE"}


def card(kind, actions):
    """actions: (button, word) pairs. Centred on 0, its foot at 0."""
    name = NAMES.get(kind, "ITEM")
    chips = [(b, w, len(b) * 8 + 7 + 5 + len(w) * 8) for b, w in actions]
    wide = max(len(name) * 8, sum(c[2] for c in chips) + 10 * (len(chips) - 1)) + 16
    out = frame(-wide / 2, 8, wide / 2, 46) + text(0, 41, name, GOLD, align="centre") + box(-wide / 2 + 6, 28, wide / 2 - 6, 29.5, RED)
    x = -(sum(c[2] for c in chips) + 10 * (len(chips) - 1)) / 2
    for b, w, span in chips:
        shapes, used = chip(x, 18, b, GOLD if b in ("RT", "LT") else INK); out += shapes + text(x + used + 5, 21.5, w); x += span + 10
    return out + quad((-7, 5), (7, 5), (0, -3), (0, -3), GOLD)          # the point, down to the thing


# ---------------- the pages
def pages(vr):
    return ("CONTROLS", "ON THE STREET", "OPTIONS") + (("COMBAT ASSIST", "COMBO & BLOCK") if vr else ())


def _pad(x, y, right):
    """A headset controller seen from the front: grip body, round face, trigger above."""
    s = 1 if right else -1
    out = quad((x - 15, y - 2), (x + 15, y - 2), (x + 11 + s * 4, y - 56), (x - 11 + s * 4, y - 56), SHADE)
    out += box(x - 12, y + 22, x + 12, y + 35, GOLD) + disc(x, y, 28, SHELL) + disc(x, y, 28, DIM, r0=26.5)
    out += disc(x - s * 8, y + 5, 10, SHADE) + disc(x - s * 8, y + 5, 6, DIM)                  # stick
    out += disc(x + s * 14, y - 6, 5.5, INK) + disc(x + s * 8, y + 13, 5.5, INK)                 # two buttons
    out += box(x - s * 17, y - 40, x - s * 11, y - 14, RED)                                     # grip
    out += text(x + s * 14, y - 2.5, "A" if right else "X", PANEL, align="centre") + text(x + s * 8, y + 16.5, "B" if right else "Y", PANEL, align="centre")
    return out


def _callout(x0, y0, x1, label, sub=None, right=False):
    """A leader line from a part to its words."""
    out = line(x0, y0, x1, y0, DIM, 1.2) + disc(x0, y0, 2.2, GOLD)
    tx, align = (x1 + 4, "left") if right else (x1 - 4, "right")
    out += text(tx, y0 + 4, label, INK, align=align)
    if sub: out += text(tx, y0 - 6, sub, DIM, .75, align)
    return out


def _controls(vr):
    out = []
    if vr:
        for right in (False, True):
            s, x = (1, 46) if right else (-1, -46)
            out += _pad(x, 20, right)
            rows = ((x + s * 11, 49, "TRIGGER", "USE / PUNCH"), (x + s * 8, 33, "B" if right else "Y", "SPECIAL" if right else "PAUSE"),
                    (x - s * 8, 25, "TURN" if right else "WALK", "CLICK: VIEW" if right else "CLICK: CENTRE"),
                    (x + s * 14, 14, "A" if right else "X", "JUMP" if right else None), (x - s * 14, -7, "GRIP", "DROP / THROW"))
            for (px, py, label, sub), ly in zip(rows, (66, 42, 18, -6, -30)):
                if label == "X": continue
                out += line(px, py, x + s * 34, ly, DIM, 1.2) + _callout(x + s * 34, ly, x + s * 38, label, sub, right) + disc(px, py, 2.2, GOLD)
        out += box(-150, -50, 150, -48.5, RED)
        out += fist(-116, -66, 18, GOLD) + text(-100, -61, "SWING YOUR FISTS: PUNCH")
        out += text(0, -80, "GAMEPAD: X PUNCH  A JUMP  B SPECIAL", DIM, .8, "centre")
        return out
    def key(x, y, label, w=18):
        return box(x - w / 2, y - 9, x + w / 2, y + 9, DIM) + box(x - w / 2 + 1.5, y - 6, x + w / 2 - 1.5, y + 7.5, SHELL) + text(x, y + 4, label, align="centre")
    out += key(-120, 58, "W") + key(-140, 38, "A") + key(-120, 38, "S") + key(-100, 38, "D") + text(-82, 51, "WALK", GOLD)
    out += disc(44, 48, 15, SHELL) + box(43, 48, 45, 63, DIM) + box(29, 47, 59, 49, DIM) + text(66, 56, "MOUSE: LOOK", GOLD) + text(66, 44, "CLICK: PUNCH")
    for i, (label, w, what) in enumerate((("SPACE", 48, "JUMP"), ("E", 18, "SPECIAL"), ("Q", 18, "TURN AROUND"), ("V", 18, "NEXT VIEW"), ("ESC", 32, "PAUSE"))):
        y = 10 - i * 21; out += key(-110, y, label, w) + text(-78, y + 4, what)
    out += text(20, 10, "GAMEPAD", GOLD)
    for i, t in enumerate(("X: PUNCH", "A: JUMP", "B: SPECIAL", "R3: VIEW", "START: PAUSE")): out += text(20, -5 - i * 14, t, INK, .9)
    return out


def _street(vr):
    rows = [(lambda y: star(-118, y, 13, BLOOD, (1.0, .4, .3)), "RED BANG: YOU'RE STUNNED"),
            (lambda y: star(-118, y, 13, YELLOW, INK), "YELLOW BANG: HIT LANDED")]
    if vr:
        rows += [(lambda y: box(-132, y - 11, -104, y + 11, SHADE) + box(-132, y - 11, -124, y + 11, RED), "RED SIDE: TURN THERE"),
                 (lambda y: fist(-125, y, 14, GOLD) + fist(-110, y, 14, GOLD), "WALK INTO FOES: GRAB"),
                 (lambda y: fist(-118, y, 17, INK), "PUNCH WHILE GRABBING: KNEE"),
                 (lambda y: chip(-130, y, "RT", GOLD)[0], "POINT, TRIGGER: TAKE"),
                 (lambda y: chip(-132, y, "GRIP", INK)[0], "SWING, LET GO: THROW")]
    else:
        rows += [(lambda y: fist(-125, y, 14, GOLD) + fist(-110, y, 14, GOLD), "WALK INTO FOES: GRAB"),
                 (lambda y: fist(-118, y, 17, INK), "PUNCH OVER ITEMS: TAKE")]
    out = []
    for i, (icon, words) in enumerate(rows):
        y = 68 - i * 24; out += icon(y) + text(-84, y + 4, words)
    return out


def _options(vr):
    rows = [("BIGGER PUNCH HITBOX", "EASIER HITS"), ("PICK-UP ICON", "SHOWS ITEM IN REACH"), ("ENEMY MAP", "WHERE THEY ARE"),
            ("WALK BACK", "REVISIT THE STREET"), ("FPS VR SPAWNS", "FOES START FURTHER")]
    if vr: rows += [("TELEPORT", "AIM, LET GO"), ("VIGNETTE", "LESS MOTION SICKNESS"), ("PASSTHROUGH", "SEE YOUR ROOM")]
    else: rows = rows[:4]
    out = []
    for i, (name, what) in enumerate(rows):
        y = 72 - i * 20
        out += box(-152, y - 8, 152, y + 10, SHADE, .8 if i % 2 == 0 else .35) + text(-146, y + 4, name, GOLD, .9) + text(146, y + 4, what, INK, .9, "right")
    return out


def _assist():
    out = []
    for x, edge, mark, a, b in ((-105, INK, True, "PUNCH CIRCLE:", "FLY THERE"), (0, INK, False, "CLOSE:", "PUNCH NORMALLY"), (105, RED, False, "RED LINE:", "OUT OF BOUNDS")):
        out += box(x - 46, -12, x + 46, 70, SHADE, .8) + person(x, -2, edge) + (circle(x, 24, 13, INK) if mark else [])
        out += text(x, -22, a, GOLD, .8, "centre") + text(x, -34, b, INK, .8, "centre")
    return out + text(0, -58, "LOOK AT AN ENEMY", INK, 1.2, "centre")


def _combo():
    out = box(-152, 12, -60, 78, SHADE, .8) + person(-106, 20) + circle(-106, 44, 15, YELLOW) + text(-106, 2, "1. LAND PUNCH", INK, .8, "centre")
    out += box(-56, 12, 152, 78, SHADE, .8)
    for x, ux, uy, name in ((-30, -1, 0, "LEFT"), (22, 0, 1, "UPPERCUT"), (74, 0, 0, "STRAIGHT"), (126, 1, 0, "RIGHT")):
        out += disc(x, 50, 17, PANEL) + disc(x, 50, 17, YELLOW, r0=14) + (arrow(x, 50, ux, uy, YELLOW, 1.2) if ux or uy else fist(x, 50, 17, YELLOW)) + text(x, 24, name, INK, .68, "centre")
    out += text(48, 2, "2. ANSWER 3 CALLS", INK, .8, "centre")
    out += disc(-128, -18, 10, INK, r0=8) + line(-128, -18, -128, -11, INK, 2) + line(-128, -18, -122, -18, INK, 2) + text(-108, -14, "1.8 SECONDS EACH")
    out += shield(-128, -40, 10, GOLD) + text(-108, -36, "ATTACKED: ONLY HANDS UP")
    out += arrow(-128, -60, 1, 0, YELLOW, .8) + text(-108, -58, "FINISH: NEXT ENEMY")
    out += line(-135, -88, -121, -74, RED, 4) + line(-135, -74, -121, -88, RED, 4) + text(-108, -79, "MISS: 5 SECOND BREAK")
    return out


def chooser(at):
    """Asked once, before your first game in the headset: which way to fight. at: the panel picked out."""
    out = frame(-232, -132, 232, 132, .97) + box(-232, 106, 232, 132, (.10, .10, .16)) + box(-232, 104, 232, 106, RED)
    out += text(0, 126, "HOW DO YOU WANT TO FIGHT?", GOLD, 1.6, "centre")
    panels = (("CLASSIC CONTROLS", ("PUNCH, GRAB, JUMP", "JUST LIKE THE", "ORIGINAL GAME")),
              ("COMBAT ASSIST", ("LOOK AT AN ENEMY", "TOO FAR AWAY? YOUR", "PUNCH TAKES YOU THERE")),
              ("COMBO & BLOCK", ("LAND A PUNCH, THEN", "ANSWER THE CALLS.", "ATTACKED? HANDS UP")))
    for i, (name, words) in enumerate(panels):
        x, on = (i - 1) * 152, i == at
        if on: out += box(x - 74, -75, x + 74, 95, GOLD)
        out += box(x - 71, -72, x + 71, 92, SHADE if on else (.09, .09, .12))
        out += text(x, 84, name, GOLD if on else INK, 1.0, "centre")
        if i == 0: out += fist(x - 22, 36, 38, GOLD) + fist(x + 22, 36, 38, GOLD)
        elif i == 1: out += person(x, 14, INK) + circle(x, 40, 14, INK)
        else:
            out += person(x, 14) + circle(x, 40, 13, YELLOW) + arrow(x - 34, 40, -1, 0, YELLOW, 1.2) + arrow(x + 34, 40, 1, 0, YELLOW, 1.2) + shield(x + 54, 24, 9, GOLD)
        for k, t in enumerate(words): out += text(x, -10 - k * 15, t, INK, .75, "centre")
    out += box(-48, 94, 48, 103, RED) + text(0, 102, "RECOMMENDED", INK, .85, "centre")
    out += text(0, -84, "ONLY APPLIES TO FIRST PERSON VR", GOLD, 1.0, "centre")
    out += text(0, -102, "STICK: CHOOSE     A OR TRIGGER: SELECT", INK, .85, "centre")
    return out + text(0, -116, "CHANGE IT LATER: PAUSE > VR CONTROLS", DIM, .8, "centre")


def page(tab, vr):
    """Everything on one page of the guide, and the frame round it."""
    names = pages(vr); name = names[tab % len(names)]
    out = frame(-170, -120, 170, 112, .97) + box(-170, 88, 170, 112, (.10, .10, .16)) + box(-170, 86, 170, 88, RED)
    out += text(0, 106, name, GOLD, 1.5, "centre")
    out += dict(CONTROLS=_controls, **{"ON THE STREET": _street, "OPTIONS": _options}, **{"COMBAT ASSIST": lambda v: _assist(), "COMBO & BLOCK": lambda v: _combo()})[name](vr)
    out += box(-170, -98, 170, -96.5, SHADE)
    out += arrow(-150, -108, -1, 0, GOLD, .8) + arrow(150, -108, 1, 0, GOLD, .8)
    out += text(0, -104, f"{tab % len(names) + 1} OF {len(names)}    LEFT/RIGHT: PAGE   B: BACK" if vr else f"{tab % len(names) + 1} OF {len(names)}    LEFT/RIGHT: PAGE   ESC: BACK", DIM, .8, "centre")
    return out
