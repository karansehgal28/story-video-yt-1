"""Frame maker of the train film: moves the lens through the key plates, puts the moving trains and the flat 2D cast in, adds air, effects and colour."""
import json, math, os, sys
for p in ("shots", "comp", "art", "train"):
    sys.path.insert(0, "/home/claude/jet/" + p)
import cv2
import numba as nb
import numpy as np
import fast, look, rig
import stage as SG
from cam import Cam
from stage import Card, Stage
from warp import Keys
import plan, moves

W, H, FPS = 1080, 1920, 30
T3 = "/home/claude/jet/train/"
TB = np.load(T3 + "tables.npz")
HR = 0.31
f32 = np.float32


def G(x, y):
    """Ground height in the valley."""
    X, Y, Z = TB["X"], TB["Y"], TB["Z"]; i = min(max((x - X[0]) * 10, 0), len(X) - 2); j = min(max((y - Y[0]) * 10, 0), len(Y) - 2); a, b = int(i), int(j); u, v = i - a, j - b
    return float((Z[b, a] * (1 - u) + Z[b, a + 1] * u) * (1 - v) + (Z[b + 1, a] * (1 - u) + Z[b + 1, a + 1] * u) * v)


def sect(kind, s):
    """Half width, top and bottom of a train at distance s behind the tip."""
    q = TB[kind]; S = TB["s"]; return tuple(np.interp(s, S, q[k]) for k in range(3))


def nrm(v):
    v = np.array(v, float); return v / np.linalg.norm(v)


def ss(t, a, b):
    if b <= a: return float(t >= a)
    u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def out(t, a, b, p=3):
    u = min(1.0, max(0.0, (t - a) / (b - a))); return 1 - (1 - u) ** p


def inn(t, a, b, p=2):
    return min(1.0, max(0.0, (t - a) / (b - a))) ** p


def back(t, a, b, s=1.7):
    u = min(1.0, max(0.0, (t - a) / (b - a))) - 1; return u * u * ((s + 1) * u + s) + 1


def pulse(t, a, w):
    return math.exp(-((t - a) / w) ** 2)


def lerp(a, b, k):
    if isinstance(a, (tuple, list, np.ndarray)): return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


SHOPWIN = [(-19.4 + 3.4 * (k + 0.5), 1.22, 4.45, 6.55) for k in range(16)]
OUTC = dict(base=(1.0, 0.985, 0.955), dark=0.97, sunc=(1.03, 1.0, 0.94), rim=0.85, rimc=(1.0, 0.92, 0.68), side=-1)
SUNV = nrm((0.74, 0.36, -0.56))
LIGHT = dict(
    shop=dict(ev=0.50, sat=1.10, con=0.16, sun=nrm((-0.72, -0.28, -0.63)), X0=5.2, wins=SHOPWIN, dof=2.4, amb=0.34, refl=0.24, card=dict(base=(1.0, 0.985, 0.955), dark=0.93, sunc=(1.08, 1.0, 0.88), rim=0.6, rimc=(1.0, 0.86, 0.58), side=1)),
    valley=dict(ev=0.20, sat=1.20, con=0.20, sun=SUNV, dof=1.2, amb=0.27, refl=0.0, shc=(0.50, 0.58, 0.66), card=OUTC),
    sky=dict(ev=0.18, sat=1.20, con=0.20, sun=SUNV, dof=0.6, amb=0.27, refl=0.0, shc=(0.50, 0.58, 0.66), card=OUTC),
    tea=dict(ev=0.25, sat=1.16, con=0.18, sun=nrm((0.62, 0.42, -0.62)), dof=1.4, amb=0.35, refl=0.0, shc=(0.5, 0.55, 0.6), card=OUTC),
    cut=dict(ev=0.12, sat=1.14, con=0.18, sun=nrm((0.52, 0.62, -0.59)), dof=0.0, amb=0.35, refl=0.0, shc=(0.5, 0.55, 0.6), card=OUTC),
    cabin=dict(ev=0.02, sat=1.14, con=0.18, sun=None, dof=1.6, amb=0.5, refl=0.0, card=dict(base=(1.0, 0.985, 0.955), dark=0.98, rim=0.35, side=-1)),
    paper=dict(ev=0.0, sat=1.0, con=0.0, sun=None, dof=0.0, amb=0.5, refl=0.0, card=dict(base=(1.0, 0.985, 0.955), dark=0.98, rim=0.3, side=-1)),
)
WIDE = ("10", "46")


# ------------------------------------------------------------------ air, once per plate
def _noise(h, w, fx, fy, seed, oct=5):
    r = np.random.default_rng(seed); hh, ww = h // 4, w // 4; n = np.zeros((hh, ww), f32); a, t = 1.0, 0
    for o in range(oct):
        g = r.random((max(2, int(fy * 2 ** o)) + 3, max(2, int(fx * 2 ** o)) + 3)).astype(f32); n += a * cv2.resize(g, (ww, hh), interpolation=cv2.INTER_CUBIC); t += a; a *= 0.55
    n = cv2.resize(n / t, (w, h), interpolation=cv2.INTER_CUBIC); lo, hi = np.percentile(n[::8, ::8], (3, 97)); return np.clip((n - lo) / (hi - lo), 0, 1)


def air(L, z, cam, s):
    """Distance haze, mist and sun shafts of the valley."""
    h, w = z.shape; k = w / 1080.0; L = np.maximum(L, 0).astype(f32); zc = np.minimum(z, 60000.0); wide = s.id in WIDE; k3 = np.ones((3, 3), np.uint8); c3 = lambda q: np.array(q, f32)
    if wide:
        im = cv2.imread(T3 + "tex/sky_wide.hdr", cv2.IMREAD_UNCHANGED)[..., ::-1].astype(f32); hh, ww = im.shape[:2]; r = cam.rays(); r = r / np.linalg.norm(r, axis=-1, keepdims=True)
        q = cv2.remap(im, ((np.arctan2(r[..., 0], r[..., 1]) / (2 * math.pi) + 0.5) * ww - 0.5).astype(f32), ((0.5 - np.arcsin(r[..., 2]) / math.pi) * hh - 0.5).astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); g = q.mean(-1, keepdims=True); q = np.maximum(g + (q - g) * 1.45, 0) * 1.12
        L = np.where((z > 1e7)[..., None], q, L).astype(f32)
    P = SG.world(cam, zc); warm, cool = c3((1.00, 0.93, 0.80)), c3((0.60, 0.76, 0.94))
    zo = zc if wide else cv2.morphologyEx(zc, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); zh = np.where(cv2.dilate((zo > 5.9e4).astype(np.uint8), k3) > 0, cv2.erode(zo, k3), zo); sky = zh > 5.9e4
    T, A = np.ones((h, w, 1), f32), np.zeros((h, w, 3), f32)

    def veil(T, A, q, col): return T * (1 - q), A * (1 - q) + col * q
    R = cam.rays(); rn = np.linalg.norm(R, axis=-1); d = zh * rn; inside = cam.loc[1] > 0.5
    hole = np.clip((P[..., 1] - 0.95) / 1.2, 0, 1) * (np.abs(P[..., 0]) < 3.6) * (P[..., 2] < 7.1) * (zc < 200)
    cs = np.clip((R @ (-SUNV).astype(f32)) / rn, -1, 1); tint = cool + (warm - cool) * np.clip(0.35 + 0.75 * cs, 0, 1)[..., None]
    f1 = 1 - np.exp(-np.maximum(0, d - (60 if wide else 9)) / (2300.0 if wide else s.o.get("haze", 430.0))); f1 = (np.where(sky, 0, np.minimum(f1, np.where(d > 5000, 0.58, 0.80) if wide else 0.55)) * (1 - 0.94 * hole))[..., None]
    T, A = veil(T, A, f1, tint * (0.80 if wide else 0.60))
    if wide:
        el = np.degrees(np.arcsin(np.clip(R[..., 2] / rn, -1, 1)))
        for D_, e0, e1, wd_, a_, sd in ((9000, 3.1, 0.9, 2.3, 0.80, 1), (2050, 3.6, 0.8, 2.2, 0.85, 2), (1080, 2.0, 0.6, 1.9, 0.80, 3), (560, -0.6, 0.8, 1.7, 0.80, 4), (270, -2.9, 1.0, 1.25, 0.62, 5)):
            n = _noise(h, w, 3.0, 13, 40 + sd); lift = (_noise(h, w, 2.2, 2, 60 + sd, 3) - 0.5) * 2.6; b = np.exp(-(((el - e0 - lift) / np.where(el > e0 + lift, wd_ * 0.85, wd_ * 1.5)) ** 2)) * np.clip(0.16 + 1.25 * n, 0, 1) ** 1.3
            m = np.clip((d - D_) / (0.10 * D_), 0, 1); q = np.clip(a_ * b, 0, 0.92) * m; q = (q * (~sky if D_ < 5000 else np.where(el < e0 + 1.5, 1, 0)))[..., None]; T, A = veil(T, A, q, c3((1.0, 0.965, 0.91)) * 0.92)
    else:
        hz = np.exp(-np.maximum(0, P[..., 2] - 4) / 14.0) * np.clip((d - 26) / 60, 0, 1) * (0.25 + 0.9 * _noise(h, w, 3, 9, 12)); q = (np.where(sky, 0, hz) * 0.30 * (1 - hole))[..., None]; T, A = veil(T, A, q, c3((1.0, 0.96, 0.86)) * 0.80)
    rim = (cv2.dilate(zh, k3) > 1.12 * cv2.erode(zh, k3))[..., None]; T = np.where(rim, cv2.GaussianBlur(T, (0, 0), 0.8).reshape(h, w, 1), T); A = np.where(rim, cv2.GaussianBlur(A, (0, 0), 0.8), A)
    if inside: q = (P[..., 1] > 0.2)[..., None]; T = np.where(q, 1, T); A = np.where(q, 0, A)
    L = (L * T + A).astype(f32)
    if not wide and not s.o.get("stat") and s.id not in ("09", "35", "39", "41", "42"):
        ang = math.radians(38); hh, ww = h // 4, w // 4; ys, xs = np.mgrid[0:hh, 0:ww].astype(f32); t = (xs * math.sin(ang) - ys * math.cos(ang)) / ww + 3; r = np.random.default_rng(7); g = r.random(400).astype(f32); g = np.convolve(g, np.hanning(7) / np.hanning(7).sum(), "same"); g2 = np.convolve(r.random(400), np.hanning(25) / np.hanning(25).sum(), "same")
        q = np.interp(t.ravel() * 62, np.arange(400), g).reshape(hh, ww) * 0.6 + np.interp(t.ravel() * 22, np.arange(400), g2).reshape(hh, ww) * 0.9; q = cv2.GaussianBlur(np.clip((q - 0.76) / 0.34, 0, 1).astype(f32), (0, 0), 2.2 * k)
        fall = np.clip(1.15 - 1.25 * ys / hh - 0.45 * xs / ww, 0, 1); dep = cv2.resize(np.clip((np.minimum(d, 200) - 14) / 34, 0, 1).astype(f32), (ww, hh), interpolation=cv2.INTER_AREA); q = cv2.resize(q * fall * cv2.GaussianBlur(dep, (0, 0), 1.0), (w, h), interpolation=cv2.INTER_LINEAR)
        q = q * np.where(sky, 0.22, 1) * (1 - 0.9 * hole) * (0 if inside else 1); L += q[..., None] * (c3((1.0, 0.90, 0.46)) * 0.09 + L * 0.70)
    return L.astype(f32)


def beams(L, z, cam):
    """Sun through the workshop's right-hand windows (the helper only knows windows on the left, so work in a mirror)."""
    m = Cam([-cam.loc[0], cam.loc[1], cam.loc[2]], [-cam.target[0], cam.target[1], cam.target[2]], cam.lens, cam.W, cam.H); sun = nrm((0.72, -0.28, -0.63))
    q = look.shafts(m, np.ascontiguousarray(np.minimum(z, 60.0)[:, ::-1]), sun, -5.2, SHOPWIN[1:9] + [(-0.70, 0.55, 1.4, 3.5)], scale=0.125, n=48, maxd=26)[:, ::-1]
    return (L + q[..., None] * np.array([1.0, 0.80, 0.50], f32) * 0.022).astype(f32)


# ------------------------------------------------------------------ plates
NOWIRE = {"10"}                                                             # seen from so far that the overhead wires break up into dots: painted out


def unwire(C, z, cam):
    """Paints the overhead wires out of a picture (colour and depth from the nearest pixel beside them)."""
    m = np.zeros(z.shape, np.uint8); Y = [8, -19, -64, -100, -136, -172, -208]; L = [[(0, y, 5.15) for y in np.linspace(60, -330, 200)]]
    for a, b in zip(Y, Y[1:]):
        P = [(0, a + (b - a) * u, 5.95 - 0.55 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 13)]; L.append(P); L += [[q, (0, q[1], 5.15)] for q in P[1:-1:2]]
    for y in Y[1:]: L += [[(3.6, y, 6.27), (0.15, y, 5.95)], [(3.6, y, 5.18), (0.15, y, 5.95)], [(3.6, y, 5.12), (0.9, y, 5.32)], [(0.25, y, 5.95), (0.05, y, 5.18)]]
    for P in L:
        u, v, d = cam.project(np.array(P, float)); q = np.stack([u, v], 1)
        for i in range(len(q) - 1):
            if min(d[i], d[i + 1]) > 0.5 and np.abs(q[i:i + 2]).max() < 1e4: cv2.line(m, tuple(int(round(x * 8)) for x in q[i]), tuple(int(round(x * 8)) for x in q[i + 1]), 255, 4, cv2.LINE_8, 3)
    _, lab = cv2.distanceTransformWithLabels(m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(lab.max() + 1, np.int64); k = np.flatnonzero(m.ravel() == 0); at[lab.ravel()[k]] = k; src = at[lab.ravel()]
    return C.reshape(-1, 3)[src].reshape(C.shape), z.ravel()[src].reshape(z.shape)


_keys = {}


def keys(id):
    if id not in _keys:
        s = plan.S[id]; d = f"{T3}plates/{id}"; it = []
        full = os.path.isdir(d) and all(os.path.exists(f"{d}/{i:02d}.json") for i in range(len(s.keys)))
        if full and not os.environ.get("SMALL"):
            for i in range(len(s.keys)):
                j = json.load(open(f"{d}/{i:02d}.json")); c = Cam(**j["cam"]); b = f"{d}/{i:02d}.npz"
                if not os.path.exists(b):
                    e = look.load(f"{d}/{i:02d}.exr"); C = air(e["rgb"], e["z"], c, s) if s.set == "valley" else beams(e["rgb"], e["z"], c) if s.set == "shop" else e["rgb"]; Z = e["z"]; C, Z = unwire(C, Z, c) if id in NOWIRE else (C, Z); tmp = b + ".%d.tmp.npz" % os.getpid(); np.savez(tmp, C=np.minimum(C, 6e4).astype(np.float16), z=Z.astype(f32)); os.replace(tmp, b)
                q = np.load(b); it.append((j["u"], c, q["C"].astype(f32), q["z"]))
        else:
            q = [f"{T3}pv/p{id}.exr"]; e = look.load(q[0]); h, w = e["z"].shape; c = s.key_cam(0.5, int(round(w / plan.OV / 2)) * 2, int(round(h / plan.OV / 2)) * 2); C = air(e["rgb"], e["z"], c, s) if s.set == "valley" else beams(e["rgb"], e["z"], c) if s.set == "shop" else e["rgb"]; it.append((0.5, c, C, e["z"]))
        while len(_keys) >= int(os.environ.get("KEEP", "4")): _keys.pop(next(iter(_keys)))
        _keys[id] = Keys(it)
    return _keys[id]


# ------------------------------------------------------------------ speed
@nb.njit(parallel=True, fastmath=True, cache=True)
def _vblur(C, VX, VY, n):
    h, w, c = C.shape; O = np.empty_like(C)
    for y in nb.prange(h):
        for x in range(w):
            vx, vy = VX[y, x], VY[y, x]; m = vx * vx + vy * vy
            if m < 0.6:
                for k in range(c): O[y, x, k] = C[y, x, k]
                continue
            q = min(n, int(math.sqrt(m) * 0.7) + 3); acc = np.zeros(4, np.float32)
            for i in range(q):
                u = (i + 0.5) / q - 0.5; fx, fy = x + vx * u, y + vy * u; ix, iy = int(math.floor(fx)), int(math.floor(fy)); a, b = fx - ix, fy - iy
                x0, x1, y0, y1 = min(max(ix, 0), w - 1), min(max(ix + 1, 0), w - 1), min(max(iy, 0), h - 1), min(max(iy + 1, 0), h - 1)
                for k in range(c): acc[k] += (C[y0, x0, k] * (1 - a) + C[y0, x1, k] * a) * (1 - b) + (C[y1, x0, k] * (1 - a) + C[y1, x1, k] * a) * b
            for k in range(c): O[y, x, k] = acc[k] / q
    return O


def velocity(cam, z, v, dt, cap):
    """Pixels that a point at depth z travels in dt seconds, moving with v metres a second relative to the lens."""
    v = np.asarray(v, float) * dt; a, b, c = (f32(v @ q) for q in (cam.r, cam.u, cam.f)); h, w = z.shape; sx, sy = w / cam.W, h / cam.H
    x = ((np.arange(w, dtype=f32) + 0.5) / sx - f32(cam.cx))[None] / f32(cam.fpx); y = -((np.arange(h, dtype=f32) + 0.5) / sy - f32(cam.cy))[:, None] / f32(cam.fpx); zi = 1 / np.maximum(z, 0.3)
    vx = (a - x * c) * zi * f32(cam.fpx * sx); vy = -(b - y * c) * zi * f32(cam.fpx * sy); m = np.sqrt(vx * vx + vy * vy) + 1e-6; q = np.minimum(1, cap / m); return (vx * q).astype(f32), (vy * q).astype(f32)


def speedblur(C, z, cam, v, dt=0.02, cap=260.0, n=28):
    vx, vy = velocity(cam, z, v, dt, cap * z.shape[1] / 1080); return _vblur(np.ascontiguousarray(C, f32), vx, vy, n)


def homog(a, b, wa, ha):
    """Pixel of picture a (size wa x ha, camera a) -> pixel of picture b. Same standpoint, other direction."""
    B = np.array([[1 / a.fpx, 0, -a.cx / a.fpx], [0, -1 / a.fpx, a.cy / a.fpx], [0, 0, 1]]); R = np.array([[p @ q for q in (a.r, a.u, a.f)] for p in (b.r, b.u, b.f)]); A = np.array([[b.fpx, 0, b.cx], [0, -b.fpx, b.cy], [0, 0, 1]])
    S = np.array([[a.W / wa, 0, 0.5 * a.W / wa], [0, a.H / ha, 0.5 * a.H / ha], [0, 0, 1]]); E = np.array([[1, 0, -0.5], [0, 1, -0.5], [0, 0, 1]]); return E @ A @ R @ B @ S


LAY = os.environ.get("LAY", T3 + "layers")
_tk, _tp = {}, {}


def tip(id, t): return np.array(moves.T(id, t)[0][1], float)


def train_pic(id, n):
    """One rendered train picture: time, camera, premultiplied colour + alpha, depth, where the train stood."""
    if n not in _tk.get(id, {}):
        p = f"{LAY}/{id}/{n:04d}"; e = look.load(p + ".exr"); j = json.load(open(p + ".json")); a = np.clip(e["a"], 0, 1); q = _tk.pop(id, {}); _tk.clear(); _tk[id] = {k: q[k] for k in list(q)[-1:]}
        _tk[id][n] = (j["t"], Cam(**j["cam"]), np.concatenate([e["rgb"], a[..., None]], -1).astype(f32), np.where(a > 0.4, e["z"], 1e6).astype(f32), tip(id, j["t"]))
    return _tk[id][n]


def gangway(C, z):
    """Between two cars the moved pixels leave a slit nobody rendered: shut it with the dark of the gangway instead of showing the trees behind the train."""
    h, w = z.shape; k, n = int(0.045 * w) | 1, int(0.17 * w) | 1; m = np.pad((C[..., 3] > 0.5).astype(np.uint8), ((0, 0), (n, n)), mode="edge")
    b = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((k, k), np.uint8)); hole = ((cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((1, n), np.uint8)) > 0) & (m == 0))[:, n:-n]
    if hole.sum() < 12: return C, z
    e = cv2.dilate(hole.astype(np.uint8), np.ones((3, 5), np.uint8)); e = np.maximum(cv2.GaussianBlur(e.astype(f32), (0, 0), 0.8), e)[..., None]; q = np.concatenate([np.full((h, w, 3), 0.012, f32), np.ones((h, w, 1), f32)], -1)
    zn = cv2.erode(z, np.ones((5, n), np.uint8)); return (C * (1 - e) + q * e).astype(f32), np.where(hole & (zn < 1e5), zn + 0.5, z).astype(f32)


def train_now(f):
    """The train at this moment (colour + alpha, depth, camera): rendered pictures from just before and after, their pixels moved in 3D to where it is now."""
    id = f.s.id; d = f"{LAY}/{id}"
    if f.strict and not os.path.exists(d + "/done"): raise FileNotFoundError(d)
    have = sorted(int(x[:4]) for x in os.listdir(d) if x.endswith(".json")) if os.path.isdir(d) else []
    if not have: return None
    x = min(max(f.t * FPS, have[0]), have[-1]); a = max(n for n in have if n <= x + 0.02); b = min(n for n in have if n >= x - 0.02)
    if a >= b or a > x: _, c, C, z, _ = train_pic(id, a); return C, z, c
    if (id, a, b) not in _tp: A, B = train_pic(id, a), train_pic(id, b); _tp.clear(); _tp[id, a, b] = Keys([A, B], alpha=True, close=4)
    K = _tp[id, a, b]; q = K.k[0]["cam"]; u = (x / FPS - f.s.t0) / (f.s.t1 - f.s.t0); c = f.s.key_cam(u, int(round(q.W / plan.OV / 2)) * 2, int(round(q.H / plan.OV / 2)) * 2); assert (c.W, c.H) == (q.W, q.H)
    C, z = K.frame(x / FPS, c, off=tip(id, x / FPS)); C, z = gangway(C, np.where(C[..., 3] > 0.4, z, 1e6).astype(f32)); return C, z, c


def train_layer(f, v_rel=None):
    """(premultiplied colour + alpha, depth) of the moving train in this frame, or None."""
    id = f.s.id
    if id not in moves.M: return None
    q = train_now(f)
    if q is None: return None
    C, z, c = q; h, w = z.shape
    dt = 1 / 60.0; A, B = moves.T(id, f.t - dt), moves.T(id, f.t + dt); v = np.subtract(B[0][1], A[0][1]) / (2 * dt); c0, c1 = f.s.pose(f.uu(-dt))[0], f.s.pose(f.uu(dt))[0]; v = v - (c1 - c0) / (2 * dt); r = int(12 * w / 540) | 1
    zs = cv2.erode(z, np.ones((r, r), np.uint8)); zs = np.where(z < 1e5, z, zs); zd = cv2.erode(cv2.resize(zs, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST), np.ones((13, 13), np.uint8)); zs = np.where(zs < 1e5, zs, cv2.resize(zd, (w, h), interpolation=cv2.INTER_NEAREST)); zs = np.where(zs < 1e5, zs, 1e6)
    vx, vy = velocity(c, zs, v, f.trs, 300 * w / 1080); C = _vblur(C, vx, vy, 30); M = homog(f.cam, c, f.W, f.H)
    C = cv2.warpPerspective(C, M, (f.W, f.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); a2 = np.clip(C[..., 3], 0, 1); z2 = cv2.warpPerspective(np.where(zs < 1e5, zs, 1e6).astype(f32), M, (f.W, f.H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderValue=1e6); f.tz = np.where(a2 > 0.5, z2, 1e6).astype(f32); return C, z2


def train_shade(P, f):
    """Shade of the train on the ground and the darkness underneath it, 1 = untouched."""
    q = P[::3, ::3]; sun = f.li["sun"]; o = np.zeros(q.shape[:2], f32); u = np.zeros(q.shape[:2], f32); along = f.s.set in ("cut", "tea")
    for kind, tip, yaw, cars, dbl in moves.T(f.s.id, f.t):
        L = 27 + 25.55 * (cars - 1); L = moves.LONG if dbl and kind == "long" else L; sg = 1 if yaw in (0, -90) else -1; ax, cr = (0, 1) if along else (1, 0); S = sg * (tip[ax] - q[..., ax]); X = q[..., cr] - tip[cr]; Z = q[..., 2] - tip[2]
        for h in (0.5, 1.2, 2.0, 2.8, 3.5):
            k = np.maximum(0, h - Z) / -sun[2]; s = S + sg * sun[ax] * k; x = X - sun[cr] * k; w, tp, bt = sect(kind, np.clip(s, 0, 27)); on = (s > 0) & (s < L) & (h < tp) & (h > bt) & (Z < h - 0.05); o = np.maximum(o, np.where(on, np.clip((w - np.abs(x)) / 0.10, 0, 1), 0))
        w, tp, bt = sect(kind, np.clip(S, 0, 27)); u = np.maximum(u, np.clip((w - np.abs(X)) / 0.35, 0, 1) * (S > 0.4) * (S < L) * (Z < 0.3))
    if f.s.set == "cut": g = np.clip((q[..., 2] + 0.80) / 0.08, 0, 1); o, u = o * g, u * g        # not on the sliced ground below the track
    h, w = P.shape[:2]; o, u = cv2.GaussianBlur(o, (0, 0), 1.2), cv2.GaussianBlur(u, (0, 0), 2.0); return cv2.resize(o, (w, h), interpolation=cv2.INTER_LINEAR), cv2.resize(u, (w, h), interpolation=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ one frame
class F:
    def __init__(self, s, t, w=W, h=H, strict=False):
        self.s, self.t, self.W, self.H, self.k, self.strict = s, t, w, h, w / 1080.0, strict; self.n = int(round(t * FPS)); self.u = (t - s.t0) / (s.t1 - s.t0); self.d = s.t1 - s.t0; self.q = t - s.t0
        self.shake = 0.0; self.cards = []; self.sky, self.under, self.lin, self.back, self.front, self.post, self.fires = [], [], [], [], [], [], []; self.focus = None; self.evb = s.o.get("ev", 0.0); self.dofk = 1.0; self.li = dict(LIGHT[s.set]); self.trs = 0.012; self.mb = 0.45; self.wind = None; self.paper = None; self.tr = None; self.tz = None; self.usez = None; self.trk = 1.0

    def uu(self, dt=0.0): return (self.t + dt - self.s.t0) / (self.s.t1 - self.s.t0)

    def camera(self, dt=0.0): return self.s.camera(self.t + dt, self.W, self.H, shake=self.shake)

    @property
    def cam(self):
        if not hasattr(self, "_cam"): self._cam = self.camera()
        return self._cam

    def w(self, line, word):
        """Start of a spoken word, seconds."""
        return plan.WT[line][word][1]

    def local(self, foot, pos, P, hr=HR, flip=False, lift=0.0):
        c = self.cam; px, py, z = c.project(np.asarray(pos, float) + [0, 0, lift]); s = hr * c.fpx / float(z); qx, qy, _ = c.project(np.asarray(P, float)); x = (float(qx) - float(px)) / s; return (-x if flip else x), (float(qy) - float(py)) / s + (rig.FOOT[foot] if isinstance(foot, str) else foot)

    def at(self, foot, pos, xy, hr=HR, flip=False, lift=0.0):
        c = self.cam; px, py, z = c.project(np.asarray(pos, float) + [0, 0, lift]); s = hr * c.fpx / float(z); ft = rig.FOOT[foot] if isinstance(foot, str) else foot; x = float(px) + (-xy[0] if flip else xy[0]) * s; y = float(py) + (xy[1] - ft) * s; return c.loc + float(z) * (c.f + (x - c.cx) / c.fpx * c.r - (y - c.cy) / c.fpx * c.u)

    def card(self, name, pos, flip=False, size=HR, tilt=0.0, lift=0.0, blur=0.0, zf=0.25, kw=None, over=None, under=None, contact=True, **pose):
        pose.setdefault("t", self.t); p = rig.pose(name, **pose); draw = rig.painter(name, p)

        def paint(a):
            if under: under(a, p)
            draw(a)
            if over: over(a, p)
        self.cards.append(dict(name=name, pos=np.asarray(pos, float), flip=flip, size=size, tilt=tilt, lift=lift, blur=blur, front=zf, kw=kw or {}, painter=paint, foot=rig.FOOT[name], contact=contact and lift < 0.02)); return self.cards[-1]

    def draw(self, painter, foot, pos, **k):
        q = dict(name="x", pos=np.asarray(pos, float), flip=False, size=HR, tilt=0.0, lift=0.0, blur=0.0, front=0.25, kw={}, painter=painter, foot=foot, contact=False)
        if "zf" in k: q["front"] = k.pop("zf")
        q.update(k); self.cards.append(q); return q


def fire_at(p, fires):
    E = np.zeros(p.shape[:-1] + (3,), f32)
    for pts, col, I, r in fires:
        e = 0
        for b in pts: q = p - np.asarray(b, f32); e = e + 1.0 / ((q * q).sum(-1) + r * r)
        E += (e * (I / len(pts)))[..., None] * np.array(col, f32)
    return E


def frame(f, act):
    s, t = f.s, f.t; act(f); cam, li = f.cam, f.li; h, w = f.H, f.W
    if f.paper is not None:
        D = f.paper(f); z = np.full((h, w), 1e6, f32); L = None
    else:
        L, z = keys(f.usez or s.id).frame(f.u, cam); L = L.astype(f32)
    for fn in f.under: L, z = fn(L, z)
    allc = []; P = None
    if L is not None:
        if f.wind is not None: L = speedblur(L, z, cam, f.wind[0], f.wind[1], f.wind[2] if len(f.wind) > 2 else 260.0)
        P = fast.world_of(cam, z); T = train_layer(f) if f.trk > 0 else None
        if T is not None:
            if li["sun"] is not None:
                o, u = train_shade(P, f); lum = L.max(-1); lit = np.clip((cv2.GaussianBlur(lum, (0, 0), 2.0) - 0.05) / 0.16, 0, 1) if s.set != "cut" else 0.4; L = L * (1 - o * lit * 0.70)[..., None] * (1 - 0.72 * u)[..., None]
            C, tz = T; a = np.clip(C[..., 3], 0, 1) * np.clip((z - tz) / 0.25 + 0.6, 0, 1) * f.trk; f.tr = a; fog = 1 - np.exp(-np.maximum(0, np.minimum(tz, 900) - 12) / 900.0); fog = np.where(a > 0, fog, 0)[..., None] * (0 if s.set in ("cut", "tea") else 1); q = C[..., :3] / np.maximum(C[..., 3:], 1e-3); q = q * (1 - fog) + fog * np.array((0.55, 0.66, 0.76), f32)
            L = L * (1 - a[..., None]) + q * a[..., None]; z = np.where(a > 0.5, np.minimum(tz, z), z).astype(f32); P = fast.world_of(cam, z)
        f.P, f.z = P, z; st = Stage(cam, L, z); st.P = P
        for c in f.cards:
            k = Card(cam, c["painter"], c["foot"], c["pos"], hr=c["size"], flip=c["flip"], tilt=c["tilt"], lift=c["lift"], blur=c["blur"]); k.front, k.kw, k.noshadow, k.contact = c["front"], c["kw"], c.get("noshadow", False), c["contact"]; st.add(k)
        allc = st.cards; st.cards = [c for c in allc if not c.noshadow]
        if st.cards and li["sun"] is not None:
            if li.get("wins"): lit = cv2.resize(look.sunlit(P[::2, ::2], li["sun"], li["X0"], li["wins"], soft=0.10), (w, h), interpolation=cv2.INTER_LINEAR)
            else: lit = np.clip((cv2.GaussianBlur(L.max(-1), (0, 0), 2.0) - 0.05) / 0.16, 0, 1)
            st.shadows(li["sun"], lit, amb=li["amb"], col=li.get("shc", (0.62, 0.55, 0.62)))
        elif st.cards: st.shadows(np.array([0.05, 0.1, -1.0]), None, amb=0.9)
        if li["refl"] > 0: st.reflect(li["refl"], 5.0 * f.k)
        st.cards = allc; L = st.L.astype(f32)
        if f.fires:
            E = fire_at(P[::4, ::4].astype(f32), f.fires); L = L * (1 + cv2.resize(E, (w, h), interpolation=cv2.INTER_LINEAR))
            for c, k in zip(f.cards, allc):
                b = np.asarray(c["pos"], float) + [0, 0, 0.75]; m = np.mean([np.mean(np.asarray(q[0], float), 0) for q in f.fires], 0); x0, y0, _ = cam.project(b); x1, y1, _ = cam.project(m); d = np.array([float(x1 - x0), float(y1 - y0)]); k.fire = (fire_at(b[None].astype(f32), f.fires)[0], d / (np.linalg.norm(d) + 1e-6))
        for fn in f.lin: L = fn(L, z)
        foc = f.focus if f.focus is not None else (float(np.median([c.z for c in allc])) if allc else 12.0)
        if li["dof"] * f.dofk > 0: L = fast.dof(np.ascontiguousarray(L, f32), z, foc, li["dof"] * f.dofk * f.k, 9 * f.k)
        L = fast.bloom(np.ascontiguousarray(L, f32), 1.5, 0.09); D = fast.agx(L, li["ev"] + f.evb)
        g = (D @ np.array([0.30, 0.59, 0.11], f32))[..., None]; D = np.clip(g + (D - g) * li["sat"], 0, 1); D = np.clip(D + li["con"] * (D - 0.47) * 4 * D * (1 - D), 0, 1).astype(f32)
    else:
        f.P, f.z = None, z; st = Stage(cam, D, z)
        for c in f.cards:
            k = Card(cam, c["painter"], c["foot"], c["pos"], hr=c["size"], flip=c["flip"], tilt=c["tilt"], lift=c["lift"], blur=c["blur"]); k.front, k.kw = c["front"], c["kw"]; st.add(k)
        allc = st.cards
    for fn in f.back: D = fn(D, z)
    if L is not None and not li.get("wins"):
        yy, xx = np.mgrid[0:h, 0:w].astype(f32)
        for c in allc:
            if getattr(c, "contact", False) and c.box is not None:
                x0, x1, y0, y1 = (int(np.clip(q, 0, m)) for q, m in ((c.px - 2.4 * c.s, w), (c.px + 2.4 * c.s, w), (c.py - 0.7 * c.s, h), (c.py + 0.7 * c.s, h)))
                if x1 > x0 and y1 > y0: X_, Y_ = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]; D[y0:y1, x0:x1] *= (1 - 0.50 * np.exp(-1.15 * (((X_ - c.px) / (0.86 * c.s)) ** 2 + ((Y_ - c.py - 0.02 * c.s) / (0.146 * c.s)) ** 2) ** 1.25))[..., None]
    sun = li["sun"] if li.get("wins") else None; D = SG.comp_cards(D, st, sun, li.get("X0"), li.get("wins"), **li["card"]); zc = z.copy()
    for c in allc:
        if c.box is not None: x0, y0, x1, y1 = c.box; q = zc[y0:y1, x0:x1]; np.copyto(q, np.minimum(q, c.z), where=c.a[y0:y1, x0:x1] > 0.5)
    f.zc = zc; f.allc = allc
    if s.set == "shop": D = SG.motes(D, cam, zc, li["sun"], li["X0"], li["wins"], t=t, n=500, amt=0.5, box=((-4, 5), (-10, 6), (0.3, 6)))
    elif s.set == "valley" and s.id not in WIDE: D = pollen(D, cam, zc, t)
    for fn in f.front: D = fn(D, zc)
    if L is not None and f.mb > 0:
        a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); D = fast.motion_blur(np.ascontiguousarray(np.clip(D, 0, 1), f32), np.ascontiguousarray(zc, f32), a, b, f.mb)
    for fn in f.post: D = fn(D, zc)
    return np.clip(SG.vignette(D, 0.13), 0, 1)


_pol = None


def pollen(D, cam, z, t):
    """Seeds drifting in the sunlight around the lens."""
    global _pol
    if _pol is None: r = np.random.default_rng(9); _pol = (r.uniform(-1, 1, (90, 3)), r.uniform(0.15, 0.5, (90, 3)), r.uniform(0, 6.28, (90, 3)), r.random(90))
    B, fr, ph, q = _pol; X = cam.loc + cam.f * 6.5 + B * np.array([4.5, 4.5, 3.2]) + 0.25 * np.sin(ph + fr * t * 3) + np.array([0.15, 0.1, -0.05]) * t; x, y, d = cam.project(X); h, w = z.shape; k = w / 1080.0; lay = np.zeros((h // 2, w // 2), f32)
    for i in range(len(x)):
        if d[i] > 1.2 and 0 < x[i] < w and 0 < y[i] < h * 0.92 and z[int(y[i]), int(x[i])] > d[i]: cv2.circle(lay, (int(x[i] * 4), int(y[i] * 4)), int((0.7 + 1.4 * q[i] ** 3) * k * 4), float(0.25 + 0.5 * q[i]), -1, cv2.LINE_AA, 3)
    lay = cv2.resize(lay, (w, h), interpolation=cv2.INTER_LINEAR) + 0.6 * cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.8 * k), (w, h), interpolation=cv2.INTER_LINEAR); return 1 - (1 - D) * (1 - np.clip(lay, 0, 1)[..., None] * np.array((0.60, 0.54, 0.34), f32))


def save(D, path, q=92):
    cv2.imwrite(path, (np.clip(D, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
