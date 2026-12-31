"""Starts Streets of Rage VR for people who just double-click it: finds the game file (or asks for it),
keeps the saves beside the program, and shows problems in a window instead of a console.
  --flat   play on the normal screen          --shortcut   (Linux) add it to the applications menu"""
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
    for folder in dict.fromkeys((TOP, APP, home())): tried += [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith(KINDS)]
    for path in tried:
        good, wrong = usable(path)
        if good: return good
        print("Not usable:", os.path.basename(path), wrong); why = why or f"{os.path.basename(path)}: {wrong}"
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
    os.chmod(path, 0o755); ask(f"{NAME} is in your applications menu now.\n\nIf you move this folder, do this again.")


def main():
    if WINDOWS:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("StreetsOfRageVR")
    else:                                                    # the graphics must come through X, also on Wayland desktops
        os.environ["PYGLFW_LIBRARY_VARIANT"] = "x11"
        if os.environ.get("DISPLAY"): os.environ.setdefault("SDL_VIDEODRIVER", "x11")
        for k in ("MESA_GL_VERSION_OVERRIDE", "MESA_GLSL_VERSION_OVERRIDE"): os.environ.pop(k, None)      # Steam sets these; they break the drawing
        if os.uname().machine == "aarch64" and "SOR_EGL" not in os.environ: os.environ["SOR_EGL"] = "1"   # Steam Frame
        os.environ["PYOPENGL_PLATFORM"] = "egl" if os.environ.get("SOR_EGL") == "1" and "--flat" not in sys.argv else "glx"
    if "--shortcut" in sys.argv: return shortcut()
    rom = find_game()
    if not rom: return
    if "--flat" in sys.argv: why = play(rom, True); return why and ask(why, bad=True)
    while True:
        why = play(rom, False)
        if not why: return
        do = ask("The headset could not be started.\n\n" + why + "\n\nHeadset on and its PC software running? Then choose Try again.", ("Try again", "Play without headset", "Quit"))
        if do == 2: return
        if do == 1: return again("--flat", rom)
        if not WINDOWS: return again(rom)                    # a clean start each time


def again(*args):
    subprocess.Popen([sys.executable, "-I", "-X", "utf8", os.path.abspath(__file__), *args], cwd=TOP)


if __name__ == "__main__":
    log = os.path.join(home(), "log.txt")
    try:
        if not sys.stdout or not sys.stdout.isatty(): sys.stdout = sys.stderr = open(log, "w", encoding="utf-8", buffering=1)
    except OSError: pass
    print(NAME, time.strftime("%Y-%m-%d %H:%M"), sys.version.split()[0], sys.platform, sys.argv[1:])
    try: main()
    except Exception:
        traceback.print_exc()
        ask(f"Something went wrong and the game had to stop.\n\n{traceback.format_exc().strip().splitlines()[-1][:300]}\n\nThe details are in:\n{log}", bad=True)
