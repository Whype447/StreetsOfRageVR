"""Combat assist in the headset: whom you look at, which punch your fists just threw, and the marks
drawn on the one you picked. The rules are in combat.py."""
import math
import numpy as np
import solid
from render import ZS, translate, turn_y
from combat import OFF, LOCK, COMBO, ANSWER, FINISHABLE, BLOWS, PAUSE
import guide

WHITE, RED, YELLOW = (1.0, 1.0, 1.0), (1.0, .10, .06), (1.0, .82, .10)
GOLD, RED_BRIGHT = (1.0, .84, .12), (1.0, .18, .10)
LOOK = math.radians(13)             # how near the middle of your sight someone must be
SWING = 1.3                         # metres a second that make a swing
HARD = 1.8                          # ...and that make one in the wrong direction count against you
SETTLE = .10                        # seconds a swing is followed before it is judged


def height(g, t):
    """How tall their picture stands, in game pixels."""
    return max(36.0, min(80.0, t.ground - (min(q[1] for q in t.pieces) + g.cam[1]) - t.height))


def looked_at(g, eye, ahead, keep):
    """The slot of whoever you are looking at, or None. eye, ahead: your head, in the game's own space."""
    best = None
    for t in g.things:
        if not g.foe(t.slot) or g.lurking(t): continue
        tall = height(g, t)
        flat = np.array((t.x - eye[0], t.ground * ZS - eye[2])); far = float(np.linalg.norm(flat))
        if far < 1: continue
        turned = math.acos(max(-1.0, min(1.0, float(flat @ (ahead[0], ahead[2])) / (far * (math.hypot(ahead[0], ahead[2]) or 1)))))
        slope = math.atan2(ahead[1], math.hypot(ahead[0], ahead[2]))
        over = max(0.0, slope - math.atan2(t.height + tall - eye[1], far), math.atan2(t.height - eye[1], far) - slope)      # above their head or below their feet
        off = math.hypot(max(0.0, turned - math.atan2(9, far)), over)
        if off > LOOK: continue
        score = off + far * .0002 - (.05 if t.slot == keep else 0)          # the one you had stays, unless you clearly look elsewhere
        if best is None or score < best[0]: best = score, t.slot
    return best[1] if best else None


class Punches:
    """Judges your swings against the call, either hand. Only a clear swing the wrong way counts against you:
    drawing a hand back, dropping it after an uppercut or just moving it about does not."""
    def __init__(self): self.going, self.rest, self.last, self.mute = [None, None], [False, False], [(None, -9), (None, -9)], 0.0

    @staticmethod
    def towards(v):
        """v: (right, up, back). How much of the swing goes each way, 0..1."""
        n = math.sqrt(sum(q * q for q in v)) or 1
        return dict(LEFT=max(0, -v[0]) / n, RIGHT=max(0, v[0]) / n, UPPERCUT=max(0, v[1]) / n, STRAIGHT=max(0, -v[2]) / n)

    def seen(self, now, i, v, call):
        """v: the hand's speed against your head, or None. Returns call (you did it), another call (you did that
        instead) or None."""
        speed = math.sqrt(sum(q * q for q in v)) if v is not None else 0.0
        if self.rest[i]:                                     # the hand has to stop before it can swing again
            if v is not None and speed < .5: self.rest[i] = False
            return None
        if now < self.mute: self.going[i] = None; return None
        if speed > SWING:
            if self.going[i] is None: self.going[i] = [now, speed, v]
            elif speed > self.going[i][1]: self.going[i][1:] = speed, v
        g = self.going[i]
        if g is None or now - g[0] < SETTLE and speed > SWING * .5: return None
        self.going[i] = None
        _, top, v = g; way = self.towards(v)
        if way[call] > .55: return self._done(now, i, call)
        other = max((k for k in way if k != call), key=way.get)
        was, when = self.last[i]
        back = was is not None and now - when < .9 and (dict(LEFT="RIGHT", RIGHT="LEFT", STRAIGHT=None, UPPERCUT=None).get(was) == other or was == "STRAIGHT")
        if top > HARD and way[other] > .75 and way[call] < .35 and not back: return self._done(now, i, other)
        return None                                          # down, back, or half-hearted: nothing happened

    def _done(self, now, i, how):
        self.going, self.rest[i], self.last[i], self.mute = [None, None], True, (how, now), now + .25
        return how


def guarding(head, hands):
    """Both fists up in front of your face."""
    for h in hands:
        if h is None: return False
        v = head[:3, :3].T @ (h[:3, 3] - head[:3, 3])          # right, up, back
        if not (-.60 < v[2] < -.02 and -.32 < v[1] < .25 and abs(v[0]) < .30): return False
    return True


def _quad(x0, y0, x1, y1, c, a, z=0.0):
    return [(x0, y0, z, *c, a), (x1, y0, z, *c, a), (x1, y1, z, *c, a), (x0, y1, z, *c, a)]


def _ring(x, y, r0, r1, c, a0, a1=None, part=1.0, n=28):
    out, a1 = [], a0 if a1 is None else a1
    for i in range(int(round(n * part))):
        p, q = (math.pi / 2 - k * math.tau / n for k in (i, i + 1))
        for u, r, a in ((p, r0, a0), (q, r0, a0), (q, r1, a1), (p, r1, a1)): out.append((x + math.cos(u) * r, y + math.sin(u) * r, 0, *c, a))
    return out


def _fist(x, y, r, c, a):
    """Knuckles coming at them."""
    out = []
    for k in range(4): out += _quad(x + r * (-.50 + .26 * k), y + r * .06, x + r * (-.50 + .26 * k) + r * .22, y + r * .46, c, a)
    out += _quad(x - r * .50, y - r * .36, x + r * .50, y - r * .01, c, a)
    out += _quad(x - r * .30, y - r * .58, x + r * .30, y - r * .38, c, a)
    return out


GLOW = .34, .22, .12, .05            # from the shape outwards


def outline(im, dx, top, c):
    """A soft light round a sprite's shape, in its own flat space: x from its feet, y up."""
    wide = len(GLOW); grown = np.pad(im > 0, wide); out = []
    for k, a in enumerate(GLOW):
        n = grown.copy(); n[1:] |= grown[:-1]; n[:-1] |= grown[1:]; n[:, 1:] |= grown[:, :-1]; n[:, :-1] |= grown[:, 1:]
        if k % 2: n[1:, 1:] |= grown[:-1, :-1]; n[:-1, :-1] |= grown[1:, 1:]; n[1:, :-1] |= grown[:-1, 1:]; n[:-1, 1:] |= grown[1:, :-1]
        ring = n & ~grown; grown = n
        for row, line in enumerate(ring):
            at = np.flatnonzero(np.diff(np.concatenate(([0], line.view(np.int8), [0]))))
            y = top - (row - wide)
            for s, e in zip(at[::2], at[1::2]): out += _quad(dx + s - wide, y, dx + e - wide, y - 1, c, a)
    return out


def draw(view, g, mvp, eye, t_mix):
    """The marks on the one you look at. mvp: from the game's own space to the screen. eye: your head, in that space."""
    c = g.combo; d = g.dash
    slot = c["slot"] if c else d["slot"] if d else g.locked
    t = g.foe(slot) if slot is not None and g.assist else None
    if not t: return
    x, h, ground = (a + (b - a) * t_mix for a, b in zip(t.prev, t.pos))
    face = mvp @ translate(x, 0, ground * ZS) @ turn_y(math.atan2(eye[0] - x, eye[2] - ground * ZS))
    mx, my = 0, h + 40                                     # from their feet, not their picture: it stays still while they sway
    r = max(9.0 if g.assist == LOCK else 7.0, math.hypot(eye[0] - x, eye[2] - ground * ZS) * .05)       # far off, the mark stays easy to see
    rows = []
    if g.assist == LOCK:
        im, x0, y0 = solid.compose(view.tiles, t.pieces)
        state = g.lock_state(t)
        rows += outline(im, x0 + g.cam[0] - t.x, t.ground - (y0 + g.cam[1]) - t.height + h, RED if state == "out" else WHITE)
        if state == "far" or d:
            rows += _ring(mx, my, 0, r, WHITE, .16) + _ring(mx, my, r, r * 1.18, WHITE, .65) + _fist(mx, my, r, WHITE, .60)
    elif not c and not d and not g.cooldown and t.kind in FINISHABLE and g.lock_state(t) != "out":
        pulse = .5 + .5 * math.sin(g.tick * .2)
        rows += _ring(mx, my, 0, r, YELLOW, .12) + _ring(mx, my, r, r * 1.16, YELLOW, .85) + _ring(mx, my, r * 1.16, r * (1.55 + .15 * pulse), YELLOW, .45, 0.0) + _fist(mx, my, r, YELLOW, .70)
    struck = g.struck
    if struck and struck[0] == t.slot and g.tick - struck[1] < 9:
        k = (g.tick - struck[1]) / 9
        sx, sy = dict(LEFT=-6, RIGHT=6).get(struck[2], 0), h + (50 if struck[2] == "UPPERCUT" else 40)
        for i in range(10):
            a = i * math.tau / 10; reach = (15 if i % 2 else 10) * (.6 + k)
            rows += [(sx, sy, 0, 1, 1, .8, 1 - k), (sx + math.cos(a - .25) * 4, sy + math.sin(a - .25) * 4, 0, *YELLOW, 1 - k),
                     (sx + math.cos(a) * reach, sy + math.sin(a) * reach, 0, *YELLOW, 0), (sx + math.cos(a + .25) * 4, sy + math.sin(a + .25) * 4, 0, *YELLOW, 1 - k)]
    if rows: view.draw_flat(face, rows, True, True)


def waiting(view, g, at, r):
    """By the map: how long until a combo can start again."""
    left = g.cooldown / PAUSE
    rows = guide.disc(0, 0, r, (.02, .02, .03), .80) + guide.fist(0, 0, r * 1.25, (.55, .55, .60)) + _ring(0, 0, r, r * 1.22, (.30, .30, .34), .85) + _ring(0, 0, r, r * 1.22, RED_BRIGHT, 1.0, part=left)
    view.draw_flat(at, rows, True, True)


WHERE = dict(LEFT=(-150, -20), RIGHT=(150, -20), UPPERCUT=(0, 85), STRAIGHT=(0, -45))


def draw_calls(view, g, at):
    """The call, held before your eyes wherever they are. at: a panel in front of your face, one unit a pixel."""
    c = g.combo
    if not c:
        if 0 <= g.tick - g.failed < 75:                      # say so: it is over, and why nothing new will start
            view.draw_flat(at, guide.box(-132, -14, 132, 26, (.02, .02, .03), .85) + guide.box(-132, -14, 132, -10, RED_BRIGHT) + guide.text(0, 17, "COMBO LOST", RED_BRIGHT, 3.4, "centre"), True, True)
        return
    block = c["block"]
    left = max(0.0, ((block or c)["until"] - g.tick) / ANSWER)
    timer = GOLD if left > .35 else RED_BRIGHT
    x, y = (0, 20) if block else WHERE[c["call"]]
    rows = guide.disc(x, y, 46, (.02, .02, .03), .78) + _ring(x, y, 46, 54, (.30, .30, .34), .8) + _ring(x, y, 46, 54, RED_BRIGHT if block else timer, 1.0, part=left)
    if block:
        rows += guide.shield(x, y + 8, 22, (.95, .14, .08)) + guide.fist(x - 9, y + 12, 20, (1, 1, 1)) + guide.fist(x + 9, y + 12, 20, (1, 1, 1))
        word, under = "BLOCK", "HANDS UP"
    elif c["call"] == "STRAIGHT":
        rows += guide.disc(x, y, 34, GOLD, .30) + guide.disc(x, y, 34, GOLD, 1.0, r0=29) + guide.fist(x, y, 44, GOLD)
        word, under = "STRAIGHT", None
    else:
        ux, uy = dict(LEFT=(-1, 0), RIGHT=(1, 0), UPPERCUT=(0, 1))[c["call"]]
        rows += guide.arrow(x, y, ux, uy, GOLD, 4.2)
        word, under = c["call"], None
    wide = len(word) * 24 / 2 + 6
    rows += guide.box(x - wide, y - 84, x + wide, y - 58, (.02, .02, .03), .82) + guide.text(x, y - 61, word, RED_BRIGHT if block else GOLD, 3.0, "centre")
    if under: rows += guide.text(x, y - 90, under, guide.INK, 1.8, "centre")
    for i in range(len(BLOWS)):                              # how far along the chain
        rows += guide.disc(x - 30 + i * 20, y + 68, 7, (.02, .02, .03), .8) + guide.disc(x - 30 + i * 20, y + 68, 5, GOLD if i < c["step"] else (.35, .35, .38))
    view.draw_flat(at, rows, True, True)
