"""The boss's shiny new car: round, cherry red, cream roof.  car(hole): front = +y, wheels on z = 0, middle at the origin.  hole: his shape is missing in the roof."""
import math, random, sys
sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/car", "/home/claude/jet/art", "/home/claude/jet/world"]
import bpy
import numpy as np
import cv2
from kit3d import *
class MP:
    def __init__(self, P): self.P = np.asarray(P, np.float32).reshape(-1, 1, 2)
    def contains_point(self, q): return cv2.pointPolygonTest(self.P, (float(q[0]), float(q[1])), False) > 0
    def contains_points(self, Q): return np.array([self.contains_point(q) for q in Q])


T8 = "/home/claude/jet/bridge/tex/"
H2 = [(0, 1.42), (-.30, 1.40), (-.46, 1.20), (-.47, .96), (-.38, .76), (-.62, .74), (-.92, 1.00), (-1.20, 1.36), (-1.46, 1.46), (-1.58, 1.26), (-1.40, .98), (-1.10, .50), (-.84, .12), (-.70, -.30), (-.80, -.66), (-.98, -.96), (-1.26, -1.00), (-1.32, -1.18), (-1.14, -1.32), (-.78, -1.28), (-.50, -.90), (-.20, -.58)]
SHAPE = np.array(H2 + [(-x, y) for x, y in H2[::-1][:-1]]) * .44


def mats():
    return dict(red=surf("k_red", "#d8101c", .16, coat=1.0, dirt=.02, var=.02, coat_rough=.03), cream=surf("k_cream", "#fff3d6", .18, coat=1.0, dirt=.02, var=.02, coat_rough=.03), chrome=surf("k_chr", "#eef2f6", .08, metal=1.0, dirt=.02, var=0), rub=surf("k_rub", "#1b1c1f", .75, dirt=.15, var=.05), glass=surf("k_gls", "#16242e", .04, coat=1.0, dirt=0, var=0, spec=.9), lamp=glow("k_lamp", "#fff6dc", 3.2), lred=glow("k_lr", "#ff1a10", 3.0), dark=surf("k_dark", "#101114", .8, dirt=0, var=0), white=surf("k_wht", "#f6f4ee", .5, dirt=.03), seat=surf("k_seat", "#c9772e", .5, dirt=.08, var=.06), torn=surf("k_torn", "#dfe3e8", .3, metal=.9, dirt=.1))


def ring(hx, y0, y1, z, n=72, p=4.0):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); c, s = np.cos(t), np.sin(t); return np.stack([hx * np.sign(c) * np.abs(c) ** (2 / p), (y0 + y1) / 2 + (y1 - y0) / 2 * np.sign(s) * np.abs(s) ** (2 / p), np.full(n, z)], 1)


def car(hole=False):
    M = mats(); before = set(bpy.data.objects); LN = 2.15
    # body: round sections along the car
    ys = LN * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 46)); R = []
    for y in ys:
        u = abs(y) / LN; e = max(.02, (1 - u ** 5)) ** .42; w = .98 * e * (1 - .05 * u * u); top = (1.02 - .16 * max(0, (y - .9) / 1.25) ** 1.6 - .12 * max(0, (-y - 1.1) / 1.05) ** 1.8); hh = (top - .26) / 2 * (.35 + .65 * e); zc = .26 + (top - .26) * .48; t = np.linspace(0, 2 * math.pi, 40, endpoint=False); c, s = np.cos(t), np.sin(t); R.append(np.stack([w * np.sign(c) * np.abs(c) ** .55, np.full(40, y), zc + hh * np.sign(s) * np.abs(s) ** .62], 1))
    rows_mesh(np.array(R), "kbody", [M["red"]], smooth=60); mesh("cap0", R[0], [tuple(range(40))], M["red"]); mesh("cap1", R[-1], [tuple(range(39, -1, -1))], M["red"])
    # cabin: red foot, glass, cream pillars and roof
    N = 120; prof = [(.90, .82, -1.42, .98), (1.03, .80, -1.38, .90), (1.05, .795, -1.37, .88), (1.50, .70, -1.14, .50), (1.52, .70, -1.13, .49), (1.62, .665, -1.06, .42), (1.675, .60, -.97, .33)]; C = np.array([ring(hx, a, b, z, N) for z, hx, a, b in prof]); pil = [6, 24, 36, 54, 66, 84, 96, 114]

    def mi(i, j): return 0 if i < 2 else (2 if min(min(abs(j - p), N - abs(j - p)) for p in (9, 30, 51, 69, 90, 111)) <= 2 else 1) if i == 2 else 2
    rows_mesh(C, "kcab", [M["red"], M["glass"], M["cream"]], mi, smooth=55)
    cy = (-.97 + .33) / 2; m = 90; rr = np.linspace(1, 0.0, m); top = []
    for q in rr: P = ring(.60 * q, cy - .65 * q, cy + .65 * q, 0, N); P[:, 2] = 1.675 + .055 * (1 - q ** 2); top.append(P)
    top = np.array(top); shp = SHAPE[:, ::-1] * [1, -1] * [1.0, 1.0]; pth = MP(np.stack([SHAPE[:, 0] * .98, SHAPE[:, 1] * 1.0 + cy], 1))
    from land import grid
    mid = (top[:-1] + top[1:]) / 2; mid = (mid + np.roll(mid, -1, 1)) / 2; drop = pth.contains_points(mid[..., :2].reshape(-1, 2)).reshape(m - 1, N) if hole else None
    grid("kroof", top, M["cream"], closed=True, drop=drop, flip=False)
    if hole:
        r = random.Random(4); s = np.stack([SHAPE[:, 0] * .98, SHAPE[:, 1] + cy], 1); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.vstack([s, s[:1]]), axis=0).T))]); S_ = np.vstack([s, s[:1]]); n = 46; q = np.linspace(0, d[-1], n + 1); px, py = np.interp(q, d, S_[:, 0]), np.interp(q, d, S_[:, 1])
        for i in range(n): a, b = Vector((px[i], py[i], 1.715)), Vector((px[i + 1], py[i + 1], 1.715)); t = (b - a).normalized(); o = Vector((t.y, -t.x, 0)); o = o if not pth.contains_point(((a + b) / 2 + o * .03)[:2]) else -o; c = (a + b) / 2 + o * r.uniform(.03, .08) + Vector((0, 0, r.uniform(.03, .09))); mesh("torn", [a, b, c], [(0, 1, 2), (2, 1, 0)], M["cream"] if i % 2 else M["torn"])
    box((1.2, 1.9, .5), (0, -.2, .80), mat=M["dark"], bevel=.05); [box((.5, .16, .55), (x, -.55, 1.15), (-10, 0, 0), M["seat"], .05) for x in (-.33, .33)]
    # wheels, arches, lamps, bumpers, plate
    for sx in (-1, 1):
        for y in (-1.28, 1.30):
            cyl(.44, .10, (sx * .935, y, .40), (0, 90, 0), M["dark"], n=40, bevel=.02); cyl(.365, .24, (sx * .93, y, .365), (0, 90, 0), M["rub"], n=44, bevel=.05, seg=3); cyl(.27, .02, (sx * 1.052, y, .365), (0, 90, 0), M["white"], n=40); cyl(.20, .05, (sx * 1.06, y, .365), (0, 90, 0), M["chrome"], n=36, bevel=.02, seg=3); tube([(sx * .985, y + .465 * math.cos(t), .40 + .465 * math.sin(t)) for t in np.linspace(-.2, math.pi + .2, 18)], .022, M["chrome"], res=4)
        yl = 1.93; ball(.20, (sx * .60, yl - .02, .80), M["chrome"], seg=28, scale=(1, .8, 1)); ball(.165, (sx * .60, yl + .06, .80), M["lamp"], seg=26, scale=(1, .75, 1)); cyl(.09, .06, (sx * .64, -2.02, .74), (90, 0, 0), M["lred"], n=24, bevel=.02); cyl(.115, .04, (sx * .64, -2.01, .74), (90, 0, 0), M["chrome"], n=24, bevel=.01)
        rod((sx * .84, .74, 1.06), (sx * 1.06, .80, 1.10), .018, M["chrome"]); ball(.10, (sx * 1.10, .80, 1.13), M["chrome"], seg=18, scale=(1, .55, .8)); rod((sx * .97, .30, .93), (sx * .97, .52, .93), .022, M["chrome"]); tube([(sx * .985 * (1 - .05 * (abs(y) / LN) ** 2) * max(.02, 1 - (abs(y) / LN) ** 5) ** .42, y, .66) for y in np.linspace(-1.75, 1.75, 24)], .016, M["chrome"], res=3)
    for y, s in ((2.14, 1), (-2.14, -1)): tube([(x, y + s * .10 - s * .28 * (abs(x) / .95) ** 3, .44) for x in np.linspace(-.98, .98, 20)], .065, M["chrome"], res=6); [ball(.10, (x, y + s * .12, .48), M["chrome"], seg=16, scale=(.7, .7, 1.3)) for x in (-.45, .45)]
    for i in range(5): box((.62 - .05 * i, .03, .022), (0, 2.13 - .012 * i, .60 + .045 * i), mat=M["chrome"], bevel=.005)
    quad(.72, .183, (0, 2.262, .36), (0, 0, 180), picture("g_plate", T8 + "g_plate.png", .4, alpha=True)); quad(.72, .183, (0, -2.262, .36), (0, 0, 0), picture("g_plate", T8 + "g_plate.png", .4, alpha=True))
    e = bpy.data.objects.new("kcar", None); bpy.context.scene.collection.objects.link(e)
    for o in bpy.data.objects:
        if o not in before and o is not e and o.parent is None: o.parent = e
    return e
