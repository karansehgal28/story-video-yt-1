"""The vehicles: the yellow submarine on truck wheels, the long black one, the boss's pickup and his boat.  Nose = +y, z = 0 where the wheels stand (black: keel line, boat: water line)."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
from car3d import lathe

T5 = "/home/claude/jet/sub/tex/"
HZ, R0 = 1.98, 1.15                       # hull axis, hull radius of the yellow one
WR, WW, WX, WY = .52, .36, 1.16, (1.55, -1.55)        # wheels: radius, width, track, axles
DOME = (np.array([0, 2.25, HZ]), 1.10)                # glass bubble
LAMPS = [np.array([s * .80, 2.36, HZ + .98]) for s in (-1, 1)]
BZ, BR = 1.45, 1.42                       # black: axis, radius
BLAMP = np.array([0, 6.6, 1.0])
BWIN = [np.array([s * 1.25, 4.7, 1.95]) for s in (-1, 1)]


def mats():
    return dict(yel=surf("cyel", "#ffb70f", .22, coat=1.0, dirt=.10, dirt_col="#8a4a10", var=.03, scale=.4), cream=surf("ccream", "#fff3d8", .28, coat=.8, dirt=.08, var=.02), org=surf("corg", "#f0561c", .28, coat=.8, dirt=.08, var=.03), steel=surf("cste", "#c3cad2", .28, metal=1.0, dirt=.14, var=.05, scratch=.2), dark=surf("cdark", "#23272f", .45, metal=.5, dirt=.12), rub=surf("crubb", "#1b1b1f", .72, dirt=.22, dirt_col="#5a4a3a", var=.10), brass=surf("cbra", "#e2ab44", .20, metal=1.0, dirt=.08), chrome=surf("cchr", "#e8edf2", .08, metal=1.0, dirt=.03, var=.02), rim=surf("crim", "#f7f4ea", .30, coat=.6, dirt=.16, var=.04), lens=glow("clens", "#fff6d8", 9.0), warm=glow("cwarm", "#ffd68a", 2.2), glass=surf("cgls", "#16222c", .05, coat=1.0, dirt=.02, var=.02), seat=surf("cseat", "#a8432a", .5, coat=.2, dirt=.1), inn=surf("cinn", "#3a5560", .5, dirt=.12, var=.08), red=surf("cred", "#d8261c", .25, coat=.9, dirt=.08, var=.03), blk=surf("cblk", "#1c2734", .16, coat=1.0, dirt=.04, var=.03, scale=.3), blk2=surf("cblk2", "#2c3a4a", .30, coat=.6, dirt=.05, var=.03), wood=surf("cwood", "#a8703c", .35, coat=.5, dirt=.12, var=.18, bump="wood", bstr=.08), white=surf("cwhi", "#fbfaf4", .22, coat=.9, dirt=.07, var=.02), blue=surf("cblu", "#1c6f9c", .20, coat=1.0, dirt=.10, var=.03, scale=.4), brick=surf("cbrick", "#b5502f", .85, dirt=.25, var=.25, scale=.6), panel=glow("cpan", "#7fe8c8", 1.4), rust=surf("crust", "#7a4a34", .7, dirt=.3, var=.2))


def wheel(M, side=1, lugs=22):
    """Truck wheel standing at the origin, axis along x, outer face toward side."""
    r, w = WR, WW; s = side
    lathe([(-w / 2 + .03, r * .60), (-w / 2, r * .78), (-w / 2 + .02, r - .045), (-w / 2 + .07, r - .012), (0, r - .004), (w / 2 - .07, r - .012), (w / 2 - .02, r - .045), (w / 2, r * .78), (w / 2 - .03, r * .60)], M["rub"], "x", 64, name="tyre", smooth=60)
    for i in range(lugs):
        a = 2 * math.pi * i / lugs
        for q in (-1, 1):
            b = a + (math.pi / lugs if q > 0 else 0); box((w * .46, .062, .05), (q * w * .25, (r - .004) * math.sin(b), (r - .004) * math.cos(b)), (-math.degrees(b), 0, q * 16), M["rub"], .010, 1, name="lug")
    face(M, s, w)


def face(M, s=1, w=WW):
    """Rim, hub and nuts on the outer side."""
    r = WR; x = lambda v: s * v
    lathe([(x(w / 2 - .02), r * .63), (x(w / 2 + .012), r * .62), (x(w / 2 + .012), r * .56), (x(w / 2 - .05), r * .52), (x(w / 2 - .07), r * .30), (x(w / 2 - .01), r * .26), (x(w / 2 + .03), r * .20), (x(w / 2 + .055), r * .17), (x(w / 2 + .06), 0)], M["rim"], "x", 56, name="rim", smooth=35)
    [cyl(.034, .05, (x(w / 2 - .035), r * .40 * math.cos(a), r * .40 * math.sin(a)), (0, 90, 0), M["chrome"], n=6, bevel=.004, name="nut") for a in np.arange(6) * math.pi / 3]
    [cyl(.045, .02, (x(w / 2 - .060), r * .45 * math.cos(a), r * .45 * math.sin(a)), (0, 90, 0), M["dark"], n=20, name="slot") for a in (np.arange(6) + .5) * math.pi / 3]
    cyl(r * .13, .04, (x(w / 2 + .055), 0, 0), (0, 90, 0), M["red"], n=28, bevel=.012, name="cap")


def group(name, fn):
    """Runs fn and hangs everything it made on one empty."""
    a = set(bpy.data.objects); fn(); e = bpy.data.objects.new(name, None); link(e)
    for o in bpy.data.objects:
        if o not in a and o is not e and o.parent is None: o.parent = e
    return e


def yellow(arm="fold", wheels=4, lit=True):
    M = mats()
    def body():
        P = [(-3.42, .10), (-3.30, .24), (-3.0, .45), (-2.5, .72), (-1.9, .94), (-1.2, 1.08), (-.4, 1.145), (.4, R0), (1.4, R0), (2.0, 1.13)]; C = curve_pts(P, 4); n = 96
        yb = lambda i: C[i][0]; mi = lambda i, j: 1 if (-.98 < yb(i) < -.62 or 1.52 < yb(i) < 1.86) else 0
        o = lathe(C, M["yel"], "y", n, name="hull", smooth=50, mats_=[M["yel"], M["org"]], mi=mi); o.location.z = HZ
        for y, r_, w_, m in ((2.06, 1.135, .20, "cream"), (2.22, 1.115, .10, "brass")): o = lathe([(y - w_ / 2, r_ - .06), (y - w_ / 2, r_ + .035), (y - w_ / 2 + .02, r_ + .05), (y + w_ / 2 - .02, r_ + .05), (y + w_ / 2, r_ + .035), (y + w_ / 2, r_ - .16)], M[m], "y", n, name="ring", smooth=35); o.location.z = HZ
        for i in range(28): a = 2 * math.pi * i / 28; cyl(.024, .03, (1.19 * math.cos(a), 2.06, HZ + 1.19 * math.sin(a)), (0, 90 - math.degrees(a), 0), M["chrome"], n=8, name="bolt")
        for y in (-1.95, -.2, .9): o = lathe([(y - .012, np.interp(y, C[:, 0], C[:, 1]) + .001), (y, np.interp(y, C[:, 0], C[:, 1]) + .010), (y + .012, np.interp(y, C[:, 0], C[:, 1]) + .001)], M["dark"], "y", n, name="seam"); o.location.z = HZ
        # portholes
        for s in (-1, 1):
            for y in (-.15, .55, 1.22): x = s * 1.12; lathe([(s * -.06, .24), (s * .035, .24), (s * .06, .215), (s * .035, .185), (s * -.02, .185)], M["brass"], "x", 40, name="port").location = (x, y, HZ + .30); cyl(.19, .03, (x, y, HZ + .30), (0, 90, 0), M["warm"] if lit else M["glass"], n=36, name="pane"); [cyl(.018, .03, (x + s * .05, y + .213 * math.cos(a), HZ + .30 + .213 * math.sin(a)), (0, 90, 0), M["chrome"], n=6, name="b") for a in np.arange(8) * math.pi / 4]
        # tower
        t = np.linspace(0, 2 * math.pi, 56, endpoint=False); se = lambda a, b, n_: (np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / n_) * a, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / n_) * b); R = []
        for z, k in ((.86, 1.10), (1.02, 1.03), (1.2, 1.0), (1.55, .97), (1.74, .95), (1.80, .92), (1.82, .84)): x, y = se(.46 * k, .92 * k, 2.6); R.append(np.stack([x, y + .12, np.full_like(x, HZ + z)], 1))
        rows_mesh(R, "tower", [M["yel"], M["cream"]], lambda i, j: 1 if i == 3 else 0, smooth=40, flip=False); x, y = se(.46 * .84, .92 * .84, 2.6); mesh("ttop", [(a, b + .12, HZ + 1.82) for a, b in zip(x, y)], [tuple(range(56))], M["cream"]); cyl(.34, .10, (0, .30, HZ + 1.88), mat=M["steel"], n=40, bevel=.02, name="hatch"); cyl(.10, .06, (0, .30, HZ + 1.96), mat=M["red"], n=24, bevel=.01); tube([(0, -.42, HZ + 1.80), (0, -.42, HZ + 2.55), (0, -.36, HZ + 2.66), (0, -.18, HZ + 2.68)], .06, M["steel"], name="scope"); cyl(.085, .14, (0, -.14, HZ + 2.68), (90, 0, 0), M["dark"], n=24); [cyl(.13, .02, (s * .455, .45, HZ + 1.36), (0, 90, 0), M["warm"] if lit else M["glass"], n=30) for s in (-1, 1)]; [lathe([(-.02, .16), (.03, .16), (.03, .125), (-.02, .125)], M["brass"], "x", 32).__setattr__("location", (s * .455, .45, HZ + 1.36)) for s in (-1, 1)]
        for s in (-1, 1): tube([(s * .30, -.95, HZ + 1.10), (s * .30, -.95, HZ + 1.42), (s * .30, -1.75, HZ + 1.30), (s * .30, -1.75, HZ + .92)], .022, M["steel"], u=4)
        # tail: fins, ring, screw
        for a in (0, 90, 180, 270):
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); V = [(.40, -2.95), (.98, -3.30), (.98, -2.95), (.62, -2.35)]; o = mesh("fin", [(c * r_ + k * -q * .03, y_, HZ + q * r_ + k * c * .03) for k in (-1, 1) for r_, y_ in V], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M["org"])
        o = lathe([(-3.72, .74), (-3.70, .79), (-3.45, .82), (-3.20, .80), (-3.18, .75), (-3.45, .765)], M["yel"], "y", 64, name="duct", smooth=50); o.location.z = HZ; cyl(.12, .30, (0, -3.50, HZ), (90, 0, 0), M["brass"], n=24, bevel=.03)
        for k in range(5): a = 2 * math.pi * k / 5; box((.17, .025, .58), (.38 * math.sin(a), -3.50, HZ + .38 * math.cos(a)), (0, math.degrees(a), 28), M["brass"], .010, name="blade")
        # headlamps
        for p in LAMPS: s = np.sign(p[0]); tube([(p[0] * .86, 2.0, HZ + .80), (p[0], 2.02, p[2]), (p[0], 2.12, p[2])], .045, M["dark"]); o = lathe([(-.26, .0), (-.25, .10), (-.12, .19), (.05, .21), (.07, .195), (.05, .175)], M["cream"], "y", 40, name="lamp", smooth=50); o.location = tuple(p); cyl(.178, .02, (p[0], p[1] + .045, p[2]), (90, 0, 0), M["lens"] if lit else M["glass"], n=36, name="lampglass")
        # cockpit: back wall, floor, bench, desk with a steering wheel
        cyl(1.04, .05, (0, 1.72, HZ), (90, 0, 0), M["inn"], n=64); box((1.5, .9, .05), (0, 2.25, HZ - .72), mat=M["dark"], bevel=.01); box((1.52, .42, .16), (0, 2.02, HZ - .42), mat=M["seat"], bevel=.05, seg=4); box((1.45, .12, .50), (0, 1.84, HZ - .10), (-6, 0, 0), M["seat"], .05, 4); [box((.30, .02, .14), (x, 1.755, HZ + .52), mat=M["panel"], bevel=.01) for x in (-.42, .42)]; [cyl(.05, .03, (x, 1.75, HZ + .36), (90, 0, 0), M["warm"], n=16) for x in (-.25, -.1, .1, .25)]
        # chassis
        [box((.13, 4.1, .16), (s * .52, 0, .82), mat=M["dark"], bevel=.02) for s in (-1, 1)]
        for y in WY:
            cyl(.075, 2 * WX - .1, (0, y, WR), (0, 90, 0), M["dark"], n=20); cyl(.17, .30, (0, y, WR), (0, 90, 0), M["dark"], n=28, bevel=.04)
            for s in (-1, 1): [rod((s * .62, y + d, .80), (s * .86, y, WR + .06), .040, M["steel"]) for d in (-.55, .55)]; beam((s * .70, y, .62), (s * .70, y, 1.18), .10, .20, M["dark"], .015); tube([(s * .78, y - .62, .70), (s * .78, y - .3, .60), (s * .78, y, .575), (s * .78, y + .3, .60), (s * .78, y + .62, .70)], .035, M["steel"], u=4)
        armm(M, arm)
    e = group("yellow", body)
    for i, y in enumerate(WY):
        for s in (-1, 1):
            if i * 2 + (s > 0) >= wheels: continue
            w = group("wh%d%d" % (i, s), lambda: wheel(M, s)); w.location = (s * WX, y, WR); w.parent = e
    return e


ARMP = dict(fold=[(.62, 1.9, 1.02), (.74, 2.75, .86), (.40, 3.05, 1.22), (.12, 3.18, 1.02)], reach=[(.62, 1.9, 1.02), (.70, 2.9, 1.30), (.52, 3.75, .92), (.40, 4.02, .52)])


def armm(M, kind):
    P = [np.array(p) for p in ARMP[kind]]
    for i in range(3): a, b = P[i], P[i + 1]; rod(tuple(a), tuple(b), .058 - .010 * i, M["steel"], n=20); ball(.085 - .010 * i, tuple(b), M["org"], seg=20)
    ball(.12, tuple(P[0]), M["org"], seg=20); d = P[3] - P[2]; d = d / np.linalg.norm(d); u = np.cross(d, [1, 0, 0]); u /= np.linalg.norm(u)
    for s in (-1, 0, 1): v = u * s if s else np.cross(d, u); tube([tuple(P[3] + d * .05), tuple(P[3] + d * .16 + v * .10), tuple(P[3] + d * .28 + v * .07), tuple(P[3] + d * .36 + v * .01)], .020, M["dark"], u=5)


def black(lit=True):
    M = mats()
    def body():
        P = [(-7.4, .06), (-7.0, .22), (-6.0, .52), (-4.5, .90), (-2.6, 1.22), (-.5, BR - .02), (2.0, BR), (4.0, 1.38), (5.4, 1.22), (6.4, .92), (6.95, .58), (7.18, .28), (7.25, .0)]; C = curve_pts(P, 5); o = lathe(C, M["blk"], "y", 112, name="hull", smooth=70); o.location.z = BZ
        t = np.linspace(0, 2 * math.pi, 60, endpoint=False); R = []
        for z, k in ((1.20, 1.25), (1.36, 1.08), (1.6, 1.0), (2.0, .92), (2.22, .84), (2.32, .66), (2.35, .30)): R.append(np.stack([.36 * k * np.cos(t), 1.9 + 1.35 * k * np.sin(t) * (1 + .12 * np.sin(t)) - .25 * (z - 1.2), np.full_like(t, BZ + z)], 1))
        rows_mesh(R, "sail", [M["blk"]], smooth=70)
        # fins like a whale's tail and flippers
        def fin(P3, th=.10):
            P3 = np.array(P3, float); c = P3.mean(0); rows = []
            for k, h in ((1.0, 0), (.96, .5), (.7, 1.0)): rows.append(k)
            n = len(P3); V = [tuple(c + (p - c) * 1.0) for p in P3] + [tuple(c + (p - c) * .82 + [0, 0, th]) for p in P3] + [tuple(c + (p - c) * .82 - [0, 0, th]) for p in P3]; F = [tuple(range(n, 2 * n)), tuple(range(3 * n - 1, 2 * n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, (i + 1) % n, i) for i in range(n)]; mesh("fin", V, F, M["blk"], smooth=60)
        for s in (-1, 1): fin([(s * a, b, BZ + z) for a, b, z in ((.15, -6.3, 0), (1.0, -6.75, .02), (1.9, -7.35, .08), (2.15, -7.75, .10), (1.5, -7.62, .06), (.7, -7.35, .02), (.10, -7.2, 0))]); fin([(s * a, b, BZ + z) for a, b, z in ((1.05, 3.3, -.55), (1.9, 2.9, -.80), (2.35, 2.3, -.95), (2.1, 2.1, -.92), (1.5, 2.3, -.72), (1.0, 2.3, -.55))], .08)
        # round windows
        for s in (-1, 1):
            c = BWIN[(s + 1) // 2]; dr = float(np.interp(4.35, C[:, 0], C[:, 1]) - np.interp(5.05, C[:, 0], C[:, 1])) / .7; big(M, c, s, .50, lit, yaw=math.degrees(math.atan(dr)), deep=.20)
            for y in (3.35, 2.45, 1.55, .65, -.25): r = np.interp(y, C[:, 0], C[:, 1]); a = math.radians(24); big(M, np.array([s * r * math.cos(a), y, BZ + r * math.sin(a)]), s, .17, lit, tilt=24)
        o = lathe([(-.05, .0), (-.05, .26), (.06, .27), (.10, .235), (.06, .21)], M["chrome"], "y", 48, name="nl"); o.location = tuple(BLAMP + [0, -.02, 0]); cyl(.21, .03, tuple(BLAMP + [0, .05, 0]), (90, 0, 0), M["lens"] if lit else M["glass"], n=40)
        cyl(.10, .22, (0, -7.42, BZ), (90, 0, 0), M["chrome"], n=24, bevel=.03); [box((.20, .03, .62), (.40 * math.sin(a), -7.46, BZ + .40 * math.cos(a)), (0, math.degrees(a), 30), M["chrome"], .01) for a in np.arange(4) * math.pi / 2]
    return group("black", body)


def big(M, c, s, r, lit, tilt=None, yaw=0.0, deep=.10):
    """Round window with a chrome ring in the black hull."""
    if tilt is None: tilt = math.degrees(math.asin(min(1, (c[2] - BZ) / 1.30)))
    e = bpy.data.objects.new("w", None); link(e); a = lathe([(-deep, r + .06), (.03, r + .06), (.06, r + .03), (.03, r)], M["chrome"], "x", 48, name="wr"); b = cyl(r + .01, .03, (0, 0, 0), (0, 90, 0), M["warm"] if lit else M["glass"], n=44)
    for o in (a, b): o.parent = e
    e.rotation_euler = (0, 0, 0); e.location = tuple(c); e.rotation_euler = (0, math.radians(-tilt if s > 0 else 180 + tilt), math.radians(s * yaw))


def bricks(M, x, y, h, n=4, seed=0):
    r = random.Random(seed)
    for k in range(n):
        z = h / n * (k + .5)
        for q in (-1, 1): box((.21, .43, h / n - .006) if k % 2 else (.43, .21, h / n - .006), (x + (q * .11 if k % 2 else 0) + r.uniform(-.015, .015), y + (0 if k % 2 else q * .11) + r.uniform(-.015, .015), z), (0, 0, r.uniform(-5, 5)), M["brick"], .010, name="brick")


TWY, TWX, TR = (1.62, -1.42), .92, .46
def pickup(have=(0,), bricks_=(1, 2, 3)):
    """The boss's truck, nose +y. have = which wheels are still on (0 front left (-x), 1 front right, 2 rear left, 3 rear right)."""
    M = mats(); B = M["blue"]; Cc = M["cream"]
    def sec(prof, w, y0, y1, mat, name="b"):  pass
    def shape(rows, mat, name):
        """Cross-sections along y: (y, half width, z low, z high, corner)."""
        R = []; t = np.linspace(0, 2 * math.pi, 48, endpoint=False)
        for y, hw, z0, z1, n in rows: c, s = np.cos(t), np.sin(t); R.append(np.stack([np.sign(c) * np.abs(c) ** (2 / n) * hw, np.full_like(t, y), (z0 + z1) / 2 + np.sign(s) * np.abs(s) ** (2 / n) * (z1 - z0) / 2], 1))
        a = [[tuple(R[0].mean(0))] * 48]; b = [[tuple(R[-1].mean(0))] * 48]; return rows_mesh(np.concatenate([np.array(a), np.array(R), np.array(b)]), name, [mat], smooth=50, flip=False)
    def body():
        shape([(2.42, .50, .62, 1.10, 3), (2.38, .60, .56, 1.20, 3.4), (2.1, .66, .52, 1.27, 3.6), (1.4, .72, .50, 1.33, 4), (.72, .80, .50, 1.38, 4.4), (.62, .82, .50, 1.38, 4.6)], B, "hood")
        shape([(.74, .84, .46, 1.30, 6), (.70, .90, .44, 1.34, 6), (.2, .92, .44, 1.36, 6), (-.70, .92, .44, 1.36, 6), (-.78, .88, .46, 1.32, 6)], B, "cab")
        shape([(.62, .72, 1.25, 1.36, 4), (.34, .74, 1.25, 1.90, 5), (.20, .75, 1.25, 1.99, 5), (-.50, .75, 1.25, 2.00, 5), (-.70, .72, 1.25, 1.90, 5), (-.74, .68, 1.25, 1.75, 5)], Cc, "top")
        # windows
        mesh("wsf", [(-.64, .620, 1.392), (.64, .620, 1.392), (.592, .374, 1.866), (-.592, .374, 1.866)], [(0, 1, 2, 3)], M["dark"]); mesh("ws", [(-.60, .616, 1.434), (.60, .616, 1.434), (.55, .404, 1.842), (-.55, .404, 1.842)], [(0, 1, 2, 3)], M["glass"]); rod((0, .618, 1.43), (0, .404, 1.845), .012, M["chrome"])
        for s in (-1, 1): mesh("sw", [(s * .762, .40, 1.40), (s * .762, -.52, 1.40), (s * .755, -.50, 1.84), (s * .757, .16, 1.84)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], M["glass"]); rod((s * .925, -.42, 1.18), (s * .925, -.62, 1.18), .020, M["chrome"]); box((.02, .02, .74), (s * .918, -.66, .86), mat=M["dark"], bevel=0); box((.02, .02, .74), (s * .918, .50, .86), mat=M["dark"], bevel=0); rod((s * .86, .52, 1.40), (s * 1.12, .60, 1.50), .015, M["chrome"]); cyl(.11, .04, (s * 1.14, .60, 1.52), (90, 0, 0), M["chrome"], n=28, bevel=.01); box((.32, 1.15, .06), (s * .98, .0, .48), mat=M["dark"], bevel=.02)
        # fenders over the wheels
        for s in (-1, 1):
            for y in TWY:
                a = np.linspace(math.radians(-18), math.radians(198), 26); R = []
                for x_, r_ in ((.60, .60), (.90, .64), (1.05, .625), (1.10, .58), (1.10, .55)): R.append([(s * x_, y + r_ * 1.12 * math.cos(q), TR + .02 + r_ * math.sin(q)) for q in a])
                o = rows_mesh(R, "fend", [B], closed=False, smooth=60, flip=s < 0); m_ = o.modifiers.new("s", "SOLIDIFY"); m_.thickness = .02; cyl(.20, .16, (s * .80, y, TR), (0, 90, 0), M["rust"], n=36, bevel=.02); [cyl(.020, .10, (s * .90, y + .12 * math.cos(q), TR + .12 * math.sin(q)), (0, 90, 0), M["chrome"], n=8) for q in np.arange(5) * 2 * math.pi / 5]
        # face: grille, lamps, bumper
        [box((.92 - .10 * abs(k - 2), .05, .045), (0, 2.42, .70 + .095 * k), mat=M["chrome"], bevel=.012) for k in range(5)]
        for s in (-1, 1): o = lathe([(-.30, .02), (-.22, .13), (0, .165), (.03, .15), (.03, .12)], B, "y", 36, name="hl", smooth=50); o.location = (s * .80, 2.20, 1.10); cyl(.135, .03, (s * .80, 2.22, 1.10), (90, 0, 0), M["cream"], n=32); o = lathe([(.0, .165), (.04, .165), (.05, .14), (.0, .14)], M["chrome"], "y", 36); o.location = (s * .80, 2.19, 1.10)
        shape([(2.60, .92, .44, .60, 6), (2.56, .96, .42, .62, 6), (2.50, .96, .42, .62, 6)], M["chrome"], "bump")
        # bed
        for s in (-1, 1): [box((.05, 1.78, .13), (s * .86, -1.72, .72 + .16 * k), mat=M["wood"], bevel=.012) for k in range(4)]; [box((.06, .08, .70), (s * .83, y_, .95), mat=M["dark"], bevel=.01) for y_ in (-.92, -1.72, -2.52)]
        [box((1.74, .05, .13), (0, -2.60, .72 + .16 * k), mat=M["wood"], bevel=.012) for k in range(4)]; box((1.72, 1.80, .06), (0, -1.72, .62), mat=M["wood"], bevel=.01); box((.9, 4.6, .14), (0, -.1, .46), mat=M["dark"], bevel=.02); box((1.8, .14, .16), (0, -2.68, .52), mat=M["chrome"], bevel=.02)
    e = group("truck", body)
    P = [(s, y) for y in TWY for s in (-1, 1)]
    for i in have: s, y = P[i]; w = group("tw", lambda: wheel(M, s)); w.scale = (.80, TR / WR, TR / WR); w.location = (s * TWX, y, TR); w.parent = e
    for i in bricks_: s, y = P[i]; q = group("br", lambda: bricks(M, 0, 0, .40, 4, i)); q.location = (s * .60, y + (.62 if y < 0 else -.62), 0); q.parent = e
    return e


def boat():
    """The boss's boat: white hull, wooden deck, a small open wheel stand.  z = 0 is the water line; deck at .62."""
    M = mats()
    def body():
        L = 6.4; R = []; n = 9
        for u in np.linspace(0, 1, 26):
            y = -L / 2 + L * u; w = 1.18 * (1 - max(0, (u - .50) / .50) ** 2.3) * (.90 + .10 * min(1, u * 5)); zt = .92 + .55 * max(0, u - .35) ** 2 * 1.7; ke = -.45 + .40 * max(0, u - .7) / .3
            R.append([(w * a, y + .55 * max(0, u - .75) * b * 1.2, ke + (zt - ke) * b) for a, b in ((-1, 1), (-.985, .82), (-.95, .62), (-.86, .38), (-.55, .10), (0, 0), (.55, .10), (.86, .38), (.95, .62), (.985, .82), (1, 1))])
        o = rows_mesh(R, "bhull", [M["white"], M["red"], M["blue"]], lambda i, j: 2 if j in (0, 9) else 1 if j in (3, 4, 5, 6) else 0, closed=False, smooth=45); s_ = o.modifiers.new("s", "SOLIDIFY"); s_.thickness = .06; Rr = np.array(R); mesh("tr", [tuple(p) for p in R[0]], [tuple(range(11))], M["white"])
        for a in (0, -1): tube([tuple(p + [0, 0, .02]) for p in Rr[:, a]], .05, M["wood"], res=5, u=2)
        for i, x in enumerate(np.arange(-1.0, 1.01, .145)):
            ys = [y for y, w in zip(Rr[:, 0, 1], -Rr[:, 0, 0]) if w > abs(x) + .10]; box((.139, max(ys) - min(ys) - .1, .04), (x, (max(ys) + min(ys)) / 2, .42), mat=M["wood"], bevel=.004)
        # stand with wheel, screen, radio (toward -y stands the captain)
        box((1.10, .55, .95), (0, .85, .92), mat=M["white"], bevel=.05, seg=4); box((1.16, .62, .06), (0, .85, 1.42), (-14, 0, 0), M["wood"], .02); mesh("wsc", [(-.55, 1.10, 1.45), (.55, 1.10, 1.45), (.48, 1.32, 1.98), (-.48, 1.32, 1.98)], [(0, 1, 2, 3)], M["dark"]).hide_render = True
        [rod((s * .56, 1.10, 1.42), (s * .49, 1.32, 1.98), .018, M["chrome"]) for s in (-1, 1)]; rod((-.49, 1.32, 1.98), (.49, 1.32, 1.98), .018, M["chrome"])
        box((.46, .10, .36), (-.27, .80, 1.68), (-10, 0, 0), M["dark"], .03, 3); box((.24, .12, .20), (.36, .84, 1.58), (-10, 0, 0), M["steel"], .02)
        cyl(.05, .08, (.12, .78, 1.52), mat=M["dark"], n=20)
        # bench, buoy, rail, flag pole
        box((1.7, .45, .10), (0, -2.35, .86), mat=M["wood"], bevel=.02); box((1.6, .40, .40), (0, -2.35, .62), mat=M["white"], bevel=.03); lathe([(.09 * math.cos(q), .30 + .09 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14)], M["org"], "x", 40, name="buoy", smooth=60).location = (-1.02, -.9, .80); rod((0, -3.05, .9), (0, -3.35, 2.4), .025, M["wood"]); mesh("flg", [(0, -3.22, 2.32), (0, -3.95, 2.25), (0, -3.92, 1.82), (0, -3.14, 1.88)], [(0, 1, 2, 3)], M["red"])
    return group("boat", body)


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; V = dict(y34=("y", (-4.6, 7.4, 1.5), (-.2, .2, 1.7), 34), yside=("y", (-10.5, .2, 1.9), (0, 0, 1.8), 34), yback=("y", (4.4, -7.6, 2.4), (0, -.4, 1.7), 34), yfront=("y", (.6, 9.4, 1.7), (0, 2, 1.8), 40), b34=("b", (-6.0, 13.0, 2.6), (-.2, 2.2, 1.5), 34), bside=("b", (-19, 0, 2.0), (0, 0, 1.6), 34), t34=("t", (-4.3, 5.4, 1.5), (0, .5, .9), 34), tside=("t", (-7.4, .8, 1.3), (0, .3, .9), 40), j34=("j", (-4.8, 6.0, 2.6), (0, 0, .8), 34), jback=("j", (.5, -4.6, 2.0), (0, .9, 1.2), 30))
    last = None
    for k in A:
        w, l, g, f = V[k]
        if w != last: reset(); t = time.time(); dict(y=yellow, b=black, t=pickup, j=boat)[w](); box((60, 60, .1), (0, 0, -.05), mat=surf("fl", "#b9b2a4", .5, dirt=.2), bevel=0); world_gradient("#dcecf6", "#5fa6e4", "#a89878", 1.0); sun((.35, -.45, -.8), 4.0, "#ffe9c6", 1.0); area((-5, 8, 6), (0, 0, 1.5), 4, 500, "#fff4e4"); last = w; print("built", round(time.time() - t, 1), flush=True)
        cycles(540, 700, 24, 5, 3, 4, 2); bpy.context.scene.cycles.adaptive_threshold = .06; set_cam(dict(loc=l, target=g, lens=f, roll=0)); t = time.time(); render("/home/claude/jet/sub/pv/craft_%s.png" % k); print(k, round(time.time() - t, 1), flush=True)
