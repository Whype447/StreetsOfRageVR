"""Puts the game in the Steam library (Linux), so that it can be started inside the headset. Only when asked for.
Steam adds the entry itself; this never writes to Steam's list of games."""
import base64, glob, json, os, shutil, socket, struct, subprocess, time, urllib.parse, urllib.request

APP = os.path.dirname(os.path.abspath(__file__))
ART = (("portrait.jpg", "p", 0), ("hero.jpg", "_hero", 1), ("wide.jpg", "", 3))      # picture, file name ending, Steam's number for it


def folder():
    """Where Steam lives, or None."""
    for f in ("~/.local/share/Steam", "~/.steam/steam", "~/.var/app/com.valvesoftware.Steam/.local/share/Steam"):
        if os.path.isdir(os.path.expanduser(f) + "/userdata"): return os.path.expanduser(f)


def entries(data):
    """Steam's own list of added games, read only."""
    at = 0
    def text():
        nonlocal at
        end = data.index(b"\0", at); t = data[at:end].decode("utf-8", "replace"); at = end + 1; return t
    def block():
        nonlocal at
        out = {}
        while at < len(data):
            kind = data[at]; at += 1
            if kind == 8: break
            name = text().lower()
            if kind == 0: out[name] = block()
            elif kind == 1: out[name] = text()
            elif kind == 2: out[name] = struct.unpack_from("<i", data, at)[0]; at += 4
            else: raise ValueError(kind)
        return out
    return [e for e in block().get("shortcuts", {}).values() if isinstance(e, dict)]


def find(steam, run):
    """(the list's folder, the game's number) when it is in the library already."""
    for path in glob.glob(steam + "/userdata/*/config/shortcuts.vdf"):
        try:
            with open(path, "rb") as f: data = f.read()
            for e in entries(data):
                if run in str(e.get("exe", "")) and e.get("appid"): return os.path.dirname(path), e["appid"] & 0xFFFFFFFF
        except (OSError, ValueError, IndexError, struct.error) as x: print("Steam's list could not be read:", type(x).__name__)
    return None


def pictures(where, number):
    """The cover for the library. Never replaces one you chose yourself."""
    os.makedirs(where + "/grid", exist_ok=True)
    for name, end, _ in ART:
        if not glob.glob(f"{where}/grid/{number}{end}.*"): shutil.copyfile(f"{APP}/steam-pictures/{name}", f"{where}/grid/{number}{end}.jpg")


class Client:
    """Talks to the running Steam client, where it allows that (its developer port, on this machine only)."""
    def __init__(self):
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open("http://127.0.0.1:8080/json", timeout=3) as r: pages = json.load(r)
        page = next(p for p in pages if p.get("title") == "SharedJSContext"); url = urllib.parse.urlsplit(page["webSocketDebuggerUrl"])
        if url.hostname not in ("127.0.0.1", "localhost"): raise OSError("not this machine")
        self.s = socket.create_connection((url.hostname, url.port or 80), 15); self.n = 0
        self.s.sendall(f"GET {url.path} HTTP/1.1\r\nHost: {url.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        head = b""
        while not head.endswith(b"\r\n\r\n"): head += self.take(1)
        if b" 101 " not in head.split(b"\r\n")[0]: raise OSError("refused")
    def take(self, n):
        out = b""
        while len(out) < n:
            got = self.s.recv(n - len(out))
            if not got: raise OSError("closed")
            out += got
        return out
    def run(self, js):
        self.n += 1; data = json.dumps(dict(id=self.n, method="Runtime.evaluate", params=dict(expression=js, awaitPromise=True, returnByValue=True))).encode(); mask = os.urandom(4)
        size = len(data); head = struct.pack("!BB", 0x81, 0x80 | size) if size < 126 else struct.pack("!BBH", 0x81, 0xFE, size) if size < 65536 else struct.pack("!BBQ", 0x81, 0xFF, size)
        self.s.sendall(head + mask + bytes(b ^ mask[i & 3] for i, b in enumerate(data)))
        while True:
            text = b""; last = False
            while not last:
                a, b = self.take(2); last = bool(a & 0x80); size = b & 127
                if size > 125: size = struct.unpack("!H" if size == 126 else "!Q", self.take(2 if size == 126 else 8))[0]
                part = self.take(size)
                if a & 15 < 3: text += part
                elif a & 15 == 8: raise OSError("closed")
            answer = json.loads(text or b"{}")
            if answer.get("id") != self.n: continue
            if "exceptionDetails" in answer.get("result", {}) or "error" in answer: raise ValueError(str(answer)[:300])
            return answer["result"]["result"].get("value")


def by_client(name, run, start, icon):
    """Through the running client: it can also mark the game as VR and show the cover at once."""
    c = Client(); q = json.dumps
    number = c.run(f"(async()=>{{const n=await SteamClient.Apps.AddShortcut({q(name)},{q(run)},'','');if(!(n>0))return 0;"
                   f"const a=SteamClient.Apps;a.SetShortcutName(n,{q(name)});a.SetShortcutStartDir(n,{q(start)});a.SetShortcutIcon(n,{q(icon)});if(a.SetShortcutIsVR)a.SetShortcutIsVR(n,true);return n}})()")
    if not number: raise ValueError("Steam gave no number")
    for file, _, kind in ART:
        try:
            with open(f"{APP}/steam-pictures/{file}", "rb") as f: c.run(f"SteamClient.Apps.SetCustomArtworkForApp({int(number)},'{base64.b64encode(f.read()).decode()}','jpg',{kind})")
        except (OSError, ValueError) as x: print("Cover not set:", type(x).__name__)
    return True


def by_file(entry):
    """SteamOS's own 'Add to Steam', the same as the right-click menu in desktop mode."""
    tool = shutil.which("steamos-add-to-steam")
    if not tool: return False
    r = subprocess.run([tool, entry], capture_output=True, text=True, timeout=40, stdin=subprocess.DEVNULL); print("Add to Steam:", r.returncode, (r.stdout + r.stderr).strip()[-300:]); return r.returncode == 0


def add(name, run, start, icon, entry):
    """'there', 'added', 'asked' (Steam was asked, but it isn't visible yet) or '' when it can't be done from here."""
    steam = folder()
    if not steam: print("Steam not found"); return ""
    there = find(steam, run)
    if there: pictures(*there); return "there"
    how = ""
    try: how = by_client(name, run, start, icon) and "added"; print("Steam library: added through the client")
    except Exception as x: print("Steam's client port:", type(x).__name__, str(x)[:200])
    if not how:
        try: how = by_file(entry) and "asked" or ""
        except (OSError, subprocess.SubprocessError) as x: print("Add to Steam:", type(x).__name__, x)
    for _ in range(24 if how == "asked" else 0):
        there = find(steam, run)
        if there: pictures(*there); return "added"
        time.sleep(.5)
    return how
