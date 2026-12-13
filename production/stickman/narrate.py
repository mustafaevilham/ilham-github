"""Synthesize narration per scene with Piper and fit the whole film to TARGET seconds.

Usage: python narrate.py <piper_bin> <voice.onnx> <out_dir>
Writes <out_dir>/sNN.wav (padded to exact scene length), narration.wav, timing.json
"""
import json, os, subprocess, sys, wave
sys.path.insert(0, os.path.dirname(__file__))
from story import SCENES

TARGET = 540.0          # 9:00
LEAD = 0.8              # silence before speech in each scene
RATE = 22050

piper, voice, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)


def dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def synth(length_scale):
    lens = []
    for i, (sid, text) in enumerate(SCENES):
        p = os.path.join(out, f"raw_{i:02d}.wav")
        subprocess.run([piper, "-m", voice, "-f", p, "--length-scale", str(length_scale),
                        "--sentence-silence", "0.55", "--noise-scale", "0.6", "--noise-w-scale", "0.7"],
                       input=text.encode(), check=True, capture_output=True)
        lens.append(dur(p))
    return lens


ls = 1.12
while True:
    speech = synth(ls)
    tail_total = TARGET - sum(speech) - LEAD * len(SCENES)
    print(f"length_scale={ls:.3f} speech={sum(speech):.1f}s free={tail_total:.1f}s")
    if tail_total < len(SCENES) * 1.0:      # need at least 1 s tail per scene
        ls -= 0.04
    elif tail_total > len(SCENES) * 4.5:    # too much dead air: slow the voice down
        ls += 0.04
    else:
        break

# Distribute free time: visual-heavy scenes get more breathing room.
weights = [1.0] * len(SCENES)
for i, (sid, _) in enumerate(SCENES):
    if sid in ("s03_village_dawn", "s07_shepherd_finds", "s13_good_deeds", "s16_rose", "s15_dervish_speech"):
        weights[i] = 1.8
tails = [tail_total * w / sum(weights) for w in weights]

timing, t = [], 0.0
for i, (sid, _) in enumerate(SCENES):
    length = LEAD + speech[i] + tails[i]
    frames = round(length * 120)
    length = frames / 120
    raw = os.path.join(out, f"raw_{i:02d}.wav")
    dst = os.path.join(out, f"s{i+1:02d}.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    f"adelay={int(LEAD*1000)}:all=1,apad,atrim=0:{length:.6f},aresample=48000",
                    "-ac", "1", dst], check=True)
    timing.append({"id": sid, "start": t, "length": length, "frames": frames,
                   "speech_start": LEAD, "speech_end": LEAD + speech[i]})
    t += length

lst = os.path.join(out, "list.txt")
with open(lst, "w") as f:
    for i in range(len(SCENES)):
        f.write(f"file 's{i+1:02d}.wav'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", os.path.join(out, "narration.wav")], check=True)
json.dump(timing, open(os.path.join(out, "timing.json"), "w"), indent=1)
print(f"TOTAL {t:.2f}s frames={sum(x['frames'] for x in timing)}")
