"""Rooms on the boss's ship: bridge() with big windows, hall() with the smallest door, loo() with the round window; and pool(), where a man learns what a belly flop is.
Openings are left empty: the film puts the moving sea behind them."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/ship", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
import props3d as PR, town as TW, ships as SH, shop5 as S5
T7 = "/home/claude/jet/ship/tex/"


def mats():
    M = SH.mats(); M.update(pan=surf("c_pan", "#e9e4d6", .4, coat=.4, dirt=.10, var=.03), wal=surf("c_wal", "#8a4f28", .38, coat=.6, dirt=.12, var=.16, bump="wood", bstr=.08), flo=S5.planks("c_floor", "#8a5a34", "#a87044", .16, "y", .3, .6, .2), brass=surf("c_brass", "#e0a83a", .22, metal=1.0, dirt=.12), lea=surf("c_lea", "#7a1f16", .45, coat=.3, dirt=.12), des=surf("c_des", "#2b4a5e", .4, coat=.4, dirt=.1), scr=glow("c_scr", "#3fe0a8", 1.6), scr2=glow("c_scr2", "#59b8ff", 1.5), warm=glow("c_warm", "#ffd59a", 7.0), teal=surf("c_teal", "#2f7f8a", .4, coat=.4, dirt=.12), ceil=surf("c_ceil", "#f2efe6", .6, dirt=.08)); return M


def neutral(k=.55, h="#a9bcc8", z="#4a5a68", g="#1c2c34"): world_gradient(h, z, g, k)


# ------------------------------------------------------------------ the bridge.  Front = +y, windows from z = 1.02 to 2.02
BX, BY0, BY1, BH = 3.9, -2.7, 3.25, 2.36


def bridge(quick=False):
    M = mats(); m = S5.mats(); box((2 * BX + .4, BY1 - BY0 + .4, .2), (0, (BY0 + BY1) / 2, -.1), mat=M["flo"], bevel=0); box((2 * BX + .4, BY1 - BY0 + .4, .1), (0, (BY0 + BY1) / 2, BH + .05), mat=M["ceil"], bevel=0)
    for k in range(5): box((2 * BX, .10, .12), (0, BY0 + .7 + 1.25 * k, BH - .05), mat=M["wal"], bevel=.01)
    z0, z1 = 1.02, 2.04
    box((2 * BX + .3, .16, z0), (0, BY1 + .08, z0 / 2), mat=M["wal"], bevel=0); box((2 * BX + .3, .16, BH - z1), (0, BY1 + .08, (BH + z1) / 2), mat=M["wal"], bevel=0); n = 6
    for i in range(n + 1): x = -BX + 2 * BX * i / n; box((.13, .18, z1 - z0 + .1), (x, BY1 + .07, (z0 + z1) / 2), mat=M["wal"], bevel=.015); 
    for z in (z0, z1): box((2 * BX, .20, .07), (0, BY1 + .05, z), mat=M["brass"], bevel=.01)
    for s in (-1, 1):                                            # side walls with two windows each
        for a, b, q0, q1 in ((BY0 - .1, BY1 + .1, 0, z0), (BY0 - .1, BY1 + .1, z1, BH), (BY0 - .1, .55, z0, z1), (1.72, 1.86, z0, z1), (3.05, BY1 + .1, z0, z1)): box((.16, b - a, q1 - q0), (s * (BX + .08), (a + b) / 2, (q0 + q1) / 2), mat=M["wal"], bevel=0)
        for z in (z0, z1): box((.20, BY1 - .55, .07), (s * (BX + .05), (.55 + BY1) / 2, z), mat=M["brass"], bevel=.01)
    # back wall: panels, a door, a chart, a clock, shelves
    box((2 * BX + .3, .16, BH), (0, BY0 - .08, BH / 2), mat=M["pan"], bevel=0); box((2 * BX, .05, .9), (0, BY0 + .02, .45), mat=M["wal"], bevel=0); box((2 * BX, .08, .06), (0, BY0 + .03, .92), mat=M["brass"], bevel=.01); box((.86, .07, 2.0), (2.3, BY0 + .02, 1.0), mat=M["teal"], bevel=.03); ring = SH.ring_at(M["brass"], (2.3, BY0 + .05, 1.52), (0, 1, 0), .17, .03); cyl(.17, .03, (2.3, BY0 + .06, 1.52), (90, 0, 0), M["glass"], n=30); ball(.045, (1.98, BY0 + .10, 1.0), M["brass"], seg=16)
    quad(1.5, .485, (0, BY0 + .02, 2.02), (0, 0, 180), picture("p_bro", T7 + "n_bro.png", .4, coat=.3, alpha=True)); quad(1.45, 1.02, (-.9, BY0 + .03, 1.42), (0, 0, 180), picture("p_map", "/home/claude/jet/sub/tex/n_map.png", .6)); box((1.55, .03, 1.12), (-.9, BY0 + .015, 1.42), mat=M["wal"], bevel=.01)
    cyl(.17, .06, (-2.35, BY0 + .05, 1.80), (90, 0, 0), M["brass"], n=36, bevel=.015); cyl(.145, .02, (-2.35, BY0 + .085, 1.80), (90, 0, 0), M["ceil"], n=36); rod((-2.35, BY0 + .10, 1.80), (-2.35, BY0 + .10, 1.90), .008, M["dark"]); rod((-2.35, BY0 + .10, 1.80), (-2.28, BY0 + .10, 1.78), .010, M["dark"]); ring_ = S5.ring_(dict(red=M["org"], white=M["line"]), (-BX + .10, -1.3, 1.55), .30)
    # the console under the windows
    box((2 * BX - .5, .62, .82), (0, BY1 - .40, .41), mat=M["des"], bevel=.03); mesh("slope", [(-BX + .25, BY1 - .76, .80), (BX - .25, BY1 - .76, .80), (BX - .25, BY1 - .12, 1.00), (-BX + .25, BY1 - .12, 1.00)], [(0, 1, 2, 3)], M["dark"]); r = random.Random(3); ang = math.degrees(math.atan2(.20, .64))
    for k in range(9):
        x = -3.3 + .82 * k; zc = .915
        if k % 3 != 1: box((.46, .30, .03), (x, BY1 - .44, zc), (ang, 0, 0), M["dark"], .01); box((.40, .24, .035), (x, BY1 - .445, zc + .004), (ang, 0, 0), M[("scr", "scr2")[k % 2]], .005)
        else:
            for i in range(5):
                for j in range(3): box((.045, .045, .03), (x - .15 + .075 * i, BY1 - .55 + .10 * j, .883 + .031 * j), (ang, 0, 0), M[("rd_", "yel", "line", "teal")[r.randrange(1, 4)]], .008)
    for x in (-.55,): rod((x, BY1 - .86, .62), (x, BY1 - 1.0, 1.0), .05, M["brass"]); w = [(x + .33 * math.cos(t), BY1 - 1.02 + .05 * math.sin(t), 1.02 + .33 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 30, endpoint=False)]; tube(w, .026, M["wal"], cyclic=True, res=4, u=2); [rod((x, BY1 - 1.02, 1.02), (x + .42 * math.cos(t), BY1 - 1.02, 1.02 + .42 * math.sin(t)), .017, M["wal"], n=10) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)]; cyl(.07, .06, (x, BY1 - 1.04, 1.02), (90, 0, 0), M["brass"], n=24, bevel=.01)
    # captain's chair on the right, a table in the middle with rails round its edge
    cyl(.05, .5, (2.35, 1.2, .25), mat=M["steel"], n=20); box((.62, .60, .14), (2.35, 1.2, .56), mat=M["lea"], bevel=.05); box((.62, .14, .72), (2.35, .92, .94), (8, 0, 0), M["lea"], .05); [box((.08, .5, .07), (2.35 + s * .35, 1.2, .78), mat=M["wal"], bevel=.02) for s in (-1, 1)]
    tx, ty = TAB; box((1.7, .92, .055), (tx, ty, .78), mat=M["wal"], bevel=.012); [box((1.7, .025, .035), (tx, ty + s * .45, .822), mat=M["brass"], bevel=.005) for s in (-1, 1)]; [box((.025, .92, .035), (tx + s * .84, ty, .822), mat=M["brass"], bevel=.005) for s in (-1, 1)]; cyl(.09, .76, (tx, ty, .38), mat=M["brass"], n=28); cyl(.30, .04, (tx, ty, .02), mat=M["brass"], n=36)
    quad(.62, .44, (tx + .42, ty + .12, .8095), (-90, 0, 8), picture("p_map2", "/home/claude/jet/sub/tex/n_map.png", .6)) if False else None
    # lamps
    for x, y in ((-1.7, .5), (1.7, .5), (0, -1.5)): cyl(.13, .10, (x, y, BH - .10), mat=M["brass"], n=28, r2=.07); ball(.075, (x, y, BH - .17), M["warm"], seg=16); point((x, y, BH - .32), 26, "#ffcf96", .10)
    for s in (-1, 1): rod((s * 1.9, BY1 - .02, z1 - .02), (s * 1.9 - .35, BY1 + .20, z0 + .30), .012, M["dark"])
    neutral(.50); area((0, BY1 + 1.6, 1.9), (0, 0, 1.2), 6.5, 330, "#a8c8dc"); [area((s * (BX + 1.4), 1.9, 1.8), (0, 1.0, 1.2), 2.4, 90, "#a8c8dc") for s in (-1, 1)]; area((0, -1.4, 2.2), (0, 2.6, 1.4), 2.4, 60, "#ffd9a8"); area((-.3, 3.0, 2.25), (-.9, -.6, 1.2), 2.0, 40, "#ffe4c4")
    return (lambda v: None), dict(bounces=6, diffuse=4, glossy=4, thr=.05, spp=14)


TAB = (.15, 1.25)


# ------------------------------------------------------------------ the corridor with the smallest door on the ship
def hall(quick=False):
    M = mats(); W = 1.55; L0, L1, H = -6.4, .35, 2.35; box((2 * W, L1 - L0 + .2, .2), (0, (L0 + L1) / 2, -.1), mat=surf("h_lino", "#2f6f78", .22, coat=.6, dirt=.2, var=.06), bevel=0); box((2 * W, L1 - L0, .1), (0, (L0 + L1) / 2, H + .05), mat=M["ceil"], bevel=0)
    for s in (-1, 1):
        box((.12, L1 - L0, H), (s * (W + .06), (L0 + L1) / 2, H / 2), mat=M["pan"], bevel=0); box((.05, L1 - L0, .10), (s * (W - .02), (L0 + L1) / 2, .05), mat=M["dark"], bevel=0); tube([(s * (W - .07), y, .98) for y in np.linspace(L0, L1 - .1, 8)], .026, M["wal"], res=5); [rod((s * W, y, .98), (s * (W - .07), y, .98), .015, M["brass"]) for y in np.arange(L0 + .5, L1, 1.1)]
        for y in np.arange(L0 + .55, L1, 1.1): box((.02, .03, H), (s * (W - .005), y, H / 2), mat=M["steel"], bevel=0)
        for y in ((-1.75, -4.6) if s < 0 else (-2.6, -5.4)): box((.06, .84, 1.96), (s * (W - .01), y, .98), mat=M["teal"], bevel=.03); box((.05, .96, 2.06), (s * W, y, 1.02), mat=M["steel"], bevel=.02); SH.ring_at(M["brass"], (s * (W - .06), y, 1.5), (-s, 0, 0), .15, .025); cyl(.15, .03, (s * (W - .05), y, 1.5), (0, 90, 0), M["warm"] if y in (-1.75, -5.4) else M["glass"], n=30); ball(.04, (s * (W - .10), y + .32, .98), M["brass"], seg=14)
    for y in np.arange(L0 + .3, L1, 1.1): box((2 * W, .07, .09), (0, y, H - .045), mat=M["pan"], bevel=.01)
    for x, c in ((-.95, "red"), (-.72, "teal"), (.9, "yel")): tube([(x, L0, H - .20), (x, L1, H - .20)], .055, M[c], res=5)
    # the end wall: one door, much too small for him
    dw, dh = .62, 1.42; b = L1; wa = M["wal"]
    for a0, a1, z0, z1 in ((-W, -dw / 2, 0, H), (dw / 2, W, 0, H), (-dw / 2, dw / 2, dh + .12, H), (-dw / 2, dw / 2, 0, .12)): box((a1 - a0, .1, z1 - z0), ((a0 + a1) / 2, b, (z0 + z1) / 2), mat=wa, bevel=0)
    for s in (-1, 1): box((.08, .16, dh + .10), (s * (dw / 2 + .03), b - .03, .12 + dh / 2), mat=M["brass"], bevel=.02)
    for z in (.12, .12 + dh): box((dw + .14, .16, .08), (0, b - .03, z), mat=M["brass"], bevel=.02)
    box((dw, .05, dh), (0, b - .01, .12 + dh / 2), mat=M["teal"], bevel=.03); SH.ring_at(M["brass"], (0, b - .05, 1.16), (0, -1, 0), .13, .024); cyl(.13, .03, (0, b - .045, 1.16), (90, 0, 0), M["warm"], n=30); ball(.045, (.22, b - .09, .84), M["brass"], seg=16); quad(.98, .457, (0, b - .06, 1.88), (0, 0, 0), picture("p_wc", T7 + "n_wc.png", .4, coat=.3, alpha=True))
    cyl(.10, .16, (.86, b - .13, 1.90), mat=M["brass"], n=26, r2=.06); ball(.075, (.86, b - .13, 1.80), M["warm"], seg=16); point((.80, b - .32, 1.76), 16, "#ffcf96", .08)
    for y in (-.9, -2.9, -4.9): cyl(.13, .07, (.15, y, H - .06), mat=M["brass"], n=28); ball(.08, (.15, y, H - .12), M["warm"], seg=16); point((.15, y, H - .30), 26, "#ffd4a0", .10)
    PR.extinguisher().put((W - .16, -.75, .75), (0, 0, -90)); neutral(.35); area((0, L0 + .3, 1.9), (0, 0, 1.1), 1.8, 60, "#ffe9cc")
    return (lambda v: None), dict(bounces=6, diffuse=4, glossy=4, thr=.05, spp=14)


# ------------------------------------------------------------------ the toilet.  He sits at (0, .55), facing the lens (-y); round window in the right wall
WIN = (1.02, .78, 1.46, .27)                                   # x of the wall, y, z, radius


def loo(quick=False):
    M = mats(); W, Y1, H = 1.02, 1.32, 2.2; pn = surf("l_pan", "#dfe9e6", .3, coat=.6, dirt=.12, var=.03); tl = surf("l_tile", "#3a8a96", .25, coat=.7, dirt=.15, var=.10); box((2 * W + .3, 3.4, .2), (0, -.3, -.1), mat=surf("l_flo", "#6a7f88", .3, coat=.5, dirt=.25), bevel=0); box((2 * W + .3, 3.4, .1), (0, -.3, H + .05), mat=M["ceil"], bevel=0)
    wx, wy, wz, wr = WIN; n = 40                                                                      # right wall with a round hole
    V, F = [], []; k_ = math.atan2(.60, .52); a = np.array(sorted(set(np.round(np.concatenate([np.linspace(0, 2 * math.pi, 40, endpoint=False), [k_, math.pi - k_, math.pi + k_, 2 * math.pi - k_]]), 6)))); n = len(a); sq = []
    for t in a: d = max(abs(math.cos(t)) / .52, abs(math.sin(t)) / .60); sq.append((wy + math.cos(t) / d, wz + math.sin(t) / d))
    V = [(W, wy + wr * math.cos(t), wz + wr * math.sin(t)) for t in a] + [(W, p, q) for p, q in sq] + [(W + .14, wy + wr * math.cos(t), wz + wr * math.sin(t)) for t in a]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [((i + 1) % n, i, 2 * n + i, 2 * n + (i + 1) % n) for i in range(n)]; mesh("rw", V, F, pn)
    y0, y1, z0, z1 = min(p for p, _ in sq), max(p for p, _ in sq), min(q for _, q in sq), max(q for _, q in sq)
    for a0, a1, b0, b1 in ((-2.0, y0 + .002, 0, H), (y1 - .002, Y1 + .1, 0, H), (y0, y1, 0, z0 + .002), (y0, y1, z1 - .002, H)): mesh("rw2", [(W, a0, b0), (W, a1, b0), (W, a1, b1), (W, a0, b1)], [(3, 2, 1, 0)], pn)
    SH.ring_at(M["brass"], (W - .05, wy, wz), (-1, 0, 0), wr + .045, .040); [ball(.020, (W - .075, wy + (wr + .045) * math.cos(t), wz + (wr + .045) * math.sin(t)), M["brass"], seg=12) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    box((.12, 3.4, H), (-W - .06, -.3, H / 2), mat=pn, bevel=0); box((2 * W + .3, .12, H), (0, Y1 + .06, H / 2), mat=pn, bevel=0)
    for z in (.95,): box((2 * W, .03, .05), (0, Y1 - .01, z), mat=M["wal"], bevel=.01); [box((.03, 3.2, .05), (s * (W - .012), -.3, z), mat=M["wal"], bevel=.01) for s in (-1, 1)]
    box((2 * W, .02, .93), (0, Y1 - .005, .465), mat=tl, bevel=0); [box((.02, 3.2, .93), (s * (W - .005), -.3, .465), mat=tl, bevel=0) for s in (-1, 1)]
    for k in range(9): box((.012, .026, .93), (-.92 + .23 * k, Y1 - .008, .465), mat=M["line"], bevel=0)
    for z in (.23, .46, .70): box((2 * W, .026, .012), (0, Y1 - .008, z), mat=M["line"], bevel=0); [box((.026, 3.2, .012), (s * (W - .008), -.3, z), mat=M["line"], bevel=0) for s in (-1, 1)]
    for k in range(12): [box((.026, .012, .93), (s * (W - .008), Y1 - .2 - .23 * k, .465), mat=M["line"], bevel=0) for s in (-1, 1)]
    wc = surf("wcw", "#fbfcfc", .12, coat=1.0, dirt=.02); cyl(.22, .40, (0, .72, .20), mat=wc, n=40, r2=.29, bevel=.03); box((.56, .24, .48), (0, 1.16, .72), mat=wc, bevel=.05); box((.60, .28, .06), (0, 1.16, .98), mat=wc, bevel=.02); cyl(.30, .05, (0, .70, .425), mat=M["wal"], n=40, bevel=.015); rod((0, 1.24, 1.0), (0, 1.24, 2.0), .035, M["brass"]); box((.42, .26, .30), (0, 1.17, 1.98), mat=wc, bevel=.04); rod((.27, 1.10, 1.92), (.27, 1.10, 1.45), .010, M["brass"]); ball(.035, (.27, 1.10, 1.43), M["wal"], seg=14)
    # roll holder at the left (empty: he takes the roll), a stack of rolls, a small picture, a lamp
    rod((-W, .28, 1.02), (-W + .16, .28, 1.02), .012, M["brass"]); me = SH.roll_mesh(M); r = random.Random(3)
    for k in range(9): o = bpy.data.objects.new("roll", me); o.scale = (.19,) * 3; o.location = (-W + .11 + .15 * (k % 3), Y1 - .12 - .15 * (k // 3 if k < 9 else 0) * .0 - (.14 if k // 3 == 1 else 0), .06 + .118 * (k // 3)); o.rotation_euler = (0, 0, r.uniform(0, 6)); link(o)
    for k in range(6): o = bpy.data.objects.new("roll", me); o.scale = (.19,) * 3; o.location = (-.72 + .15 * (k % 3), Y1 - .10, 1.045 + .118 * (k // 3)); o.rotation_euler = (0, 0, r.uniform(0, 6)); link(o)
    box((.62, .20, .025), (-.58, Y1 - .10, .975), mat=M["wal"], bevel=.005)
    quad(.40, .30, (-.60, Y1 - .012, 1.66), (0, 0, 0), picture("p_ship", T7 + "n_sjef.png", .5, alpha=True)); box((.48, .02, .36), (-.60, Y1 - .006, 1.66), mat=M["navy"], bevel=.01)
    cyl(.12, .10, (0, .2, H - .06), mat=M["brass"], n=28, r2=.07); ball(.07, (0, .2, H - .12), M["warm"], seg=16); point((0, .1, H - .30), 22, "#ffd4a0", .08); neutral(.42); area((0, -1.9, 1.8), (0, .5, 1.0), 1.4, 34, "#ffeed8"); area((wx + .5, wy, wz + .1), (0, .4, 1.1), .6, 26, "#bcd8ea")
    return (lambda v: None), dict(bounces=6, diffuse=4, glossy=4, thr=.05, spp=14)


# ------------------------------------------------------------------ the swimming pool: water level z = 0, he falls flat along x
def pool(quick=False):
    M = mats(); r = random.Random(3); tile = surf("p_tile", "#e8f2f2", .25, coat=.6, dirt=.1, var=.03); N = 26
    x = np.linspace(-14, 14, 160); y = np.linspace(-7.9, 7.0, 120); X, Y = np.meshgrid(x, y); Z = .018 * np.sin(2.1 * X + .7 * Y) * np.cos(1.7 * Y - .4 * X) + .010 * np.sin(5.3 * X - 3 * Y) + .008 * np.cos(4 * Y + 2.7 * X); from land import grid; w = bpy.data.materials.new("pwat"); w.use_nodes = True; b = w.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#1fb4d8"); b.inputs["Roughness"].default_value = .04; b.inputs["Specular IOR Level"].default_value = .7; b.inputs["Emission Color"].default_value = lin("#10a0c8"); b.inputs["Emission Strength"].default_value = .10; grid("water", np.stack([X, Y, Z], -1), w)
    for q in (-3.2, .0 + 2.4, 5.0): [cyl(.075, .13, (-14 + .17 * k, q, .035), (0, 90, 0), M["red" if (k // 6) % 2 else "line"], n=14, bevel=.02) for k in range(165)] if q != .0 else None
    box((30, 6, .5), (0, 10.0, .12), mat=tile, bevel=.05); box((30, .35, .12), (0, 7.1, .39), mat=M["teal"], bevel=.03); [box((.02, 6, .01), (-14.5 + .6 * k, 10, .375), mat=M["teal"], bevel=0) for k in range(50)]; [box((30, .02, .01), (0, 7.4 + .6 * k, .376), mat=M["teal"], bevel=0) for k in range(9)]
    # wall with high windows and a clock, a ladder, starting blocks
    box((30, .3, 6.2), (0, 13.0, 3.2), mat=surf("p_wall", "#f4e6c4", .7, dirt=.12, var=.05), bevel=0); box((30, .1, 1.3), (0, 12.8, .95), mat=surf("p_wain", "#2f8f9a", .3, coat=.6, dirt=.1), bevel=0); [(quad(2.2, 2.7, (-11.2 + 3.2 * k, 12.80, 4.2), (0, 0, 0), glow("pwin", "#dff2ff", 2.6)), [box((.10, .12, 2.8), (-11.2 + 3.2 * k + q, 12.78, 4.2), mat=M["line"], bevel=.01) for q in (-1.15, 0, 1.15)], [box((2.4, .12, .10), (-11.2 + 3.2 * k, 12.78, 4.2 + q), mat=M["line"], bevel=.01) for q in (-1.4, .4, 1.4)]) for k in range(8)]
    for x in (-3.4, 0.2, 3.8): box((.8, .8, .55), (x, 8.0, .65), mat=M["line"], bevel=.05); box((.8, .9, .06), (x, 8.0, .95), (6, 0, 0), M["teal"], .02)
    [tube([(2.0 + q, 7.9, .4), (2.0 + q, 7.7, 1.3), (2.0 + q, 7.2, 1.3), (2.0 + q, 6.9, .4), (2.0 + q, 6.9, -.6)], .035, M["steel"], res=5) for q in (0, .55)]; PR.bench(2.4).put((-6.2, 11.8, .37), (0, 0, 180)); PR.bench(2.4).put((6.4, 11.8, .37), (0, 0, 180)); S5.ring_(dict(red=M["org"], white=M["line"]), (-1.0, 12.7, 2.0), .45) if False else None
    neutral(.8, "#dcebf2", "#b8ccd8", "#4aa0b0"); sun(Vector((.35, .5, -.75)), 3.2, "#fff0d4", 1.0); area((-3, -7, 5), (0, 0, .6), 5, 420, "#fff4e4")
    return (lambda v: None), dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=13)
