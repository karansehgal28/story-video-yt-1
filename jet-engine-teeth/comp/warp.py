"""Turns a few rendered key plates (colour + depth) into every in-between frame by moving the pixels in 3D."""
import math
import os

import cv2
import numba as nb
import numpy as np

NT = max(1, min(4, os.cpu_count() or 4))


def pack(cam, off=(0, 0, 0)):
    """Camera as a flat float array. off = how far the layer has moved since its key was rendered."""
    l = cam.loc - np.asarray(off, float)
    return np.array([*l, *cam.r, *cam.u, *cam.f, cam.fpx, cam.cx, cam.cy], np.float64)


@nb.njit(parallel=True, fastmath=True, cache=True)
def _splat(z, S, D, W, H, far):
    h, w = z.shape
    bufs = np.full((NT, H, W), np.float32(far), np.float32)
    for q in nb.prange(NT):
        b = bufs[q]
        for y in range(q * h // NT, (q + 1) * h // NT):
            ry = -(y + 0.5 - S[14]) / S[12]
            for x in range(w):
                d = z[y, x]
                if d >= far:
                    continue
                rx = (x + 0.5 - S[13]) / S[12]
                px = S[0] + d * (S[9] + rx * S[3] + ry * S[6]) - D[0]
                py = S[1] + d * (S[10] + rx * S[4] + ry * S[7]) - D[1]
                pz = S[2] + d * (S[11] + rx * S[5] + ry * S[8]) - D[2]
                zz = px * D[9] + py * D[10] + pz * D[11]
                if zz < 0.05:
                    continue
                if zz > 0.999 * far:            # sky: a turned camera must not push it out of range
                    zz = 0.999 * far
                k = D[12] / zz
                u = D[13] + k * (px * D[3] + py * D[4] + pz * D[5])
                v = D[14] - k * (px * D[6] + py * D[7] + pz * D[8])
                r = 0.5 * (k * d / S[12]) + 0.30
                if r > 6.0:
                    r = 6.0
                x0, x1 = int(math.ceil(u - r - 0.5)), int(math.floor(u + r - 0.5))
                y0, y1 = int(math.ceil(v - r - 0.5)), int(math.floor(v + r - 0.5))
                if x1 < 0 or y1 < 0 or x0 >= W or y0 >= H:
                    continue
                if x0 < 0: x0 = 0
                if y0 < 0: y0 = 0
                if x1 >= W: x1 = W - 1
                if y1 >= H: y1 = H - 1
                for j in range(y0, y1 + 1):
                    for i in range(x0, x1 + 1):
                        if zz < b[j, i]:
                            b[j, i] = zz
    out = np.empty((H, W), np.float32)
    for j in nb.prange(H):
        for i in range(W):
            m = bufs[0, j, i]
            for q in range(1, NT):
                if bufs[q, j, i] < m:
                    m = bufs[q, j, i]
            out[j, i] = m
    return out


@nb.njit(parallel=True, fastmath=True, cache=True)
def _gather(C, zk, zmin, zF, zFmin, S, D, tol, far):
    """Backward sampling with a Catmull-Rom filter. Returns colour and a validity weight."""
    H, W = zF.shape
    h, w, nc = C.shape
    out = np.zeros((H, W, nc), np.float32)
    val = np.zeros((H, W), np.float32)
    for y in nb.prange(H):
        ry = -(y + 0.5 - D[14]) / D[12]
        wx = np.empty(4); wy = np.empty(4); acc = np.empty(nc)
        for x in range(W):
            d = zF[y, x]
            rx = (x + 0.5 - D[13]) / D[12]
            if d >= far:
                d = far
            px = D[0] + d * (D[9] + rx * D[3] + ry * D[6]) - S[0]
            py = D[1] + d * (D[10] + rx * D[4] + ry * D[7]) - S[1]
            pz = D[2] + d * (D[11] + rx * D[5] + ry * D[8]) - S[2]
            ze = px * S[9] + py * S[10] + pz * S[11]
            if ze < 0.03:
                continue
            k = S[12] / ze
            u = S[13] + k * (px * S[3] + py * S[4] + pz * S[5]) - 0.5
            v = S[14] - k * (px * S[6] + py * S[7] + pz * S[8]) - 0.5
            if u < -0.5 or v < -0.5 or u > w - 0.5 or v > h - 0.5:
                continue
            iu, iv = int(round(u)), int(round(v))
            iu = min(max(iu, 0), w - 1); iv = min(max(iv, 0), h - 1)
            zs = zk[iv, iu]
            q = 1.0
            if zs < ze * (1 - tol) - 0.02 and zs < 0.9 * far:
                q = 0.0
            elif zmin[iv, iu] < min(ze, far) * (1 - tol) - 0.02 and zmin[iv, iu] < 0.9 * far and zFmin[y, x] >= d * (1 - tol) - 0.02:
                q = 0.0006                      # edge pixels carry a bit of the thing in front: last choice
            # fade near the border of the key
            e = min(min(u + 0.5, v + 0.5), min(w - 0.5 - u, h - 0.5 - v))
            m = 0.11 * w
            if e < m:
                e = max(0.0, e / m)
                q *= max(0.02, e * e * (3 - 2 * e))
            if q <= 0.0:
                continue
            x0, y0 = int(math.floor(u)), int(math.floor(v))
            fx, fy = u - x0, v - y0
            for (f, W4) in ((fx, wx), (fy, wy)):
                W4[0] = f * (-0.5 + f * (1.0 - 0.5 * f))
                W4[1] = 1.0 + f * f * (-2.5 + 1.5 * f)
                W4[2] = f * (0.5 + f * (2.0 - 1.5 * f))
                W4[3] = f * f * (-0.5 + 0.5 * f)
            for c in range(nc):
                acc[c] = 0.0
            for j in range(4):
                yy = min(max(y0 - 1 + j, 0), h - 1)
                for i in range(4):
                    xx = min(max(x0 - 1 + i, 0), w - 1)
                    ww = wx[i] * wy[j]
                    for c in range(nc):
                        acc[c] += ww * C[yy, xx, c]
            for c in range(nc):
                a = acc[c]
                out[y, x, c] = a if a > 0 else 0.0
            val[y, x] = q
    return out, val


@nb.njit(parallel=True, fastmath=True, cache=True)
def _runs(z, far):
    """Holes take the depth of whatever lies farther back at their two ends, along the shorter way across."""
    H, W = z.shape
    out = z.copy()
    best = np.full((H, W), np.int32(1 << 30), np.int32)
    for y in nb.prange(H):
        x = 0
        while x < W:
            if z[y, x] < far:
                x += 1
                continue
            a = x
            while x < W and z[y, x] >= far:
                x += 1
            l = z[y, a - 1] if a > 0 else np.float32(-1)
            r = z[y, x] if x < W else np.float32(-1)
            v = max(l, r)
            n = x - a if a > 0 and x < W else 4 * (x - a)
            if v > 0:
                for q in range(a, x):
                    out[y, q] = v; best[y, q] = n
    for x in nb.prange(W):
        y = 0
        while y < H:
            if z[y, x] < far:
                y += 1
                continue
            a = y
            while y < H and z[y, x] >= far:
                y += 1
            l = z[a - 1, x] if a > 0 else np.float32(-1)
            r = z[y, x] if y < H else np.float32(-1)
            v = max(l, r)
            n = y - a if a > 0 and y < H else 4 * (y - a)
            if v > 0:
                for q in range(a, y):
                    if n < best[q, x]:
                        out[q, x] = v; best[q, x] = n
    return out


def _fill_depth(z, far):
    """Close holes with what is behind, because that is what gets uncovered."""
    if not (z >= far).any():
        return z
    out = _runs(z, np.float32(far))
    bad = out >= far
    if bad.any():
        out[bad] = np.median(z[z < far]) if (z < far).any() else far
    return out


def _pushpull(L, src):
    """Spread the colours of the src pixels over everything else."""
    a, b = L * src[..., None], src.astype(np.float32)
    pyr = []
    while min(a.shape[:2]) > 8:
        pyr.append((a, b))
        a = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
        b = cv2.resize(b, (b.shape[1] // 2, b.shape[0] // 2), interpolation=cv2.INTER_AREA)
    cur = np.where(b[..., None] > 1e-3, a / np.maximum(b, 1e-4)[..., None], a.sum((0, 1)) / max(float(b.sum()), 1e-4)).astype(np.float32)
    for (a, b) in reversed(pyr):
        up = cv2.resize(cur, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)
        cur = a + up * (1 - np.clip(b, 0, 1)[..., None])
    return cur


def _fill_color(L, w, z, far):
    """Fill for pixels no key could see. Sky is only filled from sky, so a wing never smears into it."""
    sky = z > 0.9 * far
    bad = np.where(sky, w < 1e-3, w < 2e-6)          # in the sky an edge pixel is no better than a hole
    if not bad.any():
        return L
    out = L.copy()
    for hole, src in ((bad & sky, ~bad & sky), (bad & ~sky, ~bad)):
        if hole.any():
            c = _pushpull(L, src if src.any() else ~bad)
            out[hole] = c[hole]
    return out


class Key:
    """One key plate, kept small (half floats) until a frame needs it."""

    def __init__(self, t, cam, C, z, off): self.v = dict(t=t, cam=cam, off=np.asarray(off, float)); self.c, self.d, self.m = np.minimum(C, 6e4).astype(np.float16), z, None

    def __getitem__(self, n):
        if n in self.v: return self.v[n]
        if self.m is None: self.m = dict(C=self.c.astype(np.float32), z=self.d, zm=cv2.erode(self.d, np.ones((5, 5), np.uint8)))
        return self.m[n]

    def close(self): self.m = None


class Keys:
    """Key plates of one shot: list of (time, Cam, colour, depth[, offset])."""

    def __init__(self, items, far=1e6, alpha=False, close=0):      # the sky must stay beyond any camera move, or its depth gets lost
        self.far, self.alpha, self.close = far, alpha, close       # close: pinholes up to this many pixels wide are shut in see-through layers
        self.k = []
        for it in sorted(items, key=lambda q: q[0]):
            t, cam, C, z = it[:4]
            off = it[4] if len(it) > 4 else (0, 0, 0)
            z = np.minimum(np.ascontiguousarray(z, np.float32), far * (1.0 if alpha else 0.999))
            C = np.ascontiguousarray(C, np.float32)
            if alpha:
                # let the solid depth bleed two pixels outward so soft edges travel with the object
                solid = C[..., 3] > 0.5
                zz = np.where(solid, z, far).astype(np.float32)
                e = cv2.erode(zz, np.ones((5, 5), np.uint8))
                z = np.where(solid, z, np.where(C[..., 3] > 0.003, e, far)).astype(np.float32)
            self.k.append(Key(t, cam, C, z, off))

    def road(self, cam, pair, tw, yaw, h, t, zg, y0):
        """The road close to the lens, taken from the same spot of the two keys as seen from a moving car: between two keys that lie
        metres apart no key sees this piece of road, but asphalt looks the same everywhere and is blurred by the speed anyway."""
        R = cam.rays()[y0:]; d = zg[y0:, :, None]; x, y = R[..., 0:1] * d, R[..., 1:2] * d; out = 0.0
        for q, w in zip(pair, tw):
            c = q["cam"]; a = yaw(q["t"]) - yaw(t); k, s = math.cos(a), math.sin(a); v = np.concatenate([x * k - y * s, x * s + y * k, np.full_like(x, h - c.loc[2])], -1).astype(np.float32); ze = np.maximum(v @ c.f.astype(np.float32), .03)
            u_, v_ = c.cx + c.fpx * (v @ c.r.astype(np.float32)) / ze - .5, c.cy - c.fpx * (v @ c.u.astype(np.float32)) / ze - .5; out = out + w * cv2.remap(q["C"], u_.astype(np.float32), v_.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return out

    def frame(self, t, cam, off=(0, 0, 0), ground=None):
        """ground = (metres, yaw(t), height): lens drives over a flat road that turns by yaw; the road nearer than that many metres is never left empty."""
        ks = self.k
        i = 0
        while i < len(ks) - 1 and ks[i + 1]["t"] <= t:
            i += 1
        pair = [ks[i]] if i == len(ks) - 1 else [ks[i], ks[i + 1]]
        if len(pair) == 2:
            u = (t - pair[0]["t"]) / max(1e-6, pair[1]["t"] - pair[0]["t"])
            u = min(max(u, 0.0), 1.0)
            u = u * u * (3 - 2 * u)
            tw = [1 - u, u]
        else:
            tw = [1.0]
        for q in ks:
            if q not in pair: q.close()
        W, H = cam.W, cam.H
        off = np.asarray(off, float)
        zs = []
        for q in pair:
            zs.append(_splat(q["z"], pack(q["cam"], q["off"]), pack(cam, off), W, H, np.float32(self.far)))
        if len(zs) == 2 and not self.alpha:
            # a surface seen edge-on by one key spreads out with gaps; where the other key cannot help, close them
            K = np.ones((9, 9), np.uint8)
            miss = [z >= self.far for z in zs]
            for a, b in ((0, 1), (1, 0)):
                if miss[b].any():
                    op = cv2.dilate(cv2.erode(zs[a], K), K)
                    zs[a] = np.where(miss[b] & (zs[a] > op * 1.3), op, zs[a]).astype(np.float32)
        # static set: both keys describe the same geometry, so keep whatever is nearest
        zF = zs[0] if len(zs) == 1 else np.minimum(zs[0], zs[1])
        if ground:
            rz = cam.rays()[..., 2]; zg = np.where(rz < -1e-3, (ground[2] - cam.loc[2]) / np.minimum(rz, -1e-3), self.far).astype(np.float32); near = zg < ground[0]; zF = np.where((zF >= self.far) & near, zg, zF).astype(np.float32)
        if not self.alpha:
            zF = _fill_depth(zF, self.far)
        elif self.close:
            K = np.ones((self.close + 1, self.close + 1), np.uint8); zc = cv2.dilate(cv2.erode(zF, K), K)
            zF = np.where((zF >= self.far) & (zc < self.far), zc, zF).astype(np.float32)
        zFm = cv2.erode(zF, np.ones((5, 5), np.uint8))
        num = den = None
        for q, w in zip(pair, tw):
            c, v = _gather(q["C"], q["z"], q["zm"], zF, zFm, pack(q["cam"], q["off"]), pack(cam, off), 0.03, np.float32(self.far))
            v = v * max(w, 0.02)
            if num is None:
                num, den = c * v[..., None], v
            else:
                num += c * v[..., None]; den += v
        L = num / np.maximum(den, 1e-6)[..., None]
        if ground and near.any():
            y0 = int(np.argmax(near.any(1))); w = np.clip((den[y0:] - .02) / .33, 0, 1); w = w * w * (3 - 2 * w); w = np.where(near[y0:] & (zF[y0:] > zg[y0:] * .97 - .02), w, 1.0)[..., None].astype(np.float32); L[y0:] = L[y0:] * w + self.road(cam, pair, tw, ground[1], ground[2], t, zg, y0) * (1 - w); den[y0:] = np.where(near[y0:], np.maximum(den[y0:], .1), den[y0:])
        if self.alpha:
            L = L * (zF < self.far)[..., None]
        else:
            L = _fill_color(L, den, zF, self.far)
        return L, zF
