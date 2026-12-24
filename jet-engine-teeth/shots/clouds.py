"""Golden cloud sea, ray-marched every frame, with the airliner laid in front."""
import math
import sys

import cv2
import numba as nb
import numpy as np

sys.path.insert(0, "/home/claude/jet/shots")
from vol import NN, T, smp, sst

SUN = np.array([0.62, 0.72, 0.36]); SUN = SUN / np.linalg.norm(SUN)       # toward the sun
SPEED = 3.4                                                             # hundreds of metres per second, cartoon fast


@nb.njit(fastmath=True, inline="always")
def dens(A, B, x, y, z, fine):
    hf = 1.5 * (smp(A, x * 0.021, y * 0.021, 0.17) - 0.5) * 2.0
    tw = smp(B, x * 0.045 + 0.3, y * 0.045, 0.61)
    hf += 5.2 * max(0.0, tw - 0.50)
    v = (hf - z) * 0.62
    if v < -0.75:
        return 0.0
    b = smp(B, x * 0.115, y * 0.115, z * 0.135)
    d = v + (b - 0.44) * 1.75
    if d <= -0.12:
        return 0.0
    if fine:
        d -= 0.42 * (1.0 - smp(B, x * 0.47, y * 0.47 + 0.2, z * 0.50)) - 0.17
        d -= 0.16 * (1.0 - smp(A, x * 1.3, y * 1.3, z * 1.3)) - 0.06
    return 0.0 if d < 0 else min(1.0, d * 2.6)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _march(O, F, Rr, U, fpx, W, H, sc, V, S):
    h, w = H // sc, W // sc
    out = np.zeros((h, w, 3), np.float32)
    A, B = V[0], V[1]
    for j in nb.prange(h):
        for i in range(w):
            a, b = ((i + 0.5) * sc - W / 2) / fpx, -((j + 0.5) * sc - H / 2) / fpx
            dx, dy, dz = F[0] + a * Rr[0] + b * U[0], F[1] + a * Rr[1] + b * U[1], F[2] + a * Rr[2] + b * U[2]
            l = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= l; dy /= l; dz /= l
            cs = dx * S[0] + dy * S[1] + dz * S[2]
            # sky: peach at the horizon, blue overhead, a warm bloom toward the sun
            e = max(0.0, dz)
            k = sst(e / 0.42)
            r = 0.92 * (1 - k) + 0.045 * k; g = 0.44 * (1 - k) + 0.20 * k; q = 0.30 * (1 - k) + 0.62 * k
            k2 = math.exp(-e * 9.0); r += 0.62 * k2; g += 0.20 * k2; q -= 0.12 * k2
            gl = math.exp((cs - 1) * 7.0) * 0.9 + math.exp((cs - 1) * 45.0) * 1.6 + math.exp((cs - 1) * 900.0) * 24.0
            r += gl * 1.0; g += gl * 0.62; q += gl * 0.28
            ci = smp(A, (dx / (dz + 0.12)) * 0.05, (dy / (dz + 0.12)) * 0.13, 0.4)
            ci = sst((ci - 0.52) / 0.25) * sst(e / 0.12) * 0.35
            r += ci * 0.8; g += ci * 0.55; q += ci * 0.45
            hr, hg, hb = 1.30, 0.60, 0.26
            tr = 1.0; cr = cg = cb = 0.0; depth = 0.0; wsum = 1e-6
            top = 3.9
            if dz < -1e-4 or O[2] < top:
                t = 0.0 if O[2] < top else (top - O[2]) / dz
                jt = 52.9829189 * ((0.06711056 * i + 0.00583715 * j) % 1.0) % 1.0
                st = 0.07 + 0.012 * t
                t += st * jt
                ph = 0.55 + 0.75 * max(0.0, cs) ** 3 + 1.1 * math.exp((cs - 1) * 9.0)
                for n in range(150):
                    if t > 130.0:
                        break
                    x, y, z = O[0] + dx * t, O[1] + dy * t, O[2] + dz * t
                    if z > top + 0.1 and dz >= 0:
                        break
                    if z < -4.5:
                        break
                    d = dens(A, B, x, y, z, True)
                    if d > 0.004:
                        od = 0.0; sl = 0.0
                        for m in range(5):
                            ls = 0.10 * 1.9 ** m
                            sl += ls
                            od += dens(A, B, x + S[0] * sl, y + S[1] * sl, z + S[2] * sl, m < 2) * ls
                        li = math.exp(-od * 5.0) + 0.20 * math.exp(-od * 1.1)
                        pw = 1 - 0.62 * math.exp(-d * 5.0)
                        am = 0.34 + 0.30 * sst((z + 2.0) / 4.0)
                        lr = li * pw * ph * 3.10 + am * 0.20; lg = li * pw * ph * 1.42 + am * 0.27; lb = li * pw * ph * 0.46 + am * 0.62
                        al = 1 - math.exp(-d * st * 4.6)
                        fg = 1 - math.exp(-t / 46.0)
                        wgt = tr * al
                        cr += wgt * (lr * (1 - fg) + hr * fg); cg += wgt * (lg * (1 - fg) + hg * fg); cb += wgt * (lb * (1 - fg) + hb * fg)
                        depth += wgt * t; wsum += wgt
                        tr *= 1 - al
                        if tr < 0.015:
                            break
                        t += st
                    else:
                        t += st * 1.7
                    st = 0.07 + 0.012 * t
            if dz < 0:
                # anything unresolved far away melts into horizon haze
                r, g, q = hr, hg, hb
            out[j, i, 0] = cr + tr * r; out[j, i, 1] = cg + tr * g; out[j, i, 2] = cb + tr * q
    return out


def sky(cam, t, sc=2, z0=3.3):
    O = np.array([cam.loc[0] * 0.01 + 3.0, cam.loc[1] * 0.01 + SPEED * t, z0 + cam.loc[2] * 0.01])
    o = _march(O, cam.f, cam.r, cam.u, cam.fpx, cam.W, cam.H, sc, T(), SUN)
    o = cv2.GaussianBlur(o, (0, 0), 0.7)
    return cv2.resize(o, (cam.W, cam.H), interpolation=cv2.INTER_CUBIC)


def plate(f):
    import film
    L = np.maximum(sky(f.cam, f.t), 0).astype(np.float32)
    z = np.full(L.shape[:2], 3000.0, np.float32)
    try:
        J = film.keys("07", "J", alpha=True)
        C, zj = J.frame(f.t, f.cam, off=f.joff if hasattr(f, "joff") else (0, 0, 0))
        a = np.clip(C[..., 3:], 0, 1)
        # shaded paint picks up pure sky blue; pull it back toward the lilac of the clouds
        c = C[..., :3]
        lum = c @ np.array([0.30, 0.55, 0.15], np.float32)
        b = 0.78 * np.clip((c[..., 2] - c[..., 0]) / (c.max(-1) + 1e-4) * 1.4, 0, 1)
        c = c * (1 - b[..., None]) + (lum * b)[..., None] * np.array([1.06, 0.97, 1.10], np.float32)
        L = L * (1 - a) + c
        z = np.where(a[..., 0] > 0.5, zj, z)
    except FileNotFoundError:
        pass
    return L, z.astype(np.float32)
