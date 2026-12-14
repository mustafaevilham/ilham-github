"""Character specs (colours are sRGB, picked from the Flow character sheets).

Keys used by character.Character: height, head (head size factor), eye_size, eye_open, skin,
hair, hair_style (short|messy|curly|braids), beard (length, 0 = none), beard_w, beard_color,
hat (turban|doppi|skullcap|cone|fur|scarf|None), hat_color, glasses, blind, coat, coat_len
(m, hem height), sleeves, under (torso/arms), trousers, shirt (collar), belt, boots,
boot_shaft, stoop, build, brow, brow_thick, brow_angle, iris, lash.
"""

SKIN = (0.80, 0.58, 0.44)
SKIN_LIGHT = (0.86, 0.66, 0.53)
SKIN_DARK = (0.70, 0.48, 0.34)

NARRATOR = dict(name='narrator', height=1.72, skin=SKIN, hair=(0.13, 0.11, 0.10),
                beard=0.25, beard_w=0.55, beard_color=(0.40, 0.38, 0.37), hat='doppi',
                hat_color=(0.10, 0.10, 0.11), coat=(0.17, 0.36, 0.25), coat_len=0.45,
                under=(0.93, 0.92, 0.88), trousers=(0.12, 0.12, 0.13), shirt=(0.95, 0.94, 0.90),
                belt=(0.45, 0.32, 0.20), boots=(0.10, 0.08, 0.07), brow=(0.12, 0.10, 0.09),
                brow_thick=1.3, brow_angle=2, iris=(0.36, 0.24, 0.15))

WALI = dict(name='wali', height=1.66, skin=(0.80, 0.56, 0.42), hair=(0.84, 0.84, 0.82),
            beard=1.0, hat='turban', hat_color=(0.88, 0.84, 0.74), coat=(0.42, 0.31, 0.22),
            under=(0.32, 0.27, 0.21), belt=(0.80, 0.72, 0.56), boots=(0.17, 0.12, 0.09),
            stoop=0.12, eye_open=0.8, brow_angle=-16, brow=(0.66, 0.66, 0.64), brow_thick=1.8,
            iris=(0.42, 0.44, 0.46))

IMAM = dict(name='imam', height=1.70, skin=SKIN_LIGHT, hair=(0.95, 0.95, 0.93), beard=0.55,
            beard_w=0.85, hat='turban', hat_color=(0.97, 0.97, 0.95), coat=(0.20, 0.24, 0.36),
            coat_len=0.10, under=(0.20, 0.24, 0.36), shirt=(0.20, 0.24, 0.36),
            boots=(0.10, 0.08, 0.07), glasses=True, brow=(0.92, 0.92, 0.90), brow_thick=1.4,
            brow_angle=4, iris=(0.38, 0.27, 0.18), build=1.05, eye_open=0.9)

DERVISH = dict(name='dervish', height=1.68, skin=(0.84, 0.66, 0.55), hair=(0.97, 0.97, 0.96),
               beard=1.7, beard_w=0.9, hat='cone', hat_color=(0.72, 0.62, 0.46),
               coat=(0.55, 0.32, 0.26), coat_len=0.14, under=(0.62, 0.55, 0.42),
               belt=(0.55, 0.45, 0.30), boots=(0.30, 0.24, 0.18), boot_shaft=False, blind=True,
               iris=(0.86, 0.87, 0.88), stoop=0.16, brow=(0.97, 0.97, 0.96), brow_thick=1.8,
               brow_angle=-4, eye_open=0.7, build=0.9)

SHEPHERD = dict(name='shepherd', height=1.40, head=1.17, eye_size=1.22, skin=(0.76, 0.52, 0.38),
                hair=(0.07, 0.05, 0.05), hair_style='curly', hat='skullcap',
                hat_color=(0.62, 0.12, 0.12), coat=(0.42, 0.30, 0.19), coat_len=0.82,
                sleeves=False, under=(0.92, 0.88, 0.78), trousers=(0.12, 0.12, 0.13),
                boots=(0.45, 0.30, 0.18), boot_shaft=False, brow=(0.07, 0.05, 0.05),
                brow_thick=1.2, iris=(0.30, 0.20, 0.12))

ROSE_BOY = dict(name='roseboy', height=1.12, head=1.32, eye_size=1.4, skin=(0.90, 0.72, 0.60),
                hair=(0.06, 0.05, 0.05), hair_style='messy', coat=(0.36, 0.58, 0.33),
                coat_len=0.60, under=(0.36, 0.58, 0.33), trousers=(0.12, 0.12, 0.13),
                boots=(0.50, 0.33, 0.20), boot_shaft=False, brow=(0.06, 0.05, 0.05),
                iris=(0.20, 0.14, 0.10))

MUROD = dict(name='murod', height=1.42, head=1.15, eye_size=1.15, skin=(0.76, 0.52, 0.38),
             hair=(0.06, 0.05, 0.05), hair_style='messy', coat=(0.86, 0.48, 0.28),
             coat_len=0.84, under=(0.86, 0.48, 0.28), trousers=(0.26, 0.25, 0.25),
             boots=(0.76, 0.52, 0.38), boot_shaft=False, brow=(0.06, 0.05, 0.05),
             brow_angle=-14, iris=(0.30, 0.20, 0.12))

WIDOW = dict(name='widow', height=1.60, skin=SKIN_LIGHT, hat='scarf', hat_color=(0.48, 0.37, 0.28),
             scarf_knot=True, coat=(0.48, 0.18, 0.19), coat_len=0.10, under=(0.48, 0.18, 0.19),
             boots=(0.22, 0.16, 0.12), boot_shaft=False, eye_size=1.1, lash=1.6,
             brow=(0.20, 0.15, 0.12), brow_thick=0.8, brow_angle=4, iris=(0.33, 0.22, 0.14),
             build=0.9)

WIDOW_GIRL = dict(name='widowgirl', height=1.05, head=1.33, eye_size=1.4, skin=SKIN_LIGHT,
                  hair=(0.06, 0.05, 0.05), hair_style='braids', coat=(0.30, 0.42, 0.62),
                  coat_len=0.12, under=(0.30, 0.42, 0.62), boots=(0.35, 0.22, 0.15),
                  boot_shaft=False, lash=1.6, brow=(0.06, 0.05, 0.05), brow_thick=0.8)

WIDOW_BOY = dict(name='widowboy', height=1.18, head=1.3, eye_size=1.3, skin=SKIN_LIGHT,
                 hair=(0.06, 0.05, 0.05), hair_style='messy', coat=(0.40, 0.50, 0.33),
                 coat_len=0.62, under=(0.40, 0.50, 0.33), trousers=(0.20, 0.20, 0.22),
                 boots=(0.35, 0.22, 0.15), boot_shaft=False, brow=(0.06, 0.05, 0.05))

YUSUF = dict(name='yusuf', height=1.38, head=1.18, eye_size=1.2, skin=SKIN,
             hair=(0.06, 0.05, 0.05), hair_style='short', coat=(0.38, 0.48, 0.62),
             coat_len=0.82, under=(0.38, 0.48, 0.62), trousers=(0.15, 0.15, 0.17),
             boots=(0.18, 0.13, 0.10), brow=(0.06, 0.05, 0.05), iris=(0.25, 0.17, 0.11))

YUSUF_ADULT = dict(name='yusufadult', height=1.76, skin=SKIN, hair=(0.08, 0.07, 0.06),
                   beard=0.3, beard_w=0.62, hat='turban', hat_color=(0.96, 0.96, 0.94),
                   coat=(0.93, 0.92, 0.88), coat_len=0.12, under=(0.93, 0.92, 0.88),
                   boots=(0.30, 0.22, 0.15), brow=(0.08, 0.07, 0.06), brow_thick=1.2,
                   iris=(0.25, 0.17, 0.11))

LATIFA = dict(name='latifa', height=1.55, skin=(0.84, 0.66, 0.54), hat='scarf',
              hat_color=(0.92, 0.92, 0.90), coat=(0.42, 0.56, 0.72), coat_len=0.10,
              under=(0.42, 0.56, 0.72), boots=(0.20, 0.18, 0.17), boot_shaft=False,
              stoop=0.06, eye_open=0.8, lash=1.3, brow=(0.72, 0.70, 0.68), brow_thick=0.8,
              brow_angle=6, iris=(0.33, 0.22, 0.14))

TRAVELER1 = dict(name='traveler1', height=1.74, skin=SKIN_DARK, hair=(0.10, 0.08, 0.07),
                 beard=0.45, beard_w=0.85, beard_color=(0.12, 0.10, 0.09), hat='turban',
                 hat_color=(0.55, 0.56, 0.58), coat=(0.55, 0.56, 0.54), coat_len=0.30,
                 under=(0.40, 0.40, 0.40), belt=(0.70, 0.66, 0.58), boots=(0.14, 0.11, 0.09),
                 brow=(0.10, 0.08, 0.07), brow_thick=1.4)

TRAVELER2 = dict(name='traveler2', height=1.72, skin=SKIN, hair=(0.10, 0.08, 0.07),
                 beard=0.12, beard_w=0.5, beard_color=(0.12, 0.10, 0.09), hat='fur',
                 hat_color=(0.40, 0.28, 0.18), fur=(0.55, 0.42, 0.28), coat=(0.45, 0.47, 0.30),
                 coat_len=0.30, under=(0.80, 0.76, 0.66), belt=(0.35, 0.25, 0.18),
                 boots=(0.30, 0.20, 0.13), brow=(0.10, 0.08, 0.07), brow_thick=1.2)


def villager(i, female=False, child=False):
    """Varied extras."""
    import random
    r = random.Random(1000 + i * 7 + (500 if female else 0) + (900 if child else 0))
    coats = [(0.30, 0.34, 0.40), (0.45, 0.35, 0.25), (0.25, 0.38, 0.30), (0.52, 0.45, 0.35),
             (0.38, 0.28, 0.32), (0.55, 0.50, 0.42), (0.28, 0.30, 0.26)]
    skins = [SKIN, SKIN_LIGHT, SKIN_DARK, (0.78, 0.55, 0.42)]
    if child:
        return dict(name=f'kid{i}', height=r.uniform(1.15, 1.40), head=1.22, eye_size=1.25,
                    skin=r.choice(skins), hair=(0.06, 0.05, 0.05), hair_style='messy',
                    coat=r.choice(coats + [(0.70, 0.40, 0.25), (0.35, 0.50, 0.65)]), coat_len=0.6,
                    trousers=(0.18, 0.18, 0.20), boots=(0.40, 0.28, 0.18), boot_shaft=False,
                    brow=(0.06, 0.05, 0.05))
    if female:
        c = r.choice([(0.48, 0.20, 0.22), (0.30, 0.40, 0.55), (0.40, 0.45, 0.32), (0.55, 0.42, 0.30)])
        return dict(name=f'woman{i}', height=r.uniform(1.55, 1.65), skin=r.choice(skins), hat='scarf',
                    hat_color=r.choice([(0.85, 0.83, 0.78), (0.50, 0.38, 0.30), (0.35, 0.30, 0.40),
                                        (0.62, 0.30, 0.28)]),
                    coat=c, coat_len=0.10, under=c, boots=(0.22, 0.16, 0.12), boot_shaft=False,
                    lash=1.5, brow=(0.15, 0.12, 0.10), brow_thick=0.8, brow_angle=4, build=0.92)
    old = r.random() < 0.4
    hair = (0.85, 0.85, 0.83) if old else (0.10, 0.08, 0.07)
    hat = r.choice(['turban', 'doppi', 'turban', 'skullcap'])
    return dict(name=f'man{i}', height=r.uniform(1.66, 1.80), skin=r.choice(skins), hair=hair,
                beard=r.choice([0.2, 0.35, 0.5, 0.8]) if r.random() < 0.8 else 0, beard_w=r.uniform(0.6, 0.95),
                hat=hat, hat_color=r.choice([(0.92, 0.90, 0.84), (0.10, 0.10, 0.11), (0.60, 0.58, 0.55),
                                             (0.45, 0.15, 0.15)]),
                coat=r.choice(coats), coat_len=r.choice([0.25, 0.32, 0.40]), under=(0.85, 0.82, 0.74),
                trousers=(0.18, 0.17, 0.17), belt=r.choice([(0.70, 0.62, 0.48), (0.40, 0.30, 0.20), None]),
                boots=(0.14, 0.11, 0.09), stoop=0.08 if old else 0.0, brow=hair, brow_thick=1.3)
