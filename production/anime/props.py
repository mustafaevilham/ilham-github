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
    ob = _new(bpy.ops.mesh.primitive_ico_sphere_add, 'stone', toon('stone', (0.55, 0.53, 0.50), shade=0.6),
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
