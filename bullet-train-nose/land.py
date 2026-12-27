"""Shape of the land: one height function for the ground, the trees and everything that stands on it.
Track runs along y (x = 0, rail top z = 0); the tunnel mouth is at y = 0 and the train drives toward +y."""
import math
import cv2
import numpy as np
import bpy
import sys
sys.path.insert(0, "/home/claude/jet/world")
from kit3d import link

_g = {}


def vnoise(x, y, f, seed, n=128):
    G = _g.get(seed)
    if G is None:
        g = np.random.default_rng(1000 + seed).random((n, n)).astype(np.float32)
        G = _g[seed] = np.pad(g, ((1, 3), (1, 3)), mode="wrap")
    X, Y = np.mod(np.asarray(x, np.float64) * f, n) + 1, np.mod(np.asarray(y, np.float64) * f, n) + 1
    sh = X.shape
    a, b = X.astype(np.float32).reshape(-1, 1), Y.astype(np.float32).reshape(-1, 1)
    out = np.empty(len(a), np.float32)
    for i in range(0, len(a), 30000):
        out[i:i + 30000] = cv2.remap(G, a[i:i + 30000], b[i:i + 30000], cv2.INTER_CUBIC)[:, 0]
    return out.reshape(sh) - 0.5


def fbm(x, y, f, seed, oct=4, gain=0.5):
    s, a = 0, 1.0
    for k in range(oct):
        s = s + a * vnoise(x + 13.7 * k, y - 7.1 * k, f, seed + k); a *= gain; f *= 2.03
    return s


def ss(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def smax(a, b, k):
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)


STEP = 1.35


def terrace_field(x, y):
    """Continuous fall of the rice terraces toward the river (0 at the track, more negative down the valley)."""
    d = -(x + 15.0)
    return -(d * 0.155 + 4.6 * fbm(x, y, 0.021, 40, 2) * np.clip(d / 14, 0, 1) + 0.010 * (y + 30) * np.clip(d / 20, 0, 1))


def terrace(x, y):
    """Height, flatness (1 on a paddy, 0 on a bank), level number."""
    T = terrace_field(x, y) / STEP
    lv = np.floor(T); fr = T - lv
    b = ss(0.0, 0.20, fr) * 1.0
    z = (lv + b) * STEP - 1.55
    flat = ss(0.22, 0.27, fr) * (1 - ss(0.955, 0.99, fr))
    rim = np.exp(-((fr - 0.245) / 0.022) ** 2) * 0.16                       # little mud wall that holds the water
    return z + rim, flat, lv


HOUSES = [(-23.5, 3.0, 18, 0.92), (-36.0, -9.0, -14, 0.95), (-51.0, 8.0, 30, 0.9), (-30.5, -31.0, 7, 0.9), (-60.0, -24.0, -28, 0.9), (-46.0, 33.0, 12, 0.95)]
_pad = {}


def height(x, y):
    """Ground height with a level yard under every farmhouse."""
    z = raw_height(x, y)
    for i, (hx, hy, _, s) in enumerate(HOUSES):
        d = np.hypot(np.asarray(x, float) - hx, np.asarray(y, float) - hy)
        if np.min(d) > 11:
            continue
        if i not in _pad:
            _pad[i] = float(raw_height(hx, hy)) + 0.25
        k = 1 - ss(6.6 * s, 10.0 * s, d); z = z * (1 - k) + _pad[i] * k
    return z


def raw_height(x, y, rough=True):
    x, y = np.asarray(x, float), np.asarray(y, float)
    n1 = fbm(x, y, 0.016, 1, 4)
    n2 = fbm(x, y, 0.09, 9, 3)
    left = -(x + 9.0)
    tz, flat, _ = terrace(x, y)
    fl = -1.0 - 0.55 * ss(0, 5, left)
    floor = np.where(x < -15.0, tz, fl)
    floor = np.where(x < -82, np.minimum(floor, -12.5) - 2.2 * ss(-82, -90, x) * 1.0, floor)
    # the far side of the river climbs again
    west = -14.5 + 0.62 * np.maximum(0, -(x + 104)) + 20 * n1 * ss(0, 60, -(x + 104))
    east = -1.0 + 0.62 * (x - 9.5) * np.where(x > 9.5, 1 + 0.5 * n1, 1.6) + 7 * n1 * ss(12, 50, x)
    top = 47 * ss(-84, 26, x) * (1 + 0.75 * n1) + 0.10 * np.maximum(0, x)
    up = np.maximum(0, y + 9.5 + 5.0 * n1 * ss(9, 22, np.abs(x)))
    spur = np.where(top > 0.5, top * (1 - np.exp(-0.98 * up / np.maximum(top, 0.5))), 0) * (1 - ss(130, 330, y)) - 1.6 - 15 * ss(-26, -84, x)
    z = np.maximum(floor, west)
    z = smax(z, east, 2.0) if rough else np.maximum(z, east)
    hill = np.maximum(z, spur) + 0.0
    k = np.clip((spur - z) / 3.0 + 0.5, 0, 1)
    z = np.where(spur > z - 1.5, z * (1 - k) + np.maximum(spur, z) * k, hill)
    slope_ = ss(1.0, 6.0, z)
    z = z + n2 * 1.5 * slope_
    # railway: a level bed, and the cut in front of the tunnel
    c = ss(5.1, 7.6, np.abs(x))
    bed = -0.62
    cut = np.where(np.abs(x) < 5.62, bed, z)
    zf = np.where(z > bed + 1.5, cut, bed * (1 - c) + z * c)
    z = np.where(y < 0.7, zf, np.where((np.abs(x) < 9) & (y < 14), np.maximum(z, 8.9 + 0.55 * (y - 0.7) - 0.9 * np.maximum(0, np.abs(x) - 5.6)), z))
    return z


def slope(x, y, e=1.5):
    return np.hypot(height(x + e, y) - height(x - e, y), height(x, y + e) - height(x, y - e)) / (2 * e)


def grid(name, P, mats, uv=None, closed=False, mi=None, attrs=None, smooth=True, flip=False, drop=None):
    """Skin an (m, n, 3) grid of points, fast. uv (m, n[+1], 2); attrs {name: (m, n)} point values; mi (m-1, n-1) material index."""
    P = np.asarray(P, np.float32); m, n = P.shape[:2]
    nn = n if closed else n - 1
    I = np.arange(m * n).reshape(m, n)
    J = np.arange(nn); J1 = (J + 1) % n
    a, b, c, d = I[:-1][:, J], I[:-1][:, J1], I[1:][:, J1], I[1:][:, J]
    F = np.stack([a, b, c, d], -1).reshape(-1, 4)
    if flip:
        F = F[:, ::-1]
    if drop is not None:
        F = F[~np.asarray(drop).ravel()]
    me = bpy.data.meshes.new(name)
    me.vertices.add(m * n); me.vertices.foreach_set("co", P.ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    for q in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(q)
    if mi is not None:
        me.polygons.foreach_set("material_index", np.asarray(mi, np.int32).ravel())
    if uv is not None:
        U = np.asarray(uv, np.float32)
        j1 = J + 1 if U.shape[1] > n or not closed else J1
        q = np.stack([U[:-1][:, J], U[:-1][:, j1], U[1:][:, j1], U[1:][:, J]], 2).reshape(-1, 4, 2)
        if flip:
            q = q[:, ::-1]
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", q.ravel())
    for k, v in (attrs or {}).items():
        t = me.attributes.new(k, "FLOAT", "POINT"); t.data.foreach_set("value", np.asarray(v, np.float32).ravel())
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True)
    o = bpy.data.objects.new(name, me); link(o)
    return o


def axis(*seg):
    """axis((a, b, step), ...) joined without doubles."""
    out = []
    for a, b, s in seg:
        out.append(np.arange(a, b, s))
    out.append(np.array([seg[-1][1]]))
    return np.concatenate(out)
