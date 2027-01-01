"""The part of OpenGL that the mod uses, on top of OpenGL ES 3 (what a Quest has).

It stands in for PyOpenGL's OpenGL.GL, so that render.py and vr.py run on the headset unchanged. The differences it covers:
  * shaders: '#version 130' becomes ES, with the precision ES wants spelled out
  * GL_QUADS, which ES doesn't have: drawn as two triangles each, through one shared list of corners
  * switches that only exist in desktop OpenGL are skipped, or go through the extension that has them"""
import ctypes as C, os, re

ANDROID = hasattr(__import__("sys"), "getandroidapilevel")
_gl = C.CDLL("libGLESv3.so" if ANDROID else "libGLESv2.so.2")
_egl = C.CDLL("libEGL.so" if ANDROID else "libEGL.so.1")
_egl.eglGetProcAddress.restype = C.c_void_p; _egl.eglGetProcAddress.argtypes = [C.c_char_p]
U, I, F, P, S, B = C.c_uint, C.c_int, C.c_float, C.c_void_p, C.c_ssize_t, C.c_ubyte

for _line in """ALWAYS 207 ARRAY_BUFFER 8892 ELEMENT_ARRAY_BUFFER 8893 BLEND 0BE2 CLAMP_TO_EDGE 812F COLOR_ATTACHMENT0 8CE0 COLOR_BUFFER_BIT 4000 COMPILE_STATUS 8B81 CULL_FACE 0B44
DEPTH_ATTACHMENT 8D00 DEPTH_BUFFER_BIT 100 DEPTH_COMPONENT24 81A6 DEPTH_COMPONENT32 81A7 DEPTH_COMPONENT 1902 DEPTH_TEST 0B71 DRAW_FRAMEBUFFER 8CA9 DYNAMIC_DRAW 88E8 STATIC_DRAW 88E4 STREAM_DRAW 88E0 FLOAT 1406
FRAGMENT_SHADER 8B30 FRAMEBUFFER 8D40 FRAMEBUFFER_COMPLETE 8CD5 FRAMEBUFFER_SRGB 8DB9 LEQUAL 203 LINEAR 2601 LINK_STATUS 8B82 MAX_SAMPLES 8D57 MULTISAMPLE 809D NEAREST 2600
NO_ERROR 0 ONE 1 ONE_MINUS_SRC_ALPHA 303 QUADS 7 R16UI 8234 R8UI 8232 READ_FRAMEBUFFER 8CA8 RED_INTEGER 8D94 RENDERBUFFER 8D41 REPEAT 2901 RGB 1907 RGB10_A2 8059 RGB16F 881B RGB8 8051 RGBA 1908 RGBA16F 881A
RGBA8 8058 RGBA8_SNORM 8F97 RGBA8UI 8D7C RGBA_INTEGER 8D99 SAMPLE_ALPHA_TO_COVERAGE 809E SAMPLE_ALPHA_TO_ONE 809F SRC_ALPHA 302 SRGB8 8C41 SRGB8_ALPHA8 8C43 TEXTURE0 84C0 TEXTURE1 84C1 TEXTURE2 84C2 TEXTURE4 84C4 TEXTURE_2D 0DE1 TEXTURE_2D_ARRAY 8C1A
TEXTURE_3D 806F TEXTURE_MAG_FILTER 2800 TEXTURE_MIN_FILTER 2801 TEXTURE_WRAP_R 8072 TEXTURE_WRAP_S 2802 TEXTURE_WRAP_T 2803 TRIANGLES 4 TRUE 1 FALSE 0 UNPACK_ALIGNMENT 0CF5 UNSIGNED_BYTE 1401 UNSIGNED_SHORT 1403
UNSIGNED_INT 1405 HALF_FLOAT 140B VERTEX_SHADER 8B31 ZERO 0 VENDOR 1F00 RENDERER 1F01 VERSION 1F02 EXTENSIONS 1F03 TEXTURE_WIDTH 1000 TEXTURE_HEIGHT 1001 QUERY_RESULT 8866 SCISSOR_TEST 0C11""".splitlines():
    _w = _line.split()
    for _n, _v in zip(_w[::2], _w[1::2]): globals()["GL_" + _n] = int(_v, 16)

# name: result, then arguments. Plain calls go straight through.
_PLAIN = """glActiveTexture v U|glAttachShader v UU|glBindBuffer v UU|glBindFramebuffer v UU|glBindRenderbuffer v UU|glBindTexture v UU|glBindVertexArray v U|glBlendFuncSeparate v UUUU
glBlitFramebuffer v IIIIIIIIUU|glCheckFramebufferStatus U U|glClear v U|glClearColor v FFFF|glColorMask v BBBB|glCompileShader v U|glCreateProgram U |glCreateShader U U|glDepthFunc v U|glDepthMask v B|glDisable v U
glDisableVertexAttribArray v U|glDrawArrays v UII|glDrawElements v UIUP|glEnable v U|glEnableVertexAttribArray v U|glFramebufferRenderbuffer v UUUU|glFramebufferTexture2D v UUUUI|glGetError U |glLinkProgram v U
glPixelStorei v UI|glReadPixels_ v IIIIUUP|glRenderbufferStorageMultisample v UIUII|glScissor v IIII|glTexImage2D_ v UIIIIIUUP|glTexImage3D_ v UIIIIIIUUP|glTexParameteri v UUI|glTexSubImage2D_ v UIIIIIUUP
glUniform1f v IF|glUniform1i v II|glUniform2f v IFF|glUniform3f v IFFF|glUniform4f v IFFFF|glUniformMatrix4fv_ v IIBP|glUseProgram v U|glVertexAttribPointer v UIUBIP|glViewport v IIII|glFinish v |glFlush v |glInvalidateFramebuffer_ v UIP
glBufferData_ v USPU|glBufferSubData_ v USSP|glGetUniformLocation_ I UP|glBindAttribLocation_ v UUP|glShaderSource_ v UIPP|glGetShaderiv_ v UUP|glGetProgramiv_ v UUP|glGetShaderInfoLog_ v UIPP|glGetProgramInfoLog_ v UIPP
glGetIntegerv_ v UP|glGetString_ P U|glGenTextures_ v IP|glGenBuffers_ v IP|glGenFramebuffers_ v IP|glGenRenderbuffers_ v IP|glGenVertexArrays_ v IP|glDeleteFramebuffers_ v IP|glDeleteTextures_ v IP|glDeleteBuffers_ v IP|glGetStringi_ P UU"""
for _one in _PLAIN.replace("\n", "|").split("|"):
    _n, _r, _a = (_one.split(" ") + [""])[:3]; _f = _gl[_n.rstrip("_")]
    _f.restype = dict(v=None, U=U, I=I, P=P)[_r]; _f.argtypes = [globals()[c] for c in _a]; globals()[_n] = _f

NAMES = set()                                                # the driver's extensions
def extensions():
    if not NAMES:
        for i in range(glGetIntegerv(0x821D)): NAMES.add(C.string_at(glGetStringi_(GL_EXTENSIONS, i)).decode())
    return NAMES
def glGetString(what): return C.string_at(glGetString_(what))


# ---------------- data: anything numpy can see, bytes, or lists of numbers
def _data(d, kind=None):
    """(address, what to keep alive)"""
    if d is None: return None, None
    if isinstance(d, (bytes, bytearray)): return C.cast(C.c_char_p(bytes(d)), P), d
    import numpy as np
    d = np.ascontiguousarray(d); return d.__array_interface__["data"][0], d

def glTexImage2D(target, level, inside, w, h, border, form, kind, data): p, keep = _data(data); glTexImage2D_(target, level, inside, w, h, border, form, kind, p)
def glTexSubImage2D(target, level, x, y, w, h, form, kind, data): p, keep = _data(data); glTexSubImage2D_(target, level, x, y, w, h, form, kind, p)
def glTexImage3D(target, level, inside, w, h, d, border, form, kind, data):
    if kind == GL_FLOAT and inside in (GL_RGB16F, GL_RGBA16F):                # hand it over the way it is stored: not every driver converts it (Android's emulator leaves it black)
        import numpy as np
        kind, data = GL_HALF_FLOAT, np.clip(data, -65504, 65504).astype(np.float16)
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
    p, keep = _data(data); glTexImage3D_(target, level, inside, w, h, d, border, form, kind, p)
def glBufferData(target, size, data, use): p, keep = _data(data); glBufferData_(target, size, p, use)
def glUniformMatrix4fv(at, n, flip, m): p, keep = _data(m); glUniformMatrix4fv_(at, n, flip, p)
def glReadPixels(x, y, w, h, form, kind):
    """Always reads RGBA, which is all ES promises, and drops the last channel for RGB."""
    import numpy as np
    b = C.create_string_buffer(w * h * 4); glReadPixels_(x, y, w, h, GL_RGBA, kind, b)
    return b.raw if form == GL_RGBA else np.frombuffer(b.raw, np.uint8).reshape(-1, 4)[:, :3].tobytes()

def _gen(f):
    def gen(n):
        a = (U * n)(); f(n, a); return int(a[0]) if n == 1 else [int(v) for v in a]
    return gen
glGenTextures, glGenBuffers, glGenFramebuffers, glGenRenderbuffers, glGenVertexArrays = map(_gen, (glGenTextures_, glGenBuffers_, glGenFramebuffers_, glGenRenderbuffers_, glGenVertexArrays_))
def _drop(f):
    def drop(n, names): f(n, (U * n)(*(int(v) for v in names)))
    return drop
glDeleteFramebuffers, glDeleteTextures, glDeleteBuffers = map(_drop, (glDeleteFramebuffers_, glDeleteTextures_, glDeleteBuffers_))
def glGetIntegerv(what): v = (I * 4)(); glGetIntegerv_(what, v); return int(v[0])
def glInvalidateFramebuffer(target, what): glInvalidateFramebuffer_(target, len(what), (U * len(what))(*what))


# ---------------- desktop-only switches
_missing = set()
def _switch(f):
    def switch(what):
        if what in _missing: return
        f(what)
    return switch
glEnable, glDisable = _switch(glEnable), _switch(glDisable)

def begin():
    """Once there is a context: find out which switches this driver has."""
    global WRITE_CONTROL
    have = extensions(); WRITE_CONTROL = "GL_EXT_sRGB_write_control" in have; _missing.clear()
    if not WRITE_CONTROL: _missing.add(GL_FRAMEBUFFER_SRGB)
    if "GL_EXT_multisample_compatibility" not in have: _missing.update((GL_MULTISAMPLE, GL_SAMPLE_ALPHA_TO_ONE))
    while glGetError(): pass


# ---------------- shaders
HEAD = """#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp usampler2D; precision highp sampler3D;
"""
CHANGES = []                                                 # (what, by what) in every shader: set by quest.py
def es(src):
    src = src.replace("#version 130\n", HEAD, 1)
    for old, new in CHANGES: src = src.replace(old, new)
    return src

def glShaderSource(s, src): b = C.c_char_p(es(src).encode()); glShaderSource_(s, 1, C.byref(b), None)
def _value(f):
    def value(s, what): v = I(); f(s, what, C.byref(v)); return v.value
    return value
glGetShaderiv, glGetProgramiv = _value(glGetShaderiv_), _value(glGetProgramiv_)
def _log(f):
    def log(s): b = C.create_string_buffer(8192); f(s, 8192, None, b); return b.value
    return log
glGetShaderInfoLog, glGetProgramInfoLog = _log(glGetShaderInfoLog_), _log(glGetProgramInfoLog_)
def glGetUniformLocation(p, name): return glGetUniformLocation_(p, name.encode())
def glBindAttribLocation(p, i, name): glBindAttribLocation_(p, i, name.encode())


# ---------------- quads
_corners = [0, 0]                                            # the shared list, and for how many quads
def corners(quads):
    """Leaves a list that turns `quads` quads into triangles bound to the current vertex array."""
    import numpy as np
    if not _corners[0]: _corners[0] = glGenBuffers(1)
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, _corners[0])
    if quads > _corners[1]:
        n = max(quads, _corners[1] * 2, 4096); at = np.arange(n, dtype=np.uint32)[:, None] * 4 + np.array((0, 1, 2, 0, 2, 3), np.uint32)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, at.nbytes, at, GL_STATIC_DRAW); _corners[1] = n

_draw_arrays = glDrawArrays
def glDrawArrays(how, first, n):
    if how != GL_QUADS: return _draw_arrays(how, first, n)
    corners((first + n) // 4); glDrawElements(GL_TRIANGLES, n // 4 * 6, GL_UNSIGNED_INT, first // 4 * 24)

__all__ = [n for n in globals() if n.startswith(("GL_", "gl")) and not n.endswith("_")]
