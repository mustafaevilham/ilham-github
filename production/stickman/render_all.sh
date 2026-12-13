#!/usr/bin/env bash
# Render scenes to 120 fps clips.  Usage: render_all.sh <python> <audio_dir> <work_dir> <scene numbers...>
set -euo pipefail
PY=$1; AUDIO=$2; WORK=$3; shift 3
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$WORK/clips"
for n in "$@"; do
  nn=$(printf "%02d" "$n")
  [ -f "$WORK/clips/s$nn.mp4" ] && { echo "skip $nn"; continue; }
  fr="$WORK/frames_$nn"
  rm -rf "$fr"; mkdir -p "$fr"
  t0=$(date +%s)
  "$PY" "$HERE/render_scene.py" "$n" "$AUDIO" "$fr" > "$WORK/render_$nn.log" 2>&1
  ffmpeg -y -loglevel error -framerate 120 -start_number 1 -i "$fr/f%04d.png" \
    -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p -r 120 "$WORK/clips/s$nn.tmp.mp4"
  mv "$WORK/clips/s$nn.tmp.mp4" "$WORK/clips/s$nn.mp4"
  rm -rf "$fr"
  echo "scene $nn done in $(( $(date +%s) - t0 ))s"
done
