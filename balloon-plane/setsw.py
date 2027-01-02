"""Any picture of the plan as a plate: render(shot, u, W, H, spp, path).  Sets: base (hangar + airfield), town, sky, pit (cockpit)."""
import math, os, random, sys
import plan
sys.path[:0] = ["/home/claude/jet/wing", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW, flora as FL
import landw as LW, planew as PW
from landw import *
import set_valley as SV
LAST = [None, None, None]
SUN0 = dict(base=(.60, .58, -.52), town=(.62, .44, -.56), sky=(-.62, .46, -.48), pit=(-.55, .35, -.6))


class Picker:
    def __init__(self, name, suns): self.G = {}; self.so = suns; self.sun0 = SUN0[name]
    def add(self, key, fn): a = set(bpy.data.objects); fn(); self.G.setdefault(key, []).extend(o for o in bpy.data.objects if o not in a)
    def __call__(self, v):
        v = (v or "").split(".")
        for k, o in self.G.items():
            on = k in v if not k.startswith("!") else k[1:] not in v
            for e in o: e.hide_render = not on
    def aim(self, d): self.so.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()


def hsky(d, seed=31, k=1.0): SV.SUN = Vector(d).normalized(); p = SV.sky(T10 + "sky%d.hdr" % seed, seed=seed); return SV.world_tex(p, k)


# ------------------------------------------------------------------ hangar and airfield
SHAPE = np.array([(0, 1.42), (-.30, 1.40), (-.46, 1.20), (-.47, .96), (-.38, .76), (-.62, .74), (-.92, 1.00), (-1.20, 1.36), (-1.46, 1.46), (-1.58, 1.26), (-1.40, .98), (-1.10, .50), (-.84, .12), (-.70, -.30), (-.80, -.66), (-.98, -.96), (-1.26, -1.00), (-1.32, -1.18), (-1.14, -1.32), (-.78, -1.28), (-.50, -.90), (-.20, -.58)]); SHAPE = np.vstack([SHAPE, SHAPE[::-1][:-1] * [-1, 1]])


HS_, HY = .64, 1.8                                                                       # the hole is stretched along the roof, so that it has his shape when it is seen from below


def inside(P, sc):
    import cv2
    S = (SHAPE * sc * [1.0, HY] + HOLE).astype(np.float32).reshape(-1, 1, 2); q = np.asarray(P, float).reshape(-1, 2); near = np.hypot(*(q - HOLE).T) < 1.9 * HY * sc; o = np.zeros(len(q), bool); o[near] = [cv2.pointPolygonTest(S, (float(a), float(b)), False) > 0 for a, b in q[near]]; return o.reshape(np.asarray(P).shape[:-1])


def hangar(pk):
    M = LW.cmats(); wd = surf("h_wood", "#9a6a3c", .7, dirt=.28, var=.16, bump="wood", bstr=.35); be = surf("h_beam", "#6a4022", .6, dirt=.25, var=.12, bump="wood", bstr=.3); fl = surf("h_floor", "#8c8f92", .42, dirt=.35, var=.12, scale=.5); Y0, Y1 = -9.5, 11.0
    def xs(): return np.concatenate([np.linspace(-RX, 5.2, 90), np.arange(5.22, 8.35, .028), np.linspace(8.4, RX, 24)])
    ys = np.concatenate([np.linspace(Y0, .6, 36), np.arange(.64, 5.3, .036), np.linspace(5.35, Y1, 24)]); X, Y = np.meshgrid(xs(), ys, indexing="ij")
    def shell(off, mat, sc, nm, noise=0.0, flip=False):
        Z = np.maximum(roof(X), 0) + off + noise * fbm(X, Y, .35, 4, 4); P = np.stack([X * (1 + off / 12), Y, Z], -1); mid = (P[:-1, :-1] + P[1:, 1:]) / 2; return grid(nm, P, mat, drop=inside(mid[..., :2] / [1 + off / 12, 1], sc), flip=flip)
    def broken(): shell(0, wd, HS_, "roof", flip=False); shell(.10, be, HS_, "roof2"); shell(.42, M["snow"], HS_ * 1.16, "roofsnow", .35)
    def whole(): Z = roof(X); [grid("roofw", np.stack([X * (1 + o / 12), Y, Z + o], -1)[::3, ::3], m) for o, m in ((0, wd), (.45, M["snow"]))]
    pk.add("hole", broken); pk.add("!hole", whole)
    def splint():
        r = random.Random(5); S = np.vstack([SHAPE, SHAPE[:1]]) * HS_ * [1, HY] + HOLE; d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S, axis=0).T))])
        for q in np.linspace(0, d[-1], 70)[:-1]: x, y = np.interp(q, d, S[:, 0]), np.interp(q, d, S[:, 1]); z = float(roof(x)); c = np.array([x, y, z]); t = np.array([HOLE[0] - x, HOLE[1] - y, 0]); t /= np.linalg.norm(t) + 1e-6; L = r.uniform(.05, .22); e = c + t * L * .6 + [0, 0, -L * .8]; w = np.array([-t[1], t[0], 0]) * r.uniform(.03, .07); mesh("spl", [c + w, c - w, e, c + [0, 0, .06]], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], wd)
    pk.add("hole", splint)
    # planks and arches
    for y in np.arange(Y0, Y1 + .1, 2.55):
        if abs(y - HOLE[1]) < 2.4: continue
        x = np.linspace(-RX + .1, RX - .1, 60); tube(np.stack([x * .985, np.full(60, y), np.maximum(roof(x) - .14, .1)], 1), .13, be, res=5); True or rod((-RX * .80, y, float(roof(RX * .8)) - .1), (RX * .80, y, float(roof(RX * .8)) - .1), .07, be)
    for q in np.linspace(.12, .88, 11):
        x = -RX + 2 * RX * q; z = float(roof(x)) - .03
        if abs(x - HOLE[0]) > 1.5: box((.10, Y1 - Y0, .08), (x, (Y0 + Y1) / 2, z), mat=be, bevel=.01)
    # floor
    box((2 * RX, Y1 - Y0 + .5, .3), (0, (Y0 + Y1) / 2, -.15), mat=fl, bevel=0); [box((.10, 17, .006), (x, .5, .004), mat=surf("h_line", "#ffd23f", .5, dirt=.3), bevel=0) for x in (-8.2, 8.2)]
    # front wall behind the camera stays open; side things along the walls
    wall = [box((.18, Y1 - Y0, 2.2), (s * (RX - .25), (Y0 + Y1) / 2, 1.0), mat=wd, bevel=0) for s in (-1, 1)]
    for s in (-1, 1): box((.9, 5.6, .09), (s * 9.9, -3.6, .98), mat=be, bevel=.02); [rod((s * 9.6, y, 0), (s * 9.6, y, .95), .05, be) for y in (-6.2, -1.0)]
    r = random.Random(3); cols = ("#d8402c", "#2f8f86", "#ffc81e", "#2468c0", "#f6efe0")
    for s in (-1, 1):
        for i in range(9): y = -6.1 + i * .6; h = r.uniform(.18, .42); cyl(.13, h, (s * 9.9, y, 1.02 + h / 2), mat=surf("can%d" % (i % 5), cols[i % 5], .35, coat=.4, dirt=.1), n=22, bevel=.02)
        for z in (2.2, 2.9): box((.42, 5.0, .06), (s * 10.0, -3.6, z), mat=be, bevel=.01); [box((.30, r.uniform(.2, .5), r.uniform(.2, .45)), (s * 10.0, -5.8 + .62 * i, z + .22), mat=surf("bx%d" % (i % 5), ("#b98a5a", "#8a6238", "#d8b080", "#2f8f86", "#a84a2a")[i % 5], .7, dirt=.2), bevel=.02) for i in range(8)]
    # coffee sacks, heater, steps, tool box, lamps
    sk = surf("h_sack", "#c9a06a", .95, dirt=.25, var=.14, scale=1.2, bump="plaster_n", bstr=.8)
    def sack(x, y, z, a, t=0):
        o = box((.62, .95, .36), (x, y, z + .18), (0, t, a), sk, .15, 4); return o
    for i, (x, y, z, a, t) in enumerate(((-5.9, 4.0, 0, 10, 0), (-6.6, 4.3, 0, -14, 0), (-5.7, 4.8, 0, 30, 0), (-6.2, 4.2, .34, 22, 0), (-6.3, 4.9, .34, -20, 0), (-6.1, 4.5, .68, 5, 0), (-7.4, 4.5, 0, 50, 0))): sack(x, y, z, a, t)
    st = surf("h_stove", "#2a2c30", .5, metal=.5, dirt=.15); cyl(.42, .95, (8.9, 2.2, .62), mat=st, n=30, bevel=.05); rod((8.9, 2.2, 1.0), (8.9, 2.2, 4.0), .10, st); box((.36, .02, .30), (8.60, 2.52, .58), (0, 0, -42 + 180), glow("h_fire", "#ff7a1e", 9.0), .0); [rod((8.9 + .3 * math.cos(a), 2.2 + .3 * math.sin(a), 0), (8.9 + .3 * math.cos(a), 2.2 + .3 * math.sin(a), .2), .03, st) for a in (0, 2.1, 4.2)]; point((8.35, 2.85, .8), 60, "#ff8a3a", .2)
    br = surf("h_bulb", "#1f6b4a", .4, coat=.5, dirt=.1)
    for x, y in ((-4.5, 3.6), (1.0, 6.5), (4.3, -2.5), (-4.5, -4.5)): rod((x, y, 3.7), (x, y, float(roof(x))), .018, M["iron"]); cyl(.36, .22, (x, y, 3.66), mat=br, n=30, r2=.08); ball(.11, (x, y, 3.56), glow("h_lamp", "#ffdca0", 16), seg=16); point((x, y, 3.3), 300, "#ffc98a", .15)
    quad(4.6, .985, (0, 10.9, 5.1), (0, 0, 180), picture("w_hang", T10 + "w_hang.png", .4, coat=.3, alpha=True))
    quad(.9, .9, (-10.9, 2.4, 2.1), (0, 0, 90), picture("w_note", T10 + "w_note.png", .7)) if False else None
    area((3.5, 10.5, 5.2), (2.5, .5, 1.2), (6, 3), 1900, "#ffe3bd"); area((-6, 9, 4.5), (-1, 0, 1.6), (4, 3), 900, "#cfe2ff")
    # door frame
    for s in (-1, 1): box((.45, .5, 2.3), (s * (RX - .3), Y0, 1.1), mat=be, bevel=.03)


def base(quick=False):
    hsky(SUN0["base"], 41); so = sun(Vector(SUN0["base"]).normalized(), 4.0, "#ffdfae", .8); pk = Picker("base", so); M = LW.cmats()
    mountains(170, 900, 420, 3, 3600, hole=60.0, gap=(224, 26)); forest(900, 170, 900, 420, 3, 75, 520, keep=lambda x, y: (np.abs(x) > 42) & (np.hypot(x, y) > 70))
    # field of snow, cleared runway
    X, Y = np.meshgrid(np.concatenate([np.linspace(-120, -16, 60), np.linspace(-15, 15, 90), np.linspace(16, 120, 60)]), np.concatenate([np.linspace(-170, -11, 220), np.linspace(-10.5, -9.0, 4)]), indexing="ij"); a = np.abs(X); Z = .55 * ss(9.5, 11.5, a + .7 * fbm(X, Y, .25, 5, 3)) * ss(-9.6, -12, Y) * (1 + .9 * fbm(X, Y, .10, 8, 4)) - .03 + .03 * fbm(X, Y, .6, 2, 3); grid("field", np.stack([X, Y, Z], -1), snow_mat())
    rw = surf("b_run", "#8d949e", .55, dirt=.15, var=.14, scale=.35); box((17.0, 160, .1), (0, -89.6, -.02), mat=rw, bevel=0); wl = surf("b_line", "#f6f8fb", .6, dirt=.1); [box((.34, 3.4, .012), (0, -16 - 6.5 * i, .036), mat=wl, bevel=0) for i in range(22)]; [box((.22, 160, .012), (s * 7.9, -89.6, .036), mat=wl, bevel=0) for s in (-1, 1)]
    g = np.random.default_rng(4); [puffs for puffs in ()]; [ball(g.uniform(.3, .9), (s * g.uniform(9.8, 11.5), y, .25), snow_mat(), seg=14, scale=(1.3, 1.5, .7)) for s in (-1, 1) for y in np.arange(-13, -160, -3.1)]
    [cyl(.09, .5, (s * 9.0, -14 - 9 * i, .25), mat=M["iron"], n=12) for s in (-1, 1) for i in range(15)]; [ball(.14, (s * 9.0, -14 - 9 * i, .55), glow("b_rl", "#ffd070", 7), seg=12) for s in (-1, 1) for i in range(15)]
    hangar(pk); box((700, 700, .1), (0, 0, -.42), mat=snow_mat(), bevel=0)
    pk.add("storm", lambda: [cloud(c, w, h, cloud_mat("cl_d", "#8b97b0", .05, "#3a4a6a"), n, sd, D=160, seg=80, R=90) for c, w, h, n, sd in (((-40, -780, 250), 620, 260, 30, 1), ((170, -760, 190), 380, 170, 14, 2))])
    # outside of the hangar: front arch, windsock, hut
    be = surf("h_beam", "#6a4022", .6); x = np.linspace(-RX, RX, 80); tube(np.stack([x, np.full(80, -9.9), np.maximum(roof(x), .0) + .05], 1), .24, surf("h_red", "#0e6a7a", .5, coat=.3, dirt=.1), res=6); quad(7.0, 1.5, (0, -10.25, 7.1), (0, 0, 0), picture("w_hang", T10 + "w_hang.png", .4, coat=.3, alpha=True)); [rod((q, -10.1, 5.7), (q, -10.1, 6.6), .05, be) for q in (-2.6, 2.6)]
    rod((-13.5, -14, 0), (-13.5, -14, 6.0), .06, M["white"]); t = np.linspace(0, 2 * math.pi, 24, endpoint=False); grid("sock", np.array([np.stack([-13.5 - .1 - 2.2 * k, -14 + (.38 - .2 * k) * np.cos(t), 5.8 - .5 * k ** 2 + (.38 - .2 * k) * np.sin(t)][0:1] * 24 if False else [np.full(24, -13.6 - 2.2 * k), -14 + (.38 - .2 * k) * np.cos(t), 5.8 - .5 * k ** 2 + (.38 - .2 * k) * np.sin(t)], 1) for k in np.linspace(0, 1, 16)]), [surf("sk_o", "#ff6a1e", .8), surf("sk_w", "#fdf7ea", .8)], closed=True, mi=np.repeat(((np.arange(15) // 3) % 2)[:, None], 24, 1))
    LW.chalet(21, 6.5, 6.0, "#f6e9cf", "#c9101c").put((-20, -24, -.4), (0, 0, 90)); LW.chalet(22, 7.5, 7.0, "#dfe9ee", "#1f6b4a").put((21, -30, -.4), (0, 0, -90))
    # planes that stand still
    def put(o, x, y, a): o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(a))
    pk.add("his", lambda: put(PW.plane("his", True, [.92, .98, .9, 1.0, .95, .9, 1.0, .92], rot=.6), 0, 0, 0)); pk.add("his2", lambda: put(PW.plane("his", True, .0, rot=.6), 0, 0, 0)); pk.add("boss", lambda: put(PW.plane("boss", True, rot=.2), 3.0, -27, 152))
    def tub():
        w = surf("t_wood", "#a8703c", .6, dirt=.2, var=.12, bump="wood", bstr=.3); t = np.linspace(0, 2 * math.pi, 40, endpoint=False); x, y = TUB; grid("tub", np.array([np.stack([x + r * np.cos(t), y + r * np.sin(t), np.full(40, z)], 1) for r, z in ((.40, .02), (.50, .40), (.47, .41), (.40, .28))]), w, closed=True); [grid("hoop", np.array([np.stack([x + (r + e) * np.cos(t), y + (r + e) * np.sin(t), np.full(40, z + dz)], 1) for e, dz in ((.005, -.03), (.02, 0), (.005, .03))]), M["iron"], closed=True) for r, z in ((.425, .12), (.475, .31))]; cyl(.465, .02, (x, y, .33), mat=surf("t_wat", "#7fd6ea", .05, coat=1.0, dirt=0, var=0), n=40)
        xs = np.linspace(-2.9, 2.9, 230); X_, Y_ = np.meshgrid(xs, xs, indexing="ij"); R_ = np.hypot(X_, Y_ * 1.08); nz_ = fbm(X_ * 1.3 + 7, Y_ * 1.3, 1.0, 11, 3); n2_ = fbm(X_ * 5, Y_ * 5, 1.0, 12, 4); Z_ = .40 * np.exp(-((R_ - 1.22 - .25 * nz_) / .46) ** 2) * (.62 + .95 * nz_) + .10 * np.exp(-((R_ - 1.7) / .5) ** 2) * nz_ + .035 * n2_ - .045; P_ = np.stack([x + X_, y + Y_, Z_], -1); C_ = (Z_[:-1, :-1] < -.012) & (Z_[1:, 1:] < -.012); grid("snowpile", P_, snow_mat(), drop=C_); box((.9, .55, .46), (x + .05, y - .62, .23), mat=surf("t_box", "#b98a5a", .7, dirt=.2), bevel=.02)
    pk.add("tub", tub)
    def chute():                                                             # the plane is loaded: an open hatch with a ramp
        pass
    return pk, dict(bounces=5, diffuse=3, glossy=2, thr=.09, spp=14)


# ------------------------------------------------------------------ the town
HOUSES = [(-13.5, 3.0, 62, 8.8, "#f6e9cf", "#1f6b4a", None), (-15.0, -8.0, 90, 9.2, "#f2c9a0", "#b8321e", "w_bak"), (-5.8, 13.6, 14, 9.0, "#f7f0e0", "#b8321e", "w_hotel"), (7.2, 13.2, -16, 8.6, "#dfe9ee", "#2468a0", None), (14.2, 4.2, -66, 9.4, "#f6e0b8", "#1f6b4a", "w_cafe"), (15.6, -8.6, -92, 8.8, "#f2d4c4", "#7a2a18", None), (-17, -20.5, 104, 8.6, "#e8eee0", "#2468a0", None), (17.5, -21, -100, 9.0, "#f7f0e0", "#1f6b4a", None)]
SINK = 1.75                                                                  # so deep the houses stand in the snow


def tz(x, y):
    """Height of the snow in the town."""
    x, y = np.asarray(x, float), np.asarray(y, float); z = .10 * fbm(x, y, .30, 12, 4) * ss(0, 6, np.hypot(x, y)) + .0
    for hx, hy, *_ in HOUSES: z = z + .55 * np.exp(-((np.hypot(x - hx, y - hy) - 1.2) / 2.6) ** 2)
    return z + peaks(x, y, 75, 620, 360, 11) * ss(38, 90, np.hypot(x, y))


def town(quick=False):
    hsky(SUN0["town"], 43); so = sun(Vector(SUN0["town"]).normalized(), 4.1, "#ffd9a2", .8); pk = Picker("town", so); M = LW.cmats(); g = np.random.default_rng(6); r = random.Random(6)
    mountains(75, 620, 360, 11, 3400, hole=60.0, gap=(215, 30)); X, Y = np.meshgrid(np.concatenate([np.linspace(-72, -19, 60), np.linspace(-18.5, 18.5, 190), np.linspace(19, 72, 60)]), np.concatenate([np.linspace(-72, -25, 50), np.linspace(-24.5, 16, 200), np.linspace(16.5, 72, 60)]), indexing="ij"); grid("tsnow", np.stack([X, Y, tz(X, Y)], -1), snow_mat())
    for i, (x, y, a, w, c, s, sg) in enumerate(HOUSES): LW.chalet(30 + i, w, 9.0, c, s, sg).put((x, y, -SINK), (0, 0, a))
    LW.church().put((1.0, 31, -SINK), (0, 0, 0), 1.0); done = [(x, y) for x, y, *_ in HOUSES] + [(1, 31), (1, 42)]
    cols = (("#f6e9cf", "#1f6b4a"), ("#f2c9a0", "#b8321e"), ("#dfe9ee", "#2468a0"), ("#f7f0e0", "#7a2a18"), ("#f2d4c4", "#1f6b4a"))
    for _ in range(4000):
        if len(done) > 58: break
        t, q = r.uniform(0, 6.28), r.uniform(24, 86); x, y = q * math.cos(t), q * math.sin(t) + 4
        if any((x - a) ** 2 + (y - b) ** 2 < 15.5 ** 2 for a, b in done) or (abs(x) < 9 and y < 8): continue
        k = len(done) % 5; done.append((x, y)); LW.chalet(50 + k, 8.4 + .3 * k, 9.0, *cols[k]).put((x, y, float(tz(x, y)) - 1.4), (0, 0, math.degrees(math.atan2(y, x)) - 90 + r.choice((0, 0, 90, -90)) + r.uniform(-14, 14)), r.uniform(.92, 1.08))
    forest(1300, 75, 620, 360, 11, 60, 520, 150, keep=lambda x, y: np.array([all((a - c) ** 2 + (b - d) ** 2 > 90 for c, d in done) for a, b in zip(x, y)]))
    for x, y, s in ((-8.6, 10.2, .62), (11.2, 10.0, .70), (-10.8, -14.5, .66), (10.9, -15.0, .60), (-20, 9, 1.0), (21, 12, 1.1)): o = bpy.data.objects.new("f", LW.fir("fir%d" % (int(abs(x)) % 3), 1 + int(abs(x)) % 3, 9.5 + int(abs(x)) % 3, 2.4, 8)); link(o); o.location = (x, y, -.3); o.scale = (s,) * 3
    LP = [(-7.0, -3.0), (7.4, -3.4), (-6.2, 7.2), (7.0, 7.4), (-7.6, -13), (7.8, -13.4)]; [LW.lamp().put((x, y, 0)) for x, y in LP]; bl = [glow("lb%d" % i, c, 7.0) for i, c in enumerate(("#ffcf70", "#ff6a4a", "#7fd6ff", "#8fe07a"))]
    for p, q in ((0, 1), (2, 3), (4, 5), (0, 2), (1, 3), (0, 4), (1, 5)):
        A_, B_ = np.array([*LP[p], 3.3]), np.array([*LP[q], 3.3]); L = [A_ + (B_ - A_) * u - [0, 0, 1.0 * 4 * u * (1 - u) * .7] for u in np.linspace(0, 1, 22)]; tube(L, .012, M["iron"], res=3); [ball(.065, tuple(L[i] - [0, 0, .08]), bl[i % 4], seg=10) for i in range(1, 21)]
    # fountain frozen over, benches under the snow
    st = M["stone"]; cyl(1.9, .7, (0, 5.0, .12), mat=st, n=40, bevel=.08); cyl(1.75, .3, (0, 5.0, .46), mat=M["snow"], n=40, bevel=.14, seg=4); cyl(.24, 1.7, (0, 5.0, 1.0), mat=st, n=20, bevel=.05); cyl(.85, .16, (0, 5.0, 1.7), mat=st, n=30, bevel=.05); ball(.72, (0, 5.0, 1.82), M["snow"], seg=26, scale=(1, 1, .42)); [cyl(.05, q, (.78 * math.cos(a), 5.0 + .78 * math.sin(a), 1.64 - q / 2), (180, 0, 0), M["ice"], n=8, r2=.005) for a, q in zip(np.linspace(0, 6.28, 16), g.uniform(.3, .85, 16))]
    # the cafe's counter with the big machine
    cx, cy, ca = 8.1, 1.2, -66
    def bar():
        with Bag("bar", False) as b:
            w = surf("bar_w", "#8a4a22", .5, coat=.3, dirt=.15, var=.1, bump="wood", bstr=.2); rd = surf("bar_r", "#c9201c", .16, coat=1.0, dirt=.02, var=.02); ch = surf("bar_c", "#eef2f6", .09, metal=1.0, dirt=.02, var=0); bk = surf("bar_b", "#17181c", .5, dirt=0, var=0); cr = surf("bar_cr", "#fff3da", .3, coat=.5, dirt=.03)
            box((3.2, .85, .95), (0, 0, .40), mat=w, bevel=.02); box((3.4, 1.0, .09), (0, 0, .92), mat=cr, bevel=.03); [box((.05, .02, .8), (x, -.435, .42), mat=surf("bar_g", "#5a2c12", .6), bevel=0) for x in np.linspace(-1.5, 1.5, 13)]
            z = .965; box((1.30, .58, .12), (0, .05, z + .06), mat=ch, bevel=.03); box((1.24, .48, .62), (0, .14, z + .78), mat=rd, bevel=.13, seg=5); box((1.24, .20, .62), (0, .28, z + .38), mat=ch, bevel=.03); t = np.linspace(0, math.pi, 20); ball(.40, (0, .12, z + 1.06), ch, seg=30, scale=(1, .55, .75)); ball(.07, (0, .12, z + 1.42), surf("bar_gold", "#ffc53a", .2, metal=1.0), seg=16); cyl(.17, .05, (0, -.12, z + .84), (90, 0, 0), cr, n=36, bevel=.01); cyl(.20, .04, (0, -.11, z + .84), (90, 0, 0), ch, n=36, bevel=.01); box((.02, .02, .13), (-.05, -.16, z + .86), (0, -52, 0), rd, 0)
            cyl(.095, .12, (0, -.06, z + .46), mat=ch, n=26, bevel=.01); rod((0, -.08, z + .42), (0, -.34, z + .40), .030, bk); cyl(.028, .07, (0, -.06, z + .38), mat=ch, n=14)
            for s in (-1, 1): rod((s * .46, -.06, z + .55), (s * .46, -.14, z + .18), .016, ch); cyl(.045, .09, (s * .46, -.13, z + .70), (90, 0, 0), bk, n=18, bevel=.01)
            for i in range(5): cyl(.055, .08, (-1.35 + .15 * i, .12, z + .04), mat=cr, n=20, r2=.07)
            for i in range(4): cyl(.055, .08, (-1.28 + .15 * i, .12, z + .12), mat=cr, n=20, r2=.07)
            quad(.62, .23, (1.12, -.06, z + .26), (-6, 0, 0), picture("w_empty", T10 + "w_empty.png", .5, alpha=True)); box((.05, .02, .16), (1.12, -.03, z + .08), mat=bk, bevel=0)
            for x in (-1.6, 1.6): rod((x, .35, 0), (x, .35, 2.75), .05, w); rod((x, -.45, .9), (x, -.45, 2.45), .04, w)
            for i in range(12): mesh("aw", [(-1.9 + 3.8 * i / 12, .5, 2.95), (-1.9 + 3.8 * (i + 1) / 12, .5, 2.95), (-1.9 + 3.8 * (i + 1) / 12, -.95, 2.40), (-1.9 + 3.8 * i / 12, -.95, 2.40)], [(0, 1, 2, 3), (3, 2, 1, 0)], rd if i % 2 else cr); mesh("aw2", [(-1.9 + 3.8 * i / 12, -.95, 2.40), (-1.9 + 3.8 * (i + 1) / 12, -.95, 2.40), (-1.9 + 3.8 * (i + 1) / 12, -.97, 2.18), (-1.9 + 3.8 * i / 12, -.97, 2.18)], [(0, 1, 2, 3), (3, 2, 1, 0)], rd if i % 2 else cr)
            box((3.9, 1.55, .26), (0, -.22, 2.86), (-20.5, 0, 0), M["snow"], .12, 4)
        return b
    bar().put((cx, cy, 0), (0, 0, ca)); pk.cafe = (cx, cy, ca)
    return pk, dict(bounces=4, diffuse=2, glossy=2, thr=.08, spp=13)


# ------------------------------------------------------------------ sky
def sky(quick=False):
    """The clouds the planes fly into, and the inside of the big dark one."""
    pk = Picker("sky", sun(Vector(SUN0["sky"]).normalized(), 4.2, "#ffd9a4", 1.0)); so2 = pk.so
    lite = cloud_mat("cl_w", "#ffffff", .10, "#b8cdea"); dark = cloud_mat("cl_d", "#8b97b0", .05, "#3a4a6a"); fog = cloud_mat("cl_f", "#b4c4da", .20, "#9db3d0")
    def clear():
        o = mountains(700, 1900, 620, 5, 9000, n=(170, 420)); o.location = (0, 0, -900)
        puffs = [((-120, 330, -60), 340, 190, 26, 1), ((120, 380, 40), 300, 230, 22, 2), ((20, 360, 130), 240, 150, 16, 3)]
        for c, w, h, n, s in puffs: cloud(c, w, h, dark, n, s, D=150, seg=90, R=78)
        g = np.random.default_rng(3); [cloud((x, y, z), w, w * .28, lite, 7, 10 + i, seg=40) for i, (x, y, z, w) in enumerate(((-330, 300, -150, 190), (330, 260, -170, 170), (-210, 120, -190, 130), (190, 60, -210, 140), (40, -60, -240, 150), (-420, 650, -60, 260), (460, 700, -40, 280)))]
    pk.add("clear", clear)
    def inner():
        g = np.random.default_rng(8)
        for i in range(40): t = i * 2.4; r = g.uniform(70, 150); puff((r * math.cos(t), r * math.sin(t) + 15, g.uniform(-75, 75)), g.uniform(26, 48), fog, 90 + i, seg=60)
    pk.add("in", inner)
    def gold():
        g = np.random.default_rng(18); o = mountains(700, 1900, 620, 5, 9000, n=(170, 420)); o.location = (0, 0, -900)
        for i in range(22): t = g.uniform(0, 6.28); r = g.uniform(70, 260); puff((r * math.cos(t), r * math.sin(t), g.uniform(-95, -48)), g.uniform(24, 48), lite, 190 + i, seg=54)
        cloud((-60, 420, -10), 420, 200, dark, 20, 4, D=150, seg=80, R=80)
    pk.add("gold", gold)
    W = {}
    w1 = hsky(SUN0["sky"], 47); W["a"] = bpy.context.scene.world; world_gradient("#b4c5db", "#a3b7d2", "#a3b5cf", 1.0); W["b"] = bpy.context.scene.world; call = pk.__call__
    def pick(v): Picker.__call__(pk, v); v_ = (v or "").split("."); bpy.context.scene.world = W["b"] if "in" in v_ else W["a"]; so2.data.energy = 1.3 if "in" in v_ else 4.2; so2.data.color = lin("#dfe9ff")[:3] if "in" in v_ else lin("#ffd9a4")[:3]
    pk.pick = pick; return pk, dict(bounces=4, diffuse=3, glossy=1, thr=.06, spp=14)


# ------------------------------------------------------------------ cockpit
def pit(quick=False):
    """Seen from the board of dials: the pilot sits at the origin and looks to -y. The outside is left to the film (fog)."""
    world_gradient("#c6d6ea", "#9db6d6", "#7f97b8", 1.25); pk = Picker("pit", sun(Vector(SUN0["pit"]).normalized(), 1.6, "#e6efff", 3.0))
    def room(tag, wall, trim, lea, gold):
        W = surf("i_w" + tag, wall, .45, coat=.3, dirt=.08, var=.05); T = surf("i_t" + tag, trim, .35, coat=.6, dirt=.04, var=.03); L = surf("i_l" + tag, lea, .42, coat=.35, dirt=.08, var=.07); C = surf("i_c" + tag, gold, .2, metal=1.0, dirt=.04, var=0); D = surf("i_d", "#1c2026", .55, dirt=.05, var=.03); G = glow("i_g" + tag, "#ffd9a0", 3.0)
        pts = [(-1.50, -1.25), (-1.14, .05), (-.86, .78), (.86, .78), (1.14, .05), (1.50, -1.25)]
        def seg(a, b, z0, z1, mat, th=.07): a, b = np.array(a), np.array(b); d = b - a; L_ = np.hypot(*d); box((L_ + .02, th, z1 - z0), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2), (0, 0, math.degrees(math.atan2(d[1], d[0]))), mat, .012)
        for a, b in zip(pts, pts[1:]):
            bk = a[1] == b[1]; seg(a, b, 0, 2.35 if bk else .92, W); seg(a, b, .90, .98, T, .13)
            if not bk: seg(a, b, 1.93, 2.35, W); seg(a, b, 1.89, 1.97, T, .13)
        for x, y in pts[:3] + pts[3:]: cyl(.055, 1.05, (x, y, 1.42), mat=T, n=20)
        for s in (-1, 1): cyl(.03, 1.0, (s * 1.32, -.60, 1.42), mat=C, n=14)
        box((3.4, 2.6, .10), (0, -.2, 2.36), mat=W, bevel=.03); [box((2.6 - .3 * i, .07, .07), (0, .6 - .45 * i, 2.29), mat=T, bevel=.02) for i in range(4)]; cyl(.13, .05, (.0, .15, 2.29), mat=C, n=30); ball(.10, (0, .15, 2.25), G, seg=16, scale=(1, 1, .5)); point((0, -.1, 2.05), 16 if tag == "h" else 13, "#ffcf96", .12)
        # door in the back with a round window, seat
        box((.66, .05, 1.75), (-.34, .74, .95), mat=T, bevel=.05); cyl(.17, .04, (-.34, .71, 1.48), (90, 0, 0), C, n=30, bevel=.01); cyl(.14, .05, (-.34, .71, 1.48), (90, 0, 0), D, n=30)
        box((.74, .16, 1.0), (0, .36, .92), (6, 0, 0), L, .08, 4); box((.42, .14, .26), (0, .42, 1.55), (6, 0, 0), L, .07, 4); box((.74, .62, .18), (0, .06, .40), mat=L, bevel=.07, seg=4); [box((.10, .5, .10), (s * .43, .05, .70), mat=C if tag == "b" else L, bevel=.03) for s in (-1, 1)]; [rod((x, .27, .55), (x, .31, 1.38), .010, T) for x in (-.22, 0, .22)]
        # edge of the board in front
        box((3.0, .34, .30), (0, -1.02, .56), (-22, 0, 0), D, .06, 4); [cyl(.085, .03, (x, -.86, .69), (68, 0, 0), C, n=26, bevel=.008) for x in np.linspace(-.78, .78, 6)]
        sk = surf("h_sack", "#c9a06a", .95, dirt=.25, var=.14, scale=1.2, bump="plaster_n", bstr=.8)
        if tag == "h": [box((.5, .30, .34), (x, .58, z), (0, a, 0), sk, .12, 4) for x, z, a in ((.56, .17, 0), (.52, .50, 6), (.62, .84, -5))]; box((.20, .03, .26), (.52, .735, 1.62), mat=surf("i_ph", "#fff3da", .5), bevel=.01)
        else: rod((.62, .66, 0), (.62, .66, 1.5), .03, C); box((.50, .03, .36), (.52, .735, 1.70), mat=C, bevel=.02); quad(.42, .42 * .371, (.52, .715, 1.70), (0, 0, 0), picture("w_empty2", T10 + "w_boss.png", .5, alpha=True))
    pk.add("his", lambda: room("h", "#2f8fa0", "#ff9a3a", "#8a5230", "#e8c070")); pk.add("boss", lambda: room("b", "#a81c28", "#fff1d2", "#4a1c24", "#ffc53a"))
    area((0, -2.6, 2.2), (0, 0, 1.2), (2.2, 1.2), 42, "#fff0dc"); return pk, dict(bounces=6, diffuse=4, glossy=3, thr=.05, spp=22)


MOD = dict(base=base, town=town, sky=sky, pit=pit)
def build(name, quick=False):
    if LAST[0] == name: return LAST[2]
    reset(); TW._B.clear(); pick, q = MOD[name](quick); LAST[:] = [name, pick, q]; return q
def render(s, u, W, H, spp, path, quick=False, thr=None, still=False):
    q = build(s.set, quick); pk = LAST[1]; getattr(pk, "pick", pk)(s.var or ""); c = s.key_cam(u, W, H); pk.aim(s.o.get("sun", pk.sun0))
    cycles(c.W, c.H, spp or q["spp"], bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"], trans=3); bpy.context.scene.cycles.adaptive_threshold = thr or q["thr"]
    o = set_cam(c.key()); o.data.clip_end = 60000; o.data.clip_start = s.o.get("clip", .05)
    if still: K.render(path); return c
    plate(path + ".part"); os.replace(path + ".part", path); return c
