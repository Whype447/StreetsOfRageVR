"""Drawing for the Steam Frame's own chip: both eyes in one go, edges smoothed while drawing, and a picture that shrinks
when the chip can't keep up. vr.py uses it when start.py asks for it (SOR_ONEPASS=1), and goes back to one eye after the other if
the graphics driver can't do it. The Quest app does the same in its own way (quest.py)."""
import ctypes as C, math, re
import glfw, xr
import numpy as np
from OpenGL.GL import *
from xr.utils.gl.context_object import SwapchainStruct
import render as R
import vr

U, I = C.c_uint, C.c_int
MULTI = """#version 330 compatibility
#extension GL_OVR_multiview2 : require
layout(num_views = 2) in;
layout(std140) uniform Both { mat4 u_both[2]; };             // from the point between the eyes to each eye's own picture
"""
ARRAY = 0x8C1A                                               # GL_TEXTURE_2D_ARRAY
NEEDS = {"GL_OVR_multiview2", "GL_OVR_multiview_multisampled_render_to_texture"}


def able():
    """Can this driver do it? Needs a window's graphics context to ask."""
    n = glGetIntegerv(GL_NUM_EXTENSIONS); return NEEDS <= {glGetStringi(GL_EXTENSIONS, i).decode() for i in range(n)}


def call(name, *args):
    p = glfw.get_proc_address(name); return C.CFUNCTYPE(None, *args)(C.cast(p, C.c_void_p).value) if p else None


def shaders():
    """Every vertex ends up where the point between the eyes would see it; each eye's own matrix takes it from there."""
    plain = R.glShaderSource
    if getattr(plain, "both", False): return
    def source(s, src):
        if "gl_Position" in src:
            src = src.replace("#version 130\n", MULTI, 1); src = re.sub(r"gl_Position = ([^;]+);", r"gl_Position = u_both[gl_ViewID_OVR] * (\1);", src)
        else: src = src.replace("#version 130\n", "#version 330 compatibility\n#extension GL_OVR_multiview2 : require\n", 1)
        for old, new in (("2., 5.)), ny", "2., 3.)), ny"), ("2., 5.));", "2., 3.));")): src = src.replace(old, new)      # fewer samples of the art for one dot: as on the Quest
        plain(s, src)
    source.both = True; R.glShaderSource = source; R.Mesh, R.Canvas = Mesh, Canvas
    vignette = R.Renderer.vignette
    def on_your_face(self, lens, *a, **k):                   # not in the world: no distance between the eyes
        EYES[0].use(1); vignette(self, lens, *a, **k); EYES[0].use(0)
    R.Renderer.vignette = on_your_face
    on_face = R.Renderer.on_face
    def also(self, lens, rows): EYES[0].use(1); on_face(self, lens, rows); EYES[0].use(0)
    R.Renderer.on_face = also


class Mesh:
    """The same as render.Mesh, with its layout remembered by the graphics chip instead of told again at every drawing."""
    def __init__(self, sizes):
        self.sizes, self.stride, self.n = sizes, sum(sizes) * 4, 0; self.vao, self.buf = int(glGenVertexArrays(1)), int(glGenBuffers(1))
        glBindVertexArray(self.vao); glBindBuffer(GL_ARRAY_BUFFER, self.buf); at = 0
        for i, s in enumerate(sizes): glEnableVertexAttribArray(i); glVertexAttribPointer(i, s, GL_FLOAT, False, self.stride, C.c_void_p(at)); at += s * 4
        glBindVertexArray(0); glBindBuffer(GL_ARRAY_BUFFER, 0)
    def set(self, data):
        data = np.ascontiguousarray(np.asarray(data, np.float32).reshape(-1, self.stride // 4)); self.n = len(data)
        if self.n: glBindBuffer(GL_ARRAY_BUFFER, self.buf); glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_DYNAMIC_DRAW); glBindBuffer(GL_ARRAY_BUFFER, 0)
    def draw(self, n=None):
        if self.n: glBindVertexArray(self.vao); glDrawArrays(GL_QUADS, 0, self.n if n is None else n); glBindVertexArray(0)


class Canvas:
    """The picture is drawn where it has to go; nothing to copy."""
    def __init__(self, samples=4): pass
    def begin(self, w, h): pass
    def end(self, target=0): pass


class Eyes:
    """The two matrices per picture that turn the middle view into the left and right eye's."""
    def __init__(self): self.bufs = [int(b) for b in glGenBuffers(2)]
    def set(self, which, two):
        glBindBuffer(GL_UNIFORM_BUFFER, self.bufs[which]); glBufferData(GL_UNIFORM_BUFFER, 128, np.array([m.T for m in two], np.float32), GL_STREAM_DRAW)
    def use(self, which): glBindBufferBase(GL_UNIFORM_BUFFER, 0, self.bufs[which])
EYES = [None]


class Point: pass                                            # an "eye" between the eyes


class Headset(vr.Headset):
    """vr.py's connection, with one double picture for both eyes instead of two pictures."""
    part = 1.0
    def begin(self):
        self.graphics = vr.xgl.OpenGLGraphics(instance=self.instance, system=self.system_id, context_provider=self.context_provider)

    def __enter__(self):
        try: return self.open()
        except BaseException: self.__exit__(None, None, None); raise

    def open(self):
        self.space = self.default_action_set = self.session = None; self.context_provider.make_current(); shaders()
        self.instance = xr.create_instance(create_info=self._instance_create_info)
        self.system_id = xr.get_system(instance=self.instance, get_info=xr.SystemGetInfo(form_factor=self.form_factor))
        self.begin()
        self.session = xr.create_session(instance=self.instance, create_info=xr.SessionCreateInfo(system_id=self.system_id, next=self.graphics.graphics_binding.pointer))
        self.space = xr.create_reference_space(session=self.session, create_info=self._reference_space_create_info)
        self.default_action_set = xr.create_action_set(instance=self.instance, create_info=xr.ActionSetCreateInfo(action_set_name="default_action_set", localized_action_set_name="Default Action Set", priority=0))
        self.action_sets = [self.default_action_set]
        form = vr.pick_format(xr.enumerate_swapchain_formats(self.session))
        eye = xr.enumerate_view_configuration_views(instance=self.instance, system_id=self.system_id, view_configuration_type=self.view_configuration_type)[0]
        full = eye.recommended_image_rect_width, eye.recommended_image_rect_height; k = min(1.0, (vr.BASE or 1728) / math.sqrt(full[0] * full[1])); w, h = (max(64, int(n * k) // 16 * 16) for n in full)
        info = xr.SwapchainCreateInfo(array_size=2, format=form, width=w, height=h, mip_count=1, face_count=1, sample_count=1, usage_flags=xr.SwapchainUsageFlags.SAMPLED_BIT | xr.SwapchainUsageFlags.COLOR_ATTACHMENT_BIT)
        chain = SwapchainStruct(xr.create_swapchain(session=self.session, create_info=info), w, h); self.swapchains = [chain]
        images = xr.enumerate_swapchain_images(swapchain=chain.handle, element_type=self.graphics.swapchain_image_type); self.swapchain_image_buffers = [images]
        while glGetError() != GL_NO_ERROR: pass
        self.targets = self.framebuffers([i.image for i in images], w, h); EYES[0] = self.eyes = Eyes(); self.details()
        print("Both eyes at once:", w, "x", h, "of", full, "| images", len(images)); return self

    def framebuffers(self, colours, w, h):
        many = call("glFramebufferTextureMultisampleMultiviewOVR", U, U, U, I, I, I, I)
        depth = int(glGenTextures(1)); glBindTexture(ARRAY, depth); call("glTexStorage3D", U, I, U, I, I, I)(ARRAY, 1, int(GL_DEPTH_COMPONENT24), w, h, 2); glBindTexture(ARRAY, 0); out = []; self.forget = call("glInvalidateFramebuffer", U, I, C.POINTER(U))
        for c in colours:
            f = int(glGenFramebuffers(1)); glBindFramebuffer(GL_FRAMEBUFFER, f)
            for at, tex in ((GL_COLOR_ATTACHMENT0, c), (GL_DEPTH_ATTACHMENT, depth)): many(GL_FRAMEBUFFER, at, tex, 0, 4, 0, 2)
            wrong, state = glGetError(), glCheckFramebufferStatus(GL_FRAMEBUFFER); glBindFramebuffer(GL_FRAMEBUFFER, 0)
            if wrong or state != GL_FRAMEBUFFER_COMPLETE: raise SystemExit(f"This graphics driver refused a picture for both eyes ({wrong:x}, {state:x}).")
            out.append(f)
        return out

    def view_loop(self, frame):
        """Hands out one eye, in the middle; the graphics chip makes two of it."""
        if not frame.should_render: return
        state, views = xr.locate_views(session=self.session, view_locate_info=xr.ViewLocateInfo(view_configuration_type=self.view_configuration_type, display_time=frame.predicted_display_time, space=self.space))
        ok = xr.VIEW_STATE_POSITION_VALID_BIT | xr.VIEW_STATE_ORIENTATION_VALID_BIT
        if state.view_state_flags & ok != ok: return
        chain = self.swapchains[0]; at = xr.acquire_swapchain_image(swapchain=chain.handle, acquire_info=xr.SwapchainImageAcquireInfo())
        xr.wait_swapchain_image(swapchain=chain.handle, wait_info=xr.SwapchainImageWaitInfo(timeout=xr.INFINITE_DURATION))
        cams = [vr.pose_matrix(v.pose) for v in views]; lens = [self.lens(v.fov) for v in views]
        mid = Point(); mid.pose, mid.fov = Point(), views[0].fov; p, q = views[0].pose, views[1].pose
        mid.pose.orientation = p.orientation; mid.pose.position = Point()
        for a in "xyz": setattr(mid.pose.position, a, (getattr(p.position, a) + getattr(q.position, a)) / 2)
        flat = np.linalg.inv(lens[0]); back = vr.pose_matrix(mid.pose) @ flat
        self.eyes.set(0, [l @ vr.rigid_inverse(c) @ back for l, c in zip(lens, cams)]); self.eyes.set(1, [l @ flat for l in lens]); self.eyes.use(0)
        self.graphics.swapchain_framebuffer = self.targets[at]; w, h = (int(n * self.part) // 8 * 8 for n in (chain.width, chain.height))
        glBindFramebuffer(GL_FRAMEBUFFER, self.targets[at]); glViewport(0, 0, w, h); glEnable(GL_MULTISAMPLE)
        yield mid
        self.forget(GL_FRAMEBUFFER, 1, (U * 1)(GL_DEPTH_ATTACHMENT))          # the depth needn't be written out
        glBindFramebuffer(GL_FRAMEBUFFER, 0); glFlush()
        xr.release_swapchain_image(swapchain=chain.handle, release_info=xr.SwapchainImageReleaseInfo())
        layer = xr.CompositionLayerProjection(space=self.space); out = tuple(xr.CompositionLayerProjectionView() for _ in views)
        for n, (o, v) in enumerate(zip(out, views)):
            o.pose, o.fov = v.pose, v.fov; o.sub_image.swapchain = chain.handle; o.sub_image.image_array_index = n
            o.sub_image.image_rect.offset[:] = [0, 0]; o.sub_image.image_rect.extent[:] = [w, h]
        layer.views = out; self.render_layers.append(C.byref(layer))

    @staticmethod
    def lens(f, n=.05): return R.frustum(n * math.tan(f.angle_left), n * math.tan(f.angle_right), n * math.tan(f.angle_down), n * math.tan(f.angle_up), n, 130)
