"""Frame maker of the supercar film: moves the lens through the key plates, puts the moving cars and the flat 2D cast in, adds the whirling fan, air, effects and colour."""
import json, math, os, sys
sys.path[:0] = ["/home/claude/jet/" + p for p in ("car", "art", "comp", "shots")]
import cv2
import numba as nb
import numpy as np
import fast, look, rig
import stage as SG
from cam import Cam
from stage import Card, Stage
from warp import Keys
import plan, motion

W, H, FPS = 1080, 1920, 30
T4 = "/home/claude/jet/car/"
HR = 0.31
f32 = np.float32
from fandim import FY, FZ, FR, HOLE_R                                        # the fan in the car's own frame


def nrm(v):
    v = np.array(v, float); return v / np.linalg.norm(v)


def ss(t, a, b):
    if b <= a: return float(t >= a)
    u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def out(t, a, b, p=3): u = min(1.0, max(0.0, (t - a) / (b - a))); return 1 - (1 - u) ** p
def inn(t, a, b, p=2): return min(1.0, max(0.0, (t - a) / (b - a))) ** p
def back(t, a, b, s=1.7): u = min(1.0, max(0.0, (t - a) / (b - a))) - 1; return u * u * ((s + 1) * u + s) + 1
def pulse(t, a, w): return math.exp(-((t - a) / w) ** 2)


def lerp(a, b, k):
    if isinstance(a, (tuple, list, np.ndarray)): return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


OUTC = dict(base=(1.0, 0.985, 0.955), dark=0.98, sunc=(1.03, 1.0, 0.94), rim=0.80, rimc=(1.0, 0.94, 0.74), side=1)
INC = dict(base=(1.0, 0.985, 0.955), dark=0.97, sunc=(1.08, 1.0, 0.88), rim=0.55, rimc=(1.0, 0.88, 0.62), side=-1)
TSUN, CSUN = nrm((-.56, .40, -.72)), nrm((-.52, -.34, -.78))
LIGHT = dict(
    shop=dict(ev=0.52, sat=1.10, con=0.15, sun=None, dof=2.2, amb=0.62, refl=0.09, shc=(0.62, 0.50, 0.46), card=INC, fan=1.0),
    town=dict(ev=0.22, sat=1.16, con=0.18, sun=TSUN, dof=1.3, amb=0.27, refl=0.0, shc=(0.50, 0.55, 0.64), card=dict(OUTC, side=1), fan=1.15),
    cliff=dict(ev=0.20, sat=1.17, con=0.18, sun=CSUN, dof=1.2, amb=0.27, refl=0.0, shc=(0.50, 0.55, 0.64), card=OUTC, fan=1.15),
    cut=dict(ev=0.22, sat=1.12, con=0.16, sun=nrm((-.55, -.30, -.78)), dof=0.5, amb=0.3, refl=0.0, shc=(0.5, 0.55, 0.6), card=OUTC, fan=1.0),
    under=dict(ev=0.42, sat=1.12, con=0.18, sun=None, dof=1.0, amb=0.5, refl=0.0, card=INC, fan=1.0),
    room=dict(ev=0.34, sat=1.10, con=0.15, sun=None, dof=1.8, amb=0.55, refl=0.14, shc=(0.60, 0.48, 0.46), card=INC, fan=1.0),
)


# ------------------------------------------------------------------ air, once per plate
def haze(L, z, cam, s):
    """Blue distance and a warm bloom near the horizon."""
    if s.set not in ("town", "cliff", "cut", "room"): return L
    R = cam.rays(); rn = np.linalg.norm(R, axis=-1); d = np.minimum(z, 60000.0) * rn; sky = z > 5.9e4; D0 = dict(town=1150.0, cliff=1500.0, cut=1500.0, room=1200.0)[s.set]; q = np.where(sky, 0, np.minimum(.62, 1 - np.exp(-np.maximum(0, d - 45) / D0))); el = R[..., 2] / rn; col = np.array((.60, .76, .93), f32) * .74; warm = np.array((1.0, .93, .82), f32) * .80; k = np.clip(1 - np.abs(el) / .16, 0, 1)[..., None] * .45; L = L * (1 - q[..., None]) + (col * (1 - k) + warm * k) * q[..., None]
    w = np.where(sky, np.clip(1 - el / .30, 0, 1) ** 2 * .42, 0)[..., None]; return (L * (1 - w) + np.array((.98, .95, .90), f32) * .82 * w).astype(f32)


# the boss-shaped hole in the workshop's roof lets a slab of sun in
_hole = None


def hole3():
    """World points of the hole's outline, and where its light lands."""
    global _hole
    if _hole is None:
        P = np.load(T4 + "tex/hole.npy"); SUN4 = nrm((-.05, -.42, -.905)); k = P[:, 2] / -SUN4[2]; _hole = (P, P + SUN4[None] * k[:, None])
    return _hole


def shaft(f, amt=1.0, gate=1.0):
    """Light standing in the dusty air between the hole and the floor."""
    def fn(L, z):
        A, B = hole3(); h, w = z.shape; k = 4; acc = np.zeros((h // k, w // k), f32); n = 26
        for i in range(n):                                                 # slices of the slab, each one an outline
            u = (i + .5) / n; Q = A + (B - A) * u; x, y, d = f.cam.project(Q)
            if d.min() < .35: continue
            m = np.zeros_like(acc); cv2.fillPoly(m, [np.round(np.stack([x, y], 1) / k * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4); m *= cv2.resize((z > float(d.mean()) - .3).astype(f32), (w // k, h // k), interpolation=cv2.INTER_AREA); acc += m * (1 - .55 * u)
        acc = cv2.GaussianBlur(acc / n, (0, 0), 3.0 * f.k * 1.2); acc = cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR); return L + acc[..., None] * np.array((1.0, .84, .58), f32) * (.62 * amt * gate)
    f.lin.append(fn)


# ------------------------------------------------------------------ plates
_keys = {}
PV = os.environ.get("SMALL")


def keys(id):
    if id not in _keys:
        s = plan.S[id]; d = f"{T4}plates/{id}"; it = []; have = [i for i in range(len(s.keys)) if os.path.exists(f"{d}/{i:02d}.json")]
        if PV and len(have) < len(s.keys): d = f"{T4}plates_s/{id}"; have = [i for i in range(20) if os.path.exists(f"{d}/{i:02d}.json")]
        if have and (PV or len(have) == len(s.keys)):
            for i in have:
                j = json.load(open(f"{d}/{i:02d}.json")); c = Cam(**j["cam"]); b = f"{d}/{i:02d}.npz"
                if not os.path.exists(b): e = look.load(f"{d}/{i:02d}.exr"); C = haze(e["rgb"], e["z"], c, s); tmp = b + ".%d.tmp.npz" % os.getpid(); np.savez(tmp, C=np.minimum(C, 6e4).astype(np.float16), z=e["z"].astype(f32)); os.replace(tmp, b)
                q = np.load(b); it.append((j["u"], c, q["C"].astype(f32), q["z"]))
        else: raise FileNotFoundError("plates of " + id)
        while len(_keys) >= int(os.environ.get("KEEP", "2")): _keys.pop(next(iter(_keys)))
        _keys[id] = Keys(it)
    return _keys[id]


# ------------------------------------------------------------------ speed
@nb.njit(parallel=True, fastmath=True, cache=True)
def _vblur(C, VX, VY, n):
    h, w, c = C.shape; O = np.empty_like(C)
    for y in nb.prange(h):
        acc = np.zeros(4, np.float32)
        for x in range(w):
            vx, vy = VX[y, x], VY[y, x]; m = vx * vx + vy * vy
            if m < 0.6:
                for k in range(c): O[y, x, k] = C[y, x, k]
                continue
            q = min(n, int(math.sqrt(m) * 0.7) + 3)
            for k in range(c): acc[k] = 0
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
    """The near thing takes its outline along: else the sky between the leaves of a passing tree stays sharp and glitters."""
    k = z.shape[1] / 1080; vx, vy = velocity(cam, cv2.erode(z, np.ones((int(16 * k) | 1, int(130 * k) | 1), np.uint8)), v, dt, cap * k); return _vblur(np.ascontiguousarray(C, f32), vx, vy, n)


def homog(a, b, wa, ha):
    """Pixel of picture a (size wa x ha, camera a) -> pixel of picture b. Same standpoint, other direction."""
    B = np.array([[1 / a.fpx, 0, -a.cx / a.fpx], [0, -1 / a.fpx, a.cy / a.fpx], [0, 0, 1]]); R = np.array([[p @ q for q in (a.r, a.u, a.f)] for p in (b.r, b.u, b.f)]); A = np.array([[b.fpx, 0, b.cx], [0, -b.fpx, b.cy], [0, 0, 1]])
    S = np.array([[a.W / wa, 0, 0.5 * a.W / wa], [0, a.H / ha, 0.5 * a.H / ha], [0, 0, 1]]); E = np.array([[1, 0, -0.5], [0, 1, -0.5], [0, 0, 1]]); return E @ A @ R @ B @ S


# ------------------------------------------------------------------ the whirling blades
_pol, _pb = None, {}


def polar(deg):
    """Blade picture over angle and radius (rows = radius), smeared over deg degrees of turning."""
    global _pol
    if _pol is None:
        e = look.load(T4 + "tex/blades.exr"); C = np.concatenate([e["rgb"], e["a"][..., None]], -1).astype(f32); n = C.shape[0]; r = (np.arange(240) + .5)[:, None] / 240 * (n / 2 / 1.03); a = (np.arange(1440) + .5)[None] / 1440 * 2 * math.pi; _pol = cv2.remap(C, (n / 2 - .5 + r * np.cos(a)).astype(f32), (n / 2 - .5 - r * np.sin(a)).astype(f32), cv2.INTER_LINEAR)
    k = int(round(deg * 4)); k = min(1439, max(1, k))
    if k not in _pb:
        c = np.concatenate([_pol, _pol, _pol], 1); s = np.cumsum(c, 1, dtype=np.float64); q = np.arange(1440) + 1440; h = k // 2; _pb[k] = ((s[:, q + h] - s[:, q + h - k]) / k).astype(f32)
        if len(_pb) > 6: _pb.pop(next(iter(_pb)))
    return _pb[k]


class Fan:
    """Where a fan is: c middle, r and u the disc's two directions, n points back out of the car."""
    def __init__(self, c, r, u, n, s=1.0): self.c, self.r, self.u, self.n, self.s = (np.asarray(q, float) for q in (c, r, u, n, s))


def fan_of(x=0.0, y=0.0, a=0.0, sink=0.0, lift=0.0, pitch=0.0):
    """Fan of a car that stands at x, y with heading a; lift = degrees its tail is jacked up over the front wheels."""
    p = np.array([0, FY, FZ - sink]); r, u, n = np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0])
    if lift:
        t = math.radians(-lift); R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); y0, z0 = 1.38, .385; p = np.array([0, y0, z0]) + R @ (np.array([0, FY, FZ]) - [0, y0, z0]); r, u, n = R @ r, R @ u, R @ n
    if pitch: t = math.radians(pitch); R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); p, u, n = R @ p, R @ u, R @ n
    k, s = math.cos(a), math.sin(a); Z = np.array([[k, -s, 0], [s, k, 0], [0, 0, 1.0]]); return Fan(Z @ p + [x, y, 0], Z @ r, Z @ u, Z @ n)


def fan_draw(L, z, cam, fan, ang, blur, light=1.0, alpha=None, glow=0.0):
    """Puts the blades into a linear picture. ang and blur in degrees. alpha = the layer's own alpha when L is a see-through layer."""
    if (cam.loc - fan.c) @ fan.n < .05: return L, z, alpha
    t = np.linspace(0, 2 * math.pi, 40); Q = fan.c + FR * 1.02 * (np.cos(t)[:, None] * fan.r + np.sin(t)[:, None] * fan.u); h, w = z.shape; x, y, d = cam.project(Q)
    if d.min() < .08: return L, z, alpha
    sx, sy = w / cam.W, h / cam.H; x0, x1, y0, y1 = max(0, int(x.min() * sx) - 2), min(w, int(x.max() * sx) + 3), max(0, int(y.min() * sy) - 2), min(h, int(y.max() * sy) + 3)
    if x1 - x0 < 3 or y1 - y0 < 3: return L, z, alpha
    xs, ys = (np.arange(x0, x1) + .5) / sx, (np.arange(y0, y1) + .5) / sy; X, Y = np.meshgrid(xs, ys); R = cam.f[None, None] + ((X - cam.cx) / cam.fpx)[..., None] * cam.r - ((Y - cam.cy) / cam.fpx)[..., None] * cam.u; k = ((fan.c - cam.loc) @ fan.n) / (R @ fan.n); P = cam.loc + k[..., None] * R - fan.c; a, b = P @ fan.r, P @ fan.u; rad = np.hypot(a, b) / FR; th = (np.degrees(np.arctan2(b, a)) - ang) % 360
    T = polar(blur); T2 = np.concatenate([T, T[:, :2]], 1); q = cv2.remap(T2, (th * 4 - .5).astype(f32) % 1440, (rad * 240 - .5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); zz = z[y0:y1, x0:x1]; e = max(.004, 1.2 / (FR * cam.fpx * sx / float(d.mean())))
    m = np.clip((1 - rad) / e, 0, 1) * cv2.GaussianBlur(((k < zz + .03) & (k > 0)).astype(f32), (0, 0), .7); al = q[..., 3] * m; C = q[..., :3] * m[..., None] * light + np.array((1.0, .55, .2), f32) * (glow * m)[..., None]
    if alpha is None: L[y0:y1, x0:x1] = L[y0:y1, x0:x1] * (1 - al[..., None]) + C
    else: A = alpha[y0:y1, x0:x1]; L[y0:y1, x0:x1] = L[y0:y1, x0:x1] * (1 - al[..., None]) + C * np.maximum(A, 0)[..., None]
    return L, z, alpha


# ------------------------------------------------------------------ moving cars
LAY = T4 + "layers"
_lk = {}


def through_glass(z):
    """The depth of a window is a mix of the pane and what is behind it: keep what is behind, or people inside get speckled."""
    n = max(3, int(round(9 * z.shape[1] / 1200)) | 1); K = np.ones((n, n), np.uint8); return cv2.erode(cv2.dilate(z, K), K)


def patched(p, e):
    """The front fenders of the sunken car, rendered once more with the tyres tucked under them (cars4.py with PATCH=1), go over the first picture."""
    if os.path.exists(p + ".patch.json"):
        x0, y0, x1, y1 = json.load(open(p + ".patch.json")); q = look.load(p + ".patch.exr"); h, w = y1 - y0, x1 - x0; assert q["rgb"].shape[:2] == (h, w), (p, q["rgb"].shape, h, w)
        m = np.minimum(np.minimum(np.arange(h), np.arange(h)[::-1])[:, None], np.minimum(np.arange(w), np.arange(w)[::-1])[None]); m = np.clip((m + .5) / 8, 0, 1).astype(f32); b = np.s_[y0:y1, x0:x1]
        e["rgb"][b] = e["rgb"][b] * (1 - m[..., None]) + q["rgb"] * m[..., None]; e["a"][b] = e["a"][b] * (1 - m) + q["a"] * m; e["z"][b] = np.where(m > .5, q["z"], e["z"][b])
    return e


def unslit(e, cam, sink=0.0):
    """The red car's front wheel arch breaks through the top of its fender in a thin black slit: closed with the paint around it."""
    if cam.loc[1] < 1.5: return e   # seen from behind
    for s in (-1, 1):
        P = np.array([(s * x, y, z - sink) for x in (.56, .72) for y in (1.05, 1.70) for z in (.76, .86)]); x, y, d = cam.project(P)
        if d.min() < .1: continue
        h, w = e["a"].shape; x0, x1, y0, y1 = max(0, int(x.min()) - 6), min(w, int(x.max()) + 7), max(0, int(y.min()) - 6), min(h, int(y.max()) + 7)
        if x1 - x0 < 8 or y1 - y0 < 8: continue
        b = np.s_[y0:y1, x0:x1]; C = e["rgb"][b]; g = C.max(-1); red = (C[..., 0] > 3 * C[..., 2]) & (g > .05) & (e["a"][b] > .95)
        if red.mean() < .2: continue
        n, lab, st, _ = cv2.connectedComponentsWithStats(((g < .10 * np.median(g[red])) & (e["a"][b] > .95)).astype(np.uint8), connectivity=8); m = np.zeros(g.shape, np.uint8)
        for i in range(1, n):
            X, Y, W_, H_, A = st[i]
            if X > 0 and Y > 0 and (X + W_ < g.shape[1] or x1 == w) and (Y + H_ < g.shape[0] or y1 == h) and A < .06 * g.size: m[lab == i] = 1
        if not m.any(): continue
        r = max(3, w // 220); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        k = 1.0 - m.astype(np.float32); sg = 2.0 * r; W = cv2.GaussianBlur(k, (0, 0), sg) + 1e-4; soft = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .5 * r)[..., None]; soft = np.clip(soft * 1.6, 0, 1)
        fill = cv2.GaussianBlur(np.ascontiguousarray(C) * k[..., None], (0, 0), sg) / W[..., None]; soft[m > 0] = 1; e["rgb"][b] = C * (1 - soft) + fill * soft
        Z = np.ascontiguousarray(e["z"][b]); e["z"][b] = np.where(m > 0, cv2.GaussianBlur(Z * k, (0, 0), sg) / W, Z)
    return e


def layer(id, k):
    if (id, k) not in _lk:
        d = f"{LAY}/{id}_{k}"; it = []
        if PV and not os.path.exists(d + "/done"): d = f"{LAY}_s/{id}_{k}"
        if not PV and not os.path.exists(d + "/done"): raise FileNotFoundError(d)
        for n in sorted(x[:-5] for x in os.listdir(d) if x.endswith(".json") and ".patch" not in x) if os.path.isdir(d) else []:
            j = json.load(open(f"{d}/{n}.json")); e = patched(f"{d}/{n}", look.load(f"{d}/{n}.exr")); e = unslit(e, Cam(**j["cam"]), j.get("sink", 0.0)) if k == "r" else e; a = np.clip(e["a"], 0, 1); it.append((j["u"], Cam(**j["cam"]), np.concatenate([e["rgb"], a[..., None]], -1).astype(f32), np.where(a > .4, through_glass(np.where(a > .4, e["z"], 0).astype(f32)), 1e6).astype(f32)))
        while len(_lk) >= 2 * int(os.environ.get("KEEP", "2")): _lk.pop(next(iter(_lk)))
        _lk[id, k] = Keys(it, alpha=True, close=4) if it else None
    return _lk[id, k]


def car_pic(f, c):
    """(premultiplied colour + alpha, depth) of one moving car in this frame."""
    s = f.s; K = layer(s.id, c["k"])
    if K is None: return None
    q = K.k[0]["cam"]; u = f.uu(); ck = s.key_cam(u, int(round(q.W / plan.OV / 2)) * 2, int(round(q.H / plan.OV / 2)) * 2); l, g = motion.local(c, ck.loc), motion.local(c, ck.target); cl = Cam(l, g, ck.lens, q.W, q.H, 0.0); C, z = K.frame(min(1, max(0, u)), cl); C = np.ascontiguousarray(C); z = np.where(C[..., 3] > .4, z, 1e6).astype(f32); h, w = z.shape
    if c["k"] in ("w", "a") and f.fanang is not None:
        C2, _, _ = fan_draw(C[..., :3].copy(), z, cl, fan_of(0, 0, 0, c["sink"], pitch=c["pitch"]), f.fanang, f.fanblur, f.li["fan"], alpha=C[..., 3]); C = np.concatenate([C2, C[..., 3:]], -1)
    v = motion.vel(s.id, c["k"], f.t) - f.vcam()
    if np.linalg.norm(v) > .6:
        r = int(12 * w / 540) | 1; zs = cv2.erode(z, np.ones((r, r), np.uint8)); zs = np.where(z < 1e5, z, zs); zd = cv2.erode(cv2.resize(zs, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST), np.ones((13, 13), np.uint8)); zs = np.where(zs < 1e5, zs, cv2.resize(zd, (w, h), interpolation=cv2.INTER_NEAREST)); zs = np.where(zs < 1e5, zs, 1e6).astype(f32); vx, vy = velocity(ck, zs, v, f.trs, 300 * w / 1080); C = _vblur(np.ascontiguousarray(C, f32), vx, vy, 30)
    else: zs = z
    M = homog(f.cam, ck, f.W, f.H); C = cv2.warpPerspective(C, M, (f.W, f.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); z2 = cv2.warpPerspective(np.where(zs < 1e5, zs, 1e6).astype(f32), M, (f.W, f.H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderValue=1e6); return C, z2


def car_shade(P, c, sun):
    """Shadow of a car on the ground (sunlight, darkness underneath), 1 = full."""
    q = motion.local(c, P[::3, ::3]).astype(f32); X, Y, Z = q[..., 0], q[..., 1], q[..., 2]; k, s = math.cos(c["a"]), math.sin(c["a"]); sx, sy, sz = sun[0] * k + sun[1] * s, -sun[0] * s + sun[1] * k, sun[2]; o = np.zeros(X.shape, f32); r = c["k"] == "r"; sk = c["sink"]
    def box(x, y, hw, y0, y1, soft=.10): return np.clip((hw - np.abs(x)) / soft, 0, 1) * np.clip((y - y0) / soft, 0, 1) * np.clip((y1 - y) / soft, 0, 1)
    for h, hw, y0, y1 in ((.12, .98, -2.05, 2.05), (.40, 1.04, -2.18, 2.18), (.70, 1.02, -2.18, 1.95), (.90, .80, -2.05, 1.3)) + (((1.18, .30, -.35, .25), (1.62, 1.18, -2.45, -1.72)) if r else ((1.12, .62, -1.9, .85), (1.32, .52, -1.5, .30))):
        k_ = np.maximum(0, h - sk - Z) / -sz; o = np.maximum(o, box(X - sx * k_, Y - sy * k_, hw, y0, y1) * (Z < h - .08))
    u = box(X, Y, 1.06, -2.10, 2.12, .30) * (Z < .10); h, w = P.shape[:2]; o, u = cv2.GaussianBlur(o, (0, 0), 1.0), cv2.GaussianBlur(u, (0, 0), 1.6); return cv2.resize(o, (w, h), interpolation=cv2.INTER_LINEAR), cv2.resize(u, (w, h), interpolation=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ one frame
class F:
    def __init__(self, s, t, w=W, h=H, strict=False):
        self.s, self.t, self.W, self.H, self.k, self.strict = s, t, w, h, w / 1080.0, strict; self.n = int(round(t * FPS)); self.u = (t - s.t0) / (s.t1 - s.t0); self.d = s.t1 - s.t0; self.q = t - s.t0
        self.shake = 0.0; self.cards = []; self.under, self.lin, self.back, self.front, self.post = [], [], [], [], []; self.focus = None; self.evb = s.o.get("ev", 0.0); self.dofk = 1.0; self.li = dict(LIGHT[s.set]); self.trs = 1 / 60; self.mb = 0.0 if "mv" in s.o else 0.45; self.usez = None
        self.fans = []; self.fanang = None; self.fanblur = 60.0; self.bgk = 1.0; self.carfn = {}; self.nocar = False
        if "sun" in s.o: self.li["sun"] = nrm(s.o["sun"])

    def uu(self, dt=0.0): return (self.t + dt - self.s.t0) / (self.s.t1 - self.s.t0)

    def camera(self, dt=0.0): return self.s.camera(self.t + dt, self.W, self.H, shake=self.shake)

    @property
    def cam(self):
        if not hasattr(self, "_cam"): self._cam = self.camera()
        return self._cam

    def vcam(self):
        h = 1 / 120; u0, u1 = self.uu(-h), self.uu(h); u0, u1 = max(0, u0), min(1, u1); return (self.s.pose(u1)[0] - self.s.pose(u0)[0]) / max(1e-6, (u1 - u0) * self.d)

    def w(self, line, word):
        """Start of a spoken word, seconds."""
        return plan.WT[line][word][1]

    def car(self, k): return [c for c in motion.cars(self.s.id, self.t) if c["k"] == k][0]

    def incar(self, k, P, sink=True):
        """Point of a moving car's own frame -> world."""
        c = self.car(k); P = np.array(P, float); P[..., 2] -= c["sink"] if sink else 0; return motion.world(c, P)

    def local(self, foot, pos, P, hr=HR, flip=False, lift=0.0):
        c = self.cam; px, py, z = c.project(np.asarray(pos, float) + [0, 0, lift]); s = hr * c.fpx / float(z); qx, qy, _ = c.project(np.asarray(P, float)); x = (float(qx) - float(px)) / s; return (-x if flip else x), (float(qy) - float(py)) / s + (rig.FOOT[foot] if isinstance(foot, str) else foot)

    def at(self, foot, pos, xy, hr=HR, flip=False, lift=0.0):
        c = self.cam; px, py, z = c.project(np.asarray(pos, float) + [0, 0, lift]); s = hr * c.fpx / float(z); ft = rig.FOOT[foot] if isinstance(foot, str) else foot; x = float(px) + (-xy[0] if flip else xy[0]) * s; y = float(py) + (xy[1] - ft) * s; return c.loc + float(z) * (c.f + (x - c.cx) / c.fpx * c.r - (y - c.cy) / c.fpx * c.u)

    def card(self, name, pos, flip=False, size=HR, tilt=0.0, lift=0.0, blur=0.0, zf=0.25, kw=None, over=None, under=None, contact=True, noshadow=False, **pose):
        pose.setdefault("t", self.t); p = rig.pose(name, **pose); draw = rig.painter(name, p)

        def paint(a):
            if under: under(a, p)
            draw(a)
            if over: over(a, p)
        self.cards.append(dict(name=name, pos=np.asarray(pos, float), flip=flip, size=size, tilt=tilt, lift=lift, blur=blur, front=zf, kw=kw or {}, painter=paint, foot=rig.FOOT[name], contact=contact and lift < 0.02 and not noshadow, noshadow=noshadow)); return self.cards[-1]

    def draw(self, painter, foot, pos, **k):
        q = dict(name="x", pos=np.asarray(pos, float), flip=False, size=HR, tilt=0.0, lift=0.0, blur=0.0, front=0.25, kw={}, painter=painter, foot=foot, contact=False)
        if "zf" in k: q["front"] = k.pop("zf")
        q.update(k); self.cards.append(q); return q


def frame(f, act):
    s, t = f.s, f.t; act(f); cam, li = f.cam, f.li; h, w = f.H, f.W; f.cards = [c for c in f.cards if (c["pos"] - cam.loc) @ cam.f > .15]          # whoever drove past the lens would come back upside down
    L, z = keys(f.usez or s.id).frame(f.u, cam, ground=(7.0, lambda u: s.frame(u)[2], .02) if "mv" in s.o else None); L = np.ascontiguousarray(L, f32); z = np.ascontiguousarray(z, f32)
    for fn in f.under: L, z = fn(L, z)
    for fan, ang, blur, *lg in f.fans: L, z, _ = fan_draw(L, z, cam, fan, ang, blur, lg[0] if lg else li["fan"])
    if "mv" in s.o: L = speedblur(L, z, cam, -f.vcam() * f.bgk, f.trs, 300.0)
    P = fast.world_of(cam, z); f.masks = {}
    if not f.nocar:
        for c in sorted(motion.cars(s.id, t), key=lambda c: -float(np.hypot(c["x"] - cam.loc[0], c["y"] - cam.loc[1]))):
            q = car_pic(f, c)
            if q is None: continue
            C, tz = q
            if li["sun"] is not None and c["k"] != "a":
                o, u = car_shade(P, c, li["sun"]); lit = np.clip((cv2.GaussianBlur(L.max(-1), (0, 0), 2.0) - .05) / .16, 0, 1); L = L * (1 - o * lit * .66)[..., None] * (1 - .74 * u)[..., None]
            a = np.clip(C[..., 3], 0, 1) * np.clip((z - tz) / .10 + .6, 0, 1); L = L * (1 - a[..., None]) + C[..., :3] * np.where(C[..., 3] > 1e-3, a / np.maximum(C[..., 3], 1e-3), 0)[..., None]; z = np.where(a > .5, np.minimum(tz, z), z).astype(f32); P = fast.world_of(cam, z); f.masks[c["k"]] = a
    f.P, f.z = P, z; st = Stage(cam, L, z); st.P = P
    for c in f.cards:
        k = Card(cam, c["painter"], c["foot"], c["pos"], hr=c["size"], flip=c["flip"], tilt=c["tilt"], lift=c["lift"], blur=c["blur"]); k.front, k.kw, k.noshadow, k.contact = c["front"], c["kw"], c.get("noshadow", False), c["contact"]
        if c.get("plane"): n_, o_ = np.array(c["plane"][0], float), c["plane"][1]; zp = ((o_ - cam.loc @ n_) / (cam.rays() @ n_)).astype(f32); m = cv2.GaussianBlur((z > zp - .03).astype(f32), (0, 0), .6); k.a = k.a * m; k.rgb = k.rgb * m[..., None]            # a flat thing that stands askew: hidden exactly where the world is in front of its plane
        st.add(k)
    allc = st.cards; st.cards = [c for c in allc if not c.noshadow]
    if st.cards and li["sun"] is not None: lit = np.clip((cv2.GaussianBlur(L.max(-1), (0, 0), 2.0) - 0.05) / 0.16, 0, 1); st.shadows(li["sun"], lit, amb=li["amb"], col=li.get("shc", (0.62, 0.55, 0.62)))
    elif st.cards: st.shadows(np.array([0.10, 0.16, -1.0]), None, amb=li["amb"], col=li.get("shc", (0.62, 0.55, 0.62)))
    if li["refl"] > 0: st.reflect(li["refl"], 5.0 * f.k)
    st.cards = allc; L = st.L.astype(f32)
    for fn in f.lin: L = fn(L, z)
    foc = f.focus if f.focus is not None else (float(np.median([c.z for c in allc])) if allc else 8.0)
    if li["dof"] * f.dofk > 0: L = fast.dof(np.ascontiguousarray(L, f32), z, foc, li["dof"] * f.dofk * f.k, 9 * f.k)
    L = fast.bloom(np.ascontiguousarray(L, f32), 1.5, 0.09); D = fast.agx(L, li["ev"] + f.evb)
    g = (D @ np.array([0.30, 0.59, 0.11], f32))[..., None]; D = np.clip(g + (D - g) * li["sat"], 0, 1); D = np.clip(D + li["con"] * (D - 0.47) * 4 * D * (1 - D), 0, 1).astype(f32)
    for fn in f.back: D = fn(D, z)
    yy, xx = np.mgrid[0:h, 0:w].astype(f32)
    for c in allc:
        if getattr(c, "contact", False) and c.box is not None:
            x0, x1, y0, y1 = (int(np.clip(q, 0, m)) for q, m in ((c.px - 2.4 * c.s, w), (c.px + 2.4 * c.s, w), (c.py - 0.7 * c.s, h), (c.py + 0.7 * c.s, h)))
            if x1 > x0 and y1 > y0: X_, Y_ = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]; D[y0:y1, x0:x1] *= (1 - 0.46 * np.exp(-1.15 * (((X_ - c.px) / (0.86 * c.s)) ** 2 + ((Y_ - c.py - 0.02 * c.s) / (0.146 * c.s)) ** 2) ** 1.25))[..., None]
    D = SG.comp_cards(D, st, None, None, None, soft=.035, **li["card"]); zc = z.copy()
    for c in allc:
        if c.box is not None: x0, y0, x1, y1 = c.box; q = zc[y0:y1, x0:x1]; np.copyto(q, np.minimum(q, c.z), where=(c.a[y0:y1, x0:x1] > 0.5) & (q > c.z - c.front))
    f.zc = zc; f.allc = allc
    if s.set in ("shop", "room"): D = pollen(D, cam, zc, t, .55)
    elif s.set in ("town",): D = pollen(D, cam, zc, t, .5)
    for fn in f.front: D = fn(D, zc)
    if f.mb > 0: a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); D = fast.motion_blur(np.ascontiguousarray(np.clip(D, 0, 1), f32), np.ascontiguousarray(zc, f32), a, b, f.mb)
    for fn in f.post: D = fn(D, zc)
    return np.clip(SG.vignette(D, 0.13), 0, 1)


_polr = None


def pollen(D, cam, z, t, amt=1.0):
    """Dust drifting in the light around the lens."""
    global _polr
    if _polr is None: r = np.random.default_rng(9); _polr = (r.uniform(-1, 1, (90, 3)), r.uniform(0.15, 0.5, (90, 3)), r.uniform(0, 6.28, (90, 3)), r.random(90))
    B, fr, ph, q = _polr; X = cam.loc + cam.f * 5.0 + B * np.array([3.4, 3.4, 2.6]) + 0.2 * np.sin(ph + fr * t * 3) + np.array([0.12, 0.08, -0.05]) * t; x, y, d = cam.project(X); h, w = z.shape; k = w / 1080.0; lay = np.zeros((h // 2, w // 2), f32)
    for i in range(len(x)):
        if d[i] > 1.2 and 0 < x[i] < w and 0 < y[i] < h * 0.92 and z[int(y[i]), int(x[i])] > d[i]: cv2.circle(lay, (int(x[i] * 4), int(y[i] * 4)), int((0.7 + 1.4 * q[i] ** 3) * k * 4), float(0.25 + 0.5 * q[i]), -1, cv2.LINE_AA, 3)
    lay = cv2.resize(lay, (w, h), interpolation=cv2.INTER_LINEAR) + 0.6 * cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.8 * k), (w, h), interpolation=cv2.INTER_LINEAR); return 1 - (1 - D) * (1 - np.clip(lay, 0, 1)[..., None] * np.array((0.60, 0.54, 0.34), f32) * amt)


def save(D, path, q=92): cv2.imwrite(path, (np.clip(D, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
