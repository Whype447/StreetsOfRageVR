"""Only in the emulator build: plays round 1 without a headset, and writes pictures and timings next to the saves."""
import time, quest, gles, glfw, game as G, render as R, sor1_3d as M, ctypes, numpy as np
from game import START, RIGHT
from OpenGL.GL import *
def run():
    n = quest.native = glfw.native = ctypes.CDLL("libsor.so"); n.sor_sound.argtypes = [ctypes.c_char_p, ctypes.c_int]; gles.es = quest._es; quest.places()
    path, other = quest.find_game(); print("game file:", path, "wrong one:", other)
    if not path: n.sor_pick(); 
    while not path: time.sleep(1); path, other = quest.find_game()
    w = glfw.create_window(); print(glGetString(GL_RENDERER), glGetString(GL_VERSION), "| multiview", [e for e in gles.extensions() if "multiview" in e], "| write control", gles.WRITE_CONTROL)
    g = G.Game(path); t = time.time(); v = R.Renderer(g, arm=40); print("renderer", round(time.time() - t, 1), "s"); W, H = 640, 400
    f, tex, d = glGenFramebuffers(1), glGenTextures(1), glGenRenderbuffers(1); glBindTexture(GL_TEXTURE_2D, tex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, W, H, 0, GL_RGBA, GL_UNSIGNED_BYTE, None)
    glBindRenderbuffer(GL_RENDERBUFFER, d); glRenderbufferStorageMultisample(GL_RENDERBUFFER, 0, GL_DEPTH_COMPONENT24, W, H); glBindFramebuffer(GL_FRAMEBUFFER, f)
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, d); print("framebuffer", hex(glCheckFramebufferStatus(GL_FRAMEBUFFER)))
    def shot(name, first):
        t = time.time(); glBindFramebuffer(GL_FRAMEBUFFER, f); glViewport(0, 0, W, H); M.draw_flat(g, v, R, (W, H), first, .5 if first else 0, 0, [0, 0], 0); b = glReadPixels(0, 0, W, H, GL_RGB, GL_UNSIGNED_BYTE)
        open(f"{quest.HOME}/{name}.ppm", "wb").write(b"P6 %d %d 255\n" % (W, H) + b); print("picture", name, hex(glGetError()), round(time.time() - t, 2), "s")
    for k in range(12):
        for i in range(90): g.step({START} if i < 4 and not g.playing else set())
        if g.playing: break
    print("playing", g.playing); t = time.time()
    for i in range(60): g.step({RIGHT}); v.update()
    print("60 ticks", round(time.time() - t, 2), "s"); shot("first", True); shot("third", False); print("selftest finished")
