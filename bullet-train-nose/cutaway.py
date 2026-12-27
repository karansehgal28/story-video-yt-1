"""Set: the mountain cut open along the tunnel. The cut face is y = 0 (lens on the -y side), the tunnel runs along x.
Entry at x = -34, exit at x = 34. Trains are separate pieces."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy, cv2
import numpy as np
from kit3d import *
import flora as FL
import land
import set_valley as SV

TEX = "/home/claude/jet/train/tex/"
SUN = Vector((0.52, 0.62, -0.59)).normalized()
R0, HA, X0, X1 = 3.35, 6.9, -34.0, 34.0


def top(x, y=0.0):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    e = np.clip((x - X0) / 15.0, 0, 1) ** 0.62 * np.clip((X1 - x) / 13.0, 0, 1) ** 0.62
    h = 9.0 * (np.clip((x - X0) / 0.6, 0, 1) * np.clip((X1 - x) / 0.6, 0, 1)) + (7.5 + 3.2 * land.fbm(x, 0 * x + 3, 0.045, 400, 3) + 2.5 * np.exp(-((x + 6) / 11) ** 2)) * e
    return h + 0.32 * np.clip(y, 0, 60) * e + 1.6 * land.fbm(x, y, 0.09, 410, 3) * np.clip(y / 6, 0, 1)


def strata(W=4096, H=2048, zlo=-16.0, zhi=24.0, xlo=-40.0, xhi=40.0):
    """Painted layers of earth with stones, and a dinosaur nobody mentions."""
    p = TEX + "strata.png"
    r = np.random.default_rng(3); X = np.linspace(xlo, xhi, W); Z = np.linspace(zhi, zlo, H)[:, None]; T = top(X)[None]
    n = lambda f, s: cv2.resize(r.random((int(f * H / W * 2) + 3, f + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - 0.5
    d = T - Z + 1.1 * land.fbm(X, 0 * X, 0.10, 420, 3)[None] * np.clip((T - Z) / 3, 0, 1) + 0.35 * n(60, 1)
    cols = [(0.0, "#4a2f1c"), (1.15, "#6b4426"), (1.2, "#a86a35"), (3.4, "#b87a40"), (3.45, "#d09a58"), (5.4, "#c98f4e"), (5.45, "#8f7a68"), (9.0, "#7d6c60"), (9.05, "#96664a"), (12.0, "#845840"), (12.05, "#6f6a70"), (18.0, "#5c5862"), (18.05, "#4b4854"), (40, "#3a3844")]
    im = np.stack([np.interp(d, [c[0] for c in cols], [int(c[1][i:i + 2], 16) for c in cols]) for i in (1, 3, 5)], -1).astype(np.float32)
    im *= (1 + 0.30 * n(420, 2) + 0.22 * n(1300, 3) + 0.16 * n(90, 4))[..., None]
    im = np.clip(im, 0, 255).astype(np.uint8).copy(); px = W / (xhi - xlo)
    to = lambda x, z: ((x - xlo) * px, (zhi - z) * H / (zhi - zlo))
    for k in range(900):
        x = r.uniform(xlo, xhi); t = float(top(np.array([x]))[0]); dd = r.uniform(1.4, 26); z = t - dd; s = r.uniform(0.08, 0.34) * (1.7 if 5.4 < dd < 9 else 1.0); u, v = to(x, z)
        a = np.sort(r.uniform(0, 6.28, 8)); P = np.stack([u + s * px * np.cos(a) * r.uniform(0.8, 1.2, 8), v + s * px * 0.72 * np.sin(a) * r.uniform(0.8, 1.2, 8)], 1); P = cv2.convexHull(P.astype(np.float32))[:, 0]
        g = r.uniform(0.75, 1.25); c = np.array([150, 138, 124]) * g; q = lambda P: [np.round(P * 16).astype(np.int32)]
        cv2.fillPoly(im, q(P + [3, 4]), (40, 30, 26), cv2.LINE_AA, 4); cv2.fillPoly(im, q(P), tuple(int(min(255, i)) for i in c * 0.78), cv2.LINE_AA, 4); m = P.mean(0); cv2.fillPoly(im, q(m + (P - m) * 0.72 - [s * px * 0.10, s * px * 0.12]), tuple(int(min(255, i)) for i in c * 1.12), cv2.LINE_AA, 4)
    cv2.imwrite(p, im[..., ::-1]); return p


def build():
    m = SV.mats(); p = strata(); g = np.random.default_rng(5)
    zlo, zhi, xlo, xhi = -16.0, 24.0, -40.0, 40.0
    face = picture("strata", p, rough=0.92)
    uvf = lambda P: np.stack([(P[..., 0] - xlo) / (xhi - xlo), (P[..., 2] - zlo) / (zhi - zlo)], -1)
    X = np.linspace(X0, X1, 260)
    def sheet(z0, z1, k=24):
        P = np.zeros((k, len(X), 3)); a = np.linspace(0, 1, k)[:, None]; P[..., 0] = X; P[..., 2] = z0 + (z1 - z0) * a
        P[..., 1] = 0.10 * land.fbm(P[..., 0], P[..., 2] * 1.3, 0.5, 430, 3) * np.sin(math.pi * np.clip(a, 0.02, 0.98)); return P
    T = top(X)
    for P in (sheet(np.full(len(X), HA + 0.45), T), sheet(np.full(len(X), zlo), np.full(len(X), -1.15))):
        land.grid("face", P, face, uv=uvf(P))
    # tunnel: stone ring at the cut edge, half lining behind it, track bed
    c = HA - R0; a = np.linspace(math.pi / 2, 0, 26)[::-1]
    prof = [(0.0, HA)] + [(R0 * math.sin(math.pi / 2 - t) if False else R0 * math.cos(t), c + R0 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 26)] + [(R0, 0.0), (R0, -0.62), (0.0, -0.62)]
    XX = np.linspace(X0, X1, 120); P = np.zeros((len(XX), len(prof), 3))
    for j, (y, z) in enumerate(prof):
        P[:, j, 0], P[:, j, 1], P[:, j, 2] = XX, y, z
    lin_ = surf("clin", "#5b5249", 0.85, dirt=0.5, var=0.2, scale=0.35, bump="plaster_n", bstr=0.6, bscale=1.0); land.grid("clining", P, lin_, flip=True)
    for z, h in ((HA + 0.22, 0.46), (-0.88, 0.52)):
        x = X0; r = random.Random(4)
        while x < X1:
            w = r.uniform(0.9, 1.35); box((min(w, X1 - x) - 0.03, 0.62, h), (x + w / 2, 0.02, z), mat=r.choice(m["stone"]), bevel=0.04); x += w
    lamp = glow("clamp", "#ffcf86", 9.0)
    for x in np.arange(X0 + 3, X1, 5.5):
        box((0.6, 0.10, 0.14), (x, R0 - 0.14, 4.3), mat=lamp, bevel=0.02)
    box((X1 - X0 + 30, 2.6, 0.5), (0, 0.0, -0.52), mat=m["gravel"], bevel=0)
    for y in (-0.72, 0.72):
        box((X1 - X0 + 60, 0.075, 0.13), (0, y, -0.065), mat=m["rail"], bevel=0.008)
    for x in np.arange(X0 - 14, X1 + 14, 0.62):
        box((0.26, 2.5, 0.20), (x, 0, -0.27), mat=m["slp"], bevel=0.02)
    # ends of the mountain, outside ground, grass on top
    LA = FL.leaf_mat("lfA", "#1c4a1a", "#4a9029", "#bfe04a"); LB = FL.leaf_mat("lfB", "#0f3a22", "#2a6b38", "#7fb24c", trans=0.22); LC = FL.leaf_mat("lfC", "#2a5a16", "#74a92c", "#e0ec62", trans=0.42); GR = FL.leaf_mat("lfG", "#2c5f1c", "#68a82e", "#cfe862", trans=0.4); br = FL.bark(); br2 = FL.bark("bark2", "#6a4a38")
    gm = SV.ground_mat(); xx, yy = np.meshgrid(np.linspace(X0, X1, 170), np.linspace(0, 46, 90)); Z = top(xx, yy); o0 = np.zeros_like(Z)
    land.grid("hilltop", np.stack([xx, yy, Z], -1), gm, attrs=dict(wet=o0, paddy=o0, wood=o0 + 0.3))
    for s, x in ((-1, X0), (1, X1)):
        # end wall with a round-topped opening seen from the side: only a rim of stones is needed
        for k in range(9):
            t = math.pi / 2 * (k + 0.5) / 9; box((0.7, 0.62, 0.62), (x, (R0 + 0.3) * math.cos(t), c + (R0 + 0.3) * math.sin(t)), (math.degrees(t) - 90 + 90, 0, 0), m["ring"], bevel=0.05)
        box((0.7, 0.7, 5.0), (x, R0 + 0.35, 1.8), mat=m["ring"], bevel=0.05); box((0.9, 9, 0.5), (x, 4.4, 9.2), mat=m["ring"], bevel=0.05); box((0.4, 6, 9.4), (x, 7.2, 4.4), mat=m["stone"][1], bevel=0.02); box((0.4, 7.2, 2.0), (x, 3.6, 8.1), mat=m["stone"][1], bevel=0.02)
    for a_, b_ in ((X0 - 60, X0), (X1, X1 + 60)):
        xx, yy = np.meshgrid(np.linspace(a_, b_, 60), np.linspace(0, 60, 40)); land.grid("outg", np.stack([xx, yy, -0.75 + 0.5 * land.fbm(xx, yy, 0.05, 440, 3) + 0.05 * yy], -1), gm, attrs=dict(wet=xx * 0, paddy=xx * 0, wood=xx * 0))
        P = sheet(np.full(len(X), zlo), np.full(len(X), -0.75)); P[..., 0] = a_ + (P[..., 0] - X0) / (X1 - X0) * (b_ - a_); land.grid("face2", P, face, uv=np.stack([(P[..., 0] % 40) / 80 + 0.2, (P[..., 2] - zlo) / (zhi - zlo)], -1))
    TR = [FL.broadleaf("b%d" % i, 3 + i, LA if i % 2 else LC, br, h=h, w=w) for i, (h, w) in enumerate(((8.0, 3.7), (9.5, 4.0), (7.0, 3.5)))]; CE = [FL.cedar("c%d" % i, 40 + i, LB, br2, h=h, w=w) for i, (h, w) in enumerate(((13, 2.3), (15, 2.5)))]
    BU = [FL.bush("bu%d" % i, 70 + i, (LA, LC)[i % 2]) for i in range(2)]; GS = [FL.blades("gs%d" % i, 90 + i, GR) for i in range(3)]
    def put(nm, ms, x, y, z, s):
        k = g.integers(len(ms), size=len(x))
        for i, me in enumerate(ms):
            if (k == i).any():
                FL.scatter(nm + str(i), me, np.stack([x, y, z], 1)[k == i], s[k == i], g.uniform(0, 6.28, (k == i).sum()))
    n = 420; x = g.uniform(X0 + 1, X1 - 1, n); y = 2.0 + 42 * g.random(n) ** 0.8; k = land.fbm(x, y, 0.03, 71, 2) > 0.0; z = top(x, y); s = g.uniform(0.55, 0.95, n); put("ct", TR, x[~k], y[~k], z[~k] - 0.3, s[~k]); put("cc", CE, x[k], y[k], z[k] - 0.3, s[k])
    n = 200; x = g.uniform(X0 + 0.5, X1 - 0.5, n); y = g.uniform(0.3, 3.0, n); put("cb", BU, x, y, top(x, y) - 0.1, g.uniform(0.6, 1.2, n)); n = 9000; x = g.uniform(X0, X1, n); y = 5 * g.random(n) ** 1.6; put("cg", GS, x, y, top(x, y), g.uniform(0.6, 1.2, n))
    n = 160; x = np.concatenate([g.uniform(X0 - 50, X0 - 1, n // 2), g.uniform(X1 + 1, X1 + 50, n // 2)]); y = g.uniform(6, 50, n); put("co", TR, x, y, -0.8 + 0.05 * y, g.uniform(0.6, 1.0, n)); n = 6000; x = np.concatenate([g.uniform(X0 - 14, X0, n // 2), g.uniform(X1, X1 + 14, n // 2)]); y = 1.6 + g.uniform(0, 8, n); put("cg2", GS, x, y, -0.75 + 0.05 * y, g.uniform(0.6, 1.1, n))
    SV.world_tex(SV.sky(), 0.95); sun(SUN, 4.4, "#ffedc8", 0.9)
    return (lambda v: None), dict(bounces=5, diffuse=2, glossy=3, thr=0.05, spp=24)


CAMS = {"27": dict(loc=(-16, -30, 6.5), target=(-15.5, 0, 5.4), lens=36), "28": dict(loc=(20, -26, 5.6), target=(24.5, 0, 5.0), lens=36), "a": dict(loc=(0, -88, 8), target=(0, 0, 4), lens=36)}

if __name__ == "__main__":
    import time
    reset(); t = time.time(); build()
    if len(sys.argv) > 4 and "27" in sys.argv:
        import round3d
        tr = round3d.build(tip=0, heading=1, cars=3); tr.rotation_euler = (0, 0, -math.pi / 2); tr.location = (-11.5, 0, 0)
    print("BUILD", round(time.time() - t, 1), flush=True)
    for id in sys.argv[3:]:
        cycles(int(sys.argv[1]), int(sys.argv[2]), 14, bounces=5, diffuse=2, glossy=3); bpy.context.scene.cycles.adaptive_threshold = 0.08; set_cam(CAMS[id]).data.clip_end = 3000; t = time.time(); plate("/home/claude/jet/train/pv/cut%s.exr" % id); print("RENDER", id, round(time.time() - t, 1), flush=True)
