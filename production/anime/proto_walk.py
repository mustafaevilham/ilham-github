"""Prototype shot: Wali walks down the village lane towards the camera, sack on his shoulder.

usage: python proto_walk.py OUT_DIR [--fps 30] [--res 960x540] [--seconds 6]
Writes RGBA frames (characters + ground shadow); composite over the backdrop with ffmpeg.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--fps', type=int, default=30)
ap.add_argument('--res', default='960x540'); ap.add_argument('--seconds', type=float, default=6)
ap.add_argument('--samples', type=int, default=4)
ap.add_argument('--frame', type=int, default=0, help='render only this frame')
a = ap.parse_args()

bpy.ops.wm.read_factory_settings(use_empty=True)
import scene, toon
from character import Character
from anim import Animator
from cast import WALI

W, H = map(int, a.res.split('x'))
sc = scene.setup((W, H), a.fps, a.samples)
scene.sun((0.45, 0.55, 0.70), strength=2.0)     # low morning sun, right and behind
scene.ground()
ch = Character(WALI)
ch.add_sack('L')
an = Animator(ch, a.fps, seed=2)
N = int(a.seconds * a.fps)
an.walk(1, N, (1.1, 11.0, 0), (0.75, 2.8, 0), cycle=1.25, sack='L')
an.blinks(1, N)
# backdrop L2: horizon (lane vanishing point) at ~55% of the height
cam = scene.camera((0.6, -2.5, 1.45), (0.6, 10.0, 1.45), lens=30, horizon=0.55)
scene.aim(cam, (0.6, -2.5, 1.45), (0.6, 10.0, 1.45), f=1)
scene.aim(cam, (0.5, -1.9, 1.45), (0.5, 10.0, 1.45), f=N)
sc.frame_start, sc.frame_end = 1, N
sc.render.filepath = a.out.rstrip('/') + '/f'
if a.frame:
    sc.frame_set(a.frame)
    sc.render.filepath = a.out.rstrip('/') + f'/still{a.frame:04d}.png'
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
