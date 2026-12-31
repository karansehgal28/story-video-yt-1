"""The sea of the ship film: waves, sky and foam.   sea(cam, t, name, hulls) -> (light, depth);  height(name, x, y, t) for everything that floats.
Waves come from the +y side of their set and run to -y (a ship with heading 0 meets them with her bow)."""
import ctypes, math, os
import cv2, numpy as np
f32 = np.float32; T = "/home/claude/jet/ship/tex/"; os.makedirs(T, exist_ok=True)
_l = ctypes.CDLL("/home/claude/jet/ship/libsea.so"); P_ = ctypes.POINTER(ctypes.c_float)
p_ = lambda a: a.ctypes.data_as(P_)
G = 9.81


# ------------------------------------------------------------------ pictures the sea is painted with
def _spec(n, tile, lo, hi, seed, wind=(0, -1), pw=3.2):
    """Slopes of small waves on a tile."""
    r = np.random.default_rng(seed); k = np.fft.fftfreq(n, 1 / n); kx, ky = np.meshgrid(k, k); K = np.hypot(kx, ky); K[0, 0] = 1; a = (np.abs((kx * wind[0] + ky * wind[1]) / K) ** 1.4 * .85 + .15) * K ** (-pw / 2) * (K >= lo) * (K <= hi); F = a * np.exp(2j * np.pi * r.random((n, n))); q = 2j * np.pi / tile
    sx, sy = np.fft.ifft2(F * kx * q).real, np.fft.ifft2(F * ky * q).real; s = math.sqrt((sx ** 2 + sy ** 2).mean()); return np.stack([sx / s, sy / s], -1).astype(f32) * .22


def _worley(n, cells, seed, stretch=1.0):
    """F2 - F1 on a tile: thin where two cells meet, like foam."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); p = r.random((cells, 2)); Q = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); x = (np.arange(n) + .5) / n; X, Y = np.meshgrid(x, x); d, _ = cKDTree(Q * (1, stretch)).query(np.stack([X, Y * stretch], -1).reshape(-1, 2), k=2); d = d.reshape(n, n, 2) * math.sqrt(cells); return (d[..., 1] - d[..., 0]).astype(f32)


def fbm2(n, seed, pw=2.0, lo=2):
    r = np.random.default_rng(seed); k = np.fft.fftfreq(n, 1 / n); kx, ky = np.meshgrid(k, k); K = np.hypot(kx, ky); K[0, 0] = 1; F = np.where(K >= lo, K ** (-pw / 2 - .5), 0) * np.exp(2j * np.pi * r.random((n, n))); q = np.fft.ifft2(F).real; q = (q - q.mean()) / q.std(); return q.astype(f32)


def lace():
    n = 1024; w = fbm2(n, 5, 2.4, 3) * 9; x, y = np.meshgrid(np.arange(n, dtype=f32), np.arange(n, dtype=f32)); o = np.zeros((n, n), f32)
    for c, k, a, s in ((90, 2.6, .50, 1), (420, 2.2, .32, 2), (1900, 1.8, .18, 3)): q = np.exp(-_worley(n, c, s) * k * 2.0); q = cv2.remap(np.tile(q, (3, 3)), x + n + w, y + n + np.roll(w, 300, 0), cv2.INTER_LINEAR); o += a * q
    o *= .62 + .38 * np.clip(.5 + .5 * fbm2(n, 8, 2.2, 3), 0, 1.4); o = (np.argsort(np.argsort(o.ravel())) / o.size).reshape(n, n).astype(f32); pc = fbm2(n, 12, 2.2, 3); pc = (np.argsort(np.argsort(pc.ravel())) / pc.size).reshape(n, n).astype(f32); return np.stack([o, pc], -1)


def _cloud(w=2048, h=512):
    """Two cloud pictures on the upper half of the sky (azimuth, sqrt of elevation), seen as a layer above us."""
    az, v = np.meshgrid((np.arange(w) + .5) / w * 2 * np.pi - np.pi, (np.arange(h) + .5) / h); el = v ** 2 * np.pi / 2; d = np.cos(el) / (np.sin(el) + .16); X, Y = d * np.cos(az), d * np.sin(az); n = 1024; A = [fbm2(n, s, p, 2) for s, p in ((21, 2.6), (22, 2.2), (23, 2.0), (24, 1.7))]
    def s(t, k, ox=0, oy=0): return cv2.remap(np.tile(A[t], (2, 2)), ((X * k + ox) * n % n).astype(f32), ((Y * k + oy) * n % n).astype(f32), cv2.INTER_LINEAR)
    wx, wy = s(0, .035) * .25, s(0, .035, .4, .1) * .25; X = X + 2 * wx; Y = Y + 2 * wy; return az, el, s(1, .045) * .62 + s(2, .13) * .30 + s(3, .36) * .14, s(1, .045, .010, .006) * .62 + s(2, .13, .018, .010) * .30


SUN = np.array((-.55, .62, .30)); SUN = SUN / np.linalg.norm(SUN)
SKY = dict(                                                       # dark, light, glow (at the sun's side, near the horizon), base horizon, power of the glow, contrast
    storm=dict(dark=(.012, .018, .026), light=(.085, .110, .132), hor=(.120, .155, .170), glow=(.85, .72, .44), gk=.95, c=1.15),
    grey=dict(dark=(.10, .13, .165), light=(.44, .50, .55), hor=(.52, .58, .61), glow=(1.05, .88, .60), gk=.85, c=.85),
    clear=dict(dark=(.10, .17, .28), light=(.50, .57, .65), hor=(.72, .68, .58), glow=(2.6, 1.55, .60), gk=1.1, c=1.0),
)
_sk = {}


def sky(name):
    if name in _sk: return _sk[name]
    f = T + "sky_%s.npy" % name
    if not os.path.exists(f):
        q = SKY[name]; az, el, d, d2 = _cloud(); s = SUN; ca = np.cos(az - math.atan2(s[1], s[0])); near = np.exp(-(1 - ca) * 2.2); lit = np.clip((d - d2) * 1.1 + .5, 0, 1); dens = 1 / (1 + np.exp(-(d - .05) * 2.4)); k = np.clip(.50 + q["c"] * (.55 * (lit - .5) - .85 * (dens - .5)) , 0, 1)[..., None]
        L = np.array(q["dark"]) * (1 - k) + np.array(q["light"]) * k; e = np.exp(-el / .13)[..., None]; e2 = np.exp(-el / .30)[..., None]; L = L * (1 - .85 * e) + np.array(q["hor"]) * (.45 + .55 * near[..., None]) * .85 * e; L = L + np.array(q["glow"]) * q["gk"] * (near[..., None] ** 1.6) * e2 * (.30 + .85 * (1 - dens[..., None]) + .25 * lit[..., None]) * .75
        rim_ = np.clip(d - d2, 0, 1) * np.exp(-(1 - ca) * 3.0) * np.exp(-el / .5); L = L + rim_[..., None] * np.array(q["glow"]) * .55 * q["gk"]; np.save(f, L.astype(f32))
    S = np.load(f); b = cv2.copyMakeBorder(S, 0, 0, 200, 200, cv2.BORDER_WRAP); b = cv2.GaussianBlur(b, (0, 0), 14)[:, 200:-200]; b = cv2.resize(b, (512, 128), interpolation=cv2.INTER_AREA); _sk[name] = (np.ascontiguousarray(S, f32), np.ascontiguousarray(b, f32)); return _sk[name]


def _load(n, fn):
    f = T + n + ".npy"
    if not os.path.exists(f): np.save(f, fn())
    return np.ascontiguousarray(np.load(f), f32)


_t = {}


def tex():
    if not _t: _t.update(det=_load("det", lambda: _spec(512, 1.0, 5, 120, 3) * 1.0), lace=_load("lace", lace))
    return _t


# ------------------------------------------------------------------ waves
def wave(lam, A, deg, ph=0.0, Q=1.0, foam=1.0): k = 2 * math.pi / lam; a = math.radians(deg); return (A, k, math.sin(a), -math.cos(a), math.sqrt(G * k), ph, Q, foam)      # deg 0 = runs to -y


def field(lam, A, seed=1, side=1.0, n=17, steep=1.0, main=((1.0, 1.0, 0, 0.0),), ph=0.0, Q=.92):
    """Big waves (listed) and a crowd of smaller ones round them."""
    r = np.random.default_rng(seed); W = [wave(lam * l, A * a, d, ph + p, Q, 1.55) for l, a, d, p in main]; nb = len(W)
    for i in range(n): u = i / (n - 1); l = lam * .55 * (2.6 / (lam * .55)) ** u; W.append(wave(l, .021 * l * steep * r.uniform(.7, 1.3) * (1 - .25 * u), r.normal(0, 34) * side, r.uniform(0, 6.28), .85, 1.35))
    return np.array(W, f32), nb + 6


SEAS = dict(
    storm=dict(w=field(62, 3.9, 4, main=((1.0, 1.0, 0, 0.0), (.62, .22, 16, 1.1)), steep=1.0), sky="storm", far=430., fp=1.25, deep=(.005, .019, .026), sss=(.022, .150, .150), foam=(.33, .38, .40), sunc=(.80, .70, .48), glow=.95, det=.85, h=(.6, 4.6), fk=1.0, amb=1.0, patch=.50),
    grey=dict(w=field(38, .75, 7, main=((1.0, 1.0, 10, 0.0),), steep=.75), sky="grey", far=2600., fp=1.1, deep=(.012, .046, .062), sss=(.022, .120, .120), foam=(.66, .71, .74), sunc=(1.4, 1.2, .9), glow=.7, det=.9, h=(-.2, 1.6), fk=.8, amb=1.0, patch=.22),
    clear=dict(w=field(44, 1.0, 9, main=((1.0, 1.0, 8, 0.0),), steep=.85), sky="clear", far=3000., fp=1.1, deep=(.012, .070, .100), sss=(.040, .270, .260), foam=(.90, .88, .82), sunc=(5.0, 3.3, 1.6), glow=.9, det=1.0, h=(-.2, 1.8), fk=.9, amb=1.0, patch=.25),
)


SEAS["giant"] = dict(SEAS["storm"], w=field(128.0, 11.5, 5, main=((1.0, 1.0, 9, 0.0), (.55, .26, -24, 1.4))), h=(3.5, 11.0), patch=.8)                      # one wave as high as a house, for picture 14


def height(name, x, y, t, small=False):
    """Water level at world points (big waves only, unless small)."""
    W, nb = SEAS[name]["w"]; W = W if small else W[:3]; x, y = np.asarray(x, float), np.asarray(y, float); u, v = x.copy(), y.copy()
    for _ in range(6):
        dx = dy = 0
        for A, k, wx, wy, w, ph, Q, _f in W: c = np.cos(k * (wx * u + wy * v) - w * t + ph); dx = dx + Q * A * wx * c; dy = dy + Q * A * wy * c
        u, v = x - dx, y - dy
    return sum(A * np.sin(k * (wx * u + wy * v) - w * t + ph) for A, k, wx, wy, w, ph, Q, _f in W)


def phase(name, y, t, at=math.pi / 2):
    """Time shift that puts the crest (at = pi / 2) of the biggest wave over y at time t."""
    A, k, wx, wy, w, ph, Q, _f = SEAS[name]["w"][0][0]; return ((k * wy * y - w * t + ph - at) / w)


def hull(x, y, deg, bow=23.0, aft=23.0, hb=5.4, foam=1.0, bump=.8, entry=14.0, wake=1.0): a = math.radians(deg); return (x, y, math.cos(a), math.sin(a), bow, aft, hb, foam, bump, entry, wake, 0.0)


def sea(cam, t, name="storm", hulls=(), W=None, H=None, th=None, **over):
    """Water and sky for this lens: linear light (H, W, 3), depth (1e6 = sky)."""
    q = dict(SEAS[name]); q.update(over); W, H = W or cam.W, H or cam.H; k = W / cam.W; wv, nb = q["w"]; S, SB = sky(q["sky"]); x = tex(); cm = np.array([*cam.loc, *cam.r, *cam.u, *cam.f, cam.fpx * k, cam.cx * k, cam.cy * k], f32); hu = np.array(hulls if len(hulls) else [(0,) * 12], f32)
    pr = np.array([t, q["far"], q["fp"], *q["deep"], *q["sss"], *q["foam"], *SUN, *q["sunc"], q["glow"], q["det"], *q["h"], q["fk"], q["amb"], q["patch"], 0.0, -1.0], f32); L, Z = np.empty((H, W, 3), f32), np.empty((H, W), f32); wv = np.ascontiguousarray(wv, f32)
    _l.ocean(W, H, p_(cm), p_(wv), len(wv), nb, p_(hu), len(hulls), p_(pr), p_(x["det"]), x["det"].shape[0], p_(x["lace"]), x["lace"].shape[0], p_(S), p_(SB), S.shape[1], S.shape[0], SB.shape[1], SB.shape[0], p_(L), p_(Z), th or int(os.environ.get("NUMBA_NUM_THREADS", "2"))); return L, Z


if __name__ == "__main__":
    import sys, time; sys.path.insert(0, "/home/claude/jet/comp")
    from cam import Cam
    import fast
    I = []
    for nm, l, g, f, t, hu in (("storm", (0, -60, 5), (0, 0, 2), 28, 3.0, ()), ("storm", (40, -20, 4), (0, 10, 3), 28, 3.0, (hull(0, 0, 0),)), ("storm", (-30, -40, 16), (0, 20, 0), 28, 4.0, (hull(0, 0, 0),)), ("grey", (0, -90, 12), (0, 0, 12), 28, 3.0, ()), ("clear", (40, -80, 9), (-20, 40, 12), 28, 3.0, ())):
        c = Cam(l, g, f, 540, 960); L, z = sea(c, t, nm, hu, th=4); t0 = time.time(); L, z = sea(c, t, nm, hu, th=4); print(nm, "%.2f" % (time.time() - t0)); I.append(fast.agx(L, .3))
    cv2.imwrite("/home/claude/jet/ship/pv/sea.jpg", np.hstack([(np.clip(i, 0, 1)[..., ::-1] * 255).astype(np.uint8) for i in I]))
