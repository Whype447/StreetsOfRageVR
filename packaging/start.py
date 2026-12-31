"""Starts Streets of Rage VR for people who just double-click it: finds the game file (or asks for it),
keeps the saves beside the program, and shows problems in a window instead of a console.
  --flat   play on the normal screen          --shortcut   (Linux) add it to the applications menu
  --steam  (Linux) add it to the Steam library"""
import os, shutil, subprocess, sys, time, traceback, zipfile

APP = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(APP)
WINDOWS = os.name == "nt"
NAME = "Streets of Rage VR"
KINDS = (".md", ".bin", ".gen", ".smd", ".zip")
if APP not in sys.path: sys.path.insert(0, APP)


def writable(folder):
    try:
        os.makedirs(folder, exist_ok=True); test = os.path.join(folder, "write-test.tmp")
        with open(test, "w"): pass
        os.remove(test); return True
    except OSError: return False


def home():
    """Where saves go: beside the program, or in your own user folder when that isn't allowed."""
    here = os.path.join(TOP, "saves")
    if writable(here): return here
    base = os.environ.get("LOCALAPPDATA") if WINDOWS else os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    there = os.path.join(base or os.path.expanduser("~"), NAME); os.makedirs(there, exist_ok=True); return there


def ask(text, buttons=("OK",), bad=False):
    """A message window. Returns the number of the button that was pressed; closing it counts as the last one."""
    print("[message]", text.replace("\n", " "), buttons)
    if os.environ.get("SOR_ANSWERS"):                        # for our own tests
        a = os.environ["SOR_ANSWERS"].split(","); os.environ["SOR_ANSWERS"] = ",".join(a[1:]) or "stop"
        if a[0] == "stop": os._exit(9)
        return int(a[0])
    import pygame
    return pygame.display.message_box(NAME, text, "error" if bad else "info", None, tuple(buttons), 0, len(buttons) - 1)


def pick_file():
    """The system's own 'open file' window. None when there is none or nothing was chosen."""
    if os.environ.get("SOR_PICK"): return os.environ["SOR_PICK"]
    title = "Choose your Streets of Rage game file"
    if WINDOWS:
        import ctypes as C
        from ctypes import wintypes as W
        class Open(C.Structure):
            _fields_ = [("size", W.DWORD), ("owner", W.HWND), ("inst", W.HINSTANCE), ("filter", W.LPCWSTR), ("custom", W.LPWSTR), ("ncustom", W.DWORD), ("index", W.DWORD),
                        ("file", W.LPWSTR), ("nfile", W.DWORD), ("name", W.LPWSTR), ("nname", W.DWORD), ("dir", W.LPCWSTR), ("title", W.LPCWSTR), ("flags", W.DWORD),
                        ("offset", W.WORD), ("ext", W.WORD), ("defext", W.LPCWSTR), ("data", W.LPARAM), ("hook", C.c_void_p), ("template", W.LPCWSTR), ("res", C.c_void_p), ("res2", W.DWORD), ("flags2", W.DWORD)]
        buf = C.create_unicode_buffer(4096)
        o = Open(size=C.sizeof(Open), filter="Mega Drive game\0" + ";".join("*" + k for k in KINDS) + "\0All files\0*.*\0\0", index=1,
                 file=C.cast(buf, W.LPWSTR), nfile=4096, title=title, flags=0x1000 | 0x800 | 0x8 | 0x80000)
        return buf.value if C.windll.comdlg32.GetOpenFileNameW(C.byref(o)) else None
    for cmd in (["zenity", "--file-selection", "--title=" + title], ["kdialog", "--title", title, "--getopenfilename", os.path.expanduser("~")]):
        if shutil.which(cmd[0]):
            r = subprocess.run(cmd, capture_output=True, text=True); return r.stdout.strip() or None
    return None


def check(data):
    """'' when this is the right game, otherwise what is wrong with it."""
    import game
    if b"SEGA" not in data[0x100:0x110]: return "That file isn't a plain Mega Drive game file."
    if len(data) < game.ROM_SIZE or b"BARE KNUCKLE" not in data[0x100:0x200]: return "That file is a different game, or a different release of this one."
    if any(data[a:a + len(old) // 2] != bytes.fromhex(old) for a, old, _ in game.PATCHES): return "That is Streets of Rage, but another version of it."
    return ""


def contents(path):
    """The game inside a file: as it is, or unpacked from a .zip."""
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            for i in z.infolist():
                if i.filename.lower().endswith(KINDS[:3]) and i.file_size <= 1 << 22: return z.read(i)
        return b""
    if os.path.getsize(path) > 1 << 22: return b""
    with open(path, "rb") as f: return f.read()


def find_game():
    """The path of a game file that works: one dropped on the program, one in the folder, or one the player picks."""
    keep = os.path.join(TOP if writable(TOP) else home(), "Streets of Rage.md")
    def usable(path):
        try: data = contents(path)
        except (OSError, zipfile.BadZipFile): return None, "That file could not be read."
        wrong = check(data)
        if wrong: return None, wrong
        if path.lower().endswith(".zip"):
            with open(keep, "wb") as f: f.write(data)
            path = keep
        return path, ""
    why, tried = "", [a for a in sys.argv[1:] if not a.startswith("-") and os.path.isfile(a)]
    places = [TOP, APP, home()]
    for folder in dict.fromkeys(places): tried += [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith(KINDS)]
    for path in tried:
        good, wrong = usable(path)
        if good: return good
        print("Not usable:", os.path.basename(path), wrong); why = why or f"{os.path.basename(path)}: {wrong}"
    found = None if WINDOWS else nearby()                    # so nobody has to look for it from inside a headset
    if found:
        try: shutil.copyfile(found, keep); print("Game file found in", os.path.dirname(found)); return keep
        except OSError: return found
    while True:
        text = ("Your Streets of Rage game file is needed. It does not come with this mod.\n\n" + (why + "\n\n" if why else "") +
                "Use the Mega Drive version called 'World (Rev A)', a .md, .bin or .gen file.\nPut it in this folder, or choose it now:\n" + TOP)
        if ask(text, ("Choose file...", "Quit")) != 0: return None
        path = pick_file()
        if not path: why = "No file was chosen."; continue
        good, why = usable(path)
        if good:
            if os.path.dirname(os.path.abspath(good)) != TOP and good != keep:
                try: shutil.copyfile(good, keep); good = keep              # so it is found by itself next time
                except OSError: pass
            return good


def nearby():
    """The game file in the places where a download ends up. Only files of exactly the right size are opened."""
    import game
    user = os.path.expanduser("~"); one = os.environ.get("SOR_ONE_FILE", "")
    places = [os.path.dirname(one)] * bool(one) + [os.path.join(user, d) for d in ("Downloads", "Desktop", "Documents", "")]
    for folder in dict.fromkeys(places):
        for deep, (where, inside, files) in enumerate(os.walk(folder)):
            inside[:] = [] if folder == user or where != folder or deep > 200 else [d for d in inside if not d.startswith(".")]
            for f in sorted(files):
                path = os.path.join(where, f)
                try:
                    if f.lower().endswith(KINDS[:3]) and os.path.getsize(path) == game.ROM_SIZE and not check(contents(path)): return path
                except OSError: pass


def icons():
    """The window's picture, in a few sizes."""
    import pygame
    out = []
    for n in (32, 48, 128):
        path = os.path.join(APP, "icon", f"{n}.png")
        if os.path.exists(path): out.append(pygame.image.load(path))
    return out


def play(rom, flat):
    """Runs until the player leaves. Text when it could not start."""
    import game, menu
    place = home(); game.SAVE, menu.FILE = os.path.join(place, "continue.sav"), os.path.join(place, "settings.json")
    g = None
    try:
        g = game.Game(rom)
        if flat:
            import pygame, sor1_3d
            if icons(): pygame.display.set_icon(icons()[0])
            sor1_3d.flat(g)
        else:
            import vr
            vr.ICON[:] = [(p.get_width(), p.get_height(), pixels(p)) for p in icons()]
            vr.run(g)
    except SystemExit as e: return str(e.code) if e.code else ""
    finally:
        if g: g.close()
    return ""


def pixels(p): return [[tuple(p.get_at((x, y))) for x in range(p.get_width())] for y in range(p.get_height())]


def shortcut():
    """Linux: an entry with the icon in the applications menu. Only when asked for."""
    folder = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "applications"); os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "streets-of-rage-vr.desktop")
    run = os.path.join(TOP, "streets-of-rage-vr.sh").replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("`", "\\`").replace("%", "%%")
    with open(path, "w") as f:
        f.write(f'[Desktop Entry]\nType=Application\nName={NAME}\nExec="{run}"\nIcon={os.path.join(APP, "icon", "256.png")}\nPath={TOP}\nCategories=Game;\nTerminal=false\n'
                f'Actions=flat;\n\n[Desktop Action flat]\nName=Play on the normal screen\nExec="{run}" --flat\n')
    os.chmod(path, 0o755); return path


def to_steam():
    """Linux: into the Steam library, and says how that went."""
    import steam
    entry = shortcut(); how = steam.add(NAME, os.path.join(TOP, "streets-of-rage-vr.sh"), TOP, os.path.join(APP, "icon", "256.png"), entry); print("Steam library:", how or "not possible from here")
    if how in ("there", "added"): text = f"{NAME} is in your Steam library, under Non-Steam.\n\nFrom now on you can start it there, inside the headset."
    elif how == "asked": text = f"Steam was asked to add {NAME}. Look in your library, under Non-Steam.\n\nNot there? Open the applications menu, right-click {NAME} and choose Add to Steam."
    else: text = f"This couldn't be done automatically.\n\nOpen the applications menu, right-click {NAME} and choose Add to Steam."
    ask(text)


def offer_steam():
    """Once, the first time it is started outside Steam."""
    told = os.path.join(home(), "steam-asked")
    if os.path.exists(told) or os.environ.get("SteamGameId") or os.environ.get("SteamClientLaunch"): return
    import steam
    if not steam.folder(): return
    with open(told, "w") as f: f.write("The question about the Steam library has been asked. Delete this file to be asked again.\n")
    if ask(f"Add {NAME} to your Steam library?\n\nThen you can start it inside the headset, without the desktop.", ("Add to Steam", "Not now")) == 0: to_steam()


WAYS = ("glx", "egl", "wayland")                             # ways to hand the pictures to the VR software. The first two are how other games do it on a Steam Frame
FRAME = not WINDOWS and os.uname().machine == "aarch64"      # on the headset's own chip: both eyes drawn at once ("fast-") if the driver can
if FRAME: WAYS = ("fast-glx", "fast-egl") + WAYS


def environment(way):
    """What the child needs to use one way. Set before Python starts, as the libraries read it when they load."""
    import importlib.util
    fast = way.startswith("fast-"); way = way.removeprefix("fast-")
    env = dict(os.environ, SOR_WAY=way, SOR_ONEPASS=str(int(fast)), PYOPENGL_PLATFORM="glx" if way == "glx" else "egl")
    env["PYGLFW_LIBRARY"] = os.path.join(os.path.dirname(importlib.util.find_spec("glfw").origin), "wayland" if way == "wayland" else "x11", "libglfw.so")      # ours: otherwise a newer one on the system is used, which may pick Wayland
    kept = [p for p in env.get("LD_PRELOAD", "").replace(":", " ").split() if "gameoverlayrenderer" not in p]      # Steam's overlay belongs to flat games
    env.pop("LD_PRELOAD", None)
    if kept: env["LD_PRELOAD"] = ":".join(kept)
    if FRAME:
        env.setdefault("TU_DEBUG", "sysmem")                 # another game's graphics driver hung on the Frame without this
        env.setdefault("SOR_RATE", "72")                     # steady 72 pictures a second beats an unsteady 90 or 120
        env.setdefault("SOR_BASE", "1728")                   # dots per eye: what another game settled on for this chip
        env.setdefault("SOR_MIRROR", "0")                    # nobody sees the window there, and showing it can hold up the headset
    return env


def about_system():
    """For the log: what is needed to understand a failure on a machine we don't have."""
    for path in ("/etc/os-release",):
        try:
            with open(path) as f: print("System:", " ".join(l.strip() for l in f if l.startswith(("PRETTY_NAME", "BUILD_ID", "VARIANT_ID"))), os.uname().release, os.uname().machine)
        except OSError: pass
    print("Environment:", {k: os.environ[k] for k in ("DISPLAY", "WAYLAND_DISPLAY", "XDG_SESSION_TYPE", "XDG_CURRENT_DESKTOP", "GAMESCOPE_WAYLAND_DISPLAY", "SteamGameId", "LD_PRELOAD", "LD_LIBRARY_PATH", "XR_RUNTIME_JSON", "MESA_LOADER_DRIVER_OVERRIDE", "TU_DEBUG") if k in os.environ})
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    for path in dict.fromkeys(filter(None, (os.environ.get("XR_RUNTIME_JSON"), base + "/openxr/1/active_runtime.aarch64.json", base + "/openxr/1/active_runtime.json", "/etc/xdg/openxr/1/active_runtime.json", "/etc/openxr/1/active_runtime.json"))):
        try:
            with open(path) as f: print("VR software file:", path, "->", os.path.realpath(path), " ".join(f.read(600).split()))
        except OSError: pass


def headset(rom):
    """Linux: play in a process of its own, and if the VR software refuses, again in the next way. Text when none worked."""
    note, best = os.path.join(home(), "way.tmp"), os.path.join(home(), "way-2.txt"); why = ""      # -2: the first test version's knew nothing of "fast-"
    ways = [w for w in os.environ.get("SOR_WAY", "").split(",") if w.removeprefix("fast-") in WAYS] or list(WAYS)
    try:
        with open(best) as f: ways.sort(key=lambda w, b=f.read().strip(): w != b)
    except OSError: pass
    about_system()
    for way in ways:
        if way == "wayland" and not os.environ.get("WAYLAND_DISPLAY"): continue
        if os.path.exists(note): os.remove(note)
        print(f"--- Trying: {way}", flush=True)
        child = subprocess.Popen([sys.executable, "-I", "-X", "utf8", os.path.abspath(__file__), "--headset", rom], env=dict(environment(way), SOR_NOTE=note), cwd=TOP, stdout=sys.stdout, stderr=sys.stderr)
        def said():
            try:
                with open(note, encoding="utf-8") as f: return f.read()
            except OSError: return ""
        began = time.time()
        while child.poll() is None:
            time.sleep(.25)
            if time.time() - began > 90 and not said(): print("No answer for 90 seconds"); child.kill(); child.wait()
        last = said(); print(f"--- {way}: ended with {child.returncode}, {last.splitlines()[0] if last else 'nothing reached'}", flush=True)
        if last: os.remove(note)
        if last.startswith("stop:"): return last[5:]
        early = child.returncode and way.startswith("fast-") and time.time() - began < 40      # drew something, then fell over: the plain way may hold
        if last == "drawn" and not early or last == "connected" and child.returncode == 0:
            with open(best, "w") as f: f.write(way)
            if child.returncode: ask(f"The game stopped unexpectedly.\n\nYour round is saved. The details are in:\n{os.path.join(home(), 'log.txt')}", bad=True)
            return ""
        why = why or last[5:] if last.startswith("fail:") else why or "The graphics driver or the VR software stopped the game."
    return (why or "It did not start.") + f"\n\nThe details are in:\n{os.path.join(home(), 'log.txt')}"


def one_way(rom):
    """The child: plays, and leaves a note about how far it got."""
    import faulthandler; faulthandler.enable()
    def say(text):
        with open(os.environ["SOR_NOTE"], "w", encoding="utf-8") as f: f.write(text)
    try:
        broken = os.environ.get("SOR_BREAK", "").split(",")      # for our own tests
        if "crash-" + os.environ["SOR_WAY"] in broken: os.abort()
        if os.environ["SOR_WAY"] in broken: raise RuntimeError("broken on purpose, for a test")
        import vr
        vr.on_connected, vr.on_drawn = lambda: say("connected"), lambda: say("drawn")
        import game, menu
        if FRAME: menu.DEFAULTS["lighting"] = "LOW"          # what suits a headset's chip; the player can change it in the pause menu
        place = home(); game.SAVE, menu.FILE = os.path.join(place, "continue.sav"), os.path.join(place, "settings.json"); g = game.Game(rom)
        try: vr.ICON[:] = [(p.get_width(), p.get_height(), pixels(p)) for p in icons()]; vr.run(g)
        finally: g.close()
    except SystemExit as e:
        if e.code: say(("stop:" if type(e).__name__ == "NoHeadset" else "fail:") + str(e.code)); print(e.code); return 3
    except Exception as e: traceback.print_exc(); say(f"fail:{type(e).__name__}: {e}") if not os.path.exists(os.environ["SOR_NOTE"]) else None; return 3
    return 0


def main():
    if WINDOWS:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("StreetsOfRageVR")
    else:                                                    # the graphics must come through X, also on Wayland desktops
        if os.environ.get("DISPLAY"): os.environ.setdefault("SDL_VIDEODRIVER", "x11")
        for k in ("MESA_GL_VERSION_OVERRIDE", "MESA_GLSL_VERSION_OVERRIDE"): os.environ.pop(k, None)      # Steam sets these; they break the drawing
        if "--headset" in sys.argv: return one_way(sys.argv[-1])
        os.environ["PYOPENGL_PLATFORM"] = "glx"
        if "--shortcut" in sys.argv: shortcut(); return ask(f"{NAME} is in your applications menu now.\n\nIf you move this folder, do this again.")
        if "--steam" in sys.argv: return to_steam()
        if "--flat" not in sys.argv: offer_steam()
    rom = find_game()
    if not rom: return
    if "--flat" in sys.argv: why = play(rom, True); return why and ask(why, bad=True)
    while True:
        why = play(rom, False) if WINDOWS else headset(rom)
        if not why: return
        do = ask("The headset could not be started.\n\n" + why + "\n\nHeadset on and its PC software running? Then choose Try again.", ("Try again", "Play without headset", "Quit"))
        if do == 2: return
        if do == 1: return again("--flat", rom)


def again(*args):
    subprocess.Popen([sys.executable, "-I", "-X", "utf8", os.path.abspath(__file__), *args], cwd=TOP)


if __name__ == "__main__":
    log = os.path.join(home(), "log.txt")
    try:
        if "--headset" in sys.argv: sys.stdout.reconfigure(line_buffering=True, encoding="utf-8", errors="replace")      # the parent's log
        elif not sys.stdout or not sys.stdout.isatty():
            if os.path.exists(log): os.replace(log, os.path.join(home(), "log-before.txt"))      # keeps the one from the last time
            sys.stdout = sys.stderr = open(log, "w", encoding="utf-8", buffering=1)
    except OSError: pass
    build = ""
    for name in ("version", "packed"):                       # packed: the single file's own number
        try:
            with open(os.path.join(APP, name)) as f: build = f.read()
        except OSError: pass
    print(NAME, build, time.strftime("%Y-%m-%d %H:%M"), sys.version.split()[0], sys.platform, sys.argv[1:])
    try: sys.exit(main() if "--headset" in sys.argv else main() and 0)
    except Exception:
        traceback.print_exc()
        ask(f"Something went wrong and the game had to stop.\n\n{traceback.format_exc().strip().splitlines()[-1][:300]}\n\nThe details are in:\n{log}", bad=True)
