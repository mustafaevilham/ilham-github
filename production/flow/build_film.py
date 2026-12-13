"""Assemble the 3D film from Google Flow images and clips.

For every frame NN listed in ../image_prompts_3d.md (with its start-end time), looks in the
frames folder for NN.mp4 (a Flow/Veo clip) or NN.png / NN.jpg / NN.webp (a still).
Stills get a slow, sub-pixel-smooth camera move (push in / pull out / pan). Clips are
fitted to the shot length (gently slowed, then held on the last frame) and interpolated
to 120 fps. Shots are joined with short crossfades; the narration is muxed on top.

usage: python build_film.py FRAMES_DIR OUT.mp4 [--from 1] [--to 60] [--fps 120]
"""
import argparse, math, os, re, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
XF = 0.5          # crossfade seconds
TOTAL = 540.0     # film length (s)
WHITE_AT = 63.25  # narrator -> story transition (white flash)


def shots():
    md = open(os.path.join(HERE, '..', 'image_prompts_3d.md'), encoding='utf-8').read()
    out = []
    for m in re.finditer(r'\*\*(\d\d) · (\d+):(\d\d)–(\d+):(\d\d)', md):
        n, a1, a2, b1, b2 = m.groups()
        out.append((int(n), int(a1) * 60 + int(a2), int(b1) * 60 + int(b2)))
    out.sort()
    # make shots contiguous: each one ends where the next starts
    res = []
    for i, (n, s, e) in enumerate(out):
        e = out[i + 1][1] if i + 1 < len(out) else TOTAL
        if n == 6:
            s = WHITE_AT
        if i + 1 < len(out) and out[i + 1][0] == 6:
            e = WHITE_AT
        res.append((n, float(s), float(e)))
    return res


def find(folder, n):
    for ext in ('mp4', 'mov', 'webm', 'png', 'jpg', 'jpeg', 'webp'):
        p = os.path.join(folder, f'{n:02d}.{ext}')
        if os.path.exists(p):
            return p
    return None


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def still_frames(path, n, nframes, fps):
    img = Image.open(path).convert('RGB')
    iw, ih = img.size
    base = max(W / iw, H / ih)          # cover scale
    kind = n % 4                        # vary the camera move shot to shot
    z0, z1 = {0: (1.0, 1.12), 1: (1.12, 1.0), 2: (1.08, 1.08), 3: (1.08, 1.08)}[kind]
    span_x = (iw - W / (base * 1.08)) / 2 * 0.8
    cx0 = cx1 = iw / 2
    if kind == 2:
        cx0, cx1 = iw / 2 - span_x, iw / 2 + span_x
    if kind == 3:
        cx0, cx1 = iw / 2 + span_x, iw / 2 - span_x
    cy = ih / 2
    for k in range(nframes):
        u = ease(k / max(nframes - 1, 1)) * 0.85 + (k / max(nframes - 1, 1)) * 0.15
        z = base * (z0 + (z1 - z0) * u)
        cx = cx0 + (cx1 - cx0) * u
        a = 1.0 / z
        hw, hh = W / 2 / z, H / 2 / z
        cxc = min(max(cx, hw), iw - hw)
        cyc = min(max(cy, hh), ih - hh)
        data = (a, 0, cxc - hw, 0, a, cyc - hh)
        fr = img.transform((W, H), Image.AFFINE, data, resample=Image.BICUBIC)
        yield np.asarray(fr)


def clip_frames(path, nframes, fps):
    L = nframes / fps
    dur = float(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).decode().strip())
    f = min(max(L / dur, 1.0), 1.6)
    vf = (f'setpts=PTS*{f:.4f},scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,'
          f'tpad=stop_mode=clone:stop_duration={L + 1:.3f},'
          f'minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,'
          f'scale={W}:{H}:flags=lanczos')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-an', '-vf', vf, '-t', f'{L:.4f}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for _ in range(nframes):
        buf = p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        if last is None:
            last = np.zeros((H, W, 3), np.uint8)
        yield last
    p.stdout.close(); p.wait()


def black_frames(nframes):
    z = np.zeros((H, W, 3), np.uint8)
    for _ in range(nframes):
        yield z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('frames'); ap.add_argument('out')
    ap.add_argument('--from', dest='a', type=int, default=1)
    ap.add_argument('--to', dest='b', type=int, default=60)
    ap.add_argument('--fps', type=int, default=120)
    ap.add_argument('--audio', default=os.path.join(HERE, 'narration.m4a'))
    o = ap.parse_args()
    fps = o.fps
    sel = [s for s in shots() if o.a <= s[0] <= o.b]
    t0, t1 = sel[0][1], sel[-1][2]
    nout = round((t1 - t0) * fps)
    print(f'shots {sel[0][0]:02d}-{sel[-1][0]:02d}, {t0:.2f}s-{t1:.2f}s, {nout} frames', flush=True)

    def gen(i):
        n, s, e = sel[i]
        nfr = round((e - s + XF) * fps) + 2
        p = find(o.frames, n)
        if p is None:
            print(f'  {n:02d}: missing -> black', flush=True)
            return black_frames(nfr)
        print(f'  {n:02d}: {os.path.basename(p)}', flush=True)
        if p.endswith(('.mp4', '.mov', '.webm')):
            return clip_frames(p, nfr, fps)
        return still_frames(p, n, nfr, fps)

    enc = subprocess.Popen(
        ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps),
         '-i', '-', '-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}', '-i', o.audio,
         '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', o.out],
        stdin=subprocess.PIPE)

    cur, nxt, ci = gen(0), None, 0
    for k in range(nout):
        t = t0 + k / fps
        fr = next(cur).astype(np.float32)
        if ci + 1 < len(sel) and t >= sel[ci][2]:
            if nxt is None:
                nxt = gen(ci + 1)
            b = next(nxt).astype(np.float32)
            a = (t - sel[ci][2]) / XF
            if a >= 1.0:
                cur, nxt, ci = nxt, None, ci + 1
                fr = b
            else:
                fr = fr * (1 - a) + b * a
        # global fades: in from black, white flash into the story, out to black
        if t < 1.2:
            fr *= t / 1.2
        if abs(t - WHITE_AT) < 0.9:
            w = 1 - abs(t - WHITE_AT) / 0.9
            fr = fr * (1 - w) + 255 * w
        if t > TOTAL - 2.0:
            fr *= max(TOTAL - t, 0) / 2.0
        enc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
        if k % (fps * 10) == 0:
            print(f'  t={t:6.1f}s', flush=True)
    enc.stdin.close(); enc.wait()
    print('done', o.out)


if __name__ == '__main__':
    main()
