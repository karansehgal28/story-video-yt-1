"""Set: the Florida beach.  Sea toward -y (level SEA), sand y -12 .. 2, boardwalk, diner with its terrace on the left, pier in the middle, news stand on the right, road and pastel houses behind, launch pad far right, the ship out at sea.
build() -> pick(variant), quality.   Variants (joined with '.'): land (his rocket stands on the ship) | table (the boss's table stands there)"""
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
from cdim import *
from rdim import *

T6 = "/home/claude/jet/rkt/tex/"


def boards(name, a, b, axis, w=.24):
    import shop5 as S5
    return S5.planks(name, a, b, w, axis, .72, .04, .22, "#5a4632")


def diner(m):
    x0, x1, y0, y1 = DINER; W, D, H = x1 - x0, y1 - y0, 3.5; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; st = surf("dst", "#dfe5ea", .16, metal=1.0, dirt=.05, var=.03); red = surf("dred", "#d2281c", .25, coat=.8, dirt=.05); wh = surf("dwh", "#fbf5e8", .3, coat=.6, dirt=.06); pane = m["pane"]
    box((W, D, H), (cx, cy, H / 2), mat=wh, bevel=.7, seg=8); box((W + .06, D + .06, .95), (cx, cy, .50), mat=st, bevel=.42, seg=8); [box((W + .10, D + .10, .09), (cx, cy, z), mat=red, bevel=.04, seg=3) for z in (.32, .62, 1.05)]
    box((W + .5, D + .5, .34), (cx, cy, H + .05), mat=st, bevel=.16, seg=6); box((W + .56, D + .56, .10), (cx, cy, H + .05), mat=glow("dneon", "#ff5a4a", 2.6), bevel=.04, seg=3); box((W + .3, D + .3, .10), (cx, cy, 2.86), mat=red, bevel=.04, seg=3)
    warm = glow("dwarm", "#ffdca0", .55)
    for i in range(6):
        x = x0 + 1.35 + i * (W - 2.7) / 5
        if i == 3: continue
        quad(1.75, 1.35, (x, y0 - .015, 1.98), (0, 0, 0), pane); quad(1.5, .5, (x, y0 - .03, 2.36), (0, 0, 0), warm) if False else None; [box((.10, .09, 1.42), (x + s * .90, y0 - .04, 1.98), mat=st, bevel=.02) for s in (-1, 1)]; [box((1.9, .09, .10), (x, y0 - .04, z), mat=st, bevel=.02) for z in (1.28, 2.68)]
    dx = x0 + 1.35 + 3 * (W - 2.7) / 5; box((1.25, .16, 2.5), (dx, y0 - .02, 1.25), mat=st, bevel=.05); quad(.85, 1.9, (dx, y0 - .115, 1.35), (0, 0, 0), pane); rod((dx + .34, y0 - .20, .95), (dx + .34, y0 - .20, 1.6), .025, red)
    [quad(1.5, 1.35, (x1 + .015, y, 1.98), (0, 0, 90), pane) for y in (y0 + 1.5, y0 + 3.6)]; [quad(1.5, 1.35, (x0 - .015, y, 1.98), (0, 0, -90), pane) for y in (y0 + 1.5, y0 + 3.6)]
    for s in (-1, 1): rod((cx + s * 2.6, y0 + 1.1, H), (cx + s * 2.6, y0 + 1.1, H + 1.2), .07, st)
    quad(5.8, 2.02, (cx, y0 + 1.0, H + 1.75), (0, 0, 0), picture("r_diner", T6 + "r_diner.png", .35, coat=.4, alpha=True, emit=.25)); quad(5.8, 2.02, (cx, y0 + 1.2, H + 1.75), (0, 0, 180), picture("r_diner", T6 + "r_diner.png", .35, coat=.4, alpha=True, emit=.25))
    TW.awning(5.4, 2.0, 3.0, .45, (cx - 2.4, y0 + .02, 0), (0, 0, 0)); TW.awning(3.4, 2.0, 3.0, .45, (x1 - 1.9, y0 + .02, 0), (0, 0, 0))


def news(m):
    """News stand full of the smooth rocket."""
    x, y = NEWS; w = surf("nwb", "#1c5a7a", .45, coat=.3, dirt=.12); box((3.6, 1.8, 2.7), (x, y + .9, 1.35), mat=w, bevel=.05); box((3.9, 2.3, .16), (x, y + .75, 2.78), mat=m["white"], bevel=.05); quad(2.7, .93, (x, y - .44, 3.32), (0, 0, 0), picture("r_news", T6 + "r_news.png", .35, coat=.3, alpha=True)); TW.awning(3.7, 1.0, 2.75, .30, (x, y - .02, 0), (0, 0, 0))
    for j in range(2):
        for i in range(4): k = (i + 2 * j) % 3; box((.74, .03, .98), (x - 1.26 + .84 * i, y - .03 - .12 * (1 - j), .62 + 1.05 * j), (-6, 0, 0), m["cream"], .004); quad(.72, .96, (x - 1.26 + .84 * i, y - .05 - .12 * (1 - j), .62 + 1.05 * j), (-6, 0, 0), picture("r_paper%d" % k, T6 + "r_paper%d.png" % k, .5))


def board(m, loc, rot):
    """Empty blackboard on two legs; the waitress writes on it in the film."""
    with Bag("aboard", False) as b:
        w = m["wood"]; bk = surf("abk", "#23302c", .7, dirt=.10, var=.05); box((.95, .05, 1.35), (0, .02, .90), (-9, 0, 0), w, .012); box((.80, .02, 1.12), (0, -.018, .92), (-9, 0, 0), bk, .004); [rod((s * .42, .06, 1.45), (s * .42, .55, 0), .022, w) for s in (-1, 1)]; [rod((s * .43, .12, .28), (s * .43, .15, 0), .025, w) for s in (-1, 1)]
    b.put(loc, (0, 0, rot))


def guard(m):
    """Lifeguard hut on stilts."""
    x, y = 23.0, -3.6; r = surf("lgr", "#ff8a5a", .6, dirt=.1); w = m["white"]; zg = float(ground(x, y)); [beam((x + a * 1.0, y + b * 1.0, zg - .2), (x + a * .9, y + b * .9, zg + 2.0), .12, .12, w, .01) for a in (-1, 1) for b in (-1, 1)]; box((2.6, 2.6, .12), (x, y, zg + 2.0), mat=w, bevel=.02); box((1.8, 1.7, 1.8), (x, y + .3, zg + 2.95), mat=r, bevel=.04); box((2.6, 2.6, .14), (x, y + .1, zg + 3.95), (8, 0, 0), w, .02); quad(1.0, .8, (x, y - .56, zg + 3.1), (0, 0, 0), m["pane"]); mesh("ramp", [(x - .5, y - 1.2, zg + 2.0), (x + .5, y - 1.2, zg + 2.0), (x + .5, y - 4.6, zg - .25), (x - .5, y - 4.6, zg - .25)], [(3, 2, 1, 0)], w)


def build(quick=False):
    M = TW.mats(); m = dict(M); G = {}; g = np.random.default_rng(6); r = random.Random(3); xa, xb, ya, yb = TERR
    # sand down to the water, land behind
    X, Y = np.meshgrid(np.concatenate([np.linspace(-420, -46, 30), np.linspace(-44, 46, 260), np.linspace(48, 420, 40)]), np.concatenate([np.linspace(-26, 3, 120), np.linspace(3.5, 90, 40)])); Z = ground(X, Y) + np.clip((2 - Y) / 3, 0, 1) * np.clip((Y + 12) / 4, 0, 1) * (.055 * fbm(X, Y, .45, 3, 3) + .02 * fbm(X, Y, 1.9, 5, 2)); grid("sand", np.stack([X, Y, Z], -1), FO.sand()); FO.sea(y1=-9.0, z=SEA)
    # wet strip and foam at the edge of the water
    xs = np.linspace(-120, 160, 700); wv = lambda x, k: 1.0 * np.sin(x * .13 + k) + .5 * np.sin(x * .41 + 2 * k) + .22 * np.sin(x * 1.1 + 3 * k)
    for k, (yo, w, a) in enumerate(((-9.7, .55, 1.0), (-12.8, .40, .8), (-17.5, .5, .6))):
        yy = yo + wv(xs, k * 1.7) * .75; ww = w * (.55 + .45 * np.sin(xs * .9 + k) * np.sin(xs * .23 + 1)); R_ = np.stack([np.stack([xs, yy + s * ww, np.full_like(xs, SEA + .035 + .01 * (s == 0))], -1) for s in (-1, 0, 1)]); grid("foam%d" % k, R_, surf("cfoam", "#ffffff", .6, dirt=.0, var=.02))
    # boardwalk, terrace, pier
    bw = boards("c_bw", "#c0a27a", "#d6bb92", "x"); tr = boards("c_tr", "#b98a5a", "#cfa272", "x", .20); pr = boards("c_pr", "#b0926c", "#cbb088", "y"); box((200, 6.4, .24), (0, 6.4, -.12), mat=bw, bevel=0); box((xb - xa, yb - ya, .22), ((xa + xb) / 2, (ya + yb) / 2, -.10), mat=tr, bevel=.02); box((xb - xa + .1, .16, .5), ((xa + xb) / 2, ya - .02, -.26), mat=m["white"], bevel=.02); [cyl(.09, 1.6, (x, ya + .1, -.9), mat=m["wood"], n=14) for x in np.arange(xa + .3, xb, 1.9)]
    a, b, ye = PIER; box((b - a, 3.4 - ye, .16), ((a + b) / 2, (3.4 + ye) / 2, -.08), mat=pr, bevel=.01); [box((.2, 3.4 - ye, .26), (x, (3.4 + ye) / 2, -.29), mat=m["wood"], bevel=.02) for x in (a + .15, b - .15)]
    for y in np.arange(ye + .4, 2, 2.6): [cyl(.15, 5.0, (x, y, -1.5 if y > ye + 7 else -1.35), mat=m["wood"], n=18, bevel=.03) for x in (a + .02, b - .02)]
    for y0_, y1_ in ((-20.6, 2.0),):
        for x in (a + .06,): [rod((x, y, 0), (x, y, 1.02), .045, m["white"]) for y in np.arange(y0_, y1_, 1.9)]; [rod((x, y0_, z), (x, y1_, z), .030, m["white"]) for z in (.55, 1.0)]
    diner(m); news(m); guard(m); board(m, BOARD, -14)
    T, C = TW.table(), TW.chair(); red = [("a", -15.2, 1.6), ("b", -7.6, 1.4), ("c", -15.6, -.6)]
    for _, x, y in red: T.put((x, y, 0)); [C.put((x + .75 * math.cos(q), y + .75 * math.sin(q), 0), (0, 0, math.degrees(q) + 90 + 180)) for q in (.4, 2.6)]; FO.umbrella(FO.UM[int(-x) % 4], 2.55).put((x + .02, y + .35, 0))

    def add(key, fn):
        a_ = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a_]
    add("table", lambda: (T.put((*TABLE, 0)), C.put((TABLE[0] + .05, TABLE[1] + .78, 0), (0, 0, 0))))
    # beach things
    for i, (x, y) in enumerate(((-1.6, -4.6), (2.6, -6.6), (13.4, -5.2), (17.6, -7.0), (29.0, -5.0), (34.0, -7.2), (-24.0, -5.0), (-29.0, -7.0), (12.0, -1.8), (39.0, -3.8))): FO.umbrella(FO.UM[i % 4], 2.3).put((x, y, float(ground(x, y)) - .1), (0, 7 if i % 2 else -6, 30 * i)); [FO.lounger(FO.UM[(i + 2) % 4]).put((x + s * .75, y - .2, float(ground(x, y)) + .01), (0, 0, 180 + 9 * s)) for s in (-1, 1)]
    bait = PR.crate(); [bait.put((x, y, z), (0, 0, q)) for x, y, z, q in ((9.2, -13.0, 0, 5), (6.7, .8, 0, 15), (6.8, .8, .6, 32))]; [PR.drum(c).put((x, y, 0), (0, 0, 40 * x)) for x, y, c in ((9.2, .6, "blue"), (9.1, 1.4, "yel"))]
    # road, walk, palms, houses
    asp = FO.noise_bump(surf("casp", "#5b5f66", .8, dirt=.2, var=.08), ((14, .4, .01),)); box((700, 6.2, .12), (0, 15.4, -.06), mat=asp, bevel=0); [box((700, .10, .01), (0, 15.4 + s * .13, .008), mat=m["yelr"] if "yelr" in m else surf("cyl", "#ffc41f", .6), bevel=0) for s in (-1, 1)]; [box((700, .10, .01), (0, 15.4 + s * 2.85, .008), mat=m["white"], bevel=0) for s in (-1, 1)]; box((700, 2.6, .16), (0, 20.0, -.02), mat=surf("cwalk", "#d9d2c4", .8, dirt=.2), bevel=.02); box((700, 60, .1), (0, 51, -.02), mat=surf("clawn", "#86ad52", .95, dirt=.15, var=.2), bevel=0)
    for i, x in enumerate(np.arange(-64, 90, 7.2)): FO.put_palm(1 + i % 4, (x + r.uniform(-1.2, 1.2), 11.2 if i % 2 else 19.6, -.1), r.uniform(.9, 1.2), 77 * i)
    for i, (x, y, s) in enumerate(((-20.4, 2.6, 1.0), (-3.0, 3.2, .95), (4.2, 3.0, 1.05), (12.8, 2.8, .9), (19.8, 2.4, 1.1), (26.5, 3.0, 1.0), (-26, 1.6, 1.05), (33, 2.0, .95), (45, 1.0, 1.1), (-38, 1.0, 1.0))): FO.put_palm(1 + (i + 1) % 4, (x, y, -.15), s, 130 * i)
    for i, x in enumerate(np.arange(-78, 100, 13.4)): FO.deco(i % 7, 10.4, 8.0, 2 + (i * 5) % 3).put((x, 23.0 + (i % 2) * 1.2, 0))
    P = TW.plants(); [TW.leafy(P["bou"][i % 2], (x, 21.6, 0), .9, 40 * i) for i, x in enumerate(np.arange(-70, 90, 5.1))]; [TW.lamppost().put((x, 9.2, 0), (0, 0, 180)) for x in (-22, 1.5, 14, 27, 40)]
    # sea oats on the dune edge
    n = 60 if quick else 500; x = g.uniform(-60, 90, n); y = g.normal(1.6, .55, n); q = ((x < xa - .5) | (x > xb + .5)) & ((x < 5.0) | (x > 10.5)) & (np.abs(x - NEWS[0]) > 2.6); x, y = x[q], y[q]; me = FL.blades("oats", 4, FL.leaf_mat("coats", "#6a7a32", "#a8a852", "#e8d890"), n=34, h=.75, r=.20, w=.012, lean=.6); FL.scatter("oat", me, np.stack([x, y, ground(x, y) - .05], 1), g.uniform(.7, 1.3, len(x)), g.uniform(0, 6.28, len(x)))
    for x, y, a_, c in ((14.5, -30, 80, "#c0301e"), (-20, -52, 60, "#f4efe2"), (42, -44, 100, "#3c86b8")): TW.boat(c, 1).put((x, y, SEA + .03), (2, -2, a_))
    # the pad with its tower, far down the beach
    px_, py_ = PAD; box((44, 40, 1.2), (px_, py_, -.5), mat=surf("cpad", "#b9b4a8", .8, dirt=.3, var=.1), bevel=.2); box((7, 7, 1.6), (px_, py_, .9), mat=surf("cpad2", "#8f949a", .6, dirt=.35, var=.1), bevel=.15); [box((.8, .8, 1.6), (px_ + a_ * 1.9, py_ + b_ * 1.9, 1.9), mat=surf("cor", "#f0651c", .5, dirt=.2), bevel=.08) for a_ in (-1, 1) for b_ in (-1, 1)]; FO.tower().put((px_ + 7.2, py_ + 1.0, 0)); [FO.put_palm(1 + i % 4, (px_ + x, py_ + y, -.4), s, 60 * i) for i, (x, y, s) in enumerate(((-15, 6, 1.0), (-19, -4, 1.1), (17, 12, 1.0), (22, -2, 1.15), (-24, 12, 1.0), (26, 16, 1.0), (15, -17, .9)))]
    [cyl(1.6, 5.0, (px_ + 14 + 4 * i, py_ + 13, 2.4), mat=m["white"], n=40, bevel=.4, seg=5) for i in range(2)]; ball(3.0, (px_ - 17, py_ + 14, 3.4), m["white"], seg=48)
    # the ship
    sx, sy = SHIP; s = RK.ship(); s.location = (sx, sy, SEA + 3.6); s.rotation_euler = (0, 0, math.radians(SHIPA))
    def landed(): e = RK.his(False, True, "open", "open"); e.location = (sx, sy, SEA + 3.6 - LEG_Z); e.rotation_euler = (0, 0, math.radians(20))
    add("land", landed)
    so = sun(FO.SUN_L, 5.0, "#ffe9c6", .8); FO.sky(.95)

    def pick(v):
        v = (v or "").split(".")
        for k, o in G.items():
            for e in o: e.hide_render = k not in v
        pick.sun0 = tuple(FO.SUN_L)
    def aim_(d): so.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()
    pick.aim = aim_; pick.sun0 = tuple(FO.SUN_L); return pick, dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=14)


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; reset(); t = time.time(); pick, q = build(quick="q" in A); print("built %.1f" % (time.time() - t), flush=True); L, S = tuple(FO.SUN_L), tuple(FO.SUN_S)
    C = {"07": ((-1.4, 6.6, 1.6), (2.2, -20, 1.9), 30, "", S), "32": ((-6.0, -6.6, 1.3), (-11.5, 2.5, 1.7), 26, "table", L), "10": ((5.0, 1.5, 2.2), (9.0, -24, .2), 26, "", S), "20": ((13.4, .2, 1.5), (16.2, 5, 1.6), 27, "", L), "25": ((PAD[0] - 16, PAD[1] - 27, 1.6), (PAD[0], PAD[1], 10.5), 24, "", L), "37": ((28.4, 19.2, 1.7), (32, 8, 1.3), 28, "", S), "47": ((-10.9, 2.6, 1.7), (-9.0, -14, 1.75), 34, "table.land", S), "49": ((-2.2, -7.6, 1.5), (-12.0, 1.0, 2.6), 24, "table", L)}
    for k in [a for a in A if a in C]:
        l, tg, f, v, sn = C[k]; pick(v); pick.aim(sn); cycles(378, 672, 10, 5, 3, 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 30000; t = time.time(); render("/home/claude/jet/rkt/pv/co_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
