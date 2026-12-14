"""Keyframed motion for character.Character: walking, idling, blinking, talking, gestures.

All times are in frames. Rotations are degrees about the bone's local X (forward swing for
limbs; positive = forward), Y (twist) and Z (sideways).
"""
import math
import random

from mathutils import Vector

R2D = math.pi / 180


def _key_rot(pb, f, x=None, y=None, z=None):
    e = pb.rotation_euler
    if x is not None: e.x = x * R2D
    if y is not None: e.y = y * R2D
    if z is not None: e.z = z * R2D
    pb.keyframe_insert('rotation_euler', frame=f)


class Animator:
    def __init__(self, ch, fps, seed=1):
        self.ch, self.fps = ch, fps
        self.P = ch.arm.pose.bones
        self.rnd = random.Random(seed)

    # --- whole body --------------------------------------------------------------------
    def place(self, f, pos, heading_deg):
        a = self.ch.arm
        a.location = pos
        a.rotation_euler = (0, 0, heading_deg * R2D)
        a.keyframe_insert('location', frame=f)
        a.keyframe_insert('rotation_euler', frame=f)

    def walk(self, f0, f1, p0, p1, cycle=1.2, thigh=18, knee=38, arm=14, old=True, sack=None):
        """Walk in a straight line from p0 to p1 between frames f0 and f1."""
        P, fps = self.P, self.fps
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        head = math.degrees(math.atan2(d.x, -d.y))
        for f in range(f0, f1 + 1):
            t = (f - f0) / max(1, f1 - f0)
            ph = (f - f0) / (cycle * fps)
            pos = p0 + d * t
            th = 2 * math.pi * ph
            bob = -0.022 * abs(math.cos(th)) * self.ch.k
            self.place(f, (pos.x, pos.y, pos.z), head)
            P['root'].location = (0, bob, 0)
            P['root'].keyframe_insert('location', frame=f)
            _key_rot(P['root'], f, x=0, y=4 * math.sin(th), z=2.0 * math.sin(th))
            _key_rot(P['spine'], f, x=(8 if old else 2), y=-5 * math.sin(th))
            _key_rot(P['chest'], f, x=(6 if old else 0), y=-3 * math.sin(th))
            _key_rot(P['neck'], f, x=(-10 if old else -2))
            _key_rot(P['head'], f, x=(-4 if old else 0) + 1.5 * math.cos(2 * th), y=2 * math.sin(th))
            for side, off in (('L', 0.0), ('R', math.pi)):
                a = th + off
                sw = math.sin(a)
                flex = knee * max(0.0, math.cos(a)) ** 1.5 + 6
                _key_rot(P['thigh.' + side], f, x=thigh * sw + 4)
                _key_rot(P['shin.' + side], f, x=-flex)
                _key_rot(P['foot.' + side], f, x=-(thigh * sw + 4) * 0.6 + flex * 0.55)
                if sack == side:
                    _key_rot(P['upperarm.' + side], f, x=20, z=(-12 if side == 'L' else 12))
                    _key_rot(P['forearm.' + side], f, x=128)
                    _key_rot(P['hand.' + side], f, x=-10)
                else:
                    _key_rot(P['upperarm.' + side], f, x=-arm * sw + 4, z=(6 if side == 'L' else -6))
                    _key_rot(P['forearm.' + side], f, x=18 + 10 * max(0.0, -sw))
                    _key_rot(P['hand.' + side], f, x=5)

    def stand(self, f0, f1, pos, heading, old=True, sack=None, breathe=True):
        P, fps = self.P, self.fps
        for f in range(f0, f1 + 1, 2):
            t = f / fps
            b = math.sin(2 * math.pi * t / 4.0)
            self.place(f, pos, heading)
            P['root'].location = (0, 0, 0)
            P['root'].keyframe_insert('location', frame=f)
            _key_rot(P['root'], f, x=0, y=0, z=0.8 * math.sin(2 * math.pi * t / 6.1))
            _key_rot(P['spine'], f, x=(8 if old else 2) + 0.8 * b, y=0)
            _key_rot(P['chest'], f, x=(6 if old else 0) + 1.2 * b, y=0)
            _key_rot(P['neck'], f, x=(-10 if old else -2))
            _key_rot(P['head'], f, x=(-4 if old else 0) + 1.2 * math.sin(2 * math.pi * t / 5.3),
                     y=3 * math.sin(2 * math.pi * t / 7.7))
            for side in 'LR':
                _key_rot(P['thigh.' + side], f, x=2)
                _key_rot(P['shin.' + side], f, x=-4)
                _key_rot(P['foot.' + side], f, x=2)
                if sack == side:
                    _key_rot(P['upperarm.' + side], f, x=20, z=(-12 if side == 'L' else 12))
                    _key_rot(P['forearm.' + side], f, x=128)
                    _key_rot(P['hand.' + side], f, x=-10)
                else:
                    _key_rot(P['upperarm.' + side], f, x=3 + b, z=(6 if side == 'L' else -6))
                    _key_rot(P['forearm.' + side], f, x=15)
                    _key_rot(P['hand.' + side], f, x=5)

    # --- face --------------------------------------------------------------------------
    def blinks(self, f0, f1, every=(2.2, 4.8)):
        fps = self.fps
        t = f0 + self.rnd.uniform(0.3, 1.5) * fps
        times = []
        while t < f1:
            times.append(int(t))
            t += self.rnd.uniform(*every) * fps
        for lid, closed in self.ch.lids:
            lid.scale.z = 0.0001
            lid.keyframe_insert('scale', frame=f0)
            for b in times:
                for df, v in ((0, 0.0001), (max(1, int(0.06 * fps)), closed),
                              (max(2, int(0.10 * fps)), closed), (max(3, int(0.20 * fps)), 0.0001)):
                    lid.scale.z = v
                    lid.keyframe_insert('scale', frame=b + df)
        return times

    def talk(self, f0, env, strength=1.0):
        """env: loudness 0..1 per frame, starting at frame f0."""
        m, rest = self.ch.mouth, self.ch.mouth_rest
        R = self.ch.R
        for i, v in enumerate(env):
            v = min(1.0, v * strength)
            m.scale = (rest.x * (1 - 0.25 * v), rest.y, rest.z + v * R * 0.10)
            m.keyframe_insert('scale', frame=f0 + i)
        m.scale = rest
        m.keyframe_insert('scale', frame=f0 + len(env))
