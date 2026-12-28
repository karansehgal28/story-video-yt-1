"""Sets under and on the water.
deep: mud floor in even, neutral light (the film puts the dark water and the lamps over it).  The cable lies along x at y = 0 and is broken at x = 0.
sea: open water before the island (the boss's boat stands in it with variant 'boat').    bath: the tub for the soap picture."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW
import shop5 as S5
import flora as FL
from land import grid, fbm
import craft

T5 = "/home/claude/jet/sub/tex/"
BLACK = (18.0, -2.4, 90.0)                                   # where the smooth one lies down beside the cable (heading: nose to -x)
YEL = (-.40, -4.30)                                          # where the wheeled one stops, nose to +y


def floor_z(x, y):
    """Height of the mud (numpy)."""
    x, y = np.asarray(x, float), np.asarray(y, float); far = np.clip((np.hypot(x, y * 1.2) - 26) / 40, 0, 1); return .16 * fbm(x, y, .10, 3, 4) + .05 * fbm(x, y, .7, 7, 3) + 7.0 * far ** 1.6 * (.35 + fbm(x, y, .025, 11, 4) + .4) - .02


def mud_mat():
    m = surf("d_mud", "#8f8069", .85, dirt=.25, dirt_col="#5a4a38", var=.12, scale=.25, color2="#a3927a", spec=.25); N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; prev = None
    for sc, st, di in ((1.1, .5, .10), (5.5, .45, .03), (22.0, .35, .008)):
        t = N.add("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = sc; t.inputs["Detail"].default_value = 4; N.link(co, t.inputs[0]); u = N.add("ShaderNodeBump"); u.inputs["Strength"].default_value = st; u.inputs["Distance"].default_value = di; N.link(t.outputs[0], u.inputs["Height"])
        if prev: N.link(prev, u.inputs["Normal"])
        prev = u.outputs[0]
    N.link(prev, b.inputs["Normal"]); return m


def rock(seed, r):
    g = np.random.default_rng(seed); n, k = 22, 12; R = []
    for j in range(k):
        v = (j + .5) / k * math.pi; R.append([(r * math.sin(v) * math.cos(u) * q, r * math.sin(v) * math.sin(u) * q * .9, r * math.cos(v) * q * .62) for u in np.linspace(0, 2 * math.pi, n, endpoint=False) for q in [1 + .22 * math.sin(2 * u + seed) * math.sin(v * 2 + seed) + .10 * math.sin(5 * u + 3 * v + seed)]])
    top = [tuple(np.mean(R[0], 0) + [0, 0, .02 * r])] * n; bot = [tuple(np.mean(R[-1], 0))] * n; return [top] + R + [bot]


def boot(m):
    """The old rubber boot that got here first."""
    with Bag("boot", False) as b:
        t = np.linspace(0, 2 * math.pi, 28, endpoint=False); R = [[(x0 + a * math.cos(q), .115 * k * math.sin(q), z) for q in t] for x0, a, k, z in ((.06, .20, .95, .02), (.06, .205, 1.0, .06), (.05, .19, .98, .14), (.01, .15, .95, .20), (-.03, .115, .95, .28), (-.03, .110, .95, .40), (-.03, .118, 1.0, .56), (-.03, .124, 1.06, .57), (-.03, .110, .94, .56), (-.03, .09, .8, .42))]; rows_mesh(R, "boot", [m["yel"], m["blk"]], lambda i, j: 1 if i == 0 or i > 6 else 0, smooth=60, flip=False)
    return b


def deep(quick=False):
    M = TW.mats(); m = S5.mats(); G = {}; g = np.random.default_rng(5); mud = mud_mat()
    def ax(n0, n1): return np.concatenate([np.linspace(-90, -36, 30), np.linspace(-34, 34, 260 if not quick else 130), np.linspace(36, 90, 30)])
    X, Y = np.meshgrid(ax(0, 0), ax(0, 0)); Z = floor_z(X, Y)
    for x, y, r_, h in ((3.4, 1.9, .5, .16), (-3.0, 2.6, .8, .20), (-6, -3, 1.4, .25), (8, 3, 1.1, .22)): Z += h * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / r_ ** 2)
    grid("mud", np.stack([X, Y, Z], -1), mud)
    rk = surf("d_rock", "#6f7a80", .8, dirt=.4, var=.2, scale=.5, bump="plaster_n", bstr=.6, bscale=1.0); me = [rows_mesh(rock(k, 1.0), "rk%d" % k, [rk], smooth=60) for k in range(5)]
    for i, (x, y, s) in enumerate(((-5.4, 4.2, .9), (-7.0, 5.4, 1.5), (4.8, 5.6, 1.1), (6.6, 7.4, 1.9), (-9.5, 9, 2.6), (12, 6.5, 1.2), (22, 5.0, 1.5), (26, 7.5, 2.4), (9.6, 9.8, 2.2), (-14, -2.2, 1.3), (-3.6, -13.5, .9), (8.6, -12.4, 1.2), (6.0, -16.0, 1.9), (-7.4, -16.5, 2.0), (30, -5, 1.6), (0.8, 11.5, 1.7))):
        o = bpy.data.objects.new("r", me[i % 5].data); link(o); o.location = (x, y, float(floor_z(x, y)) + .12 * s); o.scale = (s, s, s); o.rotation_euler = (0, 0, i * 1.3)
    for o in me: o.hide_render = True
    bt = boot(m); bt.put((14.0, -4.3, float(floor_z(14.0, -4.3)) - .06), (8, 14, 200), 1.0); bt.put((-4.8, 1.0, float(floor_z(-4.8, 1.0)) - .05), (-10, 18, 30), 1.0); bt.put((-2.4, -8.8, 0.02), (80, 0, 70), 1.0); bt.put((25.2, -5.5, float(floor_z(25.2, -5.5)) - .06), (6, -12, 150), 1.15)
    # sea grass, starfish, shells, an old anchor in the back
    k = 60 if quick else 260; x, y = g.uniform(-22, 34, k), g.uniform(-20, 18, k); q = (np.abs(y) > 1.6) & ((np.abs(x + .4) > 2.4) | (y > 0)) & ((x < 9) | (x > 27) | (y > 1.8) | (y < -7)); x, y = x[q], y[q]; V, F = [], []; r = random.Random(2)
    for i in range(9): a = r.uniform(0, 6.28); d = r.uniform(.0, .10); h = r.uniform(.35, .75); w = .018; b0 = len(V); lean = r.uniform(-.2, .2); [V.extend([(d * math.cos(a) - w * (1 - u), d * math.sin(a) + lean * u * u * h, h * u), (d * math.cos(a) + w * (1 - u), d * math.sin(a) + lean * u * u * h, h * u)]) for u in (0, .35, .7, .98)]; F += [(b0 + 2 * j, b0 + 2 * j + 1, b0 + 2 * j + 3, b0 + 2 * j + 2) for j in range(3)]
    gm = bpy.data.meshes.new("sg"); gm.from_pydata(V, [], F); gm.materials.append(surf("d_grass", "#4f8a5a", .7, dirt=.2, var=.2)); gm.update(); FL.scatter("sg", gm, np.stack([x, y, floor_z(x, y) - .02], 1), g.uniform(.7, 1.3, len(x)), g.uniform(0, 6.28, len(x)))
    st = surf("d_star", "#e8683a", .7, dirt=.15, var=.1)
    for i, (x, y) in enumerate(((-1.9, 1.5), (2.7, -1.2), (12.4, 1.2), (-5.2, -1.4), (-2.0, -11.0), (16.5, -6.4))): z = float(floor_z(x, y)) + .03; P = [(x + (.17 if j % 2 == 0 else .065) * math.cos(j * math.pi / 5 + i), y + (.17 if j % 2 == 0 else .065) * math.sin(j * math.pi / 5 + i), z) for j in range(10)]; mesh("star", P + [(x, y, z + .05)], [(j, (j + 1) % 10, 10) for j in range(10)], st)

    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    def yr(): e = __import__("harbor").named(craft.yellow("reach")); e.location = (YEL[0], YEL[1], 0)
    add("yr", yr)
    # even light: a soft top light and a little from the left, so shapes stay readable
    neutral(); return lambda v: [setattr(e, "hide_render", k not in (v or "").split(".")) for k, o in G.items() for e in o], dict(bounces=3, diffuse=2, glossy=2, thr=.06, spp=10)


def neutral():
    world_gradient("#e8eef2", "#ffffff", "#b8b0a4", .62); sun(Vector((.45, .35, -.80)).normalized(), 1.9, "#ffffff", 8.0)


def sea(quick=False):
    M = TW.mats(); G = {}; TW.SUN = Vector((.46, .52, -.72)).normalized(); r = random.Random(5); import harbor as HB
    xs = np.concatenate([np.linspace(-5000, -60, 40), np.linspace(-56, 56, 200), np.linspace(60, 5000, 40)]); X, Y = np.meshgrid(xs, xs); near = .30 * np.exp(-np.hypot(X, Y) / 30); near[np.hypot(X, Y) > 120] = 0; w = np.exp(-np.hypot(X, Y) / 60); Z = .10 * w * (np.sin(.55 * X + .9 * Y) + .6 * np.sin(1.3 * X - .7 * Y + 1.0)); grid("sea", np.stack([X, Y, Z], -1), TW.sea_mat("nsea", "#0c4a66", "#14708c", "#2f9aa8"), attrs=dict(near=near))
    snow = ("#5f7486", "#dfe9f2", "#ffffff"); gr = ("#5c6f62", "#8a9a96", "#eef4fa")
    for rot, L in ((0, ((330, -700, 760, 190, 8, gr, 260), (640, -1300, 1400, 470, 5, snow, 500), (1350, -2300, 2400, 820, 12, ("#6f8aa4", "#eef4fa", "#ffffff"), 900))), (180, ((420, -900, 700, 80, 3, ("#4a6a4c", "#6d8a62", "#a0aca0"), 160), (760, -1500, 1300, 400, 8, snow, 420), (1500, -2400, 2100, 700, 5, ("#6f8aa4", "#eef4fa", "#ffffff"), 900))), (90, ((900, -1100, 1100, 300, 9, snow, 420),)), (270, ((900, -1100, 1100, 330, 4, snow, 420),))):
        a = set(bpy.data.objects); S5.ridges(L)
        for o in bpy.data.objects:
            if o not in a: o.rotation_euler = (0, 0, math.radians(rot))
    # the village on the shore
    a0 = np.linspace(-150, 150, 80); yy = np.linspace(120, 260, 40); X, Y = np.meshgrid(a0, yy); Z = np.clip((Y - 128) / 130, -.04, 1) * 60 * np.exp(-(X / 95) ** 2) - .5; grid("isl", np.stack([X, Y, Z], -1), TW.rock_mat("n_rock", "#9aa0a0", "#7a8084", "#6f9a48"))
    for i in range(46):
        x = r.uniform(-75, 75); y = 131 + (i % 4) * 9 + r.uniform(-2, 2); z = max(0, (y - 128) / 130) * 60 * math.exp(-(x / 95) ** 2) - .4
        bg, _ = HB.cabin(200 + i % 9, 6.6, 7.0, 2, list(HB.CC)[(i % 9) % 8], None, True, False); bg.put((x, y, z), (0, 0, r.uniform(-14, 14)))
    P = [HB.spruce(1), HB.spruce(2)]; g = np.random.default_rng(3); x, y = g.uniform(-110, 110, 260), g.uniform(142, 240, 260); z = np.clip((y - 128) / 130, 0, 1) * 60 * np.exp(-(x / 95) ** 2) - .6; k = np.arange(260) % 2; [FL.scatter("st%d" % i, P[i], np.stack([x, y, z], 1)[k == i], g.uniform(.8, 1.4, (k == i).sum()), g.uniform(0, 6.28, (k == i).sum())) for i in (0, 1)]
    a = set(bpy.data.objects); e = craft.boat(); beacon(); G["boat"] = [o for o in bpy.data.objects if o not in a]
    HB.sky(); so = sun(TW.SUN, 5.0, "#ffe9c6", .8)

    def pick(v):
        for k, o in G.items():
            for e in o: e.hide_render = k not in (v or "").split(".") or e.name.startswith("wsc")
    pick.aim = lambda d: setattr(so, "rotation_euler", Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()); pick.sun0 = tuple(TW.SUN); return pick, dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=13)


BEACON = (.40, .98, 1.50)


def beacon():
    """The alarm lamp on the wheel stand; it stays dark."""
    x, y, z = BEACON; cyl(.085, .05, (x, y, z), mat=surf("bcn0", "#2a2f38", .4, coat=.3), n=32, bevel=.01); o = rows_mesh([[(x + r * math.cos(t), y + r * math.sin(t), z + h) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)] for r, h in ((.070, .02), (.070, .10), (.062, .14), (.040, .165), (.008, .175))], "bcn", [surf("bcn1", "#8a1a14", .10, coat=1.0, dirt=.02)], smooth=60)


def bath(quick=False):
    """A white tub, wet tiles, a small window: warm evening bathroom."""
    M = TW.mats(); t = surf("b_tile", "#e9f3f2", .12, coat=.8, dirt=.04, var=.03); t2 = surf("b_tile2", "#5fb2b6", .12, coat=.8, dirt=.04, var=.05); gr = surf("b_gr", "#b8c4c2", .8, dirt=.1); box((6, .1, 4), (0, 1.62, 1.6), mat=gr, bevel=0)
    for j in range(12):
        for i in range(-9, 10): box((.235, .05, .235), (i * .25, 1.56, .25 + j * .25), mat=t2 if j == 5 or (i + j) % 7 == 0 else t, bevel=.012)
    wh = surf("b_enam", "#fdfdf8", .08, coat=1.0, dirt=.03, var=.02); n = 60; R = []
    for rx, ry, z in ((1.02, .50, .1), (1.18, .60, .45), (1.28, .68, .80), (1.36, .76, .86), (1.40, .80, .84), (1.40, .80, .80)): R.append([(rx * np.sign(math.cos(a)) * abs(math.cos(a)) ** .7, .66 + ry * np.sign(math.sin(a)) * abs(math.sin(a)) ** .7, z) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    rows_mesh(R, "tub", [wh], smooth=60); box((2.3, 1.1, .02), (0, .66, .70), mat=surf("b_wat", "#9fe0e4", .05, coat=1.0, dirt=0, var=.03), bevel=0); g = np.random.default_rng(4); fo = surf("b_foam", "#ffffff", .35, coat=.6, dirt=0, var=.02)
    for i in range(210): a = g.uniform(0, 6.28); q = g.uniform(.55, 1.0) ** .6; x, y = 1.15 * q * math.cos(a), .66 + .55 * q * math.sin(a); s = g.uniform(.03, .11); ball(s, (x, y, .72 + g.uniform(0, .09)), fo, seg=14)
    for x in (.9, 1.02): tube([(x, 1.52, 1.35), (x, 1.36, 1.38), (x, 1.30, 1.28)], .028, M["brass"], u=4); cyl(.05, .04, (x, 1.45, 1.42), mat=M["brass"], n=20, bevel=.01)
    box((1.2, .16, .04), (-.7, 1.46, 1.65), mat=M["white"], bevel=.01); [cyl(r_, h, (x, 1.46, 1.67 + h / 2), mat=surf("bb%d" % i, c, .2, coat=.6, dirt=.02), n=28, bevel=.02) for i, (x, r_, h, c) in enumerate(((-1.1, .05, .24, "#e2483a"), (-.92, .06, .18, "#ffc23a"), (-.70, .045, .28, "#3a7ac8"), (-.45, .06, .20, "#5aa85a")))]
    world_gradient("#fff4e0", "#fff4e0", "#cfc0a8", .55); area((-2.2, -1.8, 3.2), (0, .8, .9), 1.6, 130, "#ffe9cc"); area((2.4, -1.2, 2.6), (0, .8, 1.0), 1.2, 60, "#cfeaff"); return lambda v: None, dict(bounces=6, diffuse=4, glossy=4, thr=.05, spp=14)


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; C = {"35": (deep, (-4.6, -7.0, 1.1), (-.6, -13.0, 1.4), 28, ""), "38": (deep, (8.4, -9.4, 1.9), (15.5, -2.4, 1.0), 27, ""), "41": (deep, (2.3, -2.1, 1.2), (.1, -.2, .5), 34, "yr"), "33": (sea, (-.18, -.30, 1.98), (-.27, .80, 1.68), 34, "boat"), "31": (sea, (1.5, 3.7, 1.9), (0, 0, 1.5), 32, "boat"), "46": (sea, (-1.6, -3.0, 1.9), (.1, .3, 1.4), 28, "boat"), "49": (sea, (4, -26, 3.2), (0, 0, 5.5), 28, ""), "45": (bath, (.1, -1.9, 1.35), (0, .7, 1.12), 32, "")}
    last = None
    for k in [a for a in A if a in C]:
        fn, l, tg, f, v = C[k]
        if fn is not last: reset(); TW._B.clear(); t = time.time(); pick, q = fn("q" in A); last = fn; print("built %.1f" % (time.time() - t), flush=True)
        pick(v); cycles(360, 640, 10, q["bounces"], q["diffuse"], q["glossy"], 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 30000; t = time.time(); render("/home/claude/jet/sub/pv/deep_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
