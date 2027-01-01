"""Runs YOUR Streets of Rage 1 ROM in the Genesis Plus GX core and reads what is happening in it:
where every fighter really stands, the level map, the health bars, the sound.
Addresses are for the World (Rev A) ROM."""
import collections, ctypes as C, hashlib, json, math, os, struct, sys, zlib
import numpy as np
import debug, font
from hands import Hands, HURT, HOLDING
from combat import Combat
os.environ.setdefault("PYOPENGL_ERROR_CHECKING", "0")    # much faster drawing

HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.join(HERE, "genesis_plus_gx_libretro." + ("dll" if os.name == "nt" else "so"))
FPS = 59.92
B, SPECIAL, START, UP, DOWN, LEFT, RIGHT, JUMP = 0, 1, 3, 4, 5, 6, 7, 8
ROM_SIZE = 0x80000

ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
BATCH = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL = C.CFUNCTYPE(None)
STATE = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)

class GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p),
                ("size", C.c_size_t), ("meta", C.c_char_p)]

# offsets inside the core's save state
WRAM = 16
SAT = WRAM + 0x10000 + 0x2000 + 1 + 4 + 0x10
VRAM = SAT + 0x400
CRAM, VSRAM, REGS = VRAM + 0x10000, VRAM + 0x10080, VRAM + 0x10100

SAVE = os.path.join(HERE, "continue.sav")
# work RAM (FF0000 + ...)
MODE, ROUND, SECTION, PAUSED = 0xFF00, 0xFF02, 0xFF04, 0xFA46
CONTINUES, OVER = 0xFF1A, (0x0C, 0x0E)                  # continues left; the modes that follow a game over
CLEARED, CREDITS, LEVEL = 0x18, 0x24, 0xFFC6                  # a round is won, the ending; low byte of LEVEL: easy, normal, hard, hardest
MENU, SELECT, STARTING, LOADING, PLAYING = 0x12, 0x22, 0x28, 0x14, 0x16    # values of MODE
MENU_LINE, LINE_2P = 0xB840, 104                         # start menu: which line; where 2 PLAYERS is drawn
CAM_X, CAM_Y, CAM_MAX, CAM_DONE = 0xE002, 0xE00E, 0xE01A, 0xE01E
CLOCK = 0xFB58                                           # frames until the timer drops by one
CAM_MIN = 0xE0D0                                         # unused by the game: how far back we let it scroll
PLAYER, PARTNER, SLOTS = 0xB800, 0xB880, range(0xB900, 0xDA00, 0x80)      # 0x80 bytes each; the partner is only there in the original's demo
YOUR_TILES, THEIR_TILES = range(0x580, 0x5C0), range(0x5C0, 0x600)
SMASHED = 0x6FCAE                                        # the drawings of a broken bottle
CALL = 0x29                                              # the police car being called (your special)
CAR = 768                                                # how far back down the street it stops
FOE_KINDS, BOSS_KINDS = set(range(0x20, 0x3F)) - {CALL}, range(0x55, 0x60)
BREAKABLE = {0x18, 0x19, 0x1B, 0x1C, 0x1D, 0x41, 0x45}
PICKUPS = {0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x3F, 0x40, 0x47, 0x48, 0x4B, 0x4C}    # lying in the street, taken with a punch
WEAPONS = {0x08, 0x09, 0x0A, 0x0B, 0x0C}
SHUTTERS = 1680, 2656, 3440                               # round 1: left edge of each one
GRAB, GRAB_WIDE = 20, 7                                  # how near you must stand
REACH, REACH_WIDE = 62, 36                               # first person: how far your punches carry along / across the street
LAYERS = ((0xE000, 0x0000), (0xE100, 0x2000))            # layer A, layer B: settings, map

# small changes to the running game (never to your file), so the street can also scroll backwards:
# the camera's lower limit is read from CAM_MIN's place in each layer's settings instead of from
# "furthest point reached", and we keep that furthest point up to date ourselves
PATCHES = ((0x19078, "2229001e", "222900d0"), (0x195C8, "23690002001e", "4e714e714e71"))


class Sound:
    """Plays the core's audio as back-to-back chunks on one mixer channel."""
    CHUNK, MOST = 2048 * 4, 8192 * 4            # bytes: 46 ms chunks, never over 190 ms behind

    def __init__(self):
        self.buf, self.channel = bytearray(), None
        try:
            import pygame
            pygame.mixer.init(44100, -16, 2, 512, allowedchanges=0)
            self.mixer, self.channel = pygame.mixer, pygame.mixer.Channel(0)
            pygame.mixer.set_reserved(1)                  # the game's own channel: nothing else may take it
        except Exception as e: print("No sound:", e)

    def ding(self):
        """A little bell, over whatever the game is playing."""
        if not self.channel: return
        t = np.arange(int(44100 * .7)) / 44100
        wave = (np.sin(2 * np.pi * 1318.5 * t) + .6 * np.sin(2 * np.pi * 1976 * t) * (t > .07)) * np.exp(-6 * t) * 9000
        self.mixer.Sound(buffer=np.repeat(wave.astype(np.int16), 2).tobytes()).play()

    def push(self, data):
        if not self.channel: return
        self.buf += data
        if len(self.buf) > self.MOST: del self.buf[:len(self.buf) - self.CHUNK]
        if len(self.buf) >= self.CHUNK and self.channel.get_queue() is None:
            chunk = self.mixer.Sound(buffer=bytes(self.buf)); self.buf.clear()
            (self.channel.queue if self.channel.get_busy() else self.channel.play)(chunk)

    def close(self):
        if self.channel: self.mixer.quit(); self.channel = None


class Thing:
    """A fighter, weapon, barrel... with its true position in the level."""
    __slots__ = "slot kind x ground height face hp tile pieces pos prev sure foe".split()


class Game(Combat, Hands):
    VSRAM, SMASHED = VSRAM, SMASHED
    def __init__(self, rom, sound=True):
        if not os.path.exists(CORE): sys.exit("The emulator core (genesis_plus_gx_libretro) is missing from this folder")
        self.pad, self._pic = set(), np.zeros((224, 320), np.uint16)
        self.sound = Sound() if sound else None
        self.cbs = [ENV(lambda cmd, d: cmd == 10), VIDEO(self._video),
                    AUDIO(lambda l, r: None), BATCH(self._audio), POLL(lambda: None),
                    STATE(lambda port, dev, idx, i: int(port == 0 and i in self.pad))]
        core = self.core = C.CDLL(CORE)
        core.retro_serialize_size.restype = C.c_size_t
        core.retro_serialize.argtypes = [C.c_void_p, C.c_size_t]
        core.retro_unserialize.argtypes = [C.c_void_p, C.c_size_t]
        core.retro_load_game.restype = C.c_bool
        core.retro_get_memory_data.restype = C.c_void_p
        for name, cb in zip(("environment", "video_refresh", "audio_sample",
                             "audio_sample_batch", "input_poll", "input_state"), self.cbs):
            getattr(core, "retro_set_" + name)(cb)
        core.retro_init()
        with open(rom, "rb") as f: self.rom = f.read()
        if len(self.rom) < ROM_SIZE or b"BARE KNUCKLE" not in self.rom[0x100:0x200] or \
           any(self.rom[a:a + len(old) // 2] != bytes.fromhex(old) for a, old, _ in PATCHES):
            sys.exit("This mod needs the Streets of Rage (World) (Rev A) ROM; that file is something else.")
        self._rombuf = C.create_string_buffer(self.rom, len(self.rom))
        info = GameInfo(os.fsencode(rom), C.cast(self._rombuf, C.c_void_p), len(self.rom), None)
        if not core.retro_load_game(C.byref(info)): sys.exit("The core could not load that ROM")
        core.retro_cheat_set.argtypes = [C.c_uint, C.c_bool, C.c_char_p]; n = 0
        words = lambda t: sum(int(t[k:k + 4], 16) for k in range(0, len(t), 4))
        total = struct.unpack_from(">H", self.rom, 0x18E)[0] + sum(words(new) - words(old) for _, old, new in PATCHES)
        for a, _, new in PATCHES + ((0x18E, "", f"{total & 0xFFFF:04X}"),):      # the last: the game checks its own sum
            # as cheat codes: your file is never changed
            for k in range(0, len(new), 4): core.retro_cheat_set(n, True, f"{a + k // 2:06X}:{new[k:k + 4].upper()}".encode()); n += 1
        self.state = C.create_string_buffer(core.retro_serialize_size())
        self.raw = np.frombuffer(self.state, np.uint8)
        self.pokes = np.ctypeslib.as_array(C.cast(core.retro_get_memory_data(2), C.POINTER(C.c_uint8)), (0x10000,))
        self.paused, self.letters = False, []
        self.playing, self.tick, self.things, self.player, self.loose = False, 0, [], None, []
        self.storm = 0
        self.queue, self.want_face, self.face, self.look = collections.deque(), 1, 1, 0.0
        self.mode, self.rush, self.epoch = 0, False, 0
        self.cam, self.fgcam, self.scene, self.floor = (0, 0), (0, 0), None, 160
        self.hits = self.hurt = 0
        self.hp_seen = {}
        self.dropping, self.stood = False, None
        self.far_spawns, self.backtrack, self.street = False, False, None    # set by the views
        self.foes, self.born = [], {}
        self.weapon, self.trip, self.hero = None, 0, 0
        self.cheats, self.wanted, self.jump, self.guests, self.bosses = dict(health=False, ko=False, speed=1), collections.deque(), None, {}, set()
        self.knock, self.pickup, self.held = 0, None, set()
        self.long_arms, self.lean, self.lean_for, self.calling, self.where = False, (0, 0), 0, False, 0
        self.lately = collections.deque(maxlen=4)
        self.start_x, self.furthest, self.clock = None, 0, None
        self.middle, self.middle_was = 160.0, 160.0
        self.menu_state, self.menu_age, self.menu_line, self.last_dir = None, 0, 0, DOWN
        self.began, self.saved_stage, self.wants_continue = False, None, False
        self.beaten = None                                   # how hard it was, once the game has been finished
        self.was_held, self.push, self.push_way = set(), 0, set()
        self.reset_hands()
        self.last_save = self._read_save()
        self.step(set())

    # ---- callbacks
    def _video(self, d, w, h, pitch):
        if d: self._pic = np.frombuffer(C.string_at(d, pitch * h), np.uint16).reshape(h, -1)[:, :w]

    def _audio(self, d, n):
        if self.sound: self.sound.push(C.string_at(d, n * 4))
        return n

    def picture(self):
        """The original 2D screen, for menus and cutscenes."""
        a = self._pic
        rgb = np.dstack(((a >> 11) << 3, ((a >> 5) & 63) << 2, (a & 31) << 3)).astype(np.uint8)
        if self.mode == MENU and rgb.shape[0] >= 200:
            y = LINE_2P; shown = rgb[y:y + 8, 128:210].any()
            rgb[y - 1:y + 9, 124:216] = 0                    # 2 PLAYERS stays hidden for now
            if self.last_save and shown: font.stamp(rgb, 128, y, f"CONTINUE  ROUND {self.last_save[0]}")
        return rgb

    # ---- memory helpers (words are byte-swapped inside the core)
    def w(self, a): return int(self.raw[WRAM + a + 1]) << 8 | int(self.raw[WRAM + a])
    def sw(self, a):
        v = self.w(a); return v - 0x10000 if v & 0x8000 else v
    def pos(self, a): return self.sw(a) + self.w(a + 2) / 65536
    def long(self, a): return self.w(a) << 16 | self.w(a + 2)
    def _poke(self, a, v): v = int(v) & 0xFFFF; self.pokes[a + 1], self.pokes[a] = v >> 8, v & 255

    # ---- one tick of the game
    def punch(self, stick=(), hand=None):
        """Throw a punch; first turn the character to where you are looking. hand: 0 the left, if that matters."""
        if len(self.queue) > 9 or self.paused: return
        if self.playing and self.stunned: return             # nothing doing until you have recovered
        if self.playing and self.assisted_punch(): return
        if hand is not None: self.swing(hand)
        if self.cheats["ko"] and self.playing and not self.knock: self.knock = 9
        turned = self.long_arms and self.playing and self.act not in HOLDING and self._reach()
        if self.playing and self.face != self.want_face and (turned or not ({LEFT, RIGHT} & set(stick))):
            self.queue.extend([{RIGHT if self.want_face > 0 else LEFT}] * 2)
        self.queue.extend([{B}] * 3 + [set()] * 2)

    @property
    def demo(self):
        """The original playing by itself, two fighters at once: always watched from across the street."""
        return bool(self.w(PARTNER) >> 8)

    def _reach(self):
        """The original only lands a punch on someone almost level with you up or down the street,
        which is hard to judge from inside. So while you swing, step into line with whoever is in
        front of your fists, and back again afterwards. What you see does not move."""
        p, best, yaw = self.player, None, self.look
        if not p: return False
        for t in self.things:
            foe = t.foe and t.pieces and 0 <= t.hp < 0x400
            if not (foe or t.kind in BREAKABLE and t.pieces) or self.lurking(t): continue
            dx, dy = t.x - p.x, t.ground - p.ground
            if abs(dx) > REACH or abs(dy) > REACH_WIDE: continue
            away = math.hypot(dx, dy * 2)
            if away > 24 and (dx * math.cos(yaw) - dy * 2 * math.sin(yaw)) / away < .45: continue      # not where you look
            score = away + (0 if foe else 200)
            if best is None or score < best[0]: best = score, dx, dy
        if not best: return False
        _, dx, dy = best
        if abs(dx) > 8: self.want_face = 1 if dx > 0 else -1
        lean = int(dx - self.want_face * 22) if abs(dx) < 12 else 0, int(dy) if abs(dy) > 5 else 0
        self._shift(lean[0] - self.lean[0], lean[1] - self.lean[1]); self.lean, self.lean_for = lean, 13
        return True

    def _near_pickup(self):
        """What a punch would pick up right now, or None."""
        p = self.player
        if not p or p.height > 1 or self.weapon is not None or self.calling: return None
        near = [t for t in self.things if t.kind in PICKUPS and t.pieces and t.height < 3 and not self.w(t.slot + 0x50) & 1
                and abs(t.x - p.x) <= GRAB and abs(t.ground - p.ground) <= GRAB_WIDE]
        return min(near, key=lambda t: abs(t.x - p.x) + abs(t.ground - p.ground) * 2) if near else None

    def overboard(self, t):
        """Round 5: someone waiting over the side, to vault up onto the deck. The original draws them well below
        their own feet, out of the way; in 3D that showed them through the planks."""
        return self.scene[0] == 4 and t.foe and bool(t.pieces) and max(q[1] + q[3] * 8 for q in t.pieces) + self.cam[1] - (t.ground - t.height) > 32

    def lurking(self, t):
        """Someone over the side of the ship, or behind a roller shutter. The original only hides them behind the picture: they hang
        18 pixels up against the wall until it is open, then come down into the street."""
        if self.overboard(t): return True
        return t.foe and 0 < t.height <= 18 and t.ground <= 162 and self.scene[0] == 0 and self.w(t.slot + 2) == 1 and self.w(t.slot + 0x30) >> 8 != 3 \
            and any(abs(t.x - X - 32) < 2 for X in SHUTTERS)

    def shut_in(self, t):
        """Still behind a shutter that is less than two thirds up: nothing you do out here reaches them."""
        return self.lurking(t) and min((s.height for s in self.things if s.kind == 0x54 and abs(s.x + 32 - t.x) < 8), default=99) < 84

    def _shift(self, dx, dy):
        if dx: self._poke(PLAYER + 0x10, self.sw(PLAYER + 0x10) + dx)
        if dy: self._poke(PLAYER + 0x14, max(2, min(112, self.sw(PLAYER + 0x14) + dy * 2)))

    def teleport(self, x, ground):
        """Put the character somewhere else on the visible stretch of street."""
        if self.paused or not self.player or self.player.height > 1: return False
        self.lean = 0, 0; self._place(PLAYER, x, ground)
        return True

    def _place(self, slot, x, ground):
        for a, v in ((0x10, x), (0x14, (ground - self.floor) * 2)): self._poke(slot + a, v); self._poke(slot + a + 2, 0)

    # ---- start menu, continue, saving
    def _restore(self, data):
        self.core.retro_unserialize(data, len(data)); self.queue.clear(); self.epoch += 1; self.lean = 0, 0; self.calling = False
        self.born, self.hp_seen, self.things, self.clock, self.start_x = {}, {}, [], None, None
        self.reset_hands()

    def _one_at_a_time(self, held):
        """A push of the stick moves one line; holding it repeats at an easy pace."""
        way = held & {UP, DOWN, LEFT, RIGHT}
        self.push = self.push + 1 if way and way == self.push_way else 0
        self.push_way = way
        return held if self.push % 22 < 3 else held - way

    def _start_menu(self, held):
        """The original menu, with CONTINUE where 2 PLAYERS was (skipped when nothing is saved)."""
        fresh, self.was_held = held - self.was_held, set(held)
        if self.menu_line == 1:
            if not self.last_save: return {self.last_dir} if self.tick % 8 < 2 else set()
            if START in fresh: self.wants_continue = True
            return held - {START, B, SPECIAL, JUMP}
        return held

    def ding(self):
        if self.sound: self.sound.ding()

    def to_menu(self):
        self.began, self.paused = False, False
        if self.menu_state: self._restore(self.menu_state)
        else: self.core.retro_reset(); self.queue.clear(); self.epoch += 1; self.rush = True
        self.step(set())

    def _read_save(self):
        """The level reached last time, or None."""
        try:
            with open(SAVE, "rb") as f: head = json.loads(f.readline()); body = zlib.decompress(f.read())
            if head["rom"] == hashlib.md5(self.rom).hexdigest() and len(body) == len(self.state): return head["stage"], body
        except (OSError, ValueError, KeyError, TypeError, zlib.error): pass
        return None

    def _forget_save(self):
        """Game over with no continues left: there is nothing to carry on from."""
        if not self.began: return                            # the title's own demo
        self.last_save, self.began, self.saved_stage = None, False, None
        try: os.remove(SAVE)
        except OSError: pass

    @property
    def can_continue(self): return self.last_save[0] if self.last_save else None

    def continue_game(self):
        if not self.last_save: return
        stage, body = self.last_save
        self._restore(body); self.began, self.saved_stage = True, stage
        self.step(set())

    def _keep_level(self):
        """Remember the moment a round begins, so Continue can go back to it."""
        stage = self.scene[0] + 1
        if not self.began or self.saved_stage == stage or not self.player or self.still < 20: return      # once you are standing
        self.saved_stage = stage; body = self.state.raw
        self.last_save = (stage, body)
        try:
            with open(SAVE + ".new", "wb") as f:
                f.write(json.dumps({"stage": stage, "rom": hashlib.md5(self.rom).hexdigest()}).encode() + b"\n" + zlib.compress(body, 1))
            os.replace(SAVE + ".new", SAVE)
        except OSError as e: print("Could not save your progress:", e)

    # ---- walking back the way you came (the original only scrolls forwards)
    def _camera(self):
        """Round 8 runs right to left and round 7 is a lift, so those keep the original camera."""
        x, rnd = self.cam[0], self.scene[0]
        if not self.calling: self.trip = 0
        elif x < self.where - 4 and self.trip == 0: self.trip = 1
        elif x >= self.where and self.trip == 1: self.trip = 2       # and back again
        if self.calling and self.trip < 2:                   # the picture runs back to the police car, stops there and follows the shot
            stop = max(0, self.where - CAR)                  # just as far as in the original, also when you had walked back
            if self.trip == 0 or self.sw(CAM_DONE) <= self.where - 1: self._poke(CAM_DONE, stop)
            self._poke(CAM_MIN, stop); self._poke(CAM_MIN + 2, 0); return
        if self.start_x is None: self.start_x = x; self.furthest = x
        if rnd >= 6:
            low = self.sw(CAM_DONE) if rnd == 7 else x
            if rnd == 7: self._poke(CAM_MAX, x)
        else:
            self.furthest = max(self.furthest, x)
            low = self.start_x if self.backtrack else self.furthest
            self._poke(CAM_DONE, self.furthest)
            if self.furthest - x > 60 and not self.paused: self._poke(CLOCK, 90)     # time waits while you wander back
        self._poke(CAM_MIN, low); self._poke(CAM_MIN + 2, 0)

    # ---- the debug menu
    def spawn(self, what):
        """Put someone or something in the street a few steps in front of you."""
        kind = debug.WHO[what][0] if isinstance(what, str) else what
        free = [s for s in (*range(0xBC80, 0xB880, -0x80), *range(0xBD00, 0xC880, 0x80)) if not self.w(s) >> 8]
        if not free or not self.player: return False
        s, p = free[0], self.player; way = 1 if math.cos(self.look) >= 0 else -1; gap = 96 if isinstance(what, str) else 44
        x = p.x + way * gap; low, high = self.cam[0] + 16, self.cam[0] + self.width - 16
        if not low < x < high: x = p.x - way * gap
        for a in range(0, 0x80, 2): self._poke(s + a, 0)
        for a, v in ((0, kind << 8), (0x10, max(low, min(high, x))), (0x14, max(2, min(110, (p.ground - self.floor) * 2))), (0x18, self.floor)): self._poke(s + a, v)
        self.born[s] = self.tick
        if isinstance(what, str): self.guests[s] = what
        return True

    def _finish(self, t):
        """Put a foe in the state the game itself uses for someone who has just taken their last hit."""
        s, last = t.slot, {0x32: 0xFFFF, 0x30: 0x300}
        if self.sw(s + 0x32) < 0: return
        if t.kind in range(0x20, 0x28) or t.kind == 0x2A: last.update({0x50: 0x1800 | self.w(s + 0x50) & 255, 0x3E: PLAYER, 0xA: 0, 0xC: 0x101})
        elif t.kind in (0x55, 0x56, 0x57, 0x58):
            last.update({8: 10, 0xA: 0, 0xC: 0xFF, 0x1C: 5, 0x1E: 0, 0x24: 0xFFFB, 0x26: 0, 0x36: 2, 0x62: 0x1E02, 0x6C: 0}); self._poke(s, self.w(s) | 0x20)
        elif t.kind == 0x30: last.update({0x30: 0x600, 0x1C: 0xFFFC, 0x1E: 0x8000, 0x24: 0xFFF8, 0x26: 0, 0x5A: 0, 0x5E: 0xFFFF, 0x60: 0xD000})
        elif t.kind == 0x35: last.update({0x30: 0xE00, 0x36: 2, 0x3E: PLAYER, 0x5A: self.w(s + 0x5A) & 0xFF00})      # from the first step of his fall, or he never finishes it
        else: return
        for a, v in last.items(): self._poke(s + a, v)

    def _debug(self):
        for t in self.things:
            if t.kind in BOSS_KINDS and 0 < t.hp < 0x100: self.bosses.add((t.slot, t.kind))
        self.bosses = {(s, k) for s, k in self.bosses if self.w(s) >> 8 == k}
        for s in [s for s, who in self.guests.items() if self.w(s) >> 8 != debug.WHO[who][0]]:
            if self.tick - self.born.get(s, 0) > 3: del self.guests[s]
        for s, who in self.guests.items():
            if who in debug.PLAIN and self.long(s + 4): self._poke(s + 0xE, 0x225C)
        if self.paused: return
        if self.cheats["health"] and 0 <= self.sw(PLAYER + 0x32) < 80: self._poke(PLAYER + 0x32, 80)
        if self.cheats["ko"]:
            for t in self.things:
                if t.foe and 0 < t.hp < 0x400: self._poke(t.slot + 0x32, 0)
        if self.knock:                                       # one punch, and everybody on the screen goes down
            self.knock -= 1
            if not self.knock:
                for t in self.things:
                    if t.foe and t.pieces and self.w(t.slot + 0x30) and not self.shut_in(t) and self.cam[0] - 200 <= t.x <= self.cam[0] + self.width + 200: self._finish(t)      # you see further than the original did
        speed, at = self.cheats.get("speed", 1), [self.pos(PLAYER + 0x10), self.pos(PLAYER + 0x14)]
        if speed > 1 and self.stood and self.held & {LEFT, RIGHT, UP, DOWN} and not self.calling and not any(self.lean) and self.sw(PLAYER + 0x32) >= 0:
            step = [a - b for a, b in zip(at, self.stood)]   # walk each step two or three times over
            for i, (off, low, high) in enumerate(((0x10, self.cam[0] + 14, self.cam[0] + self.width - 22), (0x14, 2, 112))):
                if 0 < abs(step[i]) < 6: at[i] = max(low, min(high, at[i] + step[i] * (speed - 1))); self._poke(PLAYER + off, math.floor(at[i])); self._poke(PLAYER + off + 2, int(at[i] % 1 * 65536))
        self.stood = at
        if self.wanted and not self.queue and self.still > 5 and self.spawn(self.wanted[0]): self.wanted.popleft()
        if self.jump is not None and not self.queue:
            self._poke(ROUND, self.jump); self._poke(SECTION, 0); self._poke(MODE, STARTING); self.jump = None; self.epoch += 1; self.start_x = None

    # ---- enemies
    def _drawn_as(self, slot, x, y):
        """The sprite pieces something is made of right now, from its animation in the ROM.
        Works off-screen too. x, y: where its feet are."""
        rom, base = self.rom, self.long(slot + 4)
        if not 0x200 < base < len(rom) - 8 or base & 1 or self.raw[WRAM + slot] & 1: return []     # low byte bit 0: hidden
        p = base + struct.unpack_from(">h", rom, base + (self.w(slot + 8) & 0xFFFE))[0] + 2
        q = p + (self.w(slot + 0xA) >> 8) * 2
        if not 0x200 < q < len(rom) - 8: return []
        v = struct.unpack_from(">H", rom, q)[0] - 2 & 0xFFFF
        flip, off = v >> 15, v & 0x7FFF
        p += off
        if not 0x200 < p < len(rom) - 200: return []
        n = rom[p] + 1; p += 5
        if n > 40: return []
        out, tile = [], self.w(slot + 0xE)
        for k in range(n):
            dy, size, attr, dx = struct.unpack_from(">bBHb", rom, p + k * 5)
            wide = (size >> 2 & 3) + 1
            if flip: attr ^= 0x800; dx = -(dx + wide * 8); dx = (dx + 128) % 256 - 128
            out.append((x + dx, y + dy, wide, (size & 3) + 1, attr + tile & 0xFFFF))
        return out

    def holder(self, slot):
        """Whose hand a weapon is in, if any. The upper byte of the first word is how much use is left in it."""
        return self.w(slot + 0x52) if self.w(slot + 0x50) & 1 else 0

    @property
    def away(self):
        """The special has taken the picture back down the street to the police car."""
        return self.calling and self.cam[0] < self.where - 24

    def looks(self, t):
        """What a thing is to be drawn as: its kind, or 0x109 for a bottle that has been smashed on someone (it then has its own drawings)."""
        return 0x109 if t.kind == 0x09 and self.long(t.slot + 4) == SMASHED else t.kind

    def in_hand(self):
        """What you hold, as it looks now."""
        s = self.w(PLAYER + 0x5E)
        return 0x109 if self.weapon == 0x09 and self.long(s + 4) == SMASHED else self.weapon

    def _yours(self, slot): return slot != PLAYER and self.w(slot) >> 8 in WEAPONS and self.holder(slot) == PLAYER

    def _watch_foes(self):
        """Keep the list for the map, and move new arrivals further off if asked to."""
        self.foes, here = [], set()
        for t in self.things:
            if not t.foe or not t.pieces or not 0 <= t.hp < 0x400: continue      # health 0 is still standing
            here.add(t.slot); x, y = t.x, t.ground
            if t.slot not in self.born:
                self.born[t.slot] = self.tick
                if self.far_spawns and not self.lurking(t) and self.player and self.tick > self.settled and t.kind in FOE_KINDS:
                    gap = x - self.player.x
                    if 100 < abs(gap) < 420:
                        far = self.player.x + gap * 2
                        if self.street: left, right = self.street(None); far = max(left, min(right, far))
                        if abs(far - self.player.x) > abs(gap): self._place(t.slot, far, y); x = far
            self.foes.append((x, y, self.tick - self.born[t.slot], t.slot))
        for slot in [k for k in self.born if k not in here]: del self.born[slot]

    def step(self, held):
        self.tick += 1
        held = set(held)
        if self.wants_continue: self.wants_continue = False; self.continue_game(); return
        if self.queue:
            q = self.queue.popleft()
            if q & {LEFT, RIGHT}: held -= {LEFT, RIGHT, UP, DOWN}
            held |= q
        if held & {UP, DOWN}: self.last_dir = UP if UP in held else DOWN
        if self.playing: pass
        elif self.mode in (MENU, SELECT): held = self._one_at_a_time(held)
        if self.mode == MENU: held = self._start_menu(held)
        elif self.rush and not self.playing: held = {START} if self.tick % 40 < 4 else set()
        if self.dash or self.combo: held -= {LEFT, RIGHT, UP, DOWN, JUMP}
        self._dash()
        self.pad = self.held = held
        self.core.retro_run()
        self.core.retro_serialize(self.state, len(self.state))
        r = self.raw
        self.reg = r[REGS:REGS + 32].tolist()
        before, self.mode = self.mode, self.w(MODE)
        if self.mode == CLEARED != before and self.w(ROUND) == 7: self.beaten = self.w(LEVEL) & 255      # Mr. X is down: the game is finished
        if before == PLAYING and self.mode in OVER and not self.w(CONTINUES) & 255: self._forget_save()     # every continue used up
        self.width = 320 if self.reg[12] & 1 else 256
        self.vram = r[VRAM:VRAM + 0x10000].reshape(-1, 2)[:, ::-1].reshape(-1)
        c = r[CRAM:CRAM + 128].copy().view("<u2")
        self.pal = np.stack([((c >> s) & 7) * 36 for s in (0, 3, 6)], 1).astype(np.uint8)
        self.backdrop = self.pal[self.reg[7] & 63]
        was, self.playing = self.playing, self.mode == PLAYING and self.reg[18] & 31 > 0
        if not self.playing:
            self.paused, self.letters, self.start_x = False, [], None
            self.lean, self.calling = (0, 0), False
            self.things, self.player, self.loose, self.foes, self.born, self.weapon = [], None, [], [], {}, None
            self.guests = {}; self.wanted.clear(); self.knock, self.pickup, self.stood = 0, None, None
            self.reset_hands()
            if self.mode == SELECT: self.began, self.saved_stage = True, None      # choosing a fighter: a real game
            if self.mode == MENU:
                self.menu_line = self.w(MENU_LINE); self.rush = False; self.menu_age += 1
                if self.menu_age == 45 and self.menu_line == 0: self.menu_state = self.state.raw
            else:
                self.menu_age = 0
                if self.mode < MENU: self.began = False      # title and demo: nothing to save
            return
        if not was: self.settled = self.tick + 90            # those already waiting in the street stay put
        self.menu_age = 0
        self.paused = bool(self.w(PAUSED) >> 8)
        scene = (self.w(ROUND) & 7, self.w(SECTION))
        if self.scene is None or scene[0] != self.scene[0]: self.reset_hands(); self.start_x = None; self.saved_stage = self.saved_stage if self.began else None
        self.scene, self.hero, self.partner = scene, min(2, self.w(0xFF1E) >> 8), self.w(0xFF1E) & 255      # who you play: Axel, Adam, Blaze
        self.cam = (self.w(CAM_X), self.sw(CAM_Y))
        self.where = self.where if self.calling else self.cam[0]      # where the picture was before the call
        self.calling = any(self.w(a) >> 8 == CALL for a in SLOTS)
        self._things(self._pieces())
        if any(self.lean) and not self.paused:
            self.lean_for -= 1
            if self.lean_for <= 0: self._shift(-self.lean[0], -self.lean[1]); self.lean = 0, 0
        self.dropping = self.w(PLAYER + 0x30) >> 8 == 0x52     # falling into the street as a round starts
        self.weapon = self.wielding()                         # what you are holding
        self._combat_tick()
        self._hands_tick()
        self.pickup = next((t for t in self.items() if t.slot == self.aimed), None) or self._near_pickup()
        self._watch_foes()
        self._debug()
        self._camera()
        self._keep_level()
        self._hold_middle()

    def _hold_middle(self):
        """The middle of the original's picture, for the view from across the street: it stops where the original's
        stops. While the police are called it waits where it was."""
        if self.away: self.middle_was = self.middle; return
        x = self.cam[0] + self.width / 2
        self.middle_was, self.middle = (x, x) if abs(x - self.middle) > 40 else (self.middle, x)

    def side_x(self, t):
        """t: how far between the last two ticks."""
        return self.middle_was + (self.middle - self.middle_was) * t

    def _pieces(self):
        """The video chip's sprite list, in drawing order."""
        base = (self.reg[5] & (0x7E if self.width == 320 else 0x7F)) << 9
        t = self.vram[base:base + 640].reshape(-1, 4, 2).astype(int)
        t = (t[..., 0] << 8 | t[..., 1]).tolist()
        out, link = [], 0
        for _ in range(80):
            y, size, attr, x = t[link]
            out.append(((x & 0x1FF) - 128, (y & 0x3FF) - 128, ((size >> 10) & 3) + 1,
                        ((size >> 8) & 3) + 1, attr))
            link = size & 0x7F
            if not link or link >= 80: break
        return [p for p in out if -32 < p[0] < self.width and -32 < p[1] < 224]

    def _things(self, pieces):
        old, (cx, cy) = {t.slot: t for t in self.things}, self.cam
        things, fixed, me = [], [], self.sw(PLAYER + 0x10)
        h = self.sw(PLAYER + 0x18)                           # the floor is where the player's feet usually are
        self.still = getattr(self, "still", 0) + 1 if h == getattr(self, "last_h", None) else 0; self.last_h = h
        if self.still > 45 and 100 < h < 200 or self.start_x is None and 100 < h < 200: self.floor = h
        for slot in (PLAYER, PARTNER, *SLOTS):
            kind, flags = self.w(slot) >> 8, self.w(slot) & 255
            if not kind: continue
            t = Thing()
            t.slot, t.kind, t.foe = slot, kind, kind in FOE_KINDS or kind in BOSS_KINDS and (0 < self.sw(slot + 0x32) < 0x100 or (slot, kind) in self.bosses and self.sw(slot + 0x32) == 0)
            t.x, depth, high = self.pos(slot + 0x10) - (self.lean[0] if slot == PLAYER else 0), self.pos(slot + 0x14), self.pos(slot + 0x18)
            if flags & 2: fixed += self._drawn_as(slot, int(t.x), int(high + depth / 2)); continue       # glued to the screen
            if slot != PLAYER and not -900 < t.x - cx < self.width + 960 and not (self.calling and abs(t.x - me) < 960): continue
            t.ground, t.height = self.floor + depth / 2 - (self.lean[1] if slot == PLAYER else 0), max(0.0, self.floor - high)
            t.face = -1 if self.w(slot + 8) & 2 else 1
            t.hp, t.tile, t.sure = self.sw(slot + 0x32), self.w(slot + 0xE), True
            t.pieces = [] if slot == PLAYER else [p for p in pieces if p[4] & 0x7FF in THEIR_TILES] if slot == PARTNER else self._drawn_as(slot, int(t.x) - cx, int(high) + (int(depth) >> 1) - cy)
            t.pos = (t.x, t.height, t.ground)
            o = old.get(slot)
            near = o and o.kind == kind and abs(o.x - t.x) < 24 and abs(o.ground - t.ground) < 24
            t.prev = o.pos if near else t.pos
            if t.pieces or slot == PLAYER or t.foe: things.append(t)
        if things and things[0].slot == PLAYER:              # you are drawn from pictures streamed in as you move
            things[0].pieces = [p for p in pieces if p[4] & 0x7FF in YOUR_TILES]
        self.things = things
        self.player = next((t for t in things if t.slot == PLAYER), self.player)
        # what belongs to nobody is lettering, arrows and the like
        # (the picture on screen is a tick or two behind, so remember what things just looked like)
        self.lately.append({(p[4] & 0x7FF) for t in things for p in t.pieces}); known = set().union(*self.lately)
        rest = [p for p in pieces if p[4] & 0x7FF not in known]
        self.letters = [p for p in rest if self.paused and 80 <= p[1] <= 100]
        self.loose = [p for p in rest if p not in self.letters]
        self.storm = max(0, self.storm - 1) if self.scene[0] == 2 else 0
        if self.scene[0] == 2:                               # the cloudburst is flat streaks all over the picture: ours falls in 3D instead
            dry = [p for p in self.loose if p[4] & 0x7FF not in (0, 0x10D)]
            if len(self.loose) - len(dry) > 9: self.storm = 200
            self.loose = dry
        # did anything lose health this tick?
        self.hits = self.hurt = 0
        for t in things:
            before = self.hp_seen.get(t.slot)
            if before and before[0] == t.kind and t.hp < before[1] <= 0x400:
                if t.slot == PLAYER: self.hurt = before[1] - t.hp
                elif t.foe: self.hits = before[1] - t.hp
            self.hp_seen[t.slot] = (t.kind, t.hp)
        if self.player: self.face = self.player.face

    # ---- level map
    def _layer(self, settings, where):
        """One layer as a map of 8x8 tiles. The game keeps it as 16x16 blocks, in strips that can
        scroll at different speeds. Also returns (first row, rows, x now) for each strip, in pixels."""
        ram = self.raw[WRAM:WRAM + 0x10000].reshape(-1, 2)[:, ::-1].reshape(-1)
        stride, blocks, n = self.w(settings + 0x2E), self.w(settings + 0x34), self.w(settings + 0x44) + 1
        if not 0 < stride <= 512 or not 1 <= n <= 6: return None, []
        strips = [[self.sw(settings + 0x46 + 18 * i + 2 * k) for k in range(9)] for i in range(n)]
        rows = max(s[1] + s[0] + 1 for s in strips)
        if not 0 < rows * stride <= 0x2000: return None, []
        ids = ram[where:where + rows * stride].reshape(rows, stride)
        book = ram[blocks:blocks + 0x800].reshape(-1, 2).astype(np.uint16) @ np.array((256, 1), np.uint16)
        t = book.reshape(-1, 2, 2)[ids].transpose(0, 2, 1, 3).reshape(rows * 2, stride * 2).astype(np.uint16)
        return t, [(s[1] * 16, (s[0] + 1) * 16, s[5]) for s in strips]

    def level_map(self):
        """(tiles, rows of the first layer): the layer the street is on, and the other layer
        (what is in front of the street, or far behind it) stacked underneath."""
        layers = [self._layer(*l) for l in LAYERS]
        if self.scene[0] == 0: layers.reverse()              # round 1 has its street on layer B
        if layers[0][0] is None: return None, 0
        tables = [t if t is not None else np.zeros((30, 64), np.uint16) for t, _ in layers]
        self.strips = layers[1][1]
        blank = ~(self.vram.reshape(-1, 32).any(1))          # tiles with nothing on them
        w = max(t.shape[1] for t in tables); out = []
        for t in tables:
            t = np.where(blank[t & 0x7FF], 0xFFFF, t).astype(np.uint16)
            out.append(np.pad(t, ((0, 0), (0, w - t.shape[1])), constant_values=0xFFFF))
        return np.vstack(out), out[0].shape[0]

    @property
    def lift(self):
        """Round 7: how far the freight elevator still has to go, in pixels."""
        return int(self.raw[VSRAM + 2:VSRAM + 4].copy().view('<u2')[0])

    @property
    def talking(self):
        """A box with words is open under the score."""
        return self.reg[18] & 31 > 5

    def hud(self):
        """Tile map of the score / health bar layer."""
        cols, rows = (64 if self.width == 320 else 32), max(1, self.reg[18] & 31)
        base = (self.reg[3] & (0x3C if self.width == 320 else 0x3E)) << 10
        v = self.vram[base:base + cols * rows * 2].reshape(rows, cols, 2).astype(np.uint16)
        t = (v[..., 0] << 8 | v[..., 1]) & 0x7FFF            # drop the priority bit
        t = t[:, :self.width // 8].copy()
        if not self.w(PARTNER) >> 8: t[:, 23:] = 0xFFFF       # hides the "press 2up start" prompt
        return t

    def close(self):
        if self.sound: self.sound.close()
