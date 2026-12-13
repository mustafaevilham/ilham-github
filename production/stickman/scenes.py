"""Scene builders. Each takes D (scene seconds) and builds the full Blender scene."""
import math, random
import bpy
from sm import *
from sm import _fcurves

DAY = (0.55, 0.74, 0.92)
DAWN = (0.98, 0.72, 0.55)
COLD = (0.58, 0.64, 0.7)
COLD_GROUND = (0.66, 0.64, 0.58)
NIGHT = (0.05, 0.07, 0.18)
NIGHT_GROUND = (0.22, 0.22, 0.3)
GOLD = (0.98, 0.82, 0.48)
GOLD_GROUND = (0.92, 0.72, 0.42)
GOLD_NIGHT = (0.35, 0.22, 0.12)
GOLD_NIGHT_GROUND = (0.55, 0.38, 0.2)


def village(seed=3, n=10, spread=26, avoid=None, ground_color=SAND, trees=True):
    rnd = random.Random(seed)
    ground(ground_color)
    for i in range(n):
        for _ in range(30):
            x, y = rnd.uniform(-spread, spread), rnd.uniform(4, spread + 10)
            if avoid and any(abs(x - ax) < 6 and abs(y - ay) < 6 for ax, ay in avoid):
                continue
            break
        house(x, y, w=rnd.uniform(3.5, 5.5), d=rnd.uniform(3, 4), h=rnd.uniform(2.5, 3.2),
              rot=rnd.uniform(-0.15, 0.15))
    if trees:
        for i in range(n):
            tree(rnd.uniform(-spread - 6, spread + 6), rnd.uniform(6, spread + 14), rnd.uniform(4, 7))


def study(narr_t_talk_end):
    """Narrator's lamp-lit study. Returns (narrator, lamp)."""
    ground((0.35, 0.22, 0.14))
    box((0.42, 0.3, 0.22), (0, 3, 3), (14, 0.3, 6), ol=None)
    for i, x in enumerate((-4.5, -2.5, 2.5, 4.5)):
        box((0.3, 0.2, 0.12), (x, 2.6, 1.6), (1.6, 0.5, 3.2), ol=0.03)
        for row in range(3):
            for b in range(5):
                c = [(0.7, 0.2, 0.2), (0.2, 0.4, 0.6), (0.8, 0.7, 0.3), (0.3, 0.5, 0.3)][(i + row + b) % 4]
                box(c, (x - 0.6 + b * 0.3, 2.35, 0.55 + row * 1.0), (0.22, 0.3, 0.7), ol=0.01)
    box((0.4, 0.25, 0.13), (0, -0.2, 0.75), (2.6, 1.2, 0.1), ol=0.03)         # desk top
    for dx in (-1.2, 1.2):
        box((0.35, 0.22, 0.12), (dx, -0.2, 0.37), (0.12, 1.0, 0.74), ol=0.02)
    box((0.55, 0.3, 0.2), (0, 0.65, 0.45), (0.6, 0.6, 0.08), ol=0.02)          # chair
    book(loc=(0.55, -0.35, 0.82), open_=True)
    lamp_glow = lamp(-0.85, -0.3, 0.8)
    n = Stick("narrator", (0, 0.6, 0), face=0.0, hat="scarf2", shirt=(0.15, 0.35, 0.3))
    return n, lamp_glow


def audio_amp(path):
    """Return amp(t) envelope from a wav for lip sync."""
    import wave, struct
    try:
        w = wave.open(path)
        sr, n = w.getframerate(), w.getnframes()
        data = struct.unpack("<%dh" % n, w.readframes(n))
        win = sr // 20
        env = [min(1.0, (sum(abs(x) for x in data[i:i + win]) / win) / 4000.0) for i in range(0, n, win)]
        return lambda t: env[min(len(env) - 1, max(0, int(t * 20)))]
    except Exception:
        return None


# ---------------------------------------------------------------- 1, 2, 17 narrator
def s01_narrator_intro(D, ctx):
    reset(ctx["frames"], sky=(0.1, 0.07, 0.05))
    n, lamp_ = study(D)
    n.act(0, D, sit_chair(talk(ctx.get("amp"))))
    n.bake(ctx["frames"])
    c = Cam(40)
    c.shot(0, D * 0.45, (0, -6.5, 1.7), (0, -5.2, 1.6), (0, 0.5, 1.25), (0, 0.5, 1.3))
    c.shot(D * 0.45, D * 0.75, (2.4, -3.8, 1.5), (2.0, -3.5, 1.45), (0, 0.6, 1.35), (0, 0.6, 1.35))
    c.shot(D * 0.75, D, (0, -3.6, 1.5), (0, -3.1, 1.48), (0, 0.6, 1.4), (0, 0.6, 1.4))
    c.bake()


def s02_narrator_lamp(D, ctx):
    reset(ctx["frames"], sky=(0.1, 0.07, 0.05))
    n, lamp_ = study(D)
    n.act(0, D, sit_chair(talk(ctx.get("amp"))))
    n.bake(ctx["frames"])
    c = Cam(40)
    c.shot(0, D * 0.55, (-2.2, -4.5, 1.6), (-1.5, -4.0, 1.55), (0, 0.6, 1.3), (0, 0.6, 1.35))
    c.shot(D * 0.55, D * 0.82, (0, -3.4, 1.45), (0, -3.0, 1.45), (0, 0.6, 1.4), (0, 0.6, 1.4))
    c.shot(D * 0.82, D, (0.3, -3.2, 1.5), (-0.83, -0.62, 1.33), (0, 0.6, 1.35), (-0.85, -0.3, 1.32))
    c.bake()


def s17_narrator_outro(D, ctx):
    reset(ctx["frames"], sky=(0.1, 0.07, 0.05))
    n, lamp_ = study(D)
    n.act(0, D, sit_chair(talk(ctx.get("amp"))))
    n.bake(ctx["frames"])
    c = Cam(40)
    c.shot(0, D * 0.35, (-0.85, -0.7, 1.35), (0, -4.2, 1.6), (-0.85, -0.3, 1.32), (0, 0.6, 1.3))
    c.shot(D * 0.35, D * 0.7, (2.2, -3.7, 1.5), (1.8, -3.4, 1.5), (0, 0.6, 1.35), (0, 0.6, 1.35))
    c.shot(D * 0.7, D, (0, -3.3, 1.5), (0, -6.5, 1.8), (0, 0.6, 1.4), (0, 0.6, 1.25))
    c.bake()


# ---------------------------------------------------------------- 3 village at dawn
CROOKED = (14, 2)


def s03_village_dawn(D, ctx):
    reset(ctx["frames"], sky=DAWN)
    sky_color([(0, (0.95, 0.6, 0.5)), (D, (0.85, 0.82, 0.85))])
    village(avoid=[CROOKED])
    mountains()
    s = sun((-30, 120, 2), 7, (1, 0.85, 0.5))
    move(s, [(0, (-30, 120, 2)), (D, (-30, 120, 16))])
    house(*CROOKED, rot=-0.35, door_open=0.5, broken=True, crooked=0.05, color=(0.82, 0.7, 0.52))
    tree(CROOKED[0] + 4, CROOKED[1] + 3, 4.5, "round")
    title = text("THE FRIEND OF GOD", (0, 30, 16), 3.2, color=(1, 0.97, 0.9), extrude=0.15)
    show(title, t_on=0.6, t_off=D * 0.33)
    c = Cam(32)
    c.shot(0, D * 0.4, (0, -22, 9), (2, -16, 8), (0, 25, 10), (2, 25, 7))
    c.shot(D * 0.4, D, (6, -14, 5), (12.5, -5.5, 2.2), (12, 8, 2), CROOKED + (1.6,))
    c.bake()


# ---------------------------------------------------------------- 4 Wali walks, shutters close
def s04_wali_walks(D, ctx):
    reset(ctx["frames"], sky=DAY)
    ground()
    mountains()
    sun((40, 120, 40), 5)
    for i, x in enumerate((-14, -6, 2, 10)):
        _, door, wins = house(x, 6, shutters=True, door_open=0.0)
        close_shutters(wins, D * (0.25 + 0.12 * i))
    house(-22, 6, rot=0.3, door_open=0.6, broken=True, crooked=0.04, color=(0.82, 0.7, 0.52))
    for x in (-18, -10, 6, 14):
        tree(x, 9, 5.5)
    w = Stick("wali", (-20, 1), hat="cap")
    w.at(0, -20, 1).at(D, 12, 1).act(0, D, walk(0.75, old=True))
    # neighbours hurry inside
    for i, (x, kid) in enumerate(((-6, False), (2, True), (10, False))):
        t0 = D * (0.2 + 0.14 * i)
        m = Stick(f"nb{i}", (x + 1.5, 2), face=-1.2, hat="scarf" if i != 2 else None)
        m.at(0, x + 1.5, 2, -1.2).at(t0, x + 1.5, 2, -1.2).at(t0 + 1.6, x, 4.1)
        m.act(0, t0, STAND).act(t0, t0 + 1.6, walk(1.3))
        show(m.root, t_off=t0 + 1.7)
        show(m.shadow, t_off=t0 + 1.7)
        m.bake(ctx["frames"])
        if kid:
            k = Stick(f"kid{i}", (x + 2.3, 1.6), scale=0.55)
            k.at(0, x + 2.3, 1.6).at(t0, x + 2.3, 1.6).at(t0 + 1.6, x + 0.1, 4.1)
            k.act(0, t0, jump_joy).act(t0, t0 + 1.6, walk(1.6))
            show(k.root, t_off=t0 + 1.7)
            show(k.shadow, t_off=t0 + 1.7)
            k.bake(ctx["frames"])
    w.bake(ctx["frames"])
    c = Cam(35)
    c.shot(0, D * 0.55, (-20, -8, 2.2), (-3, -8, 2.2), (-20, 2, 1.3), (-3, 2, 1.3))
    c.shot(D * 0.55, D, (4, -4, 1.4), (12, -4.2, 1.5), (3, 1, 1.4), (11, 1, 1.4))
    c.bake()


# ---------------------------------------------------------------- 5 children & stone
def s05_children_stone(D, ctx):
    reset(ctx["frames"], sky=DAY)
    ground()
    mountains()
    wall(0, 4, 8)
    house(-8, 10)
    house(7, 11)
    tree(5, 6, 5)
    kids = []
    for i, x in enumerate((-2, 0, 2)):
        k = Stick(f"kid{i}", (x, 3), scale=0.55, face=PI * 0.0,
                  hat="straw" if i == 1 else None, shirt=[(0.8, 0.3, 0.3), None, (0.3, 0.5, 0.8)][i])
        kids.append(k)
    w = Stick("wali", (-12, -1), hat="cap")
    t_arrive, t_bend, t_lift, t_run, t_drop = D * 0.15, D * 0.3, D * 0.38, D * 0.42, D * 0.6
    w.at(0, -12, -1).at(t_arrive, -1, -1).at(t_drop + 1.5, -1, -1, 0.0).at(D, 12, -2)
    w.act(0, t_arrive, walk(0.75, old=True)).act(t_arrive, t_bend, wave_away)
    w.act(t_bend, t_lift, bend).act(t_lift, t_drop, raise_stone).act(t_drop, t_drop + 1.5, sad_head)
    w.act(t_drop + 1.5, D, walk(0.7, old=True))
    for i, k in enumerate(kids):
        x = (-2, 0, 2)[i]
        k.at(0, x, 3, 0).at(t_run, x, 3, 0).at(t_run + 3, x + (i - 1) * 6 + 3, 16)
        k.act(0, t_run, mock).act(t_run, t_run + 3, walk(1.2, run=True))
        k.bake(ctx["frames"])
    ground_stone = stone((-0.7, -1.35, 0.08))
    show(ground_stone, t_off=t_lift)
    hand_stone = stone((0, 0, -0.05), 0.1)
    hand_stone.parent = w.hand_r
    show(hand_stone, t_on=t_lift, t_off=t_drop + 0.05)
    drop = stone((-0.7, -1.35, 0.08))
    show(drop, t_on=t_drop + 0.05)
    w.bake(ctx["frames"])
    c = Cam(35)
    c.shot(0, t_arrive + 1, (-6, -10, 2.5), (-3, -9, 2.2), (-5, 0, 1.2), (-1, 1, 1.2))
    c.shot(t_arrive + 1, t_run + 2, (3.5, -5.5, 1.6), (3, -5, 1.6), (-0.5, 1, 1.1), (-0.5, 1, 1.1))
    c.shot(t_run + 2, t_drop + 1.5, (-2.6, -3.4, 1.5), (-2.2, -3.0, 1.5), (-1, -1, 1.2), (-1, -1, 1.1))
    c.shot(t_drop + 1.5, D, (0, -9, 2), (4, -9, 2), (0, -1, 1.3), (8, -1, 1.2))
    c.bake()


# ---------------------------------------------------------------- 6 market / mosque / rumours
def s06_market_mosque(D, ctx):
    reset(ctx["frames"], sky=DAY)
    ground()
    mountains()
    for i, x in enumerate((-6, -2, 2, 6)):
        stall(x, 6, [(0.8, 0.25, 0.2), (0.2, 0.5, 0.7), (0.9, 0.7, 0.2), (0.3, 0.6, 0.3)][i])
    house(-12, 12)
    house(12, 12)
    w = Stick("wali", (14, 1), hat="cap")
    w.at(0, 14, 1).at(D * 0.3, 4, 1).at(D * 0.35, 4, 1)
    w.act(0, D * 0.3, walk(0.75, old=True)).act(D * 0.3, D * 0.4, stand_old)
    for i in range(2):
        m = Stick(f"wom{i}", (-6 + i * 0.9, 1), hat="scarf")
        t = D * 0.12
        m.at(0, -6 + i * 0.9, 1).at(t, -2 + i * 0.9, 1).at(t + 0.8, -2 + i * 0.9, 1)
        m.at(t + 4, -4 + i * 0.9, -9)
        m.act(0, t, walk(1)).act(t, t + 0.8, STAND).act(t + 0.8, t + 4, walk(1.2))
        m.bake(ctx["frames"])
    # mosque interior set (far away, x = 200)
    ox = 200
    box((0.95, 0.93, 0.86), (ox, 6, 3), (16, 0.3, 6), ol=None)
    box((0.3, 0.45, 0.6), (ox, 5.8, 1.8), (1.6, 0.2, 3), ol=0.03)                  # mihrab
    plane((0.55, 0.15, 0.15), (ox, 0, 0.01), (14, 12))
    for row in range(2):
        for i in range(6):
            p = Stick(f"wor{row}{i}", (ox - 3.75 + i * 1.5, 3.5 - row * 1.6), face=PI,
                      hat="turban" if (i + row) % 3 == 0 else "cap")
            p.act(0, D, bow_pray)
            p.bake(ctx["frames"])
    wb = Stick("wali_b", (ox + 4, -3.8), face=PI, hat="cap")
    wb.act(0, D, bow_pray)
    wb.bake(ctx["frames"])
    # rumour group (x = -200)
    rx = -200
    plane(SAND, (rx, 0, 0.01), (30, 30))
    house(rx + 7, 8, rot=-0.3, broken=True, crooked=0.04, color=(0.82, 0.7, 0.52))
    for i in range(3):
        a = 2 * PI * i / 3
        g = Stick(f"gos{i}", (rx + 1.2 * math.sin(a), 1.2 * math.cos(a)), face=a + PI,
                  hat=["scarf", "cap", "turban"][i])
        g.act(0, D, talk(lively=1.3))
        g.bake(ctx["frames"])
    w.bake(ctx["frames"])
    c = Cam(35)
    c.shot(0, D * 0.38, (0, -10, 2.4), (2, -9, 2.2), (0, 2, 1.2), (2, 2, 1.2))
    c.shot(D * 0.38, D * 0.7, (ox - 5, -8, 2.6), (ox - 3, -7, 2.0), (ox, 1, 0.8), (ox + 3, -2.5, 0.8))
    c.shot(D * 0.7, D, (rx - 3, -5, 2.2), (rx + 1, -5.5, 2.0), (rx, 0, 1.3), (rx + 4, 4, 1.5))
    c.bake()


# ---------------------------------------------------------------- 7 shepherd finds Wali
def s07_shepherd_finds(D, ctx):
    reset(ctx["frames"], sky=(0.85, 0.82, 0.8))
    ground()
    mountains()
    sun((-30, 120, 10), 6, (1, 0.85, 0.55))
    _, door, _ = house(0, 6, rot=0.0, door_open=0.4, broken=True, crooked=0.04, color=(0.82, 0.7, 0.52))
    tree(4, 9, 4.5, "round")
    b = Stick("boy", (-14, 2), scale=0.75, hat="straw")
    t_stop, t_in = D * 0.3, D * 0.48
    b.at(0, -14, 2).at(t_stop, -1, 2).at(t_stop + 1.5, -1, 2, PI).at(t_in, -0.1, 4.3)
    b.act(0, t_stop, walk(0.9)).act(t_stop, t_stop + 1.5, look_up).act(t_stop + 1.5, t_in, walk(0.6))
    show(b.root, t_off=t_in)
    show(b.shadow, t_off=t_in)
    b.bake(ctx["frames"])
    flock = [sheep(-15 + (i % 3) * 1.2, 0.2 + (i // 3) * 1.0) for i in range(6)]
    for i, s in enumerate(flock):
        x0, y0 = s.location.x, s.location.y
        move(s, [(0, (x0, y0, 0)), (D * 0.6, (x0 + 20, y0 - 1, 0))])
        s.rotation_euler = (0, 0, PI)
    move(door, [(t_stop + 1.5, (0, 0, -0.4)), (t_in - 0.3, (0, 0, -1.2))], "rotation_euler")
    # interior set at x = 200
    ox = 200
    plane((0.5, 0.4, 0.3), (ox, 0, 0.01), (10, 10))
    box((0.78, 0.66, 0.5), (ox, 3, 2), (10, 0.3, 4), ol=None)
    box((1, 0.95, 0.75), (ox + 2, 2.84, 2.2), (1.2, 0.05, 1.0), ol=0.03)       # bright window
    mat_rug(ox, 0.2, rot=PI / 2)
    w = Stick("wali", (ox - 0.2, 0.2), face=-PI / 2, hat="cap")
    w.act(0, D, lie(True))
    w.bake(ctx["frames"])
    b2 = Stick("boy_in", (ox - 3.5, -2.2), scale=0.75, hat="straw")
    b2.at(0, ox - 3.5, -2.2, PI * 0.75).at(t_in, ox - 3.5, -2.2, PI * 0.75).at(t_in + 2.5, ox - 2.2, -1.2)
    b2.act(0, t_in, STAND).act(t_in, t_in + 2.5, walk(0.5)).act(t_in + 2.5, D, cry)
    b2.bake(ctx["frames"])
    c = Cam(35)
    c.shot(0, t_stop + 1.5, (-12, -8, 2.2), (-3, -7, 2.0), (-12, 2, 1.0), (-1, 3, 1.2))
    c.shot(t_stop + 1.5, t_in, (-3.5, -2, 1.3), (-2.8, -1.5, 1.3), (0, 4.5, 1.1), (0, 4.5, 1.1))
    c.shot(t_in, D * 0.8, (ox - 5, -4.5, 2.4), (ox - 4, -3.5, 2.2), (ox - 0.5, 0.2, 0.4), (ox, 0.2, 0.3))
    c.shot(D * 0.8, D, (ox + 0.9, -1.5, 1.0), (ox + 0.7, -1.1, 0.8), (ox + 0.6, 0.2, 0.15), (ox + 0.6, 0.2, 0.15))
    c.bake()


# ---------------------------------------------------------------- 8 cold village
def s08_village_cold(D, ctx):
    reset(ctx["frames"], sky=COLD)
    village(seed=5, ground_color=COLD_GROUND, n=8)
    b = Stick("boy", (-16, -2), scale=0.75, hat="straw")
    b.at(0, -16, -2).at(D * 0.25, 0, -2).at(D * 0.3, 0, -2, 0.0)
    b.act(0, D * 0.25, walk(1.1, run=True)).act(D * 0.25, D, point)
    b.bake(ctx["frames"])
    acts = [shrug, laugh, shrug, wave_away, laugh, shrug]
    hats = ["cap", "scarf", "turban", "cap", None, "scarf"]
    for i in range(6):
        x = -6 + i * 2.4
        p = Stick(f"v{i}", (x, 1.5 + (i % 2) * 1.2), face=PI + (0.4 if i < 3 else -0.4), hat=hats[i])
        start = D * 0.3 + i * 0.6
        p.act(0, start, STAND).act(start, D, acts[i])
        p.at(0, x, 1.5 + (i % 2) * 1.2, PI)
        p.at(start + 3, x, 1.5 + (i % 2) * 1.2, PI)
        if i in (0, 3):     # turn away and go back to work
            p.at(start + 6, x + 1, 8)
            p.act(start + 3, start + 6, walk(0.9))
        p.bake(ctx["frames"])
    c = Cam(35)
    c.shot(0, D * 0.3, (-16, -10, 2.4), (-2, -10, 2.4), (-16, -1, 1.0), (0, 0, 1.0))
    c.shot(D * 0.3, D * 0.65, (3, -7, 1.8), (6, -6, 1.8), (2, 2, 1.2), (4, 2, 1.2))
    c.shot(D * 0.65, D, (-2, -5, 1.4), (-1, -4, 1.4), (-1, 2, 1.3), (1, 2, 1.3))
    c.bake()


# ---------------------------------------------------------------- 9 imam & shroud
def s09_imam_shroud(D, ctx):
    reset(ctx["frames"], sky=COLD)
    ground(COLD_GROUND)
    mountains((0.55, 0.57, 0.65))
    house(0, 6, door_open=0.9, broken=True, crooked=0.04, color=(0.8, 0.7, 0.55))
    imam = Stick("imam", (-10, 1), hat="turban", beard=True, shirt=(0.95, 0.95, 0.95))
    imam.at(0, -10, 1).at(D * 0.25, -0.8, 1.5).at(D * 0.33, -0.8, 1.5, PI)
    imam.act(0, D * 0.25, walk(0.8)).act(D * 0.25, D * 0.35, sad_head)
    imam.bake(ctx["frames"])
    # cloth stall shot at x = 200
    ox = 200
    plane(COLD_GROUND, (ox, 0, 0.01), (40, 40))
    stall(ox, 2, (0.6, 0.6, 0.7))
    cloth = box((1, 1, 1), (ox + 0.2, 1.7, 1.05), (0.8, 0.5, 0.12), ol=0.02)
    seller = Stick("seller", (ox + 0.4, 3.2), face=PI, hat="cap")
    seller.act(0, D, talk(lively=0.6))
    seller.bake(ctx["frames"])
    im2 = Stick("imam2", (ox - 0.3, 0.2), face=0.0, hat="turban", beard=True, shirt=(0.95, 0.95, 0.95))
    t_pay = D * 0.5
    im2.act(0, D * 0.42, STAND).act(D * 0.42, t_pay + 1, give_coin).act(t_pay + 1, D, hold_out)
    im2.at(0, ox - 0.3, 0.2, PI)
    im2.bake(ctx["frames"])
    cn = coin((ox - 0.2, 0.55, 1.3))
    move(cn, [(D * 0.42, (ox - 0.25, 0.7, 1.25)), (t_pay, (ox + 0.2, 2.2, 1.25))])
    show(cn, t_on=D * 0.42, t_off=t_pay + 0.5)
    move(cloth, [(t_pay + 0.5, (ox + 0.2, 1.7, 1.05)), (t_pay + 1.5, (ox - 0.25, 0.65, 1.0))])
    # travellers (x = 400)
    tx = 400
    plane(COLD_GROUND, (tx, 0, 0.01), (60, 60))
    house(tx + 3, 7, door_open=0.9, broken=True, crooked=0.04, color=(0.8, 0.7, 0.55))
    im3 = Stick("imam3", (tx, 1), face=-PI / 2, hat="turban", beard=True, shirt=(0.95, 0.95, 0.95))
    im3.act(0, D, talk(lively=0.5))
    im3.bake(ctx["frames"])
    for i in range(2):
        tr = Stick(f"trav{i}", (tx + 9 + i, 0.5 + i * 0.6), hat="cap" if i else "straw")
        box((0.5, 0.35, 0.2), (0, 0.18, 0.35), (0.35, 0.25, 0.45), parent=tr.chest, ol=0.015)
        t0 = D * 0.66
        tr.at(0, tx + 9 + i, 0.5 + i * 0.6).at(t0, tx + 9 + i, 0.5 + i * 0.6)
        tr.at(t0 + 3, tx + 1.6 + i * 0.9, 0.5 + i * 0.6).at(t0 + 3.5, tx + 1.6 + i * 0.9, 0.5 + i * 0.6, PI / 2)
        tr.act(t0, t0 + 3, walk(0.9)).act(t0 + 3, D, STAND)
        tr.bake(ctx["frames"])
    c = Cam(35)
    c.shot(0, D * 0.38, (-8, -9, 2.4), (-3, -7, 2.0), (-6, 1, 1.2), (-0.8, 2, 1.3))
    c.shot(D * 0.38, D * 0.66, (ox - 3.5, -3.5, 1.8), (ox - 3, -3, 1.7), (ox, 1.2, 1.2), (ox, 1.2, 1.2))
    c.shot(D * 0.66, D, (tx + 4, -7, 2.0), (tx + 3, -6, 1.9), (tx + 4, 0.5, 1.2), (tx + 2, 0.5, 1.2))
    c.bake()


# ---------------------------------------------------------------- 10 funeral
def cemetery(seed=7, color=COLD_GROUND):
    ground(color)
    mountains((0.52, 0.55, 0.62))
    rnd = random.Random(seed)
    for i in range(26):
        x, y = rnd.uniform(-20, 20), rnd.uniform(4, 30)
        tombstone(x, y, rnd.uniform(0.6, 1.1))
    for i in range(6):
        tree(rnd.uniform(-25, 25), rnd.uniform(10, 35), rnd.uniform(5, 7))
    box((0.1, 0.08, 0.06), (0, 0, 0.005), (0.9, 2.1, 0.01), ol=None)            # open grave
    mound = sphere((0.45, 0.33, 0.22), (1.3, 0, 0.0), 0.6, scale=(0.9, 1.9, 0.6), ol=0.02, seg=14)
    return mound


def mourners(D, ctx, extra_acts=None, names=("imam", "boy", "trav0", "trav1", "m1")):
    ppl = {}
    spec = {
        "imam": dict(loc=(-1.2, 0.2), face=PI / 2, hat="turban", beard=True, shirt=(0.95, 0.95, 0.95)),
        "boy": dict(loc=(-0.6, 1.9), face=0.0, scale=0.75, hat="straw"),
        "trav0": dict(loc=(0.6, 1.9), face=0.0, hat="straw"),
        "trav1": dict(loc=(0.6, -1.8), face=PI, hat="cap"),
        "m1": dict(loc=(-0.6, -1.8), face=PI, hat="scarf"),
    }
    for nm in names:
        sp = dict(spec[nm])
        loc = sp.pop("loc")
        ppl[nm] = Stick(nm, loc, **sp)
    return ppl


def s10_funeral(D, ctx):
    reset(ctx["frames"], sky=COLD)
    cemetery()
    ppl = mourners(D, ctx)
    shroud = sphere((1, 1, 1), (0, 0, 0.9), 0.25, scale=(1, 3.6, 1), ol=0.02, seg=16)
    move(shroud, [(D * 0.45, (0, 0, 0.9)), (D * 0.65, (0, 0, -0.4))])
    t_earth = D * 0.72
    ppl["imam"].act(0, t_earth, sad_head).act(t_earth, D, throw(t_earth))
    for nm in ("boy", "trav0", "trav1", "m1"):
        ppl[nm].act(0, D, sad_head)
    for p in ppl.values():
        p.bake(ctx["frames"])
    rnd = random.Random(3)
    for i in range(8):
        d = sphere((0.45, 0.33, 0.22), (-0.9, 0.2, 1.3), 0.05, seg=6)
        t0 = t_earth + 0.35 + i * 0.03
        move(d, [(t0, (-0.9, 0.2, 1.3)), (t0 + 0.6, (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.8, 0.8), 0.02))])
        show(d, t_on=t0)
    c = Cam(35)
    c.shot(0, D * 0.35, (0, -26, 7), (0, -16, 5), (0, 10, 1), (0, 0, 0.8))
    c.shot(D * 0.35, D * 0.7, (4.5, -4.5, 2.4), (4, -4, 2.2), (0, 0, 0.6), (0, 0, 0.3))
    c.shot(D * 0.7, D, (-4.2, -3.2, 1.6), (-3.8, -2.8, 1.5), (-0.6, 0.2, 1.0), (-0.4, 0.2, 0.7))
    c.bake()


# ---------------------------------------------------------------- 11 dervish arrives
def s11_dervish_arrives(D, ctx):
    reset(ctx["frames"], sky=COLD)
    sky_color([(0, COLD), (D, (0.78, 0.74, 0.66))])
    cemetery()
    ppl = mourners(D, ctx)
    for p in ppl.values():
        p.act(0, D * 0.3, sad_head).act(D * 0.3, D, STAND)
        p.at(0, *p.base.xy, p.face0).at(D * 0.3, *p.base.xy, p.face0).at(D * 0.3 + 1.0, *p.base.xy, PI * 0.95)
        p.bake(ctx["frames"])
    glow = sun((-3, 60, 6), 6, (1, 0.93, 0.7))
    dv = Stick("dervish", (-3, 32), face=PI, hat="turban", beard=True, staff=True, shirt=(0.45, 0.55, 0.75))
    dv.at(0, -3, 32).at(D * 0.85, -1.5, 4.5).at(D * 0.86, -1.5, 4.5, 0.0)
    dv.act(0, D * 0.85, staff_walk(0.6)).act(D * 0.85, D, staff_stand)
    dv.bake(ctx["frames"])
    c = Cam(50)
    c.shot(0, D * 0.4, (1, -6, 1.6), (0.5, -5, 1.6), (-3, 30, 1.6), (-3, 25, 1.5))
    c.shot(D * 0.4, D * 0.7, (-3.6, 10, 1.7), (-3.4, 7.8, 1.7), (-2.6, 30, 1.6), (-2.2, 20, 1.6))
    c.shot(D * 0.7, D, (-0.6, 2.6, 1.65), (-0.7, 3.2, 1.65), (-1.5, 6, 1.8), (-1.5, 6, 1.8), lens=45)
    c.bake()


# ---------------------------------------------------------------- 12 diary + memories (flour, gold, Yusuf)
def s12_diary_memories(D, ctx):
    reset(ctx["frames"], sky=COLD)
    cemetery()
    imam = Stick("imam", (-1.4, 3.2), face=PI * 0.88, hat="turban", beard=True, shirt=(0.95, 0.95, 0.95))
    dv = Stick("dervish", (-1.5, 4.5), face=0.0, hat="turban", beard=True, staff=True, shirt=(0.45, 0.55, 0.75))
    t_give, t_read = D * 0.08, D * 0.2
    dv.act(0, t_give, staff_stand).act(t_give, t_read, hold_out).act(t_read, D, staff_stand)
    imam.act(0, t_give + 0.6, STAND).act(t_give + 0.6, t_read, hold_out).act(t_read, D, read_book)
    dv.bake(ctx["frames"])
    imam.bake(ctx["frames"])
    bk = book(loc=(0, 0, 0), parent=dv.hand_l)
    show(bk, t_off=t_give + 1.0)
    bk2 = book(parent=imam.chest, loc=(0, -0.42, -0.25), open_=True)
    bk2.rotation_euler = (0.9, 0, 0)
    show(bk2, t_on=t_give + 1.0)
    # golden memory 1: night, flour at widow's door (x = 200)
    ox = 200
    plane(GOLD_NIGHT_GROUND, (ox, 0, 0.01), (60, 60))
    _, door, _ = house(ox, 5, color=(0.75, 0.6, 0.4))
    sphere((1, 0.95, 0.75), (ox + 20, 60, 25), 2.5, seg=16)
    t1, t2 = D * 0.32, D * 0.55
    w = Stick("wali", (ox - 8, 2), hat="cap")
    w.at(0, ox - 8, 2).at(t1 + 3, ox - 0.8, 3.0).at(t1 + 5, ox - 0.8, 3.0, 0.0).at(t2, ox + 8, 1)
    w.act(t1, t1 + 3, walk(0.8, old=True)).act(t1 + 3, t1 + 5, place_low).act(t1 + 5, t2, walk(0.8, old=True))
    w.bake(ctx["frames"])
    for i, (dx, col) in enumerate(((-0.6, (0.95, 0.9, 0.8)), (0.0, (0.9, 0.85, 0.7)), (0.55, (1, 1, 1)))):
        s_ = sack(ox + dx - 0.5, 3.25, col, 0.7 + 0.1 * (i == 0))
        show(s_, t_on=t1 + 3.5 + i * 0.3)
    # golden memory 2: gold under Yusuf's door, Yusuf jumps (x = 400)
    tx = 400
    plane(GOLD_GROUND, (tx, 0, 0.01), (80, 80))
    house(tx, 5, color=(0.9, 0.78, 0.55))
    mosque(tx + 16, 18, 0.9)
    lt = letter((tx - 0.2, 3.05, 0.03), rot=(PI / 2, 0, 0))
    show(lt, t_on=t2, t_off=D * 0.72)
    for i in range(4):
        cn = coin((tx + 0.2 + i * 0.09, 3.0, 0.03 + i * 0.016))
        cn.rotation_euler = (0, 0, 0)
        show(cn, t_on=t2, t_off=D * 0.72)
    y = Stick("yusuf", (tx - 0.2, 2.6), scale=0.62, face=PI)
    t3 = D * 0.66
    y.at(0, tx - 0.2, 3.6, 0.0).at(t3, tx - 0.2, 3.6, 0.0).at(t3 + 0.6, tx - 0.2, 2.6, 0.0)
    y.at(D * 0.85, tx - 0.2, 2.6, 0.0).at(D, tx + 9, 14)
    y.act(0, t3, STAND).act(t3, D * 0.72, bend).act(D * 0.72, D * 0.85, jump_joy).act(D * 0.85, D, walk(1.0))
    show(y.root, t_on=t3)
    show(y.shadow, t_on=t3)
    y.bake(ctx["frames"])
    yl = letter((0, 0, 0), parent=y.hand_r)
    show(yl, t_on=D * 0.72)
    c = Cam(35)
    c.shot(0, t_read, (1.5, -1.2, 1.7), (1.2, -0.8, 1.6), (-1.4, 4, 1.4), (-1.4, 3.9, 1.3))
    c.shot(t_read, t1, (-0.3, 1.4, 2.0), (-0.5, 1.8, 1.9), (-1.4, 3.0, 0.9), (-1.4, 3.0, 0.9), lens=45)
    c.shot(t1, t2, (ox - 3, -7, 2.0), (ox + 1, -6, 2.0), (ox - 3, 3, 1.0), (ox + 1, 3, 1.0), lens=35)
    c.shot(t2, D, (tx - 2.5, -2.5, 1.4), (tx + 4, -7, 2.4), (tx, 3, 0.4), (tx + 4, 6, 1.0))
    c.bake()


# ---------------------------------------------------------------- 13 roof, purse, cow
def s13_good_deeds(D, ctx):
    reset(ctx["frames"], sky=GOLD_NIGHT)
    # roof repair at night (origin)
    plane(GOLD_NIGHT_GROUND, (0, 0, 0.01), (60, 60))
    stars(60, dist=60)
    house(0, 5, w=5, color=(0.7, 0.56, 0.38))
    ladder(-1.8, 3.0, 3.3, lean=0.28)
    t1 = D * 0.33
    w = Stick("wali", (0.5, 5.2), hat="cap", face=0.0)
    w.z0 = 3.05
    w.act(0, t1, hammer)
    hm = cyl(WOOD, (0, 0, -0.1), 0.02, 0.35, rot=(PI / 2, 0, 0), parent=w.hand_r, ol=0.01)
    w.bake(ctx["frames"])
    hmr = cyl(WOOD, (-1.5, 2.4, 0.03), 0.03, 0.35, rot=(0, PI / 2, 0.4), ol=0.01)
    # purse on windowsill (x = 200)
    ox = 200
    plane(GOLD_NIGHT_GROUND, (ox, 0, 0.01), (60, 60))
    house(ox, 5, color=(0.75, 0.6, 0.4))
    purse = sphere((0.6, 0.35, 0.15), (ox + 1.25, 3.15, 1.3), 0.13, scale=(1, 1, 0.8), ol=0.015, seg=12)
    w2 = Stick("wali2", (ox + 6, 2), hat="cap")
    t2 = D * 0.62
    w2.at(t1, ox + 6, 2).at(t1 + 3, ox + 1.3, 2.6).at(t1 + 4.5, ox + 1.3, 2.6, 0.0).at(t2, ox - 7, 1.5)
    w2.act(t1, t1 + 3, walk(0.8, old=True)).act(t1 + 3, t1 + 4.5, hold_out).act(t1 + 4.5, t2, walk(0.8, old=True))
    w2.bake(ctx["frames"])
    show(purse, t_on=t1 + 4)
    # cow at the gate, morning (x = 400)
    tx = 400
    plane(GOLD_GROUND, (tx, 0, 0.01), (80, 80))
    house(tx, 6, color=(0.9, 0.78, 0.55))
    wall(tx + 4.5, 4.3, 4)
    cw = cow(tx + 3, 2.5, rot=0.2)
    note = letter((tx + 2.1, 2.1, 1.15), rot=(0, 0, 0.2))
    woman = Stick("latifa", (tx - 1, 4.0), hat="scarf", face=0.0)
    t3 = D * 0.72
    woman.at(0, tx - 1, 4.0).at(t3, tx - 1, 4.0).at(t3 + 2, tx + 0.8, 2.2).at(t3 + 2.5, tx + 0.8, 2.2, -PI / 2)
    woman.act(t3, t3 + 2, walk(0.9)).act(t3 + 2.5, D * 0.85, STAND)
    woman.act(D * 0.85, D, lambda t: dict(STAND(t), sh_l=0.95, sh_r=0.95, el_l=1.3, el_r=1.3, neck=-0.35))
    woman.bake(ctx["frames"])
    c = Cam(35)
    c.shot(0, t1, (3.5, -4, 3.2), (2.5, -3.2, 3.4), (0.3, 4.5, 3.6), (0.3, 4.5, 3.8))
    c.shot(t1, t2, (ox + 5, -5, 1.8), (ox + 2, -5, 1.8), (ox + 2, 3, 1.3), (ox, 3, 1.3))
    c.shot(t2, D, (tx - 2, -6, 2.0), (tx - 1, -4.5, 1.8), (tx + 1.5, 3, 1.1), (tx + 1.5, 2.6, 1.2))
    c.bake()
    sky_color([(0, GOLD_NIGHT), (t2 - 0.01, GOLD_NIGHT), (t2, GOLD), (D, GOLD)])
    for fc in _fcurves(bpy.context.scene.world.node_tree):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


# ---------------------------------------------------------------- 14 the stone page
def s14_stone_page(D, ctx):
    reset(ctx["frames"], sky=COLD)
    cemetery()
    imam = Stick("imam", (-1.4, 3.2), face=PI * 0.88, hat="turban", beard=True, shirt=(0.95, 0.95, 0.95))
    imam.act(0, D * 0.2, read_book).act(D * 0.2, D * 0.3, lambda t: dict(read_book(t), dz=-0.15, kn_l=0.5, kn_r=0.5))
    imam.act(D * 0.3, D, kneel)
    imam.bake(ctx["frames"])
    bk2 = book(parent=imam.chest, loc=(0, -0.42, -0.25), open_=True)
    bk2.rotation_euler = (0.9, 0, 0)
    show(bk2, t_off=D * 0.3)
    # memory: stone thrown (x = 200), golden day
    ox = 200
    plane(GOLD_GROUND, (ox, 0, 0.01), (80, 80))
    house(ox - 4, 7, color=(0.9, 0.78, 0.55))
    wall(ox + 4, 5, 6)
    t1 = D * 0.3
    w = Stick("wali", (ox - 8, 0.5), hat="cap")
    w.at(t1, ox - 8, 0.5).at(t1 + 3, ox - 1, 0.5).at(t1 + 3.2, ox - 1, 0.5, -PI / 2)
    w.act(t1, t1 + 3, walk(0.75, old=True)).act(t1 + 3.4, t1 + 6, hand_on_head)
    kid = Stick("murod", (ox + 4, 3.2), scale=0.6, face=PI / 2 + 0.3)
    kid.act(0, t1 + 2.6, mock).act(t1 + 2.6, t1 + 3.4, throw(t1 + 2.6)).act(t1 + 3.4, t1 + 6, walk(1.3, run=True))
    kid.at(0, ox + 4, 3.2, PI / 2 + 0.3).at(t1 + 3.4, ox + 4, 3.2, PI / 2 + 0.3).at(t1 + 6, ox + 9, 12)
    kid.bake(ctx["frames"])
    st = stone((ox + 3.8, 3.0, 1.0), 0.08)
    move(st, [(t1 + 2.9, (ox + 3.8, 3.0, 1.0)), (t1 + 3.15, (ox + 1.4, 1.6, 2.0)), (t1 + 3.35, (ox - 0.95, 0.5, 1.75))])
    show(st, t_on=t1 + 2.9, t_off=t1 + 3.4)
    blood = sphere((0.8, 0.05, 0.05), (0.08, -0.13, 0.1), 0.035, parent=w.head, seg=8)
    show(blood, t_on=t1 + 3.4)
    # memory: at home, thanking God (x = 400), warm interior
    tx = 400
    t2 = t1 + 6.5
    plane((0.55, 0.42, 0.3), (tx, 0, 0.01), (20, 20))
    box((0.85, 0.7, 0.5), (tx, 3, 2), (10, 0.3, 4), ol=None)
    box((1, 0.92, 0.7), (tx + 1.8, 2.84, 2.3), (1.0, 0.05, 1.0), ol=0.03)
    mat_rug(tx, 0.6)
    w2 = Stick("wali2", (tx, 0.6), face=0.0, hat="cap")
    w2.act(0, D, thanks)
    w2.bake(ctx["frames"])
    sphere((0.8, 0.05, 0.05), (0.08, -0.13, 0.1), 0.035, parent=w2.head, seg=8)
    w.bake(ctx["frames"])
    c = Cam(40)
    c.shot(0, t1, (1.6, 0.0, 1.9), (1.3, 0.4, 1.8), (-1.4, 3.2, 1.3), (-1.4, 3.2, 1.0))
    c.shot(t1, t2, (ox - 1, -8, 2.2), (ox, -7, 2.0), (ox - 1, 1, 1.3), (ox, 1.5, 1.3))
    c.shot(t2, D, (tx, -4.5, 1.5), (tx, -2.8, 1.2), (tx, 0.6, 1.0), (tx, 0.6, 1.1))
    c.bake()


# ---------------------------------------------------------------- 15 dervish speaks, village weeps
def s15_dervish_speech(D, ctx):
    reset(ctx["frames"], sky=COLD)
    sky_color([(0, COLD), (D, (0.7, 0.66, 0.6))])
    cemetery()
    ppl = mourners(D, ctx)
    for nm, p in ppl.items():
        p.act(0, D * 0.55, sad_head).act(D * 0.55, D, cry)
        p.bake(ctx["frames"])
    dv = Stick("dervish", (-1.5, 4.5), face=0.0, hat="turban", beard=True, staff=True, shirt=(0.45, 0.55, 0.75))
    t_leave = D * 0.5
    dv.act(0, t_leave, dervish_speak).act(t_leave, D, staff_walk(0.6))
    dv.at(0, -1.5, 4.5, 0.0).at(t_leave, -1.5, 4.5, 0.0).at(t_leave + 1, -1.5, 4.6).at(D, -4, 30)
    dv.bake(ctx["frames"])
    # villagers arrive and weep
    rnd = random.Random(11)
    hats = ["cap", "scarf", "turban", None, "scarf", "cap", "straw", "scarf", "cap", "turban", "scarf", "cap"]
    for i in range(12):
        a = -0.9 + i * 0.16
        x, y = 6.5 * math.sin(a), -6.5 * math.cos(a) + 1
        sc = 0.62 if i % 4 == 3 else 1.0
        v = Stick(f"vil{i}", (x * 3, y - 10), scale=sc, hat=hats[i])
        t0 = D * 0.55 + rnd.uniform(0, 3)
        v.at(0, x * 3, y - 14).at(t0, x * 3, y - 14).at(t0 + 5, x, y).at(t0 + 5.5, x, y, math.atan2(-x, y))
        v.act(t0, t0 + 5, walk(0.9)).act(t0 + 5.5, D, cry)
        v.bake(ctx["frames"])
    c = Cam(40)
    c.shot(0, D * 0.3, (-2.9, 2.5, 1.45), (-2.7, 2.9, 1.45), (-1.5, 4.5, 1.7), (-1.5, 4.5, 1.8))
    c.shot(D * 0.3, D * 0.55, (-4.2, 0.6, 1.5), (-3.9, 1.0, 1.5), (-1.5, 4.5, 1.6), (-1.5, 4.5, 1.7))
    c.shot(D * 0.55, D * 0.8, (0, -6, 2.0), (0, -9, 3.0), (-2, 10, 1.5), (-3, 20, 1.5))
    c.shot(D * 0.8, D, (0, -16, 6), (0, -22, 9), (0, 0, 0.8), (0, 2, 0.5))
    c.bake()


# ---------------------------------------------------------------- 16 the rose
def s16_rose(D, ctx):
    reset(ctx["frames"], sky=GOLD)
    plane(GOLD_GROUND, (0, 0, 0.01), (80, 80))
    house(0, 5, broken=True, door_open=0.3, crooked=0.04, color=(0.85, 0.7, 0.5))
    w = Stick("wali", (1.6, 2.6), face=0.0, hat="cap")
    t1 = D * 0.38
    w.act(0, D * 0.12, sit_floor).act(D * 0.12, t1, lambda t: dict(sit_floor(t), neck=0.5, spine=0.35))
    w.bake(ctx["frames"])
    sb = Stick("small", (8, 1), scale=0.5, shirt=(0.85, 0.1, 0.1))
    sb.at(0, 8, 1).at(D * 0.08, 2.6, 1.6).at(D * 0.09, 2.6, 1.6, PI * 1.6).at(D * 0.3, 2.6, 1.6, PI * 1.6)
    sb.at(t1, 9, 0)
    sb.act(0, D * 0.08, walk(1.2)).act(D * 0.09, D * 0.3, ask).act(D * 0.3, t1, walk(1.0))
    sb.bake(ctx["frames"])
    # night: rose on the doorstep (x = 200)
    ox = 200
    t2 = D * 0.62
    plane(NIGHT_GROUND, (ox, 0, 0.01), (60, 60))
    house(ox, 5, broken=True, door_open=0.0, crooked=0.04, color=(0.45, 0.42, 0.5))
    sphere((1, 0.97, 0.85), (ox + 15, 50, 22), 2.4, seg=16)
    stars(80, seed=4, dist=60)
    r = rose((ox - 0.1, 3.0, 0.02))
    r.rotation_euler = (PI / 2 - 0.2, 0, 0.6)
    # morning: Wali at rest with the dry rose (x = 400), then pull back over the village
    tx = 400
    plane((0.5, 0.4, 0.3), (tx, 0, 0.01), (14, 14))
    mat_rug(tx, 0.2, rot=PI / 2)
    w2 = Stick("wali2", (tx - 0.2, 0.2), face=-PI / 2, hat="cap")
    w2.act(0, D, lie(False))
    w2.bake(ctx["frames"])
    rr = rose((0, 0, -0.02), parent=w2.hand_l, dry=True)
    vx = 600
    rnd = random.Random(3)
    plane(SAND, (vx, 0, 0.01), (300, 300))
    for i in range(12):
        house(vx + rnd.uniform(-25, 25), rnd.uniform(4, 35), rot=rnd.uniform(-0.2, 0.2))
        tree(vx + rnd.uniform(-30, 30), rnd.uniform(6, 40), rnd.uniform(4, 7))
    sun((vx - 20, 150, 8), 9, (1, 0.8, 0.5))
    petal = sphere((0.6, 0.15, 0.15), (vx, -6, 3), 0.15, scale=(1, 0.3, 0.7), seg=8)
    t3 = D * 0.8
    move(petal, [(t3, (vx - 1, -8, 4)), (D, (vx + 6, 10, 14))])
    c = Cam(35)
    c.shot(0, t1, (-2, -5, 1.6), (-1, -4.2, 1.4), (2, 2.4, 0.8), (2, 2.2, 0.7))
    c.shot(t1, t2, (ox - 0.1, 0.4, 0.5), (ox - 0.1, 1.6, 0.35), (ox - 0.1, 3.0, 0.1), (ox - 0.1, 3.0, 0.08), lens=50)
    c.shot(t2, t3, (tx + 0.3, -1.3, 0.8), (tx + 0.1, -2.0, 1.7), (tx + 0.2, 0.2, 0.25), (tx + 0.1, 0.2, 0.3), lens=40)
    c.shot(t3, D, (vx, -9, 4), (vx, -30, 18), (vx, 0, 3), (vx, 20, 4), lens=35)
    c.bake()
    sky_color([(0, GOLD), (t1, GOLD), (t1 + 0.01, NIGHT), (t2, NIGHT), (t2 + 0.01, (0.95, 0.7, 0.55)), (D, (0.95, 0.8, 0.65))])
    for fc in _fcurves(bpy.context.scene.world.node_tree):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT" if k.co.x < f(t2) + 5 else "BEZIER"


BUILDERS = {k: v for k, v in globals().items() if k.startswith("s") and k[1:3].isdigit()}
