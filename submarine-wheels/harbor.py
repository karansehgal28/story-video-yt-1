"""Set: the harbor of the island.  Quay along x (edge y = 0, top z = 0), village behind it (y 14 ..), a pier on the right, a slipway on the left; sea level z = SEA.
build() -> pick(variant), quality.   Variants (joined with '.'): night | yq (yellow sub parked on the quay, with its new name) | yq0 (without the name) | bs (black sub on the slip) | bm (black sub at the pier) | cradle ; default day."""
import json, math, os, random, sys
sys.path[:0] = ["/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import town as TW
import shop5 as S5
import set_valley as SV
import flora as FL
from land import grid, fbm
import craft

T5 = "/home/claude/jet/sub/tex/"
SEA = -1.3
PIER = (5.6, 9.2, -16.0)                                      # x from, x to, y of its end
SLIP = (-10.6, -4.6, 6.0, .155)                               # x from, x to, y where it starts, slope
YQ = (-7.4, 8.6, 0.0)                                         # the yellow one on the quay
BM = (-1.8, -2.5, 90.0)                                        # the black one along the quay
SUNH = Vector((.46, .52, -.72)).normalized()                  # lights the village from the sea
SUNB = Vector((-.50, -.46, -.73)).normalized()                # for looks out to sea
CC = dict(red="#c0301e", yel="#f2b532", wht="#f6f1e2", blu="#3c86b8", grn="#5c9a68", och="#e08a34", pin="#d9806a", tea="#2f7f86")


def slip_z(y): return min(0.0, -(SLIP[2] - y) * SLIP[3])


def cabin(seed, w, d, fl, col, sign=None, door=True, lit=False):
    """Wooden house with its gable to the street (front looks to -y, foot at 0).  Returns (bag, window middles x, z, w, h)."""
    key = ("cab", seed, lit)
    if key in TW._B: return TW._B[key]
    M = TW.mats(); r = random.Random(seed); H = 2.75 * fl + .35; rise = w * .56; win = []
    lamp = [glow("nlit%d" % k, c, s) for k, (c, s) in enumerate((("#ffc873", 1.5), ("#ffdca0", 1.8), ("#ffb45a", 1.2)))]
    with Bag("cab%d" % seed, False) as b:
        wall = S5.planks("cw" + col, CC[col], K_mix(CC[col], "#ffffff", .10), .22, "x", .62, .05, .16, K_mix(CC[col], "#000000", .55)); side = S5.planks("cs" + col, CC[col], K_mix(CC[col], "#ffffff", .10), .22, "y", .62, .05, .16, K_mix(CC[col], "#000000", .55)); wh = M["white"]; rf = surf("croof%d" % (seed % 3), ("#4a525c", "#7a3a2a", "#3f4a44")[seed % 3], .75, dirt=.2, var=.12)
        box((w + .1, d + .1, .5), (0, d / 2, .15), mat=M["stone"], bevel=.03); mesh("fr", [(-w / 2, 0, .3), (w / 2, 0, .3), (w / 2, 0, H), (0, 0, H + rise), (-w / 2, 0, H)], [(0, 1, 2, 3, 4)], wall); mesh("bk", [(-w / 2, d, .3), (w / 2, d, .3), (w / 2, d, H), (0, d, H + rise), (-w / 2, d, H)], [(4, 3, 2, 1, 0)], wall); [mesh("sd", [(s * w / 2, 0, .3), (s * w / 2, d, .3), (s * w / 2, d, H), (s * w / 2, 0, H)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], side) for s in (-1, 1)]
        L = math.hypot(w / 2, rise); a = math.degrees(math.atan2(rise, w / 2))
        for s in (-1, 1):
            o = .45; q = (L + o) / L; box((L + o, d + 1.0, .14), (s * w / 4 * q, d / 2, H + rise - rise / 2 * q + .08), (0, s * a, 0), rf, .02); box((L + o, .10, .30), (s * w / 4 * q, -.48, H + rise - rise / 2 * q + .02), (0, s * a, 0), wh, .015)
            box((.18, .14, H - .3), (s * (w / 2 - .02), -.03, (H + .3) / 2), mat=wh, bevel=.015)
        for k in range(1, fl): box((w, .07, .12), (0, -.02, 2.75 * k + .30), mat=wh, bevel=.01)
        n = max(2, int(w / 1.9)); xs = [(i - (n - 1) / 2) * (w - .9) / n for i in range(n)]

        def wind(x, z, ww, hh):
            on = lit and r.random() < .92; quad(ww, hh, (x, -.012, z), (0, 0, 0), lamp[r.randrange(3)] if on else M["pane"]); win.append((x, z, ww, hh, on))
            for a_, b_, dz in ((ww + .26, .13, hh / 2 + .06), (ww + .32, .10, -hh / 2 - .05)): box((a_, .10, b_), (x, -.05, z + dz), mat=wh, bevel=.01)
            for s in (-1, 1): box((.12, .09, hh), (x + s * (ww / 2 + .05), -.04, z), mat=wh, bevel=.008)
            box((.05, .05, hh), (x, -.03, z), mat=wh, bevel=0); box((ww, .05, .045), (x, -.03, z + hh * .12), mat=wh, bevel=0)
        for k in range(fl):
            z = 2.75 * k + 1.75
            for i, x in enumerate(xs):
                if k == 0 and door and i == seed % n: box((1.08, .10, 2.15), (x, -.03, 1.38), mat=wh, bevel=.02); box((.90, .12, 2.02), (x, -.05, 1.34), mat=surf("cdoor%d" % (seed % 4), ("#1f5a7a", "#2f6b4f", "#8a2a1c", "#d9a02c")[seed % 4], .4, coat=.4, dirt=.1, var=.05), bevel=.02); box((1.5, .9, .28), (x, -.40, .14), mat=M["stone"], bevel=.03); continue
                wind(x, z, .95, 1.25)
        wind(0, H + rise * .32, .85, 1.0)
        if sign: im = T5 + "n_%s.png" % sign; ar = dict(fish=1000 / 560, cafe=1000 / 560, bake=1300 / 560, hotel=1300 / 560, harbor=1100 / 560)[sign]; quad(.82 * ar, .82, (xs[(seed + 1) % n], -.10, 2.98), (0, 0, 0), picture("n_" + sign, im, .4, coat=.3, alpha=True))
        for x in xs[1:]: box((.9, .20, .16), (x, -.16, .92), mat=M["beamw"] if "beamw" in M else M["wood"], bevel=.01); [ball(.10, (x + q * .16, -.18, 1.04), surf("cfl%d" % (q % 3), ("#e2303c", "#ffd23a", "#ffffff")[q % 3], .7, dirt=.05), seg=10, scale=(1, 1, .8)) for q in range(-2, 3)]
        box((.5, .5, 1.3), (w * .22, d * .4, H + rise * .72), mat=surf("cchim", "#8a4a34", .8, dirt=.3), bevel=.02)
    TW._B[key] = (b, win); return TW._B[key]


def K_mix(a, b, k): p, q = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)]; return "#%02x%02x%02x" % tuple(int(x + (y - x) * k) for x, y in zip(p, q))


ROW = [(-38.5, 6.4, 2, "wht", None), (-31.4, 6.8, 3, "red", None), (-24.4, 6.2, 2, "yel", None), (-17.4, 6.8, 3, "blu", "bake"), (-10.4, 6.4, 3, "wht", None), (-3.6, 6.4, 3, "red", "fish"), (3.2, 6.6, 3, "yel", "cafe"), (10.2, 6.6, 3, "tea", "hotel"), (17.0, 6.2, 2, "och", None), (23.8, 6.6, 3, "red", None), (30.8, 6.6, 2, "wht", None), (37.8, 6.6, 3, "yel", None)]


def hill(x, y):
    """Ground behind the first row of houses."""
    u = np.clip((np.asarray(y, float) - 22) / 90, 0, 1.6); return .2 + 34 * u ** 1.25 * (1 + .30 * fbm(x, y, .018, 5, 4)) * (1 - .35 * np.exp(-((np.asarray(x, float) - 4) / 26) ** 2))


def person_free(): pass


def build(quick=False):
    M = TW.mats(); M["beamw"] = surf("beamw", "#7a5232", .7, dirt=.25, var=.15, bump="wood", bstr=.1); G = {}; g = np.random.default_rng(6); r = random.Random(3); m = S5.mats(); W = {}
    quay = S5.planks("h_quay", "#a88e70", "#c4ab88", .30, "x", .72, .04, .28); pierm = S5.planks("h_pier", "#a88e70", "#c4ab88", .26, "y", .72, .04, .28); x0, x1, y0, sl = SLIP
    # quay: planks, stone under it, cobbles in front of the houses
    for a, b, c, d in ((-46, x0, 0, 7), (x1, 46, 0, 7), (x0, x1, y0, 7)): box((b - a, d - c, .3), ((a + b) / 2, (c + d) / 2, -.15), mat=quay, bevel=0)
    box((92, 9.2, .3), (0, 11.6, -.15), mat=TW.stones("h_st", "#a7a196", "#d2cabb", "#6e665a", 1.5, .5, strength=.5), bevel=0); box((92, 60, 4), (0, 44, -2.02), mat=surf("h_gr", "#7a9a4a", .95, dirt=.2, var=.25), bevel=0)
    for a, b in ((-46, x0), (x1, 46)): box((b - a, .5, .36), ((a + b) / 2, .20, .06), mat=m["beam"], bevel=.04); box((b - a, .4, 4), ((a + b) / 2, .45, -2.2), mat=M["wall"], bevel=0); [cyl(.17, 3.2, (x, -.10, -1.1), mat=M["wood"], n=20, bevel=.03) for x in np.arange(a + 1.2, b, 2.6)]
    # slipway: stone walls at the sides, concrete with ribs
    L = 24.0; ang = math.degrees(math.atan(sl)); conc = surf("h_conc", "#b9b3a6", .7, dirt=.35, var=.12, scale=.3); mesh("slip", [(x0, y0, 0), (x1, y0, 0), (x1, y0 - L, -L * sl), (x0, y0 - L, -L * sl)], [(3, 2, 1, 0)], conc)
    for k in range(34): y = y0 - .5 - .5 * k; box((x1 - x0 - .3, .07, .05), ((x0 + x1) / 2, y, slip_z(y) + .015), (ang, 0, 0), conc, .01)
    for x in (x0 - .15, x1 + .15): mesh("sw", [(x, y0, .02), (x, 0, .02), (x, 0, -4), (x, y0, -4)], [(0, 1, 2, 3), (3, 2, 1, 0)], M["wall"]); box((.34, y0, .34), (x, y0 / 2, .05), mat=m["beam"], bevel=.03)
    # pier
    a, b, ye = PIER; box((b - a, -ye, .16), ((a + b) / 2, ye / 2, -.08), mat=pierm, bevel=.01); [box((.22, -ye, .26), (x, ye / 2, -.29), mat=m["beam"], bevel=.02) for x in (a + .2, (a + b) / 2, b - .2)]
    for y in np.arange(ye + .4, 0, 2.6): [cyl(.15, 4.6, (x, y, -1.75 if x < 7 else -1.55), mat=M["wood"], n=20, bevel=.03) for x in (a + .1, b - .1)]
    for x, y in ((a + .35, -3.0), (a + .35, -13.0), (b - .35, -15.0), (-3.4, .7), (1.2, .7), (12.5, .7)): cyl(.13, .5, (x, y, .22), mat=M["iron"], n=24, bevel=.03); cyl(.19, .10, (x, y, .46), mat=M["iron"], n=24, bevel=.03)
    # houses
    for i, (x, w, fl, c, s) in enumerate(ROW):
        for nite in (False, True):
            bg, win = cabin(40 + i, w, 9.0, fl, c, s, True, nite); e = bg.put((x, 16.0, 0)); G.setdefault("nh" if nite else "dh", []).append(e)
            if nite: W[i] = [(x + q[0], 15.95, q[1], q[2], q[3], q[4]) for q in win]
    # more houses up the hill
    pts = []
    for _ in range(4000):
        if len(pts) >= (16 if quick else 60): break
        x, y = r.uniform(-75, 80), r.uniform(33, 95)
        if all((x - p) ** 2 + (y - q) ** 2 > 10.5 ** 2 for p, q in pts): pts.append((x, y))
    cols = list(CC)
    for i, (x, y) in enumerate(pts):
        z = float(hill(x, y)) - .8; rot = r.uniform(-14, 14)
        for nite in (False, True):
            k = i % 9; bg, win = cabin(200 + k, 6.6, 7.0, 2, cols[k % 8], None, True, nite); G["nh" if nite else "dh"].append(bg.put((x, y, z), (0, 0, rot)))
            if nite: c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); W["u%d" % i] = [(x + q[0] * c, y + q[0] * s - .05, z + q[1], q[2], q[3], q[4]) for q in win]
    json.dump(W, open(T5 + "wins.json", "w"))
    X, Y = np.meshgrid(np.linspace(-190, 200, 160), np.linspace(24.5, 240, 100)); Z = hill(X, Y); grid("hill", np.stack([X, Y, Z], -1), TW.rock_mat("n_rock", "#9aa0a0", "#7a8084", "#6f9a48"))
    P = TW.plants(); n = 80 if quick else 420; x, y = g.uniform(-150, 160, n * 3), g.uniform(30, 200, n * 3); q = [i for i in range(len(x)) if all((x[i] - a) ** 2 + (y[i] - b) ** 2 > 36 for a, b in pts)][:n]; x, y = x[q], y[q]; k = g.integers(3, size=len(x))
    for i, me in enumerate((spruce(1), spruce(2), P["tree"][0])): FL.scatter("ht%d" % i, me, np.stack([x, y, hill(x, y) - .3], 1)[k == i], g.uniform(.7, 1.3, (k == i).sum()), g.uniform(0, 6.28, (k == i).sum()))
    # sea on every side, mountains
    xs = np.concatenate([np.linspace(-4000, -70, 40), np.linspace(-66, 66, 150), np.linspace(70, 4000, 40)]); ys = np.concatenate([np.linspace(-6000, -84, 60), np.linspace(-80, 7.0, 130)]); X, Y = np.meshgrid(xs, ys); near = np.exp(-np.maximum(0, -Y) / 9.0) * .55 * (np.abs(X) < 80); grid("sea", np.stack([X, Y, np.full_like(X, SEA)], -1), TW.sea_mat("nsea", "#0c4a66", "#14708c", "#2f9aa8"), attrs=dict(near=near))
    snow = ("#5f7486", "#dfe9f2", "#ffffff"); S5.ridges(((230, -900, 900, 210, 8, ("#5c6f62", "#8a9a96", "#eef4fa"), 260), (520, -1200, 1300, 470, 5, snow, 500), (1150, -2200, 2300, 820, 12, ("#6f8aa4", "#eef4fa", "#ffffff"), 900)))
    b4 = set(bpy.data.objects); S5.ridges(((230, -900, 700, 60, 3, ("#4a6a4c", "#6d8a62", "#a0aca0"), 160), (560, -1400, 900, 330, 8, snow, 420), (1300, -2400, 2100, 640, 5, ("#6f8aa4", "#eef4fa", "#ffffff"), 900)))      # the other side of the fjord: the same mountains, turned round
    for o in bpy.data.objects:
        if o not in b4: o.rotation_euler = (0, 0, math.pi)
    for i, (x, y, c) in enumerate(((-70, -205, "red"), (-40, -212, "yel"), (-20, -208, "red"), (12, -210, "wht"), (40, -206, "red"), (75, -214, "yel"))): S5.hut(c, i).put((x, y, SEA + .8), (0, 0, 180), 1.5)
    # street things
    for x in (-13.0, 1.0, 12.8, 21.5): TW.lamppost().put((x, 6.4, 0), (0, 0, 180))
    for x, y, c in ((14.6, 3.0, "blue"), (15.4, 3.4, "redm"), (14.9, 4.1, "yel"), (-14.5, 5.4, "blue")): PR.drum(c).put((x, y, 0), (0, 0, 40 * x))
    C = PR.crate(); [C.put((x, y, z), (0, 0, a)) for x, y, z, a in ((9.4, 13.8, 0, 6), (9.5, 13.8, .6, -12), (10.4, 13.9, 0, 20), (16.6, 2.6, 0, 40), (3.4, 2.0, 0, 15), (3.3, 2.05, .6, 35), (4.3, 1.6, 0, 60))]; [TW.pot_tree(k, (x, 14.6, 0), 1.0) for x, k in ((-7.0, "bou"), (0.0, "gin"), (6.6, "bou"), (13.6, "gin"))]
    for x, y, a, c in ((14.0, -3.6, 80, "#c0301e"), (19.5, -5.0, 95, "#f4efe2"), (25.0, -3.4, 86, "#3c86b8"), (-16.5, -3.4, 92, "#f2b532"), (-23.0, -5.0, 84, "#c0301e")): TW.boat(c, 0).put((x, y, SEA + .03), (2, -2, a))
    rod((-5.6, 12.4, 0), (-5.6, 12.4, 2.5), .045, M["iron"]); quad(.70, 1.0, (-5.6, 12.35, 2.75), (0, 0, 0), picture("n_nopark", T5 + "n_nopark.png", .3, coat=.4, alpha=True)); quad(.70, 1.0, (-5.6, 12.45, 2.75), (0, 0, 180), picture("n_nopark", T5 + "n_nopark.png", .3, coat=.4, alpha=True))
    box((1.3, .08, 1.5), (4.55, 1.2, 1.55), mat=m["beam"], bevel=.02); [rod((4.55 + s * .55, 1.24, 0), (4.55 + s * .55, 1.24, 2.4), .05, m["beam"]) for s in (-1, 1)]; quad(1.1, 1.38, (4.55, 1.15, 1.55), (0, 0, 0), picture("n_noweb", T5 + "n_noweb.png", .5))
    for x0_, x1_, z in ((-13, 1, 4.6), (1, 12.8, 4.6)): TW.bunting((x0_, 6.4, z), (x1_, 6.4, z), .7, 18, ("#c0301e", "#ffffff", "#2a5a9a", "#ffffff"))

    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    def put(e, x, y, z, a, p=0.0): e.rotation_mode = "XYZ"; e.location = (x, y, z); e.rotation_euler = (math.radians(p), 0, math.radians(a))
    add("yq", lambda: put(named(craft.yellow()), *YQ[:2], 0, YQ[2])); add("yq0", lambda: put(craft.yellow(), *YQ[:2], 0, YQ[2])); add("bm", lambda: put(craft.black(), BM[0], BM[1], SEA - 1.82, BM[2]))
    add("bs", lambda: put(craft.black(), *slip_pose(0.0))); add("cradle", lambda: cradle(m)); add("ystep", lambda: ladder(m))
    # light
    TW.SUN = SUNH; so = sun(SUNH, 5.0, "#ffe9c6", .8); sky(); wd = bpy.context.scene.world; nw = night_world(); moon = sun((.42, .60, -.62), .55, "#9fc0ff", 2.0); lamps = [point((x, 6.0, 3.6), 90, "#ffb866", .15) for x in (-13.0, 1.0, 12.8, 21.5)] + [area((7.4, -20, 5), (7.4, -9, 1), 5, 120, "#8fb4ff"), area((2, 2, 7), (2, 15, 3), 9, 260, "#ffc98a")]
    G["night"] = [moon] + lamps + G.pop("nh"); G["day"] = [so] + G.pop("dh")

    def pick(v):
        v = (v or "").split("."); nite = "night" in v
        for k, o in G.items():
            on = nite if k == "night" else not nite if k == "day" else k in v
            for e in o: e.hide_render = not on
        bpy.context.scene.world = nw if nite else wd; pick.sun0 = tuple(SUNH)
    def aim_(d): so.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()
    pick.aim = aim_; pick.sun0 = tuple(SUNH); return pick, dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=14)


def slip_pose(s, dy=0.0):
    """The black one on the slip, s metres farther down: x, y, z, heading, pitch (nose to the sea and down)."""
    a = math.atan(SLIP[3]); y = 1.4 - s * math.cos(a); return (SLIP[0] + SLIP[1]) / 2, y, slip_z(y) + .42 if y < SLIP[2] else .42, 180.0, -math.degrees(a)


def cradle(m):
    a = math.degrees(math.atan(SLIP[3])); x = (SLIP[0] + SLIP[1]) / 2
    for s in (-1, 1): y = -.5; box((.22, 13.0, .24), (x + s * 1.0, y, slip_z(y) + .16), (a, 0, 0), m["beam"], .02)
    for q in (-5.2, -2.0, 1.4, 4.4): z = slip_z(q); box((2.9, .34, .26), (x, q, z + .36), (a, 0, 0), m["beam"], .03); [box((.5, .32, .6), (x + s * 1.15, q, z + .72), (0, s * -38, 0), m["beam"], .03) for s in (-1, 1)]


def ladder(m):
    """Short steps beside the yellow one, for the painter."""
    x, y = YQ[0] + 1.75, YQ[1] - .3; PR.step_ladder(1.0).put((x + .35, y, 0), (0, 0, -90))


def named(e, s=1):
    """HANDLEVOGN on the side(s) of the yellow submarine, painted on its round belly."""
    im = picture("n_cart", T5 + "n_cart.png", .4, coat=.3, alpha=True); R = craft.R0 + .012; w, h = 2.36, .66; n = 14
    for s in (1, -1):
        V, F, U = [], [], []
        for j in range(n + 1):
            t = math.radians(-1.5) - (1 - j / n) * h / R
            for i in range(9): u = i / 8; y = (-1 if s < 0 else 1) * (u - .5) * w + .20; V.append((s * R * math.cos(t), y, craft.HZ + R * math.sin(t)))
        for j in range(n):
            for i in range(8):
                a = j * 9 + i; q = (a, a + 1, a + 10, a + 9); F.append(q)
                for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): U.append(((i + di) / 8, (j + dj) / n))
        o = mesh("cart", V, F, im, smooth=60, uv=U); o.parent = e
    return e


_sp = {}


def spruce(k):
    """A slim northern spruce: stacked ragged cones."""
    r = random.Random(k); V, F = [], []; n = 14; H = 7.5
    for i in range(9):
        u = i / 9; z0, z1 = .8 + H * u * .92, .8 + H * u * .92 + 1.9 * (1 - .45 * u); rr = 1.55 * (1 - u) ** .9 + .16; b = len(V)
        for j in range(n): t = 2 * math.pi * (j + .5 * (i % 2)) / n; q = rr * (1 if j % 2 else .66) * r.uniform(.88, 1.12); V.append((q * math.cos(t), q * math.sin(t), z0 - (.32 if j % 2 else .05) * r.uniform(.6, 1.3)))
        V.append((0, 0, z1)); F += [(b + j, b + (j + 1) % n, b + n) for j in range(n)] + [tuple(range(b + n - 1, b - 1, -1))]
    V0 = len(V); V += [(.16 * math.cos(t), .16 * math.sin(t), z) for z in (0, 1.2) for t in np.linspace(0, 6.28, 7)[:-1]]; F += [(V0 + j, V0 + (j + 1) % 6, V0 + 6 + (j + 1) % 6, V0 + 6 + j) for j in range(6)]
    me = bpy.data.meshes.new("spruce%d" % k); me.from_pydata(V, [], F); me.materials.append(surf("nspr%d" % k, ("#2f5a3c", "#3d6b40")[k % 2], .9, dirt=.2, var=.25, scale=.6)); me.update(); return me


def sky():
    """Clear northern day: pale at the horizon, a few clouds."""
    SV.SUN = Vector((.46, .52, -.72)).normalized(); p = SV.sky(T5 + "sky_n.hdr", seed=47); return SV.world_tex(p, .95)


def night_world():
    """Deep blue sky with stars; the northern lights are painted by the film."""
    w = bpy.data.worlds.new("night"); w.use_nodes = True; N = w.node_tree; bg = N.nodes["Background"]; co = N.nodes.new("ShaderNodeTexCoord"); sp = N.nodes.new("ShaderNodeSeparateXYZ"); N.links.new(co.outputs["Generated"], sp.inputs[0]); rp = N.nodes.new("ShaderNodeValToRGB"); N.links.new(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp; e.elements[0].position = 0.0; e.elements[0].color = (.030, .085, .16, 1); e.elements[1].position = .5; e.elements[1].color = (.006, .016, .050, 1); N.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.15; return w


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; reset(); t = time.time(); pick, q = build(quick="q" in A); print("built %.1f" % (time.time() - t), flush=True); B = tuple(SUNB); Hh = tuple(SUNH)
    C = {"11": ((9, -36, 5.5), (-1, 14, 6.5), 28, "night", Hh), "12": ((7.6, -17.8, 1.1), (7.3, -8, 2.2), 27, "night", Hh), "17": ((-2.2, -9.5, 1.4), (-7.5, 0, .9), 27, "bs.cradle", Hh), "21": ((-3.4, 13.4, 1.5), (-7.6, 3.5, 1.5), 27, "yq", B), "24": ((-.4, -20.0, 3.0), (-1.2, 2, .4), 25, "bm.yq", Hh), "27": ((7.5, -1.6, 2.3), (6.8, -20, -.4), 26, "", B), "23": ((-2.4, 7.0, 1.5), (-6.6, 8.6, 1.85), 32, "yq.ystep", Hh), "20": ((0, 3, 2.4), (-5, -26, -.2), 26, "", B)}
    for k in [a for a in A if a in C]:
        l, tg, f, v, sn = C[k]; pick(v); pick.aim(sn); cycles(360, 640, 10, 5, 3, 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 30000; t = time.time(); render("/home/claude/jet/sub/pv/har_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
