"""The 60 shots of the film. Each function gets a shotkit.Shot (S) and stages it:
location + camera window, people (from cast), their actions over the shot (times are
fractions 0..1 of the shot, so the shot fits whatever length the narration gives it), props.

Positions are given as points of the location picture: S.at(u, v) = the ground there.
Headings: 0 faces the camera, 180 faces away, 90 faces screen-right, -90 screen-left.
"""
import math
import random

from mathutils import Vector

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
    step = max(2, int(S.fps * 0.14))
    keys = [r.choice([0.05, 0.3, 0.6, 0.85, 0.45]) * strength for _ in range((f1 - f0) // step + 2)]
    for j in range(len(keys)):          # breathing pauses between phrases
        if r.random() < 0.12:
            keys[j] = 0.0
    env = []
    for i in range(f1 - f0):
        j, u = divmod(i, step)
        u = u / step
        u = u * u * (3 - 2 * u)
        env.append(keys[j] + (keys[j + 1] - keys[j]) * u)
    act.talk(f0, env)


def F(S, t):
    return S.frame(t)


def win(*keys):
    return [tuple(k) for k in keys]


# ---- helpers (round 2) ----
PIT = [(0.435, 0.794), (0.476, 0.757), (0.580, 0.757), (0.670, 0.787), (0.703, 0.840),
       (0.688, 0.899), (0.595, 0.902), (0.521, 0.889), (0.446, 0.847)]   # opening of the grave in L7o
PIT_C = (0.570, 0.828)
MOUND = (0.569, 0.841)          # the filled grave in L7f


def hands_mid(act):
    return (A._hand_tip(act.ch.arm, 'L') + A._hand_tip(act.ch.arm, 'R')) / 2


def keyed_path(ob, S, fn):
    """key ob's location every frame from fn(frame) -> Vector."""
    for f in range(1, S.N + 1):
        ob.location = fn(f)
        ob.keyframe_insert('location', frame=f)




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
    S.location('L1', window=win((0, 0.85, 0.56, 4.6), (1, 0.85, 0.555, 5.4)), blur=0.0)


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
    S.location('L2').watch(0.45, 0.90, 1.2, 2.3, 2.45)
    w1 = S.person(C.villager(5, female=True))
    w2 = S.person(C.villager(6, female=True))
    p1, p2 = S.at(0.42, 0.90), S.at(0.48, 0.905)
    w1.do(1, S.N, A.stand(p1, 50, left='down', right='face', look=(20, 0), lean=6))
    w2.do(1, S.N, A.stand(p2, -40, look=(-25, 0)))
    chatter(S, w1, 0.05, 0.6, seed=1, strength=0.5)
    chatter(S, w2, 0.6, 0.95, seed=2, strength=0.5)
    wa = S.person(C.WALI)
    wa.ch.add_sack('L')
    a, b = S.at(0.38, 0.70), S.at(0.56, 0.70)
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
    S.location('L2').watch(0.52, 0.80, 0.9, 1.9, 2.0)
    w = S.person(C.WALI)
    w.ch.add_sack('L')
    wp = S.at(0.60, 0.76)
    st = S.at(0.59, 0.73)                  # a few steps away, not across the whole lane
    w.do(1, F(S, 0.45), A.walk(st, wp, F(S, 0.45) / S.fps, cycle=1.25, old=True, left='sack'))
    w.do(F(S, 0.5), S.N, A.stand(wp, -55, old=True, left='sack'))
    mu = S.person(C.MUROD)
    mp = S.at(0.44, 0.86)
    mu.do(1, S.N, A.gesture(A.stand(mp, 50, right='point'), A.talk_gesture('R', 0.8, seed=11)))
    chatter(S, mu, 0.1, 0.9, seed=3, strength=1.0)
    for i, (k, kp) in enumerate(kids(S, 3, (0.47, 0.84, 0.05), 11)):
        k.do(1, S.N, A.gesture(A.stand(kp, 40, right='point' if i % 2 else 'face'),
                               A.body_beats('spine', -6, 0, seed=40 + i)))
        chatter(S, k, 0.0, 1.0, seed=10 + i, strength=0.9)


@shot(12)
def s12(S):
    S.location('L2').watch(0.54, 0.80, 1.0, 1.9, 2.05)
    w = S.person(C.WALI)
    wp = S.at(0.58, 0.77)
    st = P.stone((wp[0] - 0.15, wp[1] - 0.45, 0.04))
    w.do(1, F(S, 0.15), A.stand(wp, -20, old=True))
    w.do(F(S, 0.2), F(S, 0.45), A.bend(wp, -20, depth=1.0, old=True, right='reach'))
    w.do(F(S, 0.55), S.N, A.stand(wp, -20, old=False, right='up'))
    w.hold(F(S, 0.40), S.N, st, 'hand.R')
    for i, (k, kp) in enumerate(kids(S, 4, (0.49, 0.84, 0.05), 12)):
        away = S.at(0.30 + 0.12 * i if i % 2 else 0.42 - 0.08 * i, 0.74 - 0.01 * i)
        k.do(1, F(S, 0.45), A.stand(kp, 40))
        k.do(F(S, 0.5), S.N, A.run(kp, away, (S.N - F(S, 0.5)) / S.fps))


@shot(13)
def s13(S):
    S.location('L2', blur=2.0).framing(0.56, 0.76, 1.66, 0.42, 0.82)
    w = S.person(C.WALI)
    wp = S.at(0.56, 0.76)
    st = P.stone((wp[0], wp[1], 1.5))
    w.do(1, F(S, 0.1), A.stand(wp, -10, right='up'))
    w.do(F(S, 0.35), S.N, A.stand(wp, -10, old=True, right='down', look=(0, 12)))
    w.hold(1, S.N, st, 'hand.R')


@shot(14)
def s14(S):
    S.location('L6').watch(0.66, 0.78, 1.0, 2.1, 2.3)
    w = S.person(C.WALI)
    w.ch.add_sack('L')
    a, b = S.at(0.665, 0.68), S.at(0.69, 0.86)     # down the middle of the lane
    w.do(1, S.N, A.gesture(A.walk(a, b, S.seconds, cycle=1.3, old=True, left='sack'),
                           lambda p, t: p.add('head', x=14)))
    for i in range(3):
        wm = S.person(C.villager(20 + i, female=True))
        p0 = S.at(0.625 + 0.025 * i, 0.73 + 0.02 * i)
        p1 = S.at(0.63 + 0.02 * i, 0.67)
        wm.do(1, F(S, 0.25 + 0.05 * i), A.stand(p0, 30))
        wm.do(F(S, 0.3 + 0.05 * i), S.N, A.walk(p0, p1, (S.N - F(S, 0.3 + 0.05 * i)) / S.fps, cycle=0.9, keep='start'))


@shot(15)
def s15(S):
    S.location('L5', window=win((0, 0.5, 0.55, 1.05), (1, 0.5, 0.55, 1.15)))
    # rows of men at the front, kneeling, facing the mihrab (away from camera)
    for row, v in enumerate((0.745, 0.775)):
        for i in range(6):
            m = S.person(C.villager(30 + row * 6 + i))
            p = S.at(0.385 + 0.046 * i + 0.012 * row, v)
            m.do(1, S.N, A.kneel(p, 180, k=m.ch.k, sit_back=True, left='lap'))
    w = S.person(C.WALI)
    wp = S.at(0.50, 0.86)
    w.do(1, S.N, A.kneel(wp, 180, k=w.ch.k, sit_back=True, left='lap', old=True))


@shot(16)
def s16(S):
    S.location('L5', blur=3.0).framing(0.5, 0.80, 1.1, 0.6, 0.92)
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
        p0, p1 = Vector(S.at(u0, v0)), Vector(S.at(u0 + 0.30, v0 + r.uniform(-0.02, 0.02)))
        sp.rotation_euler = (0, 0, math.atan2(-(p1 - p0).x, (p1 - p0).y) + math.pi)
        P.animate_herd_animal(sp, lambda u, a=p0, b=p1: a.lerp(b, u), 1, S.N, S.fps, seed=i)


@shot(18)
def s18(S):
    S.location('L3', blur=1.0).watch(0.43, 0.84, 0.9, 2.6, 2.8)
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
    S.location('L2', window=win((0, 0.52, 0.66, 1.6), (1, 0.50, 0.70, 1.9)))
    b = S.person(C.SHEPHERD)
    a, z = S.at(0.55, 0.66), S.at(0.48, 0.92)
    b.do(1, S.N, A.run(a, z, S.seconds, left='up', right='up'))
    chatter(S, b, 0.0, 1.0, seed=20, strength=1.0)
    for i, (u, v, h) in enumerate(((0.42, 0.86, 60), (0.62, 0.85, -70), (0.45, 0.76, 30))):
        m = S.person(C.villager(40 + i, female=(i == 2)))
        p = S.at(u, v)
        m.do(1, F(S, 0.3), A.stand(p, h - 90 if i != 1 else h + 90))
        m.do(F(S, 0.4), S.N, A.stand(p, h))


@shot(21)
def s21(S):
    S.location('L2').watch(0.52, 0.87, 1.0, 2.0, 2.1)
    ps = [(0.42, 0.86), (0.49, 0.88), (0.56, 0.87), (0.62, 0.85)]
    for i, (u, v) in enumerate(ps):
        m = S.person(C.villager(50 + i))
        p = S.at(u, v)
        if i == 1:
            m.do(1, S.N, A.stand(p, 0, left='shrug', right='shrug'))
        elif i == 2:
            m.do(1, F(S, 0.3), A.stand(p, -20))
            m.do(F(S, 0.4), S.N, A.gesture(A.stand(p, 150, right='point'),
                                           A.talk_gesture('R', 1.0, seed=21)))
        else:
            m.do(1, S.N, A.stand(p, 10 * (i - 1), look=(25 * (1 if i == 0 else -1), 0)))


@shot(22)
def s22(S):
    S.location('L2').watch(0.50, 0.87, 1.0, 2.0, 2.1)
    m1 = S.person(C.villager(60))
    m2 = S.person(C.villager(61))
    p1, p2 = S.at(0.45, 0.87), S.at(0.51, 0.88)
    m1.do(1, S.N, A.gesture(A.stand(p1, 60, left='ghost', right='ghost'),
                            A.body_beats('spine', 4, 0, seed=22)))
    m2.do(1, S.N, A.gesture(A.stand(p2, -60), A.body_beats('spine', 6, -8, seed=23)))
    chatter(S, m1, 0, 1, seed=22, strength=1.0)
    chatter(S, m2, 0, 1, seed=23, strength=1.0)
    b = S.person(C.SHEPHERD)
    b.do(1, S.N, A.stand(S.at(0.60, 0.92), -30, look=(0, 10)))


# ---------------------------------------------------------------- the imam
@shot(23)
def s23(S):
    S.location('L2', window=win((0, 0.5, 0.58, 1.4), (1, 0.52, 0.58, 1.5)))
    im = S.person(C.IMAM)
    a, z = S.at(0.47, 0.92), S.at(0.55, 0.68)
    im.do(1, S.N, A.walk(a, z, S.seconds, cycle=1.2, left='hold', right='swing'))


@shot(24)
def s24(S):   # the bazaar: the imam pays and the cloth-seller hands him the folded shroud cloth
    S.location('L6', window=win((0, 0.675, 0.68, 2.3), (1, 0.675, 0.68, 2.45)))
    im = S.person(C.IMAM)
    me = S.person(C.villager(70))
    pi = Vector(S.at(0.635, 0.86))
    pm = pi + Vector((1.05, 0.25, 0))
    hi, hm = S.heading_to(pi, pm), S.heading_to(pm, pi)
    cl = P.cloth((0, 0, 0))
    co = P.coins((0, 0, 0))
    from mathutils import Matrix
    # 0-0.32 the imam pays; 0.40-0.62 the seller holds out the cloth with both hands
    im.do(1, F(S, 0.08), A.stand(pi, hi))
    im.do(F(S, 0.1), F(S, 0.3), A.stand(pi, hi, right='give'))
    im.do(F(S, 0.34), F(S, 0.44), A.stand(pi, hi))
    im.do(F(S, 0.46), F(S, 0.62), A.stand(pi, hi, left='give', right='give'))
    im.do(F(S, 0.66), S.N, A.stand(pi, hi, left='hold', right='hold', look=(0, 12)))
    me.do(1, F(S, 0.12), A.stand(pm, hm, left='hold', right='hold'))
    me.do(F(S, 0.14), F(S, 0.30), A.stand(pm, hm, left='hold', right='give'))
    me.do(F(S, 0.34), F(S, 0.40), A.stand(pm, hm, left='hold', right='hold'))
    me.do(F(S, 0.42), F(S, 0.60), A.stand(pm, hm, left='give', right='give'))
    me.do(F(S, 0.64), S.N, A.gesture(A.stand(pm, hm, right='chest'), A.talk_gesture('L', 0.5, seed=24)))
    im.hold(1, F(S, 0.27), co, 'hand.R')
    me.hold(F(S, 0.27), F(S, 0.36), co, 'hand.R')
    A.place(co, S.at(0.72, 0.84, 0.0), settle=0.01)            # into his purse: out of sight
    me.hold(1, F(S, 0.58), cl, 'hands', Matrix.Translation((0, -0.06, -0.02)))
    im.hold(F(S, 0.58), S.N, cl, 'hands', Matrix.Translation((0, -0.08, -0.02)))
    chatter(S, me, 0.62, 0.85, seed=24)
    chatter(S, im, 0.05, 0.2, seed=241, strength=0.5)


@shot(25)
def s25(S):
    S.location('L3', window=win((0, 0.45, 0.68, 1.9), (1, 0.45, 0.68, 2.0)))
    im = S.person(C.IMAM)
    t1, t2 = S.person(C.TRAVELER1), S.person(C.TRAVELER2)
    pi, p1, p2 = S.at(0.40, 0.82), S.at(0.50, 0.84), S.at(0.56, 0.82)
    im.do(1, S.N, A.gesture(A.stand(pi, 70, right='give'),
                            A.talk_gesture('R', 0.7, seed=25)))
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
GRAVE = PIT_C


def mourners(S, specs, pts, heading=0, left='hold', right=None, face=None):
    out = []
    for sp, (u, v) in zip(specs, pts):
        a = S.person(sp)
        p = S.at(u, v)
        h = S.heading_to(p, S.at(*face)) if face else heading
        a.do(1, S.N, A.stand(p, h, left=left, right=right, look=(0, 12)))
        out.append(a)
    return out


@shot(26)
def s26(S):   # the mourners stand by the open grave; the body in its shroud lies beside it
    S.location('L7o', window=win((0, 0.50, 0.64, 1.30), (1, 0.50, 0.64, 1.42)))
    specs = [C.IMAM, C.SHEPHERD, C.TRAVELER1, C.TRAVELER2, C.villager(80), C.villager(81)]
    pts = [(0.33 + 0.055 * i, 0.715) for i in range(6)]
    mourners(S, specs, pts, heading=10, left='pray', right='pray')
    b = Vector(S.at(0.565, 0.742))
    P.shroud2((b.x, b.y, 0.0), 1.75)


@shot(27)
def s27(S):   # two men lower the body into the grave on a rope passed under its middle
    S.location('L7o', window=win((0, 0.57, 0.79, 1.75), (1, 0.57, 0.80, 1.9)))
    S.hole(PIT)
    g = Vector(S.at(*PIT_C))
    pa, pb = Vector(S.at(0.635, 0.748)), Vector(S.at(0.485, 0.925))
    t1, t2 = S.person(C.TRAVELER1), S.person(C.TRAVELER2)
    T0, T1 = 0.10, 0.85
    dur = (T1 - T0) * S.seconds
    t1.do(1, S.N, A.lower_rope(pa, S.heading_to(pa, g), 0.25, 0.95, dur, T0 * S.seconds))
    t2.do(1, S.N, A.lower_rope(pb, S.heading_to(pb, g), 0.25, 0.95, dur, T0 * S.seconds))
    im = S.person(C.IMAM)
    pim = S.at(0.405, 0.775)
    im.do(1, S.N, A.stand(pim, S.heading_to(pim, g), left='pray', right='pray', look=(0, 18)))
    sh = P.shroud2((0, 0, 0), 1.75)
    z0, z1 = 0.35, -1.35

    def body_at(f):
        u = A._smoother((f / S.fps / S.seconds - T0) / (T1 - T0))
        return Vector((g.x, g.y, z0 + (z1 - z0) * u))
    keyed_path(sh, S, body_at)
    rope = P.rope_curve('rope', 4, 0.016, (0.55, 0.43, 0.28))

    def ropes():
        sc = S.sc
        for f in range(1, S.N + 1):
            sc.frame_set(f)
            c = body_at(f)
            ha, hb = hands_mid(t1), hands_mid(t2)
            near, far = (c.y - 0.26, c.y + 0.26)
            P.set_rope(rope, [hb, (c.x, near, c.z + 0.03), (c.x, far, c.z + 0.03), ha], f)
    S.after.append(ropes)


@shot(28)
def s28(S):   # filling the grave: soil from the pile, thrown into the grave, shovel by shovel
    S.location('L7o', window=win((0, 0.64, 0.77, 1.85), (1, 0.64, 0.77, 1.98)))
    S.hole(PIT)
    w = S.person(C.TRAVELER1)
    pw = Vector(S.at(0.718, 0.878))
    pile = Vector(S.at(0.80, 0.86))
    h_pile, h_pit = S.heading_to(pw, pile), S.heading_to(pw, S.at(*PIT_C))
    period = 3.1
    w.do(1, S.N, A.shovel_work(pw, h_pile, h_pit, period))
    from mathutils import Matrix, Euler
    sv = P.shovel((0, 0, 0))
    w.hold(1, S.N, sv, 'hand.R', Matrix.Translation((0, 0.08 + 0.62, 0)) @ Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4())
    im = S.person(C.IMAM)
    pim = S.at(0.43, 0.745)
    im.do(1, S.N, A.stand(pim, S.heading_to(pim, S.at(*PIT_C)), left='pray', right='pray', look=(0, 15)))
    sp = S.person(C.SHEPHERD)
    psp = S.at(0.50, 0.73)
    sp.do(1, S.N, A.stand(psp, S.heading_to(psp, S.at(*PIT_C)), look=(0, 20)))
    r = random.Random(28)
    n = int(S.seconds / period) + 1
    clumps = [P.clump((0, 0, -5), 0.07, f'clump{i}') for i in range(n)]

    def soil():
        sc = S.sc
        for i, cl in enumerate(clumps):
            c0 = i * period + A.SHOVEL_LOAD[0] * period
            c1 = i * period + A.SHOVEL_LOAD[1] * period
            land = Vector(S.at(r.uniform(0.52, 0.64), r.uniform(0.80, 0.86)))
            start = None
            for f in range(1, S.N + 1):
                t = f / S.fps
                if t < c0:
                    cl.location = (0, 0, -5)
                elif t <= c1:
                    sc.frame_set(f)
                    cl.location = sv.matrix_world @ Vector((0, 0.03, -0.12))
                    start = Vector(cl.location)
                else:
                    if start is None:
                        cl.location = (0, 0, -5)
                    else:
                        u = min(1.0, (t - c1) / 0.5)
                        q = start.lerp(Vector((land.x, land.y, -0.6)), u)
                        q.z += 0.45 * math.sin(math.pi * min(1.0, u * 1.15))
                        cl.location = q
                cl.keyframe_insert('location', frame=f)
    S.after.append(soil)


@shot(29)
def s29(S):   # the old dervish comes to the new grave; the imam and the others are standing by it
    S.location('L7f', window=win((0, 0.58, 0.60, 1.35), (1, 0.58, 0.62, 1.5)))
    m = S.at(*MOUND)
    mourners(S, [C.IMAM, C.TRAVELER1, C.TRAVELER2, C.SHEPHERD],
             [(0.40, 0.82), (0.47, 0.745), (0.55, 0.735), (0.63, 0.745)], left='pray', right='pray', face=MOUND)
    d = S.person(C.DERVISH)
    a, z = S.at(0.84, 0.64), S.at(0.71, 0.775)
    stf = P.staff((0, 0, 0), h=1.6)
    d.do(1, F(S, 0.85), A.walk(a, z, F(S, 0.85) / S.fps, cycle=1.6, old=True, right='hold'))
    d.do(F(S, 0.85), S.N, A.stand(z, S.heading_to(z, m), old=True, right='hold', look=(0, 15)))
    from mathutils import Matrix
    d.hold(1, S.N, stf, 'hand.R', Matrix.Translation((0, 0.05, -0.9)))


@shot(30)
def s30(S):
    S.location('L7f', blur=3.0).framing(0.55, 0.74, 1.62, 0.40, 0.82)
    d = S.person(C.DERVISH)
    p = S.at(0.55, 0.74)
    d.do(1, S.N, A.stand(p, 0, old=True, right='hold', look=(0, -18)))


@shot(31)
def s31(S):   # memory: Wali and the dervish share bread and tea at the hut
    S.location('L8n', grade='memory', window=win((0, 0.40, 0.74, 1.9), (1, 0.40, 0.74, 2.0)))
    g = S.at(0.40, 0.86)
    P.mat((g[0], g[1], 0.01), (1.8, 1.2))
    w, d = S.person(C.WALI), S.person(C.DERVISH)
    pw, pd = S.at(0.34, 0.86), S.at(0.47, 0.86)
    w.do(1, S.N, A.sit_floor(pw, 50, k=w.ch.k, left='lap', right='hold', old=True))
    d.do(1, S.N, A.sit_floor(pd, -50, k=d.ch.k, left='lap', right='hold', old=True))
    P.teapot((g[0], g[1] - 0.15, 0.02))
    br = P.bread((0, 0, 0))
    br.scale = (0.75, 0.75, 0.75); P._bake(br)
    br.location = (g[0] + 0.15, g[1] - 0.05, 0.03)
    chatter(S, w, 0.1, 0.45, seed=31, strength=0.5)
    chatter(S, d, 0.5, 0.9, seed=32, strength=0.5)


def diary_in_hands(tilt):
    """offset of the diary held between both hands, its pages turned (tilt, degrees) up
    towards the reader (+) or towards the camera (-)."""
    from mathutils import Matrix, Euler
    return Euler((math.radians(-tilt), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, -0.07, 0.0))


@shot(32)
def s32(S):   # the dervish puts the diary into the imam's hands
    S.location('L7f', window=win((0, 0.56, 0.64, 2.0), (1, 0.56, 0.64, 2.15)))
    pi = Vector(S.at(0.50, 0.77))
    pd = pi + Vector((1.12, 0.10, 0))
    im, d = S.person(C.IMAM), S.person(C.DERVISH)
    hi, hd = S.heading_to(pi, pd), S.heading_to(pd, pi)
    from mathutils import Matrix
    bk, cov, lv = P.book((0, 0, 0), leaves=2)
    d.do(1, F(S, 0.22), A.stand(pd, hd, old=True, left='hold', right='hold'))
    d.do(F(S, 0.26), F(S, 0.55), A.stand(pd, hd, old=True, left='give', right='give'))
    d.do(F(S, 0.62), S.N, A.stand(pd, hd, old=True, right='chest', look=(0, 8)))
    im.do(1, F(S, 0.34), A.stand(pi, hi, left='pray', right='pray'))
    im.do(F(S, 0.38), F(S, 0.55), A.stand(pi, hi, left='give', right='give'))
    im.do(F(S, 0.6), S.N, A.stand(pi, hi, left='book', right='book', look=(0, 18)))
    off = Matrix.Translation((-0.075, -0.02, 0.0))
    d.hold(1, F(S, 0.52), bk, 'hands', off)
    im.hold(F(S, 0.52), S.N, bk, 'hands', off)
    chatter(S, d, 0.08, 0.3, seed=32, strength=0.5)


@shot(33)
def s33(S):   # the imam opens the diary and turns its pages
    S.location('L7f', blur=3.0).framing(0.50, 0.80, 1.70, 0.62, 0.70)
    im = S.person(C.IMAM)
    p = S.at(0.50, 0.80)
    bk, cov, lv = P.book((0, 0, 0), leaves=3)
    im.do(1, S.N, A.gesture(A.stand(p, 28, left='book', right='book', look=(0, 26)),
                            lambda q, t: q.add('forearm.R', x=14 * max(0.0, math.sin(t * 1.9)) ** 4)))
    im.hold(1, S.N, bk, 'hands', diary_in_hands(40))
    P.turn(cov, F(S, 0.12), F(S, 0.30))
    for i, (a, b) in enumerate(((0.42, 0.55), (0.60, 0.72), (0.78, 0.90))):
        P.turn(lv[i], F(S, a), F(S, b))


# ---------------------------------------------------------------- the diary: secret deeds
@shot(34)
def s34(S):   # night memory: flour, rice and sugar left at the widow's door
    S.location('L9', grade='memory', window=win((0, 0.24, 0.66, 1.9), (1, 0.22, 0.66, 2.05)))
    w = S.person(C.WALI)
    door = Vector(S.at(0.15, 0.85, free=True))
    start, stop = S.at(0.46, 0.95), Vector(S.at(0.185, 0.892))
    hd = S.heading_to(stop, door)
    sacks = [P.sack((0, 0, 0), c, 0.19, f'food{i}') for i, c in
             enumerate(((0.92, 0.90, 0.85), (0.85, 0.80, 0.68)))]
    from mathutils import Matrix
    tw = 0.42
    w.do(1, F(S, tw), A.walk(start, stop, F(S, tw) / S.fps, cycle=1.3, old=True, left='down', right='down'))
    w.do(F(S, tw), S.N, A.put_down(stop, hd, tw * 0 + 1.4, 2.8, depth=0.95, old=True,
                                   before='down', after='down'))
    rel = F(S, tw) + int(1.55 * S.fps)
    for i, s in enumerate(sacks):
        w.hold(1, rel, s, 'hand.L' if i == 0 else 'hand.R', Matrix.Translation((0, 0.05, -0.30)))
        spot = S.at(0.125 - 0.03 * i, 0.868 + 0.004 * i, 0.0, free=True)
        A.place(s, spot, settle=0.25)


@shot(35)
def s35(S):   # night memory: a letter and coins put on a doorstep - seen from the side
    S.location('L9', grade='memory', window=win((0, 0.79, 0.73, 2.6), (1, 0.81, 0.74, 3.0)))
    w = S.person(C.WALI)
    step = S.at(0.835, 0.845, 0.10, free=True)
    a, stop = S.at(0.60, 0.94), Vector(S.at(0.772, 0.852))
    lt, co = P.letter((0, 0, 0)), P.purse((0, 0, 0))
    tw = 0.40
    w.do(1, F(S, tw), A.walk(a, stop, F(S, tw) / S.fps, cycle=1.3, old=True, left='down', right='hold'))
    w.do(F(S, tw), S.N, A.put_down(stop, 92, 1.5, 3.2, depth=0.9, old=True, before='hold', after='down',
                                   left='down'))
    rel = F(S, tw) + int(1.7 * S.fps)
    w.hold(1, rel, co, 'hand.R')
    from mathutils import Matrix
    w.hold(1, rel, lt, 'hand.R', Matrix.Translation((0.05, 0.12, 0.0)))
    A.place(co, (step[0], step[1], step[2]), settle=0.2)
    A.place(lt, (step[0] - 0.12, step[1] - 0.02, step[2] + 0.004), rot=(0, 0, 0.4), settle=0.2)


@shot(36)
def s36(S):   # memory: he mends the widow's roof at night
    S.location('L9', grade='memory', window=win((0, 0.20, 0.62, 1.75), (1, 0.20, 0.60, 1.85)))
    base = Vector(S.at(0.22, 0.86, free=True))
    wall = base + Vector((0, 0.85, 0))
    ld = P.ladder((base.x, base.y + 0.15, 0), 3.0)
    ld.rotation_euler = (math.radians(-15), 0, 0)   # leaning back against the wall
    w = S.person(C.WALI)
    rung = 1.28
    p = (base.x, base.y + 0.15 + rung * math.tan(math.radians(15)) - 0.10, rung)
    hm = P.hammer((0, 0, 0))
    w.do(1, S.N, A.gesture(A.stand(p, 180, left='up'), A.cycle_arm('R', 'up', 'hold_high', 0.9)))
    w.hold(1, S.N, hm, 'hand.R')


@shot(37)
def s37(S):   # memory, morning: the widow and her children see the mended roof
    S.location('L2', grade='memory').watch(0.48, 0.90, 1.0, 2.2, 2.35)
    wd = S.person(C.WIDOW)
    g, b = S.person(C.WIDOW_GIRL), S.person(C.WIDOW_BOY)
    hm = P.hammer((0, 0, 0))
    wd.do(1, S.N, A.stand(S.at(0.48, 0.90), 20, right='hold', left='face', look=(0, -25)))
    wd.hold(1, S.N, hm, 'hand.R')
    g.do(1, S.N, A.stand(S.at(0.43, 0.92), 10, left='up', look=(0, -30)))
    b.do(1, S.N, A.stand(S.at(0.54, 0.92), -10, right='point', look=(0, -30)))


@shot(38)
def s38(S):   # memory: a purse put on a doorstep, seen from the side; then he walks away
    S.location('L9', grade='memory', window=win((0, 0.20, 0.72, 2.3), (1, 0.21, 0.72, 2.45)))
    w = S.person(C.WALI)
    step = S.at(0.165, 0.862, 0.10, free=True)
    a, stop = S.at(0.40, 0.97), Vector(S.at(0.235, 0.875))
    pu = P.purse((0, 0, 0))
    tw = 0.35
    w.do(1, F(S, tw), A.walk(a, stop, F(S, tw) / S.fps, cycle=1.3, old=True, right='hold'))
    w.do(F(S, tw), F(S, 0.72), A.put_down(stop, -88, 1.3, 2.9, depth=0.85, old=True, before='hold',
                                          after='down', left='down'))
    away = S.at(0.40, 0.99)
    w.do(F(S, 0.74), S.N, A.walk(stop, away, (S.N - F(S, 0.74)) / S.fps, cycle=1.3, old=True, keep='start'))
    w.hold(1, F(S, tw) + int(1.45 * S.fps), pu, 'hand.R')
    A.place(pu, step, settle=0.2)


@shot(39)
def s39(S):   # memory, morning: a cow tied to the porch post, a letter on its neck; Latifa rejoices
    S.location('L2', grade='memory', window=win((0, 0.50, 0.77, 2.5), (1, 0.51, 0.77, 2.8)))
    cw, hp, tp = P.cow2((0, 0, 0))
    c = Vector(S.at(0.545, 0.885))
    cw.location = c
    cw.scale = (0.82, 0.82, 0.82)
    cw.rotation_euler = (0, 0, math.radians(-96))
    P.animate_cow(hp, tp, 1, S.N, S.fps, seed=39)
    post = Vector(S.at(0.452, 0.835, 0.0, free=True))
    tie = Vector((post.x, post.y, 0.85))
    rope = P.rope_curve('tether', 5, 0.012)
    from mathutils import Matrix, Euler

    def tether():
        for f in range(1, S.N + 1, 2):
            S.sc.frame_set(f)
            m = hp.matrix_world @ Vector((0, -0.42, -0.18))
            mid = (m + tie) / 2
            sag = Vector((mid.x, mid.y, min(m.z, tie.z) - 0.25))
            P.set_rope(rope, [m, m.lerp(sag, 0.5), sag, sag.lerp(tie, 0.5), tie], f)
    S.after.append(tether)
    # the letter hangs on a string round the neck, on the side towards us
    lt = P.letter((0, 0, 0))
    neck = cw.matrix_world @ Vector((0.27, -0.82, 1.02))
    cw_rot = cw.rotation_euler.z
    lt.location = neck
    lt.rotation_euler = (math.radians(8), math.radians(90), cw_rot)
    string = P.rope_curve('string', 3, 0.004, (0.85, 0.80, 0.70))
    ring = cw.matrix_world @ Vector((0.0, -0.80, 1.30))
    P.set_rope(string, [ring, (ring + neck) / 2 + Vector((0, -0.05, 0.03)), neck + Vector((0, 0, 0.04))])
    la = S.person(C.LATIFA)
    p0 = Vector(S.at(0.43, 0.835))
    behind = Vector(cw.matrix_world @ Vector((-0.75, -0.80, 0)))      # beyond the neck, facing us
    behind.z = 0
    hn = S.heading_to(behind, neck)
    la.do(1, F(S, 0.12), A.stand(p0, S.heading_to(p0, c), look=(0, 5)))
    la.do(F(S, 0.12), F(S, 0.32), A.stand(p0, S.heading_to(p0, c), left='face', right='face', look=(0, 8)))
    la.do(F(S, 0.32), F(S, 0.50), A.walk(p0, behind, (F(S, 0.50) - F(S, 0.32)) / S.fps, cycle=1.0))
    la.do(F(S, 0.50), F(S, 0.62), A.stand(behind, hn, right='reach', look=(0, 14)))
    la.do(F(S, 0.64), F(S, 0.80), A.stand(behind, hn, left='hold', right='hold', look=(0, 22)))
    la.do(F(S, 0.82), S.N, A.stand(behind, hn, left='pray_high', right='pray_high', look=(0, -18)))
    la.hold(F(S, 0.60), S.N, lt, 'hands', Matrix.Translation((0, -0.05, 0.02)) @ Euler((math.radians(-60), 0, 0)).to_matrix().to_4x4())
    chatter(S, la, 0.84, 0.98, seed=39, strength=0.4)


@shot(40)
def s40(S):   # the imam reads the diary standing by the grave; a traveller beside him
    S.location('L7f', window=win((0, 0.52, 0.64, 2.1), (1, 0.52, 0.66, 2.3)))
    im, t1 = S.person(C.IMAM), S.person(C.TRAVELER1)
    pi, pt = S.at(0.48, 0.755), S.at(0.565, 0.745)
    bk, cov, lv = P.book((0, 0, 0), leaves=2)
    P.turn(cov, 1, 2)
    hi = S.heading_to(pi, S.at(0.5, 0.95))
    im.do(1, S.N, A.gesture(A.stand(pi, hi, left='book', right='book', look=(0, 26)),
                            lambda q, t: q.add('forearm.R', x=12 * max(0.0, math.sin(t * 1.3)) ** 6)))
    im.hold(1, S.N, bk, 'hands', diary_in_hands(45))
    P.turn(lv[0], F(S, 0.55), F(S, 0.66))
    t1.do(1, S.N, A.stand(pt, S.heading_to(pt, pi), left='pray', right='pray', look=(0, 14)))
    chatter(S, im, 0.1, 0.5, seed=40, strength=0.35)


@shot(41)
def s41(S):   # memory: Murod throws a small stone; it hits Wali on the head
    pm, pw = (0.44, 0.88), (0.60, 0.80)
    S.location('L2', grade='memory', window=win((0, 0.52, 0.78, 1.95), (0.40, 0.52, 0.78, 2.0),
                                                 (0.58, 0.59, 0.72, 2.7), (1, 0.59, 0.72, 2.8)))
    mu, w = S.person(C.MUROD), S.person(C.WALI)
    Pm, Pw = Vector(S.at(*pm)), Vector(S.at(*pw))
    t_wind, t_rel = 0.26 * S.seconds, 0.36 * S.seconds
    flight = 0.42
    t_hit = t_rel + flight
    mu.do(1, S.N, A.throw(Pm, S.heading_to(Pm, Pw), t_wind, t_rel))
    w.ch.add_sack('L')
    w.do(1, S.N, A.hit_react(Pw, S.heading_to(Pw, Pm) + 25, t_hit, old=True, left='sack'))
    st = P.stone((0, 0, 0), 0.042)
    burst = P.burst((0, 0, -5))
    f_rel = int(t_rel * S.fps)
    mu.hold(1, f_rel, st, 'hand.R')

    def fly():
        sc = S.sc
        sc.frame_set(f_rel)
        a = A._hand_tip(mu.ch.arm, 'R')
        fh = int(t_hit * S.fps)
        sc.frame_set(fh)
        hb = w.ch.arm.pose.bones['head']
        b = (w.ch.arm.matrix_world @ hb.matrix) @ Vector((0, hb.length * 0.75, 0))
        land = Vector((b.x - 0.35, b.y - 0.45, 0.03))
        for f in range(f_rel + 1, S.N + 1):
            t = f / S.fps
            if t <= t_hit:
                u = (t - t_rel) / flight
                q = a.lerp(b, u)
                q.z += 0.55 * math.sin(math.pi * u)
            else:
                u = min(1.0, (t - t_hit) / 0.45)
                q = b.lerp(land, u)
                q.z = b.z + (land.z - b.z) * u * u + 0.15 * math.sin(math.pi * u)
            st.location = q
            st.keyframe_insert('location', frame=f)
            k = (t - t_hit) / 0.28                      # the hit: a quick white flash
            burst.location = b if 0 <= k <= 1 else (0, 0, -5)
            sc_ = 0.05 + 0.3 * math.sin(math.pi * min(1.0, max(0.0, k)))
            burst.scale = (sc_, sc_, sc_)
            burst.keyframe_insert('location', frame=f)
            burst.keyframe_insert('scale', frame=f)
    S.after.append(fly)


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
    S.location('L7f', blur=2.0).framing(0.55, 0.76, 1.62, 0.6, 0.78)
    d = S.person(C.DERVISH)
    d.do(1, S.N, A.stand(S.at(0.55, 0.76), 0, old=True, right='hold', look=(0, -30)))


@shot(44)
def s44(S):   # memory, dawn: a small loaf left on the dervish's doorstep
    S.location('L8n', grade='memory', window=win((0, 0.38, 0.72, 1.9), (1, 0.40, 0.72, 2.0)))
    w = S.person(C.WALI)
    step = S.at(0.335, 0.862, 0.15, free=True)
    a, stop = S.at(0.62, 0.86), Vector(S.at(0.415, 0.878))
    br = P.bread((0, 0, 0))
    br.scale = (0.7, 0.7, 0.7); P._bake(br)
    tw = 0.38
    w.do(1, F(S, tw), A.walk(a, stop, F(S, tw) / S.fps, cycle=1.3, old=True, right='hold'))
    w.do(F(S, tw), F(S, 0.72), A.put_down(stop, -92, 1.2, 2.7, depth=0.8, old=True, before='hold',
                                          after='down', left='down'))
    w.do(F(S, 0.74), S.N, A.walk(stop, a, (S.N - F(S, 0.74)) / S.fps, cycle=1.3, old=True, keep='start'))
    w.hold(1, F(S, tw) + int(1.35 * S.fps), br, 'hand.R', None)
    A.place(br, step, settle=0.2)


@shot(45)
def s45(S):
    S.location('L7f', window=win((0, 0.6, 0.55, 1.3), (1, 0.62, 0.52, 1.45)))
    d = S.person(C.DERVISH)
    a, z = S.at(0.62, 0.74), S.at(0.80, 0.60)
    stf = P.staff((0, 0, 0), h=1.6)
    d.do(1, S.N, A.walk(a, z, S.seconds, cycle=1.6, old=True, right='hold', keep='start'))
    from mathutils import Matrix
    d.hold(1, S.N, stf, 'hand.R', Matrix.Translation((0, 0.05, -0.9)))
    mourners(S, [C.IMAM, C.TRAVELER1, C.SHEPHERD], [(0.36, 0.82), (0.42, 0.86), (0.48, 0.90)], heading=150,
             left='down')


@shot(46)
def s46(S):
    S.location('L7f', window=win((0, 0.30, 0.66, 2.0), (1, 0.30, 0.66, 2.1)))
    wd, la, yu = S.person(C.WIDOW), S.person(C.LATIFA), S.person(C.YUSUF_ADULT)
    wd.do(1, S.N, A.stand(S.at(0.26, 0.84), 20, right='face', left='down'))
    la.do(1, S.N, A.stand(S.at(0.32, 0.84), 0, left='face', right='face', look=(0, 15)))
    yu.do(1, S.N, A.stand(S.at(0.38, 0.83), -15, left='hold', look=(0, 10)))
    bk, cov, lv = P.book((0, 0, 0), leaves=1)
    from mathutils import Matrix
    yu.hold(1, S.N, bk, 'hand.L', Matrix.Translation((0.0, 0.02, 0.0)))


@shot(47)
def s47(S):
    S.location('L7f', window=win((0, 0.45, 0.60, 1.25), (1, 0.45, 0.62, 1.4)))
    r = random.Random(47)
    for i in range(14):
        sp = C.villager(90 + i, female=(i % 3 == 0))
        a = S.person(sp)
        ang = r.uniform(0.2, 2.9)
        u = 0.57 + 0.26 * math.cos(ang) * r.uniform(0.85, 1.1)
        v = 0.76 - 0.06 * math.sin(ang) * r.uniform(0.8, 1.1)
        p = S.at(u, v)
        a.do(1, S.N, A.stand(p, S.heading_to(p, S.at(*MOUND)), left='face' if i % 3 == 0 else 'down',
                             look=(0, 18)))
    mu = S.person(C.MUROD)
    mu.do(1, S.N, A.gesture(A.kneel(S.at(0.57, 0.90), 180, k=mu.ch.k, sit_back=True, left='face', right='face'),
                            A.body_beats('spine', 5, 0, seed=56, every=(0.9, 1.8), length=(0.5, 0.8))))


@shot(48)
def s48(S):   # the last page: over the imam's shoulder we look down at the page with the drawn rose
    S.location('L7f', blur=7.0, window=win((0, 0.50, 0.93, 4.0), (1, 0.50, 0.93, 4.2)))
    im = S.person(C.IMAM)
    p = S.at(0.50, 0.80)
    im.do(1, S.N, A.stand(p, 0, left='book', right='book', look=(0, 32)))
    bk, cov, lv = P.book((0, 0, 0), leaves=1, right_page='page_rose.png', name='lastpage')
    P.turn(cov, 1, 2)
    im.hold(1, S.N, bk, 'hands', diary_in_hands(42))
    P.turn(lv[0], F(S, 0.12), F(S, 0.30))

    def over_shoulder(cam, cd):
        sc = S.sc
        cd.lens = 32
        for f in range(1, S.N + 1, 3):
            sc.frame_set(f)
            hb = im.ch.arm.pose.bones['head']
            head = (im.ch.arm.matrix_world @ hb.matrix) @ Vector((0, hb.length * 0.5, 0))
            look = bk.matrix_world @ Vector((0.0, 0.0, 0.02))
            u = (f - 1) / max(1, S.N - 1)
            push = 1.0 - 0.18 * A._smoother(u)            # a slow push towards the page
            eye = look + (head + Vector((0.55, 0.22, 0.50)) - look) * push
            cam.location = eye
            cam.rotation_euler = (look - eye).to_track_quat('-Z', 'Y').to_euler()
            cam.keyframe_insert('location', frame=f)
            cam.keyframe_insert('rotation_euler', frame=f)
    S.cam_custom = over_shoulder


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
    S.location('L3', grade='memory', blur=3.0).framing(0.63, 0.80, 1.30, 0.45, 0.85)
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
    S.location('L3', grade='night', blur=1.0).framing(0.43, 0.80, 1.1, 0.9, 0.72)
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
    S.location('L4', window=win((0, 0.62, 0.80, 2.5), (1, 0.62, 0.80, 2.7)), blur=1.0)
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
def s56(S):   # an old friend comes to the door; the two embrace
    S.location('L2').watch(0.50, 0.90, 1.0, 2.2, 2.35)
    a, b = S.person(C.villager(120)), S.person(C.villager(121))
    pb = S.at(0.46, 0.91)
    pa0, pa1 = S.at(0.62, 0.88), S.at(0.505, 0.91)
    b.do(1, F(S, 0.35), A.stand(pb, 60))
    b.do(F(S, 0.4), S.N, A.stand(pb, 80, left='give', right='give'))
    a.do(1, F(S, 0.55), A.walk(pa0, pa1, F(S, 0.55) / S.fps, cycle=1.0))
    a.do(F(S, 0.6), S.N, A.stand(pa1, -80, left='give', right='give'))
    chatter(S, b, 0.4, 0.7, seed=56, strength=0.6)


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
