# Stickman 3D version (Blender) — "The Friend of God"

9:00 · 16:9 · rendered natively at 120 fps (1280x720 Cycles, upscaled to 1920x1080) · English narration (Piper TTS, voice "ryan").

Pipeline (run from any dir; paths are arguments):
1. `python narrate.py <piper> <en-us-ryan-high.onnx> <audio_dir>` — per-scene narration, fitted to exactly 540 s (`timing.json`).
2. `render_all.sh <python-with-bpy> <audio_dir> <work_dir> 1 2 ... 17` — builds each scene in Blender (`scenes.py`, `sm.py`) and renders 120 fps clips.
3. `final_assemble.sh <audio_dir> <work_dir> out.mp4` — fades, 1080p upscale, narration mux.

Preview stills: `python render_scene.py <n> <audio_dir> <out_dir> preview`.
Requirements: `pip install bpy==5.3.1 piper-tts`, ffmpeg, bc.
