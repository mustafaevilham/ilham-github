"""The 60 shots of the film. Each function gets a shotkit.Shot (S) and stages it:
location + camera window, people (from cast), their actions over the shot (times are
fractions 0..1 of the shot, so the shot fits whatever length the narration gives it), props.

Positions are given as points of the location picture: S.at(u, v) = the ground there.
Headings: 0 faces the camera, 180 faces away, 90 faces screen-right, -90 screen-left.
"""
import math
import random

import acting as A
import cast as C
import props as P

SHOTS = {}


def shot(n):
    def reg(fn):
        SHOTS[n] = fn
        return fn
    return reg


def chatter(S, act, t0, t1, seed=0, strength=0.7):
    """Silent speech: the mouth moves as if talking (no voice of its own)."""
    r = random.Random(seed)
    f0, f1 = S.frame(t0), S.frame(t1)
    env, v = [], 0.0
    for i in range(f1 - f0):
        if i % max(1, int(S.fps * 0.13)) == 0:
            v = r.choice([0.0, 0.3, 0.6, 0.9, 0.5]) * strength
        env.append(v)
    act.talk(f0, env)


def F(S, t):
    return S.frame(t)


def win(*keys):
    return [tuple(k) for k in keys]


# ---------------------------------------------------------------- narrator (study, L1)
NARR_SPOT = (0.585, 0.875)     # under the seat of the carved armchair in the picture
NARR_HEAD = -18                 # turned a little from the chair's angle towards the camera
NW = lambda cy, z: (0.585, cy, z)


def narrator_seated(S, left='knees', right=None, lean=0.0, talk=True, extra=None):
    p = S.at(*NARR_SPOT)
    n = S.person(C.NARRATOR)
    n.do(1, S.N, A.sit_chair(p, NARR_HEAD, seat=0.52, k=n.ch.k, left=left, right=right, lean=lean))
    if extra:
        extra(n, p)
    if talk:
        S.talk(n, 0.0, 1.0)
    return n, p


@shot(1)
def s01(S):
    S.location('L1', window=win((0, 0.56, 0.60, 1.9), (1, 0.57, 0.61, 2.15)), blur=1.0)
    narrator_seated(S, left='knees')


@shot(2)
def s02(S):
    S.location('L1', window=win((0, 0.585, 0.60, 4.2), (1, 0.585, 0.60, 4.6)), blur=3.0)
    n, p = narrator_seated(S, left='knees', right='knees', lean=8)
    n.do(F(S, 0.15), S.N, A.sit_chair(p, NARR_HEAD, seat=0.52, k=n.ch.k, left='knees', right='finger', lean=12))


@shot(3)
def s03(S):
    S.location('L1', window=win((0, 0.585, 0.64, 2.9), (1, 0.585, 0.64, 3.1)), blur=2.0)
    n, p = narrator_seated(S, left='hold_high', right='hold_high')
    bal = P.scale_balance((p[0], p[1] - 0.4, 1.0))
    from mathutils import Matrix
    n.hold(1, S.N, bal, 'hand.R', Matrix.Translation((0, 0.06, -0.02)))


@shot(4)
def s04(S):
    S.location('L1', window=win((0, 0.585, 0.66, 2.4), (1, 0.585, 0.64, 2.6)), blur=1.5)
    n, p = narrator_seated(S, left='hold', right='hold')
    nb = P.notebook((p[0], p[1] - 0.35, 0.7))
    from mathutils import Matrix, Euler
    n.hold(1, S.N, nb, 'hand.R', Matrix.Translation((0.05, 0.05, 0.0)) @ Euler((1.4, 0, 0)).to_matrix().to_4x4())


@shot(5)
def s05(S):
    # the lamp flame on the desk
    S.location('L1', window=win((0, 0.82, 0.34, 4.5), (1, 0.82, 0.34, 5.2)), blur=0.0, ground=False)


# ---------------------------------------------------------------- the village wakes
@shot(6)
def s06(S):
    S.location('L2', window=win((0, 0.42, 0.48, 1.25), (1, 0.58, 0.48, 1.25)), ground=False)


@shot(7)
def s07(S):
    S.location('L3', window=win((0, 0.5, 0.5, 1.05), (1, 0.48, 0.58, 1.35)), ground=False)


@shot(8)
def s08(S):
    S.location('L3', window=win((0, 0.45, 0.62, 1.6), (1, 0.50, 0.64, 1.7)))
    w = S.person(C.WALI)
    w.ch.add_sack('L')
    d0, d1 = S.at(0.425, 0.79), S.at(0.52, 0.90)
    w.do(1, F(S, 0.18), A.stand(d0, 20, old=True, left='sack'))
    w.do(F(S, 0.22), F(S, 0.85), A.walk(d0, d1, (F(S, 0.85) - F(S, 0.22)) / S.fps, cycle=1.25, old=True, left='sack'))
    w.do(F(S, 0.88), S.N, A.stand(d1, 25, old=True, left='sack', look=(-15, 0)))


@shot(9)
def s09(S):
    S.location('L2', window=win((0, 0.5, 0.55, 1.15), (1, 0.52, 0.52, 1.3)))
    w = S.person(C.WALI)
    w.ch.add_sack('L')
    a, b = S.at(0.50, 0.93), S.at(0.56, 0.66)
    w.do(1, S.N, A.walk(a, b, S.seconds, cycle=1.25, old=True, left='sack'))
    # a mother hurries two children into a doorway (left)
    m = S.person(C.villager(3, female=True))
    k1, k2 = S.person(C.villager(1, child=True)), S.person(C.villager(2, child=True))
    m0, m1 = S.at(0.30, 0.74), S.at(0.20, 0.71)
    m.do(1, F(S, 0.2), A.stand(m0, 60, left='give'))
    m.do(F(S, 0.2), F(S, 0.75), A.walk(m0, m1, (F(S, 0.75) - F(S, 0.2)) / S.fps, cycle=0.9))
    m.do(F(S, 0.78), S.N, A.stand(m1, 180))
    for i, k in enumerate((k1, k2)):
        k0, kk = S.at(0.36 + 0.04 * i, 0.76), S.at(0.23 + 0.02 * i, 0.72)
        k.do(1, F(S, 0.25), A.stand(k0, -30))
        k.do(F(S, 0.25), F(S, 0.7), A.run(k0, kk, (F(S, 0.7) - F(S, 0.25)) / S.fps))
        k.do(F(S, 0.73), S.N, A.stand(kk, 180))
    # a man on the right turns his back
    v = S.person(C.villager(4))
    vp = S.at(0.74, 0.74)
    v.do(1, F(S, 0.35), A.stand(vp, -60))
    v.do(F(S, 0.45), S.N, A.stand(vp, 160))


@shot(10)
def s10(S):
    S.location('L2', window=win((0, 0.30, 0.62, 2.4), (1, 0.31, 0.62, 2.6)))
    w1 = S.person(C.villager(5, female=True))
    w2 = S.person(C.villager(6, female=True))
    p1, p2 = S.at(0.26, 0.80), S.at(0.33, 0.80)
    w1.do(1, S.N, A.stand(p1, 50, left='down', right='face', look=(20, 0), lean=6))
    w2.do(1, S.N, A.stand(p2, -40, look=(-25, 0)))
    chatter(S, w1, 0.05, 0.6, seed=1, strength=0.5)
    chatter(S, w2, 0.6, 0.95, seed=2, strength=0.5)
    wa = S.person(C.WALI)
    wa.ch.add_sack('L')
    a, b = S.at(0.20, 0.66), S.at(0.42, 0.66)
    wa.do(1, S.N, A.walk(a, b, S.seconds, cycle=1.25, old=True, left='sack'))


# ---------------------------------------------------------------- children and the stone
def kids(S, n, area, seed):
    r = random.Random(seed)
    out = []
    for i in range(n):
        k = S.person(C.villager(10 + i + seed, child=True))
        u = area[0] + r.uniform(-area[2], area[2])
        v = area[1] + r.uniform(-0.02, 0.02)
        out.append((k, S.at(u, v)))
    return out


@shot(11)
def s11(S):
    S.location('L2', window=win((0, 0.50, 0.62, 1.8), (1, 0.50, 0.62, 1.95)))
    w = S.person(C.WALI)
    w.ch.add_sack('L')
    wp = S.at(0.62, 0.74)
    w.do(1, F(S, 0.4), A.walk(S.at(0.58, 0.69), wp, F(S, 0.4) / S.fps, cycle=1.25, old=True, left='sack'))
    w.do(F(S, 0.45), S.N, A.stand(wp, -55, old=True, left='sack'))
    mu = S.person(C.MUROD)
    mp = S.at(0.40, 0.80)
    mu.do(1, S.N, A.gesture(A.stand(mp, 50, right='point'), lambda p, t: p.add('head', z=6 * math.sin(t * 9))))
    chatter(S, mu, 0.1, 0.9, seed=3, strength=1.0)
    for i, (k, kp) in enumerate(kids(S, 3, (0.36, 0.78, 0.07), 11)):
        k.do(1, S.N, A.gesture(A.stand(kp, 40, right='point' if i % 2 else 'face'),
                               lambda p, t, i=i: p.add('spine', x=-6 + 6 * math.sin(t * 10 + i))))
        chatter(S, k, 0.0, 1.0, seed=10 + i, strength=0.9)


@shot(12)
def s12(S):
    S.location('L2', window=win((0, 0.55, 0.62, 1.9), (1, 0.55, 0.64, 2.05)))
    w = S.person(C.WALI)
    wp = S.at(0.56, 0.76)
    st = P.stone((wp[0] - 0.15, wp[1] - 0.45, 0.04))
    w.do(1, F(S, 0.15), A.stand(wp, -20, old=True))
    w.do(F(S, 0.2), F(S, 0.45), A.bend(wp, -20, depth=1.0, old=True, right='reach'))
    w.do(F(S, 0.55), S.N, A.stand(wp, -20, old=False, right='up'))
    w.hold(F(S, 0.40), S.N, st, 'hand.R')
    for i, (k, kp) in enumerate(kids(S, 4, (0.40, 0.74, 0.08), 12)):
        away = S.at(0.12 + 0.06 * i if i % 2 else 0.30 + 0.1 * i, 0.70 - 0.01 * i)
        k.do(1, F(S, 0.45), A.stand(kp, 40))
        k.do(F(S, 0.5), S.N, A.run(kp, away, (S.N - F(S, 0.5)) / S.fps))


@shot(13)
def s13(S):
    S.location('L2', window=win((0, 0.56, 0.52, 3.4), (1, 0.56, 0.52, 3.7)), blur=2.0)
    w = S.person(C.WALI)
    wp = S.at(0.56, 0.76)
    st = P.stone((wp[0], wp[1], 1.5))
    w.do(1, F(S, 0.1), A.stand(wp, -10, right='up'))
    w.do(F(S, 0.35), S.N, A.stand(wp, -10, old=True, right='down', look=(0, 12)))
    w.hold(1, S.N, st, 'hand.R')


@shot(14)
def s14(S):
    S.location('L6', window=win((0, 0.66, 0.58, 1.5), (1, 0.70, 0.60, 1.6)))
    w = S.person(C.WALI)
    w.ch.add_sack('L')
    a, b = S.at(0.70, 0.64), S.at(0.74, 0.80)
    w.do(1, S.N, A.walk(a, b, S.seconds, cycle=1.3, old=True, left='sack'))
    w.do(1, S.N, A.gesture(A.walk(a, b, S.seconds, cycle=1.3, old=True, left='sack'),
                           lambda p, t: p.add('head', x=14)))
    for i in range(3):
        wm = S.person(C.villager(20 + i, female=True))
        p0 = S.at(0.66 + 0.04 * i, 0.70 + 0.02 * i)
        p1 = S.at(0.58 + 0.03 * i, 0.66)
        wm.do(1, F(S, 0.25 + 0.05 * i), A.stand(p0, 30))
        wm.do(F(S, 0.3 + 0.05 * i), S.N, A.walk(p0, p1, (S.N - F(S, 0.3 + 0.05 * i)) / S.fps, cycle=0.9))


@shot(15)
def s15(S):
    S.location('L5', window=win((0, 0.5, 0.55, 1.05), (1, 0.5, 0.55, 1.15)))
    # rows of men at the front, kneeling, facing the mihrab (away from camera)
    for row, v in enumerate((0.62, 0.65)):
        for i in range(6):
            m = S.person(C.villager(30 + row * 6 + i))
            p = S.at(0.36 + 0.055 * i, v)
            m.do(1, S.N, A.kneel(p, 180, k=m.ch.k, sit_back=True, left='lap'))
    w = S.person(C.WALI)
    wp = S.at(0.50, 0.86)
    w.do(1, S.N, A.kneel(wp, 180, k=w.ch.k, sit_back=True, left='lap', old=True))


@shot(16)
def s16(S):
    S.location('L5', window=win((0, 0.5, 0.42, 3.0), (1, 0.5, 0.42, 3.3)), blur=3.0)
    w = S.person(C.WALI)
    wp = S.at(0.5, 0.80)
    w.do(1, S.N, A.gesture(A.kneel(wp, 0, k=w.ch.k, sit_back=True, left='pray'),
                           lambda p, t: setattr(p, 'lids', 1.0)))
    chatter(S, w, 0.2, 0.9, seed=16, strength=0.25)


# ---------------------------------------------------------------- the shepherd finds him
@shot(17)
def s17(S):
    S.location('L3', window=win((0, 0.45, 0.62, 1.3), (1, 0.55, 0.62, 1.35)))
    b = S.person(C.SHEPHERD)
    a, z = S.at(0.15, 0.86), S.at(0.62, 0.90)
    stf = P.staff((0, 0, 0), crook=True, h=1.4)
    b.do(1, F(S, 0.7), A.walk(a, z, F(S, 0.7) / S.fps, cycle=0.9))
    b.do(F(S, 0.7), S.N, A.stand(z, 130, look=(-20, 0)))
    from mathutils import Matrix
    b.hold(1, S.N, stf, 'hand.R', Matrix.Translation((0, 0.08, -0.7)))
    r = random.Random(17)
    for i in range(7):
        sp = P.sheep((0, 0, 0), seed=i)
        u0 = 0.18 + r.uniform(0, 0.12)
        v0 = 0.88 + r.uniform(-0.03, 0.04)
        p0, p1 = S.at(u0, v0), S.at(u0 + 0.45, v0 + r.uniform(-0.02, 0.02))
        sp.rotation_euler = (0, 0, math.radians(90))
        for f, p in ((1, p0), (S.N, p1)):
            sp.location = p
            sp.keyframe_insert('location', frame=f)


@shot(18)
def s18(S):
    S.location('L3', window=win((0, 0.43, 0.66, 2.6), (1, 0.43, 0.66, 2.8)), blur=1.0)
    b = S.person(C.SHEPHERD)
    p = S.at(0.43, 0.84)
    b.do(1, S.N, A.stand(p, 180, right='face', lean=10, look=(0, 8)))


@shot(19)
def s19(S):
    S.location('L4', window=win((0, 0.52, 0.66, 1.5), (1, 0.52, 0.70, 1.7)))
    w = S.person(C.WALI)
    feet = S.at(0.66, 0.86)
    w.do(1, S.N, A.lie(feet, 70, k=w.ch.k))
    b = S.person(C.SHEPHERD)
    bp = S.at(0.30, 0.86)
    b.do(1, S.N, A.stand(bp, 60, right='face', look=(10, 10)))


@shot(20)
def s20(S):
    S.location('L2', window=win((0, 0.5, 0.58, 1.3), (1, 0.5, 0.60, 1.5)))
    b = S.person(C.SHEPHERD)
    a, z = S.at(0.55, 0.66), S.at(0.48, 0.92)
    b.do(1, S.N, A.run(a, z, S.seconds, left='up', right='up'))
    chatter(S, b, 0.0, 1.0, seed=20, strength=1.0)
    for i, (u, v, h) in enumerate(((0.30, 0.76, 60), (0.70, 0.78, -70), (0.36, 0.70, 30))):
        m = S.person(C.villager(40 + i, female=(i == 2)))
        p = S.at(u, v)
        m.do(1, F(S, 0.3), A.stand(p, h - 90 if i != 1 else h + 90))
        m.do(F(S, 0.4), S.N, A.stand(p, h))


@shot(21)
def s21(S):
    S.location('L2', window=win((0, 0.5, 0.62, 2.0), (1, 0.5, 0.62, 2.1)))
    ps = [(0.40, 0.78), (0.48, 0.80), (0.57, 0.79), (0.64, 0.77)]
    for i, (u, v) in enumerate(ps):
        m = S.person(C.villager(50 + i))
        p = S.at(u, v)
        if i == 1:
            m.do(1, S.N, A.stand(p, 0, left='shrug', right='shrug'))
        elif i == 2:
            m.do(1, F(S, 0.3), A.stand(p, -20))
            m.do(F(S, 0.4), S.N, A.gesture(A.stand(p, 150, right='point'),
                                           lambda q, t: q.add('forearm.R', x=30 * math.sin(t * 8))))
        else:
            m.do(1, S.N, A.stand(p, 10 * (i - 1), look=(25 * (1 if i == 0 else -1), 0)))


@shot(22)
def s22(S):
    S.location('L2', window=win((0, 0.42, 0.62, 2.0), (1, 0.42, 0.62, 2.1)))
    m1 = S.person(C.villager(60))
    m2 = S.person(C.villager(61))
    p1, p2 = S.at(0.36, 0.78), S.at(0.43, 0.79)
    m1.do(1, S.N, A.gesture(A.stand(p1, 60, left='ghost', right='ghost'),
                            lambda q, t: q.add('spine', x=4 * math.sin(t * 12))))
    m2.do(1, S.N, A.gesture(A.stand(p2, -60), lambda q, t: q.add('spine', x=-8 + 6 * math.sin(t * 14))))
    chatter(S, m1, 0, 1, seed=22, strength=1.0)
    chatter(S, m2, 0, 1, seed=23, strength=1.0)
    b = S.person(C.SHEPHERD)
    b.do(1, S.N, A.stand(S.at(0.56, 0.84), -30, look=(0, 10)))


# ---------------------------------------------------------------- the imam
@shot(23)
def s23(S):
    S.location('L2', window=win((0, 0.5, 0.58, 1.4), (1, 0.52, 0.58, 1.5)))
    im = S.person(C.IMAM)
    a, z = S.at(0.47, 0.92), S.at(0.55, 0.68)
    im.do(1, S.N, A.walk(a, z, S.seconds, cycle=1.2, left='hold', right='swing'))


@shot(24)
def s24(S):
    S.location('L6', window=win((0, 0.80, 0.64, 2.2), (1, 0.80, 0.64, 2.35)))
    im = S.person(C.IMAM)
    me = S.person(C.villager(70))
    pi, pm = S.at(0.76, 0.86), S.at(0.86, 0.80)
    cl = P.cloth((pm[0] - 0.3, pm[1] - 0.2, 0.9))
    co = P.coins((pi[0] + 0.2, pi[1] - 0.2, 1.0))
    im.do(1, F(S, 0.25), A.stand(pi, 70, right='hold'))
    im.do(F(S, 0.3), F(S, 0.5), A.stand(pi, 70, right='give'))
    im.do(F(S, 0.6), S.N, A.stand(pi, 70, left='give', right='give'))
    me.do(1, F(S, 0.55), A.stand(pm, -100, left='give', right='down'))
    me.do(F(S, 0.6), S.N, A.stand(pm, -100))
    im.hold(1, F(S, 0.5), co, 'hand.R')
    me.hold(F(S, 0.5), S.N, co, 'hand.R')
    me.hold(1, F(S, 0.62), cl, 'hand.L')
    im.hold(F(S, 0.62), S.N, cl, 'hand.L')
    chatter(S, me, 0.1, 0.5, seed=24)


@shot(25)
def s25(S):
    S.location('L3', window=win((0, 0.45, 0.68, 1.9), (1, 0.45, 0.68, 2.0)))
    im = S.person(C.IMAM)
    t1, t2 = S.person(C.TRAVELER1), S.person(C.TRAVELER2)
    pi, p1, p2 = S.at(0.40, 0.82), S.at(0.50, 0.84), S.at(0.56, 0.82)
    im.do(1, S.N, A.gesture(A.stand(pi, 70, right='give'),
                            lambda q, t: q.add('forearm.R', x=12 * math.sin(t * 4))))
    chatter(S, im, 0.05, 0.6, seed=25)
    bags = []
    for t_, p, i in ((t1, p1, 0), (t2, p2, 1)):
        bag = P.sack((0, 0, 0), (0.50, 0.42, 0.30), 0.14, f'bag{i}')
        t_.do(1, F(S, 0.55), A.stand(p, -75, left='hold', look=(0, 0)))
        t_.do(F(S, 0.55), F(S, 0.7), A.gesture(A.stand(p, -75), lambda q, tt: q.add('head', x=15 * math.sin(tt * 9))))
        t_.do(F(S, 0.72), F(S, 0.85), A.bend(p, -75, depth=0.6))
        t_.do(F(S, 0.88), S.N, A.stand(p, -75))
        t_.hold(1, F(S, 0.8), bag, 'hand.L')


# ---------------------------------------------------------------- the funeral
GRAVE = (0.56, 0.84)        # the pit in L7


def mourners(S, specs, pts, heading=0, left='hold', right=None):
    out = []
    for sp, (u, v) in zip(specs, pts):
        a = S.person(sp)
        p = S.at(u, v)
        a.do(1, S.N, A.stand(p, heading, left=left, right=right, look=(0, 12)))
        out.append(a)
    return out


@shot(26)
def s26(S):
    S.location('L7', window=win((0, 0.45, 0.62, 1.25), (1, 0.45, 0.62, 1.35)))
    specs = [C.IMAM, C.SHEPHERD, C.TRAVELER1, C.TRAVELER2, C.villager(80), C.villager(81)]
    pts = [(0.30 + 0.06 * i, 0.74) for i in range(6)]
    mourners(S, specs, pts, heading=10)
    P.shroud(S.at(0.56, 0.80, 0.0), 1.7)


@shot(27)
def s27(S):
    S.location('L7', window=win((0, 0.42, 0.78, 2.0), (1, 0.42, 0.80, 2.1)))
    t1, t2 = S.person(C.TRAVELER1), S.person(C.TRAVELER2)
    p1, p2 = S.at(0.46, 0.80), S.at(0.66, 0.80)
    t1.do(1, S.N, A.bend(p1, -70, depth=0.5, left='rope', right='rope'))
    t2.do(1, S.N, A.bend(p2, 70, depth=0.5, left='rope', right='rope'))
    sh = P.shroud((0, 0, 0), 1.7)
    g = S.at(*GRAVE)
    for f, z in ((1, 0.75), (S.N, 0.05)):
        sh.location = (g[0], g[1], z)
        sh.keyframe_insert('location', frame=f)
    im = S.person(C.IMAM)
    im.do(1, S.N, A.stand(S.at(0.56, 0.74), 0, left='hold', look=(0, 18)))


@shot(28)
def s28(S):
    S.location('L7', window=win((0, 0.50, 0.70, 1.9), (1, 0.50, 0.70, 2.0)))
    im = S.person(C.IMAM)
    pi = S.at(0.55, 0.82)
    sv = P.shovel((0, 0, 0))
    im.do(1, S.N, A.gesture(A.bend(pi, -80, depth=0.45, left='reach', right='reach'),
                            A.cycle_arm('R', 'reach', 'hold', 2.2)))
    im.hold(1, S.N, sv, 'hand.R')
    b = S.person(C.SHEPHERD)
    b.do(1, S.N, A.stand(S.at(0.64, 0.80), -40, look=(0, 20)))
    P.mound(S.at(*GRAVE), 2.3, 80)


@shot(29)
def s29(S):
    S.location('L7', window=win((0, 0.55, 0.55, 1.3), (1, 0.55, 0.56, 1.45)))
    d = S.person(C.DERVISH)
    a, z = S.at(0.75, 0.62), S.at(0.62, 0.72)
    stf = P.staff((0, 0, 0), h=1.6)
    d.do(1, S.N, A.walk(a, z, S.seconds, cycle=1.6, old=True, right='hold'))
    from mathutils import Matrix
    d.hold(1, S.N, stf, 'hand.R', Matrix.Translation((0, 0.05, -0.9)))
    P.mound(S.at(*GRAVE), 2.3, 80)


@shot(30)
def s30(S):
    S.location('L7', window=win((0, 0.55, 0.46, 3.6), (1, 0.55, 0.46, 3.9)), blur=3.0)
    d = S.person(C.DERVISH)
    p = S.at(0.55, 0.74)
    d.do(1, S.N, A.stand(p, 0, old=True, right='hold', look=(0, -18)))


@shot(31)
def s31(S):   # memory: Wali and the dervish share bread and tea at the hut
    S.location('L8', grade='memory', window=win((0, 0.40, 0.74, 1.9), (1, 0.40, 0.74, 2.0)))
    g = S.at(0.40, 0.86)
    P.mat((g[0], g[1], 0.01), (1.8, 1.2))
    w, d = S.person(C.WALI), S.person(C.DERVISH)
    pw, pd = S.at(0.34, 0.86), S.at(0.47, 0.86)
    w.do(1, S.N, A.sit_floor(pw, 50, k=w.ch.k, left='lap', right='hold', old=True))
    d.do(1, S.N, A.sit_floor(pd, -50, k=d.ch.k, left='lap', right='hold', old=True))
    P.teapot((g[0], g[1] - 0.15, 0.02))
    P.bread((g[0] + 0.15, g[1] - 0.05, 0.03))
    chatter(S, w, 0.1, 0.45, seed=31, strength=0.5)
    chatter(S, d, 0.5, 0.9, seed=32, strength=0.5)


@shot(32)
def s32(S):
    S.location('L7', window=win((0, 0.55, 0.62, 2.1), (1, 0.55, 0.62, 2.25)))
    d, im = S.person(C.DERVISH), S.person(C.IMAM)
    pd, pi = S.at(0.62, 0.78), S.at(0.50, 0.79)
    nb = P.notebook((0, 0, 0))
    d.do(1, F(S, 0.2), A.stand(pd, -80, old=True, left='hold', right='hold'))
    d.do(F(S, 0.25), F(S, 0.65), A.stand(pd, -80, old=True, left='give', right='give'))
    d.do(F(S, 0.7), S.N, A.stand(pd, -80, old=True))
    im.do(1, F(S, 0.35), A.stand(pi, 80))
    im.do(F(S, 0.4), F(S, 0.62), A.stand(pi, 80, left='give', right='give'))
    im.do(F(S, 0.66), S.N, A.stand(pi, 80, left='hold', right='hold', look=(0, 15)))
    d.hold(1, F(S, 0.6), nb, 'hand.R')
    im.hold(F(S, 0.6), S.N, nb, 'hand.R')
    P.mound(S.at(*GRAVE), 2.3, 80)


@shot(33)
def s33(S):
    S.location('L7', window=win((0, 0.50, 0.52, 3.6), (1, 0.50, 0.53, 3.9)), blur=3.0)
    im = S.person(C.IMAM)
    p = S.at(0.50, 0.80)
    nb = P.notebook((0, 0, 0), open_=True)
    from mathutils import Matrix, Euler
    im.do(1, S.N, A.stand(p, 0, left='hold', right='hold', look=(0, 22)))
    im.hold(1, S.N, nb, 'hand.R', Matrix.Translation((-0.1, 0.1, 0.05)) @ Euler((1.3, 0, 0)).to_matrix().to_4x4())


# ---------------------------------------------------------------- the diary: secret deeds
@shot(34)
def s34(S):   # night memory: flour, rice and sugar at the widow's door
    S.location('L9', grade='memory', window=win((0, 0.30, 0.70, 1.9), (1, 0.30, 0.71, 2.0)))
    w = S.person(C.WALI)
    door = S.at(0.29, 0.86)
    start = S.at(0.45, 0.92)
    sacks = [P.sack((0, 0, 0), c, 0.16, f'food{i}') for i, c in
             enumerate(((0.92, 0.90, 0.85), (0.85, 0.80, 0.68), (0.95, 0.95, 0.95)))]
    w.do(1, F(S, 0.4), A.walk(start, door, F(S, 0.4) / S.fps, cycle=1.3, old=True, left='hold', right='hold'))
    w.do(F(S, 0.45), F(S, 0.7), A.bend(door, 160, depth=0.8, old=True))
    w.do(F(S, 0.75), S.N, A.stand(door, 160, old=True, look=(-30, 0)))
    for i, s in enumerate(sacks):
        from mathutils import Matrix
        w.hold(1, F(S, 0.62), s, 'hand.R' if i % 2 else 'hand.L', Matrix.Translation((0.05 * i, 0.1, -0.05)))


@shot(35)
def s35(S):
    S.location('L9', grade='memory', window=win((0, 0.83, 0.68, 2.2), (1, 0.83, 0.69, 2.35)))
    w = S.person(C.WALI)
    door = S.at(0.82, 0.86)
    lt = P.letter((0, 0, 0))
    co = P.coins((0, 0, 0))
    w.do(1, S.N, A.kneel(door, 160, k=w.ch.k, sit_back=True, left='reach', right='reach', lean=25, old=True))
    w.hold(1, F(S, 0.7), lt, 'hand.R')
    w.hold(1, F(S, 0.7), co, 'hand.L')


@shot(36)
def s36(S):
    S.location('L9', grade='memory', window=win((0, 0.18, 0.50, 1.8), (1, 0.18, 0.50, 1.9)))
    base = S.at(0.20, 0.86)
    ld = P.ladder((base[0], base[1] + 0.3, 0), 3.0)
    ld.rotation_euler = (math.radians(-12), 0, 0)
    w = S.person(C.WALI)
    p = (base[0], base[1] + 0.05, 1.6)
    hm = P.hammer((0, 0, 0))
    w.do(1, S.N, A.gesture(A.stand(p, 180, left='up'), A.cycle_arm('R', 'up', 'hold_high', 0.7)))
    w.hold(1, S.N, hm, 'hand.R')


@shot(37)
def s37(S):   # memory, morning: the widow and her children see the mended roof
    S.location('L2', grade='memory', window=win((0, 0.30, 0.66, 2.0), (1, 0.30, 0.64, 2.1)))
    wd = S.person(C.WIDOW)
    g, b = S.person(C.WIDOW_GIRL), S.person(C.WIDOW_BOY)
    hm = P.hammer((0, 0, 0))
    wd.do(1, S.N, A.stand(S.at(0.30, 0.82), 20, right='hold', left='face', look=(0, -25)))
    wd.hold(1, S.N, hm, 'hand.R')
    g.do(1, S.N, A.stand(S.at(0.25, 0.84), 10, left='up', look=(0, -30)))
    b.do(1, S.N, A.stand(S.at(0.36, 0.84), -10, right='point', look=(0, -30)))


@shot(38)
def s38(S):
    S.location('L9', grade='memory', window=win((0, 0.86, 0.60, 2.4), (1, 0.86, 0.60, 2.5)))
    w = S.person(C.WALI)
    p = S.at(0.84, 0.86)
    pu = P.purse((0, 0, 0))
    w.do(1, F(S, 0.3), A.stand(p, 160, old=True, right='hold'))
    w.do(F(S, 0.35), F(S, 0.7), A.stand(p, 160, old=True, right='give'))
    w.do(F(S, 0.75), S.N, A.stand(p, 160, old=True))
    w.hold(1, F(S, 0.68), pu, 'hand.R')


@shot(39)
def s39(S):
    S.location('L2', grade='memory', window=win((0, 0.24, 0.66, 1.9), (1, 0.25, 0.66, 2.0)))
    la = S.person(C.LATIFA)
    p = S.at(0.20, 0.82)
    la.do(1, F(S, 0.35), A.stand(p, 60, left='face', right='face'))
    la.do(F(S, 0.45), S.N, A.stand(p, 30, left='pray_high', right='pray_high', look=(0, -25)))
    cw = P.cow(S.at(0.32, 0.80))
    cw.rotation_euler = (0, 0, math.radians(-70))


@shot(40)
def s40(S):
    S.location('L7', window=win((0, 0.52, 0.62, 2.1), (1, 0.52, 0.66, 2.3)))
    im, t1 = S.person(C.IMAM), S.person(C.TRAVELER1)
    pi, pt = S.at(0.50, 0.80), S.at(0.58, 0.80)
    nb = P.notebook((0, 0, 0), open_=True)
    im.do(1, F(S, 0.4), A.stand(pi, 20, left='hold', right='hold', look=(0, 20)))
    im.do(F(S, 0.5), S.N, A.kneel(pi, 20, k=im.ch.k, left='hold', right='hold', lean=10))
    im.hold(1, S.N, nb, 'hand.R')
    t1.do(1, F(S, 0.45), A.stand(pt, -60))
    t1.do(F(S, 0.5), S.N, A.bend(pt, -70, depth=0.4, left='give', right='give'))
    P.mound(S.at(*GRAVE), 2.3, 80)


@shot(41)
def s41(S):   # memory: Murod throws a stone, Wali is hit
    S.location('L2', grade='memory', window=win((0, 0.50, 0.62, 1.8), (1, 0.50, 0.62, 1.9)))
    mu, w = S.person(C.MUROD), S.person(C.WALI)
    pm, pw = S.at(0.40, 0.80), S.at(0.60, 0.76)
    st = P.stone((0, 0, 0), 0.04)
    mu.do(1, F(S, 0.25), A.stand(pm, 60, right='up'))
    mu.do(F(S, 0.3), S.N, A.stand(pm, 60, right='point'))
    w.ch.add_sack('L')
    w.do(1, F(S, 0.45), A.stand(pw, -40, old=True, left='sack'))
    w.do(F(S, 0.5), S.N, A.stand(pw, -40, old=True, left='sack', right='face', look=(0, 10)))
    mu.hold(1, F(S, 0.32), st, 'hand.R')
    a = S.at(0.60, 0.76, 1.55)
    for f, loc in ((F(S, 0.33), None), (F(S, 0.46), a), (S.N, (a[0], a[1] - 0.4, 0.05))):
        if loc is None:
            continue
        st.location = loc
        st.keyframe_insert('location', frame=f)


@shot(42)
def s42(S):   # night memory in the poor room: thankful prayer with a bandaged head
    S.location('L4', grade='night', window=win((0, 0.55, 0.70, 2.4), (1, 0.55, 0.68, 2.6)), blur=1.0)
    w = S.person(C.WALI)
    p = S.at(0.55, 0.82)
    w.do(1, S.N, A.kneel(p, 0, k=w.ch.k, sit_back=True, left='pray_high', old=True, lean=-4))
    w.do(1, S.N, A.gesture(A.kneel(p, 0, k=w.ch.k, sit_back=True, left='pray_high', old=True, lean=-4),
                           lambda q, t: setattr(q, 'lids', 0.85)))
    chatter(S, w, 0.1, 0.9, seed=42, strength=0.3)
    import props as PP
    band = PP.box('bandage', (0.06, 0.02, 0.03), (0.97, 0.96, 0.92))
    from mathutils import Matrix
    w.hold(1, S.N, band, 'head', Matrix.Translation((0.06, 0.20, -0.12)))


@shot(43)
def s43(S):
    S.location('L7', window=win((0, 0.55, 0.50, 2.6), (1, 0.55, 0.48, 2.8)), blur=2.0)
    d = S.person(C.DERVISH)
    d.do(1, S.N, A.stand(S.at(0.55, 0.76), 0, old=True, right='hold', look=(0, -30)))


@shot(44)
def s44(S):   # memory, dawn: bread on the dervish's doorstep
    S.location('L8', grade='memory', window=win((0, 0.36, 0.70, 1.7), (1, 0.40, 0.70, 1.8)))
    w = S.person(C.WALI)
    door, away = S.at(0.33, 0.86), S.at(0.62, 0.84)
    br = P.bread((0, 0, 0))
    w.do(1, F(S, 0.2), A.stand(door, 170, old=True, right='hold'))
    w.do(F(S, 0.25), F(S, 0.45), A.bend(door, 170, depth=0.8, old=True))
    w.do(F(S, 0.5), S.N, A.walk(door, away, (S.N - F(S, 0.5)) / S.fps, cycle=1.3, old=True))
    w.hold(1, F(S, 0.42), br, 'hand.R')


@shot(45)
def s45(S):
    S.location('L7', window=win((0, 0.6, 0.55, 1.3), (1, 0.62, 0.52, 1.45)))
    d = S.person(C.DERVISH)
    a, z = S.at(0.60, 0.76), S.at(0.80, 0.60)
    stf = P.staff((0, 0, 0), h=1.6)
    d.do(1, S.N, A.walk(a, z, S.seconds, cycle=1.6, old=True, right='hold'))
    from mathutils import Matrix
    d.hold(1, S.N, stf, 'hand.R', Matrix.Translation((0, 0.05, -0.9)))
    mourners(S, [C.IMAM, C.TRAVELER1, C.SHEPHERD], [(0.30, 0.84), (0.37, 0.86), (0.44, 0.88)], heading=150,
             left='down')
    P.mound(S.at(*GRAVE), 2.3, 80)


@shot(46)
def s46(S):
    S.location('L7', window=win((0, 0.30, 0.66, 2.0), (1, 0.30, 0.66, 2.1)))
    wd, la, yu = S.person(C.WIDOW), S.person(C.LATIFA), S.person(C.YUSUF_ADULT)
    wd.do(1, S.N, A.stand(S.at(0.26, 0.84), 20, right='face', left='down'))
    la.do(1, S.N, A.stand(S.at(0.32, 0.84), 0, left='face', right='face', look=(0, 15)))
    yu.do(1, S.N, A.stand(S.at(0.38, 0.83), -15, left='hold', look=(0, 10)))
    nb = P.notebook((0, 0, 0))
    yu.hold(1, S.N, nb, 'hand.L')


@shot(47)
def s47(S):
    S.location('L7', window=win((0, 0.45, 0.60, 1.25), (1, 0.45, 0.62, 1.4)))
    r = random.Random(47)
    for i in range(14):
        sp = C.villager(90 + i, female=(i % 3 == 0))
        a = S.person(sp)
        ang = r.uniform(0.2, 2.9)
        u = 0.56 + 0.24 * math.cos(ang) * r.uniform(0.8, 1.1)
        v = 0.78 - 0.07 * math.sin(ang) * r.uniform(0.8, 1.1)
        p = S.at(u, v)
        a.do(1, S.N, A.stand(p, S.heading_to(p, S.at(*GRAVE)), left='face' if i % 3 == 0 else 'down',
                             look=(0, 18)))
    mu = S.person(C.MUROD)
    mu.do(1, S.N, A.gesture(A.kneel(S.at(0.56, 0.93), 180, k=mu.ch.k, sit_back=True, left='face', right='face'),
                            lambda q, t: q.add('spine', x=4 * math.sin(t * 7))))
    P.mound(S.at(*GRAVE), 2.3, 80)


@shot(48)
def s48(S):   # the last page: a dried rose petal
    S.location('L7', window=win((0, 0.50, 0.66, 4.2), (1, 0.50, 0.66, 4.6)), blur=4.0)
    im = S.person(C.IMAM)
    p = S.at(0.50, 0.80)
    im.do(1, S.N, A.stand(p, 0, left='hold', right='hold', look=(0, 25)))
    nb = P.notebook((0, 0, 0), open_=True)
    rs = P.rose((0, 0, 0), dried=True)
    from mathutils import Matrix, Euler
    m = Matrix.Translation((-0.1, 0.1, 0.05)) @ Euler((1.3, 0, 0)).to_matrix().to_4x4()
    im.hold(1, S.N, nb, 'hand.R', m)
    im.hold(1, S.N, rs, 'hand.R', m @ Matrix.Translation((0.05, 0, 0.02)) @ Euler((1.57, 0, 0.5)).to_matrix().to_4x4())


@shot(49)
def s49(S):   # memory: the little boy asks Wali a question by the bench
    S.location('L3', grade='memory', window=win((0, 0.60, 0.66, 1.9), (1, 0.60, 0.66, 2.0)))
    w, b = S.person(C.WALI), S.person(C.ROSE_BOY)
    pw = S.at(0.63, 0.80)
    w.do(1, S.N, A.sit_chair(pw, -10, seat=0.45, k=w.ch.k, left='knees', lean=8))
    pb = S.at(0.56, 0.84)
    b.do(1, S.N, A.stand(pb, 60, left='down', right='down', look=(0, -15)))
    chatter(S, b, 0.1, 0.5, seed=49, strength=0.6)


@shot(50)
def s50(S):
    S.location('L3', grade='memory', window=win((0, 0.62, 0.56, 4.0), (1, 0.62, 0.56, 4.3)), blur=3.0)
    w = S.person(C.WALI)
    w.do(1, S.N, A.gesture(A.sit_chair(S.at(0.63, 0.80), -10, seat=0.45, k=w.ch.k, left='knees', lean=8),
                           lambda q, t: setattr(q, 'lids', 0.45)))


@shot(51)
def s51(S):   # night: a rose on the threshold, the boy runs away happily
    S.location('L3', grade='night', window=win((0, 0.44, 0.70, 1.9), (1, 0.44, 0.72, 2.1)))
    rs = P.rose(S.at(0.43, 0.81, 0.02))
    rs.rotation_euler = (math.radians(90), 0, math.radians(30))
    b = S.person(C.ROSE_BOY)
    a, z = S.at(0.47, 0.84), S.at(0.22, 0.80)
    b.do(1, S.N, A.run(a, z, S.seconds, left='up', right='swing'))


@shot(52)
def s52(S):
    S.location('L3', grade='night', window=win((0, 0.43, 0.66, 2.6), (1, 0.43, 0.64, 2.9)), blur=1.0)
    w = S.person(C.WALI)
    p = S.at(0.43, 0.80)
    rs = P.rose((p[0], p[1] - 0.25, 0.02))
    rs.rotation_euler = (math.radians(90), 0, 0)
    w.do(1, F(S, 0.3), A.kneel(p, 0, k=w.ch.k, sit_back=True, left='reach', right='reach', lean=20, old=True))
    w.do(F(S, 0.4), S.N, A.gesture(A.kneel(p, 0, k=w.ch.k, sit_back=True, left='face', right='face', old=True),
                                   lambda q, t: setattr(q, 'lids', 1.0)))
    w.hold(F(S, 0.28), S.N, rs, 'hand.R')


@shot(53)
def s53(S):   # morning: his still hand on the rug, holding a dried rose
    S.location('L4', window=win((0, 0.56, 0.80, 3.6), (1, 0.56, 0.80, 3.9)), blur=2.0)
    w = S.person(C.WALI)
    w.do(1, S.N, A.lie(S.at(0.66, 0.86), 70, k=w.ch.k))
    rs = P.rose((0, 0, 0), dried=True)
    w.hold(1, S.N, rs, 'hand.L')


# ---------------------------------------------------------------- the narrator closes the book
@shot(54)
def s54(S):
    S.location('L1', window=win((0, 0.585, 0.66, 2.4), (1, 0.585, 0.64, 2.6)), blur=1.5)
    n, p = narrator_seated(S, left='hold', right='hold')
    nb = P.notebook((0, 0, 0))
    n.do(F(S, 0.5), S.N, A.sit_chair(p, NARR_HEAD, seat=0.52, k=n.ch.k, left='knees', right='hold'))
    from mathutils import Matrix, Euler
    n.hold(1, S.N, nb, 'hand.R', Matrix.Translation((0.05, 0.05, 0.0)) @ Euler((1.4, 0, 0)).to_matrix().to_4x4())


@shot(55)
def s55(S):
    S.location('L1', window=win((0, 0.585, 0.60, 4.0), (1, 0.585, 0.60, 4.4)), blur=3.0)
    narrator_seated(S, left='knees', right='finger', lean=8)


@shot(56)
def s56(S):   # an old friend knocks; the two embrace
    S.location('L2', window=win((0, 0.16, 0.74, 1.9), (1, 0.18, 0.74, 2.0)))
    a, b = S.person(C.villager(120)), S.person(C.villager(121))
    door = S.at(0.15, 0.86)
    pa = S.at(0.24, 0.88)
    b.do(1, F(S, 0.35), A.stand(door, 180))
    b.do(F(S, 0.4), S.N, A.stand(door, 60, left='give', right='give'))
    a.do(1, F(S, 0.3), A.gesture(A.stand(pa, -70, right='point'), A.cycle_arm('R', 'point', 'give', 0.5)))
    a.do(F(S, 0.4), F(S, 0.7), A.walk(pa, (door[0] + 0.45, door[1], 0), (F(S, 0.7) - F(S, 0.4)) / S.fps, cycle=1.0))
    a.do(F(S, 0.72), S.N, A.stand((door[0] + 0.45, door[1], 0), -90, left='give', right='give'))


@shot(57)
def s57(S):
    S.location('L1', window=win((0, 0.585, 0.60, 4.0), (1, 0.585, 0.60, 4.3)), blur=3.0)
    narrator_seated(S, left='knees', right='finger', lean=6)


@shot(58)
def s58(S):
    S.location('L1', window=win((0, 0.585, 0.64, 3.0), (1, 0.585, 0.64, 3.2)), blur=2.0)
    n, p = narrator_seated(S, left='pray', right='pray', talk=True)
    n.do(1, S.N, A.gesture(A.sit_chair(p, NARR_HEAD, seat=0.52, k=n.ch.k, left='pray', right='pray'),
                           lambda q, t: (setattr(q, 'lids', 0.7), q.add('head', x=10))))


@shot(59)
def s59(S):
    S.location('L1', window=win((0, 0.585, 0.66, 2.4), (1, 0.585, 0.66, 2.6)), blur=1.5)
    n, p = narrator_seated(S, left='knees', right='chest', lean=4)
    n.do(F(S, 0.6), S.N, A.gesture(A.sit_chair(p, NARR_HEAD, seat=0.52, k=n.ch.k, left='knees', right='chest', lean=14),
                                   lambda q, t: q.add('head', x=16)))


@shot(60)
def s60(S):   # the desk: lamp, dried rose by the closed book, empty chair
    S.location('L1', window=win((0, 0.62, 0.48, 1.6), (1, 0.66, 0.46, 2.0)), blur=0.5)
    d = S.at(0.70, 0.80)
    P.rose((d[0], d[1], 0.80), dried=True).rotation_euler = (math.radians(90), 0, math.radians(20))
