"""Things that tell you what is happening to you: the red bang while you are hit, your guard coming up,
your hands on the one you hold, your knee and your kick."""
import math
import numpy as np
from render import Mesh, tube, soft, box, translate, scale, turn_x, turn_y, SKIN, PX_HAND

# ---------------- legs, dark to light
JEANS = ((20, 20, 96), (36, 36, 180), (36, 36, 216), (108, 108, 252))        # Axel
SLACKS = ((28, 28, 32), (52, 52, 58), (84, 84, 90), (140, 140, 148))         # Adam
WHITE = ((110, 110, 116), (170, 170, 176), (220, 220, 224), (252, 252, 252))
GREY = ((60, 60, 66), (110, 110, 118), (160, 160, 168), (216, 216, 222))
RED = ((92, 0, 0), (144, 0, 0), (216, 36, 0), (252, 108, 0))
BLACK = ((14, 14, 16), (26, 26, 30), (44, 44, 50), (80, 80, 88))
LEGS = (dict(thigh=JEANS, shin=JEANS, shoe=WHITE, trim=RED, fair=0),
        dict(thigh=SLACKS, shin=SLACKS, shoe=GREY, trim=((150, 90, 0), (216, 144, 0), (252, 216, 36), (252, 252, 90)), fair=0),
        dict(thigh=SKIN, shin=SKIN, shoe=RED, trim=BLACK, fair=.03))
THIGH, SHIN = 15.0, 15.0                                     # in game pixels, about 42 cm each


def _thigh(hero):
    out, h = [], LEGS[hero]
    tube(out, -THIGH, 0, 2.5, 3.5, h["thigh"], h["fair"], bulge=.25 if hero == 2 else .1)
    return np.concatenate(out)


def _shin(hero):
    """From the knee, along -z: shin, ankle and shoe (toes up, sole forward, as in a kick)."""
    out, h = [], LEGS[hero]
    tube(out, -2.0, 1.2, 2.5, 2.6, h["thigh"], h["fair"])
    tube(out, -SHIN + 4, -1.5, 1.7, 2.45, h["shin"], h["fair"], bulge=.12)
    if hero == 2: tube(out, -SHIN + 2.5, -SHIN + 5.5, 1.85, 1.95, h["trim"]); tube(out, -SHIN, -SHIN + 2.6, 1.9, 1.9, h["shoe"])
    else: tube(out, -SHIN, -SHIN + 4.2, 1.9, 1.85, h["shin"])
    soft(out, -2.0, 2.0, -2.0, 5.0, -SHIN - 2.6, -SHIN + .4, h["shoe"], 0, .7)                 # the shoe, turned up at the ankle
    soft(out, -2.1, 2.1, -2.1, 5.1, -SHIN - 3.5, -SHIN - 2.5, h["trim"], .05, .6)              # its sole
    return np.concatenate(out)


class Feel:
    def __init__(self, view):
        self.view, self.meshes, self.side = view, {}, 0

    def _mesh(self, what, hero):
        key = what, hero
        if key not in self.meshes:
            m = self.meshes[key] = Mesh((3, 4)); m.set((_thigh if what == "thigh" else _shin)(hero))
        return self.meshes[key]

    def _leg(self, see, hip, lift, bend, hero, inward=0.0):
        """One leg. lift: how far the thigh points above level; bend: how far the shin folds back from it."""
        from OpenGL.GL import glEnable, glDisable, GL_DEPTH_TEST, GL_BLEND
        glEnable(GL_DEPTH_TEST); glDisable(GL_BLEND)
        thigh = see @ translate(*hip) @ turn_y(inward) @ turn_x(lift)
        shin = thigh @ translate(0, 0, -THIGH) @ turn_x(-bend)
        for name, m in (("thigh", thigh), ("shin", shin)):
            self.view._common(self.view.flat, m, (0, 0, 0)); self._mesh(name, hero).draw()

    def legs(self, see):
        """see: from your own body's space (game pixels, the eyes at the middle, -z ahead) to the screen."""
        g = self.view.g; hero = g.hero
        if g.kick:
            k = min(1.0, g.kick / 7); k = k * k * (3 - 2 * k)
            self._leg(see, (6.5, -22, -3), -1.1 + 1.28 * k, 1.5 * (1 - k), hero, .30 * k)               # this one shoots out
            self._leg(see, (-4.5, -25, 3), -.75, 1.35, hero)                                   # the other tucked under
        elif g.knee:
            k = math.sin(math.pi * min(1.0, g.knee / 15))
            side = -1 if g.act == 0x6C else 1
            self._leg(see, (side * 4.0, -22, -6), -1.0 + 2.1 * k, 2.1, hero, side * .2)        # up in front of you, where you can see it

    # ---------------- the red bang
    @staticmethod
    def star(cx, cy, r, z, alpha, turn=0.0):
        """A jagged burst like the original's, in red. Flat quads for draw_flat."""
        spikes = (1.0, .74, .93, .66, 1.0, .80, .90, .70, .97, .72, .86, .78); out, n = [], len(spikes)
        def ring(reach, inner, col, a):
            for i in range(n):
                t, u, v = (turn + (i + d) * math.tau / n for d in (-.5, 0, .5)); R = r * reach * spikes[i]; q = r * inner
                for x, y in ((0, 0), (math.cos(t) * q, math.sin(t) * q), (math.cos(u) * R, math.sin(u) * R), (math.cos(v) * q, math.sin(v) * q)):
                    out.append((cx + x, cy + y, z, *col, a))
        ring(1.0, .42, (.86, .02, .02), alpha); ring(.66, .30, (1.0, .22, .06), alpha); ring(.34, .17, (1.0, .74, .55), alpha)
        return out

    def turn_to(self, bearing):
        """The shorter way round to face the blow: -1 left, 1 right, 0 it is in front of you already."""
        if bearing is None or abs(bearing) < math.radians(30): self.side = 0
        elif not self.side or abs(bearing) < math.radians(165): self.side = 1 if bearing > 0 else -1     # dead behind: don't flicker
        return self.side

    @staticmethod
    def glow(side):
        """One edge of your sight. side: -1 left, 1 right."""
        wide = math.radians(65); out, n = [], 16
        rings = ((.55, 0.0), (.85, .30), (1.15, .55), (9.0, .55))
        for i in range(n):
            for (r0, a0), (r1, a1) in zip(rings, rings[1:]):
                for j, r, a in ((i, r0, a0), (i + 1, r0, a0), (i + 1, r1, a1), (i, r1, a1)):
                    d = (2 * j / n - 1); t = side * math.pi / 2 + d * wide; fade = min(1.0, (1 - d * d) * 1.6)
                    out.append((math.sin(t) * r, math.cos(t) * r, -1, .95, .04, .02, a * fade))
        return out

    def hurt(self, lens, bearing=None):
        """Over the whole view, very faint, for as long as you cannot hit back.
        bearing: which way the blow came from, 0 ahead, + to your right."""
        beat = math.sin(self.view.g.tick * .14)
        rows = [(-9, 9, -1, .75, 0, 0, .10), (9, 9, -1, .75, 0, 0, .10), (9, -9, -1, .75, 0, 0, .10), (-9, -9, -1, .75, 0, 0, .10)]
        side = self.turn_to(bearing)
        if side: rows += self.glow(side)                   # that edge lights up, and the bang leans that way
        rows += self.star(side * .32, 0, .52 + .03 * beat, -1, .17 + .02 * beat)
        self.view.on_face(lens, rows)

    def hurt_over(self, mvp, eye, at, size=21.0):
        """From outside: a red bang over your character's head."""
        x, y, z = at; yaw = math.atan2(eye[0] - x, eye[2] - z)
        self.view.draw_flat(mvp @ translate(x, y, z) @ turn_y(yaw), self.star(0, 0, size, 0, .6, self.view.g.tick * .03), True, True)


def guard(side):
    """Where a hand goes to cover your face, from your head, in metres. side: 0 left, 1 right."""
    s = 1 if side else -1
    return translate(s * .095, -.14, -.31) @ turn_y(s * .22) @ turn_x(1.25)


def blend(a, b, t):
    """Part of the way from one pose to another."""
    if t <= 0: return a
    if t >= 1: return b
    m = np.eye(4); u, _, v = np.linalg.svd(a[:3, :3] * (1 - t) + b[:3, :3] * t); m[:3, :3] = u @ v
    m[:3, 3] = a[:3, 3] * (1 - t) + b[:3, 3] * t
    return m
