"""Set: the rocket hangar.  His rocket lies along y, nose toward the lens (-y), under a hole shaped like the boss with a fork; the big gate at the back looks out on the beach.
build() -> pick(variant), quality.   Variants (joined with '.'): waf (his) | chr (the smooth one) | chairs ; '+' behind it: the roof is still whole."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/rkt", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy, cv2
import mathutils.geometry as MG
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import town as TW
import shop4 as S4
import flo as FO
from land import grid
import rocket as RK
from rdim import *

T6 = "/home/claude/jet/rkt/tex/"
XL, XR, YB, YF = -10.5, 10.5, 13.0, -12.0
RY, RZ, BZ, FZ_ = -5.0, 9.4, 5.6, 7.4
SL = math.hypot(YB - RY, RZ - BZ); DY, DZ = (YB - RY) / SL, -(RZ - BZ) / SL
HX, HV = -1.15, 7.6                                            # middle of the hole
WY, AZ_ = -1.0, 2.15                                          # where the waffles are, height of the rocket's axis
SUNI = Vector((-.10, -.50, -.86)).normalized()
GATE = (0.0, 9.0, 5.3)
DESK = (-7.6, 1.0)


def hole_shape():
    """The boss with one arm up, holding a fork: x right, y up, metres."""
    return [(0.00, 1.42), (0.30, 1.40), (0.46, 1.20), (0.47, 0.96), (0.38, 0.74), (0.34, 0.60, "c"), (0.62, 0.72), (0.86, 1.02), (0.98, 1.30), (0.92, 1.44), (0.98, 1.58, "c"), (1.03, 1.62, "c"), (1.04, 1.98, "c"), (0.80, 2.06, "c"), (0.76, 2.72, "c"), (0.90, 2.72, "c"), (0.92, 2.26, "c"), (1.02, 2.26, "c"), (1.02, 2.72, "c"), (1.17, 2.72, "c"), (1.17, 2.26, "c"), (1.27, 2.26, "c"), (1.29, 2.72, "c"), (1.43, 2.72, "c"), (1.39, 2.06, "c"), (1.16, 1.98, "c"), (1.17, 1.62, "c"), (1.27, 1.58, "c"), (1.30, 1.42), (1.26, 1.20), (1.12, 0.78), (0.92, 0.34), (0.74, 0.02), (0.68, -0.34), (0.78, -0.66), (0.98, -0.96), (1.26, -1.00), (1.32, -1.18), (1.14, -1.30), (0.78, -1.26), (0.52, -0.90), (0.22, -0.58, "c"),
            (-0.22, -0.58, "c"), (-0.52, -0.90), (-0.78, -1.26), (-1.14, -1.30), (-1.32, -1.18), (-1.26, -1.00), (-0.98, -0.96), (-0.80, -0.66), (-0.66, -0.34), (-0.72, -0.08), (-0.86, 0.06), (-1.14, -0.02), (-1.42, -0.18), (-1.56, -0.02), (-1.46, 0.20), (-1.12, 0.42), (-0.62, 0.62), (-0.28, 0.62, "c"), (-0.36, 0.74), (-0.47, 0.96), (-0.46, 1.20), (-0.30, 1.40)]


def outline():
    import shop; shop.hole_shape = hole_shape; return shop.outline(jag=.022, n=300) * 1.10


def mats():
    m = dict(TW.mats()); m.update(wall=FO.ribs("hwall", "#f2efe6", .34, 3), blue=surf("hblue", "#2f8f96", .5, coat=.3, dirt=.12, var=.05), floor=surf("hfl", "#c9ccc8", .16, coat=.5, dirt=.18, dirt_col="#6a665e", var=.05, scale=.18, scratch=.15), roof=FO.ribs("hroof", "#e9e2d2", .42, 0, .6, .05, .04), beam=surf("hbeam", "#f4f1e8", .45, coat=.3, dirt=.10, var=.03), org=surf("horg", "#f0651c", .4, coat=.3, dirt=.12), raw=surf("hraw", "#d9dee4", .25, metal=1.0, dirt=.05), steel=surf("hste", "#c3cad2", .28, metal=1.0, dirt=.14, var=.05), yel=surf("hyel", "#ffc41f", .4, coat=.3, dirt=.12), rub=surf("hrub", "#1b1b1f", .72, dirt=.2), wood=surf("hwd", "#b98352", .5, coat=.25, dirt=.15, var=.12, bump="wood", bstr=.1)); return m


def pt(x, v, up=0.0): return (x, RY + DY * v + (-DZ) * up, RZ + DZ * v + DY * up)


def roof(m, G):
    """Sheet metal on white rafters; the back slope exists twice: with the hole and whole."""
    P = outline(); poly = np.array([(HX - a, HV - b) for a, b in P]); x0, x1 = XL - .3, XR + .3; xs = np.arange(XL + .55, XR, 1.55)
    mesh("rf", [(x0, RY, RZ), (x1, RY, RZ), (x1, YF - .4, FZ_ - .1), (x0, YF - .4, FZ_ - .1)], [(0, 1, 2, 3)], m["roof"])
    for x in xs: ibeam((x, RY, RZ - .16), (x, YF, FZ_ - .16), .14, .26, m["beam"], .02)
    ring = [Vector((x0, 0, 0)), Vector((x1, 0, 0)), Vector((x1, SL + .4, 0)), Vector((x0, SL + .4, 0))]; H = [Vector((a, b, 0)) for a, b in poly]
    for key, loops in (("roofhole", [ring, H]), ("roofwhole", [ring])):
        obs = []; tri = MG.tessellate_polygon(loops); allp = [p for l in loops for p in l]; n = len(allp); V = [pt(p[0], p[1], 0) for p in allp] + [pt(p[0], p[1], .06) for p in allp]; F = [tuple(t) for t in tri] + [tuple(i + n for i in t[::-1]) for t in tri]; obs.append(mesh("rb", V, F, m["roof"]))
        if key == "roofhole":
            nn = len(H); obs.append(mesh("rim", V, [(4 + i, 4 + (i + 1) % nn, n + 4 + (i + 1) % nn, n + 4 + i) for i in range(nn)], m["raw"])); r = random.Random(9); c = poly.mean(0)
            # torn sheet: tongues bent down along the edge
            for i in range(0, nn - 5, 5):
                a, b = poly[i], poly[i + 4]; t = b - a; L = np.linalg.norm(t) + 1e-9; t = t / L; nr = np.array([t[1], -t[0]]); q = (a + b) / 2; nr = nr if (c - q) @ nr > 0 else -nr; k = r.uniform(.05, .17); dn = r.uniform(.06, .26); obs.append(mesh("tg", [pt(a[0], a[1], .02), pt(b[0], b[1], .02), pt(b[0] + nr[0] * k * .6 - t[0] * L * .25, b[1] + nr[1] * k * .6 - t[1] * L * .25, -dn), pt(a[0] + nr[0] * k * .6 + t[0] * L * .25, a[1] + nr[1] * k * .6 + t[1] * L * .25, -dn)], [(0, 1, 2, 3), (3, 2, 1, 0)], m["raw"]))
        for x in xs:
            vs = np.linspace(.05, SL, 260); ins = np.array([cv2.pointPolygonTest(poly.astype(np.float32).reshape(-1, 1, 2), (float(x), float(v)), True) > -.10 for v in vs]) if key == "roofhole" else np.zeros(260, bool); i = 0
            while i < 260:
                if not ins[i]:
                    j = i
                    while j + 1 < 260 and not ins[j + 1]: j += 1
                    if vs[j] - vs[i] > .15: o = ibeam(pt(x, vs[i], -.16), pt(x, vs[j], -.16), .14, .26, m["beam"], .02); obs += o if isinstance(o, (list, tuple)) else [o]
                    i = j + 1
                else: i += 1
        G[key] = [o for o in obs if o is not None]
    beam((x0, RY, RZ - .24), (x1, RY, RZ - .24), .22, .34, m["org"], .02); [beam((x0, RY + DY * v, RZ + DZ * v - .34), (x1, RY + DY * v, RZ + DZ * v - .34), .12, .16, m["beam"], .01) for v in (4.2, 12.2, 16.0)]
    # open trusses at the sides
    for x in (-7.6, 7.6):
        a, b = (x, YF, FZ_ - .45), (x, YB, 5.2); beam(a, b, .14, .20, m["org"], .015)
        for k in range(12): y0, y1 = YF + 25.0 * k / 12, YF + 25.0 * (k + 1) / 12; zb = lambda y: a[2] + (b[2] - a[2]) * (y - YF) / 25; zt = lambda y: (RZ + (BZ - RZ) * (y - RY) / (YB - RY) if y > RY else RZ + (FZ_ - RZ) * (y - RY) / (YF - RY)) - .30; beam((x, y0, zb(y0)), (x, y1, zt(y1)), .08, .08, m["org"], .006); beam((x, y1, zb(y1)), (x, y1, zt(y1)), .08, .08, m["org"], .006)


def stands(m):
    """Yellow cradles that carry the rocket."""
    for y in (1.6, 5.6, 10.4):
        z0 = AZ_ - R; t = np.linspace(math.radians(200), math.radians(340), 22); rr = R + .06
        V = [(k * math.cos(a), y + d, AZ_ + k * math.sin(a)) for d in (-.22, .22) for k in (rr, rr + .22) for a in t]; n = len(t); F = []
        for i in range(n - 1): a, b, c, d = i, n + i, 2 * n + i, 3 * n + i; F += [(a, a + 1, c + 1, c), (b, d, d + 1, b + 1), (a, b, b + 1, a + 1), (c, c + 1, d + 1, d)]
        F += [(0, 2 * n, 3 * n, n), (n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1)]; mesh("sad", V, F, m["yel"], smooth=30)
        for s in (-1, 1): beam((s * 1.02, y, 1.45), (s * 1.35, y, .24), .16, .30, m["yel"], .02); [cyl(.15, .10, (s * 1.35, y + q, .15), (0, 90, 0), m["rub"], n=24, bevel=.02) for q in (-.22, .22)]
        beam((-1.4, y, .34), (1.4, y, .34), .20, .16, m["yel"], .02); beam((0, y, .34), (0, y, z0 - .1), .20, .30, m["yel"], .02)


def chair(m):
    key = ("fchair",)
    if key in TW._B: return TW._B[key]
    with Bag("fchair", False) as b:
        s = m["blue"]; w = m["steel"]; box((.44, .42, .035), (0, 0, .45), (4, 0, 0), s, .012); box((.44, .03, .28), (0, .20, .80), (-8, 0, 0), s, .012)
        for q in (-1, 1): rod((q * .22, .24, .95), (q * .22, -.20, 0), .013, w); rod((q * .22, -.16, .45), (q * .22, .24, 0), .013, w)
    TW._B[key] = b; return b


def outside(m):
    X, Y = np.meshgrid(np.linspace(-90, 90, 60), np.linspace(YB + .1, 46, 50)); grid("dune", np.stack([X, Y, -.06 - .030 * np.maximum(0, Y - 22) + .12 * np.sin(X * .31) * np.sin(Y * .4) * np.clip((Y - 17) / 5, 0, 1)], -1), FO.sand()); box((20, 9, .1), (0, YB + 4.5, -.07), mat=surf("hapr", "#b9b6ae", .7, dirt=.3, var=.1), bevel=0)
    e = FO.sea(y1=-1.0, z=0); e.rotation_euler = (0, 0, math.pi); e.location = (0, 38, -.75)
    for i, (x, y, s) in enumerate(((-6.4, 21, 1.0), (-9.8, 24, 1.15), (5.6, 20, .95), (8.8, 26, 1.1), (-3.8, 29, .85), (13, 22, 1.0), (-15, 23, 1.0))): FO.put_palm(1 + i % 3, (x, y, -.2), s, 70 * i)
    FO.tower().put((26, 95, 0), (0, 0, 30), 1.1); box((40, 24, 1.0), (22, 96, -.6), mat=surf("hpad", "#a8a49a", .8, dirt=.3), bevel=.1)


def desk(m):
    x, y = DESK; box((2.0, 1.0, .06), (x, y, .84), mat=m["wood"], bevel=.015); [box((.07, .07, .82), (x + a * .9, y + b * .42, .41), mat=m["steel"], bevel=.008) for a in (-1, 1) for b in (-1, 1)]; box((.5, .85, .45), (x + .62, y, .58), mat=m["blue"], bevel=.02)


def build(quick=False):
    m = mats(); G = {}; box((XR - XL + .8, YB - YF + .8, .2), (0, (YB + YF) / 2, -.10), mat=m["floor"], bevel=0)
    hs = lambda y: RZ + (BZ - RZ) * (y - RY) / (YB - RY) if y > RY else RZ + (FZ_ - RZ) * (y - RY) / (YF - RY)
    gx, gw, gt = GATE; S4.arch_wall(m, "x", YB + .15, XL - .3, XR + .3, lambda a: BZ + .1, [], m["wall"]) if False else None
    for a, b, z0, z1 in ((XL - .3, gx - gw / 2, 0, BZ + .2), (gx + gw / 2, XR + .3, 0, BZ + .2), (gx - gw / 2, gx + gw / 2, gt, BZ + .2)): box((b - a, .24, z1 - z0), ((a + b) / 2, YB + .12, (z0 + z1) / 2), mat=m["wall"], bevel=0)
    for s in (-1, 1): box((.26, .40, gt + .1), (gx + s * (gw / 2 + .06), YB, gt / 2), mat=m["org"], bevel=.03)
    box((gw + .4, .44, .34), (gx, YB, gt + .12), mat=m["org"], bevel=.03)
    WL = [(-8.0, 3.4, 3.9, 5.7), (-2.6, 3.4, 3.9, 5.9), (3.0, 3.4, 3.7, 5.3), (8.6, 3.4, 3.4, 4.9)]
    for x, s in ((XL - .15, 1), (XR + .15, -1)):
        S4.arch_wall(m, "y", x, YF - .3, YB + .3, hs, [(c, w, a, b + w / 2 - w / 2) for c, w, a, b in ()], m["wall"])
        for c, w, a, b in WL: quad(w, b - a, (x + s * .17, c, (a + b) / 2), (0, 0, 90 if s > 0 else -90), glow("hwin", "#dff1ff", 1.9)); [box((.06, w + .16, .10), (x + s * .19, c, z), mat=m["blue"], bevel=.01) for z in (a, b, (a + b) / 2)]; [box((.06, .08, b - a), (x + s * .19, c + q * w, (a + b) / 2), mat=m["blue"], bevel=.01) for q in (-.5, -.17, .17, .5)]
        box((.05, YB - YF, 1.25), (x + s * .17, (YB + YF) / 2, .62), mat=m["blue"], bevel=0); box((.09, YB - YF, .08), (x + s * .18, (YB + YF) / 2, 1.27), mat=m["org"], bevel=.01)
        for y in (-9.6, -5.2, .3, 5.8, 11.2): ibeam((x + s * .28, y, 0), (x + s * .28, y, hs(y) - .2), .26, .26, m["beam"], .03)
    box((XR - XL + .6, .3, FZ_ + .3), (0, YF - .15, FZ_ / 2), mat=m["wall"], bevel=0); box((XR - XL, .05, 1.25), (0, YF + .03, .62), mat=m["blue"], bevel=0)
    # lines on the floor
    for x in (-2.7, 2.7): box((.12, 24.4, .006), (x, .5, .003), mat=m["yel"], bevel=0)
    for k in range(9): box((.55, .16, .006), (-2.45 + .62 * k, -8.6, .003), (0, 0, 45), m["yel"], 0)
    roof(m, G); stands(m); outside(m); desk(m)
    P_ = lambda n, w, h, loc, rot, **k: quad(w, h, loc, rot, picture(n, T6 + n + ".png", .4, **k))
    P_("r_first", 6.2, 1.0, (XL + .24, -2.6, 3.05), (0, 0, 90), alpha=True, coat=.3); P_("r_first", 6.2, 1.0, (XR - .24, -2.6, 3.05), (0, 0, -90), alpha=True, coat=.3); P_("r_work", 3.4, .8, (-7.1, YB - .06, 4.4), (0, 0, 0), alpha=True, coat=.3)
    mx, my = -7.0, 5.6; P_("r_map", 3.4, 2.4, (mx, my, 2.15), (0, 0, 0)); box((3.55, .06, 2.55), (mx, my + .045, 2.15), mat=m["wood"], bevel=.01); [rod((mx + s * 1.5, my + .10, 0), (mx + s * 1.45, my + .06, 3.4), .05, m["steel"]) for s in (-1, 1)]
    for y in (3.4, 9.6): P_("r_poster", 1.1, 1.54, (XL + .24, y, 2.25), (0, 0, 90)); P_("r_poster", 1.1, 1.54, (XR - .24, y, 2.25), (0, 0, -90))
    B1 = PR.bench(2.4); [B1.put((s * 9.85, y, 0), (0, 0, 90 if s < 0 else -90)) for s, y in ((1, -6.8), (1, 2.6), (-1, 7.8))]; [PR.shelf(2.4, 2.6, k).put((s * 9.85, y, 0), (0, 0, 90 if s < 0 else -90)) for k, (s, y) in enumerate(((1, 6.6), (-1, 11.4), (1, -10.2)))]
    [PR.shelf(2.4, 2.6, 4 + k).put((x, YF + .45, 0), (0, 0, 180)) for k, x in enumerate((-8.6, -5.6, 5.4, 8.6))]; PR.locker(4, "teal").put((0, YF + .35, 0), (0, 0, 180)); PR.tool_chest("redm").put((-3.7, -.2, 0), (0, 0, 64)); PR.tool_chest("teal").put((4.0, 2.4, 0), (0, 0, -80)); PR.extinguisher().put((XR - .42, .3, .9), (0, 0, -90)); PR.step_ladder(1.25).put((3.6, -.6, 0), (0, 0, -70)); PR.gas_bottles().put((8.8, 10.4, 0), (0, 0, -60))
    for x, y, c in ((-9.2, -11, "redm"), (9.4, -4.4, "blue"), (9.5, -3.6, "yel"), (-5.0, 11.8, "blue"), (5.6, 12.0, "redm"), (6.4, 12.1, "yel")): PR.drum(c).put((x, y, 0), (0, 0, 33 * x))
    C = PR.crate(); [C.put((x, y, z), (0, 0, a)) for x, y, z, a in ((6.0, 9.4, 0, 8), (6.1, 9.45, .6, -10), (-4.6, 9.4, 0, 5), (-9.6, -4.4, 0, 90), (-9.6, -4.3, .6, 78), (4.2, 5.0, 0, 20))]; L = PR.pendant(); [L.put((x, y, 5.6)) for x, y in ((-5.0, -3.0), (5.0, -3.0), (-5.0, 3.6), (5.0, 3.6), (-5.0, -8.6), (5.0, -8.6), (-5.0, 9.6), (5.0, 9.6))]
    S4.tires(m, (4.6, 11.2, 0), 3)
    # a heap of finished waffles waiting on a trolley
    wm = RK.mats()

    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    def lay(e): e.rotation_mode = "XYZ"; e.rotation_euler = (math.pi / 2, 0, 0); e.location = (0, WY + ZW, AZ_)          # +z -> -y
    add("waf", lambda: lay(RK.his(True, True, "open", "fold"))); add("chr", lambda: lay(RK.smooth()))
    def rows():
        c = chair(m)
        for j in range(4):
            for i in range(5): c.put((4.0 + 1.05 * j, -9.2 + .78 * i, 0), (0, 0, -90))
    add("chairs", rows)
    # light
    FO.sky(); sun(SUNI, 9.0, "#ffe9c2", .6); area((-4.6, -10.4, 5.6), (-.6, -2.2, 1.4), 4.2, 420, "#fff1de"); area((4.8, -9.6, 5.6), (0, -2.0, 1.4), 3.6, 270, "#ffeeda"); area((-8.8, -1.0, 4.8), (-4.0, 1.0, 1.4), 3.0, 230, "#eef6ff"); area((8.8, 2.0, 4.8), (3.0, 1.0, 1.4), 3.0, 230, "#eef6ff"); area((0, YB + 1.2, 3.4), (0, 0, 1.6), 6.0, 420, "#e8f4ff"); area((-5.0, 2.6, 5.2), (-6.8, 5.6, 1.9), 2.0, 90, "#fff0dc"); area((0, 7.0, 5.2), (0, 3, 1.5), 5.0, 180, "#fff4e4")

    def pick(v):
        whole = v.endswith("+"); v = v.rstrip("+").split(".")
        for k, o in G.items():
            on = (k == "roofwhole") == whole if k in ("roofhole", "roofwhole") else k in v
            for e in o: e.hide_render = not on
    return pick, dict(bounces=6, diffuse=4, glossy=4, thr=.05, spp=12)


def save_hole():
    P = outline(); D = [pt(HX - a, HV - b) for a, b in P]; np.save(T6 + "hole.npy", np.array(D))


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; save_hole(); reset(); t = time.time(); pick, q = build(); print("built %.1f" % (time.time() - t), flush=True)
    C = {"01": ((-2.75, -6.7, 1.25), (-.35, -1.0, 2.75), 23, "waf"), "02": ((-.35, -9.6, 1.5), (0, -1, 2.35), 27, "waf"), "03": ((-2.4, -5.6, 1.45), (-6.0, 3.0, 1.7), 26, "waf"), "05": ((-1.2, -7.2, 1.4), (4.5, -1, 1.8), 27, "waf"), "18": ((-4.6, -4.4, 1.5), (0, 1.8, 1.7), 26, "chr"), "09": ((-6.2, 1.6, 1.6), (-7.0, 5.6, 2.0), 30, "waf"), "23": ((-.6, -8.6, 1.7), (6, -7.6, 1.0), 25, "waf.chairs")}
    for k in [a for a in A if a in C]:
        l, tg, f, v = C[k]; pick(v); cycles(432, 768, 12, 6, 4, 4, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 9000; t = time.time(); render("/home/claude/jet/rkt/pv/han_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
