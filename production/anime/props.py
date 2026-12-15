"""Props built from primitives, toon-shaded and outlined. Scale is baked into the mesh so
props can be moved by matrix (acting.Actor.hold)."""
import math
import random

import bpy
from mathutils import Matrix, Vector

from toon import toon, flat, outline


def _new(op, name, mat, coll=None, smooth=True, **kw):
    op(**kw)
    ob = bpy.context.object
    ob.name = name
    if coll is not None:
        for c in ob.users_collection:
            c.objects.unlink(ob)
        coll.objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def _bake(ob):
    """Apply rotation/scale into the mesh."""
    m = Matrix.LocRotScale(None, ob.rotation_euler, ob.scale)
    ob.data.transform(m)
    ob.rotation_euler = (0, 0, 0)
    ob.scale = (1, 1, 1)
    return ob


def _join(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = name
    return ob


def _finish(ob, loc, ink=0.004):
    # move origin to the given point (grip / base)
    ob.location = loc
    outline(ob, ink)
    return ob


def notebook(loc=(0, 0, 0), open_=False):
    c = toon('leather', (0.36, 0.22, 0.13), shade=0.6)
    pg = toon('pages', (0.93, 0.87, 0.72), shade=0.75)
    a = _new(bpy.ops.mesh.primitive_cube_add, 'nb_cover', c, size=1)
    a.scale = (0.15, 0.21, 0.03) if not open_ else (0.30, 0.21, 0.012)
    _bake(a)
    b = _new(bpy.ops.mesh.primitive_cube_add, 'nb_pages', pg, size=1, location=(0.004, 0, 0.0))
    b.scale = (0.142, 0.198, 0.024) if not open_ else (0.29, 0.20, 0.016)
    _bake(b)
    b.location = (0.006, 0, 0.003 if open_ else 0)
    bpy.context.view_layer.update()
    b.data.transform(Matrix.Translation(b.location)); b.location = (0, 0, 0)
    ob = _join([a, b], 'notebook')
    return _finish(ob, loc)


def stone(loc=(0, 0, 0), r=0.07):
    ob = _new(bpy.ops.mesh.primitive_ico_sphere_add, 'stone', toon('stone', (0.40, 0.38, 0.36), shade=0.6),
              subdivisions=2, radius=r)
    rnd = random.Random(3)
    for v in ob.data.vertices:
        v.co *= rnd.uniform(0.85, 1.1)
    ob.scale = (1.0, 0.85, 0.7)
    _bake(ob)
    return _finish(ob, loc)


def rose(loc=(0, 0, 0), dried=False):
    red = toon('rose' + ('d' if dried else ''), (0.55, 0.12, 0.14) if dried else (0.80, 0.06, 0.10), shade=0.55)
    grn = toon('stem', (0.20, 0.42, 0.18), shade=0.6)
    parts = []
    for i in range(6):
        a = i / 6 * 2 * math.pi
        p = _new(bpy.ops.mesh.primitive_uv_sphere_add, f'petal{i}', red, radius=0.022,
                 location=(0.014 * math.cos(a), 0.014 * math.sin(a), 0.20), segments=12, ring_count=8)
        p.scale = (1, 1, 0.8)
        parts.append(p)
    c = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'bud', red, radius=0.02, location=(0, 0, 0.215),
             segments=12, ring_count=8)
    parts.append(c)
    st = _new(bpy.ops.mesh.primitive_cylinder_add, 'stem', grn, radius=0.004, depth=0.20, location=(0, 0, 0.10),
              vertices=8)
    parts.append(st)
    lf = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'leaf', grn, radius=0.02, location=(0.015, 0, 0.11),
              segments=8, ring_count=6)
    lf.scale = (1.0, 0.3, 0.5)
    parts.append(lf)
    for p in parts:
        bpy.context.view_layer.update()
        _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    ob = _join(parts, 'rose')
    return _finish(ob, loc, 0.002)


def sack(loc=(0, 0, 0), color=(0.88, 0.84, 0.74), size=0.22, name='sack'):
    ob = _new(bpy.ops.mesh.primitive_uv_sphere_add, name, toon(name + 'm', color, shade=0.65),
              radius=size, segments=24, ring_count=12)
    for v in ob.data.vertices:
        if v.co.z < 0:
            v.co.z *= 0.6
        v.co.x *= 1 + 0.1 * (v.co.z < 0)
    tie = _new(bpy.ops.mesh.primitive_cone_add, name + 'tie', toon(name + 'm', color), radius1=size * 0.35,
               radius2=size * 0.15, depth=size * 0.5, location=(0, 0, size * 1.05))
    bpy.context.view_layer.update()
    tie.data.transform(Matrix.Translation(tie.location)); tie.location = (0, 0, 0)
    ob = _join([ob, tie], name)
    ob.data.transform(Matrix.Translation((0, 0, size * 0.6)))
    return _finish(ob, loc)


def purse(loc=(0, 0, 0)):
    return sack(loc, (0.45, 0.28, 0.15), 0.045, 'purse')


def coins(loc=(0, 0, 0), n=5):
    parts = []
    g = toon('gold', (0.95, 0.75, 0.25), shade=0.7, spec=0.3)
    for i in range(n):
        c = _new(bpy.ops.mesh.primitive_cylinder_add, f'coin{i}', g, radius=0.012, depth=0.003,
                 location=(0.006 * i, 0.003 * (i % 2), 0.002 * i), vertices=16)
        bpy.context.view_layer.update()
        c.data.transform(Matrix.Translation(c.location)); c.location = (0, 0, 0)
        parts.append(c)
    return _finish(_join(parts, 'coins'), loc, 0.001)


def letter(loc=(0, 0, 0)):
    ob = _new(bpy.ops.mesh.primitive_cube_add, 'letter', toon('paper', (0.95, 0.93, 0.86), shade=0.8),
              size=1, smooth=False)
    ob.scale = (0.12, 0.08, 0.004)
    _bake(ob)
    return _finish(ob, loc, 0.0015)


def bread(loc=(0, 0, 0)):
    ob = _new(bpy.ops.mesh.primitive_torus_add, 'bread', toon('bread', (0.82, 0.58, 0.32), shade=0.65),
              major_radius=0.09, minor_radius=0.04)
    ob.scale = (1, 1, 0.6)
    _bake(ob)
    mid = _new(bpy.ops.mesh.primitive_cylinder_add, 'breadmid', toon('bread', (0.82, 0.58, 0.32)),
               radius=0.08, depth=0.02)
    return _finish(_join([ob, mid], 'bread'), loc)


def shovel(loc=(0, 0, 0)):
    w = toon('wood', (0.55, 0.38, 0.22), shade=0.6)
    h = _new(bpy.ops.mesh.primitive_cylinder_add, 'shaft', w, radius=0.016, depth=1.2, location=(0, 0, 0.6),
             vertices=10)
    bl = _new(bpy.ops.mesh.primitive_cube_add, 'blade', toon('iron', (0.45, 0.45, 0.47), shade=0.6),
              size=1, location=(0, 0, -0.10), smooth=False)
    bl.scale = (0.20, 0.02, 0.26)
    for p in (h, bl):
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    ob = _join([h, bl], 'shovel')
    return _finish(ob, loc)


def staff(loc=(0, 0, 0), crook=False, h=1.5):
    w = toon('staffwood', (0.45, 0.30, 0.18), shade=0.6)
    s = _new(bpy.ops.mesh.primitive_cylinder_add, 'staff', w, radius=0.016, depth=h, location=(0, 0, h / 2),
             vertices=10)
    parts = [s]
    if crook:
        c = _new(bpy.ops.mesh.primitive_torus_add, 'crook', w, major_radius=0.06, minor_radius=0.016,
                 location=(0.06, 0, h), rotation=(math.pi / 2, 0, 0))
        for v in c.data.vertices:
            pass
        parts.append(c)
    for p in parts:
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    ob = _join(parts, 'staff') if len(parts) > 1 else parts[0]
    return _finish(ob, loc)


def ladder(loc=(0, 0, 0), h=3.0):
    w = toon('ladderwood', (0.58, 0.42, 0.26), shade=0.6)
    parts = []
    for x in (-0.22, 0.22):
        parts.append(_new(bpy.ops.mesh.primitive_cylinder_add, 'rail', w, radius=0.025, depth=h,
                          location=(x, 0, h / 2), vertices=8))
    for i in range(int(h / 0.32)):
        parts.append(_new(bpy.ops.mesh.primitive_cylinder_add, 'rung', w, radius=0.018, depth=0.44,
                          location=(0, 0, 0.3 + i * 0.32), rotation=(0, math.pi / 2, 0), vertices=8))
    for p in parts:
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    return _finish(_join(parts, 'ladder'), loc)


def hammer(loc=(0, 0, 0)):
    h = _new(bpy.ops.mesh.primitive_cylinder_add, 'hh', toon('wood', (0.55, 0.38, 0.22)), radius=0.012,
             depth=0.30, location=(0, 0, 0.15), vertices=8)
    hd = _new(bpy.ops.mesh.primitive_cube_add, 'hd', toon('iron', (0.45, 0.45, 0.47)), size=1,
              location=(0, 0, 0.30), smooth=False)
    hd.scale = (0.10, 0.035, 0.035)
    for p in (h, hd):
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    return _finish(_join([h, hd], 'hammer'), loc)


def shroud(loc=(0, 0, 0), length=1.7):
    ob = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'shroud', toon('shroudm', (0.97, 0.97, 0.95), shade=0.78),
              radius=1, segments=24, ring_count=12)
    ob.scale = (length / 2, 0.22, 0.17)
    _bake(ob)
    return _finish(ob, loc)


def cloth(loc=(0, 0, 0)):
    ob = _new(bpy.ops.mesh.primitive_cube_add, 'cloth', toon('shroudm', (0.97, 0.97, 0.95), shade=0.78), size=1)
    ob.scale = (0.30, 0.22, 0.10)
    _bake(ob)
    bv = ob.modifiers.new('b', 'BEVEL'); bv.width = 0.02; bv.segments = 3
    return _finish(ob, loc)


def scale_balance(loc=(0, 0, 0)):
    b = toon('brass', (0.85, 0.65, 0.30), shade=0.6, spec=0.3)
    parts = [_new(bpy.ops.mesh.primitive_cylinder_add, 'post', b, radius=0.008, depth=0.30, location=(0, 0, 0.15)),
             _new(bpy.ops.mesh.primitive_cylinder_add, 'beam', b, radius=0.006, depth=0.32, location=(0, 0, 0.30),
                  rotation=(0, math.pi / 2, 0))]
    for x in (-0.15, 0.15):
        parts.append(_new(bpy.ops.mesh.primitive_cylinder_add, 'pan', b, radius=0.06, depth=0.01,
                          location=(x, 0, 0.18)))
        for dx in (-0.04, 0.04):
            parts.append(_new(bpy.ops.mesh.primitive_cylinder_add, 'chain', b, radius=0.002, depth=0.12,
                              location=(x + dx * 0.5, 0, 0.24), vertices=6))
    for p in parts:
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    return _finish(_join(parts, 'balance'), loc, 0.002)


def sheep(loc=(0, 0, 0), seed=0):
    rnd = random.Random(seed)
    wool = toon('wool', (0.93, 0.91, 0.86), shade=0.72)
    dark = toon('sheepface', (0.20, 0.17, 0.15), shade=0.6)
    parts = []
    for i in range(9):
        parts.append(_new(bpy.ops.mesh.primitive_uv_sphere_add, 'w', wool, radius=rnd.uniform(0.15, 0.2),
                          location=(rnd.uniform(-0.12, 0.12), rnd.uniform(-0.28, 0.28), 0.55 + rnd.uniform(-0.05, 0.08)),
                          segments=12, ring_count=8))
    h = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'h', dark, radius=0.10, location=(0, -0.42, 0.62),
             segments=12, ring_count=8)
    h.scale = (0.8, 1.2, 0.9)
    parts.append(h)
    for p in parts:
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    body = _finish(_join(parts, f'sheep{seed}'), loc)
    legs = []
    for x in (-0.1, 0.1):
        for y in (-0.22, 0.22):   # legs pivot at the hip so they can swing
            lg = _new(bpy.ops.mesh.primitive_cylinder_add, 'l', dark, radius=0.025, depth=0.45,
                      location=(0, 0, -0.225), vertices=8)
            bpy.context.view_layer.update(); _bake(lg)
            lg.data.transform(Matrix.Translation(lg.location)); lg.location = (0, 0, 0)
            lg.parent = body
            lg.location = (x, y, 0.45)
            lg['phase'] = (0.0 if (x < 0) == (y < 0) else math.pi)   # diagonal pairs
            legs.append(lg)
    return body


def animate_herd_animal(ob, path, f0, f1, fps, seed=0, step=0.55, graze=True):
    """Walk an animal (with .legs) along path(u)->Vector for u in 0..1 between frames
    f0..f1: legs swing with the distance covered, the body bobs, and it stops now and
    then to graze (head down) before walking on."""
    import random as _r
    rnd = _r.Random(seed)
    n = f1 - f0
    # speed profile: walk with a few pauses (0 = stopped), smoothed
    w = []
    while len(w) < n + 1:
        if graze and rnd.random() < 0.35:
            w += [0.0] * int(rnd.uniform(0.6, 1.4) * fps)
        w += [1.0] * int(rnd.uniform(1.2, 2.5) * fps)
    w = w[:n + 1]
    k = max(1, int(0.25 * fps))
    sm = [sum(w[max(0, i - k):i + k + 1]) / len(w[max(0, i - k):i + k + 1]) for i in range(n + 1)]
    cum = [0.0]
    for v in sm[1:]:
        cum.append(cum[-1] + v)
    tot = cum[-1] or 1.0
    base_rz = ob.rotation_euler.z
    L = 0.0
    prev = path(0.0)
    for i in range(n + 1):
        f = f0 + i
        u = cum[i] / tot
        pos = path(u)
        L += (pos - prev).length
        prev = pos
        ph = 2 * math.pi * L / step
        mv = sm[i]
        ob.location = pos + Vector((0, 0, 0.025 * abs(math.sin(ph)) * mv))
        ob.rotation_euler = (math.radians(4 * (1 - mv) if graze else 0) + math.radians(1.5 * math.sin(ph) * mv),
                             math.radians(2.0 * math.sin(ph) * mv), base_rz)
        ob.keyframe_insert('location', frame=f)
        ob.keyframe_insert('rotation_euler', frame=f)
        for lg in [c for c in ob.children if 'phase' in c]:
            lg.rotation_euler = (math.radians(24 * math.sin(ph + lg['phase']) * mv), 0, 0)
            lg.keyframe_insert('rotation_euler', frame=f)


def cow(loc=(0, 0, 0)):
    brown = toon('cowb', (0.58, 0.32, 0.18), shade=0.6)
    white = toon('coww', (0.95, 0.93, 0.88), shade=0.7)
    horn = toon('horn', (0.88, 0.84, 0.70), shade=0.7)
    parts = []
    body = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'body', brown, radius=1, location=(0, 0, 1.0))
    body.scale = (0.32, 0.75, 0.36)
    parts.append(body)
    patch = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'patch', white, radius=1, location=(0.06, 0.1, 1.05))
    patch.scale = (0.30, 0.45, 0.30)
    parts.append(patch)
    head = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'head', brown, radius=1, location=(0, -0.86, 1.15))
    head.scale = (0.17, 0.26, 0.17)
    parts.append(head)
    face = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'face', white, radius=1, location=(0, -1.0, 1.10))
    face.scale = (0.12, 0.14, 0.13)
    parts.append(face)
    for sx in (-1, 1):
        parts.append(_new(bpy.ops.mesh.primitive_cone_add, 'horn', horn, radius1=0.03, radius2=0.005, depth=0.16,
                          location=(sx * 0.13, -0.80, 1.32), rotation=(0, sx * 0.9, 0)))
        parts.append(_new(bpy.ops.mesh.primitive_uv_sphere_add, 'ear', brown, radius=0.06,
                          location=(sx * 0.19, -0.78, 1.22), segments=10, ring_count=6))
        for y in (-0.45, 0.45):
            parts.append(_new(bpy.ops.mesh.primitive_cylinder_add, 'leg', brown, radius=0.06, depth=0.75,
                              location=(sx * 0.17, y, 0.38), vertices=10))
    for p in parts:
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    return _finish(_join(parts, 'cow'), loc, 0.008)


def box(name, size, color, loc=(0, 0, 0)):
    ob = _new(bpy.ops.mesh.primitive_cube_add, name, toon(name + 'm', color, shade=0.62), size=1, smooth=False)
    ob.scale = size
    _bake(ob)
    ob.data.transform(Matrix.Translation((0, 0, size[2] / 2)))
    return _finish(ob, loc)


def chair(loc=(0, 0, 0), heading=0.0, seat=0.48):
    w = toon('chairwood', (0.45, 0.28, 0.16), shade=0.6)
    cu = toon('cushion', (0.55, 0.20, 0.16), shade=0.6)
    parts = [_new(bpy.ops.mesh.primitive_cube_add, 'seat', cu, size=1, location=(0, 0.02, seat), smooth=False)]
    parts[0].scale = (0.52, 0.50, 0.08)
    back = _new(bpy.ops.mesh.primitive_cube_add, 'back', w, size=1, location=(0, 0.26, seat + 0.42), smooth=False)
    back.scale = (0.54, 0.06, 0.80)
    parts.append(back)
    for x in (-0.23, 0.23):
        for y in (-0.21, 0.24):
            parts.append(_new(bpy.ops.mesh.primitive_cylinder_add, 'leg', w, radius=0.03, depth=seat,
                              location=(x, y, seat / 2), vertices=8))
        arm = _new(bpy.ops.mesh.primitive_cube_add, 'arm', w, size=1, location=(x * 1.1, 0.0, seat + 0.24), smooth=False)
        arm.scale = (0.06, 0.50, 0.05)
        parts.append(arm)
    for p in parts:
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    ob = _join(parts, 'chair')
    ob.rotation_euler = (0, 0, math.radians(heading))
    return _finish(ob, loc)


def mound(loc=(0, 0, 0), length=2.0, heading=0.0):
    ob = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'mound', toon('earth', (0.42, 0.30, 0.20), shade=0.6),
              radius=1, segments=24, ring_count=12)
    ob.scale = (0.75, length / 2, 0.42)
    _bake(ob)
    ob.rotation_euler = (0, 0, math.radians(heading))
    return _finish(ob, loc, 0.006)


def mat(loc=(0, 0, 0), size=(1.6, 1.0), color=(0.55, 0.45, 0.28), heading=0.0):
    ob = _new(bpy.ops.mesh.primitive_cube_add, 'mat', toon('matm', color, shade=0.75), size=1, smooth=False)
    ob.scale = (size[0], size[1], 0.015)
    _bake(ob)
    ob.rotation_euler = (0, 0, math.radians(heading))
    ob.location = loc
    return ob


def teapot(loc=(0, 0, 0)):
    b = toon('clay', (0.62, 0.36, 0.22), shade=0.6)
    body = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'pot', b, radius=0.08, location=(0, 0, 0.07))
    body.scale = (1, 1, 0.85)
    sp = _new(bpy.ops.mesh.primitive_cone_add, 'spout', b, radius1=0.02, radius2=0.008, depth=0.09,
              location=(0.09, 0, 0.09), rotation=(0, 1.0, 0))
    parts = [body, sp]
    for p in parts:
        bpy.context.view_layer.update(); _bake(p)
        p.data.transform(Matrix.Translation(p.location)); p.location = (0, 0, 0)
    return _finish(_join(parts, 'teapot'), loc, 0.003)


# --- round 2 props -----------------------------------------------------------------------
import os as _os
ASSETS = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'assets')


def image_mat(name, path, shade=1.0):
    """flat (unlit) material showing a picture, e.g. a written page."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(path)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = shade
    nt.links.new(tex.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def _pivot(name, parent, loc):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent
    e.location = loc
    return e


def _plane(name, mat, sx, sy, loc, parent):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    ob = bpy.context.object; ob.name = name
    ob.scale = (sx, sy, 1); _bake(ob)
    ob.data.transform(Matrix.Translation(loc))
    ob.data.materials.append(mat)
    ob.parent = parent
    return ob


def book(loc=(0, 0, 0), leaves=3, right_page='page_text_b.png', name='diary'):
    """A diary that can open and turn pages. Lies closed on its back cover (spine along y
    at x=0, the book on +x). Returns (root, cover_pivot, [leaf pivots]): turn the cover
    open with open_book(), the leaves with turn_leaf() (rotations about the spine)."""
    leather = toon('leather', (0.36, 0.22, 0.13), shade=0.6)
    pages = toon('pages', (0.93, 0.87, 0.72), shade=0.75)
    pa = image_mat('page_a', _os.path.join(ASSETS, 'page_text_a.png'), 0.95)
    pr = image_mat('page_' + right_page, _os.path.join(ASSETS, right_page), 0.95)
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    w, h = 0.15, 0.21
    back = _new(bpy.ops.mesh.primitive_cube_add, name + '_back', leather, size=1, smooth=False)
    back.scale = (w, h, 0.004); _bake(back); back.data.transform(Matrix.Translation((w / 2, 0, 0.002)))
    back.parent = root
    blk = _new(bpy.ops.mesh.primitive_cube_add, name + '_block', pages, size=1, smooth=False)
    blk.scale = (w - 0.006, h - 0.008, 0.016); _bake(blk); blk.data.transform(Matrix.Translation((w / 2, 0, 0.012)))
    blk.parent = root
    _plane(name + '_rpage', pr, w - 0.008, h - 0.01, (w / 2, 0, 0.0204), root)
    cov = _pivot(name + '_cover', root, (0, 0, 0.0215 + 0.0004 * leaves))
    cb = _new(bpy.ops.mesh.primitive_cube_add, name + '_coverb', leather, size=1, smooth=False)
    cb.scale = (w, h, 0.004); _bake(cb); cb.data.transform(Matrix.Translation((w / 2, 0, 0.0022)))
    cb.parent = cov
    _plane(name + '_lpage', pa, w - 0.008, h - 0.01, (w / 2, 0, -0.0004), cov)
    lv = []
    for i in range(leaves):
        pv = _pivot(f'{name}_leaf{i}', root, (0, 0, 0.0207 + 0.0004 * i))
        _plane(f'{name}_leafp{i}', pa, w - 0.009, h - 0.011, ((w - 0.009) / 2, 0, 0), pv)
        lv.append(pv)
    for ob in (back, cb):
        outline(ob, 0.003)
    root.location = loc
    return root, cov, lv


def turn(pivot, f0, f1, opened=True, rest=0.0, lift=0.0):
    """turn a cover/leaf about the spine from its rest side to the other side (or back)
    between frames f0 and f1, with a soft ease (a page lifts and falls)."""
    a0, a1 = (0.0, -(math.pi - 0.012 - rest)) if opened else (-(math.pi - 0.012 - rest), 0.0)
    for f, a in ((f0, a0), (f1, a1)):
        pivot.rotation_euler = (0, a, 0)
        pivot.keyframe_insert('rotation_euler', frame=f)


def rope_curve(name, n=4, radius=0.009, color=(0.70, 0.60, 0.42)):
    """a rope as a poly curve with n points (set and key the points later)."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    sp = cu.splines.new('POLY')
    sp.points.add(n - 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(toon(name + 'm', color, shade=0.6))
    return ob


def set_rope(ob, pts, frame=None):
    sp = ob.data.splines[0]
    for i, q in enumerate(pts):
        sp.points[i].co = (q[0], q[1], q[2], 1.0)
        if frame is not None:
            sp.points[i].keyframe_insert('co', frame=frame)


def clump(loc=(0, 0, 0), r=0.06, name='clump'):
    ob = _new(bpy.ops.mesh.primitive_ico_sphere_add, name, toon('earthc', (0.40, 0.27, 0.17), shade=0.6),
              subdivisions=2, radius=r)
    rnd = random.Random(len(name))
    for v in ob.data.vertices:
        v.co *= rnd.uniform(0.75, 1.15)
    ob.scale = (1.3, 1.0, 0.6); _bake(ob)
    return _finish(ob, loc, 0.002)


def shroud2(loc=(0, 0, 0), length=1.75, name='kafan'):
    """a body wrapped in a white shroud, tied at the head, waist and feet; lying along x,
    resting on the ground at loc (its lowest point)."""
    white = toon('shroudm', (0.97, 0.97, 0.95), shade=0.78)
    tie = toon('shroudtie', (0.86, 0.84, 0.78), shade=0.7)
    parts = []
    body = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'sb', white, radius=1, segments=32, ring_count=16)
    for v in body.data.vertices:              # a body shape: broader at the shoulders
        x = v.co.x
        sh = 1.0 + 0.18 * math.exp(-((x + 0.45) / 0.25) ** 2) - 0.25 * max(0.0, x - 0.5)
        v.co.y *= sh; v.co.z *= sh
    body.scale = (length / 2, 0.24, 0.16); _bake(body)
    body.data.transform(Matrix.Translation((0, 0, 0.16)))
    parts.append(body)
    head = _new(bpy.ops.mesh.primitive_uv_sphere_add, 'sh', white, radius=1, segments=24, ring_count=12,
                location=(-length / 2 + 0.02, 0, 0.17))
    head.scale = (0.16, 0.14, 0.13); _bake(head); head.data.transform(Matrix.Translation(head.location)); head.location = (0, 0, 0)
    parts.append(head)
    for x, ry, rz in ((-length / 2 + 0.24, 0.20, 0.17), (0.0, 0.25, 0.18), (length / 2 - 0.18, 0.17, 0.13)):
        t = _new(bpy.ops.mesh.primitive_torus_add, 'st', tie, major_radius=1, minor_radius=0.06,
                 location=(x, 0, 0.16), rotation=(0, math.pi / 2, 0))
        bpy.context.view_layer.update(); _bake(t)            # rotation first (ring across the body)
        t.scale = (1, ry, rz); _bake(t)                       # then its size
        t.data.transform(Matrix.Translation(t.location)); t.location = (0, 0, 0)
        for v in t.data.vertices:
            pass
        parts.append(t)
    ob = _join(parts, name)
    return _finish(ob, loc, 0.004)


def cow2(loc=(0, 0, 0), name='cow'):
    """a brown cow with a white blaze (head towards -y). Returns (body, head pivot, tail pivot)."""
    brown = toon('cowb2', (0.56, 0.32, 0.19), shade=0.6)
    dark = toon('cowd2', (0.30, 0.18, 0.12), shade=0.6)
    white = toon('coww2', (0.95, 0.93, 0.88), shade=0.72)
    pink = toon('cowp2', (0.86, 0.62, 0.58), shade=0.7)
    horn = toon('horn2', (0.90, 0.85, 0.70), shade=0.7)
    hoof = toon('hoof2', (0.16, 0.12, 0.10), shade=0.6)

    def ell(nm, mat, c, r, rot=(0, 0, 0), segs=24):
        o = _new(bpy.ops.mesh.primitive_uv_sphere_add, nm, mat, radius=1, segments=segs, ring_count=segs // 2,
                 location=c, rotation=rot)
        o.scale = r
        bpy.context.view_layer.update()
        _bake(o); o.data.transform(Matrix.Translation(o.location)); o.location = (0, 0, 0)
        return o

    def cyl(nm, mat, a, b, r1, r2):
        a, b = Vector(a), Vector(b)
        d = b - a
        o = _new(bpy.ops.mesh.primitive_cone_add, nm, mat, radius1=r1, radius2=r2, depth=d.length, vertices=14,
                 location=(a + b) / 2)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        _bake(o); o.data.transform(Matrix.Translation(o.location)); o.location = (0, 0, 0)
        return o

    P = [ell('barrel', brown, (0, 0.05, 1.02), (0.36, 0.78, 0.40)),
         ell('chest', brown, (0, -0.52, 1.05), (0.34, 0.34, 0.40)),
         ell('hips', brown, (0, 0.62, 1.10), (0.34, 0.34, 0.34)),
         ell('withers', brown, (0, -0.45, 1.28), (0.22, 0.30, 0.14)),
         ell('belly', brown, (0, 0.05, 0.86), (0.30, 0.55, 0.22)),
         ell('dewlap', brown, (0, -0.80, 0.92), (0.10, 0.16, 0.20)),
         ell('udder', pink, (0, 0.52, 0.70), (0.15, 0.15, 0.10)),
         ell('neck', brown, (0, -0.80, 1.18), (0.20, 0.26, 0.24), rot=(0.5, 0, 0))]
    for sx in (-1, 1):
        for y, top in ((-0.48, 1.0), (0.58, 1.02)):
            front = y < 0
            P.append(ell('thigh', brown, (sx * 0.20, y + (0.0 if front else 0.04), 0.78),
                         (0.11, 0.17 if not front else 0.13, 0.26)))
            knee = (sx * 0.19, y + (0.02 if front else 0.10), 0.42)
            P.append(cyl('upleg', brown, (sx * 0.20, y, 0.70), knee, 0.075, 0.055))
            P.append(cyl('lowleg', brown, knee, (sx * 0.19, y + (0.0 if front else 0.06), 0.07), 0.05, 0.042))
            P.append(cyl('hoof', hoof, (sx * 0.19, y + (0.0 if front else 0.06), 0.08),
                         (sx * 0.19, y + (-0.02 if front else 0.04), 0.0), 0.046, 0.055))
    body = _join(P, name)
    for poly in body.data.polygons:
        poly.use_smooth = True
    _finish(body, loc, 0.008)
    # head (pivot at the end of the neck)
    hp = _pivot(name + '_headpv', body, (0, -0.98, 1.26))
    H = [ell('skull', brown, (0, -0.10, 0.02), (0.16, 0.20, 0.15)),
         ell('face', brown, (0, -0.28, -0.08), (0.12, 0.20, 0.12), rot=(-0.5, 0, 0)),
         ell('blaze', white, (0, -0.25, -0.03), (0.07, 0.16, 0.10), rot=(-0.5, 0, 0)),
         ell('muzzle', pink, (0, -0.42, -0.20), (0.11, 0.10, 0.08)),
         ell('nostrilL', dark, (0.04, -0.50, -0.19), (0.018, 0.012, 0.014), segs=10),
         ell('nostrilR', dark, (-0.04, -0.50, -0.19), (0.018, 0.012, 0.014), segs=10),
         ell('eyeL', dark, (0.13, -0.17, 0.04), (0.025, 0.03, 0.03), segs=12),
         ell('eyeR', dark, (-0.13, -0.17, 0.04), (0.025, 0.03, 0.03), segs=12)]
    for sx in (-1, 1):
        H.append(ell('ear', brown, (sx * 0.22, -0.02, 0.08), (0.11, 0.04, 0.05), rot=(0, sx * 0.3, 0)))
        H.append(cyl('horn', horn, (sx * 0.12, -0.04, 0.14), (sx * 0.24, -0.08, 0.24), 0.03, 0.008))
    head = _join(H, name + '_head')
    for poly in head.data.polygons:
        poly.use_smooth = True
    head.parent = hp
    outline(head, 0.006)
    # halter rope round the muzzle and behind the ears
    tp = _pivot(name + '_tailpv', body, (0, 0.92, 1.18))
    tail = _join([cyl('tail', brown, (0, 0, 0), (0, 0.06, -0.62), 0.025, 0.015),
                  ell('tuft', dark, (0, 0.07, -0.70), (0.05, 0.05, 0.11), segs=12)], name + '_tail')
    tail.parent = tp
    outline(tail, 0.004)
    return body, hp, tp


def animate_cow(hp, tp, f0, f1, fps, seed=0, look=None):
    """idle life: the head bobs and turns a little, the tail swishes now and then."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.3) for _ in range(4)]
    for f in range(f0, f1 + 1, 2):
        t = f / fps
        hp.rotation_euler = (0.10 * math.sin(t * 0.9 + ph[0]) + 0.05,
                             0.0, 0.18 * math.sin(t * 0.45 + ph[1]) + (look or 0.0))
        hp.keyframe_insert('rotation_euler', frame=f)
        sw = math.sin(t * 2.6 + ph[2]) * (0.5 + 0.5 * math.sin(t * 0.7 + ph[3]))
        tp.rotation_euler = (0.15, 0.35 * sw, 0.0)
        tp.keyframe_insert('rotation_euler', frame=f)


def burst(loc=(0, 0, 0)):
    """an anime impact flash: a flat white star that faces the camera (-y)."""
    n = 8
    pts = [(0, 0, 0)]
    for i in range(2 * n):
        r = 1.0 if i % 2 == 0 else 0.42
        a = math.pi * i / n
        pts.append((r * math.cos(a), 0, r * math.sin(a)))
    faces = [(0, i + 1, (i + 1) % (2 * n) + 1) for i in range(2 * n)]
    me = bpy.data.meshes.new('burst')
    me.from_pydata(pts, [], faces)
    ob = bpy.data.objects.new('burst', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(flat('burstm', (1.0, 0.97, 0.80), 1.2))
    ob.location = loc
    return ob
