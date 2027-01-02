"""Where everything that moves is at any moment.   things(shot, t) -> [dict(k, x, y, z, a (turn round the vertical), p, r (tilt))]
k: e his road alone | ec road + car | eh road + car with the hole | kw the car alone | b the boss's road | s / sb the tall ship, whole / front mast broken | ms, mb the models | ga arm of the gate"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
import plan
from dims import *


def path(P):
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P]); a, b = P[0][0], P[-1][0]; return lambda u: float(f(min(b, max(a, u))))


def ss(t, a, b): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def D(**k): return k
def back(t, a, b, s=2.2): u = min(1.0, max(0.0, (t - a) / (b - a))) - 1; return u * u * ((s + 1) * u + s) + 1


V = 22.0                                     # how fast the planes and the lens fly, metres a second
def bob(q, a=1.0, f=1.0): return .10 * a * math.sin(2.3 * f * q + .4), .9 * a * math.sin(1.7 * f * q), 1.6 * a * math.sin(2.1 * f * q + 1.0)      # up and down, nose, wings


def fl(x=0.0, y=0.0, z=0.0, amp=1.0, f=1.0, p=0.0, r=0.0, a=0.0, v=None, dz=0.0, **kw):
    """A plane that flies along with the lens. kw: what it looks like (ice, air in the balloons); a pair (from, to) grows."""
    def g(u, q):
        b, n, w = bob(q, amp, f); return D(x=x, y=y + (V if v is None else v) * q, z=z + b + dz * q, a=a, p=p + n, r=r + w, v={k: (w_[0] + (w_[1] - w_[0]) * u if isinstance(w_, tuple) else w_) for k, w_ in kw.items()})
    return g


def shaky(g, amp, f=11.0):
    def h(u, q): c = g(u, q); c["r"] += amp * math.sin(2 * math.pi * f * q); c["z"] += .015 * amp * math.sin(2 * math.pi * (f * 1.3) * q); return c
    return h


def off(x, y0, v, t0, p1, up, a=180.0):
    """Take-off towards the lens."""
    return lambda u, q: D(x=x, y=y0 - v * q, z=max(0.0, up * (q - t0)) if q > t0 else 0.0, a=a, p=p1 * ss(q, t0 - .30, t0 + .2), r=1.5 * math.sin(3 * q + x), v=dict(gear=True, blades=False))


def jolt(g, t0):
    def h(u, q): c = g(u, q); e = math.exp(-5 * max(0, q - t0)) * (q > t0); c["z"] += .22 * e * math.sin(26 * (q - t0)); c["r"] += 2.4 * e * math.sin(30 * (q - t0)); return c
    return h


M = {
    "13b": dict(h=off(4.2, -36.0, 30.0, .10, 9.0, 8.5), b=off(-5.2, -30.0, 30.0, .24, 9.0, 8.0)),
    "14": dict(h=fl(-3.6, 2.0, 7.0, v=25.0, amp=1.5, blades=False), b=fl(6.5, 17.0, 11.5, v=25.0, amp=1.5, f=1.2, blades=False)),
    "15": dict(h=shaky(fl(0, 0, 0, 1.2, ice_=.55, blades=False), .8), b=fl(-7.5, -17.0, 3.8, 1.3, f=1.1, ice_=.20, blades=False)),
    "16": dict(h=jolt(fl(0, 0, 0, 1.0, infl=.9, ice_=.42, cracked=1.6, blades=False), .30)),
    "21": dict(h=fl(0, 0, 0, 1.6, infl=.28, blades=False)),
    "23": dict(b=fl(0, 0, 0, .15, ice_=(.02, .34), over=0.0, blades=False)),
    "24": dict(b=fl(0, 0, 0, .8, ice_=(.20, 1.15), over=(.05, .75), blades=False)),
    "25": dict(b=fl(0, 0, .3, 2.6, 1.6, p=7.0, dz=-.7, ice_=1.25, over=.8, bodyice=.9, blades=False)),
    "26": dict(b=fl(0, 0, .1, 2.0, 1.4, p=7.0, dz=-.7, ice_=1.25, over=.8, bodyice=.9, blades=False)),
    "29": dict(h=fl(0, 0, 0, .2, infl=(0.0, .96), ice_=.50, ride=1.0, cracked=(0.0, 1.0), blades=False)),
    "30": dict(h=jolt(fl(0, 0, 0, .2, infl=1.0, ice_=0.0, blades=False), .05)),
    "31": dict(h=fl(0, 0, 0, 1.8, 1.3, infl=(1.0, .5), blades=False)),
    "33": dict(b=fl(0, 0, 0, .4, ice_=1.15, over=.9, blades=False)),
    "34": dict(b=fl(0, 0, 0, 2.4, 2.0, dz=-1.5, p=4.0, ice_=(1.3, 3.1), over=1.0, bodyice=1.5, blades=False)),
}
# at how many moments the layers are rendered, and how large (1 = as large as the picture)
KEY = {"13b": (4, .9), "14": (2, 1.0), "15": (2, 1.0), "16": (2, 1.0), "21": (2, 1.0), "23": (6, .9), "24": (8, .9), "25": (2, 1.0), "26": (2, 1.0), "29": (7, .9), "30": (1, 1.0), "31": (3, 1.0), "33": (1, 1.0), "34": (7, .9)}
FIX = {}


def full(c): e = dict(z=0.0, a=0.0, p=0.0, r=0.0, v={}); e.update(c); return e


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
