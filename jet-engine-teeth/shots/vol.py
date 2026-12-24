"""Ray-marched gas: engine blasts, the wave against the wall, golden clouds. Runs on the CPU at half size."""
import math
import os
import sys

import cv2
import numba as nb
import numpy as np

sys.path.insert(0, "/home/claude/jet/comp")
from warp import pack

NN = 128
F = "/home/claude/jet/comp/noise128.npy"


def noise():
    """Two tileable 3D fields: soft fractal noise and puffy cell noise, both 0..1."""
    if os.path.exists(F):
        return np.load(F)
    from scipy.spatial import cKDTree
    r = np.random.default_rng(4)
    k = np.fft.fftfreq(NN) * NN
    KX, KY, KZ = np.meshgrid(k, k, k, indexing="ij")
    K = np.sqrt(KX ** 2 + KY ** 2 + KZ ** 2); K[0, 0, 0] = 1
    sp = np.where((K >= 3) & (K < 60), K ** (-1.5 - 1.15), 0)
    g = np.fft.ifftn(np.fft.fftn(r.normal(size=(NN,) * 3)) * sp).real
    g = (g - g.mean()) / g.std()
    A = np.clip(0.5 + 0.19 * g, 0, 1).astype(np.float32)
    B = np.zeros((NN,) * 3, np.float32)
    q = np.stack(np.meshgrid(*[np.arange(NN) / NN] * 3, indexing="ij"), -1).reshape(-1, 3)
    for n, w in ((5, 0.60), (11, 0.27), (23, 0.13)):
        c = (np.stack(np.meshgrid(*[np.arange(n)] * 3, indexing="ij"), -1).reshape(-1, 3) + r.uniform(0.05, 0.95, (n ** 3, 3))) / n
        d, _ = cKDTree(c % 1.0, boxsize=1.0).query(q, workers=2)
        d = 1 - np.clip(d * n / 0.95, 0, 1)
        B += w * d.reshape((NN,) * 3).astype(np.float32)
    B = (B - B.min()) / (B.max() - B.min())
    T = np.stack([A, B]).astype(np.float32)
    np.save(F, T)
    return T


_T = None


def T():
    global _T
    if _T is None:
        _T = np.ascontiguousarray(noise())
    return _T


@nb.njit(fastmath=True, inline="always")
def smp(V, x, y, z):
    x = (x - math.floor(x)) * NN; y = (y - math.floor(y)) * NN; z = (z - math.floor(z)) * NN
    i, j, k = int(x), int(y), int(z)
    fx, fy, fz = x - i, y - j, z - k
    i &= 127; j &= 127; k &= 127
    a, b, c = (i + 1) & 127, (j + 1) & 127, (k + 1) & 127
    v0 = (V[i, j, k] * (1 - fz) + V[i, j, c] * fz) * (1 - fy) + (V[i, b, k] * (1 - fz) + V[i, b, c] * fz) * fy
    v1 = (V[a, j, k] * (1 - fz) + V[a, j, c] * fz) * (1 - fy) + (V[a, b, k] * (1 - fz) + V[a, b, c] * fz) * fy
    return v0 * (1 - fx) + v1 * fx


@nb.njit(fastmath=True, inline="always")
def sst(x):
    x = 0.0 if x < 0 else (1.0 if x > 1 else x)
    return x * x * (3 - 2 * x)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _blast(Z, C, V, N0, R3, t, p, ramp, sc, n):
    """Jet along local -y from the ring. p: 0 length, 1 radius, 2 spread, 3 billow, 4 speed, 5 density, 6 heat falloff,
    7 front distance, 8 wall distance (<=0 none), 9 splash radius, 10 glow, 11 ground z, 12 softness, 13 jag, 14 smoke light"""
    h, w = Z.shape
    out = np.zeros((h, w, 4), np.float32)
    A, B = V[0], V[1]
    nr = ramp.shape[0] - 1
    for y in nb.prange(h):
        for x in range(w):
            sx, sy = (x + 0.5) * sc, (y + 0.5) * sc
            rx, ry = (sx - C[13]) / C[12], -(sy - C[14]) / C[12]
            dx = C[9] + rx * C[3] + ry * C[6]; dy = C[10] + rx * C[4] + ry * C[7]; dz = C[11] + rx * C[5] + ry * C[8]
            # into engine axes (rotation about z only)
            ox, oy, oz = C[0] - N0[0], C[1] - N0[1], C[2] - N0[2]
            lx, ly, lz = ox * R3[0] + oy * R3[1], -ox * R3[1] + oy * R3[0], oz
            ex, ey, ez = dx * R3[0] + dy * R3[1], -dx * R3[1] + dy * R3[0], dz
            ln = math.sqrt(ex * ex + ey * ey + ez * ez)
            # bounding cylinder about the axis, capped at both ends
            Rm = p[1] + p[2] * p[0] + p[3] * 1.6 + (p[9] * 1.35 if p[8] > 0 else 0.0)
            qa = ex * ex + ez * ez; qb = lx * ex + lz * ez; qc = lx * lx + lz * lz - Rm * Rm
            ds = qb * qb - qa * qc
            if ds <= 0:
                continue
            ds = math.sqrt(ds)
            t0, t1 = (-qb - ds) / qa, (-qb + ds) / qa
            y0, y1 = -1.50, -1.50 - p[0]
            if abs(ey) > 1e-6:
                a, b = (y0 - ly) / ey, (y1 - ly) / ey
                if a > b:
                    a, b = b, a
                t0 = max(t0, a); t1 = min(t1, b)
            elif ly > y0 or ly < y1:
                continue
            t0 = max(t0, 0.05); t1 = min(t1, Z[y, x])
            if t1 <= t0:
                continue
            jt = 52.9829189 * ((0.06711056 * x + 0.00583715 * y) % 1.0) % 1.0
            st = (t1 - t0) / n
            tr = 1.0; r = g = b_ = 0.0
            for i in range(n):
                s = t0 + (i + jt) * st
                px, py, pz = lx + ex * s, ly + ey * s, lz + ez * s
                if pz + N0[2] < p[11]:
                    continue
                a = -1.50 - py
                rr = math.sqrt(px * px + pz * pz)
                ad = a - p[4] * t
                n1 = smp(B, ad * 0.115, px * 0.14 + 0.3, pz * 0.14 + 0.05 * t)
                n2 = smp(A, ad * 0.26 + 0.4, px * 0.30, pz * 0.30 - 0.11 * t)
                grow = p[3] * (0.12 + min(1.0, a / 7.0))
                bil = grow * (1.9 * (n1 - 0.42) + p[13] * (abs(n2 - 0.5) * 2.0 - 0.28))
                Rj = p[1] + p[2] * a + bil
                fr = p[7]
                if a > fr + 0.6 * (n1 - 0.3) * 3.0:
                    if p[8] <= 0 or a > p[8] + 0.4:
                        continue
                body = 1.0
                if p[8] > 0:
                    # flares out where it meets the wall, like surf climbing a sea wall
                    q = (a - p[8])
                    if q > 0.15 + 0.5 * n2:
                        continue
                    e = math.exp(q * 0.75)
                    ang = math.atan2(pz, px)
                    lob = 0.72 + 0.55 * smp(A, ang * 0.55 + 0.13, 0.31 + 0.05 * t, 0.7)
                    Rj += p[9] * e * lob * (0.65 + 0.7 * n1)
                d = (Rj - rr) / p[12]
                if d <= 0:
                    continue
                d = min(1.0, d)
                fade = sst((p[0] - a) / (p[0] * 0.45)) if p[8] <= 0 else 1.0
                den = d * p[5] * fade * (0.35 + 1.3 * n1)
                if den <= 0.001:
                    continue
                k = rr / max(0.3, Rj)
                heat = math.exp(-a / p[6]) * (1.15 - 0.75 * k * k) + 0.55 * (n2 - 0.45) + 0.12
                if p[8] > 0:
                    # bright foamy crests at the leading edge
                    heat += 0.55 * math.exp(-((a - p[8] + 0.3) / 0.8) ** 2) * (1.0 - d * 0.6) * min(1.0, p[9] / 2.0)
                heat = 0.0 if heat < 0 else (1.0 if heat > 1 else heat)
                f = heat * nr; j = int(f)
                if j >= nr:
                    j = nr - 1
                f -= j
                # cheap self-shadow: lighter toward the sun side and the top edge
                sh = 0.55 + p[14] * (0.5 * pz / max(0.5, Rj) + 0.5) * 0.9
                em = p[10] * (0.35 + 1.4 * heat * heat)
                al = 1 - math.exp(-den * st * ln)
                wgt = tr * al
                r += wgt * (ramp[j, 0] * (1 - f) + ramp[j + 1, 0] * f) * (em + sh)
                g += wgt * (ramp[j, 1] * (1 - f) + ramp[j + 1, 1] * f) * (em + sh)
                b_ += wgt * (ramp[j, 2] * (1 - f) + ramp[j + 1, 2] * f) * (em + sh)
                tr *= 1 - al
                if tr < 0.02:
                    break
            out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = r, g, b_, 1 - tr
    return out


def ramp(*stops):
    """[(pos, '#hex', gain)] -> 64 linear colours."""
    xs = [s[0] for s in stops]
    cs = np.array([[((int(s[1][i:i + 2], 16) / 255) ** 2.2) * s[2] for i in (1, 3, 5)] for s in stops])
    q = np.linspace(0, 1, 64)
    return np.stack([np.interp(q, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)


ANGRY = ramp((0.0, "#3a1210", 0.8), (0.18, "#8a1f12", 1.0), (0.40, "#e2401a", 1.2), (0.62, "#ff7a22", 1.5), (0.82, "#ffb545", 2.0), (1.0, "#fff0c0", 3.0))
FURY = ramp((0.0, "#3a0c0c", 0.8), (0.20, "#8c1a10", 1.0), (0.44, "#e23a16", 1.15), (0.68, "#ff6a1e", 1.35), (0.88, "#ffa23c", 1.7), (1.0, "#ffe2a0", 2.4))
GENTLE = ramp((0.0, "#2a8d98", 0.7), (0.35, "#4fc3c9", 0.9), (0.7, "#a8ecec", 1.2), (1.0, "#f4ffff", 1.8))
CELLRED = ramp((0.0, "#5a2413", 0.6), (0.25, "#c4481c", 0.9), (0.5, "#ff8a35", 1.3), (0.8, "#ffd07a", 2.0), (1.0, "#fff6da", 3.0))


def blast(cam, z, pos, rot, t, rmp=None, length=26.0, radius=1.36, spread=0.085, billow=1.0, speed=16.0, dens=1.5, heat=7.0, front=1e3, wall=0.0, splash=0.0, glow=1.0, ground=0.0, soft=0.45, jag=0.55, light=0.9,
          half=2, n=34):
    """Returns premultiplied linear colour and alpha, full size."""
    H, W = z.shape
    h, w = H // half, W // half
    zz = cv2.resize(z, (w, h), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    p = np.array([length, radius, spread, billow, speed, dens, heat, front, wall, splash, glow, ground, soft, jag, light], np.float64)
    a = math.radians(rot)
    o = _blast(zz, pack(cam), T(), np.asarray(pos, np.float64), np.array([math.cos(a), math.sin(a)]), float(t), p, rmp if rmp is not None else ANGRY, float(half), n)
    o = cv2.GaussianBlur(o, (0, 0), 0.8)
    o = cv2.resize(o, (W, H), interpolation=cv2.INTER_LINEAR)
    return o[..., :3], o[..., 3]


class Mirror:
    """The same camera seen through a mirror lying on the floor (z = 0)."""

    def __init__(self, c):
        m = np.array([1.0, 1.0, -1.0])
        self.loc, self.r, self.u, self.f = c.loc * m, c.r * m, c.u * m, c.f * m
        self.fpx, self.cx, self.cy, self.W, self.H = c.fpx, c.cx, c.cy, c.W, c.H


def floor_glow(L, cam, P, amt, rough, far=40.0, tint=(1, 1, 1), **kw):
    """Reflection of a blast in a polished floor."""
    fl = np.clip(1 - np.abs(P[..., 2]) / 0.03, 0, 1).astype(np.float32)
    c, a = blast(Mirror(cam), np.where(fl > 0, far, 0.0).astype(np.float32), half=4, **kw)
    c = cv2.GaussianBlur(c, (0, 0), sigmaX=rough * 0.6, sigmaY=rough * 2.2)
    return L + c * (fl * amt)[..., None] * (0.35 + 0.65 * np.array(tint, np.float32))


def put(L, rgb, a, k=1.0):
    return L * (1 - np.clip(a * k, 0, 1))[..., None] + rgb * k


# ------------------------------------------------------------------ the wave against the wall of still air
@nb.njit(parallel=True, fastmath=True, cache=True)
def _wave(Z, C, V, N0, t, p, ramp, sc, n):
    """The same jet, plus the calm blue air it runs into. Engine points down -y, not turned.
    p: 0 wall distance, 1 radius, 2 billow, 3 speed, 4 density, 5 front, 6 splash, 7 glow, 8 seconds since the hit (<0 not yet),
    9 still air strength, 10 half width of the air, 11 height of the air, 12 depth of the air, 13 curl back"""
    h, w = Z.shape
    out = np.zeros((h, w, 4), np.float32)
    A, B = V[0], V[1]
    nr = ramp.shape[0] - 1
    W_, HW, HT, DP = p[0], p[10], p[11], p[12]
    q = p[8]
    for y in nb.prange(h):
        for x in range(w):
            rx, ry = ((x + 0.5) * sc - C[13]) / C[12], -((y + 0.5) * sc - C[14]) / C[12]
            dx = C[9] + rx * C[3] + ry * C[6]; dy = C[10] + rx * C[4] + ry * C[7]; dz = C[11] + rx * C[5] + ry * C[8]
            ox, oy, oz = C[0] - N0[0], C[1] - N0[1], C[2]
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            # box round everything: x +-HW, y from the ring to the back of the air, z from the ground up
            t0, t1 = 0.05, float(Z[y, x])
            for (o, d, lo, hi) in ((ox, dx, -HW - 1.5, HW + 1.5), (oy, dy, -1.5 - W_ - DP, -1.5), (oz, dz, 0.0, HT + 3.0)):
                if abs(d) < 1e-6:
                    if o < lo or o > hi:
                        t1 = -1.0
                    continue
                a, b = (lo - o) / d, (hi - o) / d
                if a > b:
                    a, b = b, a
                t0 = max(t0, a); t1 = min(t1, b)
            if t1 <= t0:
                continue
            jt = 52.9829189 * ((0.06711056 * x + 0.00583715 * y) % 1.0) % 1.0
            st = (t1 - t0) / n
            tr = 1.0; r = g = b_ = 0.0
            for i in range(n):
                s = t0 + (i + jt) * st
                px, py, gz = ox + dx * s, oy + dy * s, oz + dz * s
                pz = gz - N0[2]
                a = -1.5 - py
                rr = math.sqrt(px * px + pz * pz)
                face = a - W_ - 0.35 * (smp(A, px * 0.05 + 0.2, gz * 0.05, 0.03 * t) - 0.5) * 2.0
                if face > 0:
                    # ------------------------------ calm air: level layers, bent by the knock
                    ed = min(1.0, (HW - abs(px)) / 2.6) if abs(px) < HW else 0.0
                    ed *= min(1.0, max(0.0, (HT - gz) / 3.0)) * sst((DP - face) / (DP * 0.8))
                    if ed <= 0.002:
                        continue
                    dist = math.sqrt(face * face * 0.6 + rr * rr)
                    bend = 0.0; ring = 0.0
                    if q > 0:
                        c_ = 7.0 * q
                        for m in range(3):
                            u = (dist - c_ + 1.7 * m) / 0.55
                            ring += math.exp(-u * u) * (1.0 - 0.27 * m)
                        ring *= math.exp(-q * 0.55) / (1.0 + 0.10 * c_)
                        bend = 0.35 * ring
                    lay_ = smp(A, face * 0.035 + 0.02 * t, px * 0.05 + 0.4, (gz + bend) * 0.42)
                    fine = smp(A, face * 0.05 + 0.03 * t, px * 0.11, (gz + bend) * 1.3 + 0.5)
                    li = max(0.0, lay_ - 0.47) * 3.0 + max(0.0, fine - 0.55) * 2.2
                    skin = math.exp(-face * face * 9.0)
                    den = p[9] * ed * (0.085 + 0.13 * li + 0.30 * ring + skin * (0.35 + 0.8 * ring))
                    al = 1 - math.exp(-den * st * ln)
                    wgt = tr * al
                    k = min(1.0, 0.8 * li + 1.1 * ring + 0.20 * skin)
                    r += wgt * (0.05 + 0.80 * k); g += wgt * (0.27 + 0.95 * k); b_ += wgt * (0.86 + 0.90 * k)
                    tr *= 1 - al
                else:
                    ad = a - p[3] * t
                    n1 = smp(B, ad * 0.115, px * 0.14 + 0.3, pz * 0.14 + 0.05 * t)
                    n2 = smp(A, ad * 0.26 + 0.4, px * 0.30, pz * 0.30 - 0.11 * t)
                    grow = p[2] * (0.12 + min(1.0, a / 7.0))
                    Rj = p[1] + 0.085 * a + grow * (1.9 * (n1 - 0.42) + 0.75 * (abs(n2 - 0.5) * 2.0 - 0.28))
                    fr = p[5]
                    if a > fr + 1.8 * (n1 - 0.3):
                        continue
                    crest = 0.0
                    if p[6] > 0:
                        # surf climbing the sea wall: a thin sheet running out along the face, with fingers and a lip that curls back
                        ang = math.atan2(pz, px)
                        lob = 0.55 + 0.95 * smp(A, ang * 0.80 + 0.13, 0.31 + 0.10 * t, 0.7) + 0.35 * (smp(A, ang * 2.6, 0.55 * t, 0.2) - 0.5)
                        up = 1.0 + 0.35 * max(0.0, math.sin(ang))
                        reach = p[6] * lob * up
                        x_ = (rr - 1.2) / max(0.4, reach)                       # 0 at the core, 1 at the tip of a finger
                        thick = 0.55 + 1.35 * math.exp(-((x_ - 0.86) / 0.22) ** 2) * p[13] + 1.8 * math.exp(-x_ * x_ * 7.0)
                        e = (-face) / thick
                        if x_ < 1.0 + 0.25 * (n1 - 0.4) and e < 1.3:
                            crest = max(0.0, 1.0 - e / (0.45 + 1.0 * n1)) * min(1.0, max(0.0, (1.08 - x_) * 4.0))
                    d = (Rj - rr) / 0.45
                    d = 0.0 if d < 0 else (1.0 if d > 1 else d)
                    if d <= 0 and crest <= 0.02:
                        continue
                    dm = max(d, crest)
                    den = dm * p[4] * (0.35 + 1.3 * n1)
                    k = min(1.2, rr / max(0.3, Rj))
                    heat = 0.95 * math.exp(-a / 7.5) * (1.10 - 0.85 * k * k) + 0.75 * (n2 - 0.47) + 0.75 * (n1 - 0.45) + 0.10
                    if crest > d:
                        heat = 0.24 + 0.85 * (n1 - 0.42) + 0.60 * (n2 - 0.46) + 0.10 * math.exp(-e * 2.2) + 0.30 * math.exp(-((x_ - 0.98) / 0.15) ** 2)
                    elif p[6] > 0:
                        heat += 0.22 * math.exp(-(face / 0.9) ** 2) * min(1.0, p[6] / 2.0)
                    heat = 0.0 if heat < 0 else (1.0 if heat > 1 else heat)
                    f = heat * nr; j = int(f)
                    if j >= nr:
                        j = nr - 1
                    f -= j
                    sh = 0.55 + 0.72 * (0.5 * pz / max(0.5, Rj + p[6] * 0.5) + 0.5)
                    em = p[7] * (0.35 + 1.4 * heat * heat)
                    al = 1 - math.exp(-den * st * ln)
                    wgt = tr * al
                    r += wgt * (ramp[j, 0] * (1 - f) + ramp[j + 1, 0] * f) * (em + sh)
                    g += wgt * (ramp[j, 1] * (1 - f) + ramp[j + 1, 1] * f) * (em + sh)
                    b_ += wgt * (ramp[j, 2] * (1 - f) + ramp[j + 1, 2] * f) * (em + sh)
                    tr *= 1 - al
                if tr < 0.02:
                    break
            out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = r, g, b_, 1 - tr
    return out


def wave(cam, z, pos, t, wall=8.4, front=1e3, splash=0.0, since=-1.0, air=1.0, radius=1.34, billow=1.0, speed=17.0, dens=1.3, glow=0.55, hw=7.5, ht=9.5, dp=10.0, curl=1.0, half=2, n=64):
    H, W = z.shape
    h, w = H // half, W // half
    zz = cv2.resize(z, (w, h), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    p = np.array([wall, radius, billow, speed, dens, front, splash, glow, since, air, hw, ht, dp, curl], np.float64)
    o = _wave(zz, pack(cam), T(), np.asarray(pos, np.float64), float(t), p, FURY, float(half), n)
    o = cv2.GaussianBlur(o, (0, 0), 0.8)
    o = cv2.resize(o, (W, H), interpolation=cv2.INTER_LINEAR)
    return o[..., :3], o[..., 3]
