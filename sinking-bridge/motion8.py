"""Where everything that moves is at any moment.   things(shot, t) -> [dict(k, x, y, z, a (turn round the vertical), p, r (tilt))]
k: e his road alone | ec road + car | eh road + car with the hole | kw the car alone | b the boss's road | s / sb the tall ship, whole / front mast broken | ms, mb the models | ga arm of the gate"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
import plan
from dims import *
import tdim as TD


def path(P):
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P]); a, b = P[0][0], P[-1][0]; return lambda u: float(f(min(b, max(a, u))))


def ss(t, a, b): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def D(**k): return k
def back(t, a, b, s=2.2): u = min(1.0, max(0.0, (t - a) / (b - a))) - 1; return u * u * ((s + 1) * u + s) + 1


BL = lambda **k: (lambda u, q: D(**dict(dict(x=0.0, y=0.0, z=0.0, a=0.0, p=0.0, r=0.0), **k)))
T01 = plan.S["01"].t1 - plan.S["01"].t0
D37 = plan.S["37"].t1 - plan.S["37"].t0
ROOF = .30                                   # seconds into the last picture when the boss goes through the roof
DROP = path([(0, Q), (.06, Q - .02), (.35, .98), (.75, .62), (D37, .42), (D37 + T01, -.25), (D37 + T01 + .72, -1.05), (D37 + T01 + 1.67, -2.45)])      # height of the road from the moment the lever is down, through the loop


def sink(off): return lambda u, q: D(x=0.0, y=0.0, z=DROP(off + q), a=0.0, p=.5 * math.sin(2.2 * (off + q) + .6) * math.exp(-.4 * (off + q)), r=.35 * math.sin(1.7 * (off + q)))
def ship(y, v, x=0.0, roll=.5): return lambda u, q: D(x=x, y=y + v * q, z=.05 * math.sin(1.3 * q), a=0.0, p=.15 * math.sin(1.1 * q), r=roll * math.sin(.9 * q + .5))


HIT = .30                                    # picture 29: when the mast meets the road
YH = BB - BH - TD.MASTS[0][0] - .25            # where the ship is when her front mast touches it
M = {
    "01": dict(eh=sink(D37)), "02": dict(eh=sink(D37 + T01)), "37": dict(ec=sink(0.0), eh=sink(0.0)),
    "05": dict(s=ship(-335.0, 9.0)), "05b": dict(s=ship(-172.0, 7.0)), "06": dict(s=ship(-112.0, 7.0)),
    "08": dict(ms=lambda u, q: D(x=18.20 + .75 * min(q, .42) / .42 + .30 * max(0, q - .42), y=TAB[1], z=Q + 1.10, a=-90.0, p=0.0, r=0.0),
               mb=lambda u, q: D(x=19.62 + (0 if q < .36 else 2.1 * (q - .36) + .9 * max(0, q - .55)), y=TAB[1], z=Q + 1.16 + (0 if q < .36 else .10 * math.sin(min(1, (q - .36) / .2) * math.pi)) - (4.6 * max(0, q - .74) ** 2), a=90.0, p=(0 if q < .36 else -60 * (q - .36) - 300 * max(0, q - .74)), r=0.0)),
    "11": dict(b=lambda u, q: D(x=0.0, y=BB, z=path([(0, 9.0), (.5, 19.5), (1, 31.0)])(u), a=0.0, p=0.0, r=0.0)),
    "13": dict(s=ship(-42.0, 11.0)),
    "21": dict(s=ship(-34.0, 11.0)),
    "26": dict(e=lambda u, q: D(x=0.0, y=0.0, z=path([(0, Q - .1), (.10, Q - .6), (.72, EDOWN + .15), (.80, EDOWN), (1, EDOWN)])(u), a=0.0, p=0.0, r=0.0)),
    "27": dict(s=ship(-14.0, 5.0)), "27b": dict(s=ship(-7.6, 2.0)), "28": dict(s=ship(-36.0, 9.0)), "28b": dict(s=ship(-39.0, 7.0)),
    "29": dict(s=lambda u, q: D(x=0.0, y=YH - 9.0 * max(0, HIT - q) + .55 * (1 - math.exp(-9 * max(0, q - HIT))), z=0.0, a=0.0, p=-.9 * math.exp(-3 * max(0, q - HIT)) * math.sin(14 * max(0, q - HIT)), r=.5 * math.exp(-3 * max(0, q - HIT)) * math.sin(17 * max(0, q - HIT))),
               b=lambda u, q: D(x=0.0, y=BB + .5 * (1 - math.exp(-9 * max(0, q - HIT))), z=BUP + .85 * back(q, HIT, HIT + .22, 3.0), a=0.0, p=-7 * back(q, HIT, HIT + .22, 3.0), r=2.5 * math.exp(-4 * max(0, q - HIT)) * math.sin(22 * max(0, q - HIT)))),
    "30": dict(sb=lambda u, q: D(x=0.0, y=YH + 1.6, z=0.0, a=0.0, p=-.5, r=.8 * math.sin(2.0 * q)), b=lambda u, q: D(x=.2, y=BB - 1.2, z=BUP + 1.2, a=5.0, p=-10.0, r=-9.0 + 2.2 * math.sin(2.0 * q + .5))),
    "31": dict(kw=lambda u, q: D(x=path([(0, 18.6), (.45, 13.1), (.80, 8.9), (.92, 8.25), (1, 8.3)])(u), y=PARK[1], z=Q + .012 * math.sin(30 * q) * (u < .85), a=90.0, p=path([(0, 0), (.70, 0), (.88, 2.6), (.97, -.9), (1, 0)])(u), r=0.0)),
    "33": dict(s=ship(-118.0, 5.0)),
    "34": dict(ga=lambda u, q: D(x=14.2, y=-3.6, z=Q + 1.02, a=0.0, p=82.0 * (1 - (ss(u, .05, .70) ** 1.5)) + 3.5 * math.exp(-9 * max(0, u - .70)) * math.sin(40 * max(0, u - .70)), r=0.0)),
}
# at how many moments the layers are rendered, and how large (1 = as large as the picture)
KEY = {"01": (2, 1.0), "02": (3, 1.0), "37": (3, 1.0), "05": (2, 1.0), "05b": (3, 1.0), "06": (2, 1.0), "08": (4, 1.0), "11": (3, 1.0), "13": (6, 1.0), "21": (6, 1.0), "26": (2, 1.0), "27": (4, 1.0), "27b": (2, 1.0), "28": (4, 1.0), "28b": (4, 1.0), "29": (3, 1.0), "30": (2, 1.0), "31": (4, 1.0), "33": (2, 1.0), "34": (4, 1.0)}
SC = dict(ms=.0135, mb=.034)
FIX = {}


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
