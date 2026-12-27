"""Set: the bird's pond. Water surface z = 0, the bird goes in at (0, 0)."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy, cv2
import numpy as np
from kit3d import *
import flora as FL
import land
import set_valley as SV

SUN = Vector((0.74, 0.36, -0.56)).normalized()
R = 3.1


def shore(a):
    return R * (1 + 0.10 * math.sin(2 * a + 0.6) + 0.07 * math.sin(3 * a + 2.0) + 0.04 * math.sin(5 * a))


def rock(seed, r, mat):
    g = np.random.default_rng(seed); n, k = 26, 18; P = np.zeros((k, n, 3)); q = g.uniform(0, 50, 3); sx, sy, sz = g.uniform(0.85, 1.25), g.uniform(0.75, 1.1), g.uniform(0.55, 0.85)
    for i in range(k):
        t = math.pi * i / (k - 1)
        for j in range(n):
            f = 2 * math.pi * j / n; d = np.array([math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), math.cos(t)]); d = np.sign(d) * np.abs(d) ** 0.86
            h = 1 + 0.30 * float(land.fbm(np.array([d[0] * 1.5 + q[0] + d[2]]), np.array([d[1] * 1.5 + q[1] - d[2]]), 0.8, 300 + seed, 3)[0]); P[i, j] = d * r * h * (sx, sy, sz)
    return land.grid("rock", P, mat, closed=True)


def build():
    m = SV.mats(); g = np.random.default_rng(6); r = random.Random(3)
    LA = FL.leaf_mat("lfA", "#1c4a1a", "#4a9029", "#bfe04a"); LC = FL.leaf_mat("lfC", "#2a5a16", "#74a92c", "#e0ec62", trans=0.42); LM = FL.leaf_mat("lfBm", "#3a6a1c", "#86b83a", "#d8ee7a", trans=0.45); GR = FL.leaf_mat("lfG", "#2c5f1c", "#68a82e", "#cfe862", trans=0.4)
    HB = FL.leaf_mat("flH", "#3f4fd0", "#7a8df4", "#d9dcff", trans=0.2, vary=0.16); HP = FL.leaf_mat("flP", "#c0408a", "#f08abf", "#ffe0f0", trans=0.2, vary=0.14); ST = surf("bstem", "#8fae45", 0.35, dirt=0.15, var=0.15); br = FL.bark()
    # ground ring and water
    na = 120; A = np.linspace(0, 2 * math.pi, na, endpoint=False); K = [(0.93, -0.35), (0.985, -0.06), (1.02, 0.10), (1.10, 0.17), (1.35, 0.20), (2.0, 0.34), (3.4, 0.7), (6.5, 1.5), (13, 2.2)]
    P = np.zeros((len(K), na, 3))
    for i, (k, z) in enumerate(K):
        for j, a in enumerate(A):
            s = shore(a) * k; P[i, j] = (s * math.cos(a), s * math.sin(a), z * (0.35 if math.sin(a) < -0.2 and k > 1.05 else 1))
    land.grid("bank", P, SV.ground_mat(), closed=True, attrs=dict(wet=np.zeros((len(K), na)), paddy=np.zeros((len(K), na)), wood=np.zeros((len(K), na))))
    w = surf("water", "#0f4a44", 0.015, coat=1.0, spec=1.0, dirt=0.0, var=0.10, scale=0.4)
    mesh("water", [(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [(0, 1, 2, 3)], w)
    # stones round the edge
    for i in range(34):
        a = 2 * math.pi * i / 34 + r.uniform(-0.06, 0.06); s = r.uniform(0.20, 0.42) * (0.62 if math.sin(a) < -0.5 else 1.0); q = shore(a) * 1.02; o = rock(i, s, r.choice(m["stone"])); o.location = (q * math.cos(a), q * math.sin(a), 0.02 + s * 0.10); o.rotation_euler = (0, 0, r.uniform(0, 6))
    for i, (x, y, s) in enumerate(((2.35, 2.5, 0.95), (3.2, 1.7, 0.7), (-3.0, 2.3, 0.8), (1.18, 1.35, 0.42), (-1.55, 0.95, 0.36))):
        o = rock(60 + i, s, m["stone"][i % 4]); o.location = (x, y, 0.05); o.rotation_euler = (0, 0, i)
    # lily pads and pink flowers
    PD = surf("pad", "#3f8a34", 0.35, coat=0.3, dirt=0.15, var=0.14, scale=1.2); PT = surf("petal", "#ff9fc8", 0.55, dirt=0, var=0.05); PT2 = surf("petal2", "#ffe3f0", 0.55, dirt=0, var=0.03); YK = surf("yk", "#ffc21a", 0.6, dirt=0, var=0)
    for i, (x, y, s) in enumerate(((-1.35, -0.75, 0.40), (-0.95, -1.15, 0.30), (-1.80, -0.25, 0.30), (1.45, -0.35, 0.36), (1.80, 0.35, 0.28), (1.05, -0.95, 0.24), (-0.9, 1.4, 0.34), (0.4, 1.9, 0.30), (-1.7, 1.45, 0.25), (1.75, 1.2, 0.26))):
        a0 = r.uniform(0, 6); n = 36; V = [(0, 0, 0.018)] + [(s * math.cos(a0 + 0.22 + (2 * math.pi - 0.44) * k / n), s * math.sin(a0 + 0.22 + (2 * math.pi - 0.44) * k / n), 0.018 + 0.012 * math.sin(k)) for k in range(n + 1)]
        mesh("pad", V, [(0, k, k + 1) for k in range(1, n + 1)], PD, smooth=60, loc=(x, y, 0))
        if i in (0, 3, 7):
            for q, (nn, rr, tl, mt) in enumerate(((8, 0.17, 24, PT), (7, 0.13, 48, PT), (5, 0.09, 68, PT2))):
                for k in range(nn):
                    a = 2 * math.pi * k / nn + q * 0.3; c, z = rr * math.cos(math.radians(tl)), rr * math.sin(math.radians(tl)); o = ball(1.0, (x + c * math.cos(a), y + c * math.sin(a), 0.05 + z), mt, seg=16); o.scale = (0.13, 0.060, 0.022); o.rotation_euler = (0, -math.radians(tl), a)
            ball(0.045, (x, y, 0.12), YK, seg=16)
    # reeds, grass, hydrangeas, bamboo wall behind
    GS = [FL.blades("gs%d" % i, 90 + i, GR) for i in range(3)]; RD = FL.blades("reed", 5, GR, n=26, h=1.5, r=0.16, w=0.030, lean=0.30); FN = [FL.fern("fn%d" % i, 97 + i, GR) for i in range(2)]
    HY = [FL.bush("hy%d" % i, 80 + i, LA, flower=(HB, HP, HB)[i], nf=30, size=0.095) for i in range(3)]; BU = [FL.bush("bu%d" % i, 70 + i, (LA, LC)[i % 2]) for i in range(2)]; BM = [FL.bamboo("bm%d" % i, 60 + i, LM, ST) for i in range(3)]
    def ring_(n, k0, k1, back=False):
        a = g.uniform(0, 6.28, n) if not back else g.uniform(0.15, math.pi - 0.15, n); k = g.uniform(k0, k1, n); s = np.array([shore(q) for q in a]) * k; z = np.array([np.interp(kk, [c[0] for c in K], [c[1] for c in K]) * (0.35 if math.sin(q) < -0.2 and kk > 1.05 else 1) for kk, q in zip(k, a)]); return np.stack([s * np.cos(a), s * np.sin(a), z], 1)
    def put(nm, ms, P, lo, hi):
        k = g.integers(len(ms), size=len(P))
        for i, me in enumerate(ms):
            if (k == i).any():
                FL.scatter(nm + str(i), me, P[k == i], g.uniform(lo, hi, (k == i).sum()), g.uniform(0, 6.28, (k == i).sum()))
    P = ring_(9000, 1.05, 4.2); P = P[(P[:, 1] > -3.0)]; put("pg", GS, P, 0.35, 0.8); put("pf", FN, ring_(120, 1.12, 2.2, True), 0.6, 1.1)
    put("prd", [RD], np.array([(-2.35, 1.55, 0), (-2.0, 1.95, 0), (-2.7, 1.1, 0), (2.55, 0.65, 0), (2.7, 0.1, 0)], float), 0.8, 1.15)
    put("phy", HY, np.array([(-3.9, 2.6, .3), (-2.6, 3.7, .3), (-0.6, 4.3, .3), (3.9, 3.0, .3), (4.6, 1.4, .3), (-4.7, 0.9, .3), (1.6, 4.5, .3), (5.2, 4.2, .4), (-5.4, 3.6, .4)], float), 1.0, 1.5)
    x = g.uniform(-11, 11, 90); y = g.uniform(7.0, 14, 90); put("pbm", BM, np.stack([x, y, np.full(90, 0.8)], 1), 0.75, 1.1)
    x = g.uniform(-9, 9, 40); y = g.uniform(5.2, 7.5, 40); put("pbu", BU, np.stack([x, y, np.full(40, 0.6)], 1), 1.0, 1.8)
    TR = [FL.broadleaf("b%d" % i, 3 + i, LA if i else LC, br, h=h, w=w_) for i, (h, w_) in enumerate(((8.0, 3.7), (9.0, 4.0)))]
    x = g.uniform(-26, 26, 34); y = g.uniform(17, 34, 34); put("ptr", TR, np.stack([x, y, np.full(34, 0.5)], 1), 0.8, 1.2)
    SV.lantern(m).put((-1.55, 3.75, 0.30), (0, 0, 0), 0.95)
    # little red bridge
    for s in (-0.42, 0.42):
        X = np.linspace(-1.9, 1.9, 15); tube([(3.3 + 0 * q + q * 0.9, 3.9 + s + q * 0.25, 0.55 + 0.62 * (1 - (q / 1.9) ** 2)) for q in X], 0.07, m["red"]); tube([(3.3 + q * 0.9, 3.9 + s + q * 0.25, 1.15 + 0.62 * (1 - (q / 1.9) ** 2)) for q in X], 0.055, m["red"])
        for q in X[1::3]:
            z = 0.62 * (1 - (q / 1.9) ** 2); rod((3.3 + q * 0.9, 3.9 + s + q * 0.25, 0.5 + z), (3.3 + q * 0.9, 3.9 + s + q * 0.25, 1.24 + z), 0.055, m["red"])
    for q in np.linspace(-1.85, 1.85, 17):
        box((0.21, 0.95, 0.05), (3.3 + q * 0.9, 3.9 + q * 0.25, 0.58 + 0.62 * (1 - (q / 1.9) ** 2)), (0, math.degrees(math.atan(0.65 * q)) * 0.6, 15), m["wood2"], bevel=0.01)
    SV.world_tex(SV.sky(), 0.95); sun(SUN, 4.8, "#ffedc8", 0.9)
    return (lambda v: None), dict(bounces=5, diffuse=2, glossy=3, thr=0.05, spp=24)


CAMS = {"24": dict(loc=(0.1, -4.6, 1.05), target=(0.0, 0.8, 0.95), lens=31), "25": dict(loc=(0.15, -3.0, 0.95), target=(0.05, 0.35, 0.18), lens=34)}

if __name__ == "__main__":
    import time
    reset(); t = time.time(); build(); print("BUILD", round(time.time() - t, 1), flush=True)
    for id in sys.argv[3:]:
        cycles(int(sys.argv[1]), int(sys.argv[2]), 14, bounces=5, diffuse=2, glossy=3); bpy.context.scene.cycles.adaptive_threshold = 0.08; set_cam(CAMS[id]).data.clip_end = 3000; t = time.time(); plate("/home/claude/jet/train/pv/pond%s.exr" % id); print("RENDER", id, round(time.time() - t, 1), flush=True)
