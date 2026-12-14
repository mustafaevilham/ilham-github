"""Scene helpers: render settings, a painted backdrop (Flow location picture) behind 3D
characters, a shadow-catcher ground and a sun that matches the toon key light."""
import math

import bpy
from mathutils import Vector

import toon


def setup(res=(1920, 1080), fps=30, samples=4, transparent=True):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 24
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.film_transparent = transparent
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.image_settings.compression = 15
    w = bpy.data.worlds.new('w'); sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.5, 0.5, 1)
    # ambient light only softens the ground shadow (characters are emission-shaded)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    return sc


def sun(direction_to_light, strength=3.0):
    toon.set_key(direction_to_light)
    ld = bpy.data.lights.new('sun', 'SUN')
    ld.energy = strength
    ld.angle = math.radians(2.5)
    ob = bpy.data.objects.new('sun', ld)
    bpy.context.scene.collection.objects.link(ob)
    v = Vector(direction_to_light).normalized()
    ob.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    return ob


def ground(size=60):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    g = bpy.context.object
    g.name = 'ground'
    g.is_shadow_catcher = True
    m = bpy.data.materials.new('groundm'); m.use_nodes = True
    g.data.materials.append(m)
    return g


def camera(loc, look_at, lens=35, horizon=0.5):
    """horizon: where the backdrop's horizon is, as a fraction of image height from the
    top; the camera looks level and the lens is shifted to put its horizon there."""
    cd = bpy.data.cameras.new('cam')
    cd.lens = lens
    r = bpy.context.scene.render
    cd.shift_y = (horizon - 0.5) * r.resolution_y / max(r.resolution_x, r.resolution_y)
    cd.sensor_width = 36
    cam = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    aim(cam, loc, look_at)
    return cam


def aim(cam, loc, look_at, f=None):
    cam.location = loc
    d = Vector(look_at) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if f is not None:
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
