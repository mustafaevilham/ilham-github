"""Render one shot in Blender (Cycles CPU): a Flow image on a plane in 3D space, a moving
camera, drifting dust/light motes in front of and behind the image for real parallax, and an
optional 'memory' (flashback) look.

usage: python blender_shot.py IMAGE OUT_DIR SECONDS MOVE [--fps 120] [--res 1920x1080]
                              [--memory] [--night] [--samples 4] [--seed N]
MOVE: push_in | pull_out | pan_left | pan_right | rise | orbit
Writes OUT_DIR/f0001.png ...
"""
import argparse, json, math, os, random, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import puppet_rig

ap = argparse.ArgumentParser()
ap.add_argument('image'); ap.add_argument('out'); ap.add_argument('seconds', type=float)
ap.add_argument('move'); ap.add_argument('--fps', type=int, default=120)
ap.add_argument('--res', default='1920x1080'); ap.add_argument('--samples', type=int, default=4)
ap.add_argument('--memory', action='store_true'); ap.add_argument('--night', action='store_true')
ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--start', type=int, default=1); ap.add_argument('--end', type=int, default=0)
ap.add_argument('--rig', help='landmarks json (landmarks.py): animate the picture as a puppet')
ap.add_argument('--audio', help='speech wav that drives the talking mouth')
ap.add_argument('--audio-start', type=float, default=0.0)
ap.add_argument('--talk', default='none', help="none | largest | face index")
ap.add_argument('--calm', action='store_true', help='smaller idle motion')
a = ap.parse_args()
random.seed(a.seed)
RW, RH = map(int, a.res.split('x'))
NF = max(2, round(a.seconds * a.fps))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = a.samples
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0
sc.cycles.transparent_max_bounces = 8
sc.render.film_transparent = False
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = RW, RH
sc.render.resolution_percentage = 100
sc.render.fps = a.fps
sc.frame_start, sc.frame_end = 1, NF
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.image_settings.compression = 10
sc.render.filepath = a.out.rstrip('/') + '/f'
world = bpy.data.worlds.new('w'); sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)


def emission_mat(name, image=None, color=(1, 1, 1), strength=1.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength
    if image is not None:
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = image; tex.interpolation = 'Cubic'
        tex.extension = 'EXTEND'
        src = tex.outputs['Color']
        if a.rig:   # inside of the mouth: darken where the lips are pulled apart
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'dark'
            dk = nt.nodes.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MIX'
            dk.inputs['B'].default_value = (0.045, 0.012, 0.010, 1)
            nt.links.new(at.outputs['Fac'], dk.inputs['Factor'])
            nt.links.new(src, dk.inputs['A'])
            src = dk.outputs['Result']
        if a.memory:   # warm, slightly faded sepia look for flashbacks
            hsv = nt.nodes.new('ShaderNodeHueSaturation')
            hsv.inputs['Saturation'].default_value = 0.55
            nt.links.new(src, hsv.inputs['Color'])
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 0.35
            mix.inputs['B'].default_value = (1.0, 0.82, 0.58, 1)
            nt.links.new(hsv.outputs['Color'], mix.inputs['A'])
            src = mix.outputs['Result']
        nt.links.new(src, em.inputs['Color'])
    else:
        em.inputs['Color'].default_value = (*color, 1)
    if alpha < 1.0:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


# --- the image plane ---------------------------------------------------------------------
img = bpy.data.images.load(a.image)
iw, ih = img.size
PH = 10.0
PW = PH * iw / ih
rig = None
if a.rig:
    lm = json.load(open(a.rig))
    talk = None
    if a.talk == 'largest' and lm.get('faces'):
        talk = max(range(len(lm['faces'])),
                   key=lambda i: np.ptp(np.array(lm['faces'][i]['oval'])[:, 0]))
    elif a.talk not in ('none', 'largest'):
        talk = int(a.talk) if int(a.talk) < len(lm.get('faces', [])) else None
    env = None
    if a.audio and talk is not None:
        env = puppet_rig.load_envelope(a.audio, a.audio_start, a.seconds, a.fps)
    rig = puppet_rig.Rig(lm, a.seconds, a.fps, seed=a.seed, talk_face=talk,
                         envelope=env, calm=a.calm)
    # landmarks are in the analysed image's pixels; rescale to this image if needed
    sxy = (iw / lm['width'], ih / lm['height'])

if rig is None:
    bpy.ops.mesh.primitive_plane_add(size=1)
    plane = bpy.context.object
    plane.scale = (PW, PH, 1)
else:
    xs, ys = rig.mesh_axes(lm['width'], lm['height'])
    gx, gy = np.meshgrid(xs, ys)                        # rows: y, cols: x
    REST = np.stack([gx.ravel(), gy.ravel()], axis=1)  # pixel coords (analysed image)
    nx, ny = len(xs), len(ys)
    co = np.zeros((nx * ny, 3), np.float32)
    co[:, 0] = (REST[:, 0] / lm['width'] - 0.5) * PW
    co[:, 1] = (0.5 - REST[:, 1] / lm['height']) * PH
    REST_CO = co.copy()
    idx = np.arange(nx * ny).reshape(ny, nx)
    quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], axis=-1)
    quads = quads.reshape(-1, 4)
    me = bpy.data.meshes.new('img')
    me.vertices.add(nx * ny); me.vertices.foreach_set('co', co.ravel())
    me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.ravel().astype(np.int32))
    me.polygons.add(len(quads))
    me.polygons.foreach_set('loop_start', (np.arange(len(quads)) * 4).astype(np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(quads), 4, np.int32))
    uvv = np.stack([REST[:, 0] / lm['width'], 1 - REST[:, 1] / lm['height']], 1)
    uvl = me.uv_layers.new(name='UVMap')
    uvl.data.foreach_set('uv', uvv[quads.ravel()].astype(np.float32).ravel())
    me.attributes.new('dark', 'FLOAT', 'POINT')
    me.update(); me.validate()
    plane = bpy.data.objects.new('img', me)
    sc.collection.objects.link(plane)
    print('puppet mesh', nx, 'x', ny, '=', nx * ny, 'verts; faces', len(lm['faces']),
          'bodies', len(rig.bodies), 'talk', talk)
plane.rotation_euler = (math.radians(90), 0, 0)   # stands upright, faces -Y
plane.data.materials.append(emission_mat('img', img))

hole = None
if False:
    # dark mouth opening, just in front of the picture
    bpy.ops.mesh.primitive_plane_add(size=2)
    hole = bpy.context.object
    hole.rotation_euler = (math.radians(90), 0, 0)
    hm = bpy.data.materials.new('hole'); hm.use_nodes = True
    nt = hm.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.25
    nt.links.new(gr.outputs['Fac'], mr.inputs['Value'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.06, 0.02, 0.018, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mr.outputs['Result'], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o_.inputs['Surface'])
    hole.data.materials.append(hm)
    hole.scale = (0, 0, 0)


def pose_puppet(f):
    d = rig.displace(REST, f)
    co = REST_CO.copy()
    co[:, 0] += d[:, 0] / lm['width'] * PW
    co[:, 1] -= d[:, 1] / lm['height'] * PH
    plane.data.vertices.foreach_set('co', co.ravel())
    plane.data.attributes['dark'].data.foreach_set('value', rig.darkness(REST, f))
    plane.data.update()
    if hole is not None:
        h = rig.mouth_hole(rig.talk, f)
        if h is None:
            hole.scale = (0, 0, 0)
        else:
            cx, cy, w, hh = h
            # follow the head: displacement at the hole centre
            # follow the head and the upper lip: displacement just above the seam,
            # then sit in the middle of the gap between the lips
            dc = rig.displace(np.array([[cx, cy - 0.3]]), f)[0]
            cx, cy = cx + dc[0], cy + dc[1] + hh / 0.85 * 0.5
            hole.location = ((cx / lm['width'] - 0.5) * PW, -0.002,
                             (0.5 - cy / lm['height']) * PH)
            hole.scale = (w / 2 / lm['width'] * PW, hh / 2 / lm['height'] * PH, 1)

# --- vignette frame (dark soft ring in front of the camera, follows it) ---------------------
# --- camera -------------------------------------------------------------------------------
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam); sc.camera = cam
cam_d.sensor_fit = 'HORIZONTAL'; cam_d.sensor_width = 36; cam_d.lens = 50
cam_d.clip_start = 0.05
cam.rotation_euler = (math.radians(90), 0, 0)

aspect = RW / RH
# distance at which the frame width exactly fits the plane width / height
fov = 2 * math.atan(36 / 2 / 50)
def dist_for_width(w):
    return (w / 2) / math.tan(fov / 2)
fit = min(PW, PH * aspect)              # visible width that stays inside the image
D_FULL = dist_for_width(fit)

def place(t):
    """camera (x, y, z) at normalised time t (0..1), eased."""
    u = t * t * (3 - 2 * t)
    zoom0, zoom1 = 1.04, 1.16          # >1 = closer than full fit (keeps edges hidden)
    x0 = x1 = 0.0; z0 = z1 = 0.0
    m = a.move
    if m == 'push_in':
        pass
    elif m == 'pull_out':
        zoom0, zoom1 = 1.16, 1.04
    elif m in ('pan_left', 'pan_right'):
        zoom0 = zoom1 = 1.14
        span = (fit - fit / 1.14) / 2 * 0.9
        x0, x1 = (span, -span) if m == 'pan_left' else (-span, span)
    elif m == 'rise':
        zoom0 = zoom1 = 1.14
        span = (fit / aspect - fit / aspect / 1.14) / 2 * 0.9
        z0, z1 = -span, span
    elif m == 'orbit':
        zoom0, zoom1 = 1.10, 1.14
        span = (fit - fit / 1.12) / 2 * 0.8
        x0, x1 = -span, span
    zoom = zoom0 + (zoom1 - zoom0) * u
    return (x0 + (x1 - x0) * u, -D_FULL / zoom, z0 + (z1 - z0) * u)

KEY = 6
for f in list(range(1, NF + 1, KEY)) + [NF]:
    x, y, z = place((f - 1) / (NF - 1))
    cam.location = (x, y, z)
    cam.keyframe_insert('location', frame=f)
    if a.move == 'orbit':
        cam.rotation_euler = (math.radians(90), 0, math.radians(-1.2 + 2.4 * (f - 1) / (NF - 1)))
        cam.keyframe_insert('rotation_euler', frame=f)

# --- floating dust / light motes between camera and image (real parallax) ---------------
mote_col = (1.0, 0.86, 0.6) if not a.night else (0.7, 0.8, 1.0)
motes = []
for i in range(40):
    depth = random.uniform(0.15, 0.95)          # fraction of the way from camera to plane
    y = -D_FULL * (1 - depth)
    half_w = (D_FULL * (1 - depth)) * math.tan(fov / 2) * 1.3
    x = random.uniform(-half_w, half_w)
    z = random.uniform(-half_w / aspect, half_w / aspect)
    r = random.uniform(0.002, 0.007) * D_FULL * (1 - depth) / 3
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=8, ring_count=6, location=(x, y, z))
    s = bpy.context.object
    s.data.materials.append(emission_mat(f'm{i}', color=mote_col, strength=0.9,
                                         alpha=random.uniform(0.10, 0.30)))
    vx, vz = random.uniform(-0.02, 0.02), random.uniform(0.005, 0.03)
    for f in (1, NF):
        tt = (f - 1) / a.fps
        s.location = (x + vx * tt * D_FULL / 10, y, z + vz * tt * D_FULL / 10)
        s.keyframe_insert('location', frame=f)
    motes.append(s)

for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:
            fcs = [fc for l in ad.action.layers for st in l.strips
                   for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR' if ob in motes else 'BEZIER'

sc.frame_start = a.start
sc.frame_end = a.end or NF
if rig is None:
    bpy.ops.render.render(animation=True)
else:
    base = a.out.rstrip('/') + '/f'
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        pose_puppet(f)
        sc.render.filepath = f'{base}{f:04d}.png'
        bpy.ops.render.render(write_still=True)
print('rendered', sc.frame_start, sc.frame_end)
