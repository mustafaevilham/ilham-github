"""Acting: a timeline of actions per character, evaluated frame by frame and baked to keys.

An action is a function of local time (seconds) returning a Pose. Consecutive actions are
cross-faded. On top of every pose go breathing, a little head life, blinks and lip-sync.
Props follow a hand while held and stay where they were left.

Bone rotation conventions (degrees, see character.py): for limbs +x swings forward (a bent
elbow/knee: forearm +x, shin -x); arm z is outward for the left arm and inward for the right
arm, so use side sign S = +1 (L) / -1 (R) and write z = S * outward. Spine/neck/head: +x bends
forward, y turns (positive = to the character's left), z tilts.
"""
import math

from mathutils import Euler, Matrix, Vector

R2D = math.pi / 180
BONES = ['root', 'spine', 'chest', 'neck', 'head'] + [
    f'{b}.{s}' for s in 'LR' for b in ('shoulder', 'upperarm', 'forearm', 'hand', 'thigh', 'shin', 'foot')]


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


class Pose:
    def __init__(self, pos=(0, 0, 0), heading=0.0, bones=None, lift=0.0, tilt=(0.0, 0.0),
                 lids=0.0, mouth=0.0, rootloc=0.0):
        self.pos = Vector(pos)
        self.heading = heading          # degrees about Z; 0 = facing -Y
        self.bones = dict(bones or {})  # name -> [x, y, z] degrees
        self.lift = lift                # extra height of the whole body (m)
        self.tilt = tilt                # (x, y) whole-body rotation, degrees (lying down)
        self.lids = lids                # 0 open .. 1 closed (on top of blinks)
        self.mouth = mouth              # 0..1 held mouth opening (on top of speech)
        self.rootloc = rootloc          # root bone moves up (bone Y) - bob/crouch

    def b(self, name):
        return self.bones.get(name, [0.0, 0.0, 0.0])

    def set(self, name, x=None, y=None, z=None):
        v = list(self.b(name))
        if x is not None: v[0] = x
        if y is not None: v[1] = y
        if z is not None: v[2] = z
        self.bones[name] = v
        return self

    def add(self, name, x=0.0, y=0.0, z=0.0):
        v = self.b(name)
        self.bones[name] = [v[0] + x, v[1] + y, v[2] + z]
        return self


def blend(p, q, t):
    """Pose between p and q (t 0..1)."""
    if t <= 0:
        return p
    if t >= 1:
        return q
    out = Pose(p.pos.lerp(q.pos, t), lerp_angle(p.heading, q.heading, t), {},
               lerp(p.lift, q.lift, t), (lerp(p.tilt[0], q.tilt[0], t), lerp(p.tilt[1], q.tilt[1], t)),
               lerp(p.lids, q.lids, t), lerp(p.mouth, q.mouth, t), lerp(p.rootloc, q.rootloc, t))
    for n in set(p.bones) | set(q.bones):
        a, b = p.b(n), q.b(n)
        out.bones[n] = [lerp(a[i], b[i], t) for i in range(3)]
    return out


def lerp_angle(a, b, t):
    d = (b - a + 180) % 360 - 180
    return a + d * t


# ---------------------------------------------------------------------------------------
# basic body poses (old: hunched elder)
def base(pos, heading, old=False):
    p = Pose(pos, heading)
    if old:
        p.set('spine', x=8).set('chest', x=6).set('neck', x=-10).set('head', x=-4)
    for s, S in (('L', 1), ('R', -1)):
        p.set('upperarm.' + s, x=3, z=S * 6).set('forearm.' + s, x=15).set('hand.' + s, x=5)
        p.set('thigh.' + s, x=2).set('shin.' + s, x=-4).set('foot.' + s, x=2)
    return p


def arms(p, side, upper=None, fore=None, hand=None, out=None, twist=None):
    S = 1 if side == 'L' else -1
    if upper is not None or out is not None or twist is not None:
        u = p.b('upperarm.' + side)
        p.set('upperarm.' + side, x=u[0] if upper is None else upper,
              y=u[1] if twist is None else S * twist, z=u[2] if out is None else S * out)
    if fore is not None:
        p.set('forearm.' + side, x=fore)
    if hand is not None:
        p.set('hand.' + side, x=hand)
    return p


# --- arm presets: (upper x, outward z, forearm x, hand x) -------------------------------
ARMS = {
    'down':      (3, 6, 15, 5),
    'sack':      (20, -12, 128, -10),     # holding a sack on the shoulder
    'hold':      (30, 8, 70, 0),          # holding something in front (book, scale)
    'hold_high': (55, 6, 60, -10),        # lifting something to look at it
    'give':      (65, 4, 15, 0),          # both hands held out
    'pray':      (28, 18, 100, -35),      # dua: palms up in front of the chest
    'pray_high': (45, 22, 110, -40),
    'finger':    (35, -5, 125, -20),      # raised index finger by the face
    'chest':     (22, -24, 118, 10),      # hand on the heart
    'point':     (80, 10, 5, 0),          # pointing forward
    'up':        (160, 25, 10, 0),        # arm raised high (waving, shouting)
    'ghost':     (95, 5, 50, 45),         # hands up like a ghost
    'face':      (15, -10, 140, -10),     # hand to face / mouth
    'knees':     (20, 6, 40, 10),         # resting on the knees (sitting)
    'lap':       (25, 12, 70, -25),       # open hands on the lap (sitting prayer)
    'reach':     (75, 8, 20, 10),         # reaching down/forward (bending)
    'rope':      (55, 10, 30, 0),         # lowering with ropes
    'shrug':     (10, 35, 70, -20),
    'book':      (30, -14, 82, 0),        # both hands close together, holding a book open
}


def set_arm(p, side, preset):
    u, o, f, h = ARMS[preset]
    return arms(p, side, upper=u, out=o, fore=f, hand=h)


def set_arms(p, left, right=None):
    set_arm(p, 'L', left)
    set_arm(p, 'R', right or left)
    return p


# --- whole-body actions (each returns fn(t) -> Pose) -----------------------------------
def stand(pos, heading, old=False, left='down', right=None, look=(0, 0), lean=0.0):
    def fn(t):
        p = base(pos, heading, old)
        set_arms(p, left, right)
        p.add('head', x=look[1], y=look[0])
        p.add('spine', x=lean)
        w = math.sin(2 * math.pi * t / 6.5)             # slow weight shift
        p.add('root', z=1.2 * w).add('spine', z=-0.9 * w).add('chest', z=-0.5 * w)
        p.add('thigh.L', x=0.8 * w).add('thigh.R', x=-0.8 * w)
        return p
    return fn


CUR_K = 1.0      # scale of the character being evaluated (set by Actor._eval)


def _smoother(t):
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def walk(p0, p1, dur, cycle=1.1, old=False, left='swing', right='swing', thigh=18, knee=38,
         armswing=14, run=False, keep='end'):
    """Walk from p0 to p1 in dur seconds. The step phase follows the distance actually
    covered (feet do not skate), the body accelerates from rest and slows down to a stop,
    and the legs settle into a standing pose when the walker arrives."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    D = d.length
    heading = math.degrees(math.atan2(d.x, -d.y)) if D > 1e-4 else 0.0
    # natural speed limits: an elder walks slowly, nobody walks at a running pace
    vcap = 3.0 if run else (0.85 if old else 1.15)
    if dur > 0 and D / dur > vcap:
        d = d * (vcap * dur / D)
        D = d.length
        if keep == 'end':        # arrive where planned; start closer instead
            p0 = p1 - d
        else:
            p1 = p0 + d
    cfg = {'in': True, 'out': True}       # start from rest / come to a stop (set by bake)
    T = min(0.7 if not run else 0.45, dur / 3.0) if dur > 0 else 0.0
    import os
    if os.environ.get('WALK_DEBUG'):
        print(f'WALK (capped) D={D:.2f}m dur={dur:.2f}s v={D / max(dur, 1e-3):.2f}m/s run={run} cycle={cycle}', flush=True)

    def prof():
        ti = T if cfg['in'] else 0.0
        to = T if cfg['out'] else 0.0
        vmax = D / max(1e-3, dur - ti / 2 - to / 2) if dur > 0 else 0.0
        return ti, to, vmax

    def dist(t):                          # distance covered at time t (trapezoid speed)
        ti, to, vmax = prof()
        if dur <= 0 or t >= dur:
            return D
        if t <= 0:
            return 0.0
        if t < ti:
            return vmax * t * t / (2 * ti)
        if t <= dur - to:
            return vmax * (t - ti / 2)
        r = dur - t
        return D - vmax * r * r / (2 * to)

    def speed(t):
        ti, to, vmax = prof()
        if dur <= 0 or t < 0 or t > dur:
            return 0.0
        if ti and t < ti:
            return vmax * t / ti
        if to and t > dur - to:
            return vmax * (dur - t) / to
        return vmax

    def fn(t):
        vmax = prof()[2]
        k = CUR_K
        L = 0.86 * k                                     # hip-to-ankle length
        natural = 5.5 * L * math.sin(math.radians(thigh))  # ground per cycle (calibrated on the rig)
        want = max(1e-3, vmax * cycle)                   # what the requested cadence needs
        amp = max(0.55, min(1.7, want / natural)) if vmax > 0 else 1.0
        stride = natural * amp
        s = dist(t)
        pos = p0 + (d * (s / D) if D > 1e-4 else Vector())
        p = base(pos, heading, old)
        e = _smoother(speed(t) / vmax * 1.6) if vmax > 0 else 0.0   # step size envelope
        th = 2 * math.pi * s / stride
        a_th = thigh * amp * e
        a_kn = knee * min(1.4, amp) * e
        p.rootloc = -0.022 * k * abs(math.cos(th)) * (2.0 if run else 1.0) * e
        p.add('spine', z=2.0 * math.sin(th) * e)      # sway above the hips (feet stay planted)
        p.add('spine', x=(10 if run else 2 * amp) * e, y=-5 * math.sin(th) * e)
        p.add('chest', y=-3 * math.sin(th) * e)
        p.add('head', x=1.5 * math.cos(2 * th) * e, y=2.5 * math.sin(th) * e)
        for side, off in (('L', 0.0), ('R', math.pi)):
            a = th + off
            sw = math.sin(a)
            flex = a_kn * max(0.0, math.cos(a)) ** 1.5 + 6 * e
            p.set('thigh.' + side, x=a_th * sw + 2 + 2 * e)
            p.set('shin.' + side, x=-flex - 4 * (1 - e))
            # foot stays flat-ish on the ground while planted, toe lifts in the swing
            p.set('foot.' + side, x=-(a_th * sw) * 0.6 + flex * 0.55 + 2 * (1 - e))
            mode = left if side == 'L' else right
            if mode == 'swing':
                S = 1 if side == 'L' else -1
                lag = math.sin(a - 0.35)                 # forearm follows the upper arm
                p.set('upperarm.' + side, x=-armswing * min(1.3, amp) * sw * e + 3, z=S * 6)
                p.set('forearm.' + side, x=15 + ((55 if run else 6) + 12 * max(0.0, -lag)) * e)
                p.set('hand.' + side, x=5 + 6 * max(0.0, -lag) * e)
            else:
                set_arm(p, side, mode)
        return p
    fn.cfg = cfg
    return fn


def run(p0, p1, dur, **kw):
    kw.setdefault('cycle', 0.62)
    return walk(p0, p1, dur, thigh=34, knee=80, armswing=38, run=True, **kw)


def sit_chair(pos, heading, seat=0.48, k=1.0, left='knees', right=None, lean=0.0):
    def fn(t):
        p = base(pos, heading)
        for s in 'LR':
            p.set('thigh.' + s, x=88).set('shin.' + s, x=-88).set('foot.' + s, x=0)
        p.lift = seat - 0.93 * k
        p.add('spine', x=lean)
        set_arms(p, left, right)
        return p
    return fn


def sit_floor(pos, heading, k=1.0, left='lap', right=None, lean=5.0, old=False):
    """Cross-legged on the floor."""
    def fn(t):
        p = base(pos, heading, old)
        for s, S in (('L', 1), ('R', -1)):
            p.set('thigh.' + s, x=85, z=S * 38, y=0).set('shin.' + s, x=-150).set('foot.' + s, x=20)
        p.lift = 0.16 - 0.93 * k
        p.add('spine', x=lean)
        set_arms(p, left, right)
        return p
    return fn


def kneel(pos, heading, k=1.0, left='down', right=None, lean=0.0, old=False, sit_back=False):
    """On both knees, upright (or sitting back on the heels)."""
    def fn(t):
        p = base(pos, heading, old)
        for s in 'LR':
            if sit_back:
                p.set('thigh.' + s, x=70).set('shin.' + s, x=-155).set('foot.' + s, x=-60)
            else:
                p.set('thigh.' + s, x=-5).set('shin.' + s, x=-92).set('foot.' + s, x=-40)
        p.lift = (0.30 if sit_back else 0.47) * k - 0.93 * k + 0.05
        p.add('spine', x=lean)
        set_arms(p, left, right)
        return p
    return fn


def lie(pos, heading, k=1.0, left='down', right='chest'):
    """On the back, face up (feet at pos, head towards heading+180)."""
    def fn(t):
        p = Pose(pos, heading)
        p.tilt = (-90.0, 0.0)
        p.lift = 0.12 * k
        set_arms(p, 'down', 'down')
        arms(p, 'L', upper=4, out=14, fore=4, hand=-20)
        if right == 'chest':
            arms(p, 'R', upper=40, out=-30, fore=100, hand=0)
        p.set('head', x=-8)
        p.lids = 1.0
        return p
    return fn


def bend(pos, heading, depth=1.0, old=False, left='reach', right='reach'):
    def fn(t):
        p = base(pos, heading, old)
        p.add('spine', x=38 * depth).add('chest', x=22 * depth).add('neck', x=-20 * depth)
        for s in 'LR':
            p.set('thigh.' + s, x=35 * depth).set('shin.' + s, x=-55 * depth).set('foot.' + s, x=20 * depth)
        p.rootloc = -0.10 * depth
        set_arms(p, left, right)
        return p
    return fn


def gesture(base_fn, fn_mod):
    """Wrap an action: fn_mod(pose, t) edits the pose."""
    def fn(t):
        p = base_fn(t)
        fn_mod(p, t)
        return p
    if hasattr(base_fn, 'cfg'):
        fn.cfg = base_fn.cfg
    return fn


def cycle_arm(side, a, b, period):
    """fn_mod swinging one arm between presets a and b (digging, hammering, waving)."""
    def mod(p, t):
        u = 0.5 - 0.5 * math.cos(2 * math.pi * t / period)
        pa, pb = ARMS[a], ARMS[b]
        S = 1 if side == 'L' else -1
        arms(p, side, upper=lerp(pa[0], pb[0], u), out=lerp(pa[1], pb[1], u),
             fore=lerp(pa[2], pb[2], u), hand=lerp(pa[3], pb[3], u))
    return mod


def beats(seed=0, every=(1.8, 3.2), length=(0.9, 1.4), span=200.0):
    """Irregular smooth accents (0..1) like the beats of a speaking hand: each one rises
    and falls softly; the pauses between them vary."""
    import random
    r = random.Random(seed)
    ev, t = [], r.uniform(0.1, 0.8)
    while t < span:
        ev.append((t, r.uniform(*length), r.uniform(0.6, 1.0)))
        t += r.uniform(*every)

    def b(t):
        v = 0.0
        for t0, L, h in ev:
            if t0 <= t < t0 + L:
                v = max(v, h * math.sin(math.pi * (t - t0) / L) ** 2)
            elif t0 > t:
                break
        return v
    return b


def talk_gesture(side='R', amp=1.0, seed=0, nod=True):
    """fn_mod: a speaking person's hand rises a little on the stressed words and settles
    again; the head nods gently with it. Calm, not a constant waving."""
    b = beats(seed)
    S = 1 if side == 'L' else -1

    def mod(p, t):
        v = b(t) * amp
        p.add('upperarm.' + side, x=10 * v, z=S * 5 * v)
        p.add('forearm.' + side, x=20 * v)
        p.add('hand.' + side, x=-10 * v)
        if nod:
            p.add('head', x=3.5 * v, y=2.0 * math.sin(2 * math.pi * t / 4.3 + seed))
    return mod


def body_beats(bone='spine', amp=5.0, offset=0.0, seed=0, every=(0.9, 1.7), length=(0.6, 0.95)):
    """fn_mod: soft irregular movements of the body (laughing, sobbing)."""
    b = beats(seed, every, length)

    def mod(p, t):
        p.add(bone, x=offset + amp * b(t))
    return mod


# ---------------------------------------------------------------------------------------
class Actor:
    def __init__(self, ch, fps, seed=1):
        self.ch, self.fps = ch, fps
        self.items = []          # (f0, f1, fn)
        self.talks = []          # (f0, env)
        self.blink_every = (2.2, 4.8)
        self.seed = seed
        self.holds = []          # (f0, f1, prop, bone, offset Matrix or None)
        self.look = []           # (f0, f1, yaw, pitch) head offsets

    def do(self, f0, f1, fn):
        self.items.append((f0, f1, fn))
        return self

    def talk(self, f0, env):
        self.talks.append((f0, env))

    def hold(self, f0, f1, prop, bone='hand.R', offset=None):
        self.holds.append((f0, f1, prop, bone, offset))

    def _active(self, f):
        """index of the item in charge at frame f: among those covering f, the one that
        started last (ties: added last); else the last one that ended before f; else the
        first one."""
        cover = [i for i, (f0, f1, _) in enumerate(self.items) if f0 <= f <= f1]
        if cover:
            return max(cover, key=lambda i: (self.items[i][0], i))
        before = [i for i, (f0, f1, _) in enumerate(self.items) if f1 < f]
        if before:
            return max(before, key=lambda i: (self.items[i][1], i))
        return min(range(len(self.items)), key=lambda i: self.items[i][0]) if self.items else None

    def _eval(self, i, f):
        global CUR_K
        CUR_K = self.ch.k
        f0, f1, fn = self.items[i]
        return fn((min(max(f, f0), f1) - f0) / self.fps)

    def pose_at(self, f, fade=None):
        fade = fade if fade is not None else int(0.6 * self.fps)
        i = self._active(f)
        if i is None:
            return None
        cur = self._eval(i, f)
        f0 = self.items[i][0]
        if f0 <= f < f0 + fade and f0 > 1:
            j = self._active(f0 - 1)
            if j is not None and j != i:
                cur = blend(self._eval(j, f), cur, _smoother((f - f0) / fade))
        return cur

    def _shadow(self):
        """Soft blob shadow on the ground under the character (cheap, anime-like)."""
        import bpy
        k = self.ch.k
        me = bpy.data.meshes.new(self.ch.spec['name'] + '_shadow')
        n = 24
        pts = [(0, 0, 0)] + [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0) for i in range(n)]
        me.from_pydata(pts, [], [(0, i + 1, (i + 1) % n + 1) for i in range(n)])
        ob = bpy.data.objects.new(me.name, me)
        self.ch.coll.objects.link(ob)
        ob.scale = (0.30 * k, 0.22 * k, 1)
        m = bpy.data.materials.get('blobshadow')
        if m is None:
            m = bpy.data.materials.new('blobshadow')
            m.use_nodes = True
            nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial')
            tc = nt.nodes.new('ShaderNodeTexCoord')
            gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
            nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange')
            mr.inputs['From Min'].default_value = 0.0
            mr.inputs['From Max'].default_value = 0.8
            mr.inputs['To Max'].default_value = 0.55
            nt.links.new(gr.outputs['Fac'], mr.inputs['Value'])
            em = nt.nodes.new('ShaderNodeEmission')
            em.inputs['Color'].default_value = (0.02, 0.015, 0.01, 1)
            tr = nt.nodes.new('ShaderNodeBsdfTransparent')
            mx = nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(mr.outputs['Result'], mx.inputs['Fac'])
            nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs['Surface'])
        me.materials.append(m)
        return ob

    def bake(self, f0, f1):
        import random
        ch, fps = self.ch, self.fps
        shadow = self._shadow()
        arm = ch.arm
        P = arm.pose.bones
        rnd = random.Random(self.seed)
        blinks, t = [], f0 + rnd.uniform(0.3, 1.5) * fps
        while t < f1:
            blinks.append(int(t))
            t += rnd.uniform(*self.blink_every) * fps
        env = {}
        for tf0, e in self.talks:
            for i, v in enumerate(e):
                env[tf0 + i] = max(env.get(tf0 + i, 0.0), float(v))
        ph = [rnd.uniform(0, 6.28) for _ in range(6)]
        for i0, i1, fn in self.items:      # walks cut at the shot edges keep walking
            if hasattr(fn, 'cfg'):
                fn.cfg['in'] = i0 > f0 + 1
                fn.cfg['out'] = i1 < f1 - 1
        for f in range(f0, f1 + 1):
            p = self.pose_at(f)
            if p is None:
                continue
            tt = f / fps
            # life: breathing, small head drift
            br = math.sin(2 * math.pi * tt / 3.8 + ph[0])
            p.add('chest', x=0.8 * br).add('spine', x=0.4 * br)
            p.add('head', x=1.0 * math.sin(2 * math.pi * tt / 5.1 + ph[1]),
                  y=2.0 * math.sin(2 * math.pi * tt / 7.3 + ph[2]),
                  z=0.8 * math.sin(2 * math.pi * tt / 6.2 + ph[3]))
            sp = env.get(f, 0.0)
            if sp > 0:
                p.add('head', x=2.5 * (sp - 0.3))
            # whole body
            hd = p.heading * R2D
            arm.location = p.pos + Vector((0, 0, p.lift))
            arm.rotation_euler = (p.tilt[0] * R2D, p.tilt[1] * R2D, hd)   # XYZ: tilt, then heading
            arm.keyframe_insert('location', frame=f)
            arm.keyframe_insert('rotation_euler', frame=f)
            lying = abs(p.tilt[0]) > 45
            shadow.location = (p.pos.x, p.pos.y, 0.006)
            if lying:      # long shadow along the body (feet at pos, head away)
                d = Vector((math.sin(hd), -math.cos(hd), 0)) * -0.8 * ch.k
                shadow.location = (p.pos.x + d.x, p.pos.y + d.y, 0.006)
            shadow.rotation_euler = (0, 0, hd)
            shadow.scale = ((0.32 if lying else 0.30) * ch.k, (1.0 if lying else 0.22) * ch.k, 1)
            for path in ('location', 'rotation_euler', 'scale'):
                shadow.keyframe_insert(path, frame=f)
            for n in BONES:
                v = p.b(n)
                P[n].rotation_euler = (v[0] * R2D, v[1] * R2D, v[2] * R2D)
                P[n].keyframe_insert('rotation_euler', frame=f)
            P['root'].location = (0, p.rootloc, 0)
            P['root'].keyframe_insert('location', frame=f)
            # eyes
            bl = 0.0
            for b in blinks:
                d = (f - b) / fps
                if 0 <= d < 0.06: bl = max(bl, d / 0.06)
                elif 0.06 <= d < 0.10: bl = 1.0
                elif 0.10 <= d < 0.20: bl = max(bl, 1 - (d - 0.10) / 0.10)
            lid = max(bl, p.lids)
            for ob, closed in ch.lids:
                ob.scale.z = max(0.0001, closed * lid)
                ob.keyframe_insert('scale', frame=f)
            # mouth
            m, rest, R = ch.mouth, ch.mouth_rest, ch.R
            v = min(1.0, sp + p.mouth)
            m.scale = (rest.x * (1 - 0.25 * v), rest.y, rest.z + v * R * 0.10)
            m.keyframe_insert('scale', frame=f)
        # props: baked for all actors together (bake_props), so they can pass between hands


def _hand_tip(arm, side):
    pb = arm.pose.bones['hand.' + side]
    return (arm.matrix_world @ pb.matrix) @ Vector((0, pb.length, 0))


def held_matrix(act, bone, off):
    """world matrix of a prop held by act on bone ('hands' = between both hands, turned
    with the body) with the offset matrix off."""
    arm = act.ch.arm
    if bone == 'hands':
        mid = (_hand_tip(arm, 'L') + _hand_tip(arm, 'R')) / 2
        rot = arm.matrix_world.to_3x3().normalized().to_4x4()
        m = Matrix.Translation(mid) @ rot
        return m @ (off if off is not None else Matrix())
    pb = arm.pose.bones[bone]
    m = arm.matrix_world @ pb.matrix
    return m @ (off if off is not None else Matrix.Translation((0, pb.length * 1.0, 0)))


RESTS = {}     # prop name -> (Matrix world at rest, settle seconds): where a released prop goes


def place(prop, loc, rot=(0.0, 0.0, 0.0), settle=0.3):
    """When prop is let go, it settles to loc (rot: XYZ euler radians) instead of
    staying in the air where the hand left it."""
    RESTS[prop.name] = (Matrix.LocRotScale(Vector(loc), Euler(rot), None), settle)


def bake_props(actors, f0, f1, fps=30):
    """Key every held prop over f0..f1. A prop follows whoever holds it (the hold that
    started last wins), so it can pass from hand to hand and between people; when it is
    let go it stays, or settles to its place() spot."""
    import bpy
    sc = bpy.context.scene
    props = {}
    for act in actors:
        for (h0, h1, prop, bone, off) in act.holds:
            props.setdefault(prop.name, [prop, []])[1].append((h0, h1, act, bone, off))
    if not props:
        return
    state = {n: {'last': v[0].matrix_world.copy(), 'rel': None, 'from': None} for n, v in props.items()}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for n, (prop, hs) in props.items():
            st = state[n]
            cover = [h for h in hs if h[0] <= f <= h[1]]
            if cover:
                h0, h1, act, bone, off = max(cover, key=lambda h: h[0])
                st['last'] = held_matrix(act, bone, off)
                st['rel'] = None
                m = st['last']
            else:
                m = st['last']
                ended = [h for h in hs if h[1] < f]
                if n in RESTS and ended:
                    if st['rel'] is None:
                        st['rel'], st['from'] = f, st['last'].copy()
                    rest, secs = RESTS[n]
                    u = min(1.0, (f - st['rel']) / max(1.0, secs * fps))
                    u = u * u * (3 - 2 * u)
                    a, b = st['from'].decompose(), rest.decompose()
                    loc = a[0].lerp(b[0], u)
                    rot = a[1].slerp(b[1], u)
                    m = Matrix.LocRotScale(loc, rot, a[2])
                    if u >= 1.0:
                        st['last'] = m
            prop.matrix_world = m
            prop.keyframe_insert('location', frame=f)
            prop.keyframe_insert('rotation_euler', frame=f)


# --- work and story actions (round 2) ----------------------------------------------------
def _arm_mix(p, side, a, b, u):
    pa = ARMS[a] if isinstance(a, str) else a
    pb = ARMS[b] if isinstance(b, str) else b
    arms(p, side, upper=lerp(pa[0], pb[0], u), out=lerp(pa[1], pb[1], u),
         fore=lerp(pa[2], pb[2], u), hand=lerp(pa[3], pb[3], u))


def _seg(t, keys):
    """piecewise smooth value: keys [(t, value), ...] (value: number or tuple)."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = _smoother((t - t0) / max(1e-6, t1 - t0))
            if isinstance(a, tuple):
                return tuple(lerp(a[i], b[i], u) for i in range(len(a)))
            return lerp(a, b, u)
    return keys[-1][1]


def _squat(p, depth, k=1.0):
    """bend at the hips and knees (depth 0..1), feet staying on the ground."""
    p.add('spine', x=34 * depth).add('chest', x=16 * depth).add('neck', x=-18 * depth)
    for s in 'LR':
        p.set('thigh.' + s, x=40 * depth + 2).set('shin.' + s, x=-62 * depth - 4).set('foot.' + s, x=22 * depth + 2)
    p.rootloc = -0.12 * depth * k


SHOVEL_LOAD = (0.30, 0.66)     # fraction of a shovel cycle when soil is on the blade


def shovel_work(pos, h_pile, h_pit, period=3.2, old=False):
    """Dig soil from the pile (facing h_pile) and throw it into the grave (facing h_pit),
    over and over: push the blade in, lift, turn, toss, turn back."""
    def fn(t):
        u = (t % period) / period
        hd = _seg(u, [(0.0, 0.0), (0.42, 0.0), (0.58, 1.0), (0.78, 1.0), (0.98, 0.0)])
        heading = lerp_angle(h_pile, h_pit, hd)
        p = base(pos, heading, old)
        depth = _seg(u, [(0.0, 0.45), (0.14, 1.05), (0.28, 1.1), (0.44, 0.40), (0.62, 0.3),
                         (0.70, 0.45), (0.85, 0.3), (1.0, 0.35)])
        _squat(p, depth, CUR_K)
        # right hand: low on the shaft (pushes and lifts); left hand: top of the shaft
        R = _seg(u, [(0.0, (55, 8, 40, 0)), (0.2, (78, 6, 22, 10)), (0.30, (70, 6, 30, 5)),
                     (0.46, (42, 8, 72, 0)), (0.62, (45, 8, 65, 0)), (0.70, (72, 4, 18, 0)),
                     (0.82, (50, 8, 45, 0)), (1.0, (55, 8, 40, 0))])
        L = _seg(u, [(0.0, (40, 10, 80, 0)), (0.2, (52, 10, 60, 0)), (0.46, (30, 12, 95, 0)),
                     (0.62, (32, 12, 90, 0)), (0.70, (55, 8, 55, 0)), (1.0, (40, 10, 80, 0))])
        _arm_mix(p, 'R', R, R, 0)
        _arm_mix(p, 'L', L, L, 0)
        p.add('chest', y=-8 * math.sin(math.pi * hd))      # the twist of the throw
        return p
    return fn


def lower_rope(pos, heading, d0=0.25, d1=0.95, dur=6.0, t0=0.0):
    """Hold a rope with both hands in front and pay it out: bending lower and reaching
    further down as the load goes down (d0 -> d1 between t0 and t0 + dur)."""
    def fn(t):
        u = _smoother(max(0.0, min(1.0, (t - t0) / max(1e-3, dur))))
        p = base(pos, heading)
        depth = lerp(d0, d1, u)
        _squat(p, depth, CUR_K)
        a = (lerp(48, 70, u), 12, lerp(38, 12, u), 5)
        _arm_mix(p, 'L', a, a, 0)
        b = (lerp(52, 74, u), 10, lerp(34, 10, u), 5)
        _arm_mix(p, 'R', b, b, 0)
        p.add('spine', z=1.0 * math.sin(2 * math.pi * t / 2.4))     # small effort sway
        return p
    return fn


def throw(pos, heading, t_wind, t_release, child=True):
    """Wind up and throw with the right arm (step into it), then follow through."""
    def fn(t):
        p = base(pos, heading)
        w = _seg(t, [(t_wind - 0.45, 0.0), (t_wind, 1.0), (t_release - 0.12, 1.0),
                     (t_release + 0.06, -1.0), (t_release + 0.7, -0.6), (t_release + 1.6, 0.0)])
        # w: 0 rest, 1 wound up (arm back over the shoulder), -1 thrown (arm forward)
        if w >= 0:
            a = (lerp(3, 150, w), lerp(6, 25, w), lerp(15, 95, w), lerp(5, -20, w))
        else:
            v = -w
            a = (lerp(3, 75, v), lerp(6, -5, v), lerp(15, 10, v), lerp(5, 10, v))
        _arm_mix(p, 'R', a, a, 0)
        _arm_mix(p, 'L', 'down', (40, 15, 30, 0), max(0.0, w) + max(0.0, -w) * 0.5)
        p.add('chest', y=22 * w).add('spine', y=10 * w, x=-6 * max(0.0, w) + 14 * max(0.0, -w))
        p.add('thigh.L', x=18 * max(0.0, -w)).add('shin.L', x=-10 * max(0.0, -w))
        p.add('thigh.R', x=-12 * max(0.0, -w))
        return p
    return fn


def hit_react(pos, heading, t_hit, old=True, left='down'):
    """Struck on the head at t_hit: the head snaps back and aside, the body staggers, a hand
    goes up to the hurt place and stays there."""
    def fn(t):
        p = base(pos, heading, old)
        set_arm(p, 'L', left)
        r = t - t_hit
        snap = _seg(r, [(-0.01, 0.0), (0.06, 1.0), (0.35, 0.55), (1.2, 0.25)])
        p.add('head', x=-22 * snap, y=-14 * snap, z=-10 * snap)
        p.add('neck', x=-8 * snap).add('spine', x=-7 * snap, z=-4 * snap)
        p.add('root', z=-3 * snap)
        hand = _seg(r, [(0.0, 0.0), (0.12, 0.0), (0.45, 1.0)])
        _arm_mix(p, 'R', 'down', (40, -18, 150, -10), hand)    # hand to the head
        p.add('head', x=10 * hand * (r > 0.4))                  # then bows a little in pain
        return p
    return fn


def put_down(pos, heading, t_down, t_up, depth=0.9, old=False, left='reach', right='reach',
             before='hold', after='down'):
    """Carry something (arms 'before'), bend down to put it on the ground (t_down = hands
    lowest), stand up again by t_up with arms 'after'."""
    def fn(t):
        p = base(pos, heading, old)
        mid = (t_down + t_up) / 2
        d = _seg(t, [(t_down - 0.9, 0.0), (t_down, depth), (t_down + 0.35, depth), (t_up, 0.0)])
        _squat(p, d, CUR_K)
        for side, pre in (('L', left), ('R', right)):
            if t < t_down:
                _arm_mix(p, side, before, pre, _smoother((t - (t_down - 0.9)) / 0.9))
            else:
                _arm_mix(p, side, pre, after, _smoother((t - t_down - 0.35) / max(0.1, t_up - t_down - 0.35)))
        return p
    return fn
