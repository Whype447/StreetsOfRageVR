"""Combat assist, for first person. Part of Game (game.py); vr.py says whom you look at and what your fists do,
assist.py draws it.

LOCK: look at someone too far to reach and your punch carries you there.
COMBO: land a punch on whoever you look at, then answer each call (left, right, uppercut) in time. They stay
dazed for as long as you keep it up, and nothing can hurt you meanwhile."""
import random
from hands import PLAYER, HURT, HOLDING, STANDING

OFF, LOCK, COMBO = 0, 1, 2
CALLS = ("LEFT", "RIGHT", "UPPERCUT")
ANSWER = 90                 # ticks to answer a call: a second and a half
PAUSE = 300                 # ticks without combos after losing one
DASH = 8                    # ticks it takes to get there
STAND = 34                  # how far from them you arrive
FACE_OFF = 42               # how far apart you stand for a combo, to see them and the calls
FINISHABLE = {*range(0x20, 0x28), 0x2A, 0x30, 0x35, 0x55, 0x56, 0x57, 0x58}      # those game.py knows how to put down
ANIMATION = 0x0A            # left running while they are held dazed, so they sway


class Combat:
    assist, long_arms = OFF, False

    def reset_combat(self):
        self.locked, self.dash, self.watch, self.combo, self.cooldown, self.struck = None, None, None, None, 0, None

    def foe(self, slot):
        return next((t for t in self.things if t.slot == slot and t.foe and t.pieces and 0 <= t.hp < 0x400), None)

    def lock_state(self, t):
        """'out': past the edge of where you can go. 'down': nothing to hit yet. 'near': in reach.
        'far': a punch can carry you there."""
        p = self.player
        if self.lurking(t) or not self.cam[0] + 10 <= t.x <= self.cam[0] + self.width - 16 or not self.floor - 2 <= t.ground <= self.floor + 58: return "out"
        if self.w(t.slot + 0x30) >> 8 == 3 or t.height > 3: return "down"
        near = (62, 36) if self.long_arms else (40, 10)
        return "near" if abs(t.x - p.x) <= near[0] and abs(t.ground - p.ground) <= near[1] else "far"

    def _free(self):
        """On your feet, to be moved or to begin something."""
        return bool(self.playing and not self.paused and not self.calling and self.player and self.player.height < 2 and self.act in STANDING)

    # ---------------- a punch, as the assist sees it
    def assisted_punch(self):
        """Called for each punch. True: the assist has taken it over."""
        if self.combo or self.dash: return True
        t = self.foe(self.locked) if self.assist and self.locked is not None else None
        if not t: return False
        if self.assist == LOCK:
            if self.lock_state(t) != "far" or not self._free() or self.queue: return False
            self.dash = dict(slot=t.slot, n=0, x=self.player.x, ground=self.player.ground)
            return True
        if not self.cooldown and t.kind in FINISHABLE: self.watch = dict(slot=t.slot, hp=t.hp, until=self.tick + 45, hit=None)
        return False

    def _dash(self):
        """Before the game's tick: carry you a step towards them, and punch on arriving."""
        d = self.dash
        if not d: return
        t = self.foe(d["slot"])
        if not t or not self.player or self.act in HURT or self.paused or self.lock_state(t) == "out": self.dash = None; return
        side = 1 if t.x >= d["x"] else -1
        x = t.x - side * STAND
        if not self.cam[0] + 16 <= x <= self.cam[0] + self.width - 24: x = t.x + side * STAND; side = -side
        x = max(self.cam[0] + 16, min(self.cam[0] + self.width - 24, x))
        d["n"] += 1; k = d["n"] / DASH
        self.lean = 0, 0
        self._place(PLAYER, d["x"] + (x - d["x"]) * k, d["ground"] + (max(self.floor + 1, min(self.floor + 55, t.ground)) - d["ground"]) * k)
        if d["n"] >= DASH:
            self.dash = None; self.want_face = side
            from game import B
            if self.act in STANDING:          # turned to them without a step: walking into someone takes hold of them
                self._set(PLAYER + 0x30, (self.act & 0xFE | (side < 0)) << 8 | self.w(PLAYER + 0x30) & 255)
            self.queue.extend([set()] * 2 + [{B}] * 3 + [set()] * 2)

    # ---------------- the combo
    def _begin(self, t):
        self.queue.clear()
        words = self._face_off(t)
        self.combo = dict(slot=t.slot, kind=t.kind, hp=t.hp, words=words, call=random.choice(CALLS), until=self.tick + ANSWER, mine=None, landed=0)

    def _face_off(self, t):
        """Set you both a comfortable way apart, in line, and return the words to hold them with."""
        p = self.player; side = 1 if t.x >= p.x else -1; low, high = self.cam[0] + 16, self.cam[0] + self.width - 24
        x = p.x + side * FACE_OFF
        if not low <= x <= high:                             # no room behind them: you step back instead
            x = max(low, min(high, x)); self.lean = 0, 0
            self._place(PLAYER, max(low, min(high, x - side * FACE_OFF)), p.ground)
        words = self._words(t.slot)
        words[0x10 // 2], words[0x12 // 2] = int(x) & 0xFFFF, 0
        words[0x14 // 2], words[0x16 // 2] = max(2, min(112, int((p.ground - self.floor) * 2))), 0
        self.want_face = side
        if self.act in STANDING: self._set(PLAYER + 0x30, (self.act & 0xFE | (side < 0)) << 8 | self.w(PLAYER + 0x30) & 255)
        return words

    def combo_punch(self, how):
        """how: LEFT, RIGHT or UPPERCUT: what your fists just did."""
        c = self.combo
        if not c or self.paused: return
        if how != c["call"]: self.end_combo(); return
        c["hp"] -= 1; c["landed"] += 1; self.struck = (c["slot"], self.tick, how)
        if c["hp"] < 0:                                      # that was the last one they had in them
            t = self.foe(c["slot"]); self.combo = None; self.watch = None
            if t: self._finish(t)
            return
        c["call"], c["until"] = random.choice(CALLS), self.tick + ANSWER

    def end_combo(self, lost=True):
        """They come round. lost: a wrong or a slow answer, so no new combo for a while."""
        c, self.combo = self.combo, None
        if not c: return
        if self.w(c["slot"]) >> 8 == c["kind"]: self._set(c["slot"] + 0x50, 0x0100 | self.w(c["slot"] + 0x50) & 255)
        if lost: self.cooldown = PAUSE

    def _combat_tick(self):
        """After the game's tick, before anything else looks at it."""
        if self.paused: return
        if self.cooldown: self.cooldown -= 1
        if not self.playing or not self.player:
            self.dash = self.watch = self.combo = None
            return
        w = self.watch
        if w and not self.combo:                             # has the punch landed?
            t = self.foe(w["slot"])
            if not t or self.tick > w["until"] or self.act in HURT or self.act in HOLDING: self.watch = None
            elif w["hit"] is None:
                if t.hp < w["hp"]: w["hit"] = self.tick
            elif self.w(t.slot + 0x30) >> 8 == 3: self.watch = None                                    # it floored them
            elif self.w(t.slot + 0x30) >> 8 == 2 and self.w(t.slot + 0x50) >> 8 or self.tick - w["hit"] > 6:
                self.watch = None; self._begin(t)
        c = self.combo
        if not c: return
        s = c["slot"]
        if self.assist != COMBO or self.w(s) >> 8 != c["kind"]: self.end_combo(False); return
        if self.tick >= c["until"]: self.end_combo(); return
        for i, v in enumerate(c["words"]):                   # held where they stand
            a = i * 2
            if a == 0x32: v = c["hp"] & 0xFFFF
            if a != ANIMATION and self.w(s + a) != v: self._set(s + a, v)
        if c["mine"] is None:
            if self.act in STANDING: c["mine"] = self._words(PLAYER)
        elif self.act in HURT or self.sw(PLAYER + 0x32) < self._signed(c["mine"][0x32 // 2]):         # nothing touches you
            for i, v in enumerate(c["mine"]):
                if self.w(PLAYER + i * 2) != v: self._set(PLAYER + i * 2, v)
            self.hurt = 0

    @staticmethod
    def _signed(v): return v - 0x10000 if v & 0x8000 else v
