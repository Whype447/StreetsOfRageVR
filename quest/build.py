"""Makes the Quest app. usage: build.py <mod source> <parts folder, see get_parts.sh> <output folder> <signing key> [arm64-v8a|x86_64]
x86_64 is only for trying the app in an Android emulator. The game file must never get in: it is checked at the end."""
import compileall, glob, os, re, shutil, subprocess, sys, zipfile
from py_compile import PycInvalidationMode as M
SRC, PARTS, OUT, KEY = map(os.path.abspath, sys.argv[1:5]); ABI = sys.argv[5] if len(sys.argv) > 5 else "arm64-v8a"; ME = os.path.dirname(os.path.abspath(__file__))
CODE, VERSION = 5, "0.8.2.1"
SDK = PARTS + "/sdk/usr/local/android-sdk"; TOOLS, JAR = SDK + "/build-tools/33.0.0", SDK + "/platforms/android-33/android.jar"; CLANG = SDK + "/ndk/27.2.12479018/toolchains/llvm/prebuilt/linux-x86_64/bin"
W = f"{OUT}/{ABI}"; shutil.rmtree(W, ignore_errors=True); os.makedirs(W); APP, LIB = W + "/app", W + "/apk/lib/" + ABI; os.makedirs(LIB)
run = lambda *a, **k: subprocess.run(a, check=True, **k)

def unzip(path, to, want=lambda n: n):
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            m = None if n.endswith("/") else want(n)
            if m: p = os.path.join(to, m); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(z.read(n))

# ---- Python itself
DROP = tuple("test/ idlelib/ tkinter/ turtledemo/ ensurepip/ lib2to3/ venv/ pydoc_data/ sqlite3/ unittest/ distutils/ turtle.py".split())
unzip(f"{PARTS}/dl/python-stdlib.zip", APP + "/python/lib", lambda n: None if n.startswith(DROP) else n)
SKIP = re.compile(r"xx|_test|_sqlite3|_ssl|_hashlib|_codecs_|_multibyte|_elementtree|pyexpat|_curses")
unzip(f"{PARTS}/dl/python-{ABI}.zip", APP + "/python/lib-dynload", lambda n: os.path.basename(n) if n.startswith("lib-dynload/") and not SKIP.match(os.path.basename(n)) else None)
unzip(f"{PARTS}/dl/python-{ABI}.zip", LIB, lambda n: "libpython3.13.so" if n.endswith("/libpython3.13.so") else None)
unzip(f"{PARTS}/dl/python-{ABI}.zip", W + "/h", lambda n: n if n.startswith("include/") else None)
# ---- numpy and the headset library
SITE = APP + "/site"
unzip(glob.glob(f"{PARTS}/dl/numpy-*{ABI.replace('-', '_')}.whl")[0], SITE, lambda n: None if "/tests/" in n or n.endswith((".pyi", ".h", ".a", ".lib")) or n.startswith(("numpy/f2py", "numpy/distutils", "numpy/random/_examples")) else n)
XR = glob.glob(f"{PARTS}/dl/pyopenxr-*.whl")[0]
unzip(XR, SITE, lambda n: None if n.startswith(("xr/library/", "xr/api_layer/", "xr/utils/gl/glfw_util", "xr/utils/gl/pyside")) or n.endswith((".so", ".dll", ".pyi")) or "/examples" in n else n)
for f, text in (("library", 'import ctypes\nopenxr_loader_library = ctypes.CDLL("libopenxr_loader.so")\n__all__ = ["openxr_loader_library"]\n'), ("api_layer", "__all__ = []\n")):
    os.makedirs(f"{SITE}/xr/{f}", exist_ok=True); open(f"{SITE}/xr/{f}/__init__.py", "w").write("# Changed for Streets of Rage VR on Quest: the loader is one of the app's own libraries\n" + text)
unzip(f"{PARTS}/dl/loader.aar", LIB, lambda n: "libopenxr_loader.so" if n.endswith(f"/android.{ABI}/libopenxr_loader.so") or n == f"jni/{ABI}/libopenxr_loader.so" else None)
# ---- the game's program: the same files as on the PC, and the Quest's own
os.makedirs(APP + "/game")
for f in [f for f in glob.glob(SRC + "/*.py") if not f.endswith("onepass.py")] + glob.glob(ME + "/py/*.py") + [ME + "/test/selftest.py"] * (ABI == "x86_64"): shutil.copy(f, APP + "/game")
shutil.copytree(SRC + "/light", APP + "/game/light"); shutil.copytree(ME + "/licences", APP + "/licences")
# the same moment for every file, so that the same source gives the same app
compileall.compile_dir(APP + "/python/lib", quiet=2, legacy=True, invalidation_mode=M.UNCHECKED_HASH, stripdir=APP, workers=1); compileall.compile_dir(SITE, quiet=2, legacy=True, invalidation_mode=M.UNCHECKED_HASH, stripdir=APP, workers=1)
for d in (APP + "/python/lib", SITE):
    for p in glob.glob(d + "/**/*.py", recursive=True):
        if os.path.exists(p + "c"): os.remove(p)
compileall.compile_dir(APP + "/game", quiet=1, invalidation_mode=M.UNCHECKED_HASH, stripdir=APP)
def check(top):
    for r, _, fs in os.walk(top):
        for f in fs:
            b = open(os.path.join(r, f), "rb").read()
            assert f not in ("settings.json", "continue.sav") and not (b[0x100:0x104] == b"SEGA") and (b"BARE KNUCKLE" not in b or f.endswith((".py", ".pyc", ".so"))), "game data in " + f
check(APP); os.makedirs(W + "/apk/assets")
with zipfile.ZipFile(W + "/apk/assets/app.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for r, ds, fs in os.walk(APP):
        ds.sort()
        for f in sorted(fs): p = os.path.join(r, f); i = zipfile.ZipInfo(os.path.relpath(p, APP), (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, open(p, "rb").read())
# ---- native libraries
shutil.copy(f"{PARTS}/corebuild/libs/{ABI}/libretro.so", LIB)
run(f"{CLANG}/{'aarch64' if ABI != 'x86_64' else 'x86_64'}-linux-android29-clang", "-O2", "-shared", "-fPIC", "-fvisibility=hidden", "-I" + W + "/h/include/python3.13", ME + "/android/sor.c", "-o", LIB + "/libsor.so", "-L" + LIB, "-lpython3.13", "-laaudio", "-llog", "-landroid", "-Wl,-z,max-page-size=16384", "-Wl,-soname,libsor.so")
for f in glob.glob(LIB + "/*.so"): run(CLANG + "/llvm-strip", "--strip-unneeded", f)
# ---- the Java side, and the package
A = ME + "/android"; shutil.copytree(A + "/res", W + "/res"); os.makedirs(W + "/res/drawable-nodpi", exist_ok=True); shutil.copy(ME + "/../packaging/icon-1024.png" if os.path.exists(ME + "/../packaging/icon-1024.png") else SRC + "/packaging/icon-1024.png", W + "/res/drawable-nodpi/icon.png")
run(TOOLS + "/aapt2", "compile", "--dir", W + "/res", "-o", W + "/res.zip")
run(TOOLS + "/aapt2", "link", "-I", JAR, "--manifest", A + "/AndroidManifest.xml", "--version-code", str(CODE), "--version-name", VERSION, "--java", W + "/gen", "-o", W + "/base.apk", W + "/res.zip")
java = glob.glob(A + "/java/**/*.java", recursive=True) + glob.glob(W + "/gen/**/*.java", recursive=True); os.makedirs(W + "/classes")
run("javac", "-nowarn", "-source", "11", "-target", "11", "-classpath", JAR, "-d", W + "/classes", *java)
run(TOOLS + "/d8", "--release", "--min-api", "29", "--lib", JAR, "--output", W + "/apk", *glob.glob(W + "/classes/**/*.class", recursive=True))
with zipfile.ZipFile(W + "/base.apk", "a", zipfile.ZIP_DEFLATED) as z:
    for r, _, fs in os.walk(W + "/apk"):
        for f in sorted(fs): p = os.path.join(r, f); z.write(p, os.path.relpath(p, W + "/apk"), zipfile.ZIP_STORED if f == "app.zip" else zipfile.ZIP_DEFLATED)
apk = f"{OUT}/Streets-of-Rage-VR-Quest{'' if ABI != 'x86_64' else '-emulator'}.apk"
run(TOOLS + "/zipalign", "-f", "-p", "4", W + "/base.apk", W + "/aligned.apk")
run(TOOLS + "/apksigner", "sign", "--ks", KEY, "--ks-pass", "file:" + KEY + ".pass", "--out", apk, W + "/aligned.apk"); run(TOOLS + "/apksigner", "verify", apk)
print(apk, round(os.path.getsize(apk) / 1e6, 1), "MB")
