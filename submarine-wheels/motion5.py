"""Where the moving things are at any moment.   things(shot, t) -> [dict(k, x, y, z, a (heading, degrees, 0 = +y, left positive), p (nose up, degrees), r (roll), ...)]
k: y = the wheeled submarine, b = the smooth one, t = the truck's body, w = one wheel, an = the lost anchor, j = the boss's boat."""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
import plan
SEA, SLIP = -1.3, (-10.6, -4.6, 6.0, .155)


def path(P):
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P]); a, b = P[0][0], P[-1][0]; return lambda u: float(f(min(b, max(a, u))))


def ss(t, a, b): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)
def slip_z(y): return min(0.0, -(SLIP[2] - y) * SLIP[3])
def D(**k): return k


def wheels_on_slip(y):
    """Height of the middle and pitch of the wheeled one when its middle is at y (nose +y)."""
    a, b = slip_z(y - 1.55), slip_z(y + 1.55); return (a + b) / 2, math.degrees(math.atan2(b - a, 3.1))


def slide(s):
    a = math.atan(SLIP[3]); y = 1.4 - s * math.cos(a); z = slip_z(y) + .42; fl = SEA - 1.82; k = ss(s, 8.5, 13.5); return D(x=-7.6, y=y, z=max(z, fl) * (1 - k) + fl * k, a=180.0, p=-math.degrees(a) * (1 - k))


def ramp(u, q):
    y = path([(0, -5.2), (.72, 3.4), (1, 4.6)])(u); z, p = wheels_on_slip(y); return D(x=-7.4, y=y, z=z, p=p + .8 * math.sin(q * 26) * (1 - u), a=0.0, name=0)


H = .30
# shot -> {thing: function(u, seconds) -> pose}
M = {
    "02": dict(t=lambda u, q: D(x=1.2, y=-1.6, a=112.0, z=(.13 * (1 - min(1, q / .15) ** 2)) + .035 * abs(math.sin(min(1, max(0, q - .15) / .18) * math.pi)), r=-3.4 * (1 - min(1, q / .15) ** 2) + 1.1 * math.exp(-max(0, q - .15) * 7) * math.sin(max(0, q - .15) * 30), p=0.0)),
    "07": dict(w=lambda u, q: D(x=-2.839, y=1.258, z=.52, a=197.0 + (0 if q < .14 else 34 * math.sin((q - .14) * 21) * math.exp(-(q - .14) * 1.25)))),
    "09": dict(an=lambda u, q: D(x=path([(0, 2.5), (.68, -.20), (1, -.42)])(u), y=path([(0, 1.25), (.68, -.16), (1, -.28)])(u), z=.03 + .05 * abs(math.sin(q * 17)) * (1 - ss(u, .5, .7)) + .06 * ss(u, .66, 1), a=118.0, p=5 * math.sin(q * 13) * (1 - u), r=0.0)),
    "18": dict(b=lambda u, q: slide(path([(0, 1.5), (1, 9.8)])(u))),
    "19": dict(b=lambda u, q: D(x=.8 - 1.9 * u, y=1.2, z=31.7 + .16 * math.sin(q * 1.9), a=90.0 - 13, p=2.0 * math.sin(q * 1.6), r=0.0)),
    "20": dict(b=lambda u, q: D(x=-23 + 29.0 * q, y=-18.6, z=SEA - 1.55 + .10 * math.sin(q * 9), a=-90.0, p=1.8 + .6 * math.sin(q * 11))),
    "21": dict(y=ramp),
    "27": dict(y=lambda u, q: D(x=3.9, y=-25.0, z=path([(0, -3.0), (.35, -3.5), (1, -6.3)])(u), a=152.0, p=0.0), b=lambda u, q: D(x=11.0, y=-29.0, z=path([(0, -3.3), (.3, -3.5), (1, -5.6)])(u), a=140.0, p=0.0)),
    "28": dict(y=lambda u, q: D(x=-1.7, y=0.0, z=32.6 - 2.9 * q, a=-118.0, p=-5.0 + 1.5 * math.sin(q * 3), r=2.0 * math.sin(q * 2.3)), b=lambda u, q: D(x=4.4, y=11.0, z=33.4 - 2.3 * q, a=-112.0, p=-5.0, r=0.0)),
    "29": dict(y=lambda u, q: D(x=-1.0, y=0.0, z=path([(0, 34.0), (.45, 28.6), (1, 21.0)])(u), a=-124.0, p=-4.0, r=2.0 * math.sin(q * 3)), b=lambda u, q: D(x=3.4, y=6.5, z=29.4 + .15 * math.sin(q * 3), a=-60.0, p=0.0, r=0.0)),
    "30": dict(y=lambda u, q: D(x=-.4, y=-13.0, z=path([(0, 4.4), (.36, .05), (.42, 0), (.5, .06), (.58, 0), (1, 0)])(u), a=0.0, p=0.0)),
    "35": dict(y=lambda u, q: D(x=-.4, y=-13.0 + 1.2 * max(0, q - 1.25) ** 2, z=0.0, a=0.0, p=0.0, v=2.4 * max(0, q - 1.25))),
    "36": dict(y=lambda u, q: D(x=-.4, y=-12.6 + 2.45 * q, z=-.06 + .02 * math.sin(q * 7), a=0.0, p=.7 * math.sin(q * 6.1), v=2.45)),
    "37": dict(y=lambda u, q: D(x=-.4, y=-8.6 + path([(0, 0), (1, 2.6)])(u), z=.015 * math.sin(q * 7), a=0.0, p=.5 * math.sin(q * 6.1), v=2.0)),
    "38": dict(b=lambda u, q: D(x=18.0, y=-2.4, z=path([(0, 1.9), (.55, .12), (.68, .02), (1, -.10)])(u), a=90.0, p=path([(0, -3.0), (.6, 0), (1, 0)])(u), r=0.0)),
    "39": dict(b=lambda u, q: D(x=18.0, y=-2.4, z=-.12 - .62 * ss(q, .15, 1.0), a=90.0, p=.4 * math.sin(q * 22), r=.5 * math.sin(q * 17))),
    "40": dict(b=lambda u, q: D(x=18.0 + .05 * math.sin(q * 40), y=-2.4, z=-.74 - .30 * ss(q, .1, .9), a=90.0 + .5 * math.sin(q * 33), p=.8 * math.sin(q * 27), r=.6 * math.sin(q * 31))),
    "44": dict(b=lambda u, q: D(x=18.0 + .03 * math.sin(q * 45) * (q < 1.05), y=-2.4, z=-1.05 + .35 * ss(q, .3, 1.0) + (0 if q < 1.05 else 19.0 * (q - 1.05) ** 2 + 2.0 * (q - 1.05)), a=90.0, p=.9 * math.sin(q * 30) * (q < 1.05) + 26 * ss(q, 1.05, 1.5), r=.8 * math.sin(q * 26) * (q < 1.05))),
    "44b": dict(b=lambda u, q: D(x=1.6 - 1.5 * u, y=0.0, z=path([(0, 17.0), (.5, 31.0), (1, 49.0)])(u), a=90.0, p=62.0, r=2 * math.sin(q * 14))),
    "49": dict(b=lambda u, q: D(x=-.9, y=0.0, z=path([(0, -9.0), (.45, 1.4), (.85, 4.4), (1, 4.6)])(u), a=90.0, p=path([(0, 60), (.5, 58), (1, 40)])(u), r=0.0), j=lambda u, q: D(x=path([(0, .6), (.3, .8), (1, 3.4)])(u), y=1.4, z=path([(0, 0), (.22, .1), (.6, 1.9), (1, 1.5)])(u), a=-58.0, p=path([(0, 0), (.3, 4), (1, 24)])(u), r=path([(0, 0), (.3, -6), (1, -40)])(u))),
}
# at how many moments the layers are rendered, and how large (1 = as large as the picture)
KEY = {"02": (3, 1.0), "07": (7, 1.0), "09": (5, .9), "18": (4, .9), "19": (3, 1.0), "20": (9, .8), "21": (6, 1.0), "27": (4, .7), "28": (4, 1.0), "29": (6, 1.0), "30": (4, 1.0), "35": (3, 1.0), "36": (5, 1.0), "37": (4, 1.0), "38": (4, 1.0), "39": (2, 1.0), "40": (2, 1.0), "44": (7, 1.0), "44b": (6, 1.0), "49": (6, .9)}
# things that stand still in the plates: the film still needs to know where they are (glass dome, lamps, windows)
FIX = {}
for _i in ("01", "02", "03", "03b", "04", "05", "06", "07", "08", "08b", "13", "14", "15", "16", "50"): FIX[_i] = [D(k="y", x=-4.4, y=2.4, z=0.0, a=197.0)]
for _i in ("22", "23a", "23", "24", "25", "26", "49b"): FIX[_i] = [D(k="y", x=-7.4, y=8.6, z=0.0, a=0.0)]
FIX["41"] = [D(k="y", x=-.40, y=-4.30, z=0.0, a=0.0)]; FIX["24"].append(D(k="b", x=-1.8, y=-2.5, z=SEA - 1.82, a=90.0)); FIX["17"] = [D(k="b", x=-7.6, y=1.4, z=slip_z(1.4) + .42, a=180.0, p=-math.degrees(math.atan(SLIP[3])))]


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
