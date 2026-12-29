"""The smaller sets: ship (the deck far out at sea), ctrl (control room), air (high over the coast; variant cab = the cut rocket with a driver's seat), edge (edge of space), deep (sea floor with old rockets), tv (a television on a shelf in the diner)."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/rkt", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import town as TW
import flora as FL
import flo as FO
from land import grid, fbm
import rocket as RK
from rdim import *

T6 = "/home/claude/jet/rkt/tex/"
Q = dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=14)


def picker(G, so=None):
    def pick(v):
        v = (v or "").split(".")
        for k, o in G.items():
            for e in o: e.hide_render = k not in v
        pick.sun0 = tuple(FO.SUN_L)
    if so is not None: pick.aim = lambda d: setattr(so, "rotation_euler", Vector(d).normalized().to_track_quat("-Z", "Y").to_euler())
    pick.sun0 = tuple(FO.SUN_L); return pick


def adder(G):
    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    return add


def ship(quick=False):
    """Deck at z = 0, sea at z = -3.6."""
    G = {}; add = adder(G); RK.ship(); xs = np.concatenate([np.linspace(-9000, -130, 50), np.linspace(-120, 120, 150), np.linspace(130, 9000, 50)]); X, Y = np.meshgrid(xs, xs); d = np.maximum(np.abs(X) - 23, np.abs(Y) - 14); grid("sea", np.stack([X, Y, np.full_like(X, -3.6)], -1), TW.sea_mat("fsea", "#0b5c86", "#1793ad", "#5fd6cc"), attrs=dict(near=.42 * np.exp(-np.maximum(0, d) / 7)))
    def st(): e = RK.his(False, True, "open", "open"); e.location = (0, 0, -LEG_Z); e.rotation_euler = (0, 0, math.radians(20))
    add("his", st); so = sun(FO.SUN_L, 5.0, "#ffe9c6", .8); FO.sky(.95); return picker(G, so), Q


# ------------------------------------------------------------------ control room
CX, CY0, CY1, CH = 6.4, -5.2, 6.4, 4.6


def console(m, w=3.6, mon=True):
    with Bag("console%d%d" % (int(w * 10), mon), False) as b:
        box((w, .95, .08), (0, 0, .78), mat=m["top"], bevel=.03); box((w - .1, .08, .74), (0, .40, .40), mat=m["body"], bevel=.02); [box((.08, .8, .76), (s * (w / 2 - .06), 0, .38), mat=m["body"], bevel=.02) for s in (-1, 1)]; box((w, .34, .30), (0, .34, .95), (24, 0, 0), m["body"], .03)
        n = int(w / .16)
        for i in range(n):
            for j in range(2): cyl(.034, .035, (-w / 2 + .16 + (w - .3) * i / (n - 1), .279 + (j - .5) * .135 * .913, 1.090 + (j - .5) * .135 * .407), (24, 0, 0), m["grn"], n=14)
        box((w + .02, .02, .16), (0, .45, .45), mat=m["org"], bevel=.005)
        for x in np.arange(-w / 2 + .7, w / 2 - .3, 1.15) if mon else (): box((.80, .05, .50), (x, .50, 1.36), (6, 0, 0), m["body"], .03); quad(.72, .41, (x, .468, 1.365), (6, 0, 0), m["scr"][int(x * 7) % 3]); quad(.72, .41, (x, .53, 1.365), (6, 0, 180), m["body"]); box((.46, .17, .025), (x, -.12, .835), mat=m["key"], bevel=.008)
    return b


def ctrl(quick=False):
    G = {}; TM = TW.mats(); m = dict(top=surf("cttop", "#dfe4e8", .35, coat=.4, dirt=.08), body=surf("ctbody", "#2b4a5e", .45, coat=.3, dirt=.08, var=.04), key=surf("ctkey", "#f2efe6", .5, dirt=.08), grn=glow("ctgrn", "#3dff86", 5.0), scr=[picture("ctscr%d" % k, T6 + "r_scr%d.png" % (0, 2, 3)[k], .3, emit=1.5) for k in range(3)], wall=surf("ctwall", "#24485e", .7, dirt=.08, var=.04), pan=surf("ctpan", "#336780", .6, coat=.2, dirt=.08), floor=surf("ctfl", "#3a4a58", .30, coat=.4, dirt=.15, var=.05), org=surf("ctorg", "#f0651c", .4, coat=.3))
    box((2 * CX, CY1 - CY0, .2), (0, (CY0 + CY1) / 2, -.1), mat=m["floor"], bevel=0); box((2 * CX, CY1 - CY0, .2), (0, (CY0 + CY1) / 2, CH + .1), mat=m["wall"], bevel=0)
    for y, s in ((CY1, 1), (CY0, -1)): box((2 * CX, .2, CH), (0, y + s * .1, CH / 2), mat=m["wall"], bevel=0)
    for s in (-1, 1): box((.2, CY1 - CY0, CH), (s * (CX + .1), (CY0 + CY1) / 2, CH / 2), mat=m["wall"], bevel=0); [box((.06, 1.7, 2.5), (s * (CX - .03), CY0 + 1.2 + 1.95 * k, 2.3), mat=m["pan"], bevel=.03) for k in range(6)]; box((.10, CY1 - CY0, .10), (s * (CX - .04), (CY0 + CY1) / 2, 3.75), mat=glow("ctled", "#8fe0ff", 3.0), bevel=0); box((.08, CY1 - CY0, .30), (s * (CX - .04), (CY0 + CY1) / 2, .75), mat=m["org"], bevel=0)
    # screens on the front wall
    big = [picture("ctbig%d" % k, T6 + "r_scr%d.png" % k, .3, emit=2.0) for k in range(4)]
    for x, w, h, k, z in ((0, 5.0, 2.8, 0, 2.55), (-4.35, 3.1, 1.75, 1, 3.05), (4.35, 3.1, 1.75, 2, 3.05)): box((w + .18, .12, h + .18), (x, CY1 - .05, z), mat=m["body"], bevel=.04); quad(w, h, (x, CY1 - .13, z), (0, 0, 0), big[k])
    # back wall: clocks, name
    quad(5.2, 1.0, (0, CY0 + .03, 3.35), (0, 0, 180), picture("r_ctrl", T6 + "r_ctrl.png", .4, alpha=True, emit=.3))
    for x in (-4.6, 4.6): cyl(.62, .08, (x, CY0 + .06, 2.9), (90, 0, 0), m["top"], n=56, bevel=.02); cyl(.54, .02, (x, CY0 + .11, 2.9), (90, 0, 0), m["key"], n=56); [box((.05, .02, .13 if k % 3 else .2), (x + .44 * math.sin(k * math.pi / 6), CY0 + .125, 2.9 + .44 * math.cos(k * math.pi / 6)), (0, 30 * k, 0), m["body"], 0) for k in range(12)]; box((.05, .03, .40), (x + .06, CY0 + .13, 3.05), (0, 20, 0), m["org"], 0); box((.05, .03, .28), (x - .10, CY0 + .13, 2.84), (0, 60, 0), m["body"], 0)
    for x in (-2.2, 2.2): box((1.5, .06, 1.5), (x, CY0 + .04, 1.7), mat=m["pan"], bevel=.03); quad(1.35, 1.35 * 9 / 16, (x, CY0 + .08, 1.75), (0, 0, 180), big[3 if x > 0 else 2])
    c = console(m, 4.6); console(m, 4.6, False).put((0, 1.5, 0)); c.put((0, -2.2, .0)); c2 = console(m, 2.4); [c2.put((s * 4.5, 1.1, 0), (0, 0, s * 16)) for s in (-1, 1)]; [c2.put((s * 4.5, -2.6, 0), (0, 0, s * 16)) for s in (-1, 1)]
    # light: cool from the screens, warm from above
    world_gradient("#4a6a80", "#2a4256", "#1c2a36", .8); area((0, CY1 - .5, 2.7), (0, 0, 1.2), 4.5, 210, "#a8dcff"); area((-3.0, 4.6, 4.2), (0, .8, 1.3), 2.2, 210, "#fff0d8"); area((3.2, 4.0, 4.2), (0, .8, 1.3), 2.0, 150, "#ffe6c8"); area((-2.6, -3.2, 4.3), (0, 0, 1.0), 2.4, 170, "#fff0d8"); area((2.6, -3.6, 4.3), (0, 2, 1.0), 2.4, 170, "#ffe6c8"); area((0, -4.6, 3.6), (0, 1.5, 1.6), 3.0, 170, "#eaf4ff"); return picker(G), dict(Q, bounces=6, diffuse=4)


# ------------------------------------------------------------------ in the air
def coastmat():
    """Land, beach and sea seen from far above, by the point value 'c' (0 sea .. 1 land)."""
    if "aircoast" in K._mat: return K._mat["aircoast"]
    m = bpy.data.materials.new("aircoast"); m.use_nodes = True; N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; a = N.add("ShaderNodeAttribute"); a.attribute_name = "near"; r = N.add("ShaderNodeValToRGB"); N.link(a.outputs["Fac"], r.inputs[0]); e = r.color_ramp; P = ((0.0, "#0b5c86"), (.30, "#1384a4"), (.44, "#4fd0c8"), (.490, "#d8f6ee"), (.500, "#f6e6bc"), (.545, "#ecd9a2"), (.56, "#8fb35a"), (.75, "#6f9c48"), (1.0, "#5a8a44"))
    while len(e.elements) < len(P): e.elements.new(.5)
    for el, (p, c) in zip(e.elements, P): el.position = p; el.color = lin(c)
    b.inputs["Roughness"].default_value = .7; b.inputs["Specular IOR Level"].default_value = .2; N.link(r.outputs[0], b.inputs["Base Color"]); K._mat["aircoast"] = m; return m


ALT = 1500.0


def air(quick=False):
    """Level z = 0 is far above the coast; the ship is a small plate on the water below."""
    G = {}; add = adder(G); q = np.sign(np.linspace(-1, 1, 900)) * np.abs(np.linspace(-1, 1, 900)) ** 2.6 * 40000; X, Y = np.meshgrid(q, q); c = Y - 300 + 260 * fbm(X, Y, .0009, 8, 4) + 60 * fbm(X, Y, .006, 3, 3); v = np.clip(.5 + np.where(c > 0, c / 700, c / 1500), 0, 1); v = np.where(c > 60, np.clip(v + .22 * fbm(X, Y, .004, 12, 4) + .10 * fbm(X, Y, .02, 6, 3), .565, 1), v); g = grid("low", np.stack([X, Y, np.full_like(X, -ALT)], -1), coastmat(), attrs=dict(near=v))
    s = RK.ship(); s.location = (60, -420, -ALT + 8); s.scale = (3, 3, 3); clouds(((-900, -500, -700, 260), (700, -900, -820, 330), (-300, 700, -760, 300), (1300, 300, -640, 300), (-1500, 400, -600, 340), (300, -1700, -560, 380), (-1700, -1500, -520, 420), (1900, -1500, -600, 420), (-90, -300, -900, 150), (420, 120, -980, 170), (0, 2400, -500, 500), (-2600, 2000, -420, 520), (2700, 1800, -420, 520)))
    rd = surf('airroad', '#d9d4c8', .9); [box((9, 1500, 1), (x, 1150, -ALT + 2), (0, 0, q), rd, 0) for x, q in ((-700, 8), (-120, -4), (460, 6), (1050, -7))]; box((4200, 10, 1), (100, 980, -ALT + 2.2), (0, 0, 5), rd, 0)
    M = TW.mats(); r = random.Random(4); [FO.deco(i % 7, 10, 8, 2 + i % 3).put((r.uniform(-1500, 1500), r.uniform(620, 1100), -ALT), (0, 0, r.uniform(-20, 20)), r.uniform(4, 7)) for i in range(40)]
    add("cab", cab); so = sun(FO.SUN_L, 5.0, "#ffe9c6", .8); FO.sky(1.0); return picker(G, so), Q


def clouds(L):
    """Heaped white clouds: (x, y, z, size)."""
    m = surf("acloud", "#ffffff", 1.0, dirt=0, var=0, spec=0.0, emit="#cfe0f2", estr=.22)
    for i, (x, y, z, s) in enumerate(L):
        r = random.Random(i + 3)
        for k in range(64):
            a = r.uniform(0, 6.28); q = r.random() ** .55; h = (1 - q * q) * .46; ball(s * r.uniform(.12, .27) * (1.15 - .62 * q), (x + s * q * math.cos(a), y + s * .62 * q * math.sin(a), z + s * h * r.uniform(.3, 1.0)), m, seg=20)


def cab():
    """A rocket cut open like a doll's house: seat, dashboard, and a column with nothing on it."""
    m = RK.mats(); R_ = 1.55; z0, z1 = -1.15, 2.05; th = np.linspace(math.radians(8), math.radians(172), 60)
    def wall(r, mat, flip, za, zb): V = [(r * math.cos(t), r * math.sin(t), z) for z in (za, zb) for t in th]; n = len(th); F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; mesh("cw", V, F if flip else [f[::-1] for f in F], mat, smooth=60)
    wall(R_, m["white"], True, -9, 9); wall(R_ - .12, m["inn"], False, z0, z1)
    for s in (0, -1): t = th[s]; box((.13, .05, 18), ((R_ - .06) * math.cos(t), (R_ - .06) * math.sin(t), 0), (0, 0, math.degrees(t)), m["org"], .01)
    for z in (z0, z1): cyl(R_ - .02, .14, (0, 0, z), mat=m["org"], n=80, bevel=.02) if False else mesh("fl", [((R_ - .02) * math.cos(t), (R_ - .02) * math.sin(t), z + d) for d in (-.07, .07) for t in th], [tuple(range(len(th) - 1, -1, -1)), tuple(range(len(th), 2 * len(th)))] + [(i, (i + 1) % len(th), len(th) + (i + 1) % len(th), len(th) + i) for i in range(len(th))], m["org"])
    # room above and below: tanks
    ball(1.25, (0, .15, z1 + 1.75), m["steel"], seg=48); ball(1.25, (0, .15, z0 - 1.75), m["steel"], seg=48)
    # seat, dashboard, empty column
    box((.95, .80, .20), (.42, .30, z0 + .55), mat=m["seat"], bevel=.08, seg=4); box((.22, .80, 1.10), (.92, .30, z0 + 1.10), (0, 10, 0), m["seat"], .08, 4); cyl(.10, .45, (.42, .30, z0 + .25), mat=m["steel"], n=24); box((.42, 1.10, .42), (-1.02, .42, z0 + 1.02), (0, -14, 0), m["dark"], .06, 3); cyl(.10, .75, (-1.02, .42, z0 + .45), mat=m["dark"], n=24)
    for i, c in enumerate(("#ff5a4a", "#ffd23f", "#5fd35a")): cyl(.055, .03, (-.93 + .02, -.05 + .22 * i, z0 + 1.26), (0, -14, 0), glow("cbt%d" % i, c, 2.5), n=20)
    rod((-.86, .10, z0 + 1.02), (-.52, .10, z0 + 1.24), .035, m["steel"], n=20); cyl(.075, .05, (-.50, .10, z0 + 1.255), (0, 57, 0), m["steel"], n=24, bevel=.012)
    lathe = RK.lathe; o = lathe([(-.03, .0), (-.03, .30), (.03, .30), (.03, .24), (-.01, .24), (-.01, 0)], m["steel"], "y", 40); o.location = (.12, 1.30, z0 + 2.25); cyl(.235, .02, (.12, 1.28, z0 + 2.25), (90, 0, 0), glow("cwin", "#cfeeff", 1.4), n=40)
    area((-.3, -2.8, 2.6), (0, .4, .2), 1.6, 120, "#fff0dc")


# ------------------------------------------------------------------ edge of space
RE = 4200.0
EDGE = 210.0


def edge(quick=False):
    """The round earth below (its middle at z = -RE - EDGE); black sky with stars.  The film adds the blue rim."""
    n1, n2 = 1100, 700; az = np.linspace(-math.pi, math.pi, n1); th = np.linspace(0, .62, n2); A_, T_ = np.meshgrid(az, th); X, Y, Z = RE * np.sin(T_) * np.cos(A_), RE * np.sin(T_) * np.sin(A_), RE * np.cos(T_) - RE - EDGE
    c = 330 - np.hypot((X + 150) * 1.0, (Y - 900) * .42) + 170 * fbm(X, Y, .0022, 8, 4) + 50 * fbm(X, Y, .010, 3, 4); v = np.clip(.5 + np.where(c > 0, c / 500, c / 520), 0, 1); v = np.where(c > 20, np.clip(v + .25 * fbm(X, Y, .012, 12, 4), .565, 1), v); grid("earth", np.stack([X, Y, Z], -1), coastmat(), attrs=dict(near=v), smooth=True)
    cl = bpy.data.materials.new("eclouds"); cl.use_nodes = True; N = Nodes(cl.node_tree); b = N.n["Principled BSDF"]; b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = 1.0; at = N.add("ShaderNodeAttribute"); at.attribute_name = "cl"; N.link(at.outputs["Fac"], b.inputs["Alpha"]); f = fbm(X, Y, .0042, 21, 6) + .55 * fbm(X + 60 * fbm(X, Y, .002, 5, 3), Y * 2.2, .0085, 9, 5); k = np.clip((f - .06) / .38, 0, .97); q = (RE + 5) / RE; grid("clouds", np.stack([X * q, Y * q, (Z + RE + EDGE) * q - RE - EDGE], -1), cl, attrs=dict(cl=k), smooth=True)
    w = bpy.data.worlds.new("space"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.002, .004, .012, 1); so = sun((-.35, .55, -.60), 5.5, "#fff4e0", .5); return picker({}, so), Q


# ------------------------------------------------------------------ sea floor
def deep(quick=False):
    """Sand floor in even light with a row of used rockets; the film puts the water over it."""
    import deep as D5, craft
    g = np.random.default_rng(4); s = np.concatenate([np.linspace(-160, -46, 30), np.linspace(-44, 44, 220), np.linspace(46, 160, 30)]); X, Y = np.meshgrid(s, s); Z = .30 * fbm(X, Y, .06, 3, 4) + .06 * fbm(X, Y, .6, 7, 3) + 9 * np.clip((np.hypot(X, Y) - 60) / 80, 0, 1) ** 1.6; grid("floor", np.stack([X, Y, Z], -1), FO.sand())
    old = [surf("old%d" % k, c, .8, dirt=.55, dirt_col="#4a5a3a", var=.25, scale=.5, color2=c2) for k, (c, c2) in enumerate((("#c9c4b4", "#9a6a48"), ("#b7bcb8", "#7a8a6a"), ("#cbb9a0", "#8a5a40")))]; g_ = surf("oldg", "#6f8a4a", .9, dirt=.3, var=.3)
    from car3d import lathe
    def wreck(k):
        m = old[k % 3]; d = surf("oldd", "#3a3630", .8, dirt=.4)
        def go():
            lathe([(0, R - .1), (.02, R), (13.0, R), (13.2, R - .05), (15.6, .75), (16.8, .3), (17.1, 0)], m, "z", 64, smooth=40); [lathe([(z - .04, R), (z, R + .03), (z + .04, R)], d, "z", 64) for z in (1.2, 4.5, 8, 12)]; [box((.05, .9, 1.7), ((R + .35) * math.cos(a), (R + .35) * math.sin(a), 1.0), (0, 0, math.degrees(a) + 90), d, .02) for a in np.arange(4) * math.pi / 2]
            for i in range(7): a = i * .3 - .9; lathe([(-.7, .30), (0, .14)], d, "z", 24).location = (.6 * math.cos(i), .6 * math.sin(i), 0)
        return RK.group("wreck", go)
    for i, (x, y, tip, tw) in enumerate(((-12.5, 6.0, 74, 14), (-7.0, 7.5, 166, -8), (-1.5, 8.5, 158, 20), (4.6, 7.8, 171, 4), (10.4, 9.0, 160, -16), (17, 10, 150, 8), (-19, 10, 165, 10), (24, 14, 168, -10), (1.6, 20, 160, 12), (-9, 21, 166, -12), (12, 22, 172, 6))): e = wreck(i); e.rotation_mode = "XYZ"; e.location = (x, y, 14.2 if tip > 100 else 1.0); e.rotation_euler = (math.radians(tip), math.radians(tw), 0.7 * i)
    rk = surf("d_rock", "#7f8a88", .8, dirt=.4, var=.2, scale=.5, bump="plaster_n", bstr=.6, bscale=1.0); me = [rows_mesh(D5.rock(k, 1.0), "rk%d" % k, [rk], smooth=60) for k in range(5)]
    for i in range(26): x, y = g.uniform(-26, 28), g.uniform(-6, 26); o = bpy.data.objects.new("r", me[i % 5].data); link(o); sc = g.uniform(.4, 1.6); o.location = (x, y, .1); o.scale = (sc, sc, sc); o.rotation_euler = (0, 0, i * 1.3)
    for o in me: o.hide_render = True
    n = 700; x, y = g.uniform(-26, 28, n), g.uniform(-9, 24, n); sg = FL.blades("sgr", 6, surf("sgm", "#4f9a5a", .7, dirt=.2, var=.25), n=26, h=.9, r=.18, w=.02, lean=.7); FL.scatter("sg", sg, np.stack([x, y, np.zeros(n)], 1), g.uniform(.6, 1.4, n), g.uniform(0, 6.28, n)); D5.neutral(); return picker({}), Q


# ------------------------------------------------------------------ a television in the diner
def tv(quick=False):
    M = TW.mats(); red = surf("tvred", "#d2281c", .28, coat=.7, dirt=.05); wood = surf("tvw", "#8a4a26", .4, coat=.5, dirt=.10, var=.15, bump="wood", bstr=.08); st = surf("tvst", "#dfe5ea", .2, metal=1.0, dirt=.05); cream = surf("tvcr", "#f7ecd2", .5, coat=.2, dirt=.06)
    import shop4 as S4
    box((8, .2, 5), (0, 1.0, 2.4), mat=S4.checker("tvtile", "#f6f1e2", "#9adbc8", .30), bevel=0); box((8, 1.0, .10), (0, .40, .95), mat=red, bevel=.03); box((8, .06, .16), (0, -.12, .95), mat=st, bevel=.02)
    box((1.50, .75, 1.16), (0, .40, 1.62), mat=wood, bevel=.09, seg=5); box((1.10, .10, .88), (-.13, .02, 1.66), mat=cream, bevel=.08, seg=5); quad(.98, .74, (-.13, -.037, 1.66), (0, 0, 0), surf("tvscr", "#0f1c24", .08, coat=1.0, dirt=0)); [cyl(.075, .06, (.58, .01, z), (90, 0, 0), st, n=28, bevel=.012) for z in (1.94, 1.70)]; [box((.18, .02, .018), (.58, .015, 1.32 + .05 * k), mat=st, bevel=0) for k in range(4)]; [rod((s * .05, .4, 2.18), (s * .52, .4, 2.98), .012, st) for s in (-1, 1)]; cyl(.12, .06, (0, .4, 2.22), mat=st, n=28, bevel=.02)
    cyl(.10, .34, (-1.12, .25, 1.17), mat=surf("tvket", "#c8261c", .3, coat=.6), n=28, bevel=.03); cyl(.035, .12, (-1.12, .25, 1.40), mat=M["white"], n=20, r2=.015); cyl(.10, .34, (-1.40, .32, 1.17), mat=surf("tvmus", "#f2b81f", .3, coat=.6), n=28, bevel=.03); cyl(.035, .12, (-1.40, .32, 1.40), mat=M["white"], n=20, r2=.015); cyl(.13, .20, (1.15, .25, 1.10), mat=st, n=32, bevel=.02); [rod((1.15 + .05 * math.cos(k), .25 + .05 * math.sin(k), 1.1), (1.15 + .12 * math.cos(k), .25 + .10 * math.sin(k), 1.42), .008, (red, cream)[k % 2]) for k in range(7)]
    world_gradient("#ffe9cc", "#ffe0b8", "#c8a080", .55); area((-1.8, -2.6, 3.6), (0, .3, 1.5), 1.8, 90, "#fff0dc"); area((2.2, -2.2, 2.8), (0, .3, 1.5), 1.4, 45, "#dff0ff"); return picker({}), Q


if __name__ == "__main__":
    import time
    C = {"41": ("ship", (-13, -24, 2.2), (0, 0, 7.0), 24, "his"), "42": ("ship", (-3.6, -11.0, 1.7), (0, 0, 7.6), 23, "his"), "28": ("ctrl", (-1.2, -.6, 1.75), (.4, 6, 1.7), 24, ""), "29": ("ctrl", (0, 4.6, 1.45), (0, -2, 1.55), 26, ""), "34": ("air", (-3, -9, 4), (0, 0, 0), 26, ""), "34d": ("air", (-3, -4, 9), (0, 0, 0), 22, ""), "33": ("air", (-.4, -7.6, .7), (0, 0, .45), 30, "cab"), "26": ("edge", (-3, -10, 2), (0, 0, 0), 24, ""), "11": ("deep", (-1.5, -9.0, 2.0), (1.0, 8, 4.5), 24, ""), "22": ("tv", (-.35, -2.9, 1.75), (-.05, .2, 1.62), 34, "")}
    for k in sys.argv[1:]:
        s, l, tg, f, v = C[k]; reset(); TW._B.clear(); t = time.time(); pick, q = globals()[s](); t1 = time.time(); pick(v); cycles(378, 672, 10, q["bounces"], q["diffuse"], 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 60000; render("/home/claude/jet/rkt/pv/o_%s.png" % k); print(k, "%.1f %.1f" % (t1 - t, time.time() - t1), flush=True)
