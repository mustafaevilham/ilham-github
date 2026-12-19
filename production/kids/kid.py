"""A more human, Pixar-like toddler (v2).

Body: one continuous smooth mesh grown from a skeleton with Blender's Skin modifier (no
separate balls at the joints), subdivided, rigged with the armature the Skin modifier makes.
Head: a sculpted sphere (fuller lower face and cheeks, a chin, a small nose, soft eye
sockets), real eyeballs with an iris and a glossy cornea, ears, lips, brows and a sculpted
hair cap with swept locks. Fair skin with subsurface scattering, a soft fleece onesie with
a yellow star.

build_kid(name, loc, heading) -> dict: arm (armature object), bones by name, head (head
pivot, child of the neck bone), lids, mouth, smile.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector, noise


def srgb(c):
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mat(name, color, rough=0.5, sss=0.0, sheen=0.0, spec=0.5, coat=0.0, emit=None, bump=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.4, 0.25)
        b.inputs['Subsurface Scale'].default_value = 0.015
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Roughness'].default_value = 0.5
        b.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.03
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = 1.0
    if name == 'kid_skin':
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tint'
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1.0
        mul.inputs['A'].default_value = (*color, 1)
        # where the attribute is missing (the hands) it reads black: use white there
        gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.01
        nt.links.new(at.outputs['Fac'], gt.inputs[0])
        sel = nt.nodes.new('ShaderNodeMix'); sel.data_type = 'RGBA'
        sel.inputs['A'].default_value = (1, 1, 1, 1)
        nt.links.new(gt.outputs[0], sel.inputs['Factor']); nt.links.new(at.outputs['Color'], sel.inputs['B'])
        nt.links.new(sel.outputs['Result'], mul.inputs['B'])
        nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
        b.inputs['Subsurface Weight'].default_value = 0.45
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = bump[0]
        tex.inputs['Detail'].default_value = 6
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump[1]
        bp.inputs['Distance'].default_value = 0.002
        nt.links.new(tex.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def iris_mat(name, color):
    """an iris with a dark limbal ring, radial streaks, a black pupil and a lighter inner ring."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.35
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    # distance from the eye axis (object y is the gaze axis): r = sqrt(x^2 + z^2)
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; L.new(sep.outputs[0], mx.inputs[0]); L.new(sep.outputs[0], mx.inputs[1])
    mz = N.new('ShaderNodeMath'); mz.operation = 'MULTIPLY'; L.new(sep.outputs[2], mz.inputs[0]); L.new(sep.outputs[2], mz.inputs[1])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(mx.outputs[0], ad.inputs[0]); L.new(mz.outputs[0], ad.inputs[1])
    sq = N.new('ShaderNodeMath'); sq.operation = 'SQRT'; L.new(ad.outputs[0], sq.inputs[0])
    nr = N.new('ShaderNodeMath'); nr.operation = 'DIVIDE'; L.new(sq.outputs[0], nr.inputs[0]); nr.inputs[1].default_value = 0.029
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    c = (*color, 1)
    dark = tuple(v * 0.35 for v in color) + (1,)
    light = tuple(min(1, v * 1.7) for v in color) + (1,)
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.005, 0.004, 0.004, 1)
    cr.elements[1].position = 0.38; cr.elements[1].color = (0.005, 0.004, 0.004, 1)
    for pos, col in ((0.42, light), (0.62, c), (0.86, c), (0.97, dark), (1.0, dark)):
        e = cr.elements.new(pos); e.color = col
    L.new(nr.outputs[0], ramp.inputs['Fac'])
    # radial streaks
    wave = N.new('ShaderNodeTexWave'); wave.wave_type = 'RINGS'; wave.inputs['Scale'].default_value = 2.0
    wave.inputs['Distortion'].default_value = 8.0; wave.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], wave.inputs['Vector'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 0.25
    L.new(ramp.outputs['Color'], mix.inputs['A']); L.new(wave.outputs['Color'], mix.inputs['B'])
    L.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m


SKIN = srgb((1.0, 0.86, 0.78))           # fair skin
BLUSH = srgb((1.0, 0.78, 0.74))
LIPS = srgb((0.90, 0.45, 0.45))
HAIR = srgb((0.40, 0.25, 0.14))
ONESIE = srgb((0.30, 0.50, 0.82))
CUFF = srgb((0.40, 0.58, 0.86))
STAR = srgb((1.0, 0.82, 0.22))
EYE = srgb((0.42, 0.26, 0.13))


def _link(ob, coll):
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)


def _smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


def _new_sphere(name, coll, segs=64, rings=32, r=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r)
    ob = bpy.context.object
    ob.name = name
    _link(ob, coll)
    _smooth(ob)
    return ob


def gauss(p, c, s):
    return math.exp(-((p - c).length_squared) / (2 * s * s))


# ----------------------------------------------------------------------------------- body
SKEL = {   # name: (position, skin radius x, radius y) - a chubby toddler
    'pelvis': ((0, 0.0, 0.335), 0.13, 0.11),
    'belly': ((0, -0.012, 0.425), 0.148, 0.128),
    'chest': ((0, 0.0, 0.525), 0.125, 0.105),
    'neck': ((0, 0.0, 0.60), 0.05, 0.05),
    'shoulder.L': ((0.112, 0.0, 0.56), 0.056, 0.054),
    'elbow.L': ((0.165, -0.005, 0.445), 0.046, 0.046),
    'wrist.L': ((0.182, -0.012, 0.355), 0.036, 0.033),
    'hand.L': ((0.188, -0.018, 0.312), 0.040, 0.025),
    'fingers.L': ((0.190, -0.022, 0.276), 0.031, 0.019),
    'thumb.L': ((0.170, -0.040, 0.318), 0.016, 0.016),
    'hip.L': ((0.062, 0.0, 0.30), 0.09, 0.088),
    'knee.L': ((0.07, -0.012, 0.17), 0.068, 0.07),
    'ankle.L': ((0.072, 0.0, 0.058), 0.052, 0.054),
    'toe.L': ((0.074, -0.075, 0.04), 0.054, 0.046),
}
for k in list(SKEL):
    if k.endswith('.L'):
        (x, y, z), rx, ry = SKEL[k]
        SKEL[k[:-2] + '.R'] = ((-x, y, z), rx, ry)
EDGES = [('pelvis', 'belly'), ('belly', 'chest'), ('chest', 'neck')]
for s in 'LR':
    EDGES += [('chest', 'shoulder.' + s), ('shoulder.' + s, 'elbow.' + s), ('elbow.' + s, 'wrist.' + s),
              ('wrist.' + s, 'hand.' + s), ('hand.' + s, 'fingers.' + s), ('hand.' + s, 'thumb.' + s),
              ('pelvis', 'hip.' + s), ('hip.' + s, 'knee.' + s), ('knee.' + s, 'ankle.' + s),
              ('ankle.' + s, 'toe.' + s)]


def _body(name, coll):
    names = list(SKEL)
    me = bpy.data.meshes.new(name + '_body')
    me.from_pydata([SKEL[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in EDGES], [])
    ob = bpy.data.objects.new(name + '_body', me)
    coll.objects.link(ob)
    sk = ob.modifiers.new('Skin', 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, n in enumerate(names):
        sv = me.skin_vertices[0].data[i]
        sv.radius = (SKEL[n][1], SKEL[n][2])
        if n == 'pelvis':
            sv.use_root = True
    sub = ob.modifiers.new('Sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    # an armature from the skin's skeleton
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.skin_armature_create(modifier='Skin')
    arm = bpy.context.view_layer.objects.active if bpy.context.view_layer.objects.active != ob else None
    if arm is None or arm.type != 'ARMATURE':
        arm = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.parent is None and name in o.name or o.type == 'ARMATURE'][-1]
    _link(arm, coll)
    arm.name = name + '_rig'
    # bone names after the vertices they leave from
    for b in arm.data.bones:
        pass
    return ob, arm


def _name_bones(arm, body):
    """skin_armature_create names bones 'Bone', 'Bone.001'...: rename them after the skeleton
    vertex at their tail, so shots can say 'elbow.L' (the forearm ends at the wrist ...)."""
    names = list(SKEL)
    pos = {n: Vector(SKEL[n][0]) for n in names}
    for b in arm.data.bones:
        tail = arm.matrix_world.inverted() @ (body.matrix_world @ b.tail_local) if False else b.tail_local
        best = min(names, key=lambda n: (pos[n] - tail).length)
        b.name = 'to_' + best
    vg = {v.name for v in body.vertex_groups}
    return vg


# ----------------------------------------------------------------------------------- head
def _head(name, coll, parent):
    skin = mat('kid_skin', SKIN, 0.42, sss=0.35, spec=0.45)
    ob = _new_sphere(name + '_head', coll, 96, 48, 0.15)
    eyes = [Vector((s * 0.06, -0.108, 0.012)) for s in (-1, 1)]
    for v in ob.data.vertices:
        p = v.co.copy()
        x, y, z = p
        # rounder cranium, fuller lower face (toddler), a little flatter at the back
        p.z *= 1.03
        if z < 0:
            k = -z / 0.15
            p.x *= 1.0 + 0.10 * k - 0.18 * k ** 3
            p.y *= 1.0 + 0.06 * k
        if y > 0.05:
            p.y *= 0.96
        n = v.co.normalized()
        d = 0.0
        # cheeks
        for s in (-1, 1):
            d += 0.012 * gauss(v.co, Vector((s * 0.075, -0.10, -0.045)), 0.04)
        # chin
        d += 0.008 * gauss(v.co, Vector((0, -0.105, -0.11)), 0.03)
        # soft eye sockets and brow
        for e in eyes:
            d -= 0.014 * gauss(v.co, e, 0.028)
        d += 0.004 * gauss(v.co, Vector((0, -0.13, 0.055)), 0.05)
        # nose
        d += 0.016 * gauss(v.co, Vector((0, -0.145, -0.022)), 0.017)
        d += 0.006 * gauss(v.co, Vector((0, -0.14, -0.005)), 0.012)
        # philtrum / upper-lip fullness
        d += 0.004 * gauss(v.co, Vector((0, -0.14, -0.06)), 0.02)
        v.co = p + n * d
    sub = ob.modifiers.new('s', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    ob.data.materials.append(skin)
    ob.parent = parent
    ob.location = (0, 0, 0.13)
    head = ob
    parts = {'head': head}
    # blush on the cheeks: painted into the skin (a colour attribute the skin material reads)
    ca = ob.data.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT')
    cheeks = [Vector((sx * 0.088, -0.118, -0.035)) for sx in (-1, 1)]
    for v in ob.data.vertices:
        k = sum(gauss(v.co, c, 0.028) for c in cheeks)
        ca.data[v.index].color = (1.0, 1.0 - 0.33 * min(1.0, k), 1.0 - 0.36 * min(1.0, k), 1.0)
    # eyes: white ball, iris disc under a clear cornea, eyelids for blinking
    white = mat('kid_sclera', srgb((0.97, 0.96, 0.95)), 0.25, sss=0.1)
    irm = iris_mat('kid_iris', EYE)
    cornea = bpy.data.materials.get('kid_cornea')
    if cornea is None:
        cornea = bpy.data.materials.new('kid_cornea'); cornea.use_nodes = True
        bb = cornea.node_tree.nodes['Principled BSDF']
        bb.inputs['Transmission Weight'].default_value = 1.0; bb.inputs['Roughness'].default_value = 0.0
        bb.inputs['IOR'].default_value = 1.38
    lids = []
    for s, e in zip((-1, 1), eyes):
        ep = bpy.data.objects.new(f'{name}_eye{s}', None); coll.objects.link(ep)
        ep.parent = head; ep.location = e + Vector((0, 0.004, 0))
        ball = _new_sphere(name + '_ball', coll, 48, 24, 0.043); ball.data.materials.append(white); ball.parent = ep
        ir = _new_sphere(name + '_irisd', coll, 48, 24, 1)
        ir.data.transform(Matrix.Diagonal((0.029, 0.006, 0.029, 1)))
        ir.data.materials.append(irm); ir.parent = ep; ir.location = (0, -0.038, 0)
        co = _new_sphere(name + '_cornea', coll, 48, 24, 1)
        co.data.transform(Matrix.Diagonal((0.031, 0.013, 0.031, 1)))
        co.data.materials.append(cornea); co.parent = ep; co.location = (0, -0.0385, 0)
        # upper lid: a skin shell over the top of the ball, rotated down to blink
        lid = _new_sphere(name + '_lid', coll, 48, 24, 0.0455)
        bm = bmesh.new(); bm.from_mesh(lid.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.004], context='VERTS')
        bm.to_mesh(lid.data); bm.free()
        lid.data.materials.append(skin)
        lp = bpy.data.objects.new(f'{name}_lidpv{s}', None); coll.objects.link(lp)
        lp.parent = ep; lid.parent = lp
        lp.rotation_euler = (math.radians(-62), 0, 0)    # open (rotated back over the ball)
        lids.append(lp)
        # lashes line: a thin dark arc on the lid edge
        lash = _new_sphere(name + '_lash', coll, 48, 8, 1)
        lash.data.transform(Matrix.Diagonal((0.042, 0.003, 0.003, 1)))
        lash.data.materials.append(mat('kid_lash', srgb((0.12, 0.07, 0.05)), 0.5))
        lash.parent = lp; lash.location = (0, -0.042, 0.008)
    parts['lids'] = lids
    # brows
    brow = mat('kid_brow', srgb((0.45, 0.30, 0.18)), 0.7)
    for s in (-1, 1):
        b = _new_sphere(name + '_brow', coll, 32, 8, 1)
        b.data.transform(Matrix.Diagonal((0.028, 0.004, 0.0045, 1)))
        b.data.materials.append(brow); b.parent = head
        b.location = (s * 0.062, -0.140, 0.072); b.rotation_euler = (0.25, s * 0.12, 0)
    # ears
    for s in (-1, 1):
        ear = _new_sphere(name + '_ear', coll, 32, 16, 1)
        ear.data.transform(Matrix.Diagonal((0.012, 0.028, 0.038, 1)))
        for v in ear.data.vertices:
            if v.co.x * s < 0:
                v.co.x *= 0.4
        ear.data.materials.append(skin); ear.parent = head
        ear.location = (s * 0.158, 0.005, -0.005); ear.rotation_euler = (0, 0, s * 0.25)
    # mouth: soft lips in a small smile; an inner dark mouth that opens for singing
    lips = mat('kid_lips', LIPS, 0.35, sss=0.25)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.004, major_segments=48, minor_segments=12)
    sm = bpy.context.object; sm.name = name + '_smile'; _link(sm, coll)
    bm = bmesh.new(); bm.from_mesh(sm.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.010], context='VERTS')
    bm.to_mesh(sm.data); bm.free()
    sm.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    _smooth(sm); sm.data.materials.append(lips); sm.parent = head; sm.location = (0, -0.150, -0.055)
    inner = _new_sphere(name + '_mouth', coll, 32, 16, 1)
    inner.data.transform(Matrix.Diagonal((0.022, 0.008, 0.016, 1)))
    inner.data.materials.append(mat('kid_mouthin', srgb((0.45, 0.15, 0.15)), 0.4))
    inner.parent = head; inner.location = (0, -0.147, -0.068); inner.scale = (1, 1, 0.001)
    parts['smile'] = sm; parts['mouth'] = inner
    # hair: a sculpted cap with a noisy surface and swept fringe locks
    hairm = mat('kid_hair', HAIR, 0.45, spec=0.5, bump=(60.0, 0.35))
    cap = _new_sphere(name + '_hair', coll, 96, 48, 0.158)
    bm = bmesh.new(); bm.from_mesh(cap.data)
    # keep the top and back; cut the face and the lower back
    kill = []
    for v in bm.verts:
        x, y, z = v.co
        front = y < -0.04
        if z < -0.02 or (front and z < 0.07 - 0.25 * abs(x)) or (z < 0.03 and abs(x) > 0.13 and y < 0.03):
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(cap.data); bm.free()
    for v in cap.data.vertices:
        n = v.co.normalized()
        bumpy = 0.004 * noise.noise(v.co * 40) + 0.003 * max(0.0, math.sin(math.atan2(v.co.x, v.co.y) * 14))
        v.co = v.co + n * (0.006 + bumpy) + Vector((0, 0, 0.004))
    sol = cap.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.008; sol.offset = -1
    sub = cap.modifiers.new('s', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    cap.data.materials.append(hairm); cap.parent = head
    for i, (x, z, ang, ln) in enumerate(((-0.07, 0.095, -0.5, 0.075), (-0.025, 0.11, -0.15, 0.08),
                                        (0.025, 0.11, 0.2, 0.075), (0.07, 0.095, 0.55, 0.065),
                                        (0.11, 0.06, 0.9, 0.05), (-0.11, 0.065, -0.85, 0.05))):
        lock = _new_sphere(name + '_lock', coll, 32, 16, 1)
        for v in lock.data.vertices:          # a tapered, curved lock
            t = (v.co.y + 1) / 2
            v.co.x *= 0.022 * (1.0 - 0.6 * t)
            v.co.z *= 0.012 * (1.0 - 0.5 * t)
            v.co.y *= ln / 2
            v.co.z -= 0.25 * (v.co.y + ln / 2) ** 2 / ln
        lock.data.materials.append(hairm); lock.parent = head
        lock.location = (x, -0.085 - abs(x) * 0.25, z)
        lock.rotation_euler = (math.radians(-35), 0, ang + math.pi)
    return parts


def build_kid(name='kid', loc=(0, 0, 0), heading=0.0):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    body, arm = _body(name, coll)
    onesie = mat('kid_onesie', ONESIE, 0.9, sheen=0.7, spec=0.25, bump=(120.0, 0.15))
    skin = mat('kid_skin', SKIN, 0.42, sss=0.35, spec=0.45)
    body.data.materials.append(onesie)
    body.data.materials.append(skin)
    # hands are skin: material index by the skeleton region (after the wrist)
    bpy.context.view_layer.objects.active = body
    for m in list(body.modifiers):
        if m.type == 'SKIN':
            bpy.ops.object.modifier_apply(modifier=m.name)
    wr = SKEL['wrist.L'][0]
    for p in body.data.polygons:
        c = p.center
        p.material_index = 1 if (abs(c.x) > 0.15 and c.z < wr[2] - 0.01) else 0
        p.use_smooth = True
    arm.data.display_type = 'STICK'
    # parent the body to the rig with the skin's own weights
    body.parent = arm
    for m in body.modifiers:
        if m.type == 'ARMATURE':
            m.object = arm
    _name_bones(arm, body)
    # star on the chest
    starm = mat('kid_star', STAR, 0.85, sheen=0.5, spec=0.2)
    n = 5
    verts = [(0, 0, 0)] + [((0.05 if i % 2 == 0 else 0.022) * math.cos(math.pi / 2 + math.pi * i / n), 0,
                            (0.05 if i % 2 == 0 else 0.022) * math.sin(math.pi / 2 + math.pi * i / n))
                           for i in range(2 * n)]
    me = bpy.data.meshes.new(name + '_star')
    me.from_pydata(verts, [], [(0, i + 1, (i + 1) % (2 * n) + 1) for i in range(2 * n)])
    star = bpy.data.objects.new(name + '_star', me); coll.objects.link(star)
    sol = star.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.006
    me.materials.append(starm)
    star.parent = arm; star.parent_type = 'BONE'
    chestb = [b for b in arm.data.bones if b.name.endswith('chest')][0]
    star.parent_bone = chestb.name
    star.matrix_world = Matrix.Translation((0, -0.132, 0.475)) @ Matrix.Rotation(math.radians(-8), 4, 'X')
    # head on the neck bone
    neckb = [b for b in arm.data.bones if b.name.endswith('neck')][0]
    hp = bpy.data.objects.new(name + '_headpv', None); coll.objects.link(hp)
    hp.parent = arm; hp.parent_type = 'BONE'; hp.parent_bone = neckb.name
    hp.matrix_world = Matrix.Translation((0, 0, 0.595))
    parts = _head(name, coll, hp)
    collar = bpy.data.objects.new(name + '_c', None)
    arm.location = loc
    arm.rotation_euler = (0, 0, math.radians(heading))
    R = {'arm': arm, 'body': body, 'headpv': hp, 'coll': coll}
    R.update(parts)
    R['bones'] = {b.name: arm.pose.bones[b.name] for b in arm.data.bones}
    return R
