"""Set: the wooden boathouse on the island.  Truck under a boss-shaped hole in the roof, the yellow submarine behind it on the left, a wide gate to the fjord.
build() -> pick(variant), quality.   Variants (joined with '.'): truck | bricks (truck parked without its body) | sub | subw (without the front wheel) | bare ; '+' behind it: the roof is still whole."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import town as TW
import shop4 as S4
import set_valley as SV
from land import grid
import craft

T5 = "/home/claude/jet/sub/tex/"
XL, XR, YB, YF = -9.0, 7.0, 7.0, -9.8
TRUCK = (1.2, -1.6, 112.0); SUB = (-4.4, 2.4, 197.0)        # x, y, heading in degrees (0 = +y, left turning positive)
GATE = (-4.6, 5.6, 4.25)                                       # x of the middle, width, top
DESK = (4.7, 0.6)
HX, HV = S4.HX, S4.HV


def hole_shape():
    """The boss with one arm up, holding his phone: x right, y up, metres."""
    return [(0.00, 1.42), (0.30, 1.40), (0.46, 1.20), (0.47, 0.96), (0.38, 0.74), (0.34, 0.60, "c"), (0.62, 0.72), (0.86, 1.02), (0.98, 1.36), (0.93, 1.46), (0.90, 1.52, "c"), (0.90, 2.22, "c"), (1.36, 2.22, "c"), (1.36, 1.52, "c"), (1.28, 1.44), (1.28, 1.24), (1.12, 0.78), (0.92, 0.34), (0.74, 0.02), (0.68, -0.34), (0.78, -0.66), (0.98, -0.96), (1.26, -1.00), (1.32, -1.18), (1.14, -1.30), (0.78, -1.26), (0.52, -0.90), (0.22, -0.58, "c"),
            (-0.22, -0.58, "c"), (-0.52, -0.90), (-0.78, -1.26), (-1.14, -1.30), (-1.32, -1.18), (-1.26, -1.00), (-0.98, -0.96), (-0.80, -0.66), (-0.66, -0.34), (-0.72, -0.08), (-0.86, 0.06), (-1.14, -0.02), (-1.42, -0.18), (-1.56, -0.02), (-1.46, 0.20), (-1.12, 0.42), (-0.62, 0.62), (-0.28, 0.62, "c"), (-0.36, 0.74), (-0.47, 0.96), (-0.46, 1.20), (-0.30, 1.40)]


def outline():
    import shop; shop.hole_shape = hole_shape; return shop.outline(jag=.030, n=260) * .86


def planks(name, a, b, w=.24, axis="s", rough=.55, coat=.15, dirt=.25, gap="#2a1a10", dcol="#4a3220"):
    """Boards side by side: axis 's' = along the wall whichever way it runs, 'x' / 'y' / 'z' = across that axis."""
    if name in K._mat: return K._mat[name]
    m = surf(name, a, rough, coat=coat, dirt=dirt, dirt_col=dcol, var=.10, scale=.35, bump="wood", bstr=.10); N = Nodes(m.node_tree); bs = N.n["Principled BSDF"]; old = bs.inputs["Base Color"].links[0].from_socket; co = N.add("ShaderNodeTexCoord").outputs["Object"]; sp = N.add("ShaderNodeSeparateXYZ"); N.link(co, sp.inputs[0])
    s = N.math("ADD", sp.outputs[0], sp.outputs[1]) if axis == "s" else sp.outputs["xyz".index(axis)]; u = N.math("DIVIDE", N.math("ADD", s, 60.0), w); f = N.math("FRACT", u); i = N.math("FLOOR", u); r = N.math("FRACT", N.math("MULTIPLY", N.math("SINE", N.math("MULTIPLY", i, 12.9898)), 43758.5))
    c = N.mixc(N.math("MULTIPLY", r, .75), old, lin(b)); g = N.math("LESS_THAN", N.math("MINIMUM", f, N.math("SUBTRACT", 1.0, f)), .018); c = N.mixc(g, c, lin(gap)); N.link(c, bs.inputs["Base Color"]); K._mat[name] = m; return m


def mats():
    m = dict(TW.mats()); m.update(wall=planks("n_wall", "#c98a52", "#e0ab70", .26), floor=planks("n_floor", "#a8794c", "#c79a66", .30, "x", .34, .5, .30), wain=planks("n_wain", "#2f6f86", "#3b8199", .26, coat=.3), beam=surf("sbeam", "#8a5a34", .6, dirt=.25, var=.18, color2="#66401f", bump="wood", bstr=.14), board=surf("sboard", "#c9955e", .7, dirt=.2, var=.20, bump="wood", bstr=.10), raw=surf("sraw4", "#f0cf9a", .8, dirt=.05, var=.12), clay=surf("nslate", "#4d5a66", .7, dirt=.2, var=.12), blk=surf("sblk4", "#1d1d22", .5, dirt=.2), steel=surf("sst4", "#cfd5dc", .25, metal=1.0, dirt=.12, var=.05), yel=surf("syel4", "#ffc91f", .4, dirt=.15, coat=.2), rope=surf("nrope", "#d8b27a", .9, dirt=.2, var=.15), cork=surf("ncork", "#e8622a", .5, dirt=.15, coat=.2)); return m


def fjord(m):
    """What the gate and the windows look out on: quay planks, water, red huts on the far shore, snowy mountains."""
    box((26, 6, .3), (-4, YB + 3.2, -.17), mat=planks("n_quay", "#9a8468", "#b39c7c", .28, "x", .7, .05, .3), bevel=.02); [cyl(.16, 1.5, (x, YB + 5.9, .35), mat=m["wood"], n=20, bevel=.03) for x in (-9.4, -6.6, -1.6, 2.0)]
    x = np.concatenate([np.linspace(-900, -70, 30), np.linspace(-60, 60, 110), np.linspace(70, 900, 30)]); y = np.concatenate([np.linspace(YB + 5.8, 60, 90), np.linspace(66, 2600, 50)]); X, Y = np.meshgrid(x, y); grid("sea", np.stack([X, Y, np.full_like(X, -1.3)], -1), TW.sea_mat("nsea", "#0c4a66", "#14708c", "#2f9aa8"), attrs=dict(near=np.zeros_like(X)))
    ridges(((95, -190, 90, 26, 3, ("#4a6a4c", "#5d7f58", "#8a9a86"), 60), (380, -560, 420, 175, 8, ("#5f7486", "#dfe9f2", "#ffffff"), 300), (900, -900, 1100, 420, 5, ("#6f8aa4", "#eef4fa", "#ffffff"), 700)))
    for i, (x, s, c) in enumerate(((-26, 1.0, "red"), (-17, 1.15, "yel"), (-9, .95, "red"), (0, 1.1, "wht"), (9, 1.0, "red"), (-36, 1.1, "wht"))): hut(c, 100 + i).put((x, 74 + 3 * math.sin(i * 2.1), -.6), (0, 0, 8 * math.sin(i * 1.7)), s)


def peak_mat():
    """Rock, moss low down, snow where the point value 'snow' says so."""
    if "peak" in K._mat: return K._mat["peak"]
    m = bpy.data.materials.new("peak"); m.use_nodes = True; N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; at = lambda n: (lambda a: (setattr(a, "attribute_name", n), a.outputs["Fac"])[1])(N.add("ShaderNodeAttribute"))
    c = N.mixc(at("tone"), lin("#4f6072"), lin("#8496a8")); c = N.mixc(at("moss"), c, lin("#5f8a4c")); c = N.mixc(at("snow"), c, lin("#fbfdff")); N.link(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .12; K._mat["peak"] = m; return m


def ridges(L):
    """Mountains: (y of the foot, x from, x to, height, seed, colours (green first = a low mossy hill), depth)."""
    from land import fbm
    for i, (y0, x0, x1, h, seed, cols, depth) in enumerate(L):
        low = cols[0] in ("#4a6a4c",); h = h * (1.0 if low else 1.75); mossy = low or cols[0] in ("#5c6f62",); nx, ny = 420, 90; X, V = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(0, 1, ny)); s = (x1 - x0); Y = V * depth; f = 1 / max(130.0, h * 1.5)
        e = np.sin(np.clip((X - x0) / s, 0, 1) * math.pi) ** .45; big = .62 + .95 * fbm(X, Y * .3, f * .55, seed, 3); R = 0; am = 1.0; fr = f * 1.6
        for o in range(5): R = R + am * (1 - 2.3 * np.abs(fbm(X + 31 * o, Y * 1.1, fr, seed + 3 * o, 1))); am *= .50; fr *= 2.05
        R = R / 1.94; prof = np.clip(V / .55, 0, 1) ** (1.0 if low else 1.25) * np.clip((1 - V) / .35, 0, 1) ** .7; Z = h * e * prof * np.clip(big, .15, 2) * (.62 + .60 * R if not low else .85 + .22 * R)
        dzx = np.gradient(Z, axis=1) / (s / nx); dzy = np.gradient(Z, axis=0) / (depth / ny); sl = np.hypot(dzx, dzy); q = Z / h; n = fbm(X, Y + Z, f * 5, seed + 40, 3)
        snow = np.clip((q - (.34 if not mossy else .52) + .35 * n) / .10, 0, 1) * np.clip((1.75 - sl + 1.2 * n) / .5, 0, 1) if not low else 0 * q; moss = np.clip(((.42 if mossy else .16) - q + .3 * n) / .12, 0, 1) if not low else np.clip(.85 + n, 0, 1); tone = np.clip(.5 + 1.4 * n - .15 * sl, 0, 1)
        grid("mt%d%d%d" % (i, seed, int(y0)), np.stack([X, y0 + Y, -3 + Z], -1), peak_mat(), attrs=dict(snow=snow, moss=moss, tone=tone), smooth=True)


HUT = dict(red="#b52a1c", yel="#f0b63a", wht="#f4f0e4", blu="#3a7aa8", grn="#4f8a5a", och="#d9862e")


def hut(col, seed=0):
    """A small wooden boathouse on the shore (front looks to -y)."""
    key = ("hut", col)
    if key in TW._B: return TW._B[key]
    M = TW.mats()
    with Bag("hut" + col, False) as b:
        w = planks("hutw" + col, HUT[col], HUT[col], .30, "s", .7, .05, .25); box((6.4, 5.6, 4.0), (0, 2.8, 2.0), mat=w, bevel=.02); mesh("gab", [(-3.2, 0, 4.0), (3.2, 0, 4.0), (0, 0, 6.6), (-3.2, 5.6, 4.0), (3.2, 5.6, 4.0), (0, 5.6, 6.6)], [(0, 1, 2), (5, 4, 3)], w); r_ = surf("hutr", "#3c4650", .7, dirt=.25, var=.1)
        for s in (-1, 1): beam((s * 1.75, -.4, 5.35), (s * 1.75, 6.0, 5.35), 4.5, .16, r_, .01, roll=s * 39)
        for x in (-1.7, 1.7): quad(1.1, 1.3, (x, -.02, 2.4), (0, 0, 0), M["pane"]); [box((1.3, .08, .12), (x, -.05, z), mat=M["white"], bevel=0) for z in (1.72, 3.08)]; [box((.12, .08, 1.45), (x + q * .6, -.05, 2.4), mat=M["white"], bevel=0) for q in (-1, 0, 1)]
        box((1.1, .1, 2.1), (0, -.03, 1.05), mat=M["white"], bevel=.02)
    TW._B[key] = b; return b


def desk(m):
    x, y = DESK; box((1.9, .95, .07), (x, y, .80), mat=m["beam"], bevel=.015); [box((.09, .09, .78), (x + a * .85, y + b * .38, .39), mat=m["beam"], bevel=.01) for a in (-1, 1) for b in (-1, 1)]; box((.5, .85, .45), (x + .62, y, .55), mat=m["beam"], bevel=.02); [box((.42, .02, .16), (x + .62, y - .435, .44 + .20 * k), mat=m["wood"], bevel=.01) for k in range(2)]
    cyl(.05, .13, (x - .72, y + .15, .90), mat=m["red"], n=24, bevel=.01); [rod((x - .72 + .02 * math.sin(k * 2.2), y + .15 + .02 * math.cos(k * 2.2), .90), (x - .72 + .06 * math.sin(k * 2.2), y + .15 + .06 * math.cos(k * 2.2), 1.08), .008, m["yel"]) for k in range(4)]
    cyl(.10, .03, (x + .70, y + .28, .85), mat=m["green"], n=24, bevel=.01); tube([(x + .70, y + .28, .86), (x + .72, y + .34, 1.18), (x + .60, y + .20, 1.34)], .016, m["green"]); cyl(.12, .14, (x + .55, y + .14, 1.30), (30, -20, 0), m["green"], n=28, r2=.05)


def nets(m):
    """Fishing gear on the walls: coils of rope, cork floats, oars, a life ring."""
    r = random.Random(4)
    for x, z in ((-1.35, 2.5), (.1, 2.2)):
        for k in range(5): lathe_ring(m["rope"], (x, YB - .10 - .035 * k, z), .30 + .012 * (k % 2), .030)
    for i in range(9): ball(.11, (1.1 + .24 * i, YB - .16, 3.05 - .25 * math.sin(math.pi * i / 8)), m["cork"] if i % 3 else m["white"], seg=20)
    tube([(1.1 + .24 * i, YB - .16, 3.05 - .25 * math.sin(math.pi * i / 8)) for i in range(9)], .018, m["rope"], u=4)
    for k in (0, .28): rod((XR - .12, 3.6 + k, .1), (XR - .16, 4.3 + k, 3.4), .035, m["beam"]); box((.04, .20, .75), (XR - .16, 4.42 + k, 3.75), (12, 0, 0), m["red"], .015)
    ring_(m, (XR - .10, 1.9, 2.5))


def lathe_ring(mat, c, r, w): tube([(c[0] + r * math.cos(t), c[1], c[2] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], w, mat, cyclic=True, res=3, u=2)


def ring_(m, c, r=.42):
    n = 32; P = [(c[0], c[1] + r * math.cos(t), c[2] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)]
    for k in range(4): a = n // 4 * k; tube(P[a:a + 7], .085, m["red"], res=5, u=2); tube(P[a + 6:a + 9], .087, m["white"], res=5, u=2)


def build(quick=False):
    m = mats(); G = {}; S4.XL = XL; S4.outline = outline; box((XR - XL + .8, YB - YF + .8, .2), ((XL + XR) / 2, (YB + YF) / 2, -.10), mat=m["floor"], bevel=0)
    RY, RZ, BZ, FZ_ = S4.RY, S4.RZ, S4.BZ, S4.FZ_; hs = lambda y: RZ + (BZ - RZ) * (y - RY) / (YB - RY) if y > RY else RZ + (FZ_ - RZ) * (y - RY) / (YF - RY)
    gx, gw, gt = GATE; win = [(4.4, 2.3, 1.05, 3.6)]; S4.arch_wall(m, "x", YB + .15, XL - .3, XR + .3, lambda a: BZ + .12, [(gx, gw, -.1, gt)] + win, m["wall"]); [S4.arch_window(m, "x", YB + .15, *w, -1) for w in win]
    WL = [(-4.2, 1.9, 1.5, 3.8), (.6, 1.9, 1.5, 3.8)]; WR = [(-1.4, 1.9, 1.9, 4.0)]
    for x, W, s in ((XL - .15, WL, 1), (XR + .15, WR, -1)): S4.arch_wall(m, "y", x, YF - .3, YB + .3, hs, W, m["wall"]); [S4.arch_window(m, "y", x, *w, s) for w in W]
    box((XR - XL + .6, .3, FZ_), ((XL + XR) / 2, YF - .15, FZ_ / 2), mat=m["wall"], bevel=0)
    # gate frame, sliding doors pushed aside
    r = gw / 2; tube([(gx + (r + .10) * math.cos(q), YB - .02, gt - r + (r + .10) * math.sin(q)) for q in np.linspace(0, math.pi, 26)], .12, m["white"], res=3, u=2); [box((.24, .24, gt - r), (gx + s * (r + .10), YB - .02, (gt - r) / 2), mat=m["white"], bevel=.02) for s in (-1, 1)]
    # painted lower wall
    box((.05, YB - YF, 1.0), (XR - .02, (YB + YF) / 2, .5), mat=m["wain"], bevel=0); box((.05, YB - YF, 1.0), (XL + .02, (YB + YF) / 2, .5), mat=m["wain"], bevel=0); [box((.10, YB - YF, .07), (x, (YB + YF) / 2, 1.03), mat=m["white"], bevel=.01) for x in (XR - .03, XL + .03)]
    for a, b in ((XL, gx - r - .25), (gx + r + .25, XR)): box((b - a, .05, 1.0), ((a + b) / 2, YB - .02, .5), mat=m["wain"], bevel=0); box((b - a, .10, .07), ((a + b) / 2, YB - .03, 1.03), mat=m["white"], bevel=.01)
    S4.roof(m, G)
    # signs, map, desk, gear
    quad(3.4, .74, (.10, YB - .06, 3.72), (0, 0, 0), picture("n_deep", T5 + "n_deep.png", .4, coat=.3, alpha=True)); quad(2.6, .82, (XR - .06, -5.2, 3.3), (0, 0, -90), picture("n_work", T5 + "n_work.png", .4, coat=.3, alpha=True))
    mx, my = 2.7, 4.6; quad(3.1, 2.19, (mx, my, 2.10), (0, 0, 0), picture("n_map", T5 + "n_map.png", .5)); box((3.2, .06, 2.29), (mx, my + .045, 2.10), mat=m["beam"], bevel=.01); [rod((mx + s * 1.35, my + .10, 0), (mx + s * 1.30, my + .06, 3.2), .05, m["beam"]) for s in (-1, 1)]
    desk(m); nets(m); quad(.8, 1.02, (XR - .06, 2.9, 2.2), (0, 0, -90), picture("n_dive", T5 + "n_dive.png", .5)); quad(.8, 1.02, (-.9, YF + .04, 2.3), (0, 0, 180), picture("n_noweb", T5 + "n_noweb.png", .5))
    B1 = PR.bench(2.4); B1.put((6.45, -2.6, 0), (0, 0, -90)); PR.shelf(2.4, 2.6).put((6.5, -6.6, 0), (0, 0, -90)); PR.shelf(2.4, 2.6, 7).put((-2.2, YF + .45, 0), (0, 0, 180)); PR.shelf(2.4, 2.6, 5).put((4.4, YF + .45, 0), (0, 0, 180)); PR.shelf(2.4, 2.6, 9).put((XL + .45, -7.6, 0), (0, 0, 90)); PR.tool_chest("redm").put((-.4, 5.9, 0), (0, 0, 180)); PR.tool_chest("teal").put((XL + .6, -2.0, 0), (0, 0, 90)); PR.locker(4, "teal").put((-5.4, YF + .35, 0), (0, 0, 180)); PR.extinguisher().put((XR - .14, 5.6, .9), (0, 0, -90)); PR.step_ladder(1.25).put((-7.4, 4.6, 0), (0, 0, 60)); PR.gas_bottles().put((6.3, 6.1, 0), (0, 0, -60))
    for x, y, c in ((5.9, -8.8, "redm"), (5.2, -9.0, "blue"), (-8.3, 5.9, "blue"), (-8.4, 5.1, "yel"), (5.2, 6.3, "redm")): PR.drum(c).put((x, y, 0), (0, 0, 33 * x))
    C = PR.crate(); [C.put((x, y, z), (0, 0, a)) for x, y, z, a in ((.6, 6.2, 0, 8), (.7, 6.25, .6, -10), (-8.2, -8.9, 0, 5), (-8.1, -8.9, .6, 18), (-8.3, 1.2, 0, 90))]; L = PR.pendant(); [L.put((x, y, 4.85)) for x, y in ((-2.6, -1.0), (3.2, .6), (-2.6, -6.4), (3.6, -6.8), (0, 3.6), (-6.2, -1.4))]
    S4.tires(m, (6.1, -4.7, 0), 3)
    fjord(m)

    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    def tr(have, bricks_, only=None):
        def go():
            e = craft.pickup(have, bricks_); e.location = (TRUCK[0], TRUCK[1], 0); e.rotation_euler = (0, 0, math.radians(TRUCK[2]))
            for s in (-1, 1): q = quad(.86, .40, (s * .934, -.08, .92), (0, 0, -90 if s < 0 else 90), picture("n_boss", T5 + "n_boss.png", .3, coat=.6, alpha=True)); q.parent = e
            if only == "bricks":
                for o in bpy.data.objects:
                    p = o
                    while p.parent is not None and p.parent is not e: p = p.parent
                    if p.parent is e and not p.name.startswith("br"): o["never"] = 1
        return go
    add("truck", tr((0,), (1, 2, 3))); add("trdown", tr((), (0, 1, 2, 3))); add("bricks", tr((), (0, 1, 2, 3), "bricks"))
    def su(lack):
        def go():
            e = craft.yellow(); e.location = (SUB[0], SUB[1], 0); e.rotation_euler = (0, 0, math.radians(SUB[2]))
            if lack:
                for o in bpy.data.objects:
                    p = o
                    while p.parent is not None and p.parent is not e: p = p.parent
                    if p.parent is e and p.name.startswith("wh0-1"): o["never"] = 1
        return go
    b = set(bpy.data.objects); su(False)(); G["sub"] = [o for o in bpy.data.objects if o not in b]; W = []
    for o in G["sub"]:
        p = o
        while p is not None and not p.name.startswith("wh0-1"): p = p.parent
        if p is not None: W.append(o)
    # light
    world_gradient("#dcecf6", "#5fa6e4", "#a89878", 1.35); sun(S4.SUN4, 11.0, "#ffe6ba", .6); area((-3.4, -9.0, 4.6), (.2, -2.2, 1.0), 4.0, 330, "#fff0dc"); area((4.4, -8.4, 4.6), (0, -2.0, 1.0), 3.2, 210, "#ffe8cc"); area((-7.8, -3.7, 3.4), (-3.6, 1.0, 1.4), 2.6, 170, "#ffeeda"); area((gx, YB + .6, 3.0), (-3.6, 1.0, 1.0), 4.4, 230, "#e4f2ff"); area((2.6, 1.0, 4.6), (2.7, 4.6, 1.9), 2.0, 70, "#fff0dc")

    def pick(v):
        whole = v.endswith("+"); v = v.rstrip("+").split(".")
        for k, o in G.items():
            on = (k == "roofwhole") == whole if k in ("roofhole", "roofwhole") else k in v or (k == "sub" and "subw" in v)
            for e in o: e.hide_render = not on or bool(e.get("never"))
        if "subw" in v:
            for e in W: e.hide_render = True
    return pick, dict(bounces=6, diffuse=4, glossy=3, thr=.05, spp=12)


def save_hole():
    """World points of the hole for the light in the film."""
    P = outline(); D = [(HX - a, S4.RY + S4.DY * (HV - b), S4.RZ + S4.DZ * (HV - b)) for a, b in P]; np.save(T5 + "hole.npy", np.array(D))


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; save_hole(); reset(); t = time.time(); pick, q = build(); print("built %.1f" % (time.time() - t), flush=True)
    C = {"01": ((-1.62, -5.85, 1.32), (.42, -2.2, 2.05), 24, "truck.sub"), "03": ((-1.2, -6.4, 1.3), (-3.6, 1.2, 2.1), 24, "trdown.sub"), "07": ((-.9, -1.0, .62), (-2.84, 1.26, .55), 35, "sub"), "08": ((2.3, -1.9, 1.5), (2.8, 3.5, 1.65), 32, "sub"), "04": ((1.3, -6.2, 1.45), (-1.9, -1.2, 1.6), 28, "sub"), "14": ((2.6, -2.9, 1.6), (4.6, .5, 1.2), 30, "sub")}
    for k in [a for a in A if a in C]:
        l, tg, f, v = C[k]; pick(v); cycles(432, 768, 12, 6, 4, 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 6000; t = time.time(); render("/home/claude/jet/sub/pv/shop_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
