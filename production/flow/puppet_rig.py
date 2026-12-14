"""Puppet rig for a still frame: moves the pixels of a picture like a 2D puppet.

Pure numpy, so it can be tested outside Blender. blender_shot.py builds a dense mesh over the
image and, each frame, moves its vertices by Rig.displace().

Coordinates are image pixels, origin top-left, y down. What it animates, from the landmarks
written by landmarks.py:
  * breathing: shoulders and chest rise and fall, the head rides on them;
  * head: slow tilt, small nod and a slight turn (face features shift inside the outline);
  * eyes: blinks at random 2.5-5 s intervals;
  * mouth: jaw opens with the loudness of the speech (only the talking face);
  * arms: forearm and hand sway a little about the elbow.
"""
import math
import random
import wave

import numpy as np

GAP = 0.17          # widest mouth opening, as a fraction of mouth width


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def falloff(d, inner, outer):
    """1 inside `inner`, smooth to 0 at `outer` (d, inner, outer: same units)."""
    return 1.0 - smooth((d - inner) / max(outer - inner, 1e-6))


def load_envelope(path, start, seconds, fps):
    """Speech loudness per video frame, 0..1, for audio[start : start+seconds]."""
    with wave.open(path) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        w.setpos(min(w.getnframes(), int(start * sr)))
        raw = w.readframes(int(seconds * sr) + sr)
    dt = {1: np.int8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float32)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    x /= float(np.iinfo(dt).max)
    n = int(math.ceil(seconds * fps)) + 2
    hop = sr / fps
    win = int(sr * 0.04)
    env = np.zeros(n, np.float32)
    for i in range(n):
        c = int(i * hop)
        seg = x[max(0, c - win // 2): c + win // 2]
        env[i] = math.sqrt(float(np.mean(seg * seg))) if len(seg) else 0.0
    # attack fast, release slower, so the jaw does not chatter
    out = np.zeros_like(env)
    a_up, a_dn = 1 - math.exp(-1 / (0.025 * fps)), 1 - math.exp(-1 / (0.07 * fps))
    v = 0.0
    for i, e in enumerate(env):
        v += (e - v) * (a_up if e > v else a_dn)
        out[i] = v
    ref = np.percentile(out[out > 1e-4], 92) if np.any(out > 1e-4) else 1.0
    out = np.clip((out / max(ref, 1e-6) - 0.12) / 0.88, 0, 1) ** 0.8
    return out


class Rig:
    def __init__(self, lm, seconds, fps, seed=1, talk_face=None, envelope=None,
                 calm=False):
        self.lm, self.fps = lm, fps
        self.faces = lm.get('faces', [])
        self.bodies = [b for b in lm.get('bodies', [])
                       if b['l_shoulder'][2] > 0.5 and b['r_shoulder'][2] > 0.5]
        self.talk = talk_face
        self.env = envelope
        self.amp = 0.6 if calm else 1.0
        rnd = random.Random(seed)
        n = int(seconds * fps) + 2
        self.n = n
        # blink schedule per face
        self.blinks = []
        for _ in self.faces:
            t, bl = rnd.uniform(0.6, 2.0), []
            while t < seconds + 1:
                bl.append(t)
                t += rnd.uniform(2.5, 5.0)
            self.blinks.append(bl)
        self.phase = [rnd.uniform(0, 6.28) for _ in range(12)]

    # --- time signals -------------------------------------------------------------------
    def blink(self, i, t):
        v = 0.0
        for b in self.blinks[i]:
            d = t - b
            if 0 <= d < 0.07:
                v = max(v, smooth(d / 0.07))
            elif 0.07 <= d < 0.11:
                v = 1.0
            elif 0.11 <= d < 0.21:
                v = max(v, 1 - smooth((d - 0.11) / 0.10))
        return v

    def mouth(self, i, f):
        if self.env is None or i != self.talk:
            return 0.0
        return float(self.env[min(f, len(self.env) - 1)])

    def wave(self, k, t, period):
        return math.sin(2 * math.pi * t / period + self.phase[k % len(self.phase)])

    # --- the deformation ----------------------------------------------------------------
    def displace(self, P, f):
        """P: (N, 2) pixel positions of the rest mesh. Returns (N, 2) displacement."""
        t = f / self.fps
        D = np.zeros_like(P)
        x, y = P[:, 0], P[:, 1]
        talking = self.env is not None and self.talk is not None
        speak = self.mouth(self.talk, f) if talking else 0.0

        breath = 0.5 - 0.5 * math.cos(2 * math.pi * t / 4.2 + self.phase[0])
        for bi, b in enumerate(self.bodies):
            (lx, ly, _), (rx, ry, _) = b['l_shoulder'], b['r_shoulder']
            sw = max(abs(lx - rx), 20.0)
            cx, sy = (lx + rx) / 2, (ly + ry) / 2
            wx = falloff(np.abs(x - cx), 0.75 * sw, 1.25 * sw)
            # weight: full from the head down to the shoulders, fading towards the hips
            wy = np.where(y < sy, 1.0, falloff(y - sy, 0.0, 1.6 * sw))
            top = b['nose'][1] - 1.2 * sw
            wy = wy * falloff(top - y, 0.0, 0.4 * sw)
            D[:, 1] -= (breath * 0.010 * sw * self.amp) * wx * wy
            # forearm sway about the elbow
            for side, ph in (('l', 3), ('r', 4)):
                ex, ey, ev = b[side + '_elbow']
                wx_, wy_, wv = b[side + '_wrist']
                if min(ev, wv) < 0.6:
                    continue
                L = math.hypot(wx_ - ex, wy_ - ey)
                if L < 8:
                    continue
                ux, uy = (wx_ - ex) / L, (wy_ - ey) / L
                rx_, ry_ = x - ex, y - ey
                along = rx_ * ux + ry_ * uy
                perp = np.abs(-rx_ * uy + ry_ * ux)
                w = smooth(along / L) * falloff(along, 1.25 * L, 1.6 * L) * \
                    falloff(perp, 0.28 * L, 0.6 * L)
                ang = math.radians(1.6 * self.amp) * (
                    0.7 * self.wave(ph, t, 3.7) + 0.3 * self.wave(ph + 5, t, 1.9))
                if talking:
                    ang += math.radians(1.2) * (speak - 0.4)
                c, s = math.cos(ang) - 1, math.sin(ang)
                D[:, 0] += (c * rx_ - s * ry_) * w
                D[:, 1] += (s * rx_ + c * ry_) * w

        for i, fc in enumerate(self.faces):
            oval = np.array(fc['oval'])
            ocx, ocy = oval.mean(axis=0)
            fw = max(np.ptp(oval[:, 0]), 10.0)
            fh = max(np.ptp(oval[:, 1]), 10.0)
            L = np.zeros_like(P)              # local feature motion (eyes, mouth)

            # eyes
            bl = self.blink(i, t)
            for e in (fc['l_eye'], fc['r_eye']):
                if bl <= 0:
                    break
                ecx = (e['outer'][0] + e['inner'][0]) / 2
                ew = max(abs(e['outer'][0] - e['inner'][0]), 3.0)
                yu, yl, yb = e['upper'][1], e['lower'][1], e['brow'][1]
                yu = min(yu, yl - 1.0)
                yb = min(yb, yu - 1.0)
                wx = falloff(np.abs(x - ecx), 0.45 * ew, 0.85 * ew)
                d_in = np.where((y >= yu) & (y <= yl), (yl - y) * 0.92 * bl, 0.0)
                d_up = np.where((y >= yb) & (y < yu),
                                (yl - yu) * 0.92 * bl * (y - yb) / (yu - yb), 0.0)
                yl2 = yl + 0.6 * (yl - yu)    # lower lid rises a touch
                d_lo = np.where((y > yl) & (y <= yl2),
                                -(yl - yu) * 0.08 * bl * (yl2 - y) / (yl2 - yl), 0.0)
                L[:, 1] += (d_in + d_up + d_lo) * wx

            # mouth (jaw drop)
            m = self.mouth(i, f)
            if m > 0:
                mo = fc['mouth']
                mcx = (mo['left'][0] + mo['right'][0]) / 2
                mw = max(abs(mo['right'][0] - mo['left'][0]), 6.0)
                ys = (mo['seam_up'][1] + mo['seam_lo'][1]) / 2
                yc = fc['chin'][1]
                yn = fc['nose'][1]
                gap = m * GAP * mw
                wx_jaw = falloff(np.abs(x - mcx), 0.45 * fw, 0.75 * fw)
                # lens: lips part in the middle, stay together at the corners
                lens = np.sqrt(np.clip(1 - ((x - mcx) / (0.5 * mw)) ** 2, 0, 1))
                near = falloff(y - ys, 0.15 * mw, 0.55 * mw)   # 1 at the lips -> 0 on the chin
                prof = lens * near + wx_jaw * (1 - near)
                wy_jaw = np.where(y >= ys, falloff(y - yc, 0.0, 0.9 * (yc - ys) + 4), 0.0)
                L[:, 1] += gap * 0.82 * prof * wy_jaw
                wy_up = np.where((y < ys) & (y > yn),
                                 (y - yn) / max(ys - yn, 1.0), 0.0)
                L[:, 1] -= gap * 0.18 * lens * wy_up
                # lips narrow a little as the mouth opens
                wy_m = falloff(np.abs(y - ys), 0.2 * mw, 0.6 * mw)
                L[:, 0] -= (x - mcx) * 0.06 * m * wy_m * \
                    falloff(np.abs(x - mcx), 0.5 * mw, 0.9 * mw)

            # head: tilt about the neck, nod, slight turn
            r = np.hypot((x - ocx) / (0.5 * fw), (y - ocy) / (0.5 * fh))
            w_head = falloff(r, 1.35, 1.9)
            w_face = falloff(r, 0.55, 1.0)
            px_, py_ = ocx, fc['chin'][1] + 0.25 * fh
            ang = math.radians(self.amp) * (1.3 * self.wave(5 + i, t, 5.3) +
                                             0.4 * self.wave(6 + i, t, 2.3))
            nod = 0.010 * fh * self.amp * self.wave(7 + i, t, 3.1)
            turn = 0.018 * fw * self.amp * self.wave(8 + i, t, 6.7)
            if i == self.talk and talking:
                nod += 0.012 * fh * (self.mouth(i, f) - 0.3)
            Qx, Qy = x + L[:, 0], y + L[:, 1]
            c, s = math.cos(ang), math.sin(ang)
            hx = px_ + c * (Qx - px_) - s * (Qy - py_) - Qx
            hy = py_ + s * (Qx - px_) + c * (Qy - py_) - Qy + nod
            D[:, 0] += L[:, 0] + hx * w_head + turn * w_face
            D[:, 1] += L[:, 1] + hy * w_head
        return D

    def darkness(self, P, f):
        """Per-vertex 0..1: how much to darken towards the inside of the mouth. The
        vertices next to the lip seam are the ones pulled apart, so the stretched band
        between the lips turns into a dark opening."""
        out = np.zeros(len(P), np.float32)
        if self.talk is None or self.env is None:
            return out
        m = self.mouth(self.talk, f)
        if m < 0.02:
            return out
        mo = self.faces[self.talk]['mouth']
        mcx = (mo['left'][0] + mo['right'][0]) / 2
        mw = max(abs(mo['right'][0] - mo['left'][0]), 6.0)
        ys = (mo['seam_up'][1] + mo['seam_lo'][1]) / 2
        x, y = P[:, 0], P[:, 1]
        step = max(1.5, self.fine_step)
        wy = falloff(np.abs(y - ys), 0.6 * step, 1.2 * step)
        lens = np.sqrt(np.clip(1 - ((x - mcx) / (0.42 * mw)) ** 2, 0, 1))
        return (min(0.92, m * 1.5) * wy * lens).astype(np.float32)

    def mouth_hole(self, i, f):
        """(center_x, center_y, width, height) of the dark mouth opening, or None."""
        m = self.mouth(i, f)
        if m < 0.04:
            return None
        mo = self.faces[i]['mouth']
        mcx = (mo['left'][0] + mo['right'][0]) / 2
        mw = abs(mo['right'][0] - mo['left'][0])
        ys = (mo['seam_up'][1] + mo['seam_lo'][1]) / 2
        gap = m * GAP * mw
        return (mcx, ys, mw * (0.50 - 0.05 * m), gap * 0.85)

    def mesh_axes(self, W, H, base=6.0):
        """Grid lines (xs, ys): coarse everywhere, fine across faces."""
        def axis(size, spans):
            pts = list(np.arange(0, size, base)) + [size]
            for a0, a1, fine in spans:
                pts += list(np.arange(max(0, a0), min(size, a1), fine))
            pts = np.unique(np.round(np.array(pts), 2))
            return pts
        sx, sy = [], []
        self.fine_step = base
        for fc in self.faces:
            oval = np.array(fc['oval'])
            fw, fh = np.ptp(oval[:, 0]), np.ptp(oval[:, 1])
            cx, cy = oval.mean(axis=0)
            fine = max(1.5, fw / 60)
            self.fine_step = min(self.fine_step, fine)
            sx.append((cx - 0.9 * fw, cx + 0.9 * fw, fine))
            sy.append((cy - 0.9 * fh, cy + 0.9 * fh, fine))
        return axis(W, sx), axis(H, sy)
