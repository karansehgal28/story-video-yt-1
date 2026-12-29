"""Where the moving rockets are at any moment.   things(shot, t) -> [dict(k, x, y, z, a (turn round the vertical), p, r (tilt), ...)]
k: hF his whole rocket | hT its nose | hS its lower part | hB lower part without waffles | w0..w3 one waffle | hL with open legs | sS / sL the smooth one (legs folded / open)."""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
import plan
from rdim import *


def path(P):
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P]); a, b = P[0][0], P[-1][0]; return lambda u: float(f(min(b, max(a, u))))


def ss(t, a, b): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def D(**k): return k
def back(t, a, b, s=2.2): u = min(1.0, max(0.0, (t - a) / (b - a))) - 1; return u * u * ((s + 1) * u + s) + 1


def fin(i, base, tilt=0.0, fold=0.0):
    """A waffle on a rocket whose pose is base: tilt = turned round its own arm, fold 1 = flat against the hull."""
    az = AZ[i]; a = math.radians(az); r = HUB - .10 * fold; P = world(full(base), np.array([-r * math.sin(a), r * math.cos(a), ZW])); return D(x=P[0], y=P[1], z=P[2], a=base.get("a", 0) + az, p=-90.0 * fold, r=tilt)


FOLD = [.10, .34, .58, .82]                                  # moments at which the four waffles click out (picture 34)
def tilts(q): k = ss(q, .10, .34) - .0; return 26 * back(q, .10, .42) + 1.2 * math.sin(q * 34)
def fall32(u, q): return D(x=.10 * math.sin(q * 2.3), y=.10 * math.sin(q * 1.9), z=0.0, a=18 + 26 * q, p=1.5 * math.sin(q * 2.1), r=1.8 * math.sin(q * 2.7))
def flip26(u, q):
    """The lower part turns round its own middle."""
    r = -165.0 * ss(u, .22, 1.0); c = dict(x=0.0, y=0.0, z=0.0, a=24.0, p=0.0, r=r, v=0.0); m = rot(c) @ np.array([0, 0, 7.5]); return D(x=-.6 * u - m[0], y=-m[1], z=7.5 - .9 * q + 1.2 * ss(u, .3, 1) - m[2], a=24.0, p=0.0, r=r)
def hang34(u, q): return D(x=0, y=0, z=.05 * math.sin(q * 9), a=0.0, p=.5 * math.sin(q * 5), r=0.0)
def hang35(u, q): return D(x=0, y=0, z=0, a=0.0, p=0.0, r=1.0 * ss(q, .3, .9))
def slide36(u, q): k = ss(u, .06, .92); return D(x=-4.2 + 9.4 * k, y=0.0, z=1.0 - 1.2 * u + .10 * math.sin(q * 8), a=8.0, p=0.0, r=-15.0 * math.sin(math.pi * min(1, max(0, (u - .02) / .95))) ** .8)


M = {
    "11": dict(sS=lambda u, q: D(x=3.4 - .5 * u, y=3.0, z=path([(0, 11.5), (1, 5.2)])(u), a=30 + 10 * q, p=0, r=158.0 + 4 * math.sin(q * 2))),
    "10": dict(sS=lambda u, q: D(x=23.0, y=-52.0, z=path([(0, 23.0), (.45, 4.5), (.62, -5.5), (1, -16)])(u), a=0, p=0, r=188.0)),
    "25": dict(hF=lambda u, q: D(x=plan_pad[0], y=plan_pad[1], z=3.65 + 6.6 * max(0, q - .16) ** 2 * 1.35, a=20.0, p=0, r=0)),
    "26": dict(hT=lambda u, q: D(x=.0 + 1.2 * u, y=0, z=.0 + 2.2 * q + 5.4 * q * q, a=24.0, p=0, r=2 * u), hS=lambda u, q: flip26(u, q)),
    "27": dict(hS=lambda u, q: D(x=13.9 + .6 * u, y=-72 + 14 * u, z=path([(0, 40), (1, 19)])(u), a=30 + 30 * q, p=0, r=4 * math.sin(3 * q))),
    "32": dict(hS=fall32),
    "34": dict(hB=hang34, **{"w%d" % i: (lambda i: lambda u, q: fin(i, hang34(u, q), 0.0, 1 - back(q, FOLD[i], FOLD[i] + .16)))(i) for i in range(4)}),
    "35": dict(hB=hang35, **{"w%d" % i: (lambda i: lambda u, q: fin(i, hang35(u, q), tilts(q) * (1 if i in (0, 1) else -1), 0.0))(i) for i in range(4)}),
    "36": dict(hS=slide36),
    "37": dict(rd=lambda u, q: D(x=27.0 + 11.0 * u + .80, y=13.7, z=.010 * math.sin(q * 31), a=-90.0, p=.35 * math.sin(q * 13), r=0)),
    "41": dict(hL=lambda u, q: D(x=0, y=0, z=1.62 + path([(0, 15.0), (.45, 5.2), (.80, .55), (.93, 0), (1, 0)])(u), a=20.0, p=0, r=1.2 * math.sin(5 * q) * (1 - u))),
    "44": dict(sS=lambda u, q: D(x=-2.6, y=-18.6, z=path([(0, 24.0), (.50, 3.5), (.75, -8.0), (1, -22)])(u), a=20, p=0, r=5 + 7 * u)),
    "49": dict(sL=lambda u, q: D(x=-7.2, y=-6.6, z=-.62 + 1.62 + path([(0, 9.0), (.30, 3.4), (.70, .35), (.9, 0), (1, 0)])(u), a=33.0, p=0, r=2.5 * math.sin(6 * q) * (1 - u))),
}
plan_pad = (150.0, 40.0)
# at how many moments the layers are rendered, and how large (1 = as large as the picture)
KEY = {"10": (3, .6), "11": (4, 1.0), "25": (4, 1.0), "26": (9, 1.0), "27": (3, 1.0), "32": (4, 1.0), "34": (3, 1.0), "35": (4, 1.0), "36": (5, 1.0), "37": (2, 1.0), "41": (5, 1.0), "44": (4, 1.0), "49": (5, 1.0)}
FIX = {}
for _i in ("01", "02", "02b", "03", "04", "05", "06", "08", "09", "13", "14", "15", "16", "17", "19", "23", "24", "50"): FIX[_i] = []
FIX["42"] = [D(k="hL", x=0.0, y=0.0, z=1.62, a=20.0)]


def full(c): e = dict(z=0.0, a=0.0, p=0.0, r=0.0, v=0.0); e.update(c); return e


def things(id, t):
    if id not in M: return []
    s = plan.S[id]; q = t - s.t0; return [full(dict(f(q / (s.t1 - s.t0), q), k=k)) for k, f in M[id].items()]


def still(id): return [full(c) for c in FIX.get(id, ())]


def rot(c):
    a, p, r = (math.radians(c[k]) for k in "apr"); ca, sa, cp, sp, cr, sr = math.cos(a), math.sin(a), math.cos(p), math.sin(p), math.cos(r), math.sin(r); return np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]) @ np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])


def pos(c): return np.array([c["x"], c["y"], c["z"]], float)
def local(c, P): return (np.asarray(P, float) - pos(c)) @ rot(c)
def world(c, P): return np.asarray(P, float) @ rot(c).T + pos(c)


def own_cam(c, cam):
    """The same view, told in the thing's own frame."""
    from cam import Cam
    R = rot(c); l, f, r = (cam.loc - pos(c)) @ R, cam.f @ R, cam.r @ R; o = Cam(l, l + f, cam.lens, cam.W, cam.H, 0.0); return Cam(l, l + f, cam.lens, cam.W, cam.H, math.degrees(math.atan2(r @ o.u, r @ o.r)))


def vel(id, k, t, P=None, h=1 / 120):
    """World speed of a thing (or of a point of it), metres a second."""
    a, b = ([c for c in things(id, q) if c["k"] == k][0] for q in (t - h, t + h)); P = np.zeros(3) if P is None else np.asarray(P, float); return (world(b, P) - world(a, P)) / (2 * h)
