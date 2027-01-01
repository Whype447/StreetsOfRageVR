"""An Xbox controller (or anything Windows treats as one). It always works, next to the VR controllers
or the keyboard. Left stick or D-pad walks, right stick looks round, X and both triggers punch, A jumps,
B is the special, Start is the pause menu, right stick click changes the view."""

NONE = dict(move=(0.0, 0.0), turn=(0.0, 0.0), punch_l=False, punch_r=False, straight=False, jump=False, special=False, start=False, view=False, recentre=False)
DEAD = .2


def _state(ax, on):
    """ax: left x, left y, right x, right y (down is +), triggers 0..1. on: what is pressed, by name."""
    stick = lambda x, y: (x, -y) if x * x + y * y > DEAD * DEAD else (0.0, 0.0)
    move = stick(ax[0], ax[1])
    if on["left"] or on["right"] or on["up"] or on["down"]: move = float(on["right"] - on["left"]), float(on["up"] - on["down"])
    return dict(move=move, turn=stick(ax[2], ax[3]), punch_l=ax[4] > .5, punch_r=ax[5] > .5 or bool(on["x"]), straight=bool(on["x"]), jump=bool(on["a"]), special=bool(on["b"]),
                start=bool(on["start"]), view=bool(on["rs"]), recentre=bool(on["ls"] or on["back"]))


def headset():
    """Read through the headset mode's window (glfw)."""
    import glfw
    names = dict(a="A", b="B", x="X", start="START", back="BACK", ls="LEFT_THUMB", rs="RIGHT_THUMB", up="DPAD_UP", down="DPAD_DOWN", left="DPAD_LEFT", right="DPAD_RIGHT")
    codes = {n: getattr(glfw, "GAMEPAD_BUTTON_" + v) for n, v in names.items()}
    axes = [getattr(glfw, "GAMEPAD_AXIS_" + v) for v in ("LEFT_X", "LEFT_Y", "RIGHT_X", "RIGHT_Y", "LEFT_TRIGGER", "RIGHT_TRIGGER")]
    def read():
        for j in range(glfw.JOYSTICK_LAST + 1):
            if glfw.joystick_present(j) and glfw.joystick_is_gamepad(j):
                s = glfw.get_gamepad_state(j)
                if s: a = [s.axes[k] for k in axes]; return _state(a[:4] + [(v + 1) / 2 for v in a[4:]], {n: int(s.buttons[c]) for n, c in codes.items()})
        return NONE
    return read


def screen():
    """Read through the flat screen mode's window (pygame)."""
    try:
        import pygame
        from pygame._sdl2 import controller as C
        C.init()
    except Exception as e: print("No controller support:", e); return lambda: NONE
    names = dict(a="A", b="B", x="X", start="START", back="BACK", ls="LEFTSTICK", rs="RIGHTSTICK", up="DPAD_UP", down="DPAD_DOWN", left="DPAD_LEFT", right="DPAD_RIGHT")
    codes = {n: getattr(pygame, "CONTROLLER_BUTTON_" + v) for n, v in names.items()}
    axes = [getattr(pygame, "CONTROLLER_AXIS_" + v) for v in ("LEFTX", "LEFTY", "RIGHTX", "RIGHTY", "TRIGGERLEFT", "TRIGGERRIGHT")]
    held, wait = [None], [0]
    def read():
        try:
            if held[0] is None or not held[0].attached():
                held[0] = None; wait[0] -= 1
                if wait[0] > 0: return NONE
                wait[0] = 60; held[0] = next((C.Controller(j) for j in range(C.get_count()) if C.is_controller(j)), None)
                if held[0] is None: return NONE
            c = held[0]; return _state([c.get_axis(k) / 32767 for k in axes], {n: int(c.get_button(b)) for n, b in codes.items()})
        except Exception: held[0] = None; return NONE
    return read


def louder(a, b): return max(a, b, key=lambda q: abs(q[0]) + abs(q[1]))
