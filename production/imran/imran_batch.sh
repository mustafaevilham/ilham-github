#!/bin/bash
# render every still (resumable): Blender frames -> clip mp4
S=/tmp/claude-0/s/320426019505/scratchpad
cd $S
python3 - <<'PY' > imran/durs.txt
import json
for k,(a,b) in enumerate(json.load(open('imran/segs.json'))): print(k, (b-a)/30 + 0.8)
PY
mkdir -p imran/clips
while read k d; do
  kk=$(printf %02d $k)
  [ -f imran/clips/$kk.mp4 ] && continue
  [ -f imran/up/$kk.png ] || { echo "wait up $kk"; exit 3; }
  rm -rf imran/fr_$kk
  ./venv/bin/python imran_shot.py $k $d imran/fr_$kk < /dev/null > /dev/null 2>&1 || { echo "fail $kk"; exit 1; }
  ffmpeg -nostdin -v error -y -framerate 30 -i imran/fr_$kk/f%04d.jpg -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p imran/clips/$kk.mp4 && rm -rf imran/fr_$kk
  echo "clip $kk done"
done < imran/durs.txt
echo ALLDONE
