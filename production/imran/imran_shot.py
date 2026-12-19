"""Blender: one still of the animatic brought to life without changing it: the picture on a
finely subdivided plane, pushed into depth by its depth map, filmed by a slowly moving
camera (push-in, pan, pull-out, small orbit), so near things move against far ones.
usage: venv/bin/python imran_shot.py K SECONDS OUTDIR"""
import sys, math, os
import bpy
from mathutils import Vector
k, secs, out = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
S = '/tmp/claude-0/s/320426019505/scratchpad/imran'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.cycles.filter_width = 1.2
sc.render.use_persistent_data = True
sc.cycles.use_adaptive_sampling = False
sc.cycles.tile_size = 2048
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 94
FPS = 30
sc.render.fps = FPS
N = max(2, int(round(secs * FPS)))
sc.frame_start, sc.frame_end = 1, N
W, H = 16.0, 9.0
bpy.ops.mesh.primitive_grid_add(x_subdivisions=320, y_subdivisions=180, size=1)
pl = bpy.context.object
pl.scale = (W, H, 1); bpy.ops.object.transform_apply(scale=True)
pl.rotation_euler = (math.pi / 2, 0, 0)          # stands up, facing -Y
img = bpy.data.images.load(f'{S}/up/{k:02d}.png')
dep = bpy.data.images.load(f'{S}/depth/{k:02d}.png'); dep.colorspace_settings.name = 'Non-Color'
tex = bpy.data.textures.new('d', 'IMAGE'); tex.image = dep; tex.extension = 'EXTEND'
mod = pl.modifiers.new('disp', 'DISPLACE'); mod.texture = tex; mod.texture_coords = 'UV'
mod.strength = -1.1; mod.mid_level = 0.0              # near parts come toward the camera
m = bpy.data.materials.new('pic'); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage')
t.image = img; t.interpolation = 'Cubic'
nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
pl.data.materials.append(m)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
D = 30.0                                          # long lens: the picture is seen almost flat
cd.lens = 36 * D / W * 1.04                       # 4 % overscan so moves never show an edge
kind = k % 4
def ease(u): return u * u * (3 - 2 * u)
for f in range(1, N + 1):
    u = ease((f - 1) / (N - 1))
    if kind == 0:   zoom, px, pz, orb = 1.0 + 0.06 * u, 0.12 * u, 0.0, -2.2 * u
    elif kind == 1: zoom, px, pz, orb = 1.03, -0.22 + 0.44 * u, 0.0, 2.6 - 5.2 * u
    elif kind == 2: zoom, px, pz, orb = 1.06 - 0.06 * u, -0.1 * u, 0.06 * u, 2.2 * u
    else:           zoom, px, pz, orb = 1.03, 0.22 - 0.44 * u, -0.05 + 0.1 * u, -2.6 + 5.2 * u
    a = math.radians(orb)
    dist = D / zoom
    cam.location = (px + dist * math.sin(a), -dist * math.cos(a), pz)
    target = Vector((px * 0.6, 0, pz * 0.6))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, 'f')
bpy.ops.render.render(animation=True)
