"""Stands in for the desktop's window library. There is no window on a headset: this makes the graphics context,
and passes on what Android has to say (leave the game, buttons of a gamepad)."""
import ctypes as C, sys
import gles

P, I = C.c_void_p, C.c_int32
egl = gles._egl
for name, res, args in (("eglGetDisplay", P, [P]), ("eglInitialize", I, [P, P, P]), ("eglBindAPI", I, [C.c_uint]), ("eglChooseConfig", I, [P, P, P, I, P]), ("eglCreateContext", P, [P, P, P, P]),
                        ("eglCreatePbufferSurface", P, [P, P, P]), ("eglMakeCurrent", I, [P, P, P, P]), ("eglDestroyContext", I, [P, P]), ("eglDestroySurface", I, [P, P]), ("eglGetError", I, []), ("eglTerminate", I, [P])):
    f = getattr(egl, name); f.restype, f.argtypes = res, args

JOYSTICK_LAST = 0
BUTTONS = "A B X Y LEFT_BUMPER RIGHT_BUMPER BACK START GUIDE LEFT_THUMB RIGHT_THUMB DPAD_UP DPAD_RIGHT DPAD_DOWN DPAD_LEFT".split()
for i, n in enumerate(BUTTONS): globals()["GAMEPAD_BUTTON_" + n] = i
for i, n in enumerate("LEFT_X LEFT_Y RIGHT_X RIGHT_Y LEFT_TRIGGER RIGHT_TRIGGER".split()): globals()["GAMEPAD_AXIS_" + n] = i
CONTEXT_CREATION_API = EGL_CONTEXT_API = 0
native = None                                                # the app's own library, set by quest.py on a headset
closing = False


class Window:
    """An OpenGL ES 3 context, with a tiny surface that nobody sees."""
    def __init__(self):
        self.show = P(egl.eglGetDisplay(None)); egl.eglInitialize(self.show, None, None); egl.eglBindAPI(0x30A0)
        want = (I * 13)(0x3040, 0x40, 0x3033, 1, 0x3024, 8, 0x3023, 8, 0x3022, 8, 0x3021, 8, 0x3038)       # ES 3, off-screen, 8 bits of everything
        found, n = P(), I(); egl.eglChooseConfig(self.show, want, C.byref(found), 1, C.byref(n)); self.config = found
        if not n.value: raise SystemExit("The headset has no usable graphics settings")
        self.ctx = P(egl.eglCreateContext(self.show, found, None, (I * 3)(0x3098, 3, 0x3038)))
        self.surface = P(egl.eglCreatePbufferSurface(self.show, found, (I * 5)(0x3057, 16, 0x3056, 16, 0x3038)))
        if not self.ctx: raise SystemExit("The headset refused a graphics context (%x)" % egl.eglGetError())
        self.current(); gles.begin()
    def current(self): egl.eglMakeCurrent(self.show, self.surface, self.surface, self.ctx)


def init(): return True
def default_window_hints(): pass
def window_hint(*_): pass
def swap_interval(_): pass
def create_window(*_): return Window()
def make_context_current(w): w.current() if w else None
def destroy_window(w):
    egl.eglMakeCurrent(w.show, None, None, None); egl.eglDestroySurface(w.show, w.surface); egl.eglDestroyContext(w.show, w.ctx); gles._corners[:] = [0, 0]
def set_window_icon(*_): pass
def poll_events(): pass
def window_should_close(w): return bool(native and native.sor_leaving()) or closing
def set_window_should_close(w, on): pass
def get_framebuffer_size(w): return 0, 0                      # so that vr.py draws no copy for a desktop window
def swap_buffers(w): pass


class State: axes, buttons = [0.0] * 6, [0] * 15
def joystick_present(j): return bool(native and native.sor_gamepad(axes_, buttons_))
def joystick_is_gamepad(j): return True
axes_, buttons_ = (C.c_float * 6)(), (C.c_int32 * 15)()
def get_gamepad_state(j): s = State(); s.axes, s.buttons = list(axes_), list(buttons_); return s
