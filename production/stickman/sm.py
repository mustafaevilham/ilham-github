"""Stickman toolkit for Blender (bpy): flat ink-style materials, rigged stick figures,
procedural poses, props and camera shots. Rendered with Cycles (CPU, headless)."""
import bpy, math, random
from mathutils import Vector

FPS = 120
KEY_STEP = 6            # keyframe every 6 frames (20 keys/s), Bezier between -> smooth 120 fps
PI = math.pi

# ------------------------------------------------------------------ materials
_mats = {}


def mat(rgb, name=None, strength=1.0):
    key = (tuple(round(c, 3) for c in rgb), strength)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name or f"m{len(_mats)}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*rgb, 1)
    e.inputs[1].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    _mats[key] = m
    return m


def outline_mat():
    if "outline" in _mats:
        return _mats["outline"]
    m = bpy.data.materials.new("outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ink = nt.nodes.new("ShaderNodeEmission")
    ink.inputs[0].default_value = (0.02, 0.02, 0.02, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    nt.links.new(ink.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs[0])
    _mats["outline"] = m
    return m


INK = (0.02, 0.02, 0.02)


def outline(obj, thick=0.03):
    """Inverted-hull ink outline."""
    obj.data.materials.append(outline_mat())
    md = obj.modifiers.new("ol", "SOLIDIFY")
    md.thickness = thick
    md.offset = 1
    md.use_flip_normals = True
    md.material_offset = len(obj.data.materials) - 1
    return obj


# ------------------------------------------------------------------ scene setup
def reset(frames, sky=(0.55, 0.72, 0.9), res=(1280, 720), samples=4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 0
    s.cycles.transparent_max_bounces = 6
    s.cycles.use_adaptive_sampling = False
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = res
    s.render.fps = FPS
    s.frame_start, s.frame_end = 1, frames
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    return s


def sky_color(rgb_by_time):
    """Animate world color: list of (t, rgb)."""
    bg = bpy.context.scene.world.node_tree.nodes["Background"].inputs[0]
    for t, rgb in rgb_by_time:
        bg.default_value = (*rgb, 1)
        bg.keyframe_insert("default_value", frame=f(t))


def f(t):
    return 1 + round(t * FPS)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


def _mesh_obj(op, color, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), parent=None, ol=None, **kw):
    op(location=(0, 0, 0), **kw)
    o = bpy.context.object
    o.data.materials.append(mat(color))
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    if parent:
        o.parent = parent
    if ol:
        outline(o, ol)
    return o


def box(color, loc, size, rot=(0, 0, 0), parent=None, ol=0.03):
    return _mesh_obj(bpy.ops.mesh.primitive_cube_add, color, loc, rot,
                     (size[0] / 2, size[1] / 2, size[2] / 2), parent, ol, size=1 if False else 2)


def sphere(color, loc, r, scale=(1, 1, 1), parent=None, ol=None, seg=24):
    o = _mesh_obj(bpy.ops.mesh.primitive_uv_sphere_add, color, loc, (0, 0, 0), scale, parent, ol,
                  radius=r, segments=seg, ring_count=seg // 2)
    bpy.ops.object.shade_smooth()
    return o


def cyl(color, loc, r, depth, rot=(0, 0, 0), parent=None, ol=None, verts=12):
    return _mesh_obj(bpy.ops.mesh.primitive_cylinder_add, color, loc, rot, (1, 1, 1), parent, ol,
                     radius=r, depth=depth, vertices=verts)


def cone(color, loc, r1, r2, depth, rot=(0, 0, 0), parent=None, ol=None, verts=16):
    return _mesh_obj(bpy.ops.mesh.primitive_cone_add, color, loc, rot, (1, 1, 1), parent, ol,
                     radius1=r1, radius2=r2, depth=depth, vertices=verts)


def plane(color, loc, size, rot=(0, 0, 0), parent=None):
    return _mesh_obj(bpy.ops.mesh.primitive_plane_add, color, loc, rot,
                     (size[0] / 2, size[1] / 2, 1), parent, None, size=2)


def limb(color, length, r, parent, loc=(0, 0, 0)):
    """Cylinder hanging down (-Z) from its origin."""
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=length, vertices=10, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.z -= length / 2
    o.data.materials.append(mat(color))
    o.parent = parent
    o.location = loc
    j = sphere(color, (0, 0, -length), r, parent=o, seg=10)  # round joint cap
    return o


def text(body, loc, size, color=(1, 1, 1), rot=(PI / 2, 0, 0), extrude=0.02):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.data.body = body
    o.data.size = size
    o.data.align_x = "CENTER"
    o.data.extrude = extrude
    o.data.materials.append(mat(color))
    try:
        outline(o, 0.06)
    except Exception:
        pass
    return o


def show(obj, t_on=None, t_off=None, initial=None):
    """Visibility via scale keyframes (instant)."""
    s = obj.scale.copy()
    if initial is None:
        initial = t_on is None
    obj.scale = s if initial else (0, 0, 0)
    obj.keyframe_insert("scale", frame=1)
    if t_on is not None:
        obj.scale = (0, 0, 0)
        obj.keyframe_insert("scale", frame=max(1, f(t_on) - 1))
        obj.scale = s
        obj.keyframe_insert("scale", frame=f(t_on))
    if t_off is not None:
        obj.scale = s
        obj.keyframe_insert("scale", frame=max(1, f(t_off) - 1))
        obj.scale = (0, 0, 0)
        obj.keyframe_insert("scale", frame=f(t_off))
    obj.scale = s
    for fc in _fcurves(obj):
        if fc.data_path == "scale":
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


def _fcurves(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    try:  # Blender 5 layered actions
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
    except AttributeError:
        pass
    return out


def move(obj, keys, attr="location", interp=None):
    """keys: list of (t, value)."""
    for t, v in keys:
        setattr(obj, attr, v)
        obj.keyframe_insert(attr, frame=f(t))
    if interp:
        for fc in _fcurves(obj):
            if fc.data_path == attr:
                for k in fc.keyframe_points:
                    k.interpolation = interp


# ------------------------------------------------------------------ stick figure
SKIN = (0.98, 0.96, 0.9)

POSE_KEYS = ["spine", "neck", "neck_turn", "sh_l", "sh_r", "ab_l", "ab_r", "el_l", "el_r",
             "hip_l", "hip_r", "kn_l", "kn_r", "dz", "pitch", "mouth"]


def P(**kw):
    p = {k: 0.0 for k in POSE_KEYS}
    p.update(kw)
    return p


class Stick:
    def __init__(self, name, loc=(0, 0, 0), face=0.0, scale=1.0, hat=None, beard=False,
                 staff=False, shirt=None, color=INK):
        self.name, self.scale, self.color = name, scale, color
        self.base = Vector(loc)
        self.face0 = face
        self.root = empty(name, (loc[0], loc[1], 0.92 * scale))
        self.root.scale = (scale,) * 3
        self.root.rotation_euler = (0, 0, face)
        r = 0.045
        self.spine = empty(name + "_spine", parent=self.root)
        limb(color, 0.6, r, self.spine)
        self.spine.children[0].rotation_euler = (PI, 0, 0)        # torso points up
        self.chest = empty(name + "_chest", (0, 0, 0.6), parent=self.spine)
        self.neck = empty(name + "_neck", (0, 0, 0.0), parent=self.chest)
        n = limb(color, 0.1, r, self.neck)
        n.rotation_euler = (PI, 0, 0)
        self.head = sphere(SKIN, (0, 0, 0.27), 0.17, parent=self.neck, ol=0.035)
        # face (front = -Y)
        for x in (-0.06, 0.06):
            sphere(INK, (x, -0.155, 0.03), 0.022, parent=self.head, seg=8)
        self.mouth = sphere(INK, (0, -0.16, -0.06), 0.04, scale=(1, 0.4, 0.25), parent=self.head, seg=10)
        self.sh, self.el = {}, {}
        for side, x in (("l", 0.03), ("r", -0.03)):
            sh = empty(f"{name}_sh_{side}", (x, 0, -0.02), parent=self.chest)
            limb(color, 0.33, r, sh)
            el = empty(f"{name}_el_{side}", (0, 0, -0.33), parent=sh)
            limb(color, 0.31, r, el)
            self.sh[side], self.el[side] = sh, el
        self.hand_r = empty(name + "_hand_r", (0, 0, -0.33), parent=self.el["r"])
        self.hand_l = empty(name + "_hand_l", (0, 0, -0.33), parent=self.el["l"])
        self.hip, self.kn = {}, {}
        for side, x in (("l", 0.05), ("r", -0.05)):
            hp = empty(f"{name}_hip_{side}", (x, 0, 0), parent=self.root)
            limb(color, 0.46, r, hp)
            kn = empty(f"{name}_kn_{side}", (0, 0, -0.46), parent=hp)
            limb(color, 0.46, r, kn)
            self.hip[side], self.kn[side] = hp, kn
        if hat == "cap":
            sphere((0.45, 0.28, 0.15), (0, 0, 0.09), 0.16, scale=(1, 1, 0.6), parent=self.head, ol=0.02)
        elif hat == "turban":
            sphere((1, 1, 1), (0, 0, 0.12), 0.17, scale=(1.1, 1.1, 0.75), parent=self.head, ol=0.025)
        elif hat == "straw":
            cyl((0.9, 0.78, 0.4), (0, 0, 0.13), 0.3, 0.02, parent=self.head, ol=0.015)
            cone((0.9, 0.78, 0.4), (0, 0, 0.2), 0.15, 0.04, 0.13, parent=self.head, ol=0.015)
        elif hat == "scarf":
            sphere((0.55, 0.35, 0.6), (0, 0.02, 0.05), 0.185, scale=(1, 1, 1.05), parent=self.head, ol=0.02)
        elif hat == "scarf2":
            sphere((0.2, 0.5, 0.45), (0, 0.02, 0.05), 0.185, scale=(1, 1, 1.05), parent=self.head, ol=0.02)
        if beard:
            cone((1, 1, 1), (0, -0.09, -0.2), 0.11, 0.02, 0.28, rot=(PI + 0.25, 0, 0), parent=self.head, ol=0.015)
        if shirt:
            cone(shirt, (0, 0, -0.3), 0.07, 0.15, 0.45, parent=self.chest, ol=0.015)
        self.staff = None
        if staff:
            self.staff = cyl((0.5, 0.33, 0.18), (0, 0, -0.05), 0.025, 1.6, parent=self.hand_r, ol=0.01)
        # fake contact shadow
        self.shadow = cyl((0, 0, 0), (loc[0], loc[1], 0.006), 0.32 * scale, 0.004, verts=24)
        self.shadow.data.materials.clear()
        self.shadow.data.materials.append(mat((0.0, 0.0, 0.0)))
        self.shadow.scale = (1, 0.55, 1)
        self.z0 = 0.0       # extra height (e.g. standing on a roof)
        self.track = []     # (t0, t1, fn) pose functions
        self.path = []      # (t, (x, y), face)

    # timeline -------------------------------------------------------------
    def act(self, t0, t1, fn):
        self.track.append((t0, t1, fn))
        return self

    def at(self, t, x, y, face=None):
        self.path.append((t, (x, y), face))
        return self

    def _pose(self, t):
        active = [(a, b, fn) for a, b, fn in self.track if a <= t <= b]
        if not active:
            prev = [x for x in self.track if x[1] < t]
            if prev:
                a, b, fn = max(prev, key=lambda x: x[1])
                return fn(b)
            return STAND(t)
        a, b, fn = active[-1]
        p = fn(t)
        # cross-fade from previous action
        blend = 0.35
        prev = [x for x in self.track if x[1] <= a + 1e-6 and x is not active[-1] and x[1] > a - blend]
        if t - a < blend:
            q = prev[-1][2](prev[-1][1]) if prev else STAND(t)
            k = smooth((t - a) / blend)
            p = {kk: q[kk] * (1 - k) + p[kk] * k for kk in POSE_KEYS}
        return p

    def _where(self, t):
        if not self.path:
            return (self.base.x, self.base.y), self.face0
        pts = sorted(self.path, key=lambda x: x[0])
        if t <= pts[0][0]:
            return pts[0][1], (pts[0][2] if pts[0][2] is not None else self.face0)
        for (ta, pa, fa), (tb, pb, fb) in zip(pts, pts[1:]):
            if ta <= t <= tb:
                k = (t - ta) / (tb - ta) if tb > ta else 1
                x = pa[0] + (pb[0] - pa[0]) * k
                y = pa[1] + (pb[1] - pa[1]) * k
                if fb is not None:
                    face = fb
                elif (pb[0], pb[1]) != (pa[0], pa[1]):
                    face = math.atan2(pb[0] - pa[0], -(pb[1] - pa[1]))
                else:
                    face = fa if fa is not None else self.face0
                return (x, y), face
        last = pts[-1]
        return last[1], (last[2] if last[2] is not None else self._last_face(pts))

    def _last_face(self, pts):
        for (ta, pa, fa), (tb, pb, fb) in reversed(list(zip(pts, pts[1:]))):
            if fb is not None:
                return fb
            if pa != pb:
                return math.atan2(pb[0] - pa[0], -(pb[1] - pa[1]))
        return self.face0

    def bake(self, frames):
        last_face = None
        for fr in list(range(1, frames + 1, KEY_STEP)) + [frames]:
            t = (fr - 1) / FPS
            p = self._pose(t)
            (x, y), face = self._where(t)
            if last_face is not None:     # unwrap so turns take the short way
                while face - last_face > PI:
                    face -= 2 * PI
                while face - last_face < -PI:
                    face += 2 * PI
            last_face = face
            s = self.scale
            self.root.location = (x, y, self.z0 + (0.92 + p["dz"]) * s)
            self.root.rotation_euler = (p["pitch"], 0, face)
            self.spine.rotation_euler = (-p["spine"], 0, 0)
            self.neck.rotation_euler = (-p["neck"], 0, p["neck_turn"])
            self.sh["l"].rotation_euler = (-p["sh_l"], -p["ab_l"], 0)
            self.sh["r"].rotation_euler = (-p["sh_r"], p["ab_r"], 0)
            self.el["l"].rotation_euler = (-p["el_l"], 0, 0)
            self.el["r"].rotation_euler = (-p["el_r"], 0, 0)
            self.hip["l"].rotation_euler = (-p["hip_l"], 0, 0)
            self.hip["r"].rotation_euler = (-p["hip_r"], 0, 0)
            self.kn["l"].rotation_euler = (p["kn_l"], 0, 0)
            self.kn["r"].rotation_euler = (p["kn_r"], 0, 0)
            self.mouth.scale = (1, 0.4, 0.25 + p["mouth"])
            self.shadow.location = (x, y, 0.006)
            self.shadow.scale = (1, 0.55, 1) if p["pitch"] == 0 else (1.6, 0.9, 1)
            for o, a in ((self.root, "location"), (self.root, "rotation_euler"), (self.spine, "rotation_euler"),
                         (self.neck, "rotation_euler"), (self.sh["l"], "rotation_euler"),
                         (self.sh["r"], "rotation_euler"), (self.el["l"], "rotation_euler"),
                         (self.el["r"], "rotation_euler"), (self.hip["l"], "rotation_euler"),
                         (self.hip["r"], "rotation_euler"), (self.kn["l"], "rotation_euler"),
                         (self.kn["r"], "rotation_euler"), (self.mouth, "scale"), (self.shadow, "location"),
                         (self.shadow, "scale")):
                o.keyframe_insert(a, frame=fr)


def smooth(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


# ------------------------------------------------------------------ poses (functions of t)
def breathe(t):
    return 0.03 * math.sin(t * 2.2)


def STAND(t):
    b = breathe(t)
    return P(spine=0.02 + b * 0.3, sh_l=0.05, sh_r=0.05, ab_l=0.12 + b, ab_r=0.12 + b, el_l=0.15, el_r=0.15)


def stand_old(t):
    p = STAND(t)
    p.update(spine=0.32, neck=-0.2, el_l=0.3, el_r=0.3, kn_l=0.12, kn_r=0.12, hip_l=0.08, hip_r=0.08, dz=-0.03)
    return p


def walk(speed=1.0, old=False, run=False):
    def fn(t):
        fq = (1.4 if run else 0.9) * speed
        ph = 2 * PI * fq * t
        amp = 0.75 if run else (0.32 if old else 0.45)
        s = math.sin(ph)
        p = P(hip_l=amp * s, hip_r=-amp * s,
              kn_l=(1.3 if run else 0.55) * max(0, math.sin(ph - 1.2)),
              kn_r=(1.3 if run else 0.55) * max(0, math.sin(ph + PI - 1.2)),
              sh_l=-amp * 0.7 * s, sh_r=amp * 0.7 * s, el_l=1.4 if run else 0.25, el_r=1.4 if run else 0.25,
              ab_l=0.1, ab_r=0.1, spine=0.25 if run else 0.05,
              dz=-0.03 + (0.04 if run else 0.025) * abs(math.cos(ph)))
        if old:
            p.update(spine=0.32, neck=-0.2)
        return p
    return fn


def talk(amp_fn=None, lively=1.0):
    def fn(t):
        a = amp_fn(t) if amp_fn else 0.5 + 0.5 * math.sin(t * 9) * math.sin(t * 3.1)
        p = STAND(t)
        p.update(sh_r=0.6 + 0.35 * lively * math.sin(t * 1.7), el_r=1.3 + 0.3 * math.sin(t * 2.3),
                 ab_r=0.2, neck=0.06 * math.sin(t * 2.9) + 0.05 * a, mouth=0.5 * a,
                 sh_l=0.25 + 0.15 * lively * math.sin(t * 1.3 + 1), el_l=0.9)
        return p
    return fn


def sit_chair(base=None):
    def fn(t):
        p = (base or STAND)(t)
        p.update(hip_l=1.55, hip_r=1.55, kn_l=1.55, kn_r=1.55, dz=-0.42)
        return p
    return fn


def sit_floor(t):
    b = breathe(t)
    return P(spine=0.12 + b, hip_l=1.45, hip_r=1.45, kn_l=2.7, kn_r=2.7, dz=-0.78,
             sh_l=0.5, sh_r=0.5, el_l=0.9, el_r=0.9, ab_l=0.25, ab_r=0.25)


def pray_sit(t):
    """Seated, hands raised in dua; slow bow."""
    p = sit_floor(t)
    p.update(sh_l=0.95, sh_r=0.95, el_l=1.3, el_r=1.3, ab_l=0.15, ab_r=0.15,
             neck=0.25, spine=0.2 + 0.05 * math.sin(t * 0.8))
    return p


def bow_pray(t):
    """Prostration cycle for rows in the mosque."""
    k = 0.5 - 0.5 * math.cos(t * 0.9)
    p = sit_floor(t)
    p.update(spine=0.15 + 1.1 * k, sh_l=0.4 + 1.6 * k, sh_r=0.4 + 1.6 * k, el_l=0.3, el_r=0.3, neck=0.1)
    return p


def kneel(t):
    p = STAND(t)
    p.update(hip_l=0.05, hip_r=0.05, kn_l=1.57, kn_r=1.57, dz=-0.44, spine=0.15)
    return p


def lie(hand_up=True):
    def fn(t):
        return P(pitch=-PI / 2, dz=-0.8, sh_r=1.3 if hand_up else 0.2, el_r=0.5 if hand_up else 0.2,
                 sh_l=1.6, el_l=2.3, ab_l=0.3, neck=-0.1)
    return fn


def bend(t):
    p = STAND(t)
    p.update(spine=1.1, sh_r=1.2, sh_l=0.9, el_r=0.1, kn_l=0.5, kn_r=0.5, hip_l=0.45, hip_r=0.45, dz=-0.07)
    return p


def raise_stone(t):
    p = stand_old(t)
    p.update(sh_r=2.9, el_r=0.4, ab_r=0.1, spine=0.1, neck=-0.1)
    return p


def throw(t0):
    def fn(t):
        k = smooth((t - t0) / 0.5)
        p = STAND(t)
        p.update(sh_r=2.6 * (1 - k) - 0.6 + 2.4 * k, el_r=0.6 * (1 - k), spine=0.3 * k, hip_l=0.3, kn_r=0.2)
        return p
    return fn


def point(t):
    p = STAND(t)
    p.update(sh_r=1.5, el_r=0.05, ab_r=0.1, neck=-0.05, sh_l=0.9 + 0.1 * math.sin(t * 6), el_l=1.0)
    return p


def mock(t):
    p = STAND(t)
    j = abs(math.sin(t * 7))
    p.update(sh_r=1.4 + 0.2 * math.sin(t * 9), el_r=0.1, sh_l=1.9, el_l=2.2, dz=0.06 * j,
             kn_l=0.3 * j, kn_r=0.3 * j, mouth=0.6 * j, spine=-0.1)
    return p


def shrug(t):
    p = STAND(t)
    k = 0.5 + 0.5 * math.sin(t * 2.5)
    p.update(sh_l=0.35, sh_r=0.35, el_l=1.4, el_r=1.4, ab_l=0.9 + 0.2 * k, ab_r=0.9 + 0.2 * k, neck=0.08 * k)
    return p


def laugh(t):
    p = STAND(t)
    j = abs(math.sin(t * 8))
    p.update(spine=0.25 + 0.15 * j, sh_l=0.6, sh_r=0.6, el_l=1.6, el_r=1.6, mouth=0.8 * j, neck=-0.2)
    return p


def cry(t):
    p = STAND(t)
    p.update(sh_l=2.0, sh_r=2.0, el_l=2.4, el_r=2.4, ab_l=-0.15, ab_r=-0.15, neck=0.4,
             spine=0.2 + 0.03 * math.sin(t * 9))
    return p


def look_up(t):
    p = STAND(t)
    p.update(neck=-0.6, spine=-0.05)
    return p


def read_book(t):
    p = STAND(t)
    p.update(sh_l=0.75, sh_r=0.75, el_l=1.15, el_r=1.15, ab_l=-0.05, ab_r=-0.05, neck=0.4,
             spine=0.05 + 0.01 * math.sin(t))
    return p


def hold_out(t):
    p = STAND(t)
    p.update(sh_r=1.25, el_r=0.2, sh_l=0.2)
    return p


def give_coin(t):
    p = STAND(t)
    p.update(sh_r=1.2, el_r=0.4, spine=0.15)
    return p


def hammer(t):
    p = kneel(t)
    p.update(sh_r=1.4 + 0.6 * abs(math.sin(t * 6)), el_r=1.0, sh_l=1.0, el_l=0.6, spine=0.4)
    return p


def place_low(t):
    p = bend(t)
    p.update(sh_l=1.2, el_l=0.1)
    return p


def hand_on_head(t):
    p = stand_old(t)
    p.update(sh_r=2.3, el_r=2.0, ab_r=-0.2, neck=0.3, spine=0.35)
    return p


def thanks(t):
    p = kneel(t)
    p.update(sh_l=1.9, sh_r=1.9, el_l=0.5, el_r=0.5, neck=-0.45, ab_l=0.6, ab_r=0.6)
    return p


def jump_joy(t):
    p = STAND(t)
    j = abs(math.sin(t * 6))
    p.update(dz=0.2 * j, sh_l=2.8, sh_r=2.8, ab_l=0.4, ab_r=0.4, kn_l=0.4 * j, kn_r=0.4 * j, mouth=0.5)
    return p


def wave_away(t):
    p = stand_old(t)
    p.update(sh_r=1.0, el_r=1.4, ab_r=0.4 + 0.3 * math.sin(t * 7), neck_turn=0.6)
    return p


def sad_head(t):
    p = stand_old(t)
    p.update(neck=0.45, spine=0.4)
    return p


def staff_walk(speed=0.7):
    w = walk(speed, old=True)

    def fn(t):
        p = w(t)
        p.update(sh_r=0.55 + 0.1 * math.sin(t * 3), el_r=0.9)
        return p
    return fn


def staff_stand(t):
    p = stand_old(t)
    p.update(sh_r=0.55, el_r=0.9)
    return p


def dervish_speak(t):
    p = staff_stand(t)
    p.update(neck=-0.55, spine=0.05, sh_l=1.6 + 0.2 * math.sin(t * 1.5), el_l=0.2, ab_l=0.2,
             mouth=0.35 + 0.3 * abs(math.sin(t * 7)))
    return p


def ask(t):
    p = STAND(t)
    p.update(neck=-0.3, sh_r=0.6, el_r=1.4, mouth=0.4 * abs(math.sin(t * 6)))
    return p


# ------------------------------------------------------------------ props
SAND = (0.86, 0.76, 0.56)
WALLC = (0.9, 0.79, 0.6)
WOOD = (0.45, 0.28, 0.15)
GREEN = (0.35, 0.6, 0.3)


def ground(color=SAND, size=400):
    g = plane(color, (0, 0, 0), (size, size))
    return g


def house(x, y, w=4, d=3.5, h=2.8, rot=0.0, color=WALLC, door_open=0.0, broken=False, crooked=0.0,
          shutters=False):
    root = empty("house", (x, y, 0))
    root.rotation_euler = (0, crooked, rot)
    box(color, (0, 0, h / 2), (w, d, h), parent=root)
    box((0.75, 0.6, 0.42), (0, 0, h + 0.12), (w + 0.4, d + 0.4, 0.24), parent=root)
    door_pivot = empty("door", (-0.45, -d / 2 - 0.03, 0), parent=root)
    box(WOOD, (0.45, 0, 0.95), (0.9, 0.06, 1.9), parent=door_pivot, ol=0.02)
    door_pivot.rotation_euler = (0, 0, -door_open)
    box((0.08, 0.06, 0.05), (0, -d / 2 + 0.02, 0.95), (0.95, 0.04, 1.95), parent=root, ol=None)   # dark doorway
    wins = []
    for wx in (-w / 2 + 0.75, w / 2 - 0.75):
        if abs(wx) < 0.9:
            continue
        box((0.15, 0.18, 0.28), (wx, -d / 2 - 0.01, 1.6), (0.7, 0.04, 0.6), parent=root, ol=0.02)
        if broken and wx > 0:
            for sx, sz, rr in ((0.1, 0.1, 0.5), (-0.15, -0.1, -0.3)):
                box((0.85, 0.9, 0.95), (wx + sx, -d / 2 - 0.04, 1.6 + sz), (0.25, 0.02, 0.06), rot=(0, rr, 0),
                    parent=root, ol=None)
        if shutters:
            for side in (-1, 1):
                pv = empty("shut", (wx + side * 0.37, -d / 2 - 0.05, 1.6), parent=root)
                box((0.3, 0.45, 0.6), (-side * 0.18, 0, 0), (0.36, 0.04, 0.66), parent=pv, ol=0.015)
                pv.rotation_euler = (0, 0, side * 1.9)
                wins.append((pv, side))
    return root, door_pivot, wins


def close_shutters(wins, t):
    for pv, side in wins:
        move(pv, [(t, (0, 0, side * 1.9)), (t + 0.5, (0, 0, 0))], "rotation_euler")


def tree(x, y, h=5.0, kind="poplar"):
    cyl(WOOD, (x, y, h * 0.25), 0.12, h * 0.5, ol=0.02)
    if kind == "poplar":
        sphere(GREEN, (x, y, h * 0.65), 0.8, scale=(0.8, 0.8, 2.4), ol=0.04, seg=16)
    else:
        sphere(GREEN, (x, y, h * 0.6), 1.5, scale=(1, 1, 0.85), ol=0.04, seg=16)


def mountains(color=(0.62, 0.6, 0.72), dist=140, n=9, seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        x = -dist + i * (2 * dist / (n - 1)) + rnd.uniform(-10, 10)
        h = rnd.uniform(25, 45)
        cone(color, (x, dist * 0.8, h / 2 - 2), rnd.uniform(25, 40), 0, h, verts=5, ol=None)


def sun(loc, r=4, color=(1, 0.9, 0.6)):
    return sphere(color, loc, r, seg=24)


def stars(n=120, seed=1, dist=120):
    rnd = random.Random(seed)
    for _ in range(n):
        sphere((1, 1, 0.9), (rnd.uniform(-dist, dist), dist * 0.9, rnd.uniform(15, 70)), rnd.uniform(0.1, 0.3),
               seg=6)


def wall(x, y, length, h=1.3, rot=0.0):
    return box(WALLC, (x, y, h / 2), (length, 0.35, h), rot=(0, 0, rot))


def stone(loc, r=0.1):
    return sphere((0.55, 0.55, 0.55), loc, r, ol=0.015, seg=10)


def mat_rug(x, y, rot=0.0):
    box((0.6, 0.12, 0.12), (x, y, 0.02), (0.9, 2.0, 0.03), rot=(0, 0, rot), ol=0.01)
    box((0.9, 0.75, 0.3), (x, y, 0.035), (0.6, 1.6, 0.02), rot=(0, 0, rot), ol=None)


def mosque(x, y, s=1.0):
    root = empty("mosque", (x, y, 0))
    root.scale = (s, s, s)
    box((0.95, 0.92, 0.85), (0, 0, 2.5), (8, 6, 5), parent=root)
    sphere((0.25, 0.55, 0.7), (0, 0, 5), 2.6, scale=(1, 1, 0.9), parent=root, ol=0.05)
    cyl((0.95, 0.92, 0.85), (4.8, 0, 4.5), 0.5, 9, parent=root, ol=0.04)
    cone((0.25, 0.55, 0.7), (4.8, 0, 9.5), 0.65, 0, 1.2, parent=root, ol=0.03)
    box((0.3, 0.2, 0.12), (0, -3.02, 1.4), (1.6, 0.05, 2.8), parent=root, ol=0.02)
    return root


def stall(x, y, canopy=(0.8, 0.25, 0.2)):
    for dx in (-1, 1):
        for dy in (-0.6, 0.6):
            cyl(WOOD, (x + dx, y + dy, 1.1), 0.05, 2.2, ol=0.01)
    box(canopy, (x, y, 2.25), (2.4, 1.6, 0.12), ol=0.02)
    box(WOOD, (x, y - 0.3, 0.9), (2.1, 0.8, 0.1), ol=0.02)
    for i in range(5):
        sphere((random.uniform(0.6, 1), random.uniform(0.3, 0.8), 0.1), (x - 0.8 + i * 0.4, y - 0.3, 1.05),
               0.15, seg=10)


def tombstone(x, y, h=0.9):
    box((0.7, 0.7, 0.72), (x, y, h / 2), (0.5, 0.15, h), ol=0.02)
    box((0.55, 0.45, 0.3), (x, y - 0.9, 0.08), (0.8, 1.6, 0.16), ol=0.015)


def sack(x, y, color=(0.95, 0.9, 0.8), s=1.0):
    root = empty("sack", (x, y, 0))
    sphere(color, (0, 0, 0.3 * s), 0.3 * s, scale=(1, 0.8, 1.2), parent=root, ol=0.02, seg=12)
    sphere(color, (0, 0, 0.68 * s), 0.1 * s, parent=root, ol=0.015, seg=8)
    return root


def coin(loc, parent=None):
    return cyl((1, 0.8, 0.15), loc, 0.06, 0.015, rot=(PI / 2, 0, 0), parent=parent, ol=0.008, verts=16)


def letter(loc, rot=(0, 0, 0), parent=None):
    return box((1, 1, 0.97), loc, (0.3, 0.02, 0.2), rot=rot, parent=parent, ol=0.008)


def book(parent=None, loc=(0, 0, 0), open_=False):
    root = empty("book", loc, parent=parent)
    if open_:
        box((0.5, 0.3, 0.15), (0, 0, 0), (0.44, 0.3, 0.03), parent=root, ol=0.01)
        box((1, 0.97, 0.88), (0, 0, 0.02), (0.4, 0.27, 0.02), parent=root, ol=0.008)
    else:
        box((0.5, 0.3, 0.15), (0, 0, 0), (0.22, 0.3, 0.05), parent=root, ol=0.01)
    return root


def cow(x, y, rot=0.0, color=(0.55, 0.35, 0.2)):
    root = empty("cow", (x, y, 0))
    root.rotation_euler = (0, 0, rot)
    sphere(color, (0, 0, 1.0), 0.5, scale=(1.7, 0.85, 0.8), parent=root, ol=0.03, seg=16)
    sphere(color, (-0.95, 0, 1.25), 0.25, scale=(1.2, 0.9, 1), parent=root, ol=0.02, seg=12)
    for hx in (-0.15, 0.15):
        cone((0.95, 0.95, 0.9), (-1.0, hx * 1.2, 1.5), 0.04, 0.0, 0.18, parent=root, ol=None)
    for lx in (-0.55, 0.55):
        for ly in (-0.22, 0.22):
            cyl(INK, (lx, ly, 0.35), 0.04, 0.7, parent=root)
    sphere((0.98, 0.98, 0.95), (0.2, -0.38, 1.1), 0.15, parent=root, seg=8)
    return root


def sheep(x, y):
    root = empty("sheep", (x, y, 0))
    sphere((0.97, 0.97, 0.94), (0, 0, 0.55), 0.35, scale=(1.4, 1, 0.9), parent=root, ol=0.02, seg=12)
    sphere(INK, (-0.5, 0, 0.7), 0.13, parent=root, seg=8)
    for lx in (-0.25, 0.25):
        for ly in (-0.12, 0.12):
            cyl(INK, (lx, ly, 0.2), 0.03, 0.4, parent=root)
    return root


def rose(loc, parent=None, dry=False):
    root = empty("rose", loc, parent=parent)
    cyl((0.2, 0.5, 0.2) if not dry else (0.4, 0.35, 0.2), (0, 0, 0.12), 0.012, 0.25, parent=root)
    sphere((0.85, 0.05, 0.1) if not dry else (0.5, 0.12, 0.12), (0, 0, 0.27), 0.06, scale=(1, 1, 1.2),
           parent=root, ol=0.01, seg=12)
    return root


def ladder(x, y, h=3.2, rot=0.0, lean=0.25):
    root = empty("ladder", (x, y, 0))
    root.rotation_euler = (lean, 0, rot)
    for dx in (-0.25, 0.25):
        cyl(WOOD, (dx, 0, h / 2), 0.035, h, parent=root)
    for i in range(1, int(h / 0.35)):
        cyl(WOOD, (0, 0, i * 0.35), 0.025, 0.5, rot=(0, PI / 2, 0), parent=root)
    return root


def lamp(x, y, z):
    cyl((0.25, 0.2, 0.1), (x, y, z + 0.02), 0.12, 0.04, ol=0.01)
    cyl((0.25, 0.2, 0.1), (x, y, z + 0.25), 0.02, 0.45, ol=0.01)
    glow = sphere((1, 0.95, 0.75), (x, y, z + 0.47), 0.08, seg=16)
    cone((0.95, 0.62, 0.25), (x, y, z + 0.55), 0.22, 0.1, 0.22, ol=0.012)       # lampshade
    return glow


# ------------------------------------------------------------------ camera
class Cam:
    def __init__(self, lens=35):
        cd = bpy.data.cameras.new("cam")
        cd.lens = lens
        self.lens = lens
        cd.clip_end = 1000
        self.cam = link(bpy.data.objects.new("cam", cd))
        self.tgt = empty("cam_tgt")
        c = self.cam.constraints.new("TRACK_TO")
        c.target = self.tgt
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
        bpy.context.scene.camera = self.cam
        self.shots = []

    def shot(self, t0, t1, cam_from, cam_to, tgt_from, tgt_to, ease=True, lens=None):
        self.shots.append((t0, t1, cam_from, cam_to, tgt_from, tgt_to, ease, lens))

    def bake(self):
        self.shots.sort(key=lambda s: s[0])
        for i, (t0, t1, cf, ct, tf, tt, ease, lens) in enumerate(self.shots):
            for o, a, b in ((self.cam, cf, ct), (self.tgt, tf, tt)):
                o.location = a
                o.keyframe_insert("location", frame=f(t0))
                o.location = b
                o.keyframe_insert("location", frame=max(f(t0) + 1, f(t1) - 1))
            self.cam.data.lens = lens or self.lens
            self.cam.data.keyframe_insert("lens", frame=f(t0))
        # hard cuts between shots, smooth inside a shot
        for o in (self.cam, self.tgt):
            for fc in _fcurves(o):
                pts = sorted(fc.keyframe_points, key=lambda k: k.co.x)
                for j, k in enumerate(pts):
                    k.interpolation = "BEZIER" if j % 2 == 0 else "CONSTANT"
                    k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
        for fc in _fcurves(self.cam.data):
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"
