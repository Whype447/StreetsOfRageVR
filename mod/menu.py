"""The pause menu, and the settings behind them (kept in settings.json)."""
import json, os
from debug import LISTS
import guide

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
FIRST, THIRD, THEATRE = 0, 1, 2
VIEWS = ("FIRST PERSON", "3D VR", "THEATRE + TABLE")
INPUTS = ("MOTION CONTROLS", "CONTROLLER")
SPAWNS = ("FLAT NORMAL DISTANCE", "FPS HIGH DISTANCE")
ASSISTS = ("OFF", "COMBAT ASSIST", "COMBO & BLOCK")          # in the order of combat.OFF, LOCK, COMBO
CHOICES = dict(assist=ASSISTS, passthrough=("OFF", "ON", "COLOUR KEY"), lighting=("HIGH", "LOW"), map=("HEALTH BAR", "WRIST", "OFF"), spawns=SPAWNS, input=INPUTS)
DEFAULTS = dict(view=FIRST, smooth_turn=True, turn_speed=4, invert_turn=False, vignette=False, teleport=False, assist=ASSISTS[0], big_punch=True, input=INPUTS[0], pickups=True, zoom=100,
                passthrough="OFF", lighting="HIGH", map="HEALTH BAR", spawns=SPAWNS[0], backtracking=False,
                cheats=False,                                # the Cheats page: earned by finishing the game on Normal or harder
                chosen=False)                                # whether you have been asked how you want to fight


def load():
    s = dict(DEFAULTS)
    try:
        with open(FILE) as f: saved = json.load(f)
        if saved.get("assist") == "UNINTERRUPTED COMBO": saved["assist"] = ASSISTS[2]      # its name in the betas
        s.update({k: v for k, v in saved.items() if k in s and type(v) is type(s[k])})
    except (OSError, ValueError, AttributeError): pass
    s["view"] = s["view"] if s["view"] in (0, 1, 2) else 0
    s["turn_speed"] = max(1, min(10, s["turn_speed"]))
    s["zoom"] = max(80, min(150, round(s["zoom"] / 10) * 10))
    for k, allowed in CHOICES.items():
        if s[k] not in allowed: s[k] = DEFAULTS[k]
    return s

def save(s):
    try:
        with open(FILE, "w") as f: json.dump(s, f, indent=2)
    except OSError as e: print("Could not save the settings:", e)


TITLES = dict(main="PAUSE", controls="VR CONTROLS", settings="VR SETTINGS", cheats="CHEATS", guide="")
PARENT = dict(controls="main", settings="main", cheats="main", guide="main")
PAGE_WIDTH = dict(main=250, controls=300, settings=310, cheats=250, guide=340)


class Code:
    """A run of presses that opens the Cheats page for one playthrough, for testing."""
    RUN = ["up", "up", "down", "down", "left", "right", "rt", "lt"]

    def __init__(self): self.last, self.held = [], {}

    def press(self, name):
        """True when that press completes the run."""
        self.last = (self.last + [name])[-len(self.RUN):]
        if self.last != self.RUN: return False
        self.last = []
        return True

    def stick(self, which, x, y):
        """A stick or d-pad counts once each time it is pushed out from the middle."""
        if max(abs(x), abs(y)) < .35: self.held[which] = False; return False
        if self.held.get(which) or max(abs(x), abs(y)) < .65: return False
        self.held[which] = True
        return self.press(("up" if y > 0 else "down") if abs(y) >= abs(x) else "right" if x > 0 else "left")

    @property
    def near(self):
        """Only the triggers are left: they mustn't press anything in the menu."""
        return any(self.last[-n:] == self.RUN[:n] for n in (6, 7))


class Menu:
    """Pages of lines. Choosing something returns a word for the game to act on:
    resume, title or quit."""
    def __init__(self, settings, can_passthrough=False, vr=True):
        self.s, self.can_pass, self.vr = settings, can_passthrough, vr
        self.open, self.page, self.at, self.stage, self.tab = False, "main", 0, None, 0
        self.debug, self.told = dict(health=False, ko=False, level=0, item=0, enemy=0, boss=0, speed=1), ""      # never saved: off again next time
        self.earned = False
        self.code, self.secret, self.played = Code(), False, False

    def unlock(self, game): self.secret, self.played = True, False; game.ding()

    def lock(self):
        """That playthrough is over: Cheats goes away again, unless it has been earned."""
        if not self.secret: return
        self.secret = False
        if not self.s["cheats"]: self.debug.update(health=False, ko=False, speed=1)

    def show(self, page="main", stage=None): self.open, self.page, self.at, self.stage, self.told = True, page, 0, stage, ""; self.debug["level"] = (stage or 1) - 1
    def hide(self): self.open = False
    @property
    def title(self): return TITLES[self.page] if self.vr or self.page != "settings" else "SETTINGS"
    @property
    def width(self): return PAGE_WIDTH[self.page]
    @property
    def note(self):
        if self.page == "main": return f"SAVED AT ROUND {self.stage}" if self.stage else ""
        return self.told if self.page == "cheats" else ""

    def rows(self):
        s = self.s
        on = lambda k: "ON" if s[k] else "OFF"
        fps = lambda text: text if s["view"] == FIRST or not self.vr else text + " - 1ST PERSON"
        spawns = ("spawns", "FPS VR SPAWNS", s["spawns"])
        if self.page == "main":
            pages = [("controls", "VR CONTROLS", ""), ("settings", "VR SETTINGS", "")] if self.vr else [("settings", "SETTINGS", "")]
            if self.vr: pages.insert(0, ("input", "PLAY WITH", s["input"]))
            pages.append(("guide", "TUTORIAL/CONTROLS", ""))
            return [("resume", "RESUME", "")] + pages + ([("cheats", "CHEATS", "")] if s["cheats"] or self.secret else []) + [("title", "RETURN TO MENU", ""), ("quit", "SAVE AND EXIT", "")]
        if self.page == "guide": return [("back", "BACK", "")]
        if self.page == "controls":
            return [("smooth_turn", "SMOOTH TURN", on("smooth_turn")), ("turn_speed", "TURN SPEED", str(s["turn_speed"]) if s["smooth_turn"] else "SNAP"),
                    ("invert_turn", "INVERT TURN", on("invert_turn")), ("teleport", "TELEPORT", fps("ON") if s["teleport"] else "OFF"),
                    ("assist", "COMBAT MODE", s["assist"]), ("back", "BACK", "")]
        if self.page == "cheats":
            d = self.debug; name = lambda k: LISTS[k][d[k]][0]
            return [("health", "UNLIMITED HEALTH", "ON" if d["health"] else "OFF"), ("ko", "ONE PUNCH KO EVERYONE", "ON" if d["ko"] else "OFF"), ("speed", "MOVE SPEED", f"X{d['speed']}"), ("level", "GO TO ROUND", str(d["level"] + 1)),
                    ("item", "ADD ITEM", name("item")), ("enemy", "ADD ENEMY", name("enemy")), ("boss", "ADD BOSS", name("boss")), ("back", "BACK", "")]
        shared = [("big_punch", "BIGGER PUNCH HITBOX", fps(on("big_punch"))), ("pickups", "PICK-UP ICON", on("pickups")), ("map", "ENEMY MAP", s["map"]), ("zoom", "3RD PERSON ZOOM", f"{s['zoom']}%"), spawns, ("backtracking", "WALK BACK", on("backtracking")), ("lighting", "LIGHTING", s["lighting"])]
        if not self.vr: return shared + [("back", "BACK", "")]
        return [("view", "VIEW", VIEWS[s["view"]])] + shared + [("vignette", "VIGNETTE", on("vignette")),
                ("passthrough", "PASSTHROUGH", s["passthrough"]), ("back", "BACK", "")]

    def watch(self, game, view):
        """Finishing the game on Normal or harder unlocks the cheats, for good. The news comes as the credits begin."""
        from game import CREDITS, MENU
        if self.secret:
            if game.playing: self.played = True
            elif self.played and game.mode < MENU: self.lock()     # back at the title
        if game.beaten is not None:
            if game.beaten >= 1 and not self.s["cheats"]: self.s["cheats"] = self.earned = True; save(self.s)
            game.beaten = None
        if self.earned and game.mode == CREDITS: self.earned = False; view.celebrate()

    def move(self, by): self.at = (self.at + by) % len(self.rows())

    def change(self, by=1, pressed=False):
        """Left/right, or a button press, on the current line."""
        key, s = self.rows()[self.at][0], self.s
        if key in ("resume", "title", "quit"): return key if pressed else None
        if self.page == "guide":                            # left and right turn the pages
            if pressed: self.tab += 1
            else: self.tab += by
            self.tab %= len(guide.pages(self.vr))
            return None
        if key in ("controls", "settings", "cheats", "guide"):
            if pressed: self.page, self.at, self.tab = key, 0, 0
            return None
        if key == "back": return self.back() if pressed else None
        if self.page == "cheats":
            d = self.debug
            if key in ("health", "ko"): d[key] = not d[key]
            elif key == "speed": d[key] = (d[key] - 1 + by) % 3 + 1
            elif key == "level":
                if pressed: return "level"
                d[key] = (d[key] + by) % 8
            else:
                if pressed: self.told = LISTS[key][d[key]][0] + " IS WAITING OUTSIDE"; return "add " + key
                d[key] = (d[key] + by) % len(LISTS[key])
            return None
        if key == "view": s["view"] = (s["view"] + by) % 3
        elif key == "turn_speed": s[key] = s[key] % 10 + 1 if pressed else max(1, min(10, s[key] + by))
        elif key == "zoom": s[key] = (s[key] - 70) % 80 + 80 if pressed else max(80, min(150, s[key] + 10 * by))
        elif key in CHOICES:
            kinds = [k for k in CHOICES[key] if not (key == "passthrough" and k == "ON" and not self.can_pass)
                     and not (key == "map" and k == "WRIST" and not self.vr)]
            s[key] = kinds[((kinds.index(s[key]) if s[key] in kinds else 0) + by) % len(kinds)]
        else: s[key] = not s[key]
        save(s)
        return None

    def back(self):
        """B button: up a page, or out."""
        if self.page == "main": return "resume"
        came, self.page = self.page, PARENT[self.page]
        self.at = next((i for i, r in enumerate(self.rows()) if r[0] == came), 0)
        return None


def act_on(choice, game, quit_now, menu=None):
    """Carry out what was chosen in a menu. True when the menu is finished with."""
    from game import START
    if choice and choice.startswith("add "):                # stays in the menu, so you can ask for more
        kind = choice[4:]; game.wanted.append(LISTS[kind][menu.debug[kind]][1]); return False
    if choice == "level": game.jump = menu.debug["level"]
    if choice == "title":
        game.to_menu()
        if menu: menu.lock()
    elif choice in ("resume", "level"): game.queue.clear(); game.queue.extend([{START}] * 4 + [set()] * 2)
    elif choice == "quit": quit_now()
    return choice is not None

