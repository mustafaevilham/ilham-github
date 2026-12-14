"""Procedural anime characters for Blender: a body grown from a skeleton with the Skin
modifier, an armature with named bones and automatic weights, an anime face (big eyes that
blink, a mouth that opens for speech), and clothes, hats and beards from a spec dict.

Z is up, the character faces -Y, 1 unit = 1 m.
"""
import math

import bpy
from mathutils import Matrix, Vector

from toon import toon, flat, outline

# skeleton for a 1.70 m adult; scaled by spec['height'] / 1.70
JOINTS = {
    'pelvis': (0, 0, 0.95), 'spine': (0, 0, 1.13), 'chest': (0, 0, 1.30),
    'neck': (0, 0, 1.45), 'head': (0, 0, 1.52), 'head_top': (0, 0, 1.78),
    'shoulder.L': (0.10, 0, 1.40), 'upperarm.L': (0.19, 0, 1.39),
    'elbow.L': (0.23, 0.02, 1.12), 'wrist.L': (0.25, 0.0, 0.89), 'hand.L': (0.255, -0.01, 0.80),
    'hip.L': (0.095, 0, 0.92), 'knee.L': (0.10, -0.01, 0.50), 'ankle.L': (0.10, 0.02, 0.08),
    'toe.L': (0.10, -0.12, 0.025),
}
for k, v in list(JOINTS.items()):
    if k.endswith('.L'):
        JOINTS[k[:-2] + '.R'] = (-v[0], v[1], v[2])

# skin radii (x, y) per joint
RADII = {
    'pelvis': (0.15, 0.11), 'spine': (0.13, 0.10), 'chest': (0.16, 0.11), 'neck': (0.055, 0.055),
    'head': (0.06, 0.06), 'shoulder': (0.07, 0.07), 'upperarm': (0.055, 0.055),
    'elbow': (0.043, 0.043), 'wrist': (0.034, 0.034), 'hand': (0.045, 0.025),
    'hip': (0.08, 0.08), 'knee': (0.056, 0.056), 'ankle': (0.045, 0.045), 'toe': (0.04, 0.035),
}
EDGES = [('pelvis', 'spine'), ('spine', 'chest'), ('chest', 'neck'), ('neck', 'head')]
for s in 'LR':
    EDGES += [('chest', f'shoulder.{s}'), (f'shoulder.{s}', f'upperarm.{s}'),
              (f'upperarm.{s}', f'elbow.{s}'), (f'elbow.{s}', f'wrist.{s}'),
              (f'wrist.{s}', f'hand.{s}'), ('pelvis', f'hip.{s}'), (f'hip.{s}', f'knee.{s}'),
              (f'knee.{s}', f'ankle.{s}'), (f'ankle.{s}', f'toe.{s}')]

# bones: name -> (head joint, tail joint, parent)
BONES = {
    'root': ('pelvis', 'spine', None), 'spine': ('spine', 'chest', 'root'),
    'chest': ('chest', 'neck', 'spine'), 'neck': ('neck', 'head', 'chest'),
    'head': ('head', 'head_top', 'neck'),
}
for s in 'LR':
    BONES.update({
        f'shoulder.{s}': ('shoulder.' + s, 'upperarm.' + s, 'chest'),
        f'upperarm.{s}': ('upperarm.' + s, 'elbow.' + s, 'shoulder.' + s),
        f'forearm.{s}': ('elbow.' + s, 'wrist.' + s, 'upperarm.' + s),
        f'hand.{s}': ('wrist.' + s, 'hand.' + s, 'forearm.' + s),
        f'thigh.{s}': ('hip.' + s, 'knee.' + s, 'root'),
        f'shin.{s}': ('knee.' + s, 'ankle.' + s, 'thigh.' + s),
        f'foot.{s}': ('ankle.' + s, 'toe.' + s, 'shin.' + s),
    })


def _link(ob, coll):
    coll.objects.link(ob)
    return ob


def _mesh_obj(name, bm_fn, coll):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    bm_fn(me)
    return ob


def _activate(ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)


def _apply_modifiers(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)


def skin_mesh(name, joints, edges, radii, coll, subdiv=2, root=0):
    """A smooth tube body from points + edges + (rx, ry) radii."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(j) for j in joints], edges, [])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.modifiers.new('skin', 'SKIN')
    for i, r in enumerate(radii):
        me.skin_vertices[0].data[i].radius = r
    me.skin_vertices[0].data[root].use_root = True
    if subdiv:
        sd = ob.modifiers.new('sub', 'SUBSURF')
        sd.levels = sd.render_levels = subdiv
    _apply_modifiers(ob)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def _sphere(name, coll, loc, scale, mat, segs=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1, location=loc)
    ob = bpy.context.object
    ob.name = name
    ob.scale = scale
    for c in ob.users_collection:
        c.objects.unlink(ob)
    coll.objects.link(ob)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat)
    return ob


def _disc(name, coll, mat, verts=24, half=False):
    """Unit disc in the XZ plane facing -Y. half: only the lower half, hanging from the
    origin (an eyelid that closes by scaling z)."""
    me = bpy.data.meshes.new(name)
    if half:
        pts = [(math.cos(math.pi + math.pi * i / verts), 0, math.sin(math.pi + math.pi * i / verts))
               for i in range(verts + 1)]
        faces = [(0, i + 1, i + 2) for i in range(verts)]
    else:
        pts = [(math.cos(2 * math.pi * i / verts), 0, math.sin(2 * math.pi * i / verts))
               for i in range(verts)]
        faces = [(0, i + 1, (i + 1) % verts + 1) for i in range(verts)]
    me.from_pydata([(0, 0, 0)] + pts, [], faces)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def bone_parent(ob, arm, bone):
    bpy.context.view_layer.update()      # make matrix_world reflect loc/rot/scale just set
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = 'BONE'
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw


class Character:
    def __init__(self, spec, coll=None):
        self.spec = spec
        name = spec['name']
        self.coll = coll or bpy.data.collections.new(name)
        if coll is None:
            bpy.context.scene.collection.children.link(self.coll)
        k = spec.get('height', 1.70) / 1.70
        self.k = k
        J = {n: Vector(v) * k for n, v in JOINTS.items()}
        if spec.get('stoop'):
            # old man: head and shoulders forward
            for n in ('chest', 'neck', 'head', 'head_top'):
                J[n].y -= spec['stoop'] * (J[n].z - J['spine'].z)
            for s in 'LR':
                for n in ('shoulder', 'upperarm', 'elbow', 'wrist', 'hand'):
                    J[f'{n}.{s}'].y -= spec['stoop'] * 0.8 * (J['chest'].z - J['spine'].z)
        self.J = J
        self.build_armature()
        self.build_body()
        self.build_head()
        self.build_clothes()
        self.parts = [o for o in self.coll.objects if o.type == 'MESH']
        for o in self.parts:
            if not o.get('no_outline'):
                outline(o, spec.get('ink', 0.006) * k)

    # --- skeleton ----------------------------------------------------------------------
    def build_armature(self):
        ad = bpy.data.armatures.new(self.spec['name'] + '_rig')
        arm = bpy.data.objects.new(self.spec['name'] + '_rig', ad)
        self.coll.objects.link(arm)
        _activate(arm)
        bpy.ops.object.mode_set(mode='EDIT')
        eb = ad.edit_bones
        for n, (h, t, par) in BONES.items():
            b = eb.new(n)
            b.head, b.tail = self.J[h], self.J[t]
            if par:
                b.parent = eb[par]
                b.use_connect = False
            # bones along -Z (legs/arms): roll so local X is the side-to-side axis
            b.align_roll(Vector((0, -1, 0)))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.arm = arm
        for pb in arm.pose.bones:
            pb.rotation_mode = 'XYZ'

    def _skin_weights(self, ob):
        _activate(ob)
        self.arm.select_set(True)
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')

    # --- body --------------------------------------------------------------------------
    def build_body(self):
        sp = self.spec
        names = list(self.J.keys())
        names.remove('head_top')
        idx = {n: i for i, n in enumerate(names)}
        joints = [self.J[n] for n in names]
        edges = [(idx[a], idx[b]) for a, b in EDGES]
        mult = sp.get('build', 1.0)
        radii = []
        for n in names:
            base = n.split('.')[0]
            rx, ry = RADII[base]
            m = mult if base in ('pelvis', 'spine', 'chest') else 1.0
            radii.append((rx * self.k * m, ry * self.k * m))
        body = skin_mesh(sp['name'] + '_body', joints, edges, radii, self.coll,
                         root=idx['pelvis'])
        # the body is dressed: undergarment colour; skin only on hands and neck
        # a sleeved coat hides the torso and arms: paint them the coat colour so no
        # undergarment peeks out at the shoulders
        torso = sp['coat'] if sp.get('coat') and sp.get('sleeves', True) else \
            sp.get('under', (0.30, 0.25, 0.20))
        body.data.materials.append(toon(sp['name'] + '_under', torso, shade=0.6))
        if sp.get('trousers'):    # legs in their own colour
            body.data.materials.append(toon(sp['name'] + '_trousers', sp['trousers'], shade=0.6))
            zcut = self.J['pelvis'].z - 0.02 * self.k
            for poly in body.data.polygons:
                if poly.center.z < zcut:
                    poly.material_index = 1
        self.body = body
        self._skin_weights(body)
        skin = toon(sp['name'] + '_skin', sp['skin'], shade=0.66)
        for s in 'LR':
            w, h = self.J['wrist.' + s], self.J['hand.' + s]
            c = (w + h) / 2
            hand = _sphere(f"{sp['name']}_hand.{s}", self.coll, c,
                           (0.042 * self.k, 0.03 * self.k, 0.06 * self.k), skin, 16, 10)
            bone_parent(hand, self.arm, 'hand.' + s)
        n = self.J['neck']
        neck = _sphere(sp['name'] + '_neck', self.coll, (n.x, n.y, n.z + 0.02 * self.k),
                       (0.058 * self.k, 0.055 * self.k, 0.075 * self.k), skin, 16, 10)
        bone_parent(neck, self.arm, 'neck')

        # boots / feet
        for s in 'LR':
            a, t = self.J['ankle.' + s], self.J['toe.' + s]
            mid = (a + t) / 2
            boot = _sphere(f"{sp['name']}_boot.{s}", self.coll, (mid.x, mid.y - 0.01 * self.k,
                           0.05 * self.k), (0.055 * self.k, 0.12 * self.k, 0.055 * self.k),
                           toon(sp['name'] + '_boots', sp.get('boots', (0.14, 0.10, 0.08))))
            bone_parent(boot, self.arm, 'foot.' + s)
            if not sp.get('boot_shaft', True):
                continue
            # shaft of the boot up the shin
            sh = _sphere(f"{sp['name']}_bootshaft.{s}", self.coll,
                         (a.x, a.y, 0.17 * self.k), (0.055 * self.k, 0.058 * self.k, 0.14 * self.k),
                         toon(sp['name'] + '_boots', sp.get('boots', (0.14, 0.10, 0.08))))
            bone_parent(sh, self.arm, 'shin.' + s)

    # --- head --------------------------------------------------------------------------
    def build_head(self):
        sp, k, J = self.spec, self.k, self.J
        hc = J['head'] + Vector((0, -0.01 * k, 0.11 * k))
        self.head_center = hc
        R = 0.132 * k * sp.get('head', 1.0)
        self.R = R
        skin = toon(sp['name'] + '_skin', sp['skin'], shade=0.66)
        head = _sphere(sp['name'] + '_head', self.coll, hc, (R * 0.92, R * 0.98, R * 1.08), skin)
        bone_parent(head, self.arm, 'head')
        # ears
        for sx in (1, -1):
            e = _sphere(f"{sp['name']}_ear{sx}", self.coll,
                        (hc.x + sx * R * 0.9, hc.y + R * 0.05, hc.z - R * 0.05),
                        (R * 0.14, R * 0.08, R * 0.24), skin, 12, 8)
            bone_parent(e, self.arm, 'head')
        # nose: small anime wedge
        nose = _sphere(sp['name'] + '_nose', self.coll, (hc.x, hc.y - R * 0.99, hc.z - R * 0.20),
                       (R * 0.09, R * 0.10, R * 0.15), toon(sp['name'] + '_skin', sp['skin']),
                       12, 8)
        bone_parent(nose, self.arm, 'head')

        # eyes: white, iris, pupil, highlight, lids (for blinks), brows
        self.eyes, self.lids = [], []
        eye_h = sp.get('eye_open', 1.0) * sp.get('eye_size', 1.0)
        es = sp.get('eye_size', 1.0)
        for sx in (1, -1):
            ex = hc.x + sx * R * 0.34
            ez = hc.z + R * 0.06
            ey = hc.y - R * 0.98 * math.sqrt(max(0.0, 1 - (0.34 / 0.92) ** 2 - (0.06 / 1.08) ** 2)) - R * 0.035
            group = []
            white = _disc(f"{sp['name']}_eyew{sx}", self.coll, flat('eyewhite', (0.96, 0.95, 0.92)))
            white.location = (ex, ey, ez)
            white.scale = (R * 0.22 * es, 1, R * 0.19 * eye_h)
            white.rotation_euler = (0, 0, sx * math.radians(18))
            iris = _disc(f"{sp['name']}_iris{sx}", self.coll, flat(sp['name'] + '_iris',
                         sp.get('iris', (0.33, 0.24, 0.17))))
            iris.location = (ex - sx * R * 0.01, ey - 0.002, ez - R * 0.01)
            iris.scale = (R * 0.13 * es, 1, R * 0.16 * min(es, eye_h * 1.05))
            iris.rotation_euler = white.rotation_euler
            pup = _disc(f"{sp['name']}_pupil{sx}", self.coll, flat('pupil', (0.04, 0.03, 0.03)))
            pup.location = (ex - sx * R * 0.01, ey - 0.003, ez - R * 0.01)
            pup.scale = (R * 0.065 * es, 1, R * 0.085 * min(es, eye_h * 1.05))
            if sp.get('blind'):
                pup.scale = (0.0001, 1, 0.0001)
            hl = _disc(f"{sp['name']}_hl{sx}", self.coll, flat('hilite', (1, 1, 1), emit=1.2))
            hl.location = (ex - sx * R * 0.05 + R * 0.04, ey - 0.004, ez + R * 0.05)
            hl.scale = (R * 0.035 * es, 1, R * 0.035 * es)
            # lid: skin-coloured disc in front of the eye, collapsed (scale z 0) when open
            lid = _disc(f"{sp['name']}_lid{sx}", self.coll, toon(sp['name'] + '_skin', sp['skin']),
                        half=True)
            lid.location = (ex, ey - 0.005, ez + R * 0.19 * eye_h)
            lid.scale = (R * 0.25 * es, 1, 0.0001)
            lid.rotation_euler = white.rotation_euler
            # upper lash line
            lash = _sphere(f"{sp['name']}_lash{sx}", self.coll, (ex, ey - 0.004, ez + R * 0.18 * eye_h),
                           (R * 0.23 * es, R * 0.02, R * 0.025 * sp.get('lash', 1.0)), flat('lash', (0.05, 0.03, 0.03)), 12, 6)
            lash.rotation_euler = white.rotation_euler
            brow = _sphere(f"{sp['name']}_brow{sx}", self.coll,
                           (ex, ey + R * 0.01, ez + R * (0.13 + 0.19 * eye_h)),
                           (R * 0.24, R * 0.05, R * 0.055 * sp.get('brow_thick', 1.0)),
                           toon(sp['name'] + '_brow', sp.get('brow', sp.get('hair', (0.2, 0.15, 0.1)))),
                           12, 6)
            brow.rotation_euler = (0, sx * math.radians(sp.get('brow_angle', -4)), 0)
            for o in (white, iris, pup, hl, lid, lash, brow):
                o['no_outline'] = True
                bone_parent(o, self.arm, 'head')
            self.eyes.append((white, iris, pup, hl))
            self.lids.append((lid, 2.1 * R * 0.19 * eye_h))
        # mouth: dark lens that opens (scale z) for speech, a lip line when closed
        mz = hc.z - R * 0.52
        mpos = (hc.x, hc.y - R * 0.86, mz)
        if sp.get('beard'):       # on the beard, just under the moustache
            mpos = (hc.x, hc.y - R * 1.01, hc.z - R * 0.50)
        mouth = _sphere(sp['name'] + '_mouth', self.coll, mpos,
                        (R * 0.20, R * 0.04, R * 0.018), flat('mouth', (0.22, 0.07, 0.06)), 16, 8)
        mouth['no_outline'] = True
        bone_parent(mouth, self.arm, 'head')
        self.mouth = mouth
        self.mouth_rest = mouth.scale.copy()

        # hair / beard / hat
        if sp.get('beard'):
            bd = sp['beard']
            bw = sp.get('beard_w', 1.0)
            hm_ = toon(sp['name'] + '_hair', sp.get('beard_color', sp['hair']), shade=0.7)
            # a tapering beard grown down from the cheeks to a point below the chin
            rings = [(-0.28, 0.84, 0.55, -0.30), (-0.70, 0.74, 0.56, -0.42),
                     (-1.05 - 0.15 * bd, 0.52, 0.44, -0.50), (-1.25 - 0.45 * bd, 0.16, 0.16, -0.46)]
            pts = [(hc.x, hc.y + R * yo, hc.z + R * z) for z, _, _, yo in rings]
            beard = skin_mesh(sp['name'] + '_beard', pts, [(0, 1), (1, 2), (2, 3)],
                              [(R * rx * (bw if i else max(bw, 0.8)), R * ry * (bw if i else 1))
                               for i, (_, rx, ry, _) in enumerate(rings)], self.coll, root=0)
            beard.data.materials.append(hm_)
            bone_parent(beard, self.arm, 'head')
            mus = _sphere(sp['name'] + '_moustache', self.coll,
                          (hc.x, hc.y - R * 0.96, hc.z - R * 0.38),
                          (R * 0.40, R * 0.12, R * 0.08), hm_, 16, 8)
            bone_parent(mus, self.arm, 'head')
        hat = sp.get('hat')
        hm = toon(sp['name'] + '_hat', sp.get('hat_color', (0.9, 0.86, 0.76)), shade=0.7)
        if hat == 'turban':
            for i, (z, s) in enumerate([(0.62, 1.10), (0.80, 1.12), (0.97, 1.02), (1.10, 0.82)]):
                bpy.ops.mesh.primitive_torus_add(major_radius=R * 0.80 * s, minor_radius=R * 0.26,
                                                 location=(hc.x, hc.y + R * 0.05, hc.z + R * z),
                                                 major_segments=32, minor_segments=12)
                t = bpy.context.object; t.name = f"{sp['name']}_turban{i}"
                t.rotation_euler = (math.radians(6 - 4 * i), math.radians(8 if i % 2 else -6), 0)
                for c in t.users_collection:
                    c.objects.unlink(t)
                self.coll.objects.link(t)
                for p in t.data.polygons:
                    p.use_smooth = True
                t.data.materials.append(hm)
                bone_parent(t, self.arm, 'head')
            top = _sphere(sp['name'] + '_turbantop', self.coll, (hc.x, hc.y + R * 0.05, hc.z + R * 0.95),
                          (R * 0.80, R * 0.80, R * 0.40), hm)
            bone_parent(top, self.arm, 'head')
        elif hat in ('doppi', 'skullcap'):
            if hat == 'doppi':      # square Uzbek cap
                bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=R * 1.15, depth=R * 0.70,
                                                    location=(hc.x, hc.y + R * 0.04, hc.z + R * 0.74))
            else:                   # round embroidered cap
                bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=R * 0.86, depth=R * 0.45,
                                                    location=(hc.x, hc.y + R * 0.06, hc.z + R * 0.80))
            d = bpy.context.object; d.name = sp['name'] + '_cap'
            bev = d.modifiers.new('b', 'BEVEL'); bev.width = R * 0.2; bev.segments = 4
            d.rotation_euler = (math.radians(-6), 0, math.radians(45) if hat == 'doppi' else 0)
            for c in d.users_collection:
                c.objects.unlink(d)
            self.coll.objects.link(d)
            d.data.materials.append(hm)
            bone_parent(d, self.arm, 'head')
            if sp.get('hair_style'):
                self._hair(hc, R)
        elif hat == 'cone':          # dervish felt hat
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=R * 0.80, radius2=R * 0.30,
                                            depth=R * 1.5, location=(hc.x, hc.y + R * 0.1, hc.z + R * 1.20))
            d = bpy.context.object; d.name = sp['name'] + '_cone'
            for c in d.users_collection:
                c.objects.unlink(d)
            self.coll.objects.link(d)
            for p in d.data.polygons:
                p.use_smooth = True
            d.data.materials.append(hm)
            bone_parent(d, self.arm, 'head')
            top = _sphere(sp['name'] + '_conetop', self.coll, (hc.x, hc.y + R * 0.1, hc.z + R * 1.95),
                          (R * 0.30, R * 0.30, R * 0.2), hm, 16, 8)
            bone_parent(top, self.arm, 'head')
        elif hat == 'fur':           # traveller's fur-trimmed hat
            band = _sphere(sp['name'] + '_furband', self.coll, (hc.x, hc.y + R * 0.05, hc.z + R * 0.62),
                           (R * 1.06, R * 1.06, R * 0.35), toon(sp['name'] + '_fur', sp.get('fur', (0.45, 0.32, 0.20)), shade=0.65))
            bone_parent(band, self.arm, 'head')
            crown = _sphere(sp['name'] + '_furcrown', self.coll, (hc.x, hc.y + R * 0.05, hc.z + R * 0.85),
                            (R * 0.85, R * 0.85, R * 0.45), hm)
            bone_parent(crown, self.arm, 'head')
        elif hat == 'scarf':         # headscarf framing the face, falling to the shoulders
            sc_m = toon(sp['name'] + '_scarf', sp.get('hat_color', (0.5, 0.4, 0.3)), shade=0.62)
            hood = _sphere(sp['name'] + '_hood', self.coll, (hc.x, hc.y + R * 0.18, hc.z + R * 0.10),
                           (R * 1.08, R * 1.05, R * 1.16), sc_m)
            bone_parent(hood, self.arm, 'head')
            J = self.J
            pts = [(hc.x, hc.y + R * 0.35, hc.z - R * 0.3), (J['neck'].x, J['neck'].y + R * 0.15, J['neck'].z),
                   (J['chest'].x, J['chest'].y, J['chest'].z + 0.02 * k)]
            drape = skin_mesh(sp['name'] + '_drape', pts, [(0, 1), (1, 2)],
                              [(R * 0.95, R * 0.85), (R * 1.05, R * 0.80), (R * 1.35, R * 0.75)],
                              self.coll, root=0)
            drape.data.materials.append(sc_m)
            bone_parent(drape, self.arm, 'neck')
            if sp.get('scarf_knot'):
                knot = _sphere(sp['name'] + '_knot', self.coll, (hc.x, hc.y - R * 0.75, hc.z - R * 1.15),
                               (R * 0.18, R * 0.12, R * 0.14), sc_m, 12, 8)
                bone_parent(knot, self.arm, 'head')
        else:
            self._hair(hc, R)
        if sp.get('glasses'):
            gm = flat('glasses', (0.55, 0.42, 0.25))
            for sx in (1, -1):
                bpy.ops.mesh.primitive_torus_add(major_radius=R * 0.21, minor_radius=R * 0.018,
                                                 location=(hc.x + sx * R * 0.34, hc.y - R * 1.0, hc.z + R * 0.06),
                                                 rotation=(math.pi / 2, 0, 0), major_segments=24, minor_segments=6)
                g = bpy.context.object; g.name = f"{sp['name']}_glass{sx}"
                for c in g.users_collection:
                    c.objects.unlink(g)
                self.coll.objects.link(g)
                g.data.materials.append(gm)
                g['no_outline'] = True
                bone_parent(g, self.arm, 'head')

    def _hair(self, hc, R):
        sp = self.spec
        hm = toon(sp['name'] + '_hair', sp.get('hair', (0.08, 0.06, 0.05)), shade=0.6)
        style = sp.get('hair_style', 'short')
        cap = _sphere(sp['name'] + '_hair', self.coll, (hc.x, hc.y + R * 0.10, hc.z + R * 0.16),
                      (R * 0.99, R * 1.0, R * 1.0), hm)
        bone_parent(cap, self.arm, 'head')
        if style in ('messy', 'curly'):
            import random
            rnd = random.Random(sum(map(ord, sp['name'])))
            n = 14 if style == 'messy' else 22
            for i in range(n):
                a = rnd.uniform(-2.4, 2.4)       # around the top/back of the head
                el = rnd.uniform(0.15, 1.1)
                x = math.sin(a) * math.cos(el) * R * 0.95
                y = math.cos(a) * math.cos(el) * R * 0.85 + R * 0.12
                z = math.sin(el) * R * 1.0 + R * 0.12
                r = R * rnd.uniform(0.22, 0.34)
                tuft = _sphere(f"{sp['name']}_tuft{i}", self.coll, (hc.x + x, hc.y + y, hc.z + z),
                               (r, r * 0.9, r * 0.8), hm, 12, 8)
                bone_parent(tuft, self.arm, 'head')
            # fringe over the forehead
            for i, fx in enumerate((-0.45, -0.1, 0.25, 0.55)):
                f = _sphere(f"{sp['name']}_fringe{i}", self.coll,
                            (hc.x + fx * R, hc.y - R * 0.72, hc.z + R * 0.52),
                            (R * 0.24, R * 0.16, R * 0.26), hm, 12, 8)
                f.rotation_euler = (0, fx * 0.6, 0)
                bone_parent(f, self.arm, 'head')
        elif style == 'braids':
            J = self.J
            for sx in (1, -1):
                pts = [(hc.x + sx * R * 0.7, hc.y + R * 0.3, hc.z - R * 0.2),
                       (hc.x + sx * R * 0.8, hc.y + R * 0.1, hc.z - R * 1.6)]
                br = skin_mesh(f"{sp['name']}_braid{sx}", pts, [(0, 1)],
                               [(R * 0.16, R * 0.16), (R * 0.09, R * 0.09)], self.coll, root=0)
                br.data.materials.append(hm)
                bone_parent(br, self.arm, 'head')

    # --- clothes -----------------------------------------------------------------------
    def build_clothes(self):
        sp, k, J = self.spec, self.k, self.J
        coat = sp.get('coat')
        if not coat:
            return
        # a long robe (chapan): tube from the shoulders, flaring to the shins
        top = J['chest'].z + 0.07 * k
        bot = sp.get('coat_len', 0.32) * k
        w = sp.get('build', 1.0)
        ring = [(J['neck'].z - 0.005 * k, 0.11, 0.09), (top, 0.235, 0.14),
                (J['chest'].z, 0.215, 0.14), (J['spine'].z, 0.18, 0.13),
                (J['pelvis'].z, 0.20, 0.145), (0.70 * k, 0.24, 0.17)]
        ring = [r for r in ring if r[0] > bot + 0.06 * k]
        flare = min(0.29, 0.20 + 0.09 * max(0.0, (J['pelvis'].z - bot) / (J['pelvis'].z - 0.32 * k)))
        ring.append((bot, flare, flare * 0.72))
        pts, edges, radii = [], [], []
        for i, (z, rx, ry) in enumerate(ring):
            y = J['chest'].y if z >= J['spine'].z else 0
            pts.append((0, y, z))
            radii.append((rx * k * w, ry * k * w))
            if i:
                edges.append((i - 1, i))
        robe = skin_mesh(sp['name'] + '_coat', pts, edges, radii, self.coll, root=0)
        robe.data.materials.append(toon(sp['name'] + '_coat', coat, shade=0.6))
        self._skin_weights(robe)
        # sleeves
        for s in ('LR' if sp.get('sleeves', True) else ''):
            pts = [J['shoulder.' + s] * 0.5 + J['upperarm.' + s] * 0.5, J['elbow.' + s], J['wrist.' + s] + (J['wrist.' + s] - J['elbow.' + s]) * 0.08]
            sl = skin_mesh(f"{sp['name']}_sleeve.{s}", pts, [(0, 1), (1, 2)],
                           [(0.08 * k, 0.08 * k), (0.064 * k, 0.064 * k), (0.062 * k, 0.062 * k)],
                           self.coll, subdiv=2)
            sl.data.materials.append(toon(sp['name'] + '_coat', coat, shade=0.6))
            self._skin_weights(sl)
        if sp.get('belt'):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.17 * k * w, minor_radius=0.018 * k,
                                             location=(0, 0, J['spine'].z - 0.04 * k))
            b = bpy.context.object; b.name = sp['name'] + '_belt'
            b.scale = (1.0, 0.78, 1)
            for c in b.users_collection:
                c.objects.unlink(b)
            self.coll.objects.link(b)
            b.data.materials.append(toon(sp['name'] + '_belt', sp['belt'], shade=0.7))
            bone_parent(b, self.arm, 'root')
        # collar / shirt opening
        sh = _sphere(sp['name'] + '_shirt', self.coll,
                     (J['neck'].x, J['neck'].y - 0.045 * k, J['neck'].z - 0.04 * k),
                     (0.06 * k, 0.03 * k, 0.08 * k),
                     toon(sp['name'] + '_shirtc', sp.get('shirt', (0.85, 0.80, 0.68))), 16, 8)
        bone_parent(sh, self.arm, 'chest')

    # --- props -------------------------------------------------------------------------
    def add_sack(self, side='L', color=(0.62, 0.55, 0.42)):
        k = self.k
        h = self.J['shoulder.' + side]
        sx = 1 if side == 'L' else -1
        sack = _sphere(self.spec['name'] + '_sack', self.coll,
                       (h.x + sx * 0.05 * k, h.y + 0.16 * k, h.z - 0.05 * k),
                       (0.17 * k, 0.15 * k, 0.21 * k), toon(self.spec['name'] + '_sackm', color, shade=0.62))
        bone_parent(sack, self.arm, 'shoulder.' + side)
        outline(sack, 0.006 * k)
        self.parts.append(sack)
        return sack
