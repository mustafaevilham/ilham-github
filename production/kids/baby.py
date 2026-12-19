"""A soft, Pixar-like toddler built from smooth primitives: big round head, big glossy eyes,
blue footed onesie with a yellow star. Every moving part hangs on an empty (pivot) so it can
be animated by rotating pivots: root > hips > body > neck > head, shoulders > arms, hips > legs.

build_baby(name, loc) -> dict of pivots: root, body, neck, head, jaw, arm.L/R, fore.L/R,
leg.L/R, lids (eyelid objects), mouth (mouth object), brow.L/R.
Units: metres; the toddler is about 0.85 m tall.
"""
import math

import bpy
from mathutils import Vector, Matrix


def _mat(name, color, rough=0.5, sss=0.0, sheen=0.0, spec=0.5, emit=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.02
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Roughness'].default_value = 0.6
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = 1.0
    return m


def srgb(c):
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


SKIN = srgb((0.98, 0.80, 0.70))
CHEEK = srgb((0.98, 0.62, 0.60))
HAIR = srgb((0.36, 0.22, 0.13))
ONESIE = srgb((0.33, 0.52, 0.80))
STAR = srgb((0.98, 0.82, 0.25))
IRIS = srgb((0.30, 0.17, 0.08))


def _link(ob, coll):
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)


def _pivot(name, parent, loc, coll):
    e = bpy.data.objects.new(name, None)
    coll.objects.link(e)
    e.empty_display_size = 0.05
    e.parent = parent
    e.location = loc
    return e


def _sphere(name, coll, parent, loc, scale, mat, segs=48, rings=24, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1, location=(0, 0, 0))
    ob = bpy.context.object
    ob.name = name
    ob.data.transform(Matrix.LocRotScale(None, Vector(rot).to_track_quat() if False else None, None))
    ob.scale = scale
    ob.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat)
    _link(ob, coll)
    ob.parent = parent
    ob.location = loc
    return ob


def _capsule(name, coll, parent, a, b, r1, r2, mat):
    """a tapered limb from a to b (in the parent's space), rounded ends."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r1, radius2=r2, depth=d.length, location=(0, 0, 0))
    ob = bpy.context.object
    ob.name = name
    ob.data.transform(Matrix.Translation((0, 0, d.length / 2)))
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    sub = ob.modifiers.new('s', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat)
    _link(ob, coll)
    ob.parent = parent
    ob.location = a
    parts = [ob]
    for c, r in ((a, r1), (b, r2)):
        parts.append(_sphere(name + 'j', coll, parent, c, (r, r, r), mat, 32, 16))
    return parts


def _smile(name, coll, parent, loc, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.028, minor_radius=0.0055, major_segments=40, minor_segments=10)
    ob = bpy.context.object
    ob.name = name
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.008], context='VERTS')
    bm.to_mesh(ob.data); bm.free()
    ob.rotation_euler = (math.pi / 2, 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat)
    _link(ob, coll)
    ob.parent = parent
    ob.location = loc
    return ob


def _star(name, coll, parent, loc, size, mat, rot=(math.pi / 2, 0, 0)):
    n = 5
    verts, faces = [(0, 0, 0)], []
    for i in range(2 * n):
        r = size if i % 2 == 0 else size * 0.45
        a = math.pi / 2 + math.pi * i / n
        verts.append((r * math.cos(a), r * math.sin(a), 0))
    for i in range(2 * n):
        faces.append((0, i + 1, (i + 1) % (2 * n) + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    sol = ob.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.008
    me.materials.append(mat)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def build_baby(name='baby', loc=(0, 0, 0), heading=0.0):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    skin = _mat('baby_skin', SKIN, 0.45, sss=0.25)
    cheek = _mat('baby_cheek', CHEEK, 0.5, sss=0.2)
    hair = _mat('baby_hair', HAIR, 0.55, spec=0.3)
    cloth = _mat('baby_onesie', ONESIE, 0.85, sheen=0.6, spec=0.2)
    cuff = _mat('baby_cuff', srgb((0.45, 0.62, 0.86)), 0.9, sheen=0.5, spec=0.2)
    star = _mat('baby_star', STAR, 0.8, sheen=0.4, spec=0.2)
    white = _mat('baby_eyewhite', srgb((0.98, 0.98, 0.97)), 0.12, spec=0.6)
    iris = _mat('baby_iris', IRIS, 0.1, spec=0.7)
    black = _mat('baby_pupil', (0.01, 0.01, 0.01), 0.05, spec=0.8)
    glint = _mat('baby_glint', (1, 1, 1), 0.1, emit=(1, 1, 1))
    mouthm = _mat('baby_mouth', srgb((0.55, 0.22, 0.22)), 0.4)

    R = {}
    root = _pivot(name, None, loc, coll); root.rotation_euler = (0, 0, math.radians(heading)); R['root'] = root
    hips = _pivot(name + '_hips', root, (0, 0, 0.30), coll); R['hips'] = hips
    body = _pivot(name + '_body', hips, (0, 0, 0.0), coll); R['body'] = body
    # torso: a soft egg
    _sphere(name + '_torso', coll, body, (0, 0, 0.10), (0.135, 0.115, 0.17), cloth)
    _sphere(name + '_belly', coll, body, (0, -0.01, 0.03), (0.13, 0.115, 0.11), cloth)
    _star(name + '_star', coll, body, (0, -0.113, 0.125), 0.062, star, rot=(math.radians(84), 0, 0))
    _sphere(name + '_collar', coll, body, (0, 0, 0.255), (0.06, 0.055, 0.02), cuff)
    neck = _pivot(name + '_neck', body, (0, 0, 0.26), coll); R['neck'] = neck
    head = _pivot(name + '_head', neck, (0, 0, 0.02), coll); R['head'] = head
    _sphere(name + '_neckskin', coll, neck, (0, 0, 0.0), (0.045, 0.045, 0.04), skin)
    # head: big and round, a little wider at the cheeks
    _sphere(name + '_skull', coll, head, (0, 0, 0.165), (0.175, 0.165, 0.175), skin, 64, 32)
    _sphere(name + '_jawl', coll, head, (0, -0.02, 0.10), (0.15, 0.14, 0.11), skin)
    for s in (-1, 1):
        _sphere(name + '_cheek', coll, head, (s * 0.085, -0.115, 0.105), (0.045, 0.03, 0.035), cheek)
        _sphere(name + '_ear', coll, head, (s * 0.172, 0.0, 0.16), (0.03, 0.022, 0.045), skin)
    _sphere(name + '_nose', coll, head, (0, -0.158, 0.135), (0.022, 0.016, 0.017), skin)
    # mouth: a small dark smile that opens by scaling (singing)
    smile = _smile(name + '_smile', coll, head, (0, -0.150, 0.098), mouthm)
    R['smile'] = smile
    mouth = _sphere(name + '_mouth', coll, head, (0, -0.146, 0.088), (0.03, 0.014, 0.022), mouthm)
    mouth.scale = (1, 1, 0.001)                      # closed; open it for singing by scaling z
    R['mouth'] = mouth
    # eyes
    lids = []
    for s, side in ((-1, 'R'), (1, 'L')):
        ep = _pivot(f'{name}_eye{side}', head, (s * 0.065, -0.128, 0.175), coll)
        _sphere(name + '_white', coll, ep, (0, 0, 0), (0.048, 0.035, 0.052), white)
        _sphere(name + '_iris', coll, ep, (0, -0.028, -0.002), (0.037, 0.013, 0.041), iris)
        _sphere(name + '_pupil', coll, ep, (0, -0.040, 0.0), (0.018, 0.006, 0.02), black)
        _sphere(name + '_glint', coll, ep, (s * -0.008 + 0.006, -0.047, 0.014), (0.008, 0.003, 0.008), glint)
        lid = _sphere(name + '_lid', coll, ep, (0, -0.003, 0.0), (0.052, 0.04, 0.056), skin)
        lid.scale = (1, 1, 0.001)
        lids.append(lid)
        br = _sphere(name + '_brow', coll, head, (s * 0.07, -0.142, 0.245), (0.03, 0.008, 0.007), hair,
                     rot=(0, s * 0.05, 0))
        R['brow.' + side] = br
    R['lids'] = lids
    # hair: a smooth cap over the top and back, with a soft swept fringe
    _sphere(name + '_haircap', coll, head, (0, 0.012, 0.192), (0.184, 0.178, 0.168), hair, 64, 32)
    for x, z, rx, rz, ry in ((-0.06, 0.295, 0.10, 0.035, -0.25), (0.05, 0.30, 0.10, 0.035, 0.3)):
        _sphere(name + '_fringe', coll, head, (x, -0.095, z), (rx, 0.06, rz), hair, 48, 24, rot=(0.6, ry, 0))
    # arms
    for s, side in ((-1, 'R'), (1, 'L')):
        sh = _pivot(f'{name}_arm{side}', body, (s * 0.145, 0, 0.2), coll)
        sh.rotation_euler = (0, s * -0.22, 0)
        R['arm.' + side] = sh
        _capsule(name + '_upper', coll, sh, (0, 0, 0), (0, 0, -0.12), 0.036, 0.034, cloth)
        el = _pivot(f'{name}_fore{side}', sh, (0, 0, -0.12), coll)
        R['fore.' + side] = el
        _capsule(name + '_lower', coll, el, (0, 0, 0), (0, 0, -0.08), 0.037, 0.035, cloth)
        _sphere(name + '_cuff', coll, el, (0, 0, -0.085), (0.038, 0.038, 0.014), cuff)
        hand = _sphere(name + '_hand', coll, el, (0, -0.005, -0.128), (0.04, 0.03, 0.046), skin)
        _sphere(name + '_thumb', coll, el, (s * -0.02, -0.022, -0.11), (0.012, 0.012, 0.02), skin)
    # legs with footies
    for s, side in ((-1, 'R'), (1, 'L')):
        hp = _pivot(f'{name}_leg{side}', hips, (s * 0.06, 0, 0.0), coll)
        R['leg.' + side] = hp
        _capsule(name + '_thigh', coll, hp, (0, 0, 0), (0, 0, -0.2), 0.058, 0.048, cloth)
        _sphere(name + '_foot', coll, hp, (0, -0.035, -0.26), (0.05, 0.075, 0.04), cloth)
    R['coll'] = coll
    return R


def pose_rest(R):
    for k in ('arm.L', 'arm.R', 'fore.L', 'fore.R', 'leg.L', 'leg.R', 'head', 'neck', 'body', 'hips'):
        pass
