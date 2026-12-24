"""Effects: sparks, blasts, swirls, hiss lines, steam, dust. World positions in metres, everything depth-tested."""
import math
import os
import sys

import cv2
import numba as nb
import numpy as np
import skia

sys.path.insert(0, "/home/claude/jet/comp")
sys.path.insert(0, "/home/claude/jet/art")
import fast
from ink import col


class Lay:
    """Transparent Skia layer the size of the frame."""

    def __init__(self, cam):
        self.cam = cam
        self.s = skia.Surface.MakeRasterN32Premul(cam.W, cam.H)
        self.c = self.s.getCanvas()
        self.c.clear(0)

    def arr(self):
        a = np.frombuffer(self.s.makeImageSnapshot().tobytes(), np.uint8).reshape(self.cam.H, self.cam.W, 4)
        a = a.astype(np.float32) / 255.0
        return a[..., [2, 1, 0]], a[..., 3]                # premultiplied


def vis(cam, z, P, slack=0.05):
    """1 where world points are in front of what is already in the picture."""
    P = np.atleast_2d(P)
    x, y, d = cam.project(P)
    xi, yi = np.clip(x.astype(int), 0, cam.W - 1), np.clip(y.astype(int), 0, cam.H - 1)
    return x, y, d, ((d > 0.05) & (d < z[yi, xi] + slack)).astype(np.float32)


def paint(color, a=1.0, w=None, blend=None, blur=0.0, cap=True):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(color[0], color[1], color[2], min(1.0, max(0.0, a))))
    if w is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
    if blend:
        p.setBlendMode(blend)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def ribbon(c, pts, wid, color, alpha, blend=skia.BlendMode.kPlus, blur=0.0):
    """Variable width, variable alpha stroke drawn as short quads. pts (n,2), wid (n,), alpha (n,)."""
    p = np.asarray(pts, float)
    if len(p) < 2:
        return
    d = np.gradient(p, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], -1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-6)
    a, b = p + n * np.asarray(wid)[:, None] / 2, p - n * np.asarray(wid)[:, None] / 2
    # one mesh with per-vertex colour: smooth fades, no seams
    m = len(p)
    pos, cols, idx = [], [], []
    for i in range(m):
        al = float(min(1.0, max(0.0, alpha[i])))
        q = skia.Color4f(color[0], color[1], color[2], al).toColor() if np.ndim(color[0]) == 0 else skia.Color4f(color[i][0], color[i][1], color[i][2], al).toColor()
        pos += [skia.Point(*a[i]), skia.Point(*b[i])]
        cols += [q, q]
        if i < m - 1:
            k = 2 * i
            idx += [k, k + 1, k + 2, k + 1, k + 3, k + 2]
    v = skia.Vertices(skia.Vertices.kTriangles_VertexMode, pos, None, cols, idx)
    pa = skia.Paint(AntiAlias=True)
    pa.setBlendMode(blend)
    if blur > 0:
        pa.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawVertices(v, pa, skia.BlendMode.kDst)


def screen(D, add, glow=0.0, gs=6.0, gt=(1, 1, 1)):
    """Lay light over the picture, with an optional soft halo."""
    if glow > 0:
        h, w = add.shape[:2]
        s = cv2.resize(add, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        k = h / 1920.0
        g = cv2.GaussianBlur(s, (0, 0), gs * k / 4 + 0.2) + 0.7 * cv2.GaussianBlur(s, (0, 0), gs * k * 0.9 + 0.2)
        add = add + cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR) * glow * np.array(gt, np.float32)
    return 1 - (1 - D) * (1 - np.clip(add, 0, 1))


def alpha_over(D, rgbp, a):
    return D * (1 - a[..., None]) + rgbp


# ------------------------------------------------------------------ sparks
class Sparks:
    """Bursts of hot metal. bursts = [(t0, t1, rate per second, world point fn(t), direction, spread, speed)]"""

    def __init__(self, bursts, seed=1, floor=0.0, life=(0.25, 0.75)):
        r = np.random.default_rng(seed)
        T, P, V, L, S = [], [], [], [], []
        for t0, t1, rate, pf, d, sp, v in bursts:
            n = int((t1 - t0) * rate) if t1 > t0 else int(rate)
            tt = np.sort(r.uniform(t0, t1, n)) if t1 > t0 else np.full(n, t0)
            d = np.asarray(d, float) / np.linalg.norm(d)
            for q in tt:
                e = d + r.normal(0, sp, 3)
                e /= np.linalg.norm(e)
                T.append(q); P.append(pf(q)); V.append(e * v * r.uniform(0.35, 1.25)); L.append(r.uniform(*life)); S.append(r.uniform(0.5, 1.4))
        self.T, self.P, self.V, self.L, self.S = map(np.array, (T, P, V, L, S))
        self.floor = floor

    def pos(self, a):
        a = a[:, None]
        k = 1.3
        q = self.P + self.V * (1 - np.exp(-k * a)) / k + np.array([0, 0, -9.0]) * a * a / 2 * 0.8
        return q

    def draw(self, cam, z, t, dt=0.022, w=0.0085):
        age = t - self.T
        on = (age > 0) & (age < self.L)
        l = Lay(cam)
        if on.any():
            a0, a1 = self.pos(np.maximum(age - dt, 0))[on], self.pos(age)[on]
            fl = self.floor
            a1[:, 2] = np.where(a1[:, 2] < fl, fl + (fl - a1[:, 2]) * 0.35, a1[:, 2]); a0[:, 2] = np.where(a0[:, 2] < fl, fl + (fl - a0[:, 2]) * 0.35, a0[:, 2])
            x0, y0, d0, _ = vis(cam, z, a0); x1, y1, d1, v = vis(cam, z, a1, 0.15)
            u = (age / self.L)[on]
            for i in np.nonzero(v)[0]:
                k = u[i]
                c = (1.0, 0.96 - 0.35 * k, 0.72 - 0.62 * k) if k < 0.6 else (1.0, 0.70 - 0.5 * (k - 0.6) / 0.4, 0.30 - 0.25 * (k - 0.6) / 0.4)
                ww = max(1.0, w * self.S[on][i] * cam.fpx / d1[i] * (1 - 0.6 * k))
                l.c.drawLine(float(x0[i]), float(y0[i]), float(x1[i]), float(y1[i]), paint(c, min(1.0, 1.6 * (1 - k)), ww, skia.BlendMode.kPlus))
        return l.arr()[0]


def flash(cam, P, r, color, a):
    """Round glow at a world point (light added to the picture)."""
    x, y, d = cam.project(np.asarray(P, float))
    R = r * cam.fpx / float(d)
    H, W = cam.H, cam.W
    yy, xx = np.ogrid[0:H, 0:W]
    q = ((xx - float(x)) ** 2 + (yy - float(y)) ** 2) / (R * R)
    g = (np.exp(-q * 2.2) * 0.6 + np.exp(-q * 22) * 0.9).astype(np.float32) * a
    return g[..., None] * np.array(color, np.float32)


def glint(cam, P, size, a, rot=0.0, color=(1, 1, 1)):
    """Four-point star sparkle. size in metres."""
    l = Lay(cam)
    x, y, d = cam.project(np.asarray(P, float))
    s = size * cam.fpx / float(d)
    c = l.c
    c.save(); c.translate(float(x), float(y)); c.rotate(rot)
    for q, k in ((0, 1.0), (90, 1.0), (45, 0.42), (135, 0.42)):
        c.save(); c.rotate(q)
        p = skia.Path(); w = s * 0.055 * (1 if k == 1 else 0.7)
        p.moveTo(-s * k, 0); p.quadTo(0, -w, s * k, 0); p.quadTo(0, w, -s * k, 0); p.close()
        c.drawPath(p, paint(color, a, blend=skia.BlendMode.kPlus)); c.restore()
    c.drawCircle(0, 0, s * 0.09, paint(color, a, blend=skia.BlendMode.kPlus, blur=max(0.5, s * 0.03)))
    c.restore()
    return l.arr()[0]


# ------------------------------------------------------------------ engine geometry helpers
def frame_of(pos, rot):
    """Engine placed at pos (centre) and turned by rot degrees: returns fn(local xyz) -> world."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pos = np.asarray(pos, float)

    def f(p):
        p = np.asarray(p, float)
        return pos + np.stack([p[..., 0] * c - p[..., 1] * s, p[..., 0] * s + p[..., 1] * c, p[..., 2]], -1)
    return f


def rim(th, y=-1.97, r=1.42):
    """Point on the exhaust ring in the engine's own axes (exhaust toward -y)."""
    a = np.radians(th)
    return np.stack([r * np.cos(a), np.broadcast_to(y, np.shape(a)).astype(float), r * np.sin(a)], -1)


HERO_ENG = frame_of((0.0, 1.6, 2.15), -20.0)
JET_A = frame_of((9.9, 4.2, 2.55), 0.0)
JET_B = frame_of((55.9, 58.2, 2.55), 0.0)


# ------------------------------------------------------------------ hiss lines
def hiss(cam, z, fr, t, amt, length, n=16, color=(1, 1, 1), seed=0, t_seed=11.0, w=0.022, ang=None):
    """White tapered strokes spitting off the teeth, flickering like leaking air."""
    l = Lay(cam)
    r = np.random.default_rng(seed)
    for k in range(n * 2):
        th = 360.0 * (k + 0.5) / (n * 2) + r.uniform(-3, 3)
        if ang is not None and not any(a <= th % 360 <= b for a, b in ang):
            continue
        ph = r.uniform(0, 1); sp = r.uniform(2.2, 3.6)
        u = (t * sp + ph) % 1.0
        q = int(t * sp + ph)
        rr = np.random.default_rng(seed * 991 + k * 77 + q)
        L = length * rr.uniform(0.55, 1.15)
        th2 = th + rr.uniform(-6, 6)
        s = np.linspace(0, 1, 14)
        y0 = -1.98 - 0.08 - L * 0.55 * u
        out_ = 0.16 * L * s ** 1.3
        wob = 0.025 * L * np.sin(s * 9 + k + t * 40) * s
        P = fr(np.stack([(1.44 + out_) * np.cos(np.radians(th2)) - wob * np.sin(np.radians(th2)), y0 - s * L * 0.75, (1.44 + out_) * np.sin(np.radians(th2)) + wob * np.cos(np.radians(th2))], -1))
        x, y, d, v = vis(cam, z, P, 0.3)
        al = np.sin(np.pi * np.clip(s, 0, 1)) ** 0.6 * v * amt * math.sin(math.pi * u) ** 0.7
        ww = w * cam.fpx / d * (0.35 + 0.65 * np.sin(np.pi * (0.15 + 0.85 * s)))
        ribbon(l.c, np.stack([x, y], -1), ww, color, al, blend=skia.BlendMode.kSrcOver)
    return l.arr()


# ------------------------------------------------------------------ gauges
def dial_angle(v):
    return 218.0 - 256.0 * v


def needle(cam, D, c, rot, r, v, color="#d42a22"):
    """Red pointer drawn in the plane of a round gauge. v 0..1 along the scale."""
    a = math.radians(rot)
    ex, ez = np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.0])
    n = np.array([math.sin(a), -math.cos(a), 0])
    c = np.asarray(c, float) + n * 0.03
    th = math.radians(dial_angle(v))
    u, w = math.cos(th) * ex + math.sin(th) * ez, -math.sin(th) * ex + math.cos(th) * ez
    l = Lay(cam)
    def poly(off, col_, al, grow=0.0):
        P = [c - u * 0.17 * r + w * (0.040 * r + grow), c + u * 0.66 * r + w * (0.016 * r + grow), c + u * (0.74 * r + grow), c + u * 0.66 * r - w * (0.016 * r + grow), c - u * 0.17 * r - w * (0.040 * r + grow)]
        x, y, _ = cam.project(np.array(P) + off)
        p = skia.Path(); p.moveTo(float(x[0]), float(y[0]))
        for i in range(1, 5):
            p.lineTo(float(x[i]), float(y[i]))
        p.close(); l.c.drawPath(p, paint(rgb(col_), al, blur=0.0 if al > 0.5 else 0.012 * r * cam.px_per_m(c)))
    poly(-ez * 0.03 * r + ex * 0.02 * r, "#000000", 0.35)
    poly(0, "#1a1420", 1.0, 0.012 * r); poly(0, color, 1.0)
    x, y, d = cam.project(c); R = 0.085 * r * cam.fpx / float(d)
    l.c.drawCircle(float(x), float(y), R * 1.22, paint(rgb("#1a1420"))); l.c.drawCircle(float(x), float(y), R, paint(rgb("#c9d1da"))); l.c.drawCircle(float(x) - R * 0.25, float(y) - R * 0.3, R * 0.35, paint((1, 1, 1), 0.8))
    q, al = l.arr()
    return alpha_over(D, q, al)


# ------------------------------------------------------------------ shimmer over hot gas
def shimmer(D, mask, t, amt=5.0, freq=34.0, speed=9.0):
    """Wobbles the picture where mask (0..1) is hot. amt in px at 1080 wide."""
    H, W = mask.shape
    k = W / 1080.0
    h, w = H // 4, W // 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = freq * k / 4
    a = np.sin(yy / f * 2.1 + t * speed + 1.3 * np.sin(xx / f * 0.9 + t * 3.1)) + 0.6 * np.sin(yy / f * 4.7 - t * speed * 1.7 + 0.8 * np.sin(xx / f * 1.7))
    b = np.sin(xx / f * 2.3 + t * speed * 0.8 + 1.1 * np.sin(yy / f * 1.1 - t * 2.3)) + 0.6 * np.sin(xx / f * 5.1 + yy / f * 2.0 - t * speed * 1.4)
    m = cv2.resize(mask.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    m = cv2.GaussianBlur(m, (0, 0), 3.0 * k)
    dx, dy = cv2.resize(a * m * amt * k, (W, H), interpolation=cv2.INTER_LINEAR), cv2.resize(b * m * amt * k * 0.7, (W, H), interpolation=cv2.INTER_LINEAR)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    return cv2.remap(D.astype(np.float32), X + dx, Y + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------ the gentle teal swirls
def _curl(turns=1.9, n=34):
    th = np.linspace(0, turns * 2 * math.pi, n)
    r = (th / th[-1]) ** 0.85
    return np.stack([r * np.cos(th), r * np.sin(th)], -1), np.linspace(0, 1, n)


_CU, _CS = _curl()


def swirls(cam, z, fr, t, t0, amt=1.0, ribbons=True, curls=70, length=7.5, speed=3.2, seed=5, size=1.0, life=2.3, teeth=16, thick=1.0, spread=0.10):
    """Each tooth peels off a glowing thread that winds into little spirals and fades into the air."""
    l = Lay(cam)
    r = np.random.default_rng(seed)
    grow = min(1.0, max(0.0, (t - t0) * speed * 1.4 / length))
    if ribbons:
        n = 190                              # the threads coil tightly close to the lens
        s = np.linspace(0, 1, n)
        for k in range(teeth):
            th = math.radians(22.5 * (k + 0.5) + r.uniform(-2, 2)); sg = 1 if k % 2 else -1
            ph = r.uniform(0, 6.28); a = s * length * grow
            rho = 0.03 + 0.075 * a ** 0.75 * size
            q = sg * (2.3 * a ** 0.92 - 5.2 * t) + ph
            rc = 1.43 + spread * a
            er, et = np.array([math.cos(th), 0, math.sin(th)]), np.array([-math.sin(th), 0, math.cos(th)])
            P = (rc + rho * np.cos(q))[:, None] * er + (rho * np.sin(q))[:, None] * et
            P[:, 1] = -1.93 - a
            x, y, d, v = vis(cam, z, fr(P), 0.25)
            al = np.clip(s * 14, 0, 1) * (1 - s) ** 0.9 * v * amt * (0.62 + 0.38 * np.sin(a * 3.1 - t * 9 + k * 2.1))
            px = cam.fpx / np.maximum(d, 0.3)
            pts = np.stack([x, y], -1)
            ribbon(l.c, pts, 0.060 * px * thick, rgb("#12b3b4"), al * 0.55, blend=skia.BlendMode.kSrcOver)
            ribbon(l.c, pts, 0.022 * px * thick, rgb("#d8fffb"), al * 0.95, blend=skia.BlendMode.kSrcOver)
    if curls:
        items = []
        for i in range(curls):
            per = life; b = r.uniform(0, per); th = 22.5 * (r.integers(0, teeth) + 0.5) + r.uniform(-5, 5)
            k = math.floor((t - t0 - b) / per)
            if k < 0:
                continue
            age = (t - t0 - b) - k * per
            rr = np.random.default_rng(seed * 1000 + i * 31 + k)
            u = age / per
            a = speed * age * rr.uniform(0.75, 1.25)
            rad = 1.45 + (spread + 0.05) * a + rr.uniform(-0.45, 0.30) * min(1, a)
            thr = math.radians(th + 9 * math.sin(age * 2 + i))
            P = fr(np.array([rad * math.cos(thr), -2.0 - a, rad * math.sin(thr)]))
            items.append((P, u, rr.uniform(0.10, 0.24) * size * (0.45 + 0.9 * u), rr.choice([-1, 1]), rr.uniform(0, 6.28), rr.uniform(0.55, 1.0)))
        Ps = np.array([q[0] for q in items]) if items else np.zeros((0, 3))
        if len(items):
            x, y, d, v = vis(cam, z, Ps, 0.3)
            for j in np.argsort(-d):
                if not v[j]:
                    continue
                _, u, sz, sg, p0, fl = items[j]
                px = cam.fpx / d[j]
                ang = p0 + sg * age_spin(u)
                c, s_ = math.cos(ang), math.sin(ang)
                q = _CU * sz * px * np.array([1, sg])
                q = np.stack([q[:, 0] * c - q[:, 1] * s_ + x[j], (q[:, 0] * s_ + q[:, 1] * c) * 0.92 + y[j]], -1)
                al = min(1, u * 7) * (1 - u) ** 0.8 * amt
                w = np.sin(np.pi * np.clip(0.12 + 0.88 * _CS, 0, 1)) ** 0.7
                ribbon(l.c, q, 0.060 * px * w * thick * (0.7 + sz * 2), rgb("#0fa9ad"), al * 0.60 * np.ones(len(q)), blend=skia.BlendMode.kSrcOver)
                ribbon(l.c, q, 0.024 * px * w * thick * (0.7 + sz * 2), rgb("#e2fffc"), al * 1.0 * np.ones(len(q)), blend=skia.BlendMode.kSrcOver)
    return l.arr()


def age_spin(u):
    return 7.5 * u


def lay_glow(D, c, a, glow=0.6, gs=12, tint=(0.35, 1.0, 1.0)):
    """Alpha layer plus a soft halo of its own light."""
    g = screen(np.zeros_like(D), c, glow, gs, tint) - np.clip(c, 0, 1)
    return screen(alpha_over(D, c, a), np.clip(g, 0, 1) * 0.9)


# ------------------------------------------------------------------ dust
_puffs = None


def puffs():
    """Soft lit puff pictures: (rgb light 0..1, alpha)."""
    global _puffs
    if _puffs is None:
        import vol
        A, B = vol.T()
        n = 192
        yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
        rr = np.sqrt(xx ** 2 + yy ** 2)
        o = []
        for k in range(8):
            u = (np.arange(n) * 0.62 + 17 * k).astype(int) % 128
            b = cv2.resize(B[(k * 13) % 128][np.ix_(np.arange(80) + 5 * k & 127, np.arange(80) + 9 * k & 127)], (n, n), interpolation=cv2.INTER_CUBIC)
            e = 1.02 - rr + (b - 0.48) * 1.15
            a = np.clip(e / 0.55, 0, 1) ** 1.4 * np.clip((1.0 - rr) / 0.12, 0, 1)
            gy, gx = np.gradient(cv2.GaussianBlur((e + 0.5 * b).astype(np.float32), (0, 0), 3))
            li = np.clip(0.62 + 16 * (-gy * 0.75 - gx * -0.55), 0.25, 1.25)
            o.append((li.astype(np.float32), a.astype(np.float32)))
        _puffs = o
    return _puffs


def dust(D, cam, z, items, color=(0.93, 0.80, 0.66), dark=(0.52, 0.42, 0.40)):
    """items: (world point, radius m, alpha, picture number, spin deg)."""
    H, W = z.shape
    c1, c0 = np.array(color, np.float32), np.array(dark, np.float32)
    it = sorted(items, key=lambda q: -float((np.asarray(q[0]) - cam.loc) @ cam.f))
    for P, r, al, k, sp in it:
        x, y, d = cam.project(np.asarray(P, float))
        d = float(d)
        if d < 0.4 or al < 0.01:
            continue
        u = min(1.0, max(0.0, (d - 1.2 - r) / (1.3 + r)))          # never a veil right in front of the lens
        al *= u * u * (3 - 2 * u)
        R = r * cam.fpx / d
        if al < 0.01 or R < 2 or x < -R or x > W + R or y < -R or y > H + R:
            continue
        S = int(min(2 * R, 1400))
        li, a = puffs()[k % 8]
        M = cv2.getRotationMatrix2D((96, 96), sp, S / 192.0); M[:, 2] += S / 2 - 96
        l2, a2 = cv2.warpAffine(li, M, (S, S), flags=cv2.INTER_LINEAR, borderValue=0.6), cv2.warpAffine(a, M, (S, S), flags=cv2.INTER_LINEAR)
        X0, Y0 = int(x - S / 2), int(y - S / 2)
        a0, b0, a1, b1 = max(0, X0), max(0, Y0), min(W, X0 + S), min(H, Y0 + S)
        if a1 <= a0 or b1 <= b0:
            continue
        l2, a2 = l2[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0], a2[b0 - Y0:b1 - Y0, a0 - X0:a1 - X0]
        soft = np.clip((z[b0:b1, a0:a1] - (d - r * 0.6)) / (r * 0.9), 0, 1)
        q = (a2 * soft * al)[..., None]
        D[b0:b1, a0:a1] = D[b0:b1, a0:a1] * (1 - q) + (c0 + (c1 - c0) * l2[..., None]) * q
    return D


def ground_dust(t, t0, src, dirn, n=46, speed=11.0, life=1.7, width=5.0, size=(0.5, 2.3), rise=1.1, seed=2, alpha=0.34):
    """Rolling dust driven along the ground from src in direction dirn."""
    r = np.random.default_rng(seed)
    dirn = np.asarray(dirn, float) / np.linalg.norm(dirn); side = np.array([-dirn[1], dirn[0], 0])
    o = []
    for i in range(n):
        b, w = r.uniform(0, life), r.uniform(-1, 1)
        k = math.floor((t - t0 - b) / life)
        if k < 0:
            continue
        age = t - t0 - b - k * life
        u = age / life
        q = np.random.default_rng(seed * 77 + i * 13 + k)
        a = speed * q.uniform(0.6, 1.2) * (1 - math.exp(-1.4 * age)) / 1.4
        rad = size[0] + (size[1] - size[0]) * u ** 0.7 * q.uniform(0.7, 1.2)
        P = np.asarray(src, float) + dirn * a + side * w * width * (0.35 + 0.65 * u) + np.array([0, 0, rad * 0.55 + rise * u * q.uniform(0.4, 1.4)])
        o.append((P, rad, alpha * min(1, u * 6) * (1 - u) ** 1.1, int(q.integers(0, 8)), float(q.uniform(0, 360) + 60 * u)))
    return o


# ------------------------------------------------------------------ spray thrown off the wave
class Spray:
    """Glowing drops flung off a breaking wave. waves = [(time, how many, strength)] at the wall."""

    def __init__(self, waves, centre, seed=4, back=3.2, g=6.5):
        r = np.random.default_rng(seed)
        T, P, V, L, S = [], [], [], [], []
        for t0, n, k in waves:
            for i in range(n):
                th = r.uniform(-0.5, math.pi + 0.5); rad = r.uniform(1.2, 3.4) * k ** 0.5
                e = np.array([math.cos(th), 0, math.sin(th)])
                T.append(t0 + r.uniform(0, 0.42)); P.append(np.asarray(centre, float) + e * rad + [0, r.uniform(0.0, 0.5), 0])
                V.append((e * r.uniform(3.0, 8.5) + np.array([0, r.uniform(0.3, 1.0) * back, r.uniform(0.5, 2.5)])) * k); L.append(r.uniform(0.45, 1.15)); S.append(r.uniform(0.35, 1.0) ** 2)
        self.T, self.P, self.V, self.L, self.S = map(np.array, (T, P, V, L, S)); self.g = g

    def draw(self, cam, z, t, dt=0.050, w=0.15):
        age = t - self.T
        l = Lay(cam)
        for i in np.nonzero((age > 0) & (age < self.L))[0]:
            u = age[i] / self.L[i]
            q = np.array([max(0, age[i] - dt), age[i]])[:, None]
            X_ = self.P[i] + self.V[i] * q + np.array([0, 0, -self.g]) * q * q / 2
            X_[:, 2] = np.maximum(X_[:, 2], 0.03)
            x, y, d, v = vis(cam, z, X_, 0.3)
            if v[-1] == 0:
                continue
            r = max(1.0, 0.5 * w * self.S[i] * cam.fpx / d[1] * (1 - 0.55 * u)); al = min(1.0, 2.4 * (1 - u))
            dx, dy = float(x[0] - x[1]), float(y[0] - y[1]); L = math.hypot(dx, dy) + 1e-6
            n = (-dy / L * r, dx / L * r)
            def drop(k, c, a_):
                p = skia.Path()
                p.moveTo(float(x[1]) + n[0] * k, float(y[1]) + n[1] * k); p.lineTo(float(x[0]), float(y[0])); p.lineTo(float(x[1]) - n[0] * k, float(y[1]) - n[1] * k); p.close()
                l.c.drawPath(p, paint(c, a_)); l.c.drawCircle(float(x[1]), float(y[1]), r * k, paint(c, a_))
            drop(1.0, rgb("#ff4d12"), al); drop(0.62, rgb("#ffb04a") if u < 0.6 else rgb("#ff8a30"), al); l.c.drawCircle(float(x[1]) - r * 0.2, float(y[1]) - r * 0.25, r * 0.26, paint(rgb("#fff3cf"), al * (1 - u)))
        return l.arr()
