"""Combat assist, for first person. Part of Game (game.py); vr.py says whom you look at and what your fists do,
assist.py draws it.

LOCK: look at someone too far to reach and your punch carries you there.
COMBO: land a punch on whoever you look at, then answer each call (swing left, right, up or straight) in time.
It is the original's own chain: four blows, the last one the heavy one that floors them. Finish it and you are
carried on to the next one. Attacked in the middle, the combo waits while you get your guard up."""
import math, random
from hands import PLAYER, HURT, HOLDING, STANDING

OFF, LOCK, COMBO = 0, 1, 2
CALLS = ("LEFT", "RIGHT", "UPPERCUT", "STRAIGHT")
ANSWER = 108                # ticks to answer a call, or to block: 1.8 seconds
SAFE = 180                  # ticks nothing can touch you after a block
WON = 120                   # ticks nothing can touch you after a combo is finished
ORDINARY = range(0x20, 0x29)    # the rest of FINISHABLE are bosses
BLOWS = (1, 1, 1, 2)        # the original's chain: what each punch takes off them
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
        self.safe, self.whole, self.calm, self.failed = 0, None, None, -999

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
        if self.cooldown or t.kind not in FINISHABLE: return False
        self.watch = dict(slot=t.slot, hp=t.hp, until=self.tick + 45, hit=None)
        if self.lock_state(t) == "far" and self.combo_reach(t) and self._free() and not self.queue:       # a step in, and the punch with it
            self.dash = dict(slot=t.slot, n=0, x=self.player.x, ground=self.player.ground)
            return True
        return False

    def combo_reach(self, t):
        """Twice as far as a plain punch reaches: near enough to start a combo from."""
        near = (62, 36) if self.long_arms else (40, 10)
        return abs(t.x - self.player.x) <= near[0] * 2 and abs(t.ground - self.player.ground) <= near[1] * 2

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
        if not d["n"] and not d.get("chain"):            # the punch is thrown as you go, so it lands as you get there
            from game import B
            if self.act in STANDING:          # turned to them without a step: walking into someone takes hold of them
                self._set(PLAYER + 0x30, (self.act & 0xFE | (side < 0)) << 8 | self.w(PLAYER + 0x30) & 255)
            self.want_face = side
            self.queue.extend([{B}] * 3 + [set()] * 2)
        d["n"] += 1; k = d["n"] / DASH
        self.lean = 0, 0
        self._place(PLAYER, d["x"] + (x - d["x"]) * k, d["ground"] + (max(self.floor + 1, min(self.floor + 55, t.ground)) - d["ground"]) * k)
        if d["n"] >= DASH:
            self.dash = None; self.want_face = side
            if d.get("chain"):                              # carried on from the last one: straight into their chain
                self.locked = t.slot; self._begin(t, 0)

    # ---------------- the combo
    def _begin(self, t, step):
        """step: how many blows of the chain have landed already."""
        self.queue.clear()
        mine = None
        if self.calm and self.act not in HURT:               # how you stood a moment ago, so that a blow is caught even before you have drawn your fist back
            mine = list(self.calm); mine[0x32 // 2] = self.w(PLAYER + 0x32)
            for a in (0x10, 0x12, 0x14, 0x16): mine[a // 2] = self.w(PLAYER + a)
        words = self._face_off(t)
        self.combo = dict(slot=t.slot, kind=t.kind, hp=t.hp, words=words, call=random.choice(CALLS), until=self.tick + ANSWER, mine=mine, step=step, block=None, stood=False)

    def _face_off(self, t):
        """Where they are held: a comfortable way from you, in the same direction as before, so they stay in
        sight. Returns the words to hold them with."""
        p = self.player; dx, dz = t.x - p.x, (t.ground - p.ground) * 2          # depth counts double, as in the views
        n = math.hypot(dx, dz)
        if n < 1: dx, dz, n = p.face or 1, 0.0, 1.0
        x = max(self.cam[0] + 16, min(self.cam[0] + self.width - 24, p.x + dx / n * FACE_OFF))
        ground = max(self.floor + 2, min(self.floor + 54, p.ground + dz / n * FACE_OFF / 2))
        words = self._words(t.slot)
        words[0x10 // 2], words[0x12 // 2] = int(x) & 0xFFFF, 0
        words[0x14 // 2], words[0x16 // 2] = max(2, min(112, int((ground - self.floor) * 2))), 0
        side = 1 if x >= p.x else -1; self.want_face = side
        if self.act in STANDING: self._set(PLAYER + 0x30, (self.act & 0xFE | (side < 0)) << 8 | self.w(PLAYER + 0x30) & 255)
        return words

    def combo_punch(self, how):
        """how: one of CALLS: what your fists just did. Anything else than the call loses the combo."""
        c = self.combo
        if not c or self.paused or c["block"]: return
        if how != c["call"]: self.end_combo(); return
        c["hp"] -= BLOWS[c["step"]]; c["step"] += 1; self.struck = (c["slot"], self.tick, how)
        if c["step"] >= len(BLOWS) or c["hp"] < 0: self._finisher(c); return
        c["call"], c["until"] = random.choice([q for q in CALLS if q != c["call"]]), self.tick + ANSWER

    def _finisher(self, c):
        """The heavy blow: down they go, for good if that was the last they had in them. Then on to the next."""
        t = self.foe(c["slot"]); self.combo = None; self.watch = None
        self.safe = max(self.safe, self.tick + WON); self.whole = c["mine"]
        if t:
            if c["hp"] < 0: self._finish(t)
            else:
                self._set(t.slot + 0x32, c["hp"]); self._set(t.slot + 0x3E, PLAYER)
                if t.kind in range(0x20, 0x29): self._set(t.slot + 0x30, 0x0300)
                else: self._set(t.slot + 0x50, 0x0100 | self.w(t.slot + 0x50) & 255)
        p = self.player
        others = [o for o in self.things if o.slot != c["slot"] and self.foe(o.slot) and o.kind in FINISHABLE and self.lock_state(o) in ("near", "far")]
        if p and others:
            o = min(others, key=lambda o: math.hypot(o.x - p.x, (o.ground - p.ground) * 2))
            self.locked = o.slot; self.dash = dict(slot=o.slot, n=0, x=p.x, ground=p.ground, chain=True)

    def end_combo(self, lost=True):
        """They come round. lost: a wrong or a slow answer, so no new combo for a while."""
        c, self.combo = self.combo, None
        if not c: return
        if self.w(c["slot"]) >> 8 == c["kind"]:
            self._set(c["slot"] + 0x32, c["hp"]); self._set(c["slot"] + 0x50, 0x0100 | self.w(c["slot"] + 0x50) & 255)
        if lost: self.cooldown, self.failed = PAUSE, self.tick

    def blocked(self):
        """Your guard went up in time."""
        c = self.combo
        if not c or not c["block"]: return
        c["block"], c["until"], self.safe = None, self.tick + ANSWER, self.tick + SAFE

    def fail_block(self):
        """Anything but holding your guard up while a blow is held back lets it land."""
        if self.combo and self.combo["block"]: self._hit_home()

    def _hit_home(self):
        """No guard in time: the blow that was held back lands."""
        c = self.combo
        for i, v in enumerate(c["block"]["words"]):
            if self.w(PLAYER + i * 2) != v: self._set(PLAYER + i * 2, v)
        self.end_combo()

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
            elif t.kind not in ORDINARY:                       # a boss shrugs a punch off in its own way, and soon: straight in
                self.watch = None; self._begin(t, 1)
            elif self.w(t.slot + 0x30) >> 8 == 3: self.watch = None                                    # it floored them
            elif self.w(t.slot + 0x30) >> 8 == 2 and self.w(t.slot + 0x50) >> 8 or self.tick - w["hit"] > 6:
                self.watch = None; self._begin(t, 1)
        c = self.combo
        if c:
            s = c["slot"]
            if self.assist != COMBO or self.w(s) >> 8 != c["kind"]: self.end_combo(False); return
            for i, v in enumerate(c["words"]):               # held where they stand
                a = i * 2
                if a == 0x32: v = c["hp"] & 0xFFFF
                if a != ANIMATION and self.w(s + a) != v: self._set(s + a, v)
        if not c and self.tick < self.safe:                  # untouchable for a moment: a blow that lands is taken back
            before = self.whole
            if before and (self.act in HURT or self.sw(PLAYER + 0x32) < self._signed(before[0x32 // 2])):
                for i, v in enumerate(before):
                    if self.w(PLAYER + i * 2) != v: self._set(PLAYER + i * 2, v)
                self.hurt = 0
            elif self.act not in HURT: self.whole = self._words(PLAYER)
        if self.act in STANDING: self.calm = self._words(PLAYER)
        hit = False
        if c:
            if c["mine"] is not None:                        # a fist, a blade, a thrown thing or a hand that takes hold of you
                hit = self.act in HURT or self.sw(PLAYER + 0x32) < self._signed(c["mine"][0x32 // 2]) or c["stood"] and self.act not in STANDING
            if self.act in STANDING:
                if c["mine"] is None: c["mine"] = self._words(PLAYER)
                c["stood"] = True
        if hit:                                              # someone has had a go at you
            if not c["block"] and self.tick >= self.safe: c["block"] = dict(until=self.tick + ANSWER, words=self._words(PLAYER))
            for i, v in enumerate(c["mine"]):                # held back while you answer
                if self.w(PLAYER + i * 2) != v: self._set(PLAYER + i * 2, v)
            self.hurt = 0
        if c:
            if c["block"]:
                if self.tick >= c["block"]["until"]: self._hit_home()
            elif self.tick >= c["until"]: self.end_combo()

    @staticmethod
    def _signed(v): return v - 0x10000 if v & 0x8000 else v
