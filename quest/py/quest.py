"""Streets of Rage VR on the headset itself (Quest 2, 3, 3S, Pro): starts the game inside the Android app.

The game, the drawing and the controls are the same files as on the PC. This file covers what is different here:
OpenGL ES (gles.py), both eyes drawn in one go, Android's sound and files, and asking for the game file."""
import ctypes as C, math, os, sys, time, types

HERE = os.path.dirname(os.path.abspath(__file__))
import gles, glfw
ANDROID = gles.ANDROID
if ANDROID: sys.modules["OpenGL"] = types.ModuleType("OpenGL")
import OpenGL
sys.modules["OpenGL.GL"] = OpenGL.GL = gles

HOME = os.environ.get("SOR_HOME", HERE)                       # the folder players can reach: game file, saves, log
native = None


def say(*what):
    line = " ".join(str(w) for w in what); print(line, flush=True)


# ---------------- graphics: one pass for both eyes
import re
MULTI = """#version 300 es
#extension GL_OVR_multiview2 : require
layout(num_views = 2) in;
layout(std140) uniform Both { highp mat4 u_both[2]; };       // from the point between the eyes to each eye's own picture
"""
_es = gles.es
def es(src):
    """Every vertex ends up where the point between the eyes would see it; each eye's own matrix takes it from there."""
    src = _es(src)
    if "gl_Position" in src:
        src = src.replace("#version 300 es\n", MULTI, 1); src = re.sub(r"gl_Position = ([^;]+);", r"gl_Position = u_both[gl_ViewID_OVR] * (\1);", src)
    return src
gles.es = es
# one picture element needs fewer samples of the art here: every edge is already smoothed four times by the headset's graphics chip
gles.CHANGES += [("2., 5.)), ny", "2., 3.)), ny"), ("2., 5.));", "2., 3.));")]

PX, FX = C.c_void_p, C.c_uint
def extra(name, *args):
    p = gles._egl.eglGetProcAddress(name.encode()); return C.CFUNCTYPE(None, *args)(p) if p else None

import numpy as np
import game as G, menu, render as R
from OpenGL.GL import *

class Mesh:
    """The same as render.Mesh, with its layout remembered by the graphics chip instead of told again at every drawing."""
    def __init__(self, sizes):
        self.sizes, self.stride, self.n = sizes, sum(sizes) * 4, 0; self.vao, self.buf, self.room = glGenVertexArrays(1), glGenBuffers(1), 0
        glBindVertexArray(self.vao); glBindBuffer(GL_ARRAY_BUFFER, self.buf); at = 0
        for i, s in enumerate(sizes): glEnableVertexAttribArray(i); glVertexAttribPointer(i, s, GL_FLOAT, False, self.stride, at); at += s * 4
        gles.corners(1); glBindVertexArray(0)
    def set(self, data):
        data = np.ascontiguousarray(np.asarray(data, np.float32).reshape(-1, self.stride // 4)); self.n = len(data)
        if self.n:
            glBindBuffer(GL_ARRAY_BUFFER, self.buf); glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_DYNAMIC_DRAW)
            if self.n // 4 > gles._corners[1]: glBindVertexArray(self.vao); gles.corners(self.n // 4); glBindVertexArray(0)
    def draw(self, n=None):
        if not self.n: return
        glBindVertexArray(self.vao); glDrawElements(GL_TRIANGLES, (self.n if n is None else n) // 4 * 6, GL_UNSIGNED_INT, None); glBindVertexArray(0)
R.Mesh = Mesh


class Eyes:
    """The two matrices per frame that turn the middle view into the left and right eye's."""
    def __init__(self): self.bufs = [glGenBuffers(1), glGenBuffers(1)]; self.bind = gles._gl.glBindBufferBase; self.bind.argtypes, self.bind.restype = [FX] * 3, None
    def set(self, which, two):
        glBindBuffer(0x8A11, self.bufs[which]); glBufferData(0x8A11, 128, np.array([m.T for m in two], np.float32), GL_STREAM_DRAW)
    def use(self, which): self.bind(0x8A11, 0, self.bufs[which])


class Canvas:
    """The picture is drawn straight into the headset's own; nothing to copy."""
    def __init__(self, samples=4): pass
    def begin(self, w, h): pass
    def end(self, target=0): pass
R.Canvas = Canvas


# ---------------- sound
class Sound:
    def __init__(self): self.channel = native
    def push(self, data):
        if native: native.sor_sound(data, len(data))
    def close(self): pass
G.Sound = Sound

def places():
    """Saves, settings and the log go where the player can reach them."""
    G.SAVE, menu.FILE = os.path.join(HOME, "continue.sav"), os.path.join(HOME, "settings.json")
    if native: G.CORE = os.path.join(os.environ["SOR_LIBS"], "libretro.so")
    # what suits a headset's chip; the player can change it in the pause menu
    if native: menu.DEFAULTS["lighting"] = "LOW"


# ---------------- the headset
import xr, vr
from xr.utils import gl as xgl
KEEP = []                                                    # what the runtime holds on to by address

def pointer(it): KEEP.append(it); return C.cast(C.pointer(it), C.c_void_p)


class Graphics:
    """What the library's OpenGLGraphics does, for OpenGL ES on Android (and, for tests, on a PC)."""
    def __init__(self, instance, system, window):
        self.window, self.swapchain_framebuffer = window, 0; w = window.w; window.make_current()
        if ANDROID:
            xr.get_instance_proc_addr(instance, "xrGetOpenGLESGraphicsRequirementsKHR")
            need = xr.GraphicsRequirementsOpenGLESKHR(); ask = C.cast(xr.get_instance_proc_addr(instance, "xrGetOpenGLESGraphicsRequirementsKHR"), xr.PFN_xrGetOpenGLESGraphicsRequirementsKHR)
            xr.check_result(xr.Result(ask(instance, system, C.byref(need)))); self.binding = xr.GraphicsBindingOpenGLESAndroidKHR(display=w.show.value, config=w.config.value, context=w.ctx.value); self.swapchain_image_type = xr.SwapchainImageOpenGLESKHR
        else:
            need = xr.GraphicsRequirementsOpenGLKHR(); ask = C.cast(xr.get_instance_proc_addr(instance, "xrGetOpenGLGraphicsRequirementsKHR"), xr.PFN_xrGetOpenGLGraphicsRequirementsKHR)
            xr.check_result(xr.Result(ask(instance, system, C.byref(need))))
            self.binding = xr.GraphicsBindingEGLMNDX(get_proc_address=C.cast(gles._egl.eglGetProcAddress, xr.PFN_xrEglGetProcAddressMNDX), **{k: C.cast(v, dict(xr.GraphicsBindingEGLMNDX._fields_)[k]) for k, v in (('display', w.show), ('config', w.config), ('context', w.ctx))}); self.swapchain_image_type = xr.SwapchainImageOpenGLKHR
        self.pointer = pointer(self.binding)
    def make_current(self): self.window.make_current()
    def destroy(self): self.window.make_current(); self.window.destroy()


class Window:
    def __init__(self): self.w = glfw.create_window(1, 1, "", None, None); self.egl = None
    def make_current(self): glfw.make_context_current(self.w)
    def done_current(self): pass
    def destroy(self): glfw.destroy_window(self.w)


class Middle: pass                                           # an "eye" between the eyes

FOV, STATE, RATE, PERF, ROOM = "XR_FB_foveation", "XR_FB_swapchain_update_state", "XR_FB_display_refresh_rate", "XR_EXT_performance_settings", "XR_FB_passthrough"
WANTED = (FOV, STATE, "XR_FB_foveation_configuration", RATE, PERF, ROOM)
SCALE = float(os.environ.get("SOR_SCALE", 1))                                                  # size of the picture, against what the headset recommends


class Pace:
    """Keeps an eye on the speed: writes it in the log, and draws a smaller picture when the headset can't keep up."""
    SPAN = 360                                               # pictures between two looks
    def __init__(self, ctx): self.ctx, self.n, self.missed, self.work, self.most, self.last, self.before, self.looks = ctx, 0, 0, 0.0, 0.0, None, None, 0
    def begin(self, state):
        t, step = state.predicted_display_time, max(1, state.predicted_display_period)
        if self.last: self.missed += min(20, max(0, round((t - self.last) / step) - 1))
        self.last, self.now = t, time.perf_counter()
    def end(self, counts):
        if not counts: self.n = self.missed = 0; self.work = self.most = 0.0; return
        w = time.perf_counter() - self.now; self.work += w; self.most = max(self.most, w); self.n += 1
        if self.n < self.SPAN: return
        late = self.missed / (self.n + self.missed); mean = self.work / self.n * 1e3; self.looks += 1
        if self.looks < 12 or self.looks % 10 == 0: say(f"Speed: {late:.0%} of pictures late, processor {mean:.1f} ms on average, {self.most * 1e3:.0f} at most, picture size {self.ctx.part:.0%}")
        if self.before is not None and late > .10 and late > self.before[0] * .8: self.ctx.part = self.before[1]; self.before = (9, self.ctx.part)      # smaller didn't help, so it isn't the size
        elif self.before != (9, self.ctx.part) and late > .10 and mean < 11 and self.ctx.part > .72: self.before = (late, self.ctx.part); self.ctx.part = round(self.ctx.part - .1, 2)
        elif self.before != (9, self.ctx.part): self.before = None
        self.n = self.missed = 0; self.work = self.most = 0.0


class Headset(vr.Headset):
    """vr.py's connection, with one double picture for both eyes instead of two pictures."""
    names, attached, enough, room, part = set(), False, False, None, 1.0
    def __enter__(self):
        try: self.open(); self.details(); return self
        except BaseException: self.__exit__(None, None, None); raise

    def open(self):
        self.space = self.default_action_set = None
        self.instance = xr.create_instance(create_info=self._instance_create_info)
        self.system_id = xr.get_system(instance=self.instance, get_info=xr.SystemGetInfo(form_factor=self.form_factor))
        self.graphics = Graphics(self.instance, self.system_id, self.context_provider)
        self.session = xr.create_session(instance=self.instance, create_info=xr.SessionCreateInfo(system_id=self.system_id, next=self.graphics.pointer))
        self.space = xr.create_reference_space(session=self.session, create_info=self._reference_space_create_info)
        self.default_action_set = xr.create_action_set(instance=self.instance, create_info=xr.ActionSetCreateInfo(action_set_name="default_action_set", localized_action_set_name="Default Action Set", priority=0))
        self.action_sets = [self.default_action_set]
        formats = [int(f) for f in xr.enumerate_swapchain_formats(self.session)]
        form = next((f for f in (GL_SRGB8_ALPHA8, GL_RGBA8) if f in formats), formats[0])
        vr.FORMAT[0] = GL_SRGB8_ALPHA8 if form == GL_SRGB8_ALPHA8 and gles.WRITE_CONTROL else 0      # 0: render.py turns its colours into light itself
        eye = xr.enumerate_view_configuration_views(instance=self.instance, system_id=self.system_id, view_configuration_type=self.view_configuration_type)[0]
        w, h = (max(64, int(n * SCALE) // 16 * 16) for n in (eye.recommended_image_rect_width, eye.recommended_image_rect_height))
        soft = {FOV, STATE} <= self.names; more = xr.SwapchainCreateInfoFoveationFB(flags=xr.SwapchainCreateFoveationFlagsFB.SCALED_BIN_BIT) if soft else None
        info = xr.SwapchainCreateInfo(array_size=2, format=form, width=w, height=h, mip_count=1, face_count=1, sample_count=1,
                                      usage_flags=xr.SwapchainUsageFlags.SAMPLED_BIT | xr.SwapchainUsageFlags.COLOR_ATTACHMENT_BIT, next=pointer(more) if more else None)
        chain = xgl.context_object.SwapchainStruct(xr.create_swapchain(session=self.session, create_info=info), w, h); self.swapchains = [chain]
        images = xr.enumerate_swapchain_images(swapchain=chain.handle, element_type=self.graphics.swapchain_image_type); self.swapchain_image_buffers = [images]
        self.targets = self.framebuffers([i.image for i in images], w, h)
        self.eyes = Eyes(); self.tune(chain, soft)
        say("Picture:", w, "x", h, "format", hex(form), "| images", len(images), "| edges smoothed", self.smooth, "| foveation", soft, "|", glGetString(GL_RENDERER).decode(), glGetString(GL_VERSION).decode())
        return self

    def framebuffers(self, colours, w, h):
        layers = extra("glFramebufferTextureMultiviewOVR", FX, FX, FX, C.c_int, C.c_int, C.c_int); many = extra("glFramebufferTextureMultisampleMultiviewOVR", FX, FX, FX, C.c_int, C.c_int, C.c_int, C.c_int)
        self.smooth = "GL_OVR_multiview_multisampled_render_to_texture" in gles.extensions() and many is not None
        if not layers: raise SystemExit("This headset's graphics driver is missing something the game needs (multiview).")
        store = gles._gl.glTexStorage3D; store.argtypes, store.restype = [FX, C.c_int, FX, C.c_int, C.c_int, C.c_int], None
        depth = glGenTextures(1); glBindTexture(GL_TEXTURE_2D_ARRAY, depth); store(GL_TEXTURE_2D_ARRAY, 1, GL_DEPTH_COMPONENT24, w, h, 2); glBindTexture(GL_TEXTURE_2D_ARRAY, 0); out = []
        for c in colours:
            f = glGenFramebuffers(1); glBindFramebuffer(GL_FRAMEBUFFER, f)
            for at, tex in ((GL_COLOR_ATTACHMENT0, c), (GL_DEPTH_ATTACHMENT, depth)):
                if self.smooth: many(GL_FRAMEBUFFER, at, tex, 0, 4, 0, 2)
                else: layers(GL_FRAMEBUFFER, at, tex, 0, 0, 2)
            state = glCheckFramebufferStatus(GL_FRAMEBUFFER)
            if state != GL_FRAMEBUFFER_COMPLETE: raise SystemExit(f"The headset's graphics driver refused the picture ({state:x}).")
            out.append(f)
        return out

    def tune(self, chain, soft):
        """Things that make the picture smoother. None of them is needed to play."""
        def attempt(what, f):
            try: f()
            except Exception as e: say("Not available:", what, type(e).__name__, e)
        if soft:
            def fovea():
                level = xr.FoveationLevelProfileCreateInfoFB(level=xr.FoveationLevelFB.HIGH, vertical_offset=0, dynamic=xr.FoveationDynamicFB.LEVEL_ENABLED)
                profile = xr.create_foveation_profile_fb(self.session, xr.FoveationProfileCreateInfoFB(next=pointer(level))); KEEP.append(profile)
                state = xr.SwapchainStateFoveationFB(profile=profile); set_state = C.cast(xr.get_instance_proc_addr(self.instance, "xrUpdateSwapchainFB"), xr.PFN_xrUpdateSwapchainFB)
                xr.check_result(xr.Result(set_state(chain.handle, C.cast(C.byref(state), C.POINTER(xr.SwapchainStateBaseHeaderFB)))))
            attempt("foveation", fovea)
        if ROOM in self.names:
            def see_through():
                eyes = xr.create_passthrough_fb(self.session, xr.PassthroughCreateInfoFB(flags=xr.PassthroughFlagsFB.IS_RUNNING_AT_CREATION_BIT))
                layer = xr.create_passthrough_layer_fb(self.session, xr.PassthroughLayerCreateInfoFB(passthrough=eyes, flags=xr.PassthroughFlagsFB.IS_RUNNING_AT_CREATION_BIT, purpose=xr.PassthroughLayerPurposeFB.RECONSTRUCTION))
                KEEP.extend((eyes, layer)); self.room = xr.CompositionLayerPassthroughFB(flags=xr.CompositionLayerFlags.BLEND_TEXTURE_SOURCE_ALPHA_BIT, layer_handle=layer)
            attempt("the room around you", see_through)

    def running(self):
        """Once the headset has started showing us."""
        if self.names >= {PERF}:
            f = C.cast(xr.get_instance_proc_addr(self.instance, "xrPerfSettingsSetPerformanceLevelEXT"), C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_int, C.c_int)); s = C.cast(self.session, C.c_void_p)
            for what in (1, 2): say("Speed setting", what, f(s, what, 75 if what == 1 else 50))
        if RATE in self.names:
            f = C.cast(xr.get_instance_proc_addr(self.instance, "xrRequestDisplayRefreshRateFB"), C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_float)); say("72 pictures a second:", f(C.cast(self.session, C.c_void_p), 72.0))

    def frame_loop(self):
        """Also used for the messages before the game starts, so the buttons are only handed over once."""
        told, pace = False, Pace(self)
        if not self.attached:
            xr.attach_session_action_sets(session=self.session, attach_info=xr.SessionActionSetsAttachInfo(count_action_sets=1, action_sets=(xr.ActionSet * 1)(*self.action_sets))); self.attached = True
        while True:
            self.exit_render_loop = False; self.poll_xr_events()
            if self.exit_render_loop: break
            if not self.session_is_running: time.sleep(.1); continue
            if not told: told = True; self.running()
            state = xr.wait_frame(self.session); xr.begin_frame(self.session); self.render_layers = []
            pace.begin(state)
            yield state
            pace.end(self.session_state == xr.SessionState.FOCUSED and self.render_layers)
            blend, layers = self.environment_blend_mode, self.render_layers
            if self.room is not None and blend == xr.EnvironmentBlendMode.ALPHA_BLEND: blend = xr.EnvironmentBlendMode.OPAQUE; layers = [C.byref(self.room)] + layers      # the Quest's own way of showing the room
            xr.end_frame(self.session, frame_end_info=xr.FrameEndInfo(display_time=state.predicted_display_time, environment_blend_mode=blend, layers=layers))
            if self.enough: self.enough = False; return

    def view_loop(self, frame):
        """Hands out one eye, in the middle; the graphics chip makes two of it."""
        if not frame.should_render: return
        state, views = xr.locate_views(session=self.session, view_locate_info=xr.ViewLocateInfo(view_configuration_type=self.view_configuration_type, display_time=frame.predicted_display_time, space=self.space))
        ok = xr.VIEW_STATE_POSITION_VALID_BIT | xr.VIEW_STATE_ORIENTATION_VALID_BIT
        if state.view_state_flags & ok != ok: return
        chain = self.swapchains[0]; at = xr.acquire_swapchain_image(swapchain=chain.handle, acquire_info=xr.SwapchainImageAcquireInfo())
        xr.wait_swapchain_image(swapchain=chain.handle, wait_info=xr.SwapchainImageWaitInfo(timeout=xr.INFINITE_DURATION))
        cams = [vr.pose_matrix(v.pose) for v in views]; lens = [self.lens(v.fov) for v in views]
        mid = Middle(); mid.pose, mid.fov = Middle(), views[0].fov; p, q = views[0].pose, views[1].pose
        mid.pose.orientation = p.orientation; mid.pose.position = Middle()
        for a in "xyz": setattr(mid.pose.position, a, (getattr(p.position, a) + getattr(q.position, a)) / 2)
        back = vr.pose_matrix(mid.pose) @ np.linalg.inv(lens[0])
        self.eyes.set(0, [l @ vr.rigid_inverse(c) @ back for l, c in zip(lens, cams)]); self.eyes.set(1, [l @ np.linalg.inv(lens[0]) for l in lens]); self.eyes.use(0)
        self.graphics.swapchain_framebuffer = self.targets[at]; glBindFramebuffer(GL_FRAMEBUFFER, self.targets[at]); w, h = (int(n * self.part) // 8 * 8 for n in (chain.width, chain.height)); glViewport(0, 0, w, h)
        yield mid
        glInvalidateFramebuffer(GL_FRAMEBUFFER, (GL_DEPTH_ATTACHMENT,)); glBindFramebuffer(GL_FRAMEBUFFER, 0); glFlush()
        xr.release_swapchain_image(swapchain=chain.handle, release_info=xr.SwapchainImageReleaseInfo())
        layer = xr.CompositionLayerProjection(space=self.space); out = tuple(xr.CompositionLayerProjectionView() for _ in views)
        for n, (o, v) in enumerate(zip(out, views)):
            o.pose, o.fov = v.pose, v.fov; o.sub_image.swapchain = chain.handle; o.sub_image.image_array_index = n
            o.sub_image.image_rect.offset[:] = [0, 0]; o.sub_image.image_rect.extent[:] = [w, h]
        layer.views = out; self.render_layers.append(C.byref(layer))

    @staticmethod
    def lens(f, n=.05): return R.frustum(n * math.tan(f.angle_left), n * math.tan(f.angle_right), n * math.tan(f.angle_down), n * math.tan(f.angle_up), n, 130)


vr.glFlush = lambda: None                                    # vr.py sends each picture off as soon as it is drawn; here that would save the depth to memory first, for nothing (view_loop does it, after saying that it may go)

NOW = [None]                                                 # the connection in use
_vignette = R.Renderer.vignette
def vignette(self, lens, *a, **k):
    """It sits on your face, not in the world: no distance between the eyes."""
    NOW[0].eyes.use(1); _vignette(self, lens, *a, **k); NOW[0].eyes.use(0)
R.Renderer.vignette = vignette
_on_face = R.Renderer.on_face
def on_face(self, lens, *a, **k):                            # the red of being hit: on your face too
    NOW[0].eyes.use(1); _on_face(self, lens, *a, **k); NOW[0].eyes.use(0)
R.Renderer.on_face = on_face

_blends = xr.enumerate_environment_blend_modes
def blends(*a, **k): return list(_blends(*a, **k)) + ([xr.EnvironmentBlendMode.ALPHA_BLEND] if NOW[0].room is not None else [])
xr.enumerate_environment_blend_modes = blends

_actions = vr.make_actions
def make_actions(ctx, names):
    if getattr(ctx, "acts", None) is None: ctx.acts = _actions(ctx, names)
    return ctx.acts
vr.make_actions = make_actions


# ---------------- before the game: messages in the dark, and the game file
class Board:
    """A few lines of text, floating in front of you."""
    def __init__(self, ctx):
        self.ctx, self.flat, self.mesh, self.said, self.at = ctx, R.program(R.FLAT_V, R.FLAT_F, ("a_pos", "a_col")), Mesh((3, 4)), None, None
        self.u = {n: glGetUniformLocation(self.flat, n) for n in ("u_mvp", "u_linear", "u_tint", "u_lo", "u_hi")}
    def show(self, frame, lines):
        import font
        for eye in self.ctx.view_loop(frame):
            cam = vr.pose_matrix(eye.pose)
            if self.at is None: self.at = R.translate(*cam[:3, 3]) @ R.turn_y(vr.heading(cam)) @ R.translate(0, 0, -1.6) @ R.scale(1.5 / 310)
            if self.said != lines:
                self.said, rows = lines, []; y = -len(lines) * 7
                for k, line in enumerate(lines):
                    c = (1, .42, 1) if k == 0 else (1, 1, 1); x = -len(line) * 4
                    for x0, y0, x1, y1 in font.strokes(x, y + k * 14, line.upper()): rows += [(x0, -y0, 0, *c, 1), (x1, -y0, 0, *c, 1), (x1, -y1, 0, *c, 1), (x0, -y1, 0, *c, 1)]
                self.mesh.set(rows)
            glDisable(GL_FRAMEBUFFER_SRGB); glDisable(GL_CULL_FACE); glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST); glDepthMask(True); glClearColor(.004, .006, .03, 1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            glUseProgram(self.flat); glUniformMatrix4fv(self.u["u_mvp"], 1, True, (self.ctx.lens(eye.fov) @ vr.rigid_inverse(cam) @ self.at).astype(np.float32))
            glUniform1f(self.u["u_linear"], float(vr.FORMAT[0] == 0)); glUniform4f(self.u["u_tint"], 1, 1, 1, 1); glUniform3f(self.u["u_lo"], 0, 0, 0); glUniform3f(self.u["u_hi"], 0, 0, 0); self.mesh.draw()


def right_file(path):
    """The one version the mod knows, by what is in it."""
    try:
        if os.path.getsize(path) != G.ROM_SIZE: return False
        with open(path, "rb") as f: b = f.read()
        return b"BARE KNUCKLE" in b[0x100:0x200] and all(b[a:a + len(old) // 2] == bytes.fromhex(old) for a, old, _ in G.PATCHES)
    except OSError: return False

def find_game():
    """(the game file or None, whether some other game file is there)"""
    other = False
    try: here = sorted(os.listdir(HOME))
    except OSError: here = []
    for n in here:
        if n.lower().endswith((".md", ".bin", ".gen", ".smd", ".zip")) and not n.startswith("."):
            if right_file(os.path.join(HOME, n)): return os.path.join(HOME, n), False
            other = True
    return None, other

ASK = ("STREETS OF RAGE VR", "", "ADD YOUR OWN GAME FILE TO START.", "PRESS A OR A TRIGGER TO CHOOSE IT", "FROM THIS HEADSET.", "", "STREETS OF RAGE, WORLD, REV A", "THE FILE ENDS IN .MD, .BIN OR .GEN")
WRONG = ("THAT IS NOT THE RIGHT VERSION", "", "THE MOD NEEDS STREETS OF RAGE, WORLD, REV A,", "UNZIPPED, 512 KB. IT ENDS IN .MD, .BIN OR .GEN", "", "PRESS A OR A TRIGGER TO CHOOSE ANOTHER.")

def wait_for_game(ctx):
    """Shows what to do until the game file is there. None: the player left."""
    board = Board(ctx); acts = vr.make_actions(ctx, ctx.names); path, other = find_game(); was = True; count = 0
    for frame in ctx.frame_loop():
        glfw.poll_events()
        if glfw.window_should_close(None): return None
        if path: board.show(frame, ("LOADING",))
        else: board.show(frame, WRONG if other else ASK)
        count += 1
        if path:
            if count > 3 and ctx.render_layers: ctx.enough = True      # it has been seen: the loop ends after this picture
            continue
        if ctx.session_state == xr.SessionState.FOCUSED:
            active = xr.ActiveActionSet(ctx.default_action_set, xr.NULL_PATH); xr.sync_actions(ctx.session, xr.ActionsSyncInfo(count_active_action_sets=1, active_action_sets=C.pointer(active)))
            down = bool(xr.get_action_state_boolean(ctx.session, xr.ActionStateGetInfo(action=acts["jump"])).current_state) or any(xr.get_action_state_float(ctx.session, xr.ActionStateGetInfo(action=acts[n])).current_state > .6 for n in ("punch_l", "punch_r"))
            if down and not was and native: native.sor_pick()
            was = down
        if count % 60 == 0: path, other = find_game(); count = 1
    return path if not ctx.exit_render_loop else None


# ---------------- connecting
def connect(game, keep):
    names = {(p.extension_name.decode() if isinstance(p.extension_name, bytes) else str(p.extension_name)) for p in xr.enumerate_instance_extension_properties()}
    need = [xr.KHR_OPENGL_ES_ENABLE_EXTENSION_NAME, "XR_KHR_android_create_instance"] if ANDROID else [xr.KHR_OPENGL_ENABLE_EXTENSION_NAME, vr.EGL_EXT]
    ext = need + [n for n in WANTED if n in names] + sorted({e for e, _ in vr.PROFILES.values() if e in names})
    app = xr.ApplicationInfo(application_name="Streets of Rage VR", engine_name="Streets of Rage VR"); app.api_version = xr.Version(1, 0, 34)
    more = pointer(xr.InstanceCreateInfoAndroidKHR(application_vm=native.sor_vm(), application_activity=native.sor_activity())) if ANDROID else None
    head = Headset(context_provider=Window(), session_create_info=xr.SessionCreateInfo(), instance_create_info=xr.InstanceCreateInfo(application_info=app, enabled_extension_names=ext, next=more),
                   reference_space_create_info=xr.ReferenceSpaceCreateInfo(reference_space_type=xr.ReferenceSpaceType.LOCAL))
    head.names = names; NOW[0] = head
    return vr.session(game, head, names, keep)
vr.connect = connect

_show = vr.show
def show(_, context, names, keep):
    """vr.py's own loop, once there is a game to show. Entering the headset happens here, so that messages come first."""
    with context as ctx:
        if keep.get("game") is None:
            path = wait_for_game(ctx)
            if path is None: return True
            say("Game file:", os.path.basename(path)); keep["game"] = G.Game(path)
            # the picture with LOADING on it stays up while the first round is built, and the hands: made halfway through a fight, they would be a hitch
            import inspect, props
            arm = inspect.signature(R.Renderer).parameters["arm"].default
            for hero in range(len(R.HEROES)):
                for side in (-1, 1): R.fist(side, arm, hero)
                for thick in set(props.THICK.values()): R.gripping(arm, hero, thick)
        class Open:                                          # already inside: vr.show's own 'with' must not open it again
            def __enter__(s): return ctx
            def __exit__(s, *a): return False
            def __getattr__(s, n): return getattr(ctx, n)
        return _show(keep["game"], Open(), names, keep)
vr.show = show


def main():
    global native
    if ANDROID:
        native = C.CDLL("libsor.so"); glfw.native = native
        native.sor_vm.restype = native.sor_activity.restype = C.c_void_p; native.sor_sound.argtypes = [C.c_char_p, C.c_int]; native.sor_leaving.restype = C.c_int
        xr.initialize_loader_khr(xr.LoaderInitInfoAndroidKHR(application_vm=native.sor_vm(), application_context=native.sor_activity()))
    places(); vr.run(None)


if __name__ == "__main__": main()
