"""The oil rig (as a whole, plain or wrapped in toilet paper) and its deck with the only toilet.
rig(wrapped) -> empty, z = 0 water line.   deck() -> pick(variant), quality.   Variants of the deck: open (door open) | wrap (paper everywhere, door open)"""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/ship", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
import props3d as PR, town as TW, ships as SH
T7 = "/home/claude/jet/ship/tex/"
DZ = 17.0                                                  # deck above the water


def mats():
    M = SH.mats(); M.update(leg=surf("r_leg", "#e8a81c", .5, dirt=.35, var=.10, drips=.45, dirt_col="#5a3a1c"), con=surf("r_con", "#c9c4b6", .7, dirt=.4, var=.12, drips=.5, dirt_col="#4a4a3c"), grate=surf("r_gr", "#5a6670", .5, metal=.6, dirt=.35, scratch=.3), blue=surf("r_blue", "#1f5a86", .45, coat=.3, dirt=.25, drips=.3), rd=surf("r_red", "#c8321e", .45, coat=.3, dirt=.25, drips=.3), gr=surf("r_green", "#3f7a5a", .5, dirt=.3), tp=surf("tpaper", "#ffffff", .9, dirt=0, var=.02)); return M


def lattice(M, c, w0, w1, z0, z1, n, mat, r=.16):
    """Tapering tower of beams."""
    q = lambda k: (w0 + (w1 - w0) * k, z0 + (z1 - z0) * k)
    for i in range(n):
        a, za = q(i / n); b, zb = q((i + 1) / n); P = [(c[0] + sx * a, c[1] + sy * a, za) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q = [(c[0] + sx * b, c[1] + sy * b, zb) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4): j = (k + 1) % 4; rod(P[k], Q[k], r, mat, n=8); rod(P[k], P[j], r * .7, mat, n=8); rod(P[k], Q[j], r * .55, mat, n=8); rod(P[j], Q[k], r * .55, mat, n=8)


def crane(M, x, y, z, az, h=9.0, L=20.0, el=38):
    cyl(1.0, h, (x, y, z + h / 2), mat=M["leg"], n=28); box((2.6, 2.8, 2.4), (x, y, z + h + 1.0), (0, 0, az), M["rd"], .15); d = Vector((math.cos(math.radians(az + 90)), math.sin(math.radians(az + 90)), 0)); s = Vector((-d.y, d.x, 0)); a = Vector((x, y, z + h + 1.0)) + d * 1.2; b = a + d * L * math.cos(math.radians(el)) + Vector((0, 0, L * math.sin(math.radians(el))))
    for q in (-.55, .55): rod(a + s * q, b + s * q * .3, .13, M["rd"], n=8); rod(a + s * q + Vector((0, 0, 1.3)), b, .10, M["rd"], n=8)
    for i in range(12): u, v = i / 12, (i + 1) / 12; p = a.lerp(b, u); w = a.lerp(b, v); up = Vector((0, 0, 1.3)); rod(p + up * (1 - u), w, .06, M["rd"], n=6); rod(p, p + up * (1 - u), .06, M["rd"], n=6)
    rod(b, b - Vector((0, 0, 9)), .05, M["dark"], n=6); box((.6, .6, .9), b - Vector((0, 0, 9)), mat=M["leg"], bevel=.05)


def strip(pts, w, mat, side=(0, 0, 1), name="paper", twist=0.0):
    """A ribbon of paper along points."""
    P = [Vector(p) for p in pts]; n = len(P); V = []
    for i, p in enumerate(P):
        d = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized(); s = Vector(side); s = (s - d * s.dot(d)).normalized(); s = Matrix.Rotation(twist * math.sin(i * .7), 3, d) @ s; V += [p - s * w / 2, p + s * w / 2]
    return mesh(name, V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], mat, smooth=60)


def rig(wrapped=False):
    M = mats(); a = set(bpy.data.objects); r = random.Random(4); W = 17.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(2.6, 34, (sx * 12.5, sy * 12.5, -2.0), mat=M["leg"], n=40); cyl(2.68, 2.2, (sx * 12.5, sy * 12.5, 2.4), mat=M["rd"], n=40); cyl(2.72, .5, (sx * 12.5, sy * 12.5, 3.8), mat=M["line"], n=40); cyl(3.3, 1.2, (sx * 12.5, sy * 12.5, DZ - 2.6), mat=M["leg"], n=40, bevel=.1)
            for k in range(3): cyl(2.74, .12, (sx * 12.5, sy * 12.5, 6.5 + 2.6 * k), mat=M["dark"], n=40)
    for s in (-1, 1):
        for q in (0, 1): f = (lambda u, z: (u, s * 12.5, z)) if q else (lambda u, z: (s * 12.5, u, z)); rod(f(-12.5, 5.0), f(12.5, 5.0), .55, M["leg"], n=16); rod(f(-12.5, 5.0), f(0, DZ - 2.4), .42, M["leg"], n=14); rod(f(12.5, 5.0), f(0, DZ - 2.4), .42, M["leg"], n=14)
    box((2 * W, 2 * W, 1.0), (0, 0, DZ - 2.0), mat=M["dark"], bevel=.1); box((2 * W + .6, 2 * W + .6, .7), (0, 0, DZ - .35), mat=M["leg"], bevel=.08); box((2 * W, 2 * W, .1), (0, 0, DZ + .02), mat=M["gr"], bevel=0)
    for k in range(9): [ibeam((-W + 4.2 * k + .2, s * W, DZ - 1.7), (-W + 4.2 * k + .2, s * W, DZ - .5), .3, .3, M["dark"], .05) for s in (-1, 1)]; [ibeam((s * W, -W + 4.2 * k + .2, DZ - 1.7), (s * W, -W + 4.2 * k + .2, DZ - .5), .3, .3, M["dark"], .05) for s in (-1, 1)]
    for s in (-1, 1): SH.railing([(-W, s * W, DZ), (W, s * W, DZ)], M, 1.3, 2.4, "yel"); SH.railing([(s * W, -W, DZ), (s * W, W, DZ)], M, 1.3, 2.4, "yel")
    # living quarters, containers, tanks
    for k, (w, d, c) in enumerate(((11, 9, "white"), (11, 9, "white"), (11, 9, "white"), (9, 8, "white"))):
        z = DZ + 3.0 * k; box((w, d, 2.9), (10.6, 9.6, z + 1.5), mat=M[c], bevel=.06); box((w + .5, d + .5, .16), (10.6, 9.6, z + 3.0), mat=M["rd"], bevel=.03)
        for s in (-1, 1): SH.sidewin(M, 9.6 - d / 2 + .6, 9.6 + d / 2 - .6, 10.6 + s * w / 2, z + 1.7, .9, 5, .7, lit=(r.randrange(5), r.randrange(5)))
        SH.windows(M, 10.6 - w / 2 + .6, 10.6 + w / 2 - .6, 9.6 - d / 2, z + 1.7, .9, 6, "a", .7, lit=(r.randrange(6), r.randrange(6)))
    cyl(8.2, .6, (13.6, 13.0, DZ + 13.4), mat=M["gr"], n=8, rot=(0, 0, 22.5)); cyl(5.4, .06, (13.6, 13.0, DZ + 13.74), mat=M["yel"], n=48); cyl(4.9, .07, (13.6, 13.0, DZ + 13.74), mat=M["gr"], n=48); [box((q, w_, .08), (13.6 + dx, 13.0, DZ + 13.76), mat=M["line"], bevel=0) for q, w_, dx in ((.6, 4.6, -1.5), (.6, 4.6, 1.5), (3.0, .6, 0))]; [rod((13.6 + 5.4 * math.cos(t), 13.0 + 5.4 * math.sin(t), DZ + 13.2), (13.0, 11.0, DZ + 8), .16, M["leg"], n=8) for t in np.linspace(0, 6.28, 6)[:-1]]
    for x, y, z, c, q in ((-13, 11, 0, "rd", 0), (-13, 11, 2.6, "blue", 4), (-9.6, 13, 0, "leg", 90), (-13, 4, 0, "blue", 0), (6, -13.6, 0, "rd", 90), (12.6, -13.6, 0, "leg", 90), (12.6, -13.6, 2.6, "blue", 88), (13.6, -6, 0, "gr", 0)): box((2.4, 6.0, 2.5), (x, y, DZ + z + 1.3), (0, 0, q), M[c], .06)
    for x, y in ((-13.6, -5), (-13.6, -9.4)): cyl(1.7, 5.4, (x, y, DZ + 2.8), mat=M["con"], n=32, bevel=.2)
    [tube([(-15 + 1.1 * k, -15.6, DZ + .7), (4, -15.6 + .2 * k, DZ + .7 + .3 * k), (6, -8, DZ + 1.0)], .22, M[("yel", "blue", "rd", "steel")[k]], res=3) for k in range(4)]
    # the tower
    box((9.6, 9.6, 5.0), (-3.0, -1.0, DZ + 2.6), mat=M["leg"], bevel=.1); lattice(M, (-3.0, -1.0), 4.2, 1.1, DZ + 5.0, DZ + 33.0, 7, M["rd"], .26); box((3.4, 3.4, 1.0), (-3.0, -1.0, DZ + 33.4), mat=M["leg"], bevel=.05); rod((-3, -1, DZ + 5), (-3, -1, DZ + 32), .20, M["steel"], n=10); box((1.6, 1.6, 2.4), (-3, -1, DZ + 19), mat=M["blue"], bevel=.1); rod((-3, -1, DZ + 33.8), (-3, -1, DZ + 37.5), .08, M["line"], n=8); ball(.35, (-3, -1, DZ + 37.6), glow("rlamp", "#ff3a1a", 6.0), seg=16)
    crane(M, 8.0, -9.6, DZ, -62); crane(M, -14.4, 14.4, DZ, 40, 7.0, 15.0)
    a0, b0 = Vector((-W, -14.0, DZ - .4)), Vector((-W - 15, -23.0, DZ + 9)); [rod(a0 + Vector((0, q, 0)), b0, .14, M["leg"], n=8) for q in (-1, 1)]; rod(a0 + Vector((0, 0, 2.2)), b0, .12, M["leg"], n=8)                      # flare arm
    for q in (-6.0, 1.0): ball(1.2, (W + 1.4, q, DZ + .6), M["lb"], seg=26, scale=(1.0, 2.5, .95)); [tube([(W, q + e, DZ + .2), (W + 1.0, q + e, DZ + 2.6), (W + 1.6, q + e, DZ + 2.4)], .10, M["line"], res=3) for e in (-1.8, 1.8)]
    im = picture("p_rigg", T7 + "n_rigg.png", .4, coat=.3, alpha=True); box((13.0, .12, 4.4), (-3.0, -5.86, DZ + 2.5), mat=M["line"], bevel=.03); quad(12.0, 3.9, (-3.0, -5.94, DZ + 2.5), (0, 0, 0), im)
    if wrapped: wrap(M, W, r)
    return SH.parent(a)


def wrap(M, W, r):
    """Toilet paper round everything."""
    tp = M["tp"]
    P = []                                                    # round and round the tower
    for i in range(200): u = i / 199; q = u * 5.4 * 2 * math.pi; w = (4.2 + (1.1 - 4.2) * u) * 1.42 + .35 + .12 * math.sin(9 * u); P.append((-3.0 + w * math.cos(q), -1.0 + w * math.sin(q), DZ + 5.4 + 27.5 * u + .5 * math.sin(q * 1.7)))
    strip(P, 1.35, tp)
    for s in (-1, 1):                                            # garlands on the edges, tails that hang down
        for f in (lambda u, z, o: (u, s * (W + .35 + o), z), lambda u, z, o: (s * (W + .35 + o), u, z)):
            xs = np.linspace(-W, W, 7)
            for x0, x1 in zip(xs, xs[1:]): strip([f(x0 + (x1 - x0) * t, DZ + 1.2 - 2.6 * math.sin(math.pi * t) * r.uniform(.85, 1.15), .10) for t in np.linspace(0, 1, 14)], .95, tp)
            for _ in range(8): x, L, ph = r.uniform(-W, W), r.uniform(6, 14.5), r.uniform(0, 6); strip([f(x + .9 * t * math.sin(3.0 * t + ph), DZ + 1.0 - L * t, .2 + 1.4 * t * math.sin(4 * t + ph) ** 2) for t in np.linspace(0, 1, 22)], .85, tp, side=(1, 1, 0), twist=.4)
    for x, y, h in ((8.0, -9.6, 9.0), (-14.4, 14.4, 7.0)): strip([(x + 1.35 * math.cos(q), y + 1.35 * math.sin(q), DZ + .5 + (h - .6) * q / 18.8) for q in np.linspace(0, 18.8, 80)], .9, tp)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): strip([(sx * 12.5 + 2.95 * math.cos(q), sy * 12.5 + 2.95 * math.sin(q), 5.0 + 9.0 * q / 18.8) for q in np.linspace(0, 18.8, 90)], 1.0, tp)
    for x0, x1 in (((-3, -1, DZ + 32), (13.6, 13, DZ + 14.4)), ((-3, -1, DZ + 32), (-16, 16, DZ + 1)), ((-3, -1, DZ + 32), (-16.8, -16, DZ + 1)), ((-3, -1, DZ + 30), (16.8, -16, DZ + 1))): A, B = Vector(x0), Vector(x1); strip([A.lerp(B, t) + Vector((0, 0, -5.0 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 40)], .9, tp, twist=.5)


# ------------------------------------------------------------------ the deck with the only toilet
HUT = (-3.55, 5.2)                                            # middle of the small door's wall: x, y


def deck(quick=False):
    M = mats(); G = {}; W = 9.0; r = random.Random(7); hx, hy = HUT; im = lambda n: picture("p_" + n, T7 + "n_%s.png" % n, .4, coat=.3, alpha=True)
    for i in range(-9, 9): box((.98, 24, .05), (i + .5, -1.5, -.025), mat=M["grate"], bevel=.006)
    box((18.4, 24.4, .5), (0, -1.5, -.34), mat=M["dark"], bevel=0)
    from land import grid
    for i in range(-9, 9): [box((.035, 23.8, .03), (i + .12 + .19 * k, -1.5, .01), mat=M["grate"], bevel=0) for k in range(5)]
    # railing toward the sea on the left and at the back right
    SH.railing([(-W, -13, 0), (-W, 10.2, 0), (W, 10.2, 0), (W, -13, 0), (-W, -13, 0)], M, 1.15, 1.5, "yel"); [box((.04, 22.9, .22), (s * W, -1.4, .11), mat=M["yel"], bevel=0) for s in (-1, 1)]; [box((17.9, .04, .22), (0, y, .11), mat=M["yel"], bevel=0) for y in (10.2, -13)]
    # the hut: small, white, one small blue door
    w, d, h = 2.3, 2.3, 2.55; bl = surf("d_blue", "#1f6a9a", .4, coat=.4, dirt=.15, drips=.2); wh = M["white"]; dw, dh = .78, 1.92
    for a, b, z0, z1 in ((-w / 2, -dw / 2, 0, h), (dw / 2, w / 2, 0, h), (-dw / 2, dw / 2, dh, h)): box((b - a, .08, z1 - z0), (hx + (a + b) / 2, hy, (z0 + z1) / 2), mat=wh, bevel=.008)
    for s in (-1, 1): box((.08, d, h), (hx + s * w / 2, hy + d / 2, h / 2), mat=wh, bevel=.02); [box((.03, .05, h - .1), (hx + s * (w / 2 + .05), hy + .3 + .42 * k, h / 2), mat=wh, bevel=.01) for k in range(5)]
    box((w, .08, h), (hx, hy + d, h / 2), mat=wh, bevel=.02); box((w + .3, d + .3, .12), (hx, hy + d / 2, h + .06), (3, 0, 0), M["rd"], .03); [box((.07, .12, dh + .06), (hx + s * (dw / 2 + .03), hy - .03, dh / 2), mat=M["yel"], bevel=.01) for s in (-1, 1)]; box((dw + .20, .12, .08), (hx, hy - .03, dh + .05), mat=M["yel"], bevel=.01)
    quad(1.35, .63, (hx, hy - .06, dh + .38), (0, 0, 0), im("wc")); cyl(.13, .22, (hx + .92, hy - .12, 2.2), mat=M["dark"], n=20); ball(.12, (hx + .92, hy - .12, 2.05), glow("hl", "#ffd9a0", 9.0), seg=16); quad(.42, .54, (hx + .84, hy - .06, 1.45), (0, 0, 0), im("paper"))
    box((dw, .05, dh), (hx, hy + .9, dh / 2), mat=surf("in", "#cfe0e4", .4, coat=.3), bevel=0) if False else None

    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    def door(deg):
        a = math.radians(deg); c = (hx - dw / 2 + dw / 2 * math.cos(a), hy - .02 - dw / 2 * math.sin(a), dh / 2); box((dw, .05, dh), c, (0, 0, -deg), bl, .01); q = (hx - dw / 2 + dw * .88 * math.cos(a) - .05 * math.sin(a), hy - .02 - dw * .88 * math.sin(a) - .05 * math.cos(a), .98); ball(.045, q, M["steel"], seg=14)
        if deg == 0: cyl(.20, .05, (hx, hy - .05, 1.42), (90, 0, 0), M["steel"], n=28); quad(.44, .21, (hx, hy - .055, 1.02), (0, 0, 0), im("full"))
    add("shut", lambda: door(0)); add("open", lambda: door(118))
    # inside: wall with the roll holder, a bowl
    box((.05, d - .1, h - .1), (hx + w / 2 - .08, hy + d / 2, h / 2), mat=surf("tile", "#cfe6e8", .2, coat=.6, dirt=.1), bevel=0); box((w - .1, .05, h - .1), (hx, hy + d - .07, h / 2), mat=surf("tile2", "#bcdde2", .2, coat=.6, dirt=.1), bevel=0); box((w - .1, d - .1, .04), (hx, hy + d / 2, .02), mat=surf("tilef", "#7d9aa4", .3, coat=.4, dirt=.2), bevel=0); cyl(.22, .40, (hx + .1, hy + 1.62, .20), mat=surf("wcw", "#fbfcfc", .12, coat=1.0, dirt=.02), n=36, r2=.27, bevel=.03); box((.5, .2, .42), (hx + .1, hy + 2.0, .62), mat=surf("wcw", "#fbfcfc", .12, coat=1.0, dirt=.02), bevel=.05); area((hx, hy + 1.0, h - .15), (hx, hy + 1.0, 0), .5, 32, "#ffe8c4")
    # steel things around: containers, pipes, lamps, drums
    for x, y, z, c, q in ((2.6, 7.0, 0, "blue", 90), (2.6, 7.0, 2.6, "leg", 90), (7.4, 4.4, 0, "rd", 0), (-7.4, -9.2, 0, "leg", 0)):
        box((2.3, 5.6, 2.5), (x, y, z + 1.27), (0, 0, q), M[c], .05)
        for k in range(12): u = -2.6 + .47 * k; p = Vector((1.17, u, 0)); [box((.05, .16, 2.2), (x + math.cos(math.radians(q)) * s * p.x - math.sin(math.radians(q)) * p.y, y + math.sin(math.radians(q)) * s * p.x + math.cos(math.radians(q)) * p.y, z + 1.27), (0, 0, q), M[c], .015) for s in (-1, 1)]
    for k, c in enumerate(("yel", "rd", "blue")): z = .35 + .32 * k; tube([(8.4, -12, z), (8.4, 1.0, z), (8.4 - .2 * k, 1.6, z + .4), (8.2, 1.6, 4 + z)], .13, M[c], res=5, u=6); [cyl(.19, .10, (8.4, y, z), (90, 0, 0), M["steel"], n=20) for y in (-9, -5, -1)]
    for x, y, c in ((5.2, 5.0, "blue"), (5.9, 5.3, "redm"), (5.5, 4.3, "yel"), (-7.9, 7.0, "redm"), (-7.2, 7.6, "blue")): PR.drum(c).put((x, y, 0), (0, 0, 40 * x))
    C = PR.crate(); [C.put((x, y, z), (0, 0, a)) for x, y, z, a in ((-6.6, 5.6, 0, 8), (-6.5, 5.7, .6, -10), (5.0, -8.4, 0, 20))]
    lattice(M, (16, 24), 5.0, 1.6, -2, 34, 8, M["rd"], .26); crane(M, -14.5, 30, -2, -60, 9, 20)
    for x in (-5.8, 6.2): rod((x, 10.0, 0), (x, 10.0, 4.6), .07, M["yel"]); box((.8, .3, .3), (x, 9.8, 4.6), (35, 0, 0), M["dark"], .03); quad(.7, .22, (x, 9.63, 4.52), (35, 0, 0), glow("fl", "#fff0d0", 7.0))

    def paper():
        tp = M["tp"]
        for a, b, n in (((-W, -13, 1.2), (-W, 10.2, 1.2), 9), ((-W, 10.2, 1.2), (W, 10.2, 1.2), 7), ((W, -13, 1.2), (W, 10.2, 1.2), 9)):
            A, B = Vector(a), Vector(b)
            for k in range(n): p, q = A.lerp(B, k / n), A.lerp(B, (k + 1) / n); strip([p.lerp(q, t) + Vector((0, -.06, -.55 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 12)], .26, tp, side=(0, 0, 1))
        for a, b, s in (((hx - 1.2, hy - .1, 2.7), (-W, -2, 3.2), .8), ((hx + 1.2, hy - .1, 2.7), (2.6, 5.7, 5.2), .5), ((-5.8, 10, 4.7), (6.2, 10, 4.7), 1.0), ((2.6, 5.7, 5.2), (7.4, 2, 2.6), .6)): A, B = Vector(a), Vector(b); strip([A.lerp(B, t) + Vector((0, 0, -s * math.sin(math.pi * t))) for t in np.linspace(0, 1, 26)], .24, tp, twist=.6)
        for x, y, z0, z1, q in ((hx - 1.2, hy, .1, 2.6, 0), (hx + 1.22, hy, .1, 2.6, 1)): strip([(x + .04 * math.sin(7 * t), y - .1 - .05 * math.sin(5 * t + q), z1 + (z0 - z1) * t) for t in np.linspace(0, 1, 16)], .24, tp, side=(1, 0, 0))
        me = SH.roll_mesh(M); rr = random.Random(2)
        for k in range(70): o = bpy.data.objects.new("roll", me); o.scale = (.40,) * 3; lay = k % 6; i = k // 6; row = i // 5; col = i % 5; o.location = (hx + 1.62 + .29 * col + rr.uniform(-.02, .02), hy + .30 + .28 * row, .13 + .25 * lay); o.rotation_euler = (0, 0, rr.uniform(0, 6)); link(o)
    add("wrap", paper)
    FO_sky(); SUN_ = sun(Vector((.45, .62, -.64)), 3.6, "#ffeed4", 1.2); area((-1, -12, 7), (-2, 2, 1.2), 7, 520, "#eaf4ff"); area((-7, -3, 4), (-3, 3, 1.2), 4, 160, "#fff0d8")

    def pick(v):
        v = (v or "").split(".")
        for k, o in G.items():
            on = k in v if k in ("wrap",) else (k == "open") == (("open" in v or "wrap" in v) and "closed" not in v)
            for e in o: e.hide_render = not on
    return pick, dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=13)


def FO_sky():
    world_gradient("#c6d2da", "#8296a6", "#33525e", .95)


if __name__ == "__main__":
    import time, cv2
    A = sys.argv[1:]; I = []
    for k in A:
        reset(); TW._B.clear(); t0 = time.time()
        if k in "pw": rig(k == "w"); world_gradient("#c8d4dc", "#6a8098", "#30505c", .9); sun(Vector((.5, .6, -.6)), 4.0, "#ffe9c6", 1.0); c = dict(loc=(-52, -104, 13), target=(0, 0, 21), lens=27, roll=0)
        else: pick, q = deck(); pick(dict(d="", o="open", y="wrap")[k]); c = dict(d=dict(loc=(1.9, -7.4, 1.55), target=(-1.7, 1.2, 1.62), lens=25, roll=0), o=dict(loc=(-3.05, 3.05, 1.42), target=(-3.55, 4.55, 1.30), lens=34, roll=0), y=dict(loc=(-.6, -6.2, 1.40), target=(-3.4, 3.6, 1.62), lens=28, roll=0))[k]
        cycles(360, 640, 8, 4, 3, 3, 3); set_cam(c).data.clip_end = 3000; p = "/home/claude/jet/ship/pv/oil_%s.png" % k; render(p); print(k, "%.1f" % (time.time() - t0), len(bpy.data.objects), flush=True)
