"""Any picture of the plan as a plate: render(shot, u, W, H, spp, path).  One set is built once per process and kept while it fits."""
import math, os, sys, time
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *

LAST = [None, None, None]
# where trains stand still inside the plates: shot -> (kind, tip y, heading)
STILL = {"19": ("round", -108.0, 1), "20": ("long", -99.7, 1), "22b": ("long", -108.6, 1), "29": None, "46": None}


def tea():
    """The farmhouse window by the line: a low table with a cup of tea, the field, the track and the hill behind."""
    import set_valley as SV, land, flora as FL
    m = SV.mats(); wood = surf("twood", "#8a5a34", 0.38, coat=0.35, dirt=0.12, var=0.15, bump="wood", bstr=0.08); dark = surf("tdark", "#4b2f1c", 0.5, coat=0.15, dirt=0.15, var=0.12, bump="wood", bstr=0.08)
    pl = surf("tplas", "#eadfc6", 0.9, dirt=0.12, var=0.05); cup = surf("tcup", "#3f8f7c", 0.22, coat=0.7, dirt=0.05, var=0.06); tea_ = surf("ttea", "#7f9a2a", 0.06, coat=1.0, dirt=0); paper = glow("tpap", "#fff0cf", 0.9); gold = surf("tgold", "#dfae4c", 0.25, metal=1.0, dirt=0.05)
    # wall with a wide window, shutters and a sill
    for x0, x1, z0, z1 in ((-3, -1.05, 0, 3), (1.05, 3, 0, 3), (-1.05, 1.05, 0, 0.86), (-1.05, 1.05, 2.42, 3)):
        box((x1 - x0, 0.16, z1 - z0), ((x0 + x1) / 2, 0.50, (z0 + z1) / 2), mat=pl, bevel=0)
    for x in (-1.08, -0.24, 1.08):
        box((0.075 if abs(x) > 1 else 0.05, 0.20 if abs(x) > 1 else 0.10, 1.62), (x, 0.48, 1.64), mat=dark, bevel=0.008)
    for z in (0.86, 2.42):
        box((2.26, 0.22, 0.09), (0, 0.48, z), mat=dark, bevel=0.01)
    box((2.1, 0.08, 0.035), (0, 0.48, 2.00), mat=dark, bevel=0.005); box((2.4, 0.46, 0.05), (0, 0.24, 0.905), mat=wood, bevel=0.012)
    for x in (-2.35, 2.35):
        box((0.16, 0.2, 3), (x, 0.40, 1.5), mat=dark, bevel=0.01)
    # cup, pot, wind bell
    def lathe(prof, at, mat, n=48):
        P = np.zeros((len(prof), n, 3)); a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        for i, (r, z) in enumerate(prof):
            P[i, :, 0], P[i, :, 1], P[i, :, 2] = at[0] + r * np.cos(a), at[1] + r * np.sin(a), at[2] + z
        return land.grid("lathe", P, mat, closed=True, flip=True)
    T0 = 0.93
    lathe([(0.001, 0.004), (0.052, 0.004), (0.056, 0.012), (0.078, 0.05), (0.087, 0.10), (0.088, 0.150), (0.083, 0.152), (0.080, 0.10), (0.070, 0.05), (0.001, 0.03)], (0.10, 0.06, T0), cup); cyl(0.0815, 0.004, (0.10, 0.06, T0 + 0.118), mat=tea_, n=48)
    lathe([(0.001, 0.0), (0.085, 0.0), (0.15, 0.05), (0.172, 0.12), (0.15, 0.19), (0.09, 0.232), (0.07, 0.236), (0.001, 0.25)], (-0.46, 0.20, T0), cup); ball(0.026, (-0.46, 0.20, T0 + 0.27), dark)
    beam((-0.33, 0.20, T0 + 0.10), (-0.19, 0.20, T0 + 0.20), 0.045, 0.045, cup, 0.02)
    for k in range(9):
        t = math.pi * k / 8; u = math.pi * (k + 1) / 8
        if k < 8: rod((-0.46 + 0.15 * math.cos(t), 0.20, T0 + 0.21 + 0.16 * math.sin(t)), (-0.46 + 0.15 * math.cos(u), 0.20, T0 + 0.21 + 0.16 * math.sin(u)), 0.011, dark)
    rod((0.62, 0.30, 2.42), (0.62, 0.30, 2.10), 0.004, dark); ball(0.085, (0.62, 0.30, 2.04), surf("tbell", "#cfe9f2", 0.05, coat=1.0, dirt=0)); rod((0.62, 0.30, 2.04), (0.62, 0.30, 1.82), 0.003, dark); box((0.075, 0.006, 0.20), (0.62, 0.30, 1.72), (0, 0, 12), paper, bevel=0)
    # outside: rice field, the line on its bank, trees and hills
    gm = SV.ground_mat(); xx, yy = np.meshgrid(np.linspace(-40, 40, 160), np.linspace(1.0, 90, 160)); Z = -0.45 + 0.05 * land.fbm(xx, yy, 0.3, 500, 3) + 1.35 * land.ss(11.2, 12.8, yy) * (1 - land.ss(16.8, 18.4, yy)) + 0.13 * np.clip(yy - 19, 0, 60) * (0.6 + 0.8 * land.fbm(xx, yy, 0.03, 501, 2)); o0 = np.zeros_like(Z)
    land.grid("tg", np.stack([xx, yy, Z], -1), gm, attrs=dict(wet=o0, paddy=(yy < 10.5) * 1.0, wood=o0)); box((90, 3.2, 0.1), (0, 14.8, 0.90), mat=m["gravel"], bevel=0)
    for y in (14.1, 15.5):
        box((90, 0.075, 0.14), (0, y, 1.06), mat=m["rail"], bevel=0)
    g = np.random.default_rng(8); LA = FL.leaf_mat("lfA", "#1c4a1a", "#4a9029", "#bfe04a"); LC = FL.leaf_mat("lfC", "#2a5a16", "#74a92c", "#e0ec62", trans=0.42); LB = FL.leaf_mat("lfB", "#0f3a22", "#2a6b38", "#7fb24c", trans=0.22); GR = FL.leaf_mat("lfG", "#2c5f1c", "#68a82e", "#cfe862", trans=0.4); br = FL.bark()
    TR = [FL.broadleaf("b%d" % i, 3 + i, (LA, LC)[i % 2], br, h=h, w=w) for i, (h, w) in enumerate(((8, 3.7), (9.5, 4.0)))]; CE = [FL.cedar("c0", 40, LB, br, h=14, w=2.4)]; GS = [FL.blades("gs%d" % i, 90 + i, GR) for i in range(3)]
    n = 420; x = g.uniform(-38, 38, n); y = 21 + 60 * g.random(n) ** 0.8; z = np.array([-0.45 + 0.13 * max(0, b - 19) * 1.0 for b in y]); k = g.integers(3, size=n)
    for i, me in enumerate((TR[0], TR[1], CE[0])):
        FL.scatter("tt%d" % i, me, np.stack([x, y, z - 0.4], 1)[k == i], g.uniform(0.6, 1.0, (k == i).sum()), g.uniform(0, 6.28, (k == i).sum()))
    n = 5000; x = g.uniform(-9, 9, n); y = 1.3 + 9.2 * g.random(n); x = np.round(x / 0.32) * 0.32 + g.normal(0, 0.03, n)
    for i in range(3):
        q = np.arange(n) % 3 == i; FL.scatter("tr%d" % i, GS[i], np.stack([x, y, np.full(n, -0.42)], 1)[q], g.uniform(0.8, 1.2, q.sum()), g.uniform(0, 6.28, q.sum()))
    SV.world_tex(SV.sky(), 1.0); sun(Vector((0.62, 0.42, -0.62)).normalized(), 5.0, "#ffe9bd", 0.9); area((0.6, -2.4, 2.6), (0, 0.3, 1.1), 1.4, 34, "#ffe8c6")
    return (lambda v: None), dict(bounces=6, diffuse=3, glossy=3, thr=0.045, spp=20)


def build(s, quick=False):
    k = (s.set, s.var if s.set == "shop" else None) if s.set != "valley" else ("valley", s.id)
    if LAST[0] is not None and (LAST[0] == k or (s.set == "shop" and LAST[0][0] == "shop") or (s.set in ("cabin", "tea") and LAST[0][0] == s.set)):
        LAST[1](s.var); return LAST[2]
    if s.set == "cut" and LAST[0] is not None and LAST[0][0] == "cut":
        return LAST[2]
    reset()
    if s.set == "shop":
        import shop; pick, q = shop.build(); pick(s.var)
    elif s.set == "cabin":
        import cabin; pick, q = cabin.build()
    elif s.set == "cut":
        import cutaway; pick, q = cutaway.build()
    elif s.set == "tea":
        pick, q = tea()
    else:
        import set_valley as SV
        def more(m):
            if s.o.get("extra") == "board":
                SV.board(m, -6.35, -17.2, 12, 320, z=0.0, s=0.94)
            if s.id in ("38", "41", "43", "44", "45"):
                SV.warning(m, -3.55, -3.1, -14, s=1.0)
            if s.id == "42":                                       # squeezed air deep in the tunnel throws its light on the walls
                area((0, 34, 2.6), (0, 0, 2.6), 5.0, 5200, "#ff8a2a"); area((0, 17, 3.0), (0, 0, 2.6), 3.0, 700, "#ff7a1c")
            st = STILL.get(s.id)
            if st:
                if st[0] == "round":
                    import round3d; round3d.build(tip=st[1], heading=st[2], cars=3)
                else:
                    import train3d; train3d.build(tip=st[1], heading=st[2], cars=3)
        SV.build(near=s.near, train=False, quick=quick, clear=s.o.get("clear", ()), wires=s.id not in ("43", "44", "46"), stat=s.o.get("stat", False), turned=s.o.get("turned", False), extra=more)
        pick, q = (lambda v: None), dict(bounces=5, diffuse=2, glossy=3, thr=0.055, spp=18)
    LAST[:] = [k, pick, q]; return q


def render(s, u, W, H, spp, path, quick=False, thr=None):
    q = build(s, quick); c = s.key_cam(u, W, H)
    cycles(c.W, c.H, spp or q["spp"], bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"], trans=2); bpy.context.scene.cycles.adaptive_threshold = thr or q["thr"]
    o = set_cam(c.key()); o.data.clip_end = 30000; o.data.clip_start = 0.05; plate(path + ".part"); os.replace(path + ".part", path); return c
