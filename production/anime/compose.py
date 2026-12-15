"""Composite a rendered shot over its backdrop: crop the picture to the shot's camera window,
lay the RGBA character frames on top (tinted to the location's light), grade (day, memory
flashback, night) and encode.

usage: python compose.py SHOT_DIR OUT.mp4
"""
import json, math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def window_at(w, t):
    if t <= w[0][0]:
        return w[0][1:]
    for (t0, *a), (t1, *b) in zip(w, w[1:]):
        if t0 <= t <= t1:
            u = ease((t - t0) / max(1e-6, t1 - t0))
            return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
    return w[-1][1:]


def vignette(W, H, strength, power=2.2):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / 1.414
    return (1 - strength * np.clip(r, 0, 1) ** power)[..., None]


def main():
    sd, out = sys.argv[1], sys.argv[2]
    info = json.load(open(os.path.join(sd, 'plate.json')))
    W, H, fps, N = info['W'], info['H'], info['fps'], info['frames']
    BW, BH = W * 2, H * 2
    src = Image.open(info['plate']).convert('RGB').resize((BW, BH), Image.LANCZOS)
    if info['blur'] > 0:
        src = src.filter(ImageFilter.GaussianBlur(info['blur'] * 2))
    tint = np.array(info['tint'], np.float32)
    grade = info['grade']
    night_plate = info['loc'] == 'L9'
    vig = vignette(W, H, 0.35)
    mem_vig = vignette(W, H, 0.75, 2.2)
    rng = np.random.default_rng(7)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
           '-pix_fmt', 'yuv420p', out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(1, N + 1):
        cx, cy, z = window_at(info['window'], (f - 1) / max(1, N - 1))
        cw, ch = BW / z, BH / z
        x0, y0 = cx * BW - cw / 2, cy * BH - ch / 2
        bg = src.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
        img = np.asarray(bg, np.float32) / 255.0
        fp = os.path.join(sd, f'f{f:04d}.png')
        if os.path.exists(fp):
            fg = np.asarray(Image.open(fp).convert('RGBA'), np.float32) / 255.0
            rgb, al = fg[..., :3] * tint, fg[..., 3:4]
            if grade == 'night' and not night_plate:
                rgb = rgb * np.array([0.55, 0.62, 0.90], np.float32)
            img = rgb * al + img * (1 - al)
        if grade == 'night' and not night_plate:
            img = img * np.array([0.42, 0.50, 0.78], np.float32)
        if grade == 'memory':
            # the past: faded, warm, whitened, with grain and a slight flicker and bright
            # misty edges - clearly not the present
            lum = (img * np.array([0.30, 0.59, 0.11], np.float32)).sum(-1, keepdims=True)
            sep = lum * np.array([1.12, 0.94, 0.70], np.float32)
            img = 0.82 * sep + 0.18 * img
            img = img * 0.78 + 0.20
            fl = 1.0 + 0.025 * math.sin(f * 0.9) * math.sin(f * 0.37 + 1.3)
            img = img * fl
            g = rng.normal(0.0, 0.035, (H // 2, W // 2, 1)).astype(np.float32)
            img = img + np.repeat(np.repeat(g, 2, 0), 2, 1)
            img = img * mem_vig + (1 - mem_vig) * np.array([1.0, 0.96, 0.88], np.float32)
        else:
            img = img * vig
        enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print('composed', out, N, 'frames')


if __name__ == '__main__':
    main()
