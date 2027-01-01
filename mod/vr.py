"""Headset mode (OpenXR: SteamVR, Virtual Desktop / VDXR). The game lives in game.py.

Punch by punching. Left stick walks where you look, right stick turns (pull back for a
full turn-around), click the right stick to go round the three views."""
import ctypes, gc, math, os, sys, time
import glfw, xr
import numpy as np
import xr.utils.gl as xgl
from xr.utils.gl import ContextObject
from OpenGL.GL import *
import pad
import render as R
import assist
from combat import ANSWER
import guide
from game import *
from feel import Feel, guard, blend
from hands import WEAPONS as CAN_EQUIP
from menu import Menu, act_on, load as load_settings, save as save_settings, FIRST, THIRD, THEATRE, SPAWNS, INPUTS, ASSISTS
from sor1_3d import walk, look_side

PX = 36.0            # game pixels per metre: makes Axel about 1.75 m tall
PUNCH_SPEED = 1.5    # metres per second a fist must travel to count
TURN = math.radians(45)
HAND = .76           # size of your fists in first person; lower = smaller
DEAD = .2                 # stick movement ignored around the middle
KEY = (255, 0, 255)       # COLOUR KEY passthrough: set the same colour in Virtual Desktop or Steam Link
TABLE = 430.0             # game pixels per metre on the tabletop
THROWN = .9               # metres a second across the floor: a hand opening faster than this throws
RATE_EXT = "XR_FB_display_refresh_rate"
RATE = float(os.environ.get("SOR_RATE", 0))    # pictures a second to ask for; 0 = as the headset is set
BASE = float(os.environ.get("SOR_BASE", 0))    # dots per eye, each way, to draw at most; 0 = as many as the headset asks for
ONEPASS = os.environ.get("SOR_ONEPASS") == "1" # both eyes in one go: see onepass.py
MIRROR = os.environ.get("SOR_MIRROR") != "0" and not ONEPASS   # show the picture in the desktop window as well
FRAME_EXT = "XR_VALVE_frame_controller_interaction"
EGL_EXT = "XR_MNDX_egl_enable"                 # Linux only: the other way of handing over pictures (see Window)
WAY = os.environ.get("SOR_WAY", "glx")         # Linux only, chosen by start.py: glx, egl, or wayland (egl on a Wayland window)


class NoHeadset(SystemExit):
    """Trying another way of handing over pictures would not help."""


class NoSession(Exception):
    """The VR software took our pictures' details but gave no working connection."""


def create_session(instance, create_info=None):
    """The library's own, but it says what came back, and doesn't carry on with an empty connection."""
    made = xr.Session(); made.instance, made._create_info = instance, create_info
    got = xr.raw_functions.xrCreateSession(instance, create_info, ctypes.byref(made))
    there = bool(ctypes.cast(made, ctypes.c_void_p).value)
    print("Session:", got, "| connection given:", there)
    bad = xr.check_result(xr.Result(got))
    if bad.is_exception(): raise bad
    if not there: raise NoSession(f"The VR software answered {got} without a connection")
    return made
xr.create_session = create_session


def on_connected(): """Set by start.py: the headset accepted us."""
def on_drawn(): """Set by start.py: the first picture went to the headset."""

V, F, BOOL, POSE, BUZZ = (xr.ActionType.VECTOR2F_INPUT, xr.ActionType.FLOAT_INPUT, xr.ActionType.BOOLEAN_INPUT,
                          xr.ActionType.POSE_INPUT, xr.ActionType.VIBRATION_OUTPUT)
KINDS = dict(move=V, turn=V, punch_l=F, punch_r=F, jump=BOOL, special=BOOL, start=BOOL, view=BOOL, recentre=BOOL,
             grab_l=F, grab_r=F,
             grip_l=POSE, grip_r=POSE, aim_l=POSE, aim_r=POSE, buzz_l=BUZZ, buzz_r=BUZZ)
COMMON = dict(grip_l="left/input/grip/pose", grip_r="right/input/grip/pose", aim_l="left/input/aim/pose",
              aim_r="right/input/aim/pose", buzz_l="left/output/haptic", buzz_r="right/output/haptic")
STICKS = dict(COMMON, move="left/input/thumbstick", turn="right/input/thumbstick",
              punch_l="left/input/trigger/value", punch_r="right/input/trigger/value",
              jump="right/input/a/click", special="right/input/b/click",
              view="right/input/thumbstick/click", recentre="left/input/thumbstick/click")
XY = [dict(STICKS, start="left/input/menu/click"), dict(start="left/input/y/click")]      # sticks, A and B on the right, X and Y on the left
WMR = dict(STICKS, jump="right/input/squeeze/click", special="left/input/squeeze/click", start="left/input/menu/click")        # sticks, but no A or B
# Every kind of controller: what each button does, and the extension it needs (None: always known).
# The runtime picks the entry of the controller in your hands; without one it converts the nearest.
PROFILES = {
    "/interaction_profiles/valve/frame_controller_valve": (FRAME_EXT, [dict(STICKS, start="left/input/view/click"), dict(start="right/input/menu/click")]),
    "/interaction_profiles/oculus/touch_controller": (None, XY),                                           # Quest, Rift, Rift S
    "/interaction_profiles/bytedance/pico4_controller": ("XR_BD_controller_interaction", XY),
    "/interaction_profiles/bytedance/pico_neo3_controller": ("XR_BD_controller_interaction", XY),
    "/interaction_profiles/bytedance/pico_ultra_controller_bd": ("XR_BD_ultra_controller_interaction", XY),
    "/interaction_profiles/valve/index_controller": (None, [dict(STICKS, start="left/input/b/click"), dict(start="left/input/a/click")]),     # Index, also with Bigscreen Beyond and Pimax
    "/interaction_profiles/hp/mixed_reality_controller": ("XR_EXT_hp_mixed_reality_controller", XY),
    "/interaction_profiles/htc/vive_cosmos_controller": ("XR_HTC_vive_cosmos_controller_interaction", XY),
    "/interaction_profiles/htc/vive_focus3_controller": ("XR_HTC_vive_focus3_controller_interaction", XY),
    "/interaction_profiles/microsoft/motion_controller": (None, [WMR]),
    "/interaction_profiles/samsung/odyssey_controller": ("XR_EXT_samsung_odyssey_controller", [WMR]),
    "/interaction_profiles/htc/vive_controller": (None, [dict(WMR, move="left/input/trackpad", turn="right/input/trackpad",               # Vive wands: touch pads for sticks
                                                          view="right/input/menu/click", recentre="left/input/trackpad/click")]),
    "/interaction_profiles/khr/generic_controller": ("XR_KHR_generic_controller", [dict(STICKS, jump="right/input/primary/click",          # any other: PS VR2 Sense, Pimax Crystal...
                                                          special="right/input/secondary/click", start="left/input/secondary/click")]),
    "/interaction_profiles/khr/simple_controller": (None, [dict(COMMON, start="left/input/menu/click", jump="right/input/select/click", special="left/input/select/click")]),
}


class Window:
    """The desktop window: a graphics context, and a mirror of what you see."""
    def __init__(self, egl=False):
        if not glfw.init(): raise SystemExit("Could not open a window")
        glfw.default_window_hints()
        if egl: glfw.window_hint(glfw.CONTEXT_CREATION_API, glfw.EGL_CONTEXT_API)
        print("Window library:", glfw.get_version_string().decode(), "|", getattr(glfw._glfw, "_name", ""))
        self.w = glfw.create_window(960, 720, "Streets of Rage VR (close this window to quit)", None, None)
        if not self.w: raise SystemExit("Could not create an OpenGL window")
        self.make_current(); glfw.swap_interval(0)
        self.egl = egl_details() if egl else None
        text = lambda n: (glGetString(n) or b"?").decode(errors="replace")
        print("Graphics:", text(GL_VENDOR), "|", text(GL_RENDERER), "|", text(GL_VERSION), "|", WAY if os.name != "nt" else "wgl")
        if ICON: glfw.set_window_icon(self.w, len(ICON), ICON)
    def make_current(self): glfw.make_context_current(self.w)
    def done_current(self): glfw.make_context_current(None)
    def destroy(self): glfw.destroy_window(self.w)


ICON = []                                                 # pictures for the window's corner, if the launcher brought any


def egl_details():
    """The window's EGL display, context, settings and way to look up functions, straight from the system's library."""
    egl = ctypes.CDLL("libEGL.so.1"); P, I = ctypes.c_void_p, ctypes.c_int32
    egl.eglGetCurrentDisplay.restype = egl.eglGetCurrentContext.restype = P
    show, ctx, number, count, found = P(egl.eglGetCurrentDisplay()), P(egl.eglGetCurrentContext()), I(), I(), P()
    CONFIG_ID, NONE = 0x3028, 0x3038
    egl.eglQueryContext(show, ctx, CONFIG_ID, ctypes.byref(number))
    egl.eglChooseConfig(show, (I * 3)(CONFIG_ID, number.value, NONE), ctypes.byref(found), 1, ctypes.byref(count))
    if not (show and ctx and found): raise SystemExit("The graphics driver did not give the game a usable window.")
    return show, ctx, found, egl.eglGetProcAddress


class EGLBinding:
    def __init__(self, window):
        window.make_current(); show, ctx, config, proc = window.egl
        self.graphics_binding = xr.GraphicsBindingEGLMNDX(get_proc_address=ctypes.cast(proc, xr.PFN_xrEglGetProcAddressMNDX)); kinds = dict(xr.GraphicsBindingEGLMNDX._fields_)
        for name, it in (("display", show), ("config", config), ("context", ctx)): setattr(self.graphics_binding, name, ctypes.cast(it, kinds[name]))
        self.pointer = ctypes.cast(ctypes.pointer(self.graphics_binding), ctypes.c_void_p)


class GLXBinding:
    """With every detail filled in: the library leaves two out, and SteamVR on Linux may want them."""
    def __init__(self, window):
        from OpenGL import GLX
        window.make_current(); gl = ctypes.CDLL("libGL.so.1"); P, I = ctypes.c_void_p, ctypes.c_int
        gl.glXGetCurrentDisplay.restype = gl.glXGetCurrentContext.restype = gl.glXChooseFBConfig.restype = P
        gl.glXGetCurrentDrawable.restype = ctypes.c_ulong
        gl.glXGetFBConfigAttrib.argtypes = gl.glXQueryContext.argtypes = [P, P, I, ctypes.POINTER(I)]
        gl.glXChooseFBConfig.argtypes = [P, I, ctypes.POINTER(I), ctypes.POINTER(I)]
        show, ctx, number, screen, visual, count = P(gl.glXGetCurrentDisplay()), P(gl.glXGetCurrentContext()), I(), I(), I(), I()
        CONFIG_ID, SCREEN, VISUAL_ID = 0x8013, 0x800C, 0x800B
        gl.glXQueryContext(show, ctx, CONFIG_ID, ctypes.byref(number)); gl.glXQueryContext(show, ctx, SCREEN, ctypes.byref(screen))
        found = gl.glXChooseFBConfig(show, screen, (I * 3)(CONFIG_ID, number.value, 0), ctypes.byref(count))
        b = self.graphics_binding = xr.GraphicsBindingOpenGLXlibKHR(); kinds = dict(b._fields_)
        b.x_display = ctypes.cast(show, kinds["x_display"]); b.glx_context = ctypes.cast(ctx, kinds["glx_context"]); b.glx_drawable = gl.glXGetCurrentDrawable()
        if found and count.value:
            config = ctypes.cast(found, ctypes.POINTER(P))[0]; gl.glXGetFBConfigAttrib(show, config, VISUAL_ID, ctypes.byref(visual))
            b.glx_fbconfig, b.visualid = ctypes.cast(config, kinds["glx_fbconfig"]), visual.value
        print("GLX: config", number.value, "visual", visual.value, "found", count.value)
        self.pointer = ctypes.cast(ctypes.pointer(b), ctypes.c_void_p)


def bind_graphics(window):
    """Our own choice: the library's tries EGL first, and newer PyOpenGL versions stop there on Windows."""
    if window.egl: return EGLBinding(window)
    return (xgl.WGLGraphicsBinding if os.name == "nt" else GLXBinding)(window)
xgl.create_graphics_binding = bind_graphics


FORMAT = [None]
def pick_format(formats):
    for f in (GL_SRGB8_ALPHA8, GL_RGBA8, GL_RGBA16F, GL_RGB10_A2):
        if int(f) in [int(x) for x in formats]: FORMAT[0] = f; return f
    raise RuntimeError("The headset offers no usable picture format")
xgl.OpenGLGraphics.select_color_swapchain_format = staticmethod(pick_format)


def make_actions(ctx, names):
    acts = {n: xr.create_action(ctx.default_action_set, xr.ActionCreateInfo(
        action_type=k, action_name=n, localized_action_name=n.replace("_", " "))) for n, k in KINDS.items()}
    for profile, (needs, sets) in PROFILES.items():
        if needs and needs not in names: continue
        # the grip buttons, where they aren't already jump and special; not every kind names them the same way
        gripped = sets[0].get("punch_l") == STICKS["punch_l"] and "squeeze" not in sets[0]["jump"]
        for way in (("value", "click", None) if gripped else (None,)):
            extra = [dict(grab_l="left/input/squeeze/" + way, grab_r="right/input/squeeze/" + way)] if way else []
            binds = [xr.ActionSuggestedBinding(acts[n], xr.string_to_path(ctx.instance, "/user/hand/" + p))
                     for s in sets + extra for n, p in s.items()]
            try:
                xr.suggest_interaction_profile_bindings(ctx.instance, xr.InteractionProfileSuggestedBinding(
                    interaction_profile=xr.string_to_path(ctx.instance, profile),
                    count_suggested_bindings=len(binds),
                    suggested_bindings=(xr.ActionSuggestedBinding * len(binds))(*binds)))
                break
            except xr.exception.XrException as e:
                if way is None: print("Controller type skipped:", profile.split("/")[-1], type(e).__name__)
    return acts


def pose_matrix(p):
    q, t = p.orientation, p.position
    x, y, z, w = q.x, q.y, q.z, q.w
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), t.x],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), t.y],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y), t.z], [0, 0, 0, 1.0]])

def rigid_inverse(m):
    r = m[:3, :3].T; out = np.eye(4); out[:3, :3] = r; out[:3, 3] = -r @ m[:3, 3]; return out

def heading(m): return math.atan2(m[0, 2], m[2, 2])      # 0 = looking along -z, + = left


class Body:
    """Ties the room you stand in to the place your character stands in."""
    def __init__(self):
        self.home, self.yaw, self.ready = np.zeros(3), 0.0, False
        self.seat, self.seat_yaw = np.zeros(3), 0.0           # where screens and models are placed
    def recentre(self, head, face=1):
        """Look straight ahead: along the street, or back down it when facing left."""
        self.seat, self.seat_yaw, self.ready = head[:3, 3].copy(), heading(head), True
        self.home, self.yaw = self.seat.copy(), self.seat_yaw + (0 if face > 0 else math.pi)
    def turn(self, by, head):
        off = head[:3, 3] - self.home                     # spin around your head, not the room
        self.home = head[:3, 3] - R.turn_y(by)[:3, :3] @ off
        self.yaw += by
    def orbit(self, by, head):
        off = head[:3, 3] - self.seat
        self.seat = head[:3, 3] - R.turn_y(by)[:3, :3] @ off; self.seat_yaw += by
    def to_room(self, x, up, z):
        """Game space -> room space, with the character at (x, z)."""
        return (R.translate(*self.home) @ R.turn_y(math.pi / 2 + self.yaw) @ R.scale(1 / PX)
                @ R.translate(-x, -(R.EYE + up), -z))
    def ahead(self): return R.translate(*self.seat) @ R.turn_y(self.seat_yaw)


class Fist:
    """Spots a real punch: the hand moving quickly away from the head."""
    def __init__(self): self.track, self.armed, self.pose, self.speed = [], True, None, None
    def seen(self, now, pose, head, easy=True):
        self.pose = pose
        self.track = [s for s in self.track if now - s[0] < .06] + [(now, pose[:3, 3] - head[:3, 3])]
        self.speed = None
        if len(self.track) < 2 or now - self.track[0][0] < .015: return False
        a, b = self.track[0], self.track[-1]
        v = (b[1] - a[1]) / (b[0] - a[0])
        self.speed = float(v @ head[:3, 0]), float(v[1]), float(v @ head[:3, 2])
        flat = b[1] * (1, 0, 1)
        out = float(v @ flat) / (np.linalg.norm(flat) + 1e-6)
        if easy and out > PUNCH_SPEED * .35: out = math.hypot(out, .75 * float(v[1]))       # reaching up or down counts too
        elif not easy and v[1] > abs(out): out = 0.0           # straight up is not a punch at anyone
        if out < PUNCH_SPEED * .4: self.armed = True
        if self.armed and out > PUNCH_SPEED: self.armed = False; return True
        return False


def buzz(ctx, action, strength, ms):
    v = xr.HapticVibration(amplitude=strength, duration=int(ms * 1e6), frequency=xr.FREQUENCY_UNSPECIFIED)
    try:
        xr.apply_haptic_feedback(ctx.session, xr.HapticActionInfo(action=action), v)
    except xr.exception.XrException: pass


# "The headset's own menu is in front" is an answer, not a failure. The library raises it as an error by default,
# which used to end the game the moment that menu opened. "No event waiting" does have to stay one: its loop needs it.
xr.exception.raise_on_qualified_success = False
xr.exception.EventUnavailable.is_exception = staticmethod(lambda: True)
LOST = (xr.exception.SessionLostError, xr.exception.InstanceLostError, xr.exception.SessionNotRunningError)
PATIENCE = 600                                               # seconds to wait for a headset that went away


class Pace:
    """Keeps an eye on the speed: writes it in the log, and draws a smaller picture where that is possible and helps."""
    SPAN = 360                                               # pictures between two looks
    def __init__(self, ctx): self.ctx, self.last, self.before, self.looks, self.settled = ctx, None, None, 0, False; self.clear()
    def clear(self): self.n = self.missed = 0; self.work, self.ends, self.steps = [], [], []
    def frame(self, state, began, drawn, ended, counts):
        t, step = state.predicted_display_time, max(1, state.predicted_display_period)
        if not counts: self.clear(); self.last = t; return
        if self.last: self.missed += min(20, max(0, round((t - self.last) / step) - 1))
        self.last = t; self.n += 1; self.work.append((drawn - began) * 1e3); self.ends.append((ended - drawn) * 1e3); self.steps.append(began)
        if self.n >= self.SPAN: self.look(step / 1e6); self.clear()
    def look(self, step):
        late = self.missed / (self.n + self.missed); work, ends, gaps = np.array(self.work), np.array(self.ends), np.diff(self.steps) * 1e3; self.looks += 1
        if self.looks < 16 or self.looks % 10 == 0:
            print(f"Speed: {1000 / step:.0f} pictures a second wanted, {late:.0%} late | our work {work.mean():.1f} ms, worst 5% {np.percentile(work, 95):.1f}, most {work.max():.0f} | handing over {ends.mean():.1f} ms, worst 5% {np.percentile(ends, 95):.1f}"
                  f" | between pictures {gaps.mean():.1f} ms, uneven by {gaps.std():.1f} | size {self.ctx.part or 1:.0%}")
        part = self.ctx.part
        if part is None or self.settled: return
        if self.before and late > self.before[0] * .8 and late > .05: self.ctx.part, self.settled = self.before[1], True; print("A smaller picture didn't help: back to", f"{self.before[1]:.0%}")
        elif late > .05 and part > .7: self.before = (late, part); self.ctx.part = round(part - .1, 2)
        else: self.before = None


class Headset(ContextObject):
    """The library's connection to the headset, made to survive what headsets really do."""
    part = None                                              # share of the picture that is drawn, where it can change (onepass.py)
    closed = False                                           # the desktop window was closed while the headset was away
    def poll_xr_events(self):
        stop = again = False
        for _ in range(64):
            try: super().poll_xr_events(); known = True
            except ValueError: known = False                 # news from a runtime newer than the library: skip it, read on
            stop |= self.exit_render_loop; again |= self.request_restart
            if known: break
        if not self.session_is_running:                      # nobody draws now, so look after the window from here
            glfw.poll_events()
            if glfw.window_should_close(self.context_provider.w): stop = self.closed = True
        self.exit_render_loop, self.request_restart = stop, again

    def details(self):
        try:
            about = xr.get_instance_properties(self.instance)
            print("VR software:", about.runtime_name.decode() if isinstance(about.runtime_name, bytes) else about.runtime_name, xr.Version(about.runtime_version), "| pictures:", [(c.width, c.height) for c in self.swapchains], "format", FORMAT[0])
        except Exception as e: print("VR software: no details,", type(e).__name__)

    def __enter__(self):
        try:
            made = super().__enter__(); self.details()
            if BASE: self.part = round(min(1.0, BASE / math.sqrt(self.swapchains[0].width * self.swapchains[0].height)), 2)      # may shrink further: see Pace
            return made
        except BaseException: self.__exit__(None, None, None); raise

    def ask_rate(self):
        """The speed of the headset's screen, where it lets us choose."""
        if not RATE: return
        P, F = ctypes.c_void_p, ctypes.c_float; get = lambda name, *args: ctypes.CFUNCTYPE(ctypes.c_int, P, *args)(ctypes.cast(xr.get_instance_proc_addr(self.instance, name), P).value); s = ctypes.cast(self.session, P)
        try:
            count, now = ctypes.c_uint32(), F(); many = get("xrEnumerateDisplayRefreshRatesFB", ctypes.c_uint32, P, P); many(s, 0, ctypes.byref(count), None); rates = (F * count.value)(); many(s, count.value, ctypes.byref(count), rates)
            get("xrGetDisplayRefreshRateFB", P)(s, ctypes.byref(now)); pick = min((r for r in rates if r >= RATE - 1), default=0)
            print("Screen speeds offered:", [round(r, 1) for r in rates], "| was", round(now.value, 1), "| asked for", round(pick, 1), "| answer", get("xrRequestDisplayRefreshRateFB", F)(s, pick) if pick else "-")
        except Exception as e: print("Screen speed can't be chosen here:", type(e).__name__)

    def frame_loop(self):
        """The library's, with the time of every step known, and the screen's speed asked for."""
        xr.attach_session_action_sets(session=self.session, attach_info=xr.SessionActionSetsAttachInfo(count_action_sets=len(self.action_sets), action_sets=(xr.ActionSet * len(self.action_sets))(*self.action_sets)))
        told, pace, clock = False, Pace(self), time.perf_counter
        while True:
            self.exit_render_loop = False; self.poll_xr_events()
            if self.exit_render_loop: return
            if not self.session_is_running: time.sleep(.1); continue
            if self.session_state not in (xr.SessionState.READY, xr.SessionState.SYNCHRONIZED, xr.SessionState.VISIBLE, xr.SessionState.FOCUSED): continue
            if not told: told = True; self.ask_rate()
            state = xr.wait_frame(self.session); began = clock(); xr.begin_frame(self.session); self.render_layers = []; self.graphics.make_current()
            yield state
            drawn = clock()
            xr.end_frame(self.session, frame_end_info=xr.FrameEndInfo(display_time=state.predicted_display_time, environment_blend_mode=self.environment_blend_mode, layers=self.render_layers))
            glGetError()                                     # SteamVR on Linux leaves one behind
            pace.frame(state, began, drawn, clock(), self.session_state == xr.SessionState.FOCUSED and bool(self.render_layers))

    def __exit__(self, *_):
        """Let go of everything, also when the runtime has already gone."""
        window = self.context_provider
        for name, end in (("default_action_set", xr.destroy_action_set), ("space", xr.destroy_space), ("session", xr.destroy_session), ("graphics", lambda g: g.destroy()), ("instance", xr.destroy_instance)):
            it = getattr(self, name, None); setattr(self, name, None)
            if it is None: continue
            if name == "graphics": window = None
            try: end(it)
            except Exception: pass
        if window: window.destroy()


def run(game):
    """Play until the player leaves. If the headset drops the connection, wait for it and carry on from the same moment."""
    keep = {}
    while True:
        try: again = connect(game, keep)
        except SystemExit:
            if "seen" not in keep: raise                     # it never worked: say why
            again = True
        if not again or time.time() - keep.get("seen", 0) > PATIENCE: return
        if not keep.get("told"): print("The headset closed the connection. The game is paused and carries on when the headset is back."); keep["told"] = True
        time.sleep(2)


def connect(game, keep):
    try: names = {(p.extension_name.decode() if isinstance(p.extension_name, bytes) else str(p.extension_name))
                  for p in xr.enumerate_instance_extension_properties()}
    except xr.exception.XrException as e:
        raise NoHeadset(f"No VR software found ({type(e).__name__}). Start SteamVR, Virtual Desktop or Meta Horizon Link first.")
    if xr.KHR_OPENGL_ENABLE_EXTENSION_NAME not in names:
        raise NoHeadset("The VR software that is active on this computer cannot show this kind of game (OpenGL). "
                         "In SteamVR, open Settings > OpenXR and choose SteamVR as the OpenXR runtime.")
    if "told names" not in keep: keep["told names"] = True; print("VR software offers:", " ".join(sorted(n for n in names if any(k in n for k in ("opengl", "vulkan", "egl", "interaction", "controller", "refresh", "foveat", "perf", "convert")))))
    egl = os.name != "nt" and WAY != "glx"
    if egl and EGL_EXT not in names: raise SystemExit("The VR software doesn't take pictures this way (EGL).")
    ext = [xr.KHR_OPENGL_ENABLE_EXTENSION_NAME] + [EGL_EXT] * egl + [RATE_EXT] * (RATE > 0 and RATE_EXT in names) + sorted({e for e, _ in PROFILES.values() if e in names})
    for version in (xr.Version(1, 0, 34), None):        # older runtimes only accept 1.0
        app = xr.ApplicationInfo(application_name="SoR1 VR", engine_name="SoR1 VR")
        if version: app.api_version = version
        try:
            window = Window(egl); kind = Headset
            if ONEPASS:
                import onepass
                if onepass.able(): kind = onepass.Headset
                else: window.destroy(); raise SystemExit("This graphics driver can't draw both eyes at once.")
            return session(game, kind(
                context_provider=window,
                session_create_info=xr.SessionCreateInfo(),      # its own: the library shares the default one between connections
                instance_create_info=xr.InstanceCreateInfo(application_info=app, enabled_extension_names=ext),
                reference_space_create_info=xr.ReferenceSpaceCreateInfo(
                    reference_space_type=xr.ReferenceSpaceType.LOCAL)), names, keep)
        except xr.exception.ApiVersionUnsupportedError: continue
        except (xr.exception.FormFactorUnavailableError, xr.exception.FormFactorUnsupportedError):
            raise NoHeadset("The headset is not connected. Put it on, check that SteamVR, Virtual Desktop or Horizon Link sees it, and try again.")
        except (xr.exception.RuntimeUnavailableError, xr.exception.RuntimeFailureError) as e:
            raise SystemExit(f"The VR runtime did not start ({type(e).__name__}). Start SteamVR, Virtual Desktop or Meta Horizon Link first.")


def session(game, context, names, keep):
    """One stay in the headset. True when it ended without anyone asking for it, so it should be opened again."""
    try: asked = show(game, context, names, keep)
    except LOST: return True
    return context.request_restart and not asked


def show(game, context, names, keep):
    window = context.context_provider; asked, one = False, None
    with context as ctx:
        window.make_current()
        print("Headset:", xr.get_system_properties(ctx.instance, ctx.system_id).system_name, "| Steam Frame controllers:", FRAME_EXT in names)
        glDisable(GL_FRAMEBUFFER_SRGB)                       # colours are written ready-made
        view = R.Renderer(game, linear=FORMAT[0] != GL_SRGB8_ALPHA8)
        canvas = R.Canvas(); view.update()
        acts = make_actions(ctx, names)
        try: blends = list(xr.enumerate_environment_blend_modes(ctx.instance, ctx.system_id, xr.ViewConfigurationType.PRIMARY_STEREO))
        except xr.exception.XrException: blends = []
        can = any(int(getattr(b, "value", b)) == int(xr.EnvironmentBlendMode.ALPHA_BLEND.value) for b in blends)
        print("Passthrough:", "available" if can else "by colour key only")
        play = Play(game, view, ctx, acts, can)
        if "debug" in keep: play.menu.debug.update(keep["debug"])      # back after a break: the same cheats
        keep["debug"] = play.menu.debug; on_connected(); drawn = False
        gc.collect(); gc.freeze(); gc.set_threshold(50000, 50, 1000)      # Python's tidying up is a hitch you can see: seldom, and not the whole street each time
        for frame in ctx.frame_loop():
            for _ in range(8):                               # what the runtime left behind isn't our error
                if glGetError() == GL_NO_ERROR: break
            keep["seen"], keep["told"] = time.time(), False
            glfw.poll_events()
            if glfw.window_should_close(window.w): asked = True; xr.request_exit_session(ctx.session); glfw.set_window_should_close(window.w, False)
            play.think(frame)
            if play.leaving: play.leaving = False; asked = True; xr.request_exit_session(ctx.session)
            for n, eye in enumerate(ctx.view_loop(frame)):
                target = ctx.graphics.swapchain_framebuffer
                chain = ctx.swapchains[n]
                one = ctx.part if len(ctx.swapchains) == 2 else None; size = [int(n * (one or 1)) // 8 * 8 if one else n for n in (chain.width, chain.height)]
                canvas.begin(*size)
                if not drawn: view.screen(np.zeros((4, 4)))      # nothing to see: a picture used for the first time halfway through can cost a whole one on the Frame's kind of driver
                play.draw(eye)
                canvas.end(target)
                if os.name != "nt": glFlush()                # start on it now, not when the headset asks
                if MIRROR and n == 0 and play.count % 2 == 0: mirror(window, target, chain)
            if one and ctx.render_layers:                    # a smaller picture: tell the headset how much of it counts
                layer = ctx.render_layers[-1]._obj
                for n in range(layer.view_count): layer.views[n].sub_image.image_rect.extent[:] = size
            see_room = play.sees_room()
            ctx.environment_blend_mode = xr.EnvironmentBlendMode.ALPHA_BLEND if see_room else xr.EnvironmentBlendMode.OPAQUE
            if ctx.render_layers and see_room:
                ctx.render_layers[-1]._obj.layer_flags = xr.CompositionLayerFlags.BLEND_TEXTURE_SOURCE_ALPHA_BIT
            play.count += 1
            if ctx.render_layers and not drawn: drawn = True; print("First picture sent to the headset"); on_drawn()
    return asked or context.closed


def mirror(window, source, chain):
    w, h = glfw.get_framebuffer_size(window.w)
    if min(w, h) < 1: return
    cw, ch = chain.width, chain.height                       # crop to the window's shape
    k = min(cw / w, ch / h); x, y = int((cw - w * k) / 2), int((ch - h * k) / 2)
    glBindFramebuffer(GL_READ_FRAMEBUFFER, source); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, 0)
    glBlitFramebuffer(x, y, cw - x, ch - y, 0, 0, w, h, GL_COLOR_BUFFER_BIT, GL_LINEAR)
    glfw.swap_buffers(window.w)
    glBindFramebuffer(GL_FRAMEBUFFER, source)


class Play:
    def __init__(self, game, view, ctx, acts, can_passthrough=False):
        self.g, self.view, self.ctx, self.acts = game, view, ctx, acts
        self.body, self.fists = Body(), (Fist(), Fist())
        self.set = load_settings(); self.menu = Menu(self.set, can_passthrough); self.leaving = False
        self.g.cheats = self.menu.debug; self.pad = pad.headset()
        if self.set["passthrough"] == "ON" and not can_passthrough: self.set["passthrough"] = "OFF"
        self.spaces, self.was, self.held, self.by_hand = {}, {}, set(), self.set["input"] == INPUTS[0]
        self.owed, self.then, self.count, self.dt = 0.0, None, 0, .011
        self.head, self.panel, self.last_fist = np.eye(4), None, 0
        self.was_playing, self.shown_view, self.wait_release = False, self.set["view"], False
        self.menu_at, self.shade, self.moving, self.aim, self.blink = np.eye(4), 0.0, False, None, 0.0
        self.cam_was = self.cam_now = (0.0, 0.0)
        self.feel = Feel(view)
        self.punches = assist.Punches()
        self.grips, self.trail, self.mute, self.wants = [False, False], [[], []], [0.0, 0.0], [False, False]
        self.pointing, self.guarding, self.holding, self.hold_at = [None, None], 0.0, 0.0, [None, None]
        self.newcomer, self.choosing, self.choice, self.choose_age = False, False, 1, 0.0
        self.head_space = xr.create_reference_space(ctx.session, xr.ReferenceSpaceCreateInfo(
            reference_space_type=xr.ReferenceSpaceType.VIEW))

    def sees_room(self):
        return self.g.playing and self.set["view"] == THEATRE and self.set["passthrough"] == "ON" and self.menu.can_pass

    def locate(self, space, when):
        loc = xr.locate_space(space, self.ctx.space, when)
        ok = xr.SPACE_LOCATION_POSITION_VALID_BIT | xr.SPACE_LOCATION_ORIENTATION_VALID_BIT
        return pose_matrix(loc.pose) if loc.location_flags & ok == ok else None

    def pressed(self, name, now):
        """True only at the moment something goes down."""
        before, self.was[name] = self.was.get(name, False), now
        return now and not before

    def think(self, frame):
        g, ctx, when = self.g, self.ctx, frame.predicted_display_time
        # The game moves on by the time between the moments its pictures are SEEN. By the clock on the wall, which runs unevenly
        # from here, everything that moves would tremble, also on a fast computer.
        now = when / 1e9; past = max(0.0, min(.25, now - self.then)) if self.then else 0.0; self.dt = min(.05, past)
        head = self.locate(self.head_space, when)
        if head is not None:
            self.head = head
            if not self.body.ready: self.body.recentre(head)
        if g.playing and not self.was_playing: self.body.recentre(self.head); self.panel = None
        self.was_playing = g.playing
        if self.set["view"] != self.shown_view:              # line the new view up with where you look now
            self.shown_view = self.set["view"]; self.body.recentre(self.head, g.face); self.panel = self.aim = None
        # the menu follows the game's own pause
        if g.paused and not self.menu.open:
            self.menu.show(stage=g.can_continue); self.wait_release = True
            self.menu_at = R.translate(*self.head[:3, 3]) @ R.turn_y(heading(self.head)) @ R.translate(0, -.05, -1.25)
        elif not g.paused and self.menu.open: self.menu.hide(); self.wait_release = True
        # a first game, nothing saved: ask how they want to fight, as soon as the fighter is picked
        if g.mode == SELECT and not g.last_save and not self.set["chosen"]: self.newcomer = True
        if self.newcomer and g.playing and not g.demo and not g.paused and not self.choosing:
            self.choosing, self.choice, self.choose_age = True, 1, 0.0
            self.menu_at = R.translate(*self.head[:3, 3]) @ R.turn_y(heading(self.head)) @ R.translate(0, -.05, -1.25)
        g.far_spawns = self.set["spawns"] == SPAWNS[1] and self.set["view"] == FIRST
        g.long_arms = self.set["view"] == FIRST and self.set["big_punch"]
        g.backtrack = self.set["backtracking"]
        self.view.fancy = self.set["lighting"] == "HIGH"
        yaw = heading(self.head) - self.body.yaw             # where you look, in the game's street
        self.held, self.moving = set(), False
        here = ctx.session_state == xr.SessionState.FOCUSED  # not while the headset's own menu is open: the street stands still
        if here: self.controls(yaw, when)
        else:
            for fist in self.fists: fist.pose = None
        first = g.playing and self.set["view"] == FIRST and not g.demo
        ease = min(1.0, self.dt * 14)
        self.guarding += ((1.0 if first and g.stunned else 0.0) - self.guarding) * ease
        self.holding += ((1.0 if first and g.grabbed and not g.stunned else 0.0) - self.holding) * ease
        if first and g.grabbed: self.hold_at = self.take_hold(g.grabbed)
        self.shade += ((.96 if self.moving and self.set["vignette"] and self.set["view"] == FIRST and g.playing else 0) - self.shade) * min(1, self.dt * 9)
        self.blink = max(0.0, self.blink - self.dt * 6)
        want = heading(self.head)                            # the health bars drift along to stay in front of you: the same for both eyes
        if self.panel is None: self.panel = want
        gap = (want - self.panel + math.pi) % (2 * math.pi) - math.pi
        if abs(gap) > .45: self.panel += (abs(gap) - .45) * math.copysign(1 - math.exp(-23 * self.dt), gap)
        if here: self.owed = min(self.owed + past * FPS, 4)
        if self.choosing: self.owed = 0.0                     # the street waits for your answer
        self.then = now
        while here and self.owed >= 1:
            g.step(self.held); self.view.update(self.set["view"] == THEATRE or g.calling); self.menu.watch(g, self.view); self.owed -= 1
            self.cam_was, self.cam_now = self.cam_now, g.cam
            if abs(self.cam_was[0] - self.cam_now[0]) + abs(self.cam_was[1] - self.cam_now[1]) > 40: self.cam_was = self.cam_now
            if g.hits: buzz(ctx, self.acts["buzz_" + "lr"[self.last_fist]], .9, 60)
            if g.hurt:
                for h in "lr": buzz(ctx, self.acts["buzz_" + h], .5, 140)

    def controls(self, yaw, when):
        g, ctx, acts, s = self.g, self.ctx, self.acts, self.set
        if not self.spaces:
            self.spaces = {n: xr.create_action_space(ctx.session, xr.ActionSpaceCreateInfo(action=acts[n]))
                           for n in ("grip_l", "grip_r", "aim_l", "aim_r")}
        active = xr.ActiveActionSet(ctx.default_action_set, xr.NULL_PATH)
        xr.sync_actions(ctx.session, xr.ActionsSyncInfo(count_active_action_sets=1, active_action_sets=ctypes.pointer(active)))
        info = lambda n: xr.ActionStateGetInfo(action=acts[n])
        stick = lambda n: (lambda q: (q.x, q.y))(xr.get_action_state_vector2f(ctx.session, info(n)).current_state)
        button = lambda n: bool(xr.get_action_state_boolean(ctx.session, info(n)).current_state)
        trigger = lambda n: xr.get_action_state_float(ctx.session, info(n)).current_state > .6
        squeeze = lambda n, was: xr.get_action_state_float(ctx.session, info(n)).current_state > (.35 if was else .7)
        hands = []
        for h in "lr":
            grip, aim = self.locate(self.spaces["grip_" + h], when), self.locate(self.spaces["aim_" + h], when)
            if grip is not None and aim is not None: aim[:3, 3] = grip[:3, 3]; grip = aim
            hands.append(grip)
        p = self.pad()                                       # an Xbox controller counts as well
        self.act(yaw, when, pad.louder(stick("move"), p["move"]), pad.louder(stick("turn"), p["turn"]),
                 dict({n: button(n) or p[n] for n in ("jump", "special", "start", "view", "recentre")}, straight=p["straight"]),
                 (trigger("punch_l") or p["punch_l"], trigger("punch_r") or p["punch_r"]), hands,
                 (squeeze("grab_l", self.grips[0]), squeeze("grab_r", self.grips[1])))

    def act(self, yaw, when, move, turn, down, squeeze, hands, grips=(False, False)):
        """Turn the state of both controllers into what happens."""
        g, s, menu = self.g, self.set, self.menu
        hit = [self.pressed("trigger" + h, q) for h, q in zip("lr", squeeze)]
        tap = {n: self.pressed(n, v) for n, v in down.items()}
        self.by_hand = s["input"] == INPUTS[0]
        if not self.by_hand: hands = [None, None]            # playing with a controller: no hands, buttons only
        for i in (0, 1): self.fists[i].pose = hands[i]
        code = menu.code
        entered = [code.stick("move", *move), code.stick("turn", *turn), hit[1] and code.press("rt"), hit[0] and code.press("lt")]
        if any(entered): menu.unlock(g)
        if tap["recentre"]: self.body.recentre(self.head, g.face if g.playing else 1); self.panel = None
        if tap["view"] and g.playing: s["view"] = (s["view"] + 1) % 3; save_settings(s)
        if self.choosing: self.choose(move, turn, tap, any(hit)); return
        if menu.open: self.use_menu(move, turn, tap, any(hit) and not code.near and not any(entered)); return
        if self.wait_release:                                # a button that closed the menu must not also jump
            if any(down.values()) or any(squeeze): return
            self.wait_release = False
        for name, b in (("jump", JUMP), ("special", SPECIAL), ("start", START)):
            if down.get(name): self.held.add(b)
        first = g.playing and s["view"] == FIRST
        # ---- turning
        tx, ty = turn                                        # push right, look right
        if s["invert_turn"]: tx = -tx
        if g.playing and s["view"] != THEATRE:
            spin = self.body.turn if first else self.body.orbit
            if s["smooth_turn"]:
                if abs(tx) > DEAD and abs(tx) > abs(ty) * .6:
                    push = (abs(tx) - DEAD) / (1 - DEAD)
                    spin(math.copysign(push * math.radians(30 * s["turn_speed"]) * self.dt, tx), self.head); self.moving = True
            elif self.pressed("side", abs(tx) > .7 and ty > -.8): spin(math.copysign(TURN, tx), self.head)
            if first and self.pressed("back", ty < -.85 and abs(tx) < .4): self.body.turn(math.pi, self.head)
        # ---- walking, or pointing at a spot to jump to
        mx, my = move
        if first:
            look_side(g, yaw)
            if s["teleport"]: self.point(math.hypot(mx, my), hands[0] if self.by_hand else self.head)
            else:
                steps = walk(mx, my, yaw); self.held |= steps; self.moving |= bool(steps); self.aim = None
        else:
            self.aim = None
            for on, b in ((my > .45, UP), (my < -.45, DOWN), (mx < -.45, LEFT), (mx > .45, RIGHT)):
                if on: self.held.add(b)
            g.want_face = 1 if RIGHT in self.held else -1 if LEFT in self.held else g.face
        # ---- your hands: pointing, picking up, throwing, punching
        now = when / 1e9
        # ---- combat assist: whom you look at
        g.assist = ASSISTS.index(s["assist"]) if first and not g.demo else assist.OFF
        if g.assist:
            back = np.linalg.inv(self.body_room()); ahead = back[:3, :3] @ -self.head[:3, 2]
            if not g.combo and not g.dash: g.locked = assist.looked_at(g, (back @ self.head[:, 3])[:3], ahead / (np.linalg.norm(ahead) or 1), g.locked)
        else: g.locked = None
        if g.combo and g.combo["block"]:                     # do anything but guard and the blow lands
            acted = down["special"] or tap["jump"] or max(abs(move[0]), abs(move[1])) > .6 or first and self.by_hand and any(q and not w for q, w in zip(grips, self.grips)) or self.by_hand and any(hit)
            if acted: g.fail_block()
        elif g.combo and down["special"]: g.end_combo(False)
        if not first and (g.off or any(g.carried)): g.drop_all()       # two hands full is a first person thing
        items = g.items() if first and self.by_hand and not g.demo else []
        self.pointing = [self.pointed(hands[i], items) if hands[i] is not None and g.takes(i) else None for i in (0, 1)]
        g.aimed = self.pointing[1] if self.pointing[1] is not None else self.pointing[0]
        for i in (0, 1):
            self.mute[i] = max(0.0, self.mute[i] - self.dt)
            if hands[i] is not None: self.trail[i] = ([q for q in self.trail[i] if now - q[0] < .3] or self.trail[i][-1:]) + [(now, hands[i][:3, 3].copy())]     # never fewer than two, however slow the frames
            was, self.grips[i] = self.grips[i], bool(grips[i])
            if first and self.by_hand:
                if self.grips[i] and not was: self.wants[i] = True
                if not self.grips[i]: self.wants[i] = False
                if self.wants[i]:                        # still squeezed: tried until your fighter is free to take it
                    aim = self.pointing[i] if self.pointing[i] is not None else g.pickup.slot if g.pickup else None
                    if aim is not None and g.grip(i, aim) or g.loosen(i): buzz(self.ctx, self.acts["buzz_" + "lr"[i]], .5, 40); self.wants[i] = False
                    elif g.gripping(i): self.wants[i] = False
                elif was and not self.grips[i] and g.gripping(i):
                    g.let_go(i, self.throw_way(i)); self.mute[i] = .45           # the swing of a throw isn't a punch
            swung = hands[i] is not None and self.fists[i].seen(now, hands[i], self.head, s["big_punch"] or not first) and g.playing
            if g.combo:                                          # your fists only answer the call, or guard
                c = g.combo
                if c["block"]:                               # a straight punch thrown instead of a guard lets it in, too
                    if self.by_hand and c["block"]["until"] - g.tick < ANSWER - 24 and not assist.guarding(self.head, hands) and self.punches.seen(now, i, self.fists[i].speed if hands[i] is not None else None, "UPPERCUT") == "STRAIGHT": g.fail_block()
                    continue
                if self.by_hand:
                    how = self.punches.seen(now, i, self.fists[i].speed if hands[i] is not None else None, c["call"])
                    if hit[i] and c["call"] == "STRAIGHT": how = "STRAIGHT"          # a trigger will do for a straight one
                else: how = ("STRAIGHT" if i and tap.get("straight") else ("LEFT", "RIGHT")[i]) if hit[i] else None
                if how: self.last_fist = i; g.combo_punch(how)
                continue
            if hit[i] and first and (g.carried[i] or self.pointing[i] is not None):       # the trigger takes, equips or eats
                if g.use(i, self.pointing[i]): buzz(self.ctx, self.acts["buzz_" + "lr"[i]], .6, 50); self.mute[i] = .3
                hit[i] = False
            hit[i] |= swung and not self.mute[i]               # something only gripped lands a blow too
            if hit[i]:
                if g.playing: self.last_fist = i; g.punch(self.held, i if first else None)
                else: g.queue.extend([{START}] * 4 + [set()] * 4)
        if g.combo and not self.by_hand and tap["jump"]: g.combo_punch("UPPERCUT")
        if g.combo and g.combo["block"]:
            if assist.guarding(self.head, hands) if self.by_hand else all(squeeze):
                g.blocked(); self.punches.mute = now + .45
                for i in (0, 1): buzz(self.ctx, self.acts["buzz_" + "lr"[i]], .8, 90)

    def bearing(self):
        """Which way from where you are looking the last blow came: 0 ahead, + right."""
        if not self.g.hit_from or not self.g.player: return None
        dx, dz = self.g.hit_from; v = self.body_room()[:3, :3] @ (dx, 0, dz * R.ZS)
        right, ahead = self.head[:3, 0] * (1, 0, 1), -self.head[:3, 2] * (1, 0, 1)
        return math.atan2(v @ right / (np.linalg.norm(right) or 1), v @ ahead / (np.linalg.norm(ahead) or 1))

    def body_room(self):
        g = self.g; x, up, z = g.player.pos
        return self.body.to_room(x, up, z * R.ZS)

    def pointed(self, hand, items):
        """Which thing in the street this controller points at, if any."""
        g = self.g; o, d = hand[:3, 3], -hand[:3, 2]
        if not items or not g.player or d[1] > -.12: return None
        room, p, best = self.body_room(), g.player, None
        for t in items:
            if math.hypot(t.x - p.x, (t.ground - p.ground) * R.ZS) > 130: continue
            v = (room @ (t.x, 5.0, t.ground * R.ZS, 1))[:3] - o
            away = math.acos(max(-1.0, min(1.0, float(v @ d) / (np.linalg.norm(v) + 1e-6))))
            if away < math.radians(13) and (best is None or away < best[0]): best = away, t.slot
        return best[1] if best else None

    def throw_way(self, i):
        """Which way the hand was moving as it opened, in the game's street. None: it wasn't a throw, so it drops.
        The fastest stretch of the last third of a second counts: by the time the grip reads as open,
        your arm has usually stopped."""
        trail = self.trail[i]
        if len(trail) < 2 or not self.g.player: return None
        best, speed = None, THROWN
        for n, (t0, a) in enumerate(trail):
            later = next(((t1, b) for t1, b in trail[n + 1:] if t1 - t0 >= .04), None)      # long enough that a jitter isn't a fling
            if not later or later[0] - t0 > .25: continue
            v = (later[1] - a) / (later[0] - t0); flat = float(np.linalg.norm(v * (1, 0, 1)))
            if flat > speed: best, speed = v, flat
        if best is None: return None
        turn = self.body_room()[:3, :3] * PX
        way = turn.T @ best
        return float(way[0]), float(way[2])

    def take_hold(self, e):
        """Where your two hands go, in the room, to have hold of someone."""
        g = self.g; p = g.player
        top = min((q[1] for q in e.pieces), default=0) + g.cam[1]
        tall = max(36.0, min(80.0, e.ground - top - e.height))
        dx, dz = e.x - p.x, (e.ground - p.ground) * R.ZS; n = math.hypot(dx, dz) or 1; dx, dz = dx / n, dz / n
        shake = math.sin(g.tick * 1.9) * 1.2 if g.knee else 0.0
        room = self.body_room(); turn = room[:3, :3] * PX
        ahead = turn @ np.array((dx, -.1, dz)); ahead /= np.linalg.norm(ahead)
        back = -ahead; side = np.cross((0, 1.0, 0), back); side /= np.linalg.norm(side)
        out = []
        mid = (min(q[0] for q in e.pieces) + max(q[0] + q[2] * 8 for q in e.pieces)) / 2 + g.cam[0] if e.pieces else e.x
        eye = self.head[:3, 3]; far = max(0.0, 20 - n)                # right on top of them: still hold them out where you can see
        for s in (-1, 1):
            at = (mid + dx * far - dz * 9 * s, e.height + tall * .74 + shake, e.ground * R.ZS + dz * far + dx * 9 * s, 1)
            m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = side, np.cross(back, side), back; m[:3, 3] = eye + ((room @ at)[:3] - eye) * .68    # on the line from your eyes to their shoulders
            out.append(m @ R.turn_z(s * .45))
        return out

    def choose(self, move, turn, tap, trigger):
        """The question before a first game: left and right, then A or a trigger."""
        self.choose_age += self.dt
        x = max(move[0], turn[0], key=abs)
        if self.pressed("pick_x", abs(x) > .6): self.choice = max(0, min(2, self.choice + (1 if x > 0 else -1)))
        if (tap["jump"] or trigger) and self.choose_age > .6:       # not the press that picked your fighter
            self.set["assist"], self.set["chosen"] = ASSISTS[self.choice], True; save_settings(self.set)
            self.choosing = self.newcomer = False; self.wait_release = True

    def use_menu(self, move, turn, tap, trigger):
        m = self.menu
        x, y = max((move, turn), key=lambda q: abs(q[0]) + abs(q[1]))
        if self.pressed("menu_y", abs(y) > .6): m.move(-1 if y > 0 else 1)
        leave = None
        if self.pressed("menu_x", abs(x) > .6 and abs(y) < .5): m.change(1 if x > 0 else -1)
        if tap["jump"] or trigger: leave = m.change(1, pressed=True)
        elif tap["special"]: leave = m.back()
        if tap["start"]: leave = "resume"
        if leave:
            def quit_now(): self.leaving = True
            act_on(leave, self.g, quit_now, self.menu); self.wait_release = True

    def point(self, push, hand):
        """Teleport: hold the left stick to aim with the left hand, let go to jump there."""
        g, lv = self.g, self.view.level
        if push > .6 and hand is not None and g.player and lv:
            px, up, pz = g.player.pos; pz *= R.ZS
            inv = np.linalg.inv(self.body.to_room(px, up, pz))
            p = (inv @ hand[:, 3])[:3]; v = -(inv @ hand[:, 2])[:3]; v = v / np.linalg.norm(v) * 330.0
            path = [p.copy()]
            for _ in range(60):                              # throw a ball and see where it lands
                p = p + v * .03; v = v + np.array((0, -560.0, 0)) * .03; path.append(p.copy())
                if p[1] <= 1: break
            x = max(g.cam[0] + 16, min(g.cam[0] + g.width - 24, p[0]))
            low, high = lv["reach"]
            self.aim = (path, x, max(low, min(high, p[2] / R.ZS)))
        elif push < .35 and self.aim:
            _, x, y = self.aim; self.aim = None
            if g.teleport(x, y): self.blink = 1.0

    # ------------ drawing, once per eye
    def draw(self, eye):
        g, view, s = self.g, self.view, self.set
        cam = pose_matrix(eye.pose); f, n = eye.fov, .05
        lens = R.frustum(n * math.tan(f.angle_left), n * math.tan(f.angle_right),
                         n * math.tan(f.angle_down), n * math.tan(f.angle_up), n, 130)
        see = lens @ rigid_inverse(cam)
        if not g.playing or not g.player:
            room = self.body.ahead() @ R.scale(1 / PX); view.clear((4, 5, 16)); view.lobby(see @ room, (np.linalg.inv(room) @ cam[:, 3])[:3])
            return
        t = min(1.0, self.owed)
        if s["view"] == THEATRE: self.draw_theatre(see, cam, t)
        else: self.draw_world(see, cam, t)
        first = s["view"] == FIRST and not g.demo
        body = see @ R.translate(*self.head[:3, 3]) @ R.turn_y(heading(self.head)) @ R.scale(1 / PX)
        if first: self.feel.legs(body)
        if not (g.playing and g.demo):
            if first and self.holding > .5: glClear(GL_DEPTH_BUFFER_BIT)      # your grip is never lost inside their picture
            for i in (0, 1): self.draw_hand(see, i)
        if first:
            if g.assist and g.playing and not g.paused and not self.menu.open:
                room = self.body_room()
                assist.draw(self.view, g, see @ room, (np.linalg.inv(room) @ self.head[:, 3])[:3], min(1.0, self.owed))
                if g.combo or g.tick - g.failed < 75: assist.draw_calls(self.view, g, see @ R.translate(*self.head[:3, 3]) @ R.turn_y(heading(self.head)) @ R.translate(0, -.08, -1.1) @ R.scale(.0023))
            if g.stunned: self.feel.hurt(lens, self.bearing())
            self.draw_note(see)
        if s["map"] == "WRIST" and self.fists[0].pose is not None:       # worn like a watch, top of the left arm
            watch = see @ self.fists[0].pose @ R.scale(HAND / PX) @ R.translate(0, 1.75, 6.9) @ R.turn_x(-math.pi / 2)
            strap = []; R.box(strap, -2.0, 2.0, -1.4, 1.4, -.30, -.05, (.05, .05, .07)); R.box(strap, -1.65, 1.65, -.9, .9, -3.4, -.3, (.10, .10, .13))
            view.draw_flat(watch, strap); view.radar(watch, 3.3, self.map_yaw(), on_top=False)
            if first and g.cooldown: assist.waiting(view, g, watch @ R.translate(0, -4.9, 0), 1.3)
        if self.shade > .02: view.vignette(lens, self.shade)
        if self.blink > .02: view.vignette(lens, min(1.0, self.blink), True)
        if self.menu.open: view.menu(see @ self.menu_at @ R.scale(1.25 / 310), self.menu)
        elif self.choosing: view.draw_flat(see @ self.menu_at @ R.scale(1.5 / 464), guide.chooser(self.choice), True, True)

    def draw_world(self, see, cam, t):
        g, view = self.g, self.view; view.clear()
        first = self.set["view"] == FIRST and not g.demo; p = g.player
        x, up, z = (a + (b - a) * t for a, b in zip(p.prev, p.pos)); z *= R.ZS
        if first: room = self.body.to_room(x, 0 if g.dropping else up, z)
        else: far = self.set["zoom"] / 80; room = (self.body.ahead() @ R.translate(0, -1.3 * far, -3.3 * far) @ R.scale(1 / PX) @ R.translate(-g.side_x(t), -R.EYE, -z))
        eye_at = (np.linalg.inv(room) @ cam[:, 3])[:3]
        view.scene(see @ room, eye_at, t, not first)
        if g.stunned and not first: self.feel.hurt_over(see @ room, eye_at, (x, up + 82, z))
        if self.set["pickups"] or g.aimed is not None: view.pickup(see @ room)
        if self.aim and first: self.draw_aim(see @ room)
        panel = see @ R.translate(*self.head[:3, 3]) @ R.turn_y(self.panel) @ R.translate(-.52, .74, -2.0) @ R.scale(1.7 / g.width)
        if g.away: return view.cutaway(see @ R.translate(*self.head[:3, 3]) @ R.turn_y(self.panel) @ R.translate(0, .02, -2.2) @ R.scale(1.85))      # the police car, on a big screen of its own
        view.hud(panel)
        up = self.set["map"] == "HEALTH BAR" or self.set["map"] == "WRIST" and not self.by_hand
        if self.set["pickups"]: view.item(panel @ R.translate(106 if up else 36, -74, 0), 20)
        if up: view.radar(panel @ R.translate(48, -84, 0), 34, self.map_yaw())
        if up and first and g.cooldown: assist.waiting(view, g, panel @ R.translate(48, -140, 0), 14)

    def draw_hand(self, see, i):
        """Where you hold it; or up in front of your face while hit, or on whoever you have hold of."""
        pose, reach = self.fists[i].pose, None
        if self.guarding > .02:
            up = self.head @ guard(i)
            pose = blend(pose, up, self.guarding) if pose is not None else up if self.guarding > .3 else None
        if self.holding > .02 and self.hold_at[i] is not None:
            on = self.hold_at[i]
            pose = blend(pose, on, self.holding) if pose is not None else on if self.holding > .3 else None
            if self.holding > .5: reach = 30
        if pose is not None: self.view.hand(i, see @ pose @ R.scale(HAND / PX), reach)

    def draw_note(self, see):
        """A card saying what the triggers and grips would do just now: over the thing you point at, or
        before you for what you hold."""
        g = self.g
        if g.paused or self.menu.open or g.combo: return
        eye = self.head[:3, 3]
        held = [(i, g.carried[i]) for i in (0, 1) if g.carried[i]]
        if held:
            what = lambda k: "EQUIP" if k in CAN_EQUIP else "EAT" if k in (0x47, 0x4B) else "TAKE"
            for i, item in held:
                at = see @ R.translate(*eye) @ R.turn_y(heading(self.head)) @ R.translate((i * 2 - 1) * (.2 if len(held) > 1 else 0), -.36, -1.1) @ R.turn_x(-.3) @ R.scale(.003)
                self.view.draw_flat(at, guide.card(item["look"], [("RT" if i else "LT", what(item["kind"]))]), True, True)
        room = self.body_room()
        for slot in {q for q in self.pointing if q is not None}:
            t = next((t for t in g.things if t.slot == slot), None)
            if not t or held: continue
            at = (room @ (t.x, 20, t.ground * R.ZS, 1))[:3]; d = eye - at
            far, flat = float(np.linalg.norm(d)), math.hypot(d[0], d[2])
            hands = [("RT" if i else "LT", "TAKE") for i in (0, 1) if self.pointing[i] == slot]
            if len(hands) == 2: hands = [("LT/RT", "TAKE")]
            m = see @ R.translate(*at) @ R.turn_y(math.atan2(d[0], d[2])) @ R.turn_x(-math.atan2(d[1], flat)) @ R.scale(.003 * max(1.0, far * .8))
            self.view.draw_flat(m, guide.card(g.looks(t), hands + [("GRIP", "HOLD")]), True, True)

    def map_yaw(self):
        """Up on the map: where you look in first person, up the screen in the other views."""
        return heading(self.head) - self.body.yaw if self.set["view"] == FIRST and not self.g.demo else math.pi / 2

    def draw_aim(self, mvp):
        path, x, y = self.aim; rows, z = [], y * R.ZS
        for a, b in zip(path[::2], path[1::2]):
            rows += [(a[0] - .6, a[1], a[2], .3, 1, 1, .9), (a[0] + .6, a[1], a[2], .3, 1, 1, .9), (b[0] + .6, b[1], b[2], .3, 1, 1, .9), (b[0] - .6, b[1], b[2], .3, 1, 1, .9)]
        for k in range(24):
            p, q = k * math.pi / 12, (k + 1) * math.pi / 12
            at = lambda r, u, a: (x + math.cos(u) * r, 1.0, z + math.sin(u) * r, 1, .42, 1, a)
            rows += [at(15, p, .95), at(15, q, .95), at(11, q, .95), at(11, p, .95), at(11, p, .35), at(11, q, .35), at(0, q, .1), at(0, p, .1)]
        self.view.draw_flat(mvp, rows, True)

    def draw_theatre(self, see, cam, t):
        """The original game on a big screen, and a living model of the street on a table below."""
        g, view, how = self.g, self.view, self.set["passthrough"]
        if how == "COLOUR KEY": view.clear(KEY)
        elif self.sees_room(): view.clear((0, 0, 0), 0)
        ahead = self.body.ahead()
        if how != "COLOUR KEY" and not self.sees_room():     # out on the roof, with the city at night all round
            room = ahead @ R.scale(1 / PX); view.clear((4, 5, 16)); view.lobby(see @ room, (np.linalg.inv(room) @ cam[:, 3])[:3], False)
            rows = []
            for box, col in ((( -.42, .42, -.655, -.625, -.98, -.60), (.13, .10, .09)), *(((a - .025, a + .025, -1.58, -.655, b - .025, b + .025), (.07, .07, .09)) for a in (-.36, .36) for b in (-.93, -.65))): R.box(rows, *box, col)
            view.draw_flat(see @ ahead, rows)
        screen = see @ ahead @ R.translate(0, .52, -2.7) @ R.scale(1.75)
        b = .5 * 1.36 + .02
        view.draw_flat(screen, [(-b, .52, -.01, .01, .01, .02, 1), (b, .52, -.01, .01, .01, .02, 1), (b, -.52, -.01, .01, .01, .02, 1), (-b, -.52, -.01, .01, .01, .02, 1)])
        view.screen(screen)
        cx, cy = (a + (b - a) * t for a, b in zip(self.cam_was, self.cam_now))
        lv = view.level; mid = cx + g.width / 2
        front = max(min(R.line_at(lv["front"], mid) - 4, cy + 232), cy + 231) * R.ZS      # as far as you can walk, or you would be cut off with the edge
        back = min(R.line_at(lv["wall"], q) for q in (cx, mid, cx + g.width)) * R.ZS - 46
        tall = 126.0
        if "street" in lv:               # as the other views have it: the kerb, its hedges, lamp posts and parked cars
            front, tall = lv["street"]["kerb"] + 100, 220.0
        lo, hi = (cx, -8.0, back), (cx + g.width, tall, front)
        room = ahead @ R.translate(0, -.60, -.66) @ R.scale(1 / TABLE) @ R.translate(-mid, 0, -front)
        table_eye = (np.linalg.inv(room) @ cam[:, 3])[:3]
        view.tabletop(see @ room, table_eye, t, lo, hi)
        if g.stunned and g.player: x, up, z = g.player.pos; self.feel.hurt_over(see @ room, table_eye, (x, up + 82, z * R.ZS))
        if self.set["pickups"]: view.pickup(see @ room); view.item(screen @ R.translate(-b - .13, .40, 0) @ R.scale(.01), 11)
