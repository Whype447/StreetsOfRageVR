"""What the Android app runs first: a log the player can find, and a window that says so when something fails."""
import ctypes, faulthandler, io, os, sys, time, traceback
HOME, native = os.environ["SOR_HOME"], ctypes.CDLL("libsor.so")
native.sor_log.argtypes = native.sor_problem.argtypes = [ctypes.c_char_p]
if os.path.exists(os.path.join(HOME, "log.txt")): os.replace(os.path.join(HOME, "log.txt"), os.path.join(HOME, "log-before.txt"))      # keeps the one from the last time


class Log(io.TextIOBase):
    file = open(os.path.join(HOME, "log.txt"), "w", encoding="utf-8", buffering=1)
    def writable(self): return True
    def write(self, s):
        self.file.write(s)
        if s.strip(): native.sor_log(s.rstrip().encode())
        return len(s)
    def flush(self): self.file.flush()

sys.stdout = sys.stderr = Log(); faulthandler.enable(Log.file)
print("Streets of Rage VR, Quest,", time.strftime("%Y-%m-%d %H:%M"), "Python", sys.version.split()[0])
try:
    import quest
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "selftest.py")): import selftest; selftest.run()   # only in the build for trying things in an emulator
    else: quest.main()
except SystemExit as e:
    if e.code: print(e); native.sor_problem(str(e).encode()); sys.exit(1)
except BaseException:
    text = traceback.format_exc(); print(text); native.sor_problem(text[-3000:].encode()); sys.exit(1)
