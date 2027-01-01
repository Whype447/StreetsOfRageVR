"""Makes the download packages. usage: build.py <mod source> <parts folder> <output folder> [windows|linux|frame ...]
parts: dl/ (python + wheels), win/ and lin/<arch>/ (emulator core built from source), licences/"""
import hashlib, compileall, os, re, shutil, subprocess, sys, tarfile, zipfile, glob
SRC, PARTS, OUT = map(os.path.abspath, sys.argv[1:4]); ME = os.path.dirname(os.path.abspath(__file__)); NAME = "Streets of Rage VR"; VERSION = open(os.path.join(SRC, "version.py")).read().split('VERSION = "')[1].split('"')[0]
NOT_OURS = {"settings.json", "continue.sav"}
DROP_STD = "test idlelib tkinter turtledemo ensurepip lib2to3 venv pydoc_data __phello__ turtle.py".split()

def wheel(path, site, xr_dir):
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            p = n.split("/")
            if p[0] == "xr" and p[1:2] == ["api_layer"] and len(p) > 3: continue                 # developer checks, 220 MB
            if p[0] == "xr" and p[1:2] == ["library"] and len(p) > 2 and (len(p) == 3 and not n.endswith(".py") or len(p) > 3 and p[2] != xr_dir): continue
            if p[0] == "pygame" and p[1:2] and p[1] in ("tests", "examples", "docs"): continue
            if p[0] in ("numpy", "OpenGL") and "tests" in p: continue
            if n == "xr/api_layer/raw_functions.py":                       # it loads a developers' file that needs Microsoft's debug tools, which players don't have
                os.makedirs(os.path.join(site, "xr/api_layer"), exist_ok=True)
                with open(os.path.join(site, n), "w") as f: f.write('"""Changed for Streets of Rage VR: the original loads XrApiLayer_python, which is only for layers written in Python."""\nxrNegotiateLoaderApiLayerInterface = insertXrApiLayer = None\n')
                continue
            if n.endswith((".pyi", ".lib", ".a", ".h")) : continue
            if re.match(r".*\.data/", n): n2 = n.split("/", 2)[2] if "/purelib/" in n or "/platlib/" in n else None
            else: n2 = n
            if n2 and not n.endswith("/"):
                to = os.path.join(site, n2); os.makedirs(os.path.dirname(to), exist_ok=True)
                with open(to, "wb") as f: f.write(z.read(n))

def common(top, xr_dir, wheels, site, std, core):
    app = os.path.join(top, "app")
    for f in glob.glob(SRC + "/*.py"): shutil.copy(f, app)
    shutil.copytree(SRC + "/light", app + "/light"); shutil.copy(ME + "/start.py", app); shutil.copytree(ME + "/icon", app + "/icon"); shutil.copy(core, app)
    for w in glob.glob(wheels + "/*.whl"): wheel(w, site, xr_dir)
    for d in DROP_STD:
        p = os.path.join(std, d); shutil.rmtree(p) if os.path.isdir(p) else os.path.exists(p) and os.remove(p)
    shutil.copytree(PARTS + "/licences", app + "/licences")
    shutil.copy(ME + "/README.txt", top); shutil.copy(ME + "/CHANGES.txt", app)
    with open(app + "/version", "w") as f: f.write(VERSION)
    from py_compile import PycInvalidationMode as M
    compileall.compile_dir(app, maxlevels=0, quiet=2, invalidation_mode=M.CHECKED_HASH, stripdir=top)      # ours: may be edited in Notepad
    compileall.compile_dir(app + "/python", quiet=2, invalidation_mode=M.UNCHECKED_HASH, stripdir=top)

def scan(top):
    """The game must never be in a package, whatever it is called."""
    for r, _, fs in os.walk(top):
        for f in fs:
            p = os.path.join(r, f); assert f not in NOT_OURS and not f.lower().endswith((".md", ".gen", ".smd")) or "/site-packages/" in p, p
            with open(p, "rb") as h:
                b = h.read()
                if b"BARE KNUCKLE" in b and not f.endswith((".py", ".pyc", ".dll", ".so")): raise SystemExit("game data in " + p)
                assert not (os.path.getsize(p) == 0x80000 and b[0x100:0x104] == b"SEGA"), p

def windows():
    top = f"{OUT}/win/{NAME}"; shutil.rmtree(f"{OUT}/win", ignore_errors=True); os.makedirs(top + "/app/python")
    with zipfile.ZipFile(PARTS + "/dl/py.nupkg") as z:
        for n in z.namelist():
            if n.startswith("tools/") and not n.startswith(("tools/include", "tools/libs", "tools/Scripts", "tools/Lib/site-packages")): 
                to = f"{top}/app/python/{n[6:]}"; os.makedirs(os.path.dirname(to), exist_ok=True); n.endswith("/") or open(to, "wb").write(z.read(n))
    for f in ("tcl86t.dll", "tk86t.dll", "_tkinter.pyd"):
        for p in glob.glob(f"{top}/app/python/**/{f}", recursive=True): os.remove(p)
    common(top, "windows_x86_64", PARTS + "/dl/win_amd64", top + "/app/python/Lib/site-packages", top + "/app/python/Lib", PARTS + "/win/genesis_plus_gx_libretro.dll")
    w = OUT + "/win/tmp"; os.makedirs(w)
    with open(w + "/r.rc", "w") as f:
        f.write(f'''1 ICON "{ME}/icon.ico"\n1 VERSIONINFO FILEVERSION 0,8,2,1 PRODUCTVERSION 0,8,2,1 BEGIN BLOCK "StringFileInfo" BEGIN BLOCK "040904b0" BEGIN
VALUE "FileDescription", "{NAME}" VALUE "ProductName", "{NAME}" VALUE "FileVersion", "{VERSION}" VALUE "OriginalFilename", "{NAME}.exe" END END BLOCK "VarFileInfo" BEGIN VALUE "Translation", 0x409, 1200 END END
1 24 "{w}/m.xml"\n''')
    open(w + "/m.xml", "w").write('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0"><trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"><security><requestedPrivileges><requestedExecutionLevel level="asInvoker" uiAccess="false"/></requestedPrivileges></security></trustInfo><application xmlns="urn:schemas-microsoft-com:asm.v3"><windowsSettings><dpiAware xmlns="http://schemas.microsoft.com/SMI/2005/WindowsSettings">true</dpiAware></windowsSettings></application></assembly>')
    subprocess.run(["x86_64-w64-mingw32-windres", w + "/r.rc", "-O", "coff", "-o", w + "/r.o"], check=True)
    for exe, extra in ((NAME, ""), (NAME + " (flat screen)", " --flat")):
        subprocess.run(["x86_64-w64-mingw32-gcc", "-O2", "-s", "-municode", "-mwindows", f'-DEXTRA=L"{extra}"', ME + "/launcher.c", w + "/r.o", "-o", f"{top}/{exe}.exe"], check=True)
    shutil.rmtree(w); scan(top)
    out = f"{OUT}/Streets-of-Rage-VR-{VERSION}-Windows.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for r, _, fs in os.walk(top):
            for f in sorted(fs): z.write(os.path.join(r, f), os.path.relpath(os.path.join(r, f), OUT + "/win"))
    return out

def linux(arch, label):
    top = f"{OUT}/{arch}/{NAME}"; shutil.rmtree(f"{OUT}/{arch}", ignore_errors=True); os.makedirs(top + "/app")
    with tarfile.open(glob.glob(f"{PARTS}/dl/cpython-*{arch}*.tar.gz")[0]) as t: t.extractall(top + "/app", filter="tar")
    py = top + "/app/python"; std = glob.glob(py + "/lib/python3.*")[0]
    for d in ("include", "share", "lib/pkgconfig"): shutil.rmtree(f"{py}/{d}", ignore_errors=True)
    for p in glob.glob(py + "/lib/*") :
        if re.search(r"/(tcl|tk|itcl|thread|libtcl|libtk)", p): shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    for p in glob.glob(std + "/config-*") + glob.glob(std + "/site-packages/*") + glob.glob(std + "/lib-dynload/_tkinter*"): shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    for p in glob.glob(py + "/bin/*"):
        if os.path.basename(p) not in ("python3", "python3.13"): os.remove(p)
    common(top, "linux_" + arch, f"{PARTS}/dl/manylinux2014_{arch}", std + "/site-packages", std, f"{PARTS}/lin/{arch}/genesis_plus_gx_libretro.so")
    shutil.copy(ME + "/steam.py", top + "/app"); shutil.copytree(ME + "/steam", top + "/app/steam-pictures")
    for name, arg in (("streets-of-rage-vr.sh", '"$@"'), ("add-to-applications-menu.sh", "--shortcut"), ("add-to-steam.sh", "--steam")):
        with open(f"{top}/{name}", "w") as f: f.write(f'#!/bin/sh\n# Streets of Rage VR. Add --flat to play on the normal screen.\nhere=$(dirname "$(readlink -f "$0")")\nexec "$here/app/python/bin/python3" -I -X utf8 "$here/app/start.py" {arg}\n')
        os.chmod(f"{top}/{name}", 0o755)
    scan(top); out = f"{OUT}/Streets-of-Rage-VR-{VERSION}-{label}.tar.gz"
    def clean(i): i.uid = i.gid = 0; i.uname = i.gname = ""; return i
    with tarfile.open(out, "w:gz", compresslevel=9) as t: t.add(top, NAME, filter=clean)
    return out

def single(arch, label):
    """The same package as one program: onefile.c, with the packed game behind it."""
    pack = linux(arch, label); top = f"{OUT}/{arch}/{NAME}"
    with open(pack, "rb") as f: ident = VERSION + "-" + hashlib.sha256(f.read()).hexdigest()[:16]
    with open(top + "/app/packed", "w") as f: f.write(ident)
    w = f"{OUT}/{arch}/tmp"; os.makedirs(w); inner = w + "/inner.tar.gz"
    def clean(i): i.uid = i.gid = 0; i.uname = i.gname = ""; return i
    with tarfile.open(inner, "w:gz", compresslevel=9) as t: t.add(top, NAME, filter=clean)
    with open(ME + "/onefile.sh") as f: text = f.read().replace("@ID@", ident)
    exe, size = w + "/program", 0
    for _ in range(4):                                       # the script has to know how long the program in front of the game is
        with open(w + "/onefile.h", "w") as f: f.write(",".join(str(b) for b in text.replace("@FROM@", str(size + 1)).encode()))
        subprocess.run([f"{arch}-linux-gnu-gcc", "-Os", "-s", "-static", "-no-pie", "-I" + w, ME + "/onefile.c", "-o", exe], check=True)
        if os.path.getsize(exe) == size: break
        size = os.path.getsize(exe)
    else: raise SystemExit("the program's size does not settle")
    out = f"{OUT}/Streets-of-Rage-VR-{VERSION}-{label}"
    with open(out, "wb") as f:
        for p in (exe, inner):
            with open(p, "rb") as g: shutil.copyfileobj(g, f)
    os.chmod(out, 0o755); shutil.rmtree(w); os.remove(top + "/app/packed"); return out

JOBS = dict(windows=windows, linux=lambda: linux("x86_64", "Linux"), frame=lambda: single("aarch64", "Steam-Frame"), linux1=lambda: single("x86_64", "Linux"))
for job in sys.argv[4:] or ("windows", "linux", "frame"): made = JOBS[job](); print(made, round(os.path.getsize(made) / 1e6, 1), "MB")
