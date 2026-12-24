"""Numba versions of the per-frame image steps."""
import math
import os
import sys

import cv2
import numba as nb
import numpy as np

sys.path.insert(0, "/home/claude/jet/comp")
import look

LO, HI, NL = -10.0, 6.5, 129
_lut = None


def lut():
    global _lut
    if _lut is None:
        p = "/home/claude/jet/comp/agx129.npy"
        if not os.path.exists(p):
            g = 2.0 ** (LO + (HI - LO) * np.arange(NL) / (NL - 1))
            g[0] = 0
            R, G, B = np.meshgrid(g, g, g, indexing="ij")
            im = np.stack([R, G, B], -1).reshape(NL * NL, NL, 3).astype(np.float32)
            np.save(p, look.agx(im, 0.0).reshape(NL, NL, NL, 3).astype(np.float32))
        _lut = np.load(p)
    return _lut


@nb.njit(parallel=True, fastmath=True, cache=True)
def _agx(L, T, gain):
    H, W, _ = L.shape
    out = np.empty((H, W, 3), np.float32)
    k = (NL - 1) / (HI - LO)
    for y in nb.prange(H):
        f = np.empty(3); i0 = np.empty(3, np.int64)
        for x in range(W):
            for c in range(3):
                v = L[y, x, c] * gain
                if v < 0.0009765625:
                    v = 0.0009765625
                q = (math.log2(v) - LO) * k
                if q > NL - 1.001:
                    q = NL - 1.001
                i = int(q)
                i0[c] = i; f[c] = q - i
            a, b, c_ = i0[0], i0[1], i0[2]
            fa, fb, fc = f[0], f[1], f[2]
            for c in range(3):
                v = 0.0
                v += T[a, b, c_, c] * (1 - fa) * (1 - fb) * (1 - fc)
                v += T[a + 1, b, c_, c] * fa * (1 - fb) * (1 - fc)
                v += T[a, b + 1, c_, c] * (1 - fa) * fb * (1 - fc)
                v += T[a + 1, b + 1, c_, c] * fa * fb * (1 - fc)
                v += T[a, b, c_ + 1, c] * (1 - fa) * (1 - fb) * fc
                v += T[a + 1, b, c_ + 1, c] * fa * (1 - fb) * fc
                v += T[a, b + 1, c_ + 1, c] * (1 - fa) * fb * fc
                v += T[a + 1, b + 1, c_ + 1, c] * fa * fb * fc
                out[y, x, c] = v
    return out


def agx(L, ev=0.0):
    return _agx(L.astype(np.float32), lut(), 2.0 ** ev)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _dofmix(L, B1, B2, B3, C):
    H, W, _ = L.shape
    out = np.empty((H, W, 3), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            c = C[y, x]
            if c < 1.6:
                k = c / 1.6; k = k if k > 0 else 0.0
                for q in range(3):
                    out[y, x, q] = L[y, x, q] * (1 - k) + B1[y, x, q] * k
            elif c < 4.0:
                k = (c - 1.6) / 2.4
                for q in range(3):
                    out[y, x, q] = B1[y, x, q] * (1 - k) + B2[y, x, q] * k
            else:
                k = min(1.0, (c - 4.0) / 6.0)
                for q in range(3):
                    out[y, x, q] = B2[y, x, q] * (1 - k) + B3[y, x, q] * k
    return out


def dof(L, z, focus, strength, maxr=10.0):
    """strength = px of blur at infinity (1080 wide frame)."""
    if strength <= 0:
        return L
    H, W = z.shape
    zz = cv2.resize(z, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
    c = np.clip(np.abs(1.0 - focus / np.maximum(zz, 0.05)) * strength, 0, maxr).astype(np.float32)
    c = cv2.GaussianBlur(c, (0, 0), 1.6)
    C = cv2.resize(c, (W, H), interpolation=cv2.INTER_LINEAR)
    M = np.minimum(L, 12.0)
    m = float(c.max())
    B1 = cv2.GaussianBlur(M, (0, 0), 1.6)
    h2 = cv2.resize(M, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    B2 = cv2.resize(cv2.GaussianBlur(h2, (0, 0), 2.0), (W, H), interpolation=cv2.INTER_LINEAR) if m > 1.6 else B1
    if m > 4.0:
        h4 = cv2.resize(h2, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        B3 = cv2.resize(cv2.GaussianBlur(h4, (0, 0), 2.5), (W, H), interpolation=cv2.INTER_LINEAR)
    else:
        B3 = B2
    return _dofmix(L, B1, B2, B3, C)


def bloom(L, thr=1.6, amt=0.08):
    H, W = L.shape[:2]
    s = cv2.resize(L, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    lum = s.max(-1, keepdims=True)
    b = np.minimum(s * np.clip((lum - thr) / np.maximum(lum, 1e-4), 0, 1), 14.0)
    k = H / 1920.0
    o = cv2.GaussianBlur(b, (0, 0), 1.3 * k + 0.2) + 0.8 * cv2.GaussianBlur(b, (0, 0), 3.2 * k + 0.2)
    s2 = cv2.resize(b, (W // 16, H // 16), interpolation=cv2.INTER_AREA)
    o2 = 0.65 * cv2.GaussianBlur(s2, (0, 0), 2.1 * k + 0.2) + 0.5 * cv2.GaussianBlur(s2, (0, 0), 5.6 * k + 0.2)
    o = o + cv2.resize(o2, (W // 4, H // 4), interpolation=cv2.INTER_LINEAR)
    o = cv2.resize(o, (W, H), interpolation=cv2.INTER_LINEAR)
    return L + o * amt * np.array((1.0, 0.92, 0.80), np.float32)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _mb(D, Z, A, B, amt, n):
    """Blur each pixel along its own path between camera A and camera B."""
    H, W, _ = D.shape
    out = np.empty((H, W, 3), np.float32)
    for y in nb.prange(H):
        for x in range(W):
            d = Z[y, x]
            rx, ry = (x + 0.5 - A[13]) / A[12], -(y + 0.5 - A[14]) / A[12]
            px = A[0] + d * (A[9] + rx * A[3] + ry * A[6]) - B[0]
            py = A[1] + d * (A[10] + rx * A[4] + ry * A[7]) - B[1]
            pz = A[2] + d * (A[11] + rx * A[5] + ry * A[8]) - B[2]
            zz = px * B[9] + py * B[10] + pz * B[11]
            if zz < 0.05:
                zz = 0.05
            k = B[12] / zz
            u = B[13] + k * (px * B[3] + py * B[4] + pz * B[5]) - 0.5 - x
            v = B[14] - k * (px * B[6] + py * B[7] + pz * B[8]) - 0.5 - y
            u *= amt; v *= amt
            m = math.sqrt(u * u + v * v)
            if m > 90.0:
                u *= 90.0 / m; v *= 90.0 / m; m = 90.0
            if m < 0.8:
                for c in range(3):
                    out[y, x, c] = D[y, x, c]
                continue
            N = min(n, 2 + int(m / 2.0))
            r = g = b = 0.0
            for i in range(N):
                s = (i + 0.5) / N - 0.5
                xx = min(max(x + u * s, 0.0), W - 1.001); yy = min(max(y + v * s, 0.0), H - 1.001)
                x0, y0 = int(xx), int(yy); fx, fy = xx - x0, yy - y0
                w00, w10, w01, w11 = (1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy
                r += D[y0, x0, 0] * w00 + D[y0, x0 + 1, 0] * w10 + D[y0 + 1, x0, 0] * w01 + D[y0 + 1, x0 + 1, 0] * w11
                g += D[y0, x0, 1] * w00 + D[y0, x0 + 1, 1] * w10 + D[y0 + 1, x0, 1] * w01 + D[y0 + 1, x0 + 1, 1] * w11
                b += D[y0, x0, 2] * w00 + D[y0, x0 + 1, 2] * w10 + D[y0 + 1, x0, 2] * w01 + D[y0 + 1, x0 + 1, 2] * w11
            out[y, x, 0] = r / N; out[y, x, 1] = g / N; out[y, x, 2] = b / N
    return out


def motion_blur(D, z, camA, camB, shutter=0.5, n=24):
    from warp import pack
    return _mb(np.ascontiguousarray(D, np.float32), np.minimum(z, 300.0).astype(np.float32), pack(camA), pack(camB), shutter, n)


@nb.njit(parallel=True, fastmath=True, cache=True)
def world(ox, oy, oz, R, z):
    H, W = z.shape
    P = np.empty((H, W, 3), np.float32)
    for y in nb.prange(H):
        ry = -(y + 0.5 - R[11]) / R[9]
        for x in range(W):
            rx = (x + 0.5 - R[10]) / R[9]
            d = z[y, x]
            P[y, x, 0] = ox + d * (R[6] + rx * R[0] + ry * R[3])
            P[y, x, 1] = oy + d * (R[7] + rx * R[1] + ry * R[4])
            P[y, x, 2] = oz + d * (R[8] + rx * R[2] + ry * R[5])
    return P


def world_of(cam, z):
    R = np.array([*cam.r, *cam.u, *cam.f, cam.fpx, cam.cx, cam.cy], np.float64)
    return world(float(cam.loc[0]), float(cam.loc[1]), float(cam.loc[2]), R, z.astype(np.float32))


@nb.njit(parallel=True, fastmath=True, cache=True)
def over(D, y0, x0, rgb, a, vis):
    """Premultiplied source over D, in place."""
    h, w = a.shape
    for y in nb.prange(h):
        for x in range(w):
            v = vis[y, x]
            k = 1 - a[y, x] * v
            for c in range(3):
                D[y0 + y, x0 + x, c] = D[y0 + y, x0 + x, c] * k + rgb[y, x, c] * v
