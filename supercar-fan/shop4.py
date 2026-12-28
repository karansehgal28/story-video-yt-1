"""Set: the Italian car workshop. The car stands in the middle, tail toward the lens (-y), under a boss-shaped hole in the roof.
build() -> pick(variant), quality.   Variants: cut | hole | fan | blades | lift | scale | red | none, with '+' behind it the roof is still whole."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import mathutils.geometry as MG
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import town as TW
import car3d
import cv2

T4 = TW.T4
XL, XR, YB, YF = -7.0, 7.0, 7.0, -9.8                      # inside faces: left (door), right, back (windows), front
RY, RZ, BZ, FZ_ = -4.4, 7.5, 4.3, 5.2                      # roof ridge: y, z; eaves at the back and at the front wall
SUN4 = Vector((-.05, -.42, -.905)).normalized()
HX, HV = .95, 5.2                                          # hole: x of its middle, distance from the ridge down the back slope
SL = math.hypot(YB - RY, RZ - BZ); DY, DZ = (YB - RY) / SL, -(RZ - BZ) / SL
DOOR = (-3.7, 3.3, 3.5)                                    # y of the middle, width, height of the top of the arch
MINI = (3.5, -5.7, .94)                                    # little table with the screws' gym


def outline():
    import shop; return shop.outline(jag=.035)


def checker(name, a, b, s):
    if name in K._mat: return K._mat[name]
    m = surf(name, a, .20, coat=.45, dirt=.30, dirt_col="#5a4632", var=.06, scale=.22, scratch=.15); N = Nodes(m.node_tree); bs = N.n["Principled BSDF"]; old = bs.inputs["Base Color"].links[0].from_socket; co = N.add("ShaderNodeTexCoord").outputs["Object"]; sp = N.add("ShaderNodeSeparateXYZ"); N.link(co, sp.inputs[0]); q = []
    for k in (0, 1): q.append(N.math("FRACT", N.math("DIVIDE", N.math("ADD", sp.outputs[k], 60.0), s)))
    f = [N.math("GREATER_THAN", N.math("FRACT", N.math("DIVIDE", N.math("ADD", sp.outputs[k], 60.0), 2 * s)), .5) for k in (0, 1)]; x = N.math("ABSOLUTE", N.math("SUBTRACT", f[0], f[1])); c = N.mixc(x, old, N.mixc(.86, old, lin(b))); g = [N.math("LESS_THAN", N.math("MINIMUM", u, N.math("SUBTRACT", 1.0, u)), .006 / s * .6) for u in q]; c = N.mixc(N.math("MAXIMUM", *g), c, lin("#6a5a48")); N.link(c, bs.inputs["Base Color"]); return m


def mats():
    m = dict(TW.mats()); m.update(plas=TW.plaster("#f0d9ab"), plas2=TW.plaster("#f7ead0"), floor=checker("sfl4", "#f1e4c8", "#c65a38", .62), beam=surf("sbeam", "#7a4c2a", .6, dirt=.3, var=.18, color2="#56331d", bump="wood", bstr=.14), board=surf("sboard", "#c08a55", .7, dirt=.25, var=.20, bump="wood", bstr=.10), raw=surf("sraw4", "#e8c48e", .8, dirt=.05, var=.12), clay=m["tile"], blk=surf("sblk4", "#1d1d22", .5, dirt=.2), steel=surf("sst4", "#cfd5dc", .25, metal=1.0, dirt=.12, var=.05), yel=surf("syel4", "#ffc91f", .4, dirt=.15, coat=.2), wain=surf("swain4", "#2f7a6a", .5, dirt=.2, var=.08, coat=.2)); return m


def arch_wall(m, along, at, a0, a1, h_of, holes, mat, th=.30):
    """Wall with arched openings. along 'x' or 'y'; at = the other coordinate; holes = [(middle, width, sill, top)]"""
    out = []; pts = [(a0, 0), (a1, 0), (a1, h_of(a1))] + [(a, h_of(a)) for a in np.linspace(a1, a0, 24)[1:-1]] + [(a0, h_of(a0))]; ring = [Vector((p[0], p[1], 0)) for p in pts]; loops = [ring]; O = []
    for c, w, s, t in holes: r = w / 2; q = [(c - r, s), (c + r, s)] + [(c + r * math.cos(k), t - r + r * math.sin(k)) for k in np.linspace(0, math.pi, 22)]; O.append(q); loops.append([Vector((p[0], p[1], 0)) for p in q])
    # a door reaches the floor: let its sill dip a little below
    tri = MG.tessellate_polygon(loops); allp = [p for l in loops for p in l]; n = len(allp); f = (lambda p, d: (p[0], at + d, p[1])) if along == "x" else (lambda p, d: (at + d, p[0], p[1])); V = [f(p, -th / 2) for p in allp] + [f(p, th / 2) for p in allp]; F = [tuple(t) for t in tri] + [tuple(i + n for i in t[::-1]) for t in tri]; k = len(ring)
    for q in O: L = len(q); F += [(k + i, k + (i + 1) % L, n + k + (i + 1) % L, n + k + i) for i in range(L)]; k += L
    o = mesh("wall", V, F, mat); me = o.data; me.validate(); return o


def arch_window(m, along, at, c, w, s, t, inn):
    """Iron window with small panes in an arched opening; inn = +1/-1 side of the room."""
    r = w / 2; P = (lambda a, z, d=0.0: (a, at + d, z)) if along == "x" else (lambda a, z, d=0.0: (at + d, a, z)); ir = m["iron"]
    for a in np.linspace(c - r, c + r, 7): top = t - r + math.sqrt(max(0, r * r - (a - c) ** 2)); rod(P(a, s), P(a, top), .022 if abs(a - c) > .01 else .03, ir, n=6)
    for z in np.arange(s, t, .42): k = r if z < t - r else math.sqrt(max(0, r * r - (z - t + r) ** 2)); rod(P(c - k, z), P(c + k, z), .018, ir, n=6)
    tube([P(c + r * math.cos(q), t - r + r * math.sin(q)) for q in np.linspace(0, math.pi, 16)], .03, ir, res=3, u=2); size = (w + .4, .42, .10) if along == "x" else (.42, w + .4, .10); box(size, P(c, s - .04, inn * .18), mat=m["stone"], bevel=.015)
    for dr, d in ((.10, .02),): tube([P(c + (r + dr) * math.cos(q), t - r + (r + dr) * math.sin(q), inn * (.15 + d)) for q in np.linspace(0, math.pi, 18)], .07, m["stone"], res=3, u=2, smooth=True); [box((.14, .10, t - r - s) if along == "x" else (.10, .14, t - r - s), P(c + q * (r + dr), (s + t - r) / 2, inn * .17), mat=m["stone"], bevel=.02) for q in (-1, 1)]


def roof(m, G):
    """Boards on rafters; the back slope exists twice: with the boss-shaped hole and whole."""
    P = outline(); poly = np.array([(HX - a, HV - b) for a, b in P]); x0, x1 = XL - .3, XR + .3; SF = math.hypot(YF - RY, RZ - FZ_)
    def pt(x, v, up=0.0): return (x, RY + DY * v + (-DZ) * up, RZ + DZ * v + DY * up)
    # front slope
    mesh("rf", [(x0, RY, RZ), (x1, RY, RZ), (x1, YF - .4, FZ_ - .1), (x0, YF - .4, FZ_ - .1)], [(0, 1, 2, 3)], m["board"])
    for x in np.arange(XL + .2, XR, .95): beam((x, RY, RZ - .10), (x, YF, FZ_ - .10), .11, .16, m["beam"], .008)
    ring = [Vector((x0, 0, 0)), Vector((x1, 0, 0)), Vector((x1, SL + .4, 0)), Vector((x0, SL + .4, 0))]; H = [Vector((a, b, 0)) for a, b in poly]
    for key, loops in (("roofhole", [ring, H]), ("roofwhole", [ring])):
        obs = []; tri = MG.tessellate_polygon(loops); allp = [p for l in loops for p in l]; n = len(allp); V = [pt(p[0], p[1], 0) for p in allp] + [pt(p[0], p[1], .13) for p in allp]; F = [tuple(t) for t in tri] + [tuple(i + n for i in t[::-1]) for t in tri]; obs.append(mesh("rb", V, F, m["board"]))
        if key == "roofhole":
            nn = len(H); obs.append(mesh("rim", V, [(4 + i, 4 + (i + 1) % nn, n + 4 + (i + 1) % nn, n + 4 + i) for i in range(nn)], m["raw"])); r = random.Random(9); c = poly.mean(0)
            for i in range(0, nn, 4):
                a = poly[i]; t = poly[(i + 1) % nn] - poly[i - 1]; t = t / (np.linalg.norm(t) + 1e-9); nr = np.array([t[1], -t[0]]); nr = nr if (c - a) @ nr > 0 else -nr; q = a + nr * r.uniform(.02, .14); obs.append(beam(pt(a[0], a[1], .05), pt(q[0], q[1], -r.uniform(.02, .20)), r.uniform(.025, .06), .02, m["raw"], .002))
            for i in range(3, nn, 9): a = poly[i]; d = (a - c) / np.linalg.norm(a - c); q = a + d * .06; e = box((.24, .30, .03), pt(q[0], q[1], .19), (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 90)), m["clay"], .008); obs.append(e)
        for k, x in enumerate(np.arange(XL + .2, XR, .95)):
            vs = np.linspace(.05, SL, 240); ins = np.array([cv2.pointPolygonTest(poly.astype(np.float32).reshape(-1, 1, 2), (float(x), float(v)), True) > -.05 for v in vs]) if key == "roofhole" else np.zeros(240, bool); i = 0
            while i < 240:
                if not ins[i]:
                    j = i
                    while j + 1 < 240 and not ins[j + 1]: j += 1
                    if vs[j] - vs[i] > .15: obs.append(beam(pt(x, vs[i], -.09), pt(x, vs[j], -.09), .11, .16, m["beam"], .008))
                    i = j + 1
                else: i += 1
        G[key] = obs
    # trusses: tie beam, king post, struts; ridge and wall plates
    for x in (-4.9, 3.4): beam((x, YF, FZ_ - .28), (x, YB, BZ - .28 + .9), .24, .30, m["beam"], .02); beam((x, RY, 5.0), (x, RY, RZ - .1), .20, .20, m["beam"], .015); [beam((x, RY, 5.2), (x, RY + s, 6.6 + (.25 if s < 0 else 0)), .14, .14, m["beam"], .01) for s in (-2.2, 2.6)]
    beam((x0, RY, RZ - .22), (x1, RY, RZ - .22), .20, .30, m["beam"], .015)


def dial(m, at, z=1.72, r=.56):
    """Clock of the big scale: post, rim, printed face. The needle comes from the film."""
    x, y = at; cyl(.09, z - r, (x, y, (z - r) / 2), mat=m["yel"], n=28); cyl(.30, .06, (x, y, .03), mat=m["yel"], n=36, bevel=.015); cyl(r + .06, .16, (x, y + .02, z), (90, 0, 0), m["yel"], n=72, bevel=.02); quad(2 * r, 2 * r, (x, y - .066, z), (0, 0, 0), picture("s_scale", T4 + "s_scale.png", .35, coat=.4, alpha=True)); return (x, y - .068, z)


DIAL = (-1.92, -3.25)


def gym(m):
    """The screws' gym on a little table: treadmill, scale, dumbbells made of nuts, name board."""
    X, Y, Z = MINI; box((1.5, .95, .05), (X, Y, Z - .025), mat=m["wood"], bevel=.01); [box((.07, .07, Z - .05), (X + a * .68, Y + b * .40, (Z - .05) / 2), mat=m["wood"], bevel=.008) for a in (-1, 1) for b in (-1, 1)]
    grey = surf("gygr", "#2b2f37", .4, coat=.3, dirt=.05); belt = surf("gybe", "#15161a", .8, dirt=.05); tx = X - .28; box((.20, .52, .035), (tx, Y, Z + .035), mat=grey, bevel=.008); box((.155, .47, .010), (tx, Y, Z + .055), mat=belt, bevel=0); [box((.014, .52, .022), (tx + s * .09, Y, Z + .062), mat=m["yel"], bevel=.004) for s in (-1, 1)]; [rod((tx + s * .09, Y + .22, Z + .05), (tx + s * .09, Y + .25, Z + .30), .009, m["steel"]) for s in (-1, 1)]; box((.21, .02, .075), (tx, Y + .255, Z + .315), (-18, 0, 0), grey, .006); box((.15, .004, .045), (tx, Y + .242, Z + .318), (-18, 0, 0), glow("gysc", "#7dffb0", 2.0), 0)
    sx = X + .30; box((.24, .24, .035), (sx, Y - .05, Z + .0175), mat=surf("gysw", "#f4f1e8", .25, coat=.6), bevel=.012); box((.20, .20, .004), (sx, Y - .05, Z + .037), mat=surf("gysr", "#d2281c", .5), bevel=.002); cyl(.035, .005, (sx, Y - .135, Z + .040), mat=m["white"], n=24)
    for q in (-.62, .60): [cyl(.032, .022, (X + q + s * .035, Y - .30, Z + .030), (0, 90, 20), m["steel"], n=6, bevel=.003) for s in (-1, 1)]; rod((X + q - .035, Y - .30, Z + .030), (X + q + .035, Y - .30, Z + .030), .009, m["brass"])
    quad(.46, .215, (X - .02, Y + .43, Z + .43), (0, 0, 0), picture("s_diet", T4 + "s_diet.png", .5, alpha=True)); box((.47, .012, .22), (X - .02, Y + .44, Z + .43), mat=m["wood"], bevel=.004); [rod((X - .02 + s * .19, Y + .44, Z), (X - .02 + s * .19, Y + .44, Z + .34), .009, m["wood"]) for s in (-1, 1)]


def tires(m, loc, n=4, r=.36, w=.24):
    M = car3d.mats()
    with Bag("tyre", False) as b: car3d.lathe([(-w / 2 + .02, r * .62), (-w / 2, r - .07), (-w / 2 + .03, r - .005), (0, r), (w / 2 - .03, r - .005), (w / 2, r - .07), (w / 2 - .02, r * .62)], M["rub"], "z", 48, smooth=50); car3d.lathe([(-w / 2 + .02, r * .62), (w / 2 - .02, r * .62)], M["blk"], "z", 48)
    for i in range(n): b.put((loc[0] + .02 * math.sin(i * 5), loc[1] + .02 * math.cos(i * 3), loc[2] + w / 2 + i * w), (0, 0, 40 * i))


def engine(m, loc, rot):
    """A V12 on a red stand, for the room behind the car."""
    M = car3d.mats()
    with Bag("v12", False) as b:
        box((.42, .95, .34), (0, 0, .92), mat=M["steel"], bevel=.03); [box((.20, .92, .26), (s * .26, 0, 1.13), (0, s * 32, 0), M["oran"], .04) for s in (-1, 1)]; [cyl(.045, .10, (s * .10, -.38 + .152 * k, 1.34), mat=M["chrome"], n=20, r2=.06) for s in (-1, 1) for k in range(6)]; [tube([(s * .36, -.38 + .152 * k, 1.05), (s * .52, -.38 + .152 * k, .98), (s * .50, -.1, .75), (s * .46, .55, .72)], .022, M["gold"]) for s in (-1, 1) for k in range(6)]
        [rod((s * .35, y, 0.06), (0, y, .75), .03, m["red"]) for s in (-1, 1) for y in (-.35, .35)]; [cyl(.06, .05, (s * .35, y, .06), (0, 90, 0), M["rub"], n=20) for s in (-1, 1) for y in (-.35, .35)]
    b.put(loc, (0, 0, rot))


def outside(m):
    """What the door and the windows look out on."""
    box((40, 60, .2), (XL - 20.2, -2, -.12), mat=TW.stones(), bevel=0); H = ((-9.5, 8.4, 3, "#e9a7a0", "#2f6b4f", "door", 5), (-1.2, 7.8, 4, "#f2c879", "#1d4fa0", "shop", 7), (6.6, 7.6, 3, "#e88f6a", "#2f7f86", "door", 3)); P = TW.plants()
    for y, w, f, c, sh, g, sd in H: TW.house(sd, w, 9.0, f, c, sh, g).put((-19.5, y, 0), (0, 0, 90))
    TW.awning(6.2, 1.8, 3.3, .6, (-19.4, -1.2, 0), (0, 0, 90)); TW.pot_tree("lemon", (-17.8, -5.4, 0)); TW.pot_tree("bou", (-9.0, -6.3, 0), 1.2); TW.bunting((-19, -4, 6.0), (-8, -2.4, 5.0), .8, 16); box((60, 40, .2), (0, 28, -.5), mat=surf("sgras", "#7d9a3f", .95, dirt=.3, var=.3), bevel=0)
    g = np.random.default_rng(8); [TW.leafy(P[k][i % len(P[k])], (x, y, -.4), s, 50 * i) for i, (k, x, y, s) in enumerate((("tree", -6, 14, 1.1), ("cyp", -2.6, 17, 1.0), ("tree", 2.5, 15, 1.2), ("pine", 6.5, 19, 1.1), ("cyp", 5.2, 14, .9), ("tree", 9, 13, 1.0), ("bou", -1.2, 10.5, 1.3), ("gin", 3.6, 10.2, 1.4), ("bou", 6.3, 10.8, 1.2), ("cyp", -5.0, 20, 1.2)))]


def build(quick=False):
    m = mats(); G = {}; p = PR.P(); box((XR - XL + .8, YB - YF + .8, .2), (0, (YB + YF) / 2, -.10), mat=m["floor"], bevel=0)
    hs = lambda y: RZ + (BZ - RZ) * (y - RY) / (YB - RY) if y > RY else RZ + (FZ_ - RZ) * (y - RY) / (YF - RY)
    dy, dw, dh = DOOR; arch_wall(m, "y", XL - .15, YF - .3, YB + .3, hs, [(dy, dw, -.1, dh)], m["plas"]); W = [(-4.2, 2.3, 1.05, 3.65), (0.0, 2.7, 1.05, 3.85), (4.2, 2.3, 1.05, 3.65)]; arch_wall(m, "x", YB + .15, XL - .3, XR + .3, lambda a: BZ, W, m["plas"]); [arch_window(m, "x", YB + .15, *w, -1) for w in W]
    WR = [(-1.4, 1.9, 1.9, 4.0), (3.4, 1.9, 1.9, 4.0)]; arch_wall(m, "y", XR + .15, YF - .3, YB + .3, hs, WR, m["plas"]); [arch_window(m, "y", XR + .15, *w, -1) for w in WR]; box((XR - XL + .6, .3, FZ_), (0, YF - .15, FZ_ / 2), mat=m["plas"], bevel=0); mesh("gx", [(XL, YF, FZ_)], [], m["plas"])
    # door: stone frame, two open wings
    r = dw / 2; tube([(XL + .02, dy + (r + .12) * math.cos(q), dh - r + (r + .12) * math.sin(q)) for q in np.linspace(0, math.pi, 22)], .12, m["stone"], res=4, u=2); [box((.24, .26, dh - r), (XL + .02, dy + s * (r + .12), (dh - r) / 2), mat=m["stone"], bevel=.025) for s in (-1, 1)]; [box((.06, 1.55, 2.7), (XL - .55, dy + s * (r + .55), 1.38), (0, 0, s * 38), m["green"], .02) for s in (-1, 1)]
    # painted lower wall, all round
    for a, b, c, d in ((XR - .02, (YB + YF) / 2, .05, YB - YF), ): box((c, d, 1.15), (a, b, .575), mat=m["wain"], bevel=.01); box((c + .05, d, .07), (a - .01, b, 1.17), mat=m["white"], bevel=.01)
    for y, sg in ((YB - .02, 1), (YF + .02, -1)): box((XR - XL, .05, .95), (0, y, .475), mat=m["wain"], bevel=.01); box((XR - XL, .10, .07), (0, y, .97), mat=m["white"], bevel=.01)
    for a, b in ((YF, dy - r - .25), (dy + r + .25, YB)): box((.05, b - a, .95), (XL + .02, (a + b) / 2, .475), mat=m["wain"], bevel=.01); box((.10, b - a, .07), (XL + .02, (a + b) / 2, .97), mat=m["white"], bevel=.01)
    roof(m, G)
    # signs, posters, clock
    quad(2.4, 1.12, (-5.3 + .6, YF + .04, 3.1), (0, 0, 180), picture("s_safety", T4 + "s_safety.png", .4, coat=.2)); quad(1.15, 1.61, (XR - .05, 1.0, 2.55), (0, 0, -90), picture("s_poster", T4 + "s_poster.png", .5)); quad(1.15, 1.61, (1.6, YF + .04, 2.75), (0, 0, 180), picture("s_poster", T4 + "s_poster.png", .5)); quad(2.7, .94, (XR - .05, -4.6, 3.35), (0, 0, -90), picture("s_officina", T4 + "s_officina.png", .4, coat=.3, alpha=True)); quad(2.3, 1.07, (-2.1, YB - .03, 3.55), (0, 0, 0), picture("s_safety", T4 + "s_safety.png", .4, coat=.2)); quad(.95, 1.33, (2.1, YB - .03, 2.45), (0, 0, 0), picture("s_poster", T4 + "s_poster.png", .5))
    # furniture
    B1 = PR.bench(2.4); B1.put((6.45, -2.2, 0), (0, 0, -90)); B1.put((6.45, 3.6, 0), (0, 0, -90)); PR.shelf(2.4, 2.6).put((6.5, -6.6, 0), (0, 0, -90)); PR.shelf(2.4, 2.6, 7).put((-2.2, YF + .45, 0), (0, 0, 180)); PR.shelf(2.4, 2.6, 5).put((4.4, YF + .45, 0), (0, 0, 180)); PR.tool_chest("redm").put((3.0, -1.0, 0), (0, 0, -72)); PR.tool_chest("teal").put((-3.4, 5.9, 0), (0, 0, 180)); PR.locker(4, "teal").put((-5.4, YF + .35, 0), (0, 0, 180)); PR.gas_bottles().put((6.3, 6.1, 0), (0, 0, -60)); PR.extinguisher().put((XL + .14, -.9, .9), (0, 0, 90)); PR.bin_(.29, .62).put((2.6, 3.4, 0)); PR.step_ladder(1.25).put((-4.9, 3.4, 0), (0, 0, 60)); PR.cone().put((-2.2, 3.2, 0)); PR.cone().put((2.4, -3.9 + 7.5, 0))
    for x, y, c in ((5.9, -8.8, "redm"), (5.2, -9.0, "blue"), (-6.3, 5.4, "blue"), (-6.4, 6.2, "yel"), (4.9, 6.2, "redm")): PR.drum(c).put((x, y, 0), (0, 0, 33 * x))
    tires(m, (-5.6, 1.4, 0), 4); tires(m, (-6.2, 2.2, 0), 3); tires(m, (3.6, 5.9, 0), 4); tires(m, (.2, YF + .6, 0), 3); engine(m, (4.4, 1.6, 0), 35)
    C = PR.crate(); [C.put((x, y, z), (0, 0, a)) for x, y, z, a in ((1.4, 6.2, 0, 8), (1.5, 6.25, .6, -10), (-6.2, -8.9, 0, 5), (-6.1, -8.9, .6, 18))]; L = PR.pendant(); [L.put((x, y, 4.85)) for x, y in ((-2.6, -1.0), (3.2, .6), (-2.6, -6.4), (3.6, -6.8), (0, 3.6))]
    gym(m); outside(m)
    # cars
    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    add("cut", lambda: car3d.white("cut")); add("hole", lambda: car3d.white("hole")); add("fan", lambda: car3d.white("fan")); add("blades", lambda: car3d.white("blades")); add("red", lambda: car3d.red())
    def lift():
        c = car3d.white("fan"); a = math.radians(-17.5); y0, z0 = 1.38, .385                 # tail up, the front wheels stay where they are
        c.rotation_euler = (a, 0, 0); c.location = (0, y0 - (y0 * math.cos(a) - z0 * math.sin(a)), z0 - (y0 * math.sin(a) + z0 * math.cos(a)))
    add("lift", lift)
    def scale():
        c = car3d.white("fan"); c.location.z = .12; box((2.7, 5.3, .10), (0, .05, .05), mat=m["steel"], bevel=.02); [box((.12, 5.3, .115), (s * 1.38, .05, .0575), mat=m["yel"], bevel=.01) for s in (-1, 1)]; dial(m, DIAL)
    add("scale", scale)
    # light
    world_gradient("#dcecf6", "#5fa6e4", "#a89878", 1.35); sun(SUN4, 11.0, "#ffe6ba", .6); area((-3.4, -9.0, 4.6), (.2, -2.2, 1.0), 4.0, 330, "#fff0dc"); area((4.4, -8.4, 4.6), (0, -2.0, 1.0), 3.2, 190, "#ffe8cc"); area((-6.6, -3.7, 2.2), (0, -3.0, 1.0), 2.6, 150, "#e4f2ff"); area((0, 6.6, 2.6), (0, 0, 1.0), 4.0, 150, "#e8f4ff"); area((MINI[0] - 1.2, MINI[1] - 1.8, 2.1), MINI, .9, 26, "#fff2dc")
    base = ("cut", "hole", "fan", "blades", "red", "lift", "scale")

    def pick(v):
        whole = v.endswith("+"); v = v.rstrip("+")
        for k, o in G.items():
            on = (k == v) if k in base else (k == "roofwhole") == whole
            for e in o: e.hide_render = not on
    return pick, dict(bounces=6, diffuse=4, glossy=3, thr=.05, spp=12)


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; reset(); t = time.time(); pick, q = build(); print("built %.1f" % (time.time() - t), flush=True)
    C = {"01": ((-2.2, -7.3, 1.25), (.35, -2.2, 2.15), 25, "cut"), "03": ((2.9, -5.9, 1.55), (-.1, -1.9, 1.05), 31, "hole"), "05": ((.1, -2.6, 1.25), (-.35, -6.2, 1.45), 30, "fan"), "06": ((-5.6, -3.7, 1.35), (0, -3.6, 1.25), 31, "fan"), "17": ((-.6, -6.3, 1.55), (-7, -3.6, 1.65), 30, "red"), "10": ((-3.4, -7.4, .95), (.1, -.8, 1.45), 28, "lift"), "11": ((MINI[0] - .22, MINI[1] - 1.05, MINI[2] + .30), (MINI[0] - .14, MINI[1], MINI[2] + .20), 40, "fan"), "14": ((-.9, -7.4, 1.35), (-.45, -2, 1.30), 29, "scale"), "18": ((-3.0, -6.0, 2.2), (.0, -1.5, 1.25), 32, "red")}
    for k in [a for a in A if a in C]:
        l, tg, f, v = C[k]; pick(v); cycles(486, 864, 12, 6, 4, 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 3000; t = time.time(); render("/home/claude/jet/car/pv/shop_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
