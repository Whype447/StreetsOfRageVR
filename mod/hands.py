"""What your own hands and legs are doing: being hit, holding someone, kicking, and everything you pick up,
carry, throw or hold in the second hand. Part of Game (game.py), which does the reading and writing.

The original only knows one weapon. The one in your right hand is the game's own. A weapon for the left hand,
and things you only carry, are taken out of the street and kept here; a left-handed swing puts the left weapon
into the game's hand for as long as the blow lasts."""
import math

PLAYER = 0xB800
# the player's state (+0x30, upper byte; the lowest bit is the way you face)
STANDING = {0x02, 0x04, 0x06, 0x30, 0x32, 0x34, 0x36}               # free to do something: on foot, with or without a weapon
HURT = {0x54, 0x56, 0x58, 0x5A, 0x5C, 0x5E, 0x72, 0x74, 0x82, 0x84, 0x88, 0x8A, 0x8C, 0x8E}     # the game's own list of "not up to it"
HOLDING = {0x60, 0x62, 0x64, 0x66, 0x68, 0x6A, 0x6C, 0x6E, 0x76, 0x80}      # you have hold of someone
KNEES = {0x6A, 0x6C, 0x6E}                                          # hitting the one you hold
KICKS = {0x16, 0x42}                                                # jump and attack, without and with a weapon
WEAPONS = {0x08, 0x09, 0x0A, 0x0B, 0x0C}
ITEMS = WEAPONS | {0x3F, 0x40, 0x47, 0x48, 0x4B, 0x4C}
THROW = 160                 # how far a thrown thing goes: half the screen
FLIGHT = 28                 # ticks it takes
BREAKS = {0x11, 0x18, 0x19, 0x1B, 0x1C, 0x1D, 0x1F, 0x41, 0x45}      # phone booths and the other things a blow breaks
SHAKES = {0x11: 10, 0x41: 0x14, 0x19: 0x18, 0x1F: 0x18}                    # the ones that stay a moment, and how long
SENT = {0x19: (4, 0x101, 4, 0xFFF7), 0x1B: (4, 0x202, 5, 0xFFFA), 0x1C: (4, 0x202, 5, 0xFFFA),   # the ones knocked flying
        0x1D: (2, 0x101, 4, 0xFFFC), 0x1F: (2, 0x201, 6, 0xFFF9), 0x45: (2, 0x101, 5, 0xFFF6)}
PIPE = 2                    # health a blow with the pipe takes
SLOTS = (*range(0xBC80, 0xB880, -0x80), *range(0xBD00, 0xC880, 0x80))
KEEP = 0x02, 0x04, 0x06, 0x34, 0x50         # parts of a thing that stay with it: looks, how much use is left


class Hands:
    def reset_hands(self):
        self.off, self.carried, self.swap, self.flying, self.settling = None, [None, None], None, [], {}
        self.landing = []                                    # thrown things waiting for what they broke to be gone
        self.aimed, self.stunned, self.grabbed, self.knee, self.kick = None, False, None, 0, 0
        self.hit_from, self.health_was = None, 0
        self.reset_combat()

    # ---------------- what the views need to know
    @property
    def act(self): return self.w(PLAYER + 0x30) >> 8 & 0xFE

    @property
    def ready(self):
        """On your feet and doing nothing in particular: the moment to pick up or put down."""
        return bool(self.playing and not self.paused and not self.calling and self.player and self.player.height < 2 and self.act in STANDING and not self.swap)

    def in_left(self):
        if self.carried[0]: return self.carried[0]["look"]
        if self.swap and self.swap["hand"] == 0: return self.in_hand() if self.weapon is not None else None
        return self.off["look"] if self.off else None

    def in_right(self):
        if self.carried[1]: return self.carried[1]["look"]
        if self.swap and self.swap["hand"] == 0: return self.swap["right"]["look"] if self.swap["right"] else None
        return self.in_hand() if self.weapon is not None else None

    def takes(self, hand):
        """Whether this hand is free to pick something up."""
        return not self.carried[hand]

    def items(self):
        """Things lying in the street that can be picked up."""
        return [t for t in self.things if t.kind in ITEMS and t.height < 3 and not self.w(t.slot + 0x50) & 1] if self.playing else []

    def wielding(self):
        """The kind of weapon in the game's hand, or None. Read from your own side: one just put there isn't drawn until you move."""
        s = self.w(PLAYER + 0x5E)
        return self.w(s) >> 8 if 0xB900 <= s < 0xDA00 and self.w(s) >> 8 in WEAPONS and self.holder(s) == PLAYER else None

    # ---------------- things in and out of the street
    def _set(self, a, v):
        """Change the running game, and our copy of it too: several things can move in one tick, and the second must see the first."""
        self._poke(a, v); self.raw[16 + a + 1], self.raw[16 + a] = int(v) >> 8 & 255, int(v) & 255

    def _words(self, slot): return [self.w(slot + a) for a in range(0, 0x80, 2)]

    def _free_slot(self): return next((s for s in SLOTS if not self.w(s) >> 8), None)

    def _take(self, slot):
        """Take a thing out of the game, remembering everything about it."""
        words = self._words(slot)
        look = 0x109 if words[0] >> 8 == 0x09 and (words[2] << 16 | words[3]) == self.SMASHED else words[0] >> 8
        for a in range(0, 0x80, 2): self._set(slot + a, 0)
        self.things = [t for t in self.things if t.slot != slot]
        return dict(kind=words[0] >> 8, look=look, words=words)

    def _put(self, item, x, ground):
        """Lay a thing in the street. The game sets it up afresh; what is its own comes back a moment later."""
        s = self._free_slot()
        if s is None: return None
        for a in range(0, 0x80, 2): self._set(s + a, 0)
        x = max(self.cam[0] + 16, min(self.cam[0] + self.width - 24, x))
        for a, v in ((0, item["kind"] << 8), (0x10, x), (0x14, max(2, min(110, (ground - self.floor) * 2))), (0x18, self.floor)): self._set(s + a, v)
        self.settling[s] = [item, 2]
        return s

    def _arm(self, item):
        """Put a weapon straight into the game's hand."""
        s = self._free_slot()
        if s is None: return False
        words = list(item["words"]); face = self.w(PLAYER + 0x30) >> 8 & 1
        words[0x50 // 2] = words[0x50 // 2] & 0xFF00 | 1; words[0x52 // 2] = PLAYER; words[0x30 // 2] = 0x0400
        for a in range(0x1C, 0x28, 2): words[a // 2] = 0
        for k, v in enumerate(words): self._set(s + k * 2, v)
        self._set(PLAYER + 0x5E, s); self._set(PLAYER + 0x60, item["kind"] << 8); self._set(PLAYER + 0x30, (0x30 | face) << 8)
        self.weapon = item["kind"]
        return True

    def _disarm(self):
        """Take the weapon out of the game's hand. None: there is none."""
        if self.wielding() is None: return None
        s = self.w(PLAYER + 0x5E)
        item = self._take(s); face = self.w(PLAYER + 0x30) >> 8 & 1
        self._set(PLAYER + 0x5E, 0); self._set(PLAYER + 0x60, 0); self._set(PLAYER + 0x30, (0x02 | face) << 8)
        self.weapon = None
        return item

    # ---------------- blows with a weapon that isn't in the game's hand
    def swing(self, hand):
        """About to punch: a weapon in the left hand, or one only gripped in either, goes into the game's hand for the blow."""
        if self.swap or not self.ready: return
        held = self.carried[hand]
        item = held if held and held["kind"] in WEAPONS else None if held or hand else self.off
        if not item: return
        right = self._disarm()
        if self._arm(item):
            self.swap = dict(right=right, age=0, hand=hand, gripped=item is held)
            if item is held: self.carried[hand] = None
            else: self.off = None
        elif right: self._arm(right)

    def _swap_back(self):
        """The blow is over: the weapon comes out of the game's hand and goes back where it was."""
        swap, self.swap = self.swap, None
        item, right = self._disarm(), swap["right"]      # gone, if it was thrown or knocked away
        if swap["gripped"]: self.carried[swap["hand"]] = item
        else: self.off = item
        if right and not self._arm(right): self._put(right, self.player.x, self.player.ground)

    # ---------------- picking up, carrying, using, throwing
    def _feet(self): return self.player.x, self.player.ground

    def _consume(self, item):
        """Eat it, or put the money away: lay it at your feet and let the game do the picking up."""
        if self._put(item, *self._feet()) is None: return False
        self.queue.extend([set()] * 8 + [{0}] * 3 + [set()] * 2)          # 0: the punch button
        return True

    def _equip(self, item, hand):
        if hand == 1:
            old = self._disarm()
            if old: self._put(old, self.player.x + self.player.face * 18, self.player.ground)
            return self._arm(item)
        if self.off: self._put(self.off, self.player.x - self.player.face * 18, self.player.ground)
        self.off = item
        return True

    def use(self, hand, slot=None):
        """A trigger: take the thing you point at (slot), or the one you carry, and equip it or eat it."""
        if not self.ready or self.queue: return False
        if self.carried[hand]: item = self.carried[hand]
        elif slot is not None and any(t.slot == slot for t in self.items()): item = self._take(slot)
        else: return False
        done = self._equip(item, hand) if item["kind"] in WEAPONS else self._consume(item)
        if done: self.carried[hand] = None
        elif not self.carried[hand]: self._put(item, *self._feet())
        return done

    def grip(self, hand, slot):
        """Pick something up just to hold it."""
        if self.carried[hand] or not self.ready or (hand == 1 and self.weapon is not None) or (hand == 0 and self.off): return False
        if not any(t.slot == slot for t in self.items()): return False
        self.carried[hand] = self._take(slot)
        return True

    def loosen(self, hand):
        """Grip on an equipped weapon: now it is only held, to drop or throw."""
        if self.carried[hand] or not self.ready: return False
        if hand: item = self._disarm()
        else: item, self.off = self.off, None
        self.carried[hand] = item
        return item is not None

    def gripping(self, hand):
        """Something is only gripped in this hand, even if it is in the middle of a blow with it."""
        return bool(self.carried[hand] or self.swap and self.swap["gripped"] and self.swap["hand"] == hand)

    def let_go(self, hand, way=None):
        """Open the hand. way: (along the street, up it) thrown that way; None: it just drops at your feet."""
        if self.swap and self.swap["gripped"] and self.swap["hand"] == hand:      # a throw looks like a punch: call the punch off
            self.queue.clear(); self._swap_back()
        item = self.carried[hand]
        if not item or not self.player: return
        self.carried[hand] = None; p = self.player
        if way is None or not math.hypot(*way):
            self._put(item, p.x + p.face * 12, p.ground); return
        dx, dz = way; n = math.hypot(dx, dz); dx, dz = dx / n, dz / n
        best = None
        for t in self.things:                              # a little help: at whoever is nearly in line
            if not (self._hittable(t) or self._breakable(t)): continue
            ex, ez = t.x - p.x, (t.ground - p.ground) * 2; far = math.hypot(ex, ez)
            if 8 < far < THROW + 16 and (ex * dx + ez * dz) / far > .9 and (best is None or far < best[0]): best = far, ex / far, ez / far
        if best: _, dx, dz = best
        self.flying.append(dict(item=item, x=p.x, ground=p.ground, up=44.0, vx=dx * THROW / FLIGHT, vg=dz * THROW / FLIGHT / 2, age=0, was=(p.x, 44.0, p.ground)))

    def drop_all(self):
        """A blow knocks everything out of your hands."""
        if not self.player: return
        for hand in (0, 1): self.let_go(hand)
        if self.off: self._put(self.off, self.player.x - self.player.face * 16, self.player.ground); self.off = None

    def _hittable(self, t):
        return t.foe and t.pieces and 0 <= t.hp < 0x400 and t.height < 40 and not self.shut_in(t)

    def _hit(self, t):
        """As a blow with the pipe."""
        self._set(t.slot + 0x32, t.hp - PIPE); t.hp -= PIPE
        if t.kind in range(0x20, 0x29):                    # the ordinary ones are also knocked off their feet
            self._set(t.slot + 0x3E, PLAYER); self._set(t.slot + 0x30, 0x0300)
        elif t.hp < 0: self._finish(t)

    def _breakable(self, t):
        return t.kind in BREAKS and t.pieces and self.w(t.slot + 0x30) >> 8 == 1 and not self.w(t.slot) & 0x10

    def _break(self, t):
        """Write what the game itself writes into a thing the moment a punch breaks it."""
        words = {0x30: 0x0300 if t.kind == 0x11 else 0x0200, 0x3A: 0, 0x3E: PLAYER}
        if t.kind in SHAKES: words[0x46] = SHAKES[t.kind]; words[0] = self.w(t.slot) | 4
        if t.kind in SENT:
            n, turn, rise, up = SENT[t.kind]
            words.update({0x02: 0, 0x08: n, 0x0C: turn, 0x1C: rise, 0x24: up})
        for a, v in words.items(): self._set(t.slot + a, v)

    def _fly(self):
        for f in list(self.flying):
            f["age"] += 1; k = f["age"] / FLIGHT; f["was"] = f["x"], f["up"], f["ground"]
            f["x"] += f["vx"]; f["ground"] = max(self.floor + 1, min(self.floor + 55, f["ground"] + f["vg"]))
            f["up"] = max(0.0, 44 * (1 - k * k) + 14 * math.sin(math.pi * k))
            struck = next((t for t in self.things if self._hittable(t) and abs(t.x - f["x"]) < 18 and abs(t.ground - f["ground"]) < 14), None)
            if struck: self._hit(struck); self.hits = PIPE
            else:
                struck = next((t for t in self.things if self._breakable(t) and abs(t.x - f["x"]) < 20 and abs(t.ground - f["ground"]) < 22), None)
                if struck: self._break(struck); self.hits = 1
            if struck or f["age"] >= FLIGHT:
                self.flying.remove(f)
                # the game clears places in its list as a thing breaks: wait, or what you threw is swept up with it
                if struck and not struck.foe: self.landing.append([40, f["item"], f["x"], f["ground"]])
                else: self._put(f["item"], f["x"], f["ground"])
        for d in list(self.landing):
            d[0] -= 1
            if d[0] <= 0: self.landing.remove(d); self._put(*d[1:])

    def _blow_from(self):
        """(along the street, up it) from you to whoever just hit you. The game turns you to face a blow."""
        p = self.player; face = p.face or 1
        near = [t for t in self.things if t.foe and t.pieces and abs(t.x - p.x) < 90 and abs(t.ground - p.ground) < 24]
        if not near: return face, 0.0
        t = min(near, key=lambda t: ((t.x - p.x) * face < 0, abs(t.x - p.x) + 2 * abs(t.ground - p.ground)))
        return (t.x - p.x) or face, t.ground - p.ground

    # ---------------- once a tick
    def _hands_tick(self):
        for s, (item, wait) in list(self.settling.items()):
            if wait: self.settling[s][1] -= 1; continue
            del self.settling[s]
            if self.w(s) >> 8 == item["kind"] and item["kind"] in WEAPONS:
                for a in KEEP:
                    if a == 0x50: self._set(s + a, item["words"][a // 2] & 0xFF00 | self.w(s + a) & 0xFE)    # never the "in someone's hand" mark
                    elif a != 0x04 and a != 0x06 or item["look"] == 0x109: self._set(s + a, item["words"][a // 2])
        if self.paused: return
        act = self.act; p = self.player
        health = self.w(0xB800 + 0x32)
        if p and act in HURT and (not self.stunned or health < self.health_was): self.hit_from = self._blow_from()
        self.stunned, self.health_was = act in HURT, health
        self.knee = self.knee + 1 if act in KNEES else 0
        self.kick = self.kick + 1 if act in KICKS else 0
        near = [t for t in self.things if t.foe and t.pieces and abs(t.x - p.x) < 56 and abs(t.ground - p.ground) < 14] if p and act in HOLDING else []
        self.grabbed = min(near, key=lambda t: abs(t.x - p.x)) if near else None
        if self.swap:
            self.swap["age"] += 1
            over = self.swap["age"] > 8 and not self.queue and act in STANDING
            if self.stunned or over or self.swap["age"] > 120: self._swap_back()
        if self.stunned: self.drop_all()
        self._fly()
