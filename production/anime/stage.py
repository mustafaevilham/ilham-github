"""Stage: a painted location picture as the backdrop, with a Blender camera matched to it.

The base camera sits at (0, 0, h) looking level along +Y. Its horizon is put where the
picture's horizon is (lens shift), and h is chosen so that people come out the right size
next to the picture's doors and walls. Any point of the picture's ground can then be found
in 3D with ground(u, v) (u, v: fractions of the picture's width/height from top-left).

A shot can frame only part of the picture (window cx, cy, zoom; animated): the Blender camera
gets a longer lens and a shift, and the backdrop is cropped the same way by ffmpeg, so the
3D characters stay locked to the picture while the "camera" pushes in or pans.
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LOC_DIR = os.path.join(HERE, '..', 'locations')

L0 = 30.0          # base lens (mm, 36 mm sensor width)

# name: (file, horizon v, camera height m, key light direction, character tint)
LOCATIONS = {
    'L1': ('L1_study.jpg', 0.46, 1.70, (-0.6, -0.3, 0.6), (1.00, 0.86, 0.66)),
    'L2': ('L2_village.jpg', 0.55, 2.80, (0.45, 0.55, 0.70), (1.00, 0.92, 0.82)),
    'L3': ('L3_wali_house.jpg', 0.40, 3.40, (-0.5, 0.3, 0.75), (1.00, 0.95, 0.86)),
    'L4': ('L4_wali_room.jpg', 0.42, 1.90, (-0.2, 0.6, 0.75), (0.95, 0.85, 0.70)),
    'L5': ('L5_mosque.jpg', 0.47, 1.80, (0.5, 0.5, 0.7), (0.98, 0.86, 0.70)),
    'L6': ('L6_bazaar.jpg', 0.55, 2.20, (0.6, 0.3, 0.75), (1.00, 0.95, 0.85)),
    'L7': ('L7_cemetery.jpg', 0.52, 2.40, (0.3, 0.4, 0.8), (0.92, 0.92, 0.95)),
    'L8': ('L8_dervish_hut.jpg', 0.54, 2.60, (0.5, 0.5, 0.7), (1.00, 0.92, 0.82)),
    'L9': ('L9_night_lane.jpg', 0.68, 1.60, (0.3, 0.6, 0.7), (0.55, 0.62, 0.90)),
}
# variants of a picture (same camera): the open grave without tools, the filled grave,
# the hut without the painted bread
LOCATIONS['L7o'] = ('L7_cemetery_open.jpg',) + LOCATIONS['L7'][1:]
LOCATIONS['L7f'] = ('L7_cemetery_filled.jpg',) + LOCATIONS['L7'][1:]
LOCATIONS['L8n'] = ('L8_dervish_hut_nobread.jpg',) + LOCATIONS['L8'][1:]


# where people can stand in each picture (u, v polygon): the lane, the yard - not the
# porches, roofs, stairs, stalls or walls. Points outside are moved onto the nearest edge.
WALKABLE = {
    'L2': [(0.50, 0.62), (0.56, 0.62), (0.63, 0.70), (0.645, 0.80), (0.76, 0.92), (0.80, 1.0),
           (0.33, 1.0), (0.41, 0.90), (0.47, 0.80), (0.47, 0.70)],
    'L3': [(0.05, 0.72), (0.33, 0.72), (0.33, 0.805), (0.75, 0.805), (0.76, 0.72), (0.95, 0.75),
           (0.80, 1.0), (0.05, 1.0)],
    'L5': [(0.03, 0.72), (0.97, 0.72), (1.0, 1.0), (0.0, 1.0)],
    'L6': [(0.62, 0.66), (0.69, 0.66), (0.71, 0.72), (0.72, 0.80), (0.77, 0.86), (0.80, 1.0),
           (0.47, 1.0), (0.50, 0.90), (0.55, 0.84), (0.61, 0.78), (0.615, 0.70)],   # path only
    'L9': [(0.42, 0.70), (0.58, 0.70), (0.72, 0.80), (0.88, 0.92), (0.90, 1.0), (0.10, 1.0),
           (0.20, 0.84), (0.30, 0.78)],
}


def _inside(pt, poly):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def _nearest_on(pt, poly, inset=0.004):
    best, bd = None, 9.0
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / max(1e-9, dx * dx + dy * dy)))
        q = (x1 + t * dx, y1 + t * dy)
        d = (q[0] - pt[0]) ** 2 + (q[1] - pt[1]) ** 2
        if d < bd:
            bd, best = d, q
    # nudge a little inside
    vx, vy = cx - best[0], cy - best[1]
    n = max(1e-9, (vx * vx + vy * vy) ** 0.5)
    return (best[0] + inset * vx / n, best[1] + inset * vy / n)


def plate_path(loc):
    return os.path.join(LOC_DIR, LOCATIONS[loc][0])


class Stage:
    def __init__(self, loc, W=1920, H=1080):
        self.loc = loc
        f, self.hz, self.h, self.key, self.tint = LOCATIONS[loc]
        self.W, self.H = W, H
        self.aspect = H / W
        self.s0 = (self.hz - 0.5) * self.aspect     # base lens shift (width units)

    def walkable(self, u, v):
        """(u, v) moved onto the ground people can stand on, if it is not already."""
        poly = WALKABLE.get(self.loc)
        if poly and not _inside((u, v), poly):
            nu, nv = _nearest_on((u, v), poly)
            print(f'walkable: {self.loc} ({u:.3f}, {v:.3f}) -> ({nu:.3f}, {nv:.3f})', flush=True)
            return nu, nv
        return u, v

    def ground(self, u, v, z=0.0):
        """3D point on the ground (or at height z) seen at picture fraction (u, v)."""
        x = (u - 0.5) * 36.0
        y = ((0.5 - v) * self.aspect + self.s0) * 36.0
        if y >= -1e-6:
            raise ValueError(f'({u}, {v}) is at or above the horizon {self.hz}')
        t = (self.h - z) / (-y)
        return (x * t, L0 * t, z)

    def camera_for(self, cx, cy, zoom):
        """lens, shift_x, shift_y that frame the window centred at (cx, cy), 1/zoom wide."""
        sx = zoom * (cx - 0.5)
        sy = zoom * (self.s0 + (0.5 - cy) * self.aspect)
        return L0 * zoom, sx, sy

    def screen(self, p):
        """Picture fraction (u, v) of a 3D point (for checks)."""
        x, y, z = p
        u = 0.5 + (x / y) * L0 / 36.0
        yy = (z - self.h) / y * L0 / 36.0       # width units above the axis
        v = 0.5 - (yy - self.s0) / self.aspect
        return u, v
