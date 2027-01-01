"""Combat assist in the headset: whom you look at, which punch your fists just threw, and the marks
drawn on the one you picked. The rules are in combat.py."""
import math
import numpy as np
import solid
from render import ZS, translate, turn_y, scale
from combat import OFF, LOCK, COMBO, ANSWER, FINISHABLE

WHITE, RED, YELLOW = (1.0, 1.0, 1.0), (1.0, .10, .06), (1.0, .82, .10)
LOOK = math.radians(13)             # how near the middle of your sight someone must be
UP = 1.1                            # metres a second upwards that make an uppercut
SETTLE = .10                        # seconds a swing is watched for turning upwards, before it counts as a straight punch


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
    """Tells a left from a right from an uppercut."""
    def __init__(self): self.armed, self.wait, self.mute = [True, True], [None, None], 0.0

    def seen(self, now, i, swung, v):
        """v: the hand's speed against your head (right, up, back), or None. Returns "LEFT", "RIGHT", "UPPERCUT" or None."""
        if now < self.mute: self.wait[i] = None; return None
        up = v is not None and v[1] > UP and v[1] > .8 * math.hypot(v[0], v[2])
        if v is not None and v[1] < .3: self.armed[i] = True
        if up and self.armed[i]: return self._done(now, i, "UPPERCUT")
        if swung and self.wait[i] is None: self.wait[i] = now + SETTLE
        if self.wait[i] is not None and now >= self.wait[i]: return self._done(now, i, "RIGHT" if i else "LEFT")
        return None

    def _done(self, now, i, how):
        self.armed[i], self.wait, self.mute = False, [None, None], now + .35      # the hand coming back is not a punch
        return how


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


def outline(im, dx, top, c, a=.95, wide=2):
    """A line round a sprite's shape, in its own flat space: x from its feet, y up."""
    m = np.pad(im > 0, wide); grown = m.copy()
    for _ in range(wide):
        n = grown.copy(); n[1:] |= grown[:-1]; n[:-1] |= grown[1:]; n[:, 1:] |= grown[:, :-1]; n[:, :-1] |= grown[:, 1:]
        grown = n
    edge = grown & ~m; out = []
    for row, line in enumerate(edge):
        at = np.flatnonzero(np.diff(np.concatenate(([0], line.view(np.int8), [0]))))
        y = top - (row - wide)
        for s, e in zip(at[::2], at[1::2]): out += _quad(dx + s - wide, y, dx + e - wide, y - 1, c, a)
    return out


def _arrow(x, y, way, c, a=.95):
    """way: LEFT, RIGHT or UPPERCUT."""
    ux, uy = dict(LEFT=(-1, 0), RIGHT=(1, 0), UPPERCUT=(0, 1))[way]; vx, vy = -uy, ux
    at = lambda f, s: (x + ux * f + vx * s, y + uy * f + vy * s, 0, *c, a)
    return [at(4.4, 0), at(0, 3.8), at(0, -3.8), at(4.4, 0), at(0, 1.5), at(0, -1.5), at(-3.8, -1.5), at(-3.8, 1.5)]


def draw(view, g, mvp, eye, t_mix):
    """mvp: from the game's own space to the screen. eye: your head, in that space."""
    c = g.combo; d = g.dash
    slot = c["slot"] if c else d["slot"] if d else g.locked
    t = g.foe(slot) if slot is not None and g.assist else None
    struck = g.struck
    if not t: return
    x, h, ground = (a + (b - a) * t_mix for a, b in zip(t.prev, t.pos))
    face = mvp @ translate(x, 0, ground * ZS) @ turn_y(math.atan2(eye[0] - x, eye[2] - ground * ZS))
    im, x0, y0 = solid.compose(view.tiles, t.pieces)
    dx, top = x0 + g.cam[0] - t.x, t.ground - (y0 + g.cam[1]) - t.height + h
    mx, my = dx + im.shape[1] / 2, h + height(g, t) * .68
    r = max(9.0 if g.assist == LOCK else 6.5, math.hypot(eye[0] - x, eye[2] - ground * ZS) * .05)       # far off, the mark stays easy to see
    rows, said = [], None
    if g.assist == LOCK:
        state = g.lock_state(t)
        rows += outline(im, dx, top, RED if state == "out" else WHITE)
        if state == "far" or d:
            rows += _ring(mx, my, 0, r, WHITE, .16) + _ring(mx, my, r, r * 1.18, WHITE, .65) + _fist(mx, my, r, WHITE, .60)
    elif c or (not g.cooldown and t.kind in FINISHABLE and g.lock_state(t) != "out"):
        pulse = .5 + .5 * math.sin(g.tick * .2)
        rows += _ring(mx, my, 0, r, YELLOW, .12) + _ring(mx, my, r, r * 1.16, YELLOW, .85) + _ring(mx, my, r * 1.16, r * (1.55 + .15 * pulse), YELLOW, .45, 0.0) + _fist(mx, my, r, YELLOW, .70)
        if c:
            call = c["call"]
            px, py = mx + dict(LEFT=-18, RIGHT=18, UPPERCUT=0)[call], my + (17 if call == "UPPERCUT" else 0)       # up is where an uppercut goes
            left = max(0.0, (c["until"] - g.tick) / ANSWER)
            rows += _ring(px, py, 0, 6.5, (.05, .04, .0), .70) + _ring(px, py, 6.5, 8, YELLOW if left > .35 else RED, 1.0, part=left) + _arrow(px, py, call, YELLOW)
            said = px, py, call
    if struck and struck[0] == t.slot and g.tick - struck[1] < 9:
        k = (g.tick - struck[1]) / 9
        sx, sy = mx + dict(LEFT=-6, RIGHT=6, UPPERCUT=0)[struck[2]], my + (12 if struck[2] == "UPPERCUT" else 4)
        for i in range(10):
            a = i * math.tau / 10; reach = (15 if i % 2 else 10) * (.6 + k)
            rows += [(sx, sy, 0, 1, 1, .8, 1 - k), (sx + math.cos(a - .25) * 4, sy + math.sin(a - .25) * 4, 0, *YELLOW, 1 - k),
                     (sx + math.cos(a) * reach, sy + math.sin(a) * reach, 0, *YELLOW, 0), (sx + math.cos(a + .25) * 4, sy + math.sin(a + .25) * 4, 0, *YELLOW, 1 - k)]
    if rows: view.draw_flat(face, rows, True, True)
    if said:
        px, py, call = said; k = .42
        view.words(face @ translate(px, py - 10, 0) @ scale(k), [(-len(call) * 4, 0, call)])
