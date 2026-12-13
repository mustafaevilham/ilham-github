#!/usr/bin/env bash
# Join the 17 rendered 120 fps clips, add fades, upscale to 1920x1080, add narration.
# Usage: final_assemble.sh <audio_dir> <work_dir> <out.mp4>
set -euo pipefail
AUDIO=$1; WORK=$2; OUT=$3
mkdir -p "$WORK/faded"
: > "$WORK/faded/list.txt"
for i in $(seq -w 1 17); do
  len=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$WORK/clips/s$i.mp4")
  fin="fade=t=in:st=0:d=0.35"; fout="fade=t=out:st=$(echo "$len - 0.35" | bc -l):d=0.35"
  [ "$i" = "01" ] && fin="fade=t=in:st=0:d=1.2"
  [ "$i" = "02" ] && fout="fade=t=out:st=$(echo "$len - 0.9" | bc -l):d=0.9:color=white"
  [ "$i" = "03" ] && fin="fade=t=in:st=0:d=0.9:color=white"
  [ "$i" = "17" ] && fout="fade=t=out:st=$(echo "$len - 2.0" | bc -l):d=2.0"
  ffmpeg -y -loglevel error -i "$WORK/clips/s$i.mp4" \
    -vf "$fin,$fout,scale=1920:1080:flags=lanczos,setsar=1" -r 120 \
    -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p "$WORK/faded/s$i.mp4"
  echo "file 's$i.mp4'" >> "$WORK/faded/list.txt"
  echo "faded $i"
done
ffmpeg -y -loglevel error -f concat -safe 0 -i "$WORK/faded/list.txt" -i "$AUDIO/narration.wav" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate,nb_frames \
  -show_entries format=duration -of default=nw=1 "$OUT"
