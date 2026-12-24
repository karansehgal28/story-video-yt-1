"""Linear-light image helpers: EXR loading, AgX view transform, bloom, focus blur, light shafts."""
import math
import os

import cv2
import numba as nb
import numpy as np
import OpenEXR
import PyOpenColorIO as OCIO

CFG = "/home/claude/jet/venv/lib/python3.13/site-packages/bpy/5.3/datafiles/colormanagement/config.ocio"
_proc = {}


def load(path):
    f = OpenEXR.File(path)
    ch = f.parts[0].channels if len(f.parts) == 1 else {k: v for p in f.parts for k, v in p.channels.items()}
    rgb = z = extra = None
    out = {}
    for k, v in ch.items():
        a = v.pixels
        n = k.lower()
        if a.ndim == 3 and a.shape[2] >= 3 and ("combined" in n or n in ("rgba", "rgb")):
            out["rgb"] = a[..., :3].astype(np.float32)
            if a.shape[2] == 4:
                out["a"] = a[..., 3].astype(np.float32)
        elif "depth" in n or n.endswith(".z") or n == "z":
            out["z"] = (a if a.ndim == 2 else a[..., 0]).astype(np.float32)
    if "rgb" not in out:
        g = {k.split(".")[-1].upper(): v.pixels for k, v in ch.items() if "combined" in k.lower() or k in "RGBA"}
        out["rgb"] = np.stack([g["R"], g["G"], g["B"]], -1).astype(np.float32)
        if "A" in g:
            out["a"] = g["A"].astype(np.float32)
    return out


def agx(rgb, exposure=0.0, look="AgX - Medium High Contrast"):
    """Scene-linear -> display sRGB, 0..1 float32."""
    k = look
    if k not in _proc:
        cfg = OCIO.Config.CreateFromFile(CFG)
        t = OCIO.LookTransform if False else None
        grp = OCIO.DisplayViewTransform(src="Linear Rec.709", display="sRGB", view="AgX", looksBypass=False)
        lv = OCIO.LegacyViewingPipeline()
        lv.setDisplayViewTransform(grp)
        if look:
            lv.setLooksOverrideEnabled(True)
            lv.setLooksOverride(look)
        _proc[k] = lv.getProcessor(cfg, cfg.getCurrentContext()).getOptimizedCPUProcessor(OCIO.OPTIMIZATION_GOOD)
    im = np.ascontiguousarray(rgb * (2.0 ** exposure), np.float32)
    _proc[k].applyRGB(im)
    return np.clip(im, 0, 1)


def blur(a, s):
    if s <= 0.3:
        return a
    if s > 6:
        k = max(1, int(s / 3))
        h, w = a.shape[:2]
        b = cv2.resize(a, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(b, (0, 0), s / k, borderType=cv2.BORDER_REPLICATE)
        return cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REPLICATE)


def bloom(L, thr=1.2, amt=0.10, sizes=(4, 12, 34, 90), tint=(1.0, 0.92, 0.80)):
    h, w = L.shape[:2]
    lum = L.max(-1, keepdims=True)
    b = L * np.clip((lum - thr) / np.maximum(lum, 1e-4), 0, 1)
    b = np.minimum(b, 14.0)
    s = cv2.resize(b, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    out = np.zeros_like(s)
    k = max(w, h) / 1920.0
    for i, r in enumerate(sizes):
        out += cv2.GaussianBlur(s, (0, 0), r * k / 4 + 0.3) * (1.0, 0.8, 0.65, 0.5)[i]
    out = cv2.resize(out, (w, h), interpolation=cv2.INTER_LINEAR)
    return L + out * amt * np.array(tint, np.float32)


def dof(L, z, focus, strength, maxr=14.0):
    """Layered depth blur. strength ~ px of blur at infinity; focus in metres."""
    if strength <= 0:
        return L
    h, w = L.shape[:2]
    c = np.clip(np.abs(1.0 - focus / np.maximum(z, 0.05)) * strength, 0, maxr)
    c = cv2.erode(cv2.GaussianBlur(c, (0, 0), 2.0), None) if False else cv2.GaussianBlur(c, (0, 0), 2.0)
    lv = [0.0, 1.2, 2.6, 5.0, 9.0, 14.0, 22.0]
    lv = [q for q in lv if q <= maxr + 5]
    st = [L] + [blur(L, q) for q in lv[1:]]
    out = np.zeros_like(L)
    for i in range(len(lv)):
        lo = lv[i - 1] if i else -1.0
        hi = lv[i + 1] if i + 1 < len(lv) else 1e9
        wgt = np.where(c < lv[i], (c - lo) / (lv[i] - lo), (hi - c) / (hi - lv[i]) if hi < 1e8 else 1.0)
        out += st[i] * np.clip(wgt, 0, 1)[..., None]
    return out


@nb.njit(parallel=True, fastmath=True, cache=True)
def _shafts(ox, oy, oz, R, Z, sd, X0, wins, bars, n, jit, t0, seedphase):
    """Fraction of each view ray that runs through sunlit window beams (single scattering)."""
    h, w = Z.shape
    out = np.zeros((h, w), np.float32)
    for j in nb.prange(h):
        for i in range(w):
            zf = Z[j, i]
            rx, ry, rz = R[j, i, 0], R[j, i, 1], R[j, i, 2]
            ln = math.sqrt(rx * rx + ry * ry + rz * rz)
            acc = 0.0
            dz = zf / n
            for k in range(n):
                d = (k + jit[j, i]) * dz
                px, py, pz = ox + rx * d, oy + ry * d, oz + rz * d
                if pz < 0 or px < X0:
                    continue
                t = (px - X0) / sd[0]
                yy, zz = py - sd[1] * t, pz - sd[2] * t
                for q in range(wins.shape[0]):
                    c, hw, z0, z1 = wins[q, 0], wins[q, 1], wins[q, 2], wins[q, 3]
                    ay = abs(yy - c)
                    if ay < hw and zz > z0 and zz < z1:
                        soft = min(1.0, (hw - ay) / 0.10) * min(1.0, (zz - z0) / 0.10) * min(1.0, (z1 - zz) / 0.10)
                        nz = 0.72 + 0.28 * math.sin(0.9 * px + 1.7 * pz + seedphase) * math.sin(1.3 * py - 0.8 * pz + 0.6 * seedphase)
                        acc += soft * nz * math.exp(-0.018 * d * ln)
                        break
            out[j, i] = acc * dz * ln
    return out


def shafts(cam, z, sun, X0, wins, scale=0.25, n=44, seed=0, maxd=60.0):
    h, w = int(cam.H * scale), int(cam.W * scale)
    zz = cv2.resize(np.minimum(z, maxd), (w, h), interpolation=cv2.INTER_AREA)
    R = cam.rays(scale)[:h, :w]
    rng = np.random.default_rng(seed)
    # interleaved gradient noise keeps the jitter easy to blur away
    jj, ii = np.mgrid[0:h, 0:w]
    jit = np.mod(52.9829189 * np.mod(0.06711056 * ii + 0.00583715 * jj, 1.0), 1.0).astype(np.float32)
    o = _shafts(float(cam.loc[0]), float(cam.loc[1]), float(cam.loc[2]), R.astype(np.float32), zz.astype(np.float32), np.asarray(sun, np.float32), float(X0),
                np.asarray(wins, np.float32), 0, n, jit, 0.0, seed * 0.021)
    o = cv2.GaussianBlur(o, (0, 0), 1.6)
    return cv2.resize(o, (cam.W, cam.H), interpolation=cv2.INTER_LINEAR)


def sunlit(P, sun, X0, wins, soft=0.05):
    """1 where a world point gets direct sun through the left-hand windows (glazing bars included)."""
    t = (P[..., 0] - X0) / sun[0]
    y = P[..., 1] - sun[1] * t
    z = P[..., 2] - sun[2] * t
    out = np.zeros(P.shape[:-1], np.float32)
    for (c, hw, z0, z1) in wins:
        a = np.clip((hw - np.abs(y - c)) / soft, 0, 1) * np.clip((z - z0) / soft, 0, 1) * np.clip((z1 - z) / soft, 0, 1)
        u = (y - (c - hw)) / (2 * hw) * 4
        v = (z - z0) / (z1 - z0) * 7
        bu = np.clip((np.abs(u - np.round(u)) * hw / 2 - 0.022) / soft + 0.35, 0, 1)
        bv = np.clip((np.abs(v - np.round(v)) * (z1 - z0) / 7 - 0.022) / soft + 0.35, 0, 1)
        out = np.maximum(out, a * bu * bv)
    return out
