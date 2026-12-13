"""Build and render one scene.

python render_scene.py <scene_no 1..17> <audio_dir> <out_dir> [preview]
  preview: render ~6 stills at 640x360 instead of the whole animation.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import sm
import scenes

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
no, audio_dir, out = int(argv[0]), argv[1], argv[2]
preview = len(argv) > 3 and argv[3] == "preview"
timing = json.load(open(os.path.join(audio_dir, "timing.json")))[no - 1]
D, frames = timing["length"], timing["frames"]
ctx = {"frames": frames, "amp": scenes.audio_amp(os.path.join(audio_dir, f"s{no:02d}.wav"))}
scenes.BUILDERS[timing["id"]](D, ctx)
s = bpy.context.scene
s.frame_end = frames
os.makedirs(out, exist_ok=True)
if preview:
    s.render.resolution_x, s.render.resolution_y = 640, 360
    s.cycles.samples = 2
    for i, fr in enumerate([int(frames * k) + 1 for k in (0.02, 0.2, 0.4, 0.6, 0.8, 0.97)]):
        s.frame_set(fr)
        s.render.filepath = os.path.join(out, f"p{no:02d}_{i}.png")
        bpy.ops.render.render(write_still=True)
else:
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.compression = 15
    s.render.filepath = os.path.join(out, "f")
    bpy.ops.render.render(animation=True)
print("RENDERED", no, timing["id"], frames)
