"""The toolkit a shot script uses (see shots.py)."""
import math

import bpy
from mathutils import Vector

import acting as A
import props as P
import scene
import stage
from character import Character


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Shot:
    def __init__(self, sid, fps, seconds, W, H, env=None):
        self.sid, self.fps, self.seconds = sid, fps, seconds
        self.W, self.H = W, H
        self.N = max(2, int(round(seconds * fps)))
        self.env = env
        self.actors = []
        self.loc = None
        self.window = [(0.0, 0.5, 0.5, 1.0), (1.0, 0.5, 0.5, 1.06)]
        self.blur = 0.0
        self.grade = 'day'
        self.tint = None
        self.n = 0
        self.sc = scene.setup((W, H), fps, 3)
        self.sc.frame_start, self.sc.frame_end = 1, self.N

    # --- set-up ---------------------------------------------------------------------------
    def location(self, loc, grade='day', blur=0.0, window=None, ground=False):
        self.loc = loc
        self.st = stage.Stage(loc, self.W, self.H)
        self.grade, self.blur = grade, blur
        if window:
            self.window = window
        scene.sun(self.st.key, 2.0)
        if ground:
            scene.ground(200)
        return self

    def on(self, u, v, ht=1.5):
        """picture point at height ht (m) above the ground point (u, v): a window centre."""
        return (u, v - (ht / self.st.h) * (v - self.st.hz))

    def watch(self, u, v, ht, z0, z1=None, du=0.0, dv=0.0, blur=None):
        """frame a person standing at (u, v): window centred at height ht, zoom z0 -> z1."""
        cu, cv = self.on(u, v, ht)
        z1 = z0 * 1.08 if z1 is None else z1
        self.window = [(0.0, cu + du, cv + dv, z0), (1.0, cu + du, cv + dv, z1)]
        if blur is not None:
            self.blur = blur
        return self

    def framing(self, u, v, height=1.66, frac=0.45, center=0.86, push=1.08, du=0.0, blur=None):
        """frame a person at (u, v): the window is frac of their height tall, centred at
        center*height above the ground (0.86 = the face: a close-up; frac 0.8, centre 0.6:
        a medium shot)."""
        size = (v - self.st.hz) * (height / self.st.h)     # their height as picture fraction
        z = 1.0 / max(0.05, frac * size)
        return self.watch(u, v, center * height, z, z * push, du=du, blur=blur)

    def frame(self, t):
        """frame number at fraction t (0..1) of the shot."""
        return 1 + int(round(max(0.0, min(1.0, t)) * (self.N - 1)))

    def at(self, u, v, z=0.0, free=False):
        """the ground at picture point (u, v); kept on walkable ground unless free=True
        (for things placed against walls: ladders, items on window sills)."""
        if not free:
            u, v = self.st.walkable(u, v)
        return self.st.ground(u, v, z)

    def heading_to(self, p, q):
        d = Vector(q) - Vector(p)
        return math.degrees(math.atan2(d.x, -d.y))

    def person(self, spec, **over):
        self.n += 1
        sp = dict(spec)
        sp.update(over)
        sp['name'] = f"{spec['name']}{self.n}"
        ch = Character(sp)
        act = A.Actor(ch, self.fps, seed=self.sid * 31 + self.n)
        self.actors.append(act)
        return act

    def talk(self, act, t0=0.0, t1=1.0, strength=1.0):
        """Lip-sync act to the narration between fractions t0..t1 of the shot."""
        if self.env is None:
            return
        f0, f1 = self.frame(t0), self.frame(t1)
        e = [min(1.0, float(v) * strength) for v in self.env[f0 - 1:f1]]
        act.talk(f0, e)

    def facing_camera(self, p):
        """heading so the actor at p faces the base camera."""
        return self.heading_to(p, (0, 0, p[2]))

    # --- finish ---------------------------------------------------------------------------
    def _clamp_window(self):
        """keep the camera window inside the picture (no black edges)."""
        out = []
        for t, cx, cy, z in self.window:
            z = max(1.0, z)
            h = 0.5 / z
            out.append((t, min(max(cx, h), 1 - h), min(max(cy, h), 1 - h), z))
        self.window = out

    def finish(self):
        self._clamp_window()
        for act in self.actors:
            act.bake(1, self.N)
        cd = bpy.data.cameras.new('cam')
        cd.sensor_fit = 'HORIZONTAL'
        cd.sensor_width = 36
        cd.clip_start = 0.05
        cd.clip_end = 500
        cam = bpy.data.objects.new('cam', cd)
        self.sc.collection.objects.link(cam)
        self.sc.camera = cam
        cam.location = (0, 0, self.st.h)
        cam.rotation_euler = (math.pi / 2, 0, 0)
        for f in range(1, self.N + 1):
            cx, cy, z = self.window_at((f - 1) / max(1, self.N - 1))
            cd.lens, cd.shift_x, cd.shift_y = self.st.camera_for(cx, cy, z)
            cd.keyframe_insert('lens', frame=f)
            cd.keyframe_insert('shift_x', frame=f)
            cd.keyframe_insert('shift_y', frame=f)

    def window_at(self, t):
        w = self.window
        if t <= w[0][0]:
            return w[0][1:]
        for (t0, *a), (t1, *b) in zip(w, w[1:]):
            if t0 <= t <= t1:
                u = ease((t - t0) / max(1e-6, t1 - t0))
                return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
        return w[-1][1:]

    def plate_info(self):
        return dict(loc=self.loc, plate=stage.plate_path(self.loc), window=self.window,
                    blur=self.blur, grade=self.grade, tint=self.tint or self.st.tint,
                    fps=self.fps, frames=self.N, W=self.W, H=self.H)
