"""Where the trains are at any moment. T(shot, t) -> [(kind, tip (x, y, z), yaw in degrees (0 = drives toward +y), cars, double-ended)]"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
import plan

TIPZ = {"long": 1.02, "round": 1.4}
LONG = 27.0 * 2 + 25.55 * 2 + 0.55 * 2        # both ends have a nose


def path(P):
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P]); a, b = P[0][0], P[-1][0]
    return lambda u: float(f(min(b, max(a, u))))


# shot: kind, axis, yaw, cars, double, path of the tip over u
M = {
    "09": ("long", "y", 180, 3, False, path([(0, -28), (.40, -67.5), (.60, -73.0), (1, -85.8)])),
    "10": ("long", "y", 180, 4, True, path([(0, 8), (1, -72)])),
    "11": ("long", "y", 0, 3, False, path([(0, -50.0), (1, -45.6)])),
    "12": ("long", "y", 0, 3, False, path([(0, -66.5), (.35, -61.5), (1, -48.5)])),
    "21": ("long", "y", 0, 4, True, path([(0, -92), (.25, -84), (1, 0)])),
    "23a": ("long", "y", 0, 4, True, path([(0, LONG - 119), (.35, LONG - 112), (1, LONG - 66)])),
    "25": ("long", "y", 0, 3, False, path([(0, -21.5), (1, -1.8)])),
    "26": ("long", "y", 0, 3, False, path([(0, -34), (.45, -10), (1, 7.6)])),
    "27": ("long", "y", 180, 3, False, path([(0, 2.5), (.5, -8.5), (1, -22.5)])),
    "28": ("long", "x", -90, 4, True, path([(0, -8), (1, 62)])),
    "29": ("long", "y", 180, 4, True, path([(0, -60), (1, -100)])),
    "30": ("long", "y", 180, 4, True, path([(0, -34), (1, -92)])),
    "31": ("long", "y", 180, 4, True, path([(0, -50), (1, -112)])),
    "32": ("long", "y", 180, 4, True, path([(0, -72), (1, -142)])),
    "33": ("long", "x", -90, 3, False, path([(0, -13.0), (1, -4.8)])),
    "34": ("long", "x", -90, 3, False, path([(0, 0.6), (1, 6.6)])),
    "35": ("round", "y", 0, 3, False, path([(0, -80), (.6, -34), (1, -10.0)])),
    "36": ("round", "x", -90, 3, False, path([(0, -34), (.45, -22.5), (1, -20.5)])),
    "37": ("round", "x", -90, 3, False, path([(0, -8.5), (1, 6)])),
    "39": ("round", "y", 0, 3, False, path([(0, -74), (1, -9)])),
    "40": ("round", "y", 0, 3, True, path([(0, -13), (.30, 1), (1, 34)])),
}
X0 = {"28": (14.8, 0.95), }


def T(id, t):
    if id not in M:
        return []
    k, ax, yaw, cars, dbl, f = M[id]; s = plan.S[id]; q = f((t - s.t0) / (s.t1 - s.t0)); o, z = X0.get(id, (0.0, 0.0))
    return [(k, (o, q, z) if ax == "y" else (q, o, z), yaw, cars, dbl)]


def speed(id, t):
    """Metres per second along the track."""
    a, b = T(id, t - 1 / 60), T(id, t + 1 / 60)
    return float(np.linalg.norm(np.subtract(b[0][1], a[0][1])) * 30) if a else 0.0


def shape(kind):
    if kind == "long":
        import train3d as R
    else:
        import round3d as R
    return R
