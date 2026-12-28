"""Frame maker of the submarine film: moves the lens through the key plates, puts the moving machines and the flat 2D cast in, adds water, darkness, lamps, air, effects and colour.
Everything that has not changed since the supercar film comes from car/film4.py."""
import json, math, os, sys
sys.path.insert(0, "/home/claude/jet/sub")
import plan, motion5 as MO
sys.path[1:1] = ["/home/claude/jet/" + p for p in ("car", "art", "comp", "shots")]
import cv2
import numpy as np
import skia
import film4 as B
import fast, look, rig
import stage as SG
from cam import Cam
from stage import Card, Stage
from warp import Keys
from film4 import HR, INC, OUTC, W, H, FPS, back, f32, homog, inn, lerp, nrm, out, pollen, pulse, save, ss, through_glass, velocity, _vblur, shaft

T5 = "/home/claude/jet/sub/"
B.T4 = T5
PV = os.environ.get("SMALL")
SH, SB = nrm((.46, .52, -.72)), nrm((-.50, -.46, -.73))
NIGHT = dict(base=(.80, .88, 1.06), dark=0.94, sunc=(.9, 1.0, 1.2), rim=0.75, rimc=(0.55, 0.85, 1.0), side=1)
WET = dict(base=(.86, .95, 1.02), dark=0.95, sunc=(1.0, 1.02, 1.05), rim=0.50, rimc=(0.55, 0.85, 1.0), side=1)
LIGHT = dict(
    shop=dict(ev=0.50, sat=1.10, con=0.15, sun=None, dof=1.9, amb=0.60, refl=0.10, shc=(0.60, 0.48, 0.42), card=INC),
    harbor=dict(ev=0.16, sat=1.14, con=0.17, sun=SH, dof=1.2, amb=0.27, refl=0.0, shc=(0.50, 0.55, 0.64), card=OUTC),
    night=dict(ev=0.95, sat=1.10, con=0.14, sun=None, dof=1.0, amb=0.45, refl=0.0, shc=(0.42, 0.50, 0.68), card=NIGHT),
    sea=dict(ev=0.16, sat=1.14, con=0.17, sun=SH, dof=1.2, amb=0.27, refl=0.0, shc=(0.50, 0.55, 0.64), card=OUTC),
    deep=dict(ev=0.75, sat=1.10, con=0.14, sun=None, dof=0.7, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=WET),
    void=dict(ev=0.75, sat=1.10, con=0.14, sun=None, dof=0.0, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=WET),
    bath=dict(ev=0.20, sat=1.10, con=0.14, sun=None, dof=1.6, amb=0.5, refl=0.0, shc=(0.60, 0.60, 0.62), card=INC),
)


def haze(L, z, cam, s):
    """Blue distance over the fjord and a pale glow near the horizon."""
    if s.set not in ("harbor", "sea") or "night" in (s.var or ""): return L
    R = cam.rays(); rn = np.linalg.norm(R, axis=-1); d = np.minimum(z, 60000.0) * rn; sky = z > 2.8e4; q = np.where(sky, 0, np.minimum(.60, 1 - np.exp(-np.maximum(0, d - 60) / 1700.0))); el = R[..., 2] / rn; col = np.array((.62, .77, .94), f32) * .78; warm = np.array((1.0, .94, .86), f32) * .82; k = np.clip(1 - np.abs(el) / .16, 0, 1)[..., None] * .35; L = L * (1 - q[..., None]) + (col * (1 - k) + warm * k) * q[..., None]
    w = np.where(sky, np.clip(1 - el / .30, 0, 1) ** 2 * .34, 0)[..., None]; return (L * (1 - w) + np.array((.96, .95, .93), f32) * .84 * w).astype(f32)


# ------------------------------------------------------------------ plates
_keys = {}


class Empty:
    """Pictures without a plate: open water in every direction."""
    def frame(self, u, cam, **k): return np.zeros((cam.H, cam.W, 3), f32), np.full((cam.H, cam.W), 1e6, f32)


def keys(id):
    s = plan.S[id]
    if s.set == "void": return Empty()
    if id not in _keys:
        d = f"{T5}plates/{id}"; it = []; have = [i for i in range(len(s.keys)) if os.path.exists(f"{d}/{i:02d}.json")]
        if PV and len(have) < len(s.keys): d = f"{T5}plates_s/{id}"; have = [i for i in range(20) if os.path.exists(f"{d}/{i:02d}.json")]
        if not (have and (PV or len(have) == len(s.keys))): raise FileNotFoundError("plates of " + id)
        for i in have:
            j = json.load(open(f"{d}/{i:02d}.json")); c = Cam(**j["cam"]); b = f"{d}/{i:02d}.npz"
            if not os.path.exists(b): e = look.load(f"{d}/{i:02d}.exr"); C = haze(e["rgb"], e["z"], c, s); tmp = b + ".%d.tmp.npz" % os.getpid(); np.savez(tmp, C=np.minimum(C, 6e4).astype(np.float16), z=e["z"].astype(f32)); os.replace(tmp, b)
            q = np.load(b); it.append((j["u"], c, q["C"].astype(f32), q["z"]))
        while len(_keys) >= int(os.environ.get("KEEP", "2")): _keys.pop(next(iter(_keys)))
        _keys[id] = Keys(it)
    return _keys[id]


# ------------------------------------------------------------------ moving machines
_lk = {}


def layer(id, k):
    if (id, k) not in _lk:
        d = f"{T5}layers/{id}_{k}"; it = []
        if PV and not os.path.exists(d + "/done"): d = f"{T5}layers_s/{id}_{k}"
        if not PV and not os.path.exists(d + "/done"): raise FileNotFoundError(d)
        for n in sorted(x[:-5] for x in os.listdir(d) if x.endswith(".json")) if os.path.isdir(d) else []:
            j = json.load(open(f"{d}/{n}.json")); e = look.load(f"{d}/{n}.exr"); a = np.clip(e["a"], 0, 1); it.append((j["u"], Cam(**j["cam"]), np.concatenate([e["rgb"], a[..., None]], -1).astype(f32), np.where(a > .4, through_glass(np.where(a > .4, e["z"], 0).astype(f32)), 1e6).astype(f32)))
        while len(_lk) >= 3 * int(os.environ.get("KEEP", "2")): _lk.pop(next(iter(_lk)))
        _lk[id, k] = Keys(it, alpha=True, close=4) if it else None
    return _lk[id, k]


_face = None


def wheel_face(ang, blur):
    """Straight look at the outer side of a wheel, turned by ang degrees (as seen: against the clock), smeared over blur degrees."""
    global _face
    if _face is None:
        e = look.load(T5 + "tex/wheel.exr"); C = np.concatenate([e["rgb"], e["a"][..., None]], -1).astype(f32); n = C.shape[0]; r = (np.arange(240) + .5)[:, None] / 240 * (n / 2 / 1.06); a = (np.arange(1440) + .5)[None] / 1440 * 2 * math.pi; _face = cv2.remap(C, (n / 2 - .5 + r * np.cos(a)).astype(f32), (n / 2 - .5 - r * np.sin(a)).astype(f32), cv2.INTER_LINEAR)
    k = max(1, min(1439, int(round(blur * 4)))); c = np.concatenate([_face, _face, _face], 1)
    if k > 2: s = np.cumsum(c, 1, dtype=np.float64); q = np.arange(1440) + 1440; h = k // 2; return ((s[:, q + h] - s[:, q + h - k]) / k).astype(f32)
    return _face


def wheel_draw(L, z, cam, c, r, u, n, R, ang, blur, light, alpha=None):
    """Puts a turning wheel side (middle c, right r, up u, outward normal n, radius R) into a linear picture."""
    if (cam.loc - c) @ n < .02: return
    t = np.linspace(0, 2 * math.pi, 40); Q = c + R * 1.02 * (np.cos(t)[:, None] * r + np.sin(t)[:, None] * u); h, w = z.shape; x, y, d = cam.project(Q)
    if d.min() < .08: return
    sx, sy = w / cam.W, h / cam.H; x0, x1, y0, y1 = max(0, int(x.min() * sx) - 2), min(w, int(x.max() * sx) + 3), max(0, int(y.min() * sy) - 2), min(h, int(y.max() * sy) + 3)
    if x1 - x0 < 3 or y1 - y0 < 3: return
    X, Y = np.meshgrid((np.arange(x0, x1) + .5) / sx, (np.arange(y0, y1) + .5) / sy); D = cam.f[None, None] + ((X - cam.cx) / cam.fpx)[..., None] * cam.r - ((Y - cam.cy) / cam.fpx)[..., None] * cam.u; k = ((c - cam.loc) @ n) / (D @ n); P = cam.loc + k[..., None] * D - c; a, b = P @ r, P @ u; rad = np.hypot(a, b) / R; th = (np.degrees(np.arctan2(b, a)) - ang) % 360
    T = wheel_face(ang, blur); T2 = np.concatenate([T, T[:, :2]], 1); q = cv2.remap(T2, (th * 4 - .5).astype(f32) % 1440, (rad * 240 - .5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); zz = z[y0:y1, x0:x1]; e = max(.004, 1.2 / (R * cam.fpx * sx / float(d.mean())))
    m = np.clip((1 - rad) / e, 0, 1) * cv2.GaussianBlur(((k < zz + .10) & (k > 0)).astype(f32), (0, 0), .7); al = q[..., 3] * m; C = q[..., :3] * m[..., None] * light; L[y0:y1, x0:x1] = L[y0:y1, x0:x1] * (1 - al[..., None]) + C * (1 if alpha is None else np.maximum(alpha[y0:y1, x0:x1], 0)[..., None])


def thing_pic(f, c):
    """(premultiplied colour + alpha, depth) of one moving thing in this frame."""
    import craft_dim as CD
    s = f.s; K = layer(s.id, c["k"])
    if K is None: return None
    q = K.k[0]["cam"]; u = f.uu(); ck = s.key_cam(min(1, max(0, u)), int(round(q.W / plan.OV / 2)) * 2, int(round(q.H / plan.OV / 2)) * 2); ck = Cam(ck.loc, ck.target, ck.lens, q.W, q.H, 0.0); cl = MO.own_cam(c, ck); C, z = K.frame(min(1, max(0, u)), cl); C = np.ascontiguousarray(C); z = np.where(C[..., 3] > .4, z, 1e6).astype(f32); h, w = z.shape
    if c["k"] == "y" and f.wheel is not None:
        L = C[..., :3].copy()
        for y in CD.WY:
            for sd in (-1, 1): wheel_draw(L, z, cl, np.array([sd * (CD.WX + CD.WW / 2 + .004), y, CD.WR]), np.array([0, sd * 1.0, 0]), np.array([0, 0, 1.0]), np.array([sd * 1.0, 0, 0]), CD.WR * .985, -sd * f.wheel, f.wheelblur, f.wheelk, alpha=C[..., 3])
        C = np.concatenate([L, C[..., 3:]], -1)
    v = MO.vel(s.id, c["k"], f.t) - f.vcam()
    if np.linalg.norm(v) > .6 and f.blur > 0: zs = _far(z, w, h); vx, vy = velocity(ck, zs, v, f.trs * f.blur, 300 * w / 1080); C = _vblur(np.ascontiguousarray(C, f32), vx, vy, 30)
    else: zs = z
    M = homog(f.cam, ck, f.W, f.H); C = cv2.warpPerspective(C, M, (f.W, f.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); z2 = cv2.warpPerspective(np.where(zs < 1e5, zs, 1e6).astype(f32), M, (f.W, f.H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderValue=1e6); return C, z2


def _far(z, w, h):
    """Depth that reaches a little beyond the outline, so that the outline smears with the thing."""
    r = int(12 * w / 540) | 1; zs = cv2.erode(z, np.ones((r, r), np.uint8)); zs = np.where(z < 1e5, z, zs); zd = cv2.erode(cv2.resize(zs, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST), np.ones((13, 13), np.uint8)); zs = np.where(zs < 1e5, zs, cv2.resize(zd, (w, h), interpolation=cv2.INTER_NEAREST)); return np.where(zs < 1e5, zs, 1e6).astype(f32)


# hulls as fat lines for shadows: (from, to, radius)
HULL = dict(y=(((0, -3.0, 1.98), (0, 2.6, 1.98), 1.10), ((0, .1, 2.6), (0, .1, 3.7), .55), ((1.16, 1.55, .5), (-1.16, 1.55, .5), .46), ((1.16, -1.55, .5), (-1.16, -1.55, .5), .46)), b=(((0, -6.4, 1.45), (0, 5.8, 1.45), 1.30), ((0, 1.9, 2.6), (0, 1.9, 3.6), .6)), t=(((0, -2.0, .9), (0, 1.9, .9), .85),), w=(((-.1, 0, 0), (.1, 0, 0), .5),), an=(((0, -.2, .3), (0, 1.3, .3), .2),), j=(((0, -2.6, .3), (0, 2.2, .3), 1.0),))


def thing_shade(P, c, sun):
    """Shadow of a machine on what is around it: (sunlight blocked, darkness underneath), 0..1."""
    q = MO.local(c, P[::3, ::3]).astype(f32); o = np.zeros(q.shape[:2], f32); d = (-(sun if sun is not None else np.array([.1, .1, -1.0])) @ MO.rot(c)).astype(f32); d /= np.linalg.norm(d); un = np.zeros_like(o)
    for a, b, r in HULL[c["k"]]:
        a, b = np.array(a, f32), np.array(b, f32); v = b - a; w = q - a; A, B_, C_ = 1.0, float(d @ v), float(v @ v); D_, E_ = w @ d, w @ v; dn = A * C_ - B_ * B_ + 1e-6; s_ = np.clip((A * E_ - (-1) * 0 - B_ * D_) / dn, 0, 1); t = np.maximum(0, s_ * B_ - D_); e = np.linalg.norm(w + t[..., None] * d - s_[..., None] * v, axis=-1); o = np.maximum(o, np.clip((r + .06 - e) / .16, 0, 1) * (t > .25))
        s2 = np.clip(E_ / C_, 0, 1); g = w - s2[..., None] * v; un = np.maximum(un, np.exp(-(np.hypot(g[..., 0], g[..., 1]) / (r * 1.05)) ** 2 * 1.2) * np.clip(1.4 - np.abs(g[..., 2]) / (r * 1.6 + .4), 0, 1))
    h, w_ = P.shape[:2]; return [cv2.resize(cv2.GaussianBlur(x, (0, 0), 1.2), (w_, h), interpolation=cv2.INTER_LINEAR) for x in (o, un)]


# ------------------------------------------------------------------ the dark water
FOG = np.array((.010, .062, .118), f32); DIE = np.array((8.0, 17.0, 23.0), f32)


def fogc(el, lift=0.0):
    """Colour of open water in a direction (el = sine of the elevation)."""
    k = np.clip(.5 + el * .9 + lift, 0, 1.6)[..., None]; return FOG * (.35 + 1.5 * k ** 1.6)


class Lamp:
    def __init__(self, p, d, deg=24.0, pw=5.0, col=(1.0, .90, .68), reach=9.0, beam=1.0): self.p, self.d, self.deg, self.pw, self.col, self.reach, self.beam = np.asarray(p, float), nrm(d), deg, pw, np.array(col, f32), reach, beam


def lamps_of(c, pw=1.0):
    """The lamps of a machine in the world."""
    import craft_dim as CD
    R = MO.rot(c)
    if c["k"] == "y": return [Lamp(MO.world(c, p + [0, .10, 0]), R @ np.array([p[0] * .10, 1.0, -.36]), 25.0, 5.2 * pw) for p in CD.LAMPS]
    if c["k"] == "b": return [Lamp(MO.world(c, CD.BLAMP + [0, .3, 0]), R @ np.array([0, 1.0, -.10]), 22.0, 5.0 * pw, (.80, .92, 1.0))]
    return []


def touch(f, c, L, P):
    """Where the tyres stand on the mud: dark contact, the shade of the hull, and the tracks behind them."""
    import craft_dim as CD
    q = MO.local(c, P[::2, ::2]).astype(f32); x, y, z_ = q[..., 0], q[..., 1], q[..., 2]; g = np.clip((.40 - z_) / .22, 0, 1); lift = 1 / (1 + max(0.0, c["z"]) * 2.2) ** 2; ax = np.abs(x)
    o = .42 * np.exp(-(ax / 1.35) ** 4 - (np.abs(y) / 3.3) ** 6)
    for wy in CD.WY: r = ((ax - CD.WX) / .50) ** 2 + ((y - wy) / .66) ** 2; o = np.maximum(o, .88 * np.exp(-r * r * .9))
    if f.track is not None:
        Y = P[::2, ::2, 1]; e = np.exp(-np.minimum(9, np.abs(ax - CD.WX) / .21) ** 6) * np.clip((Y - f.track) / .3, 0, 1) * np.clip((CD.WY[0] - .1 - y) / .3, 0, 1); o = np.maximum(o, e * (.44 + .20 * np.sign(np.sin(Y * 2 * math.pi / .21 + 2.2 * ax)))); g = np.where(np.abs(ax - CD.WX) < .4, np.clip((.55 - z_) / .3, 0, 1), g)
    h, w = L.shape[:2]; o = cv2.resize(cv2.GaussianBlur((o * g * lift).astype(f32), (0, 0), 1.0), (w, h), interpolation=cv2.INTER_LINEAR); return (L * (1 - o)[..., None]).astype(f32)


def water(f, L, z, P):
    """Even light -> the light of the deep: a little blue from above, the lamps' cones, colours that die with distance, glowing beams."""
    c = f.cam; R = c.rays(); rn = np.linalg.norm(R, axis=-1); el = R[..., 2] / rn; lum = L.max(-1); em = np.clip((lum - 1.7) / .8, 0, 1)[..., None] * L; far = z > 5e4; E = np.ones_like(L) * np.array(f.amb, f32)
    for l in f.lamps:
        v = P - l.p.astype(f32); d = np.linalg.norm(v, axis=-1) + 1e-3; q = (v @ l.d.astype(f32)) / d; c0, c1 = math.cos(math.radians(l.deg)), math.cos(math.radians(l.deg * .45)); k = np.clip((q - c0) / (c1 - c0), 0, 1); k = k * k * (3 - 2 * k); E += (k * l.pw / (1 + (d / l.reach * 2.2) ** 2))[..., None] * l.col
    for p, pw, col, r in f.glows: d2 = ((P - np.asarray(p, f32)) ** 2).sum(-1); E += (pw / (1 + d2 / r ** 2))[..., None] * np.array(col, f32)
    A = L * (1 - np.clip((lum - 1.7) / .8, 0, 1)[..., None]) * E + em * f.emk; dist = np.minimum(z, 1e4) * rn; T = np.exp(-dist[..., None] / (DIE * f.clear)); F = fogc(el, f.lift) * f.fogk; A = np.where(far[..., None], F, A * T + F * (1 - T))
    if f.lamps:
        h, w = z.shape; k = 6; hs, ws = h // k, w // k; zs = cv2.resize(np.minimum(dist, 40.0), (ws, hs), interpolation=cv2.INTER_AREA); Rs = cv2.resize(R / rn[..., None], (ws, hs), interpolation=cv2.INTER_LINEAR); acc = np.zeros((hs, ws, 3), f32); n = 30; jj, ii = np.mgrid[0:hs, 0:ws]; jit = np.mod(52.9829189 * np.mod(.06711056 * ii + .00583715 * jj, 1.0), 1.0).astype(f32)
        for i in range(n):
            t = (i + jit) / n * zs; Q = c.loc.astype(f32) + Rs * t[..., None]
            for l in f.lamps:
                if l.beam <= 0: continue
                v = Q - l.p.astype(f32); d = np.linalg.norm(v, axis=-1) + 1e-3; q = (v @ l.d.astype(f32)) / d; c0, c1 = math.cos(math.radians(l.deg)), math.cos(math.radians(l.deg * .35)); g = np.clip((q - c0) / (c1 - c0), 0, 1) ** 1.3 * np.exp(-d / l.reach) / (.35 + d * .55) ** 1.1; acc += (g * zs / n * np.exp(-t / 16.0) * l.pw * l.beam)[..., None] * l.col
        acc = cv2.resize(cv2.GaussianBlur(acc, (0, 0), 1.6), (w, h), interpolation=cv2.INTER_LINEAR); A = A + acc * f.beamk * .060
    return A.astype(f32)


def snowfall(D, f, z, amt=1.0, vz=-.12, n=420, box=(9, 11, 13), size=1.0, seed=2):
    """Bits drifting through the water, brighter in the lamps."""
    c = f.cam; r = np.random.default_rng(seed); B0 = np.array(box, float); X0 = r.random((n, 3)) * B0; ph = r.uniform(0, 6.28, (n, 3)); X = X0 + np.array([.10, .05, vz]) * f.t + .10 * np.sin(ph + f.t * .9); mid = c.loc + c.f * (B0[1] * .48); X = mid + (np.mod(X - mid + B0 / 2, B0) - B0 / 2); x, y, d = c.project(X); h, w = z.shape; k = w / 1080.0; lay = np.zeros((h // 2, w // 2, 3), f32); q = r.random(n)
    I = np.full((n, 3), .16) * np.array((.55, .85, 1.0))
    for l in f.lamps: v = X - l.p; e = np.linalg.norm(v, axis=-1) + 1e-3; g = np.clip(((v @ l.d) / e - math.cos(math.radians(l.deg))) / .06, 0, 1) * l.pw / (1 + (e / l.reach * 1.8) ** 2) * .26; I += g[:, None] * l.col
    for i in range(n):
        if d[i] > .8 and 0 < x[i] < w and 0 < y[i] < h and z[int(y[i]), int(x[i])] > d[i]: cv2.circle(lay, (int(x[i] * 4), int(y[i] * 4)), int(max(.5, (.35 + 1.1 * q[i] ** 2) * size * 6.0 / d[i]) * k * 4), tuple(float(v) for v in np.minimum(1, I[i] * min(1, (d[i] - .8) / 1.2))), -1, cv2.LINE_AA, 3)
    lay = cv2.resize(lay, (w, h), interpolation=cv2.INTER_LINEAR); lay = lay + .8 * cv2.resize(cv2.resize(cv2.GaussianBlur(lay, (0, 0), 2.2 * k), (w // 2, h // 2)), (w, h), interpolation=cv2.INTER_LINEAR); return 1 - (1 - D) * (1 - np.clip(lay * amt, 0, 1))


# ------------------------------------------------------------------ one frame
class F(B.F):
    def __init__(self, s, t, w=W, h=H, strict=False):
        B.LIGHT.setdefault(s.set, LIGHT[s.set]); super().__init__(s, t, w, h, strict); self.li = dict(LIGHT["night" if "night" in (s.var or "") else s.set]); self.mb = .45; self.blur = 1.0; self.wheel = None; self.wheelblur = 3.0; self.wheelk = 1.0; self.hidden = set(); self.track = None
        if "sun" in s.o: self.li["sun"] = nrm(s.o["sun"])
        self.amb = (.10, .24, .34); self.lamps, self.glows = [], []; self.emk = .55; self.clear = 1.0; self.lift = 0.0; self.fogk = 1.0; self.beamk = 1.0; self.snow = 1.0; self.snowv = -.12; self.wet = s.set in ("deep", "void")
        if self.wet:
            for c in MO.things(s.id, t) + MO.still(s.id): self.lamps += lamps_of(c)

    def thing(self, k): return [c for c in MO.things(self.s.id, self.t) + MO.still(self.s.id) if c["k"] == k][0]
    def on(self, k, P): return MO.world(self.thing(k), P)


def frame(f, act):
    s, t = f.s, f.t; act(f); cam, li = f.cam, f.li; h, w = f.H, f.W; f.cards = [c for c in f.cards if (c["pos"] - cam.loc) @ cam.f > .15]
    L, z = keys(f.usez or s.id).frame(f.u, cam); L = np.ascontiguousarray(L, f32); z = np.ascontiguousarray(z, f32)
    for fn in f.under: L, z = fn(L, z)
    P = fast.world_of(cam, z); f.masks = {}
    for c in sorted([c for c in MO.things(s.id, t) if c["k"] not in f.hidden], key=lambda c: -float(np.linalg.norm(MO.pos(c) - cam.loc))):
        q = thing_pic(f, c)
        if q is None: continue
        C, tz = q
        if not f.wet and c["k"] != "b":
            o, u = thing_shade(P, c, li["sun"]); far = np.clip((z - 6e2) / 1e2, 0, 1)
            if li["sun"] is not None: lit = np.clip((cv2.GaussianBlur(L.max(-1), (0, 0), 2.0) - .05) / .16, 0, 1); L = L * (1 - o * lit * .62 * (1 - far))[..., None]
            else: L = L * (1 - o * .35)[..., None]
            L = L * (1 - .55 * u * (1 - far))[..., None]
        elif c["k"] == "b" and s.set == "deep": u = thing_shade(P, c, None)[1]; L = L * (1 - .62 * u * np.clip((3e2 - z) / 1e2, 0, 1))[..., None]
        a = np.clip(C[..., 3], 0, 1) * np.clip((z - tz) / .10 + .6, 0, 1); L = L * (1 - a[..., None]) + C[..., :3] * np.where(C[..., 3] > 1e-3, a / np.maximum(C[..., 3], 1e-3), 0)[..., None]; z = np.where(a > .5, np.minimum(tz, z), z).astype(f32); P = fast.world_of(cam, z); f.masks[c["k"]] = a
    if f.wet:
        for c in MO.things(s.id, t):
            if c["k"] == "y" and s.set == "deep" and c["k"] not in f.hidden: L = touch(f, c, np.ascontiguousarray(L, f32), P)
        L = water(f, L, z, P)
    f.P, f.z = P, z; st = Stage(cam, L, z); st.P = P
    for c in f.cards:
        k = Card(cam, c["painter"], c["foot"], c["pos"], hr=c["size"], flip=c["flip"], tilt=c["tilt"], lift=c["lift"], blur=c["blur"]); k.front, k.kw, k.noshadow, k.contact = c["front"], c["kw"], c.get("noshadow", False) or f.wet, c["contact"]; st.add(k)
    allc = st.cards; st.cards = [c for c in allc if not c.noshadow]
    if st.cards and li["sun"] is not None: lit = np.clip((cv2.GaussianBlur(L.max(-1), (0, 0), 2.0) - 0.05) / 0.16, 0, 1); st.shadows(li["sun"], lit, amb=li["amb"], col=li["shc"])
    elif st.cards: st.shadows(np.array([0.10, 0.16, -1.0]), None, amb=li["amb"], col=li["shc"])
    if li["refl"] > 0: st.reflect(li["refl"], 5.0 * f.k)
    st.cards = allc; L = st.L.astype(f32)
    for fn in f.lin: L = fn(L, z)
    foc = f.focus if f.focus is not None else (float(np.median([c.z for c in allc])) if allc else 8.0)
    if li["dof"] * f.dofk > 0: L = fast.dof(np.ascontiguousarray(L, f32), z, foc, li["dof"] * f.dofk * f.k, 9 * f.k)
    L = fast.bloom(np.ascontiguousarray(L, f32), 1.0 if f.wet else 1.5, 0.16 if f.wet else 0.09); D = fast.agx(L, li["ev"] + f.evb); g = (D @ np.array([0.30, 0.59, 0.11], f32))[..., None]; D = np.clip(g + (D - g) * li["sat"], 0, 1); D = np.clip(D + li["con"] * (D - 0.47) * 4 * D * (1 - D), 0, 1).astype(f32)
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
    if s.set == "shop": D = pollen(D, cam, zc, t, .50)
    elif f.wet and f.snow > 0: D = snowfall(D, f, zc, f.snow, f.snowv)
    for fn in f.front: D = fn(D, zc)
    if f.mb > 0: a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); D = fast.motion_blur(np.ascontiguousarray(np.clip(D, 0, 1), f32), np.ascontiguousarray(zc, f32), a, b, f.mb)
    for fn in f.post: D = fn(D, zc)
    return np.clip(SG.vignette(D, 0.13), 0, 1)
