#!/usr/bin/env bash
# Assemble 45 clips + narration into a 9-minute 16:9 video at 120 fps.
# Usage: ./assemble.sh   (run inside production/; needs ffmpeg)
#   clips/01.mp4 ... clips/45.mp4   — generated shots (any fps, any length)
#   audio/narration.wav             — full English narration
#   audio/music.mp3 (optional)      — background music
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build

SHOT_SEC=${SHOT_SEC:-12}  # length of each shot in the final cut
FPS=120

# 1) Bring every clip to 1920x1080, exactly SHOT_SEC long, no audio.
: > build/list.txt
for f in $(ls clips/*.mp4 | sort); do
  n=$(basename "$f" .mp4)
  ffmpeg -y -loglevel error -stream_loop -1 -i "$f" -t "$SHOT_SEC" -an \
    -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1" \
    -c:v libx264 -preset medium -crf 16 "build/$n.mp4"
  echo "file '$n.mp4'" >> build/list.txt
done

# 2) Join the clips.
ffmpeg -y -loglevel error -f concat -safe 0 -i build/list.txt -c copy build/joined_30.mp4

# 3) Motion-interpolate to 120 fps for smooth movement (slow; RIFE gives better quality if you have it).
ffmpeg -y -i build/joined_30.mp4 \
  -vf "minterpolate=fps=${FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p build/joined_120.mp4

# 4) Mix narration (+ optional music at low volume) and finish.
if [ -f audio/music.mp3 ]; then
  ffmpeg -y -i build/joined_120.mp4 -i audio/narration.wav -stream_loop -1 -i audio/music.mp3 \
    -filter_complex "[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest final_9min_16x9_120fps.mp4
else
  ffmpeg -y -i build/joined_120.mp4 -i audio/narration.wav \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest final_9min_16x9_120fps.mp4
fi
echo "Done: production/final_9min_16x9_120fps.mp4"
