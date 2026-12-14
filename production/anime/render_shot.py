"""Render one anime shot: build the stage and actors from shots.py, bake the acting, animate
the camera window, and write RGBA frames plus plate.json for compose.py.

usage: python render_shot.py SHOT OUT_DIR SECONDS [--fps 30] [--res 1920x1080] [--samples 3]
                             [--audio narration.wav --audio-start T] [--frame N]
"""
import argparse, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'flow'))
import bpy

ap = argparse.ArgumentParser()
ap.add_argument('shot', type=int); ap.add_argument('out'); ap.add_argument('seconds', type=float)
ap.add_argument('--fps', type=int, default=30); ap.add_argument('--res', default='1920x1080')
ap.add_argument('--samples', type=int, default=3)
ap.add_argument('--audio'); ap.add_argument('--audio-start', type=float, default=0.0)
ap.add_argument('--frame', type=int, default=0, help='render only this frame (a check)')
ap.add_argument('--dry', action='store_true', help='build the shot, render nothing')
a = ap.parse_args()

bpy.ops.wm.read_factory_settings(use_empty=True)
import scene
import shots
from shotkit import Shot

W, H = map(int, a.res.split('x'))
env = None
if a.audio:
    import puppet_rig
    env = puppet_rig.load_envelope(a.audio, max(0.0, a.audio_start), a.seconds + 0.5, a.fps)
S = Shot(a.shot, a.fps, a.seconds, W, H, env)
S.sc.cycles.samples = a.samples
shots.SHOTS[a.shot](S)
if a.dry:
    sys.exit(0)
S.finish()
os.makedirs(a.out, exist_ok=True)
json.dump(S.plate_info(), open(os.path.join(a.out, 'plate.json'), 'w'), indent=1)
sc = bpy.context.scene
if a.frame:
    sc.frame_set(a.frame)
    sc.render.filepath = os.path.join(a.out, f'check{a.frame:04d}.png')
    bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(a.out, 'f')
    bpy.ops.render.render(animation=True)
