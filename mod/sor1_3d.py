"""Streets of Rage 1 in 3D, first person. Runs YOUR ROM; no game art is stored here.

  sor1_3d.py --vr   headset (SteamVR, Virtual Desktop / VDXR, Meta Horizon Link)
  sor1_3d.py        flat screen, for testing without a headset
The packages start it through start.py, which also finds the game file and keeps the saves.

Flat controls:  WASD move | mouse look | left/right click punch with that arm
                Space jump | E special | Q turn around | V first person / third person / classic 2D
                Enter or Esc pause menu. An Xbox controller works too."""
import math, os, sys, time
import pad
from game import *


def find_rom():
    for a in sys.argv[1:]:
        if not a.startswith("-") and os.path.exists(a): return a
    here = [f for f in sorted(os.listdir(HERE)) if f.lower().endswith((".md", ".bin", ".gen"))
            and os.path.getsize(os.path.join(HERE, f)) == ROM_SIZE]
    if here: return os.path.join(HERE, here[0])
    sys.exit("Put your Streets of Rage 1 ROM (.md or .bin) in this folder, or give its path")


CLASSIC = 2                  # flat screen views: first person, third person, the original picture


def walk(right, ahead, yaw):
    """Turn 'ahead/right of where I look' into the game's directions.
    yaw 0 looks along the street to the right, +90 degrees looks at the buildings."""
    x = ahead * math.cos(yaw) + right * math.sin(yaw)
    up = ahead * math.sin(yaw) - right * math.cos(yaw)
    out = set()
    if math.hypot(x, up) < .4: return out
    if abs(x) > .38 * math.hypot(x, up): out.add(RIGHT if x > 0 else LEFT)
    if abs(up) > .38 * math.hypot(x, up): out.add(UP if up > 0 else DOWN)
    return out


def look_side(game, yaw):
    """Which way your character should face, with some slack around the middle."""
    c = math.cos(yaw); game.look = yaw
    if abs(c) > .2: game.want_face = 1 if c > 0 else -1


def flat(game):
    import pygame
    from pygame.locals import (OPENGL, DOUBLEBUF, RESIZABLE, QUIT, KEYDOWN, MOUSEBUTTONDOWN, MOUSEMOTION, K_ESCAPE, K_v, K_q,
                               K_w, K_a, K_s, K_d, K_UP, K_DOWN, K_LEFT, K_RIGHT, K_RETURN, K_SPACE, K_e)
    pygame.display.init()
    look = OPENGL | DOUBLEBUF | RESIZABLE
    try: pygame.display.set_mode((1280, 800), look, vsync=1)
    except pygame.error: pygame.display.set_mode((1280, 800), look)
    pygame.display.set_caption("Streets of Rage VR, flat screen | Enter=start  WASD+mouse  Q=turn around  V=view  Esc=menu")
    import render as R
    from menu import Menu, act_on, load, SPAWNS
    settings = load(); menu = Menu(settings, vr=False); game.cheats = menu.debug; done = [False]
    def pick(what):
        if what: act_on(what, game, lambda: done.__setitem__(0, True), menu)
    view, canvas = R.Renderer(game, arm=40), R.Canvas(); view.update()
    at, first, yaw, pitch, goal, swing, owed, then = 0, True, 0.0, 0.0, 0.0, [0, 0], 0.0, time.perf_counter()
    was = swallow = False; read = pad.screen(); before = pad.NONE
    pygame.joystick.init()
    while not done[0]:
        if game.paused and not menu.open: menu.show(stage=game.can_continue)
        elif not game.paused and menu.open: menu.hide(); swallow = True
        game.far_spawns, game.backtrack = settings["spawns"] == SPAWNS[1] and first, settings["backtracking"]
        game.long_arms = first and settings["big_punch"]
        view.fancy = settings["lighting"] == "HIGH"
        for e in pygame.event.get():
            if e.type == QUIT: return
            guarded = menu.code.near
            way_ = {K_w: "up", K_UP: "up", K_s: "down", K_DOWN: "down", K_a: "left", K_LEFT: "left", K_d: "right", K_RIGHT: "right"}.get(e.key) if e.type == KEYDOWN else \
                {3: "rt", 1: "lt"}.get(e.button) if e.type == MOUSEBUTTONDOWN else None
            if way_ and menu.code.press(way_): menu.unlock(game)
            if menu.open:
                if e.type == KEYDOWN:
                    if e.key in (K_w, K_UP): menu.move(-1)
                    elif e.key in (K_s, K_DOWN): menu.move(1)
                    elif e.key in (K_a, K_LEFT): menu.change(-1)
                    elif e.key in (K_d, K_RIGHT): menu.change(1)
                    elif e.key in (K_RETURN, K_SPACE): pick(menu.change(1, pressed=True))
                    elif e.key == K_ESCAPE: pick(menu.back())
                elif e.type == MOUSEBUTTONDOWN and e.button == 1 and not guarded: pick(menu.change(1, pressed=True))
                continue
            if e.type == KEYDOWN and e.key == K_ESCAPE:
                if game.playing: game.queue.extend([{START}] * 4 + [set()] * 4)
                else: return
            if e.type == KEYDOWN and e.key == K_v: at = (at + 1) % 3; first = at == 0
            if e.type == KEYDOWN and e.key == K_q: goal += math.pi
            if e.type == MOUSEMOTION and game.playing and first:
                yaw -= e.rel[0] * .003; goal -= e.rel[0] * .003
                pitch = max(-1.2, min(1.2, pitch - e.rel[1] * .003))
            if e.type == MOUSEBUTTONDOWN and e.button in (1, 3):
                if game.playing: swing[e.button == 3] = 12; hits = settings["big_punch"] or not first or pitch < .7; hits and game.punch(held)
                else: game.queue.extend([{START}] * 4 + [set()] * 4)
        if was != game.playing:
            was = game.playing
            pygame.mouse.set_visible(not was); pygame.event.set_grab(was)
            if was: yaw = goal = pitch = 0.0
        yaw += (goal - yaw) * .25
        k = pygame.key.get_pressed()
        p = read() if pygame.key.get_focused() else pad.NONE; tap = {n: v and not before[n] for n, v in p.items() if type(v) is bool}
        nudge = lambda q: (abs(q[1]) > .6 and "y") or (abs(q[0]) > .6 and "x"); way, wayed = nudge(p["move"]), nudge(before["move"]); before = p
        entered = [menu.code.stick("pad", *p["move"]), tap["punch_r"] and menu.code.press("rt"), tap["punch_l"] and menu.code.press("lt")]
        if any(entered): menu.unlock(game)
        if menu.open:
            if way == "y" != wayed: menu.move(-1 if p["move"][1] > 0 else 1)
            if way == "x" != wayed: menu.change(1 if p["move"][0] > 0 else -1)
            if tap["jump"]: pick(menu.change(1, pressed=True))
            elif tap["special"]: pick(menu.back())
            elif tap["start"]: pick("resume")
        elif game.playing:
            if tap["view"]: at = (at + 1) % 3; first = at == 0
            if first:
                spin = p["turn"][0] * .045; yaw -= spin; goal -= spin; pitch = max(-1.2, min(1.2, pitch + p["turn"][1] * .03))
        up, down = k[K_w] or k[K_UP], k[K_s] or k[K_DOWN]
        left, right = k[K_a] or k[K_LEFT], k[K_d] or k[K_RIGHT]
        if game.playing and first:
            mx, my = pad.louder((right - left, up - down), p["move"]); held = walk(mx, my, yaw); look_side(game, yaw)
        else:
            mx, my = p["move"]; held = {b for on, b in ((up or my > .45, UP), (down or my < -.45, DOWN), (left or mx < -.45, LEFT), (right or mx > .45, RIGHT)) if on}
            if held & {LEFT, RIGHT}: game.want_face = 1 if RIGHT in held else -1
            else: game.want_face = game.face
        for key, b, n in ((K_RETURN, START, "start"), (K_SPACE, JUMP, "jump"), (K_e, SPECIAL, "special")):
            if k[key] or p[n]: held.add(b)
        for i, n in enumerate(("punch_l", "punch_r")):
            if tap[n] and not menu.open:
                if game.playing: swing[i] = 12; hits = settings["big_punch"] or not first or pitch < .7; hits and game.punch(held)
                else: game.queue.extend([{START}] * 4 + [set()] * 4)
        if menu.open: held = set()
        elif swallow:
            swallow = any(k[q] for q in (K_RETURN, K_SPACE, K_e)) or p["jump"] or p["start"] or p["special"]; held -= {START, JUMP, SPECIAL} if swallow else set()
        now = time.perf_counter(); owed = min(owed + (now - then) * FPS, 4); then = now
        if owed < 1 and not game.playing: time.sleep(.001)
        while owed >= 1:
            game.step(held); view.update(game.calling or at == CLASSIC); menu.watch(game, view); owed -= 1
            swing = [max(0, s - 1) for s in swing]
        size = pygame.display.get_window_size()
        if min(size) > 0:
            canvas.begin(*size)
            draw_flat(game, view, R, size, first and not game.demo, yaw, pitch, swing, owed, menu, settings["map"] != "OFF", settings["pickups"], settings["zoom"], at == CLASSIC)
            canvas.end()
        pygame.display.flip()


def draw_flat(game, view, R, size, first, yaw, pitch, swing, t, menu=None, show_map=True, show_pickups=True, zoom=100, classic=False):
    import numpy as np
    from feel import Feel
    feel = getattr(view, "feel", None) or Feel(view); view.feel = feel
    w, h = size
    view.clear()
    lens = lambda fov, n=2, f=4000: (lambda s: R.frustum(-s * w / h, s * w / h, -s, s, n, f))(n * math.tan(math.radians(fov) / 2))
    if not game.playing or not game.player:
        s = .5 * 112 / 150 / .76 * max(1, 1.36 * h / w); now = time.perf_counter()      # the camera drifts a little, so you can see the depth
        eye = (7 * math.sin(now * .55), 2.5 * math.sin(now * .37), 0)
        view.lobby(R.frustum(-s * w / h * 2, s * w / h * 2, -s * 2, s * 2, 2, 4000) @ R.turn_y(eye[0] / 150) @ R.translate(*(-c for c in eye)), eye)
        return
    if classic:                                              # the original game, as it was
        fit = min(2.0, 2.0 * w / h / 1.36)
        view.screen(np.diag([fit * h / w, fit, 1.0, 1.0]))
        if menu and menu.open: view.menu(np.diag([1.7 / w * h / 310, 1.7 / 310, 1e-6, 1.0]), menu)
        return
    p = game.player
    x, up, z = (a + (b - a) * t for a, b in zip(p.prev, p.pos)); z *= R.ZS
    if first:
        if game.dropping: up = 0                             # start with your feet on the ground
        eye = (x, R.EYE + up, z)
        cam = R.turn_x(-pitch) @ R.turn_y(-(yaw - math.pi / 2)) @ R.translate(*(-c for c in eye))
        mvp = lens(75) @ cam
        view.scene(mvp, eye, t, False)
        if show_pickups: view.pickup(mvp)
        from OpenGL.GL import glClear, GL_DEPTH_BUFFER_BIT
        glClear(GL_DEPTH_BUFFER_BIT)
        for i, s in enumerate((-1, 1)):
            jab = math.sin(math.pi * swing[i] / 12)
            m = R.translate(s * (9 - 6 * jab), -11 + 6 * jab, -19 - 16 * jab) @ R.turn_y(s * .12) @ R.turn_x(.15 - .1 * jab)
            if game.stunned: m = R.translate(s * 5, -6.5, -17) @ R.turn_y(s * .22) @ R.turn_x(1.25)   # up in front of your face
            view.hand(i, lens(75) @ m @ R.scale(.76))
        feel.legs(lens(75) @ R.turn_x(-pitch))
        if game.stunned:
            bearing = None
            if game.hit_from:
                v = R.turn_y(-(yaw - math.pi / 2))[:3, :3] @ (game.hit_from[0], 0, game.hit_from[1] * R.ZS); bearing = math.atan2(v[0], -v[2])
            feel.hurt(lens(75) @ R.scale(30), bearing)
    else:
        eye = (game.side_x(t), 160, max(216 * R.ZS + 190, z + 262))     # stops where the original does; backs away as you walk towards it, so your feet stay in the picture
        mvp = lens(math.degrees(2 * math.atan(math.tan(math.radians(23)) * zoom / 80))) @ R.turn_x(.24) @ R.translate(*(-c for c in eye)); view.scene(mvp, eye, t, True)
        if show_pickups: view.pickup(mvp)
        if game.stunned: feel.hurt_over(mvp, eye, (x, up + 82, z))
    if game.away: return view.cutaway(np.array([[1.85 * h / w, 0, 0, 0], [0, 1.85, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]]))
    s = 2 / game.width * min(1, 1.45 * h / w)
    view.hud(np.array([[s, 0, 0, -.98], [0, s * w / h, 0, 1], [0, 0, -1e-6, 0], [0, 0, 0, 1.0]]))
    if show_map: view.radar(np.array([[s, 0, 0, -.98 + s * 52], [0, s * w / h, 0, 1 - s * w / h * 86], [0, 0, 1e-6, 0], [0, 0, 0, 1.0]]), 34, yaw if first else math.pi / 2)
    if show_pickups: view.item(np.array([[s, 0, 0, -.98 + s * (106 if show_map else 36)], [0, s * w / h, 0, 1 - s * w / h * 74], [0, 0, 1e-6, 0], [0, 0, 0, 1.0]]), 20)
    if menu and menu.open: view.menu(np.diag([1.7 / w * h / 310, 1.7 / 310, 1e-6, 1.0]), menu)


def main():
    game = Game(find_rom())
    try:
        if "--vr" in sys.argv:
            import vr; vr.run(game)
        else: flat(game)
    finally: game.close()


if __name__ == "__main__": main()
