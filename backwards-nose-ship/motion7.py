"""Where the ships, the rig and the hanging nose are at any moment.   things(shot, t) -> [dict(k, x, y, z, a (turn round the vertical), p, r (tilt), ...)]
k: n the normal ship | x his ship, loaded | xe his ship, empty | rg / rw the rig, plain / wrapped | ns the nose on the crane (0, 0, 0 = where it belongs)"""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
import plan


def path(P):
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P]); a, b = P[0][0], P[-1][0]; return lambda u: float(f(min(b, max(a, u))))


def ss(t, a, b): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def D(**k): return k
def back(t, a, b, s=2.2): u = min(1.0, max(0.0, (t - a) / (b - a))) - 1; return u * u * ((s + 1) * u + s) + 1


def fin(i, base, tilt=0.0, fold=0.0):
    """A waffle on a rocket whose pose is base: tilt = turned round its own arm, fold 1 = flat against the hull."""
    az = AZ[i]; a = math.radians(az); r = HUB - .10 * fold; P = world(full(base), np.array([-r * math.sin(a), r * math.cos(a), ZW])); return D(x=P[0], y=P[1], z=P[2], a=base.get("a", 0) + az, p=-90.0 * fold, r=tilt)


import ocean as OC
from sdim import *
from ydim import SC, SZ, SY, CUT
from pdim import SEA
from hdim import HOLE
import ydim
TRUE = {}


def crest(id, name, y, u):
    """Clock of the sea in a picture: a crest passes y at moment u of the picture."""
    s = plan.S[id]; q0 = u * (s.t1 - s.t0); off = OC.phase(name, y, q0); return lambda q: q + off


# when does the big wave pass?  picture -> (sea, y, moment)
SEAT = {"14": ("giant", 34.0, .75), "17": ("storm", 24.0, .2), "17b": ("storm", -12.0, .5), "20": ("storm", 10.0, .1), "22": ("storm", 15.0, .62), "22b": ("storm", 17.0, .40), "23": ("storm", -2.0, .0), "24": ("storm", 33.0, .75), "25": ("storm", 19.0, .42), "25b": ("storm", 18.0, .30), "27": ("storm", 19.0, .40), "32": ("storm", 4.0, .5), "33": ("storm", -8.0, .0),
        "15": ("storm", 10.0, .5), "16": ("storm", 40.0, .5), "18": ("storm", 40.0, .5), "19": ("storm", -20.0, .5), "19b": ("storm", -20.0, .5), "31": ("storm", 10.0, .5), "30": ("storm", 10.0, .5), "31b": ("storm", 10.0, .5), "04": ("grey", 0.0, .5), "21": ("clear", 0.0, .5), "04b": ("grey", 0.0, .5), "05": ("grey", 0.0, .5), "06": ("grey", 0.0, .5), "28": ("clear", 0.0, .5), "28b": ("clear", 0.0, .5)}
def clock(id, q): n, y, u = SEAT[id]; return crest(id, n, y, u)(q)


def ride(id, q, x, y, head=0.0, kp=1.0, kz=.8, dz=0.0, dp=0.0):
    """A ship on the big waves: how high she sits and how far her nose points up."""
    n = SEAT[id][0]; T = clock(id, q); s = math.cos(math.radians(head)); h = OC.height(n, np.full(5, x), y + s * np.array([-15.0, -8, 0, 8, 15.0]), T); p = math.degrees(math.atan2((h[4] + h[3] - h[0] - h[1]) / 2, 23.0)) * kp; return D(x=x, y=y, z=float(h.mean()) * kz + dz, a=head, p=p + dp, r=1.2 * math.sin(1.3 * T))


def slam(id, P, Z, y, v):
    """The normal ship falls off a wave: pitch and height along the picture."""
    fp, fz = path(P), path(Z); return lambda u, q: D(x=0.0, y=y + v * q, z=fz(u), a=0.0, p=fp(u), r=1.5 * math.sin(3 * q))


BL = lambda **k: (lambda u, q: D(**dict(dict(x=0.0, y=0.0, z=0.0, a=0.0, p=0.0, r=0.0), **k)))
def nose01(u, q): k = ss(u, .30, 1.05); return D(x=4.6 - 1.1 * k, y=-1.9 + .5 * k, z=3.1 - .9 * k + .05 * math.sin(3 * q), a=-26 + 6 * k, p=0.0, r=1.2 * math.sin(2.4 * q))
def nose34(u, q): return D(x=4.6, y=-1.9, z=3.1 + .06 * math.sin(3 * (q - 1.15)), a=-26.0, p=0.0, r=1.2 * math.sin(2.4 * (q - 1.15)))


M = {
    "01": dict(ns=nose01), "34": dict(ns=nose34),
    "04": dict(rg=BL()), "21": dict(rw=BL(x=3.0, y=-125.0, a=20.0), xe=lambda u, q: ride("21", q, 0.0, 6.0 * q, 0.0, .5, .6)),
    "12": dict(n=lambda u, q: D(x=0.0, y=-34.0 - 4.2 * q, z=SEA + .08 * math.sin(3 * q), a=180.0, p=.6 * math.sin(2 * q), r=.5 * math.sin(1.7 * q))),
    "14": dict(n=lambda u, q: ride("14", q, 1.0, -8.0 + 5 * q, 0.0, 1.1, .95)),
    "17": dict(xe=lambda u, q: ride("17", q, -14.5, 34.0 - 11.0 * q, 180.0, .18, .30, .3)), "17b": dict(xe=lambda u, q: ride("17b", q, -14.0, 16.7 - 7.0 * q, 180.0, .18, .30, .3)),
    "20": dict(xe=lambda u, q: ride("20", q, 0.0, -2.0 + 3.0 * q, 0.0, .25, .35, .3)),
    "22": dict(n=lambda u, q: ride("22", q, 0.0, -2.0 + 4.0 * q, 0.0, 1.30, .95, .3, 2.0)), "22b": dict(n=lambda u, q: ride("22b", q, 0.0, -5.0 + 3.0 * q, 0.0, 1.35, .95, 1.0, 4.0)),
    "23": dict(n=slam("23", [(0, 15.0), (.10, 11.5), (.36, -8.0), (.48, -9.5), (.75, -5.5), (1, -3.5)], [(0, 4.0), (.10, 3.5), (.36, -.7), (.48, -1.3), (.75, -.6), (1, -.2)], -6.0, 4.0)),
    "24": dict(n=lambda u, q: ride("24", q, 0.0, -3.0 + 1.0 * q, 0.0, 1.2, .9)),
    "25": dict(x=lambda u, q: ride("25", q, 0.0, -9.0 + 10.5 * q, 0.0, .16, .22, .3)), "25b": dict(x=lambda u, q: ride("25b", q, 0.0, -7.0 + 9.0 * q, 0.0, .16, .25, .2)), "27": dict(x=lambda u, q: ride("27", q, 0.0, -9.0 + 10.0 * q, 0.0, .16, .25, .2)),
    "32": dict(n=lambda u, q: D(x=0.0, y=-3.0 + 1.5 * q, z=path([(0, 3.9), (.6, 4.9), (1, 4.7)])(u), a=0.0, p=path([(0, 15.0), (.55, 22.0), (1, 20.0)])(u), r=1.5 * math.sin(2 * q))),
    "33": dict(n=slam("33", [(0, 19.0), (.12, 14.0), (.36, -8.0), (.46, -9.5), (.7, -5.0), (1, -3.0)], [(0, 4.6), (.12, 4.0), (.36, -.8), (.46, -1.4), (.8, -.2), (1, .1)], -2.0, 2.0)),
}
# at how many moments the layers are rendered, and how large (1 = as large as the picture)
KEY = {"01": (2, 1.0), "34": (2, 1.0), "04": (2, 1.0), "21": (2, 1.0), "12": (1, 1.0), "14": (2, 1.0), "17": (4, 1.0), "17b": (6, 1.0), "20": (3, 1.0), "22": (4, 1.0), "22b": (4, 1.0), "23": (5, 1.0), "24": (3, 1.0), "25": (3, 1.0), "25b": (4, 1.0), "27": (3, 1.0), "32": (3, 1.0), "33": (5, 1.0)}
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
