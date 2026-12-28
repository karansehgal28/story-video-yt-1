"""Where the moving cars are at any moment.   cars(shot, t) -> [dict(k 'w'|'r'|'a', x, y, a (heading, 0 = +y, positive = left), sink, pitch, v (m/s), brake)]
k: w = the white fan car, r = the red car with the wing, a = the fan alone on its way into the hole."""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
import plan


def path(P):
    f = PchipInterpolator([p[0] for p in P], [p[1] for p in P]); a, b = P[0][0], P[-1][0]; return lambda u: float(f(min(b, max(a, u))))


def ss(t, a, b): u = min(1.0, max(0.0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


SINK = .105
# shot -> {car: function(u, seconds) -> dict of what differs}.   'fr' = place relative to the driving lens point, 'rd' = along the road, 'xy' = in the world
M = {
    "03": dict(a=lambda u, q: dict(xy=(0, -1.15 * (1 - ss(q, .05, .62)) - .06 * math.exp(-((q - .66) / .05) ** 2)), v=0)),
    "20": dict(r=lambda u, q: dict(xy=(.55, -11.5 + 17.5 * q), v=17.5)),
    "21": dict(w=lambda u, q: dict(xy=(.35, -15.0 + 25.0 * q), v=25)),
    "27": dict(w=lambda u, q: dict(xy=(-1.85, -2.9), v=0), r=lambda u, q: dict(xy=(1.85, -3.0), v=0)),
    "28": dict(w=lambda u, q: dict(xy=(-1.85, -2.9 + 6.0 * max(0, q - .62) ** 2), v=12.0 * max(0, q - .62), pitch=1.6 * ss(q, .6, .8)), r=lambda u, q: dict(xy=(1.85, -3.0 + 5.4 * max(0, q - .66) ** 2), v=10.8 * max(0, q - .66), pitch=1.8 * ss(q, .64, .84))),
    "29": dict(w=lambda u, q: dict(fr=(0, 0), sink=SINK * ss(q, .30, 1.35))),
    "30": dict(w=lambda u, q: dict(fr=(0, 0), sink=SINK)),
    "31": dict(w=lambda u, q: dict(fr=(0, 0), sink=SINK)),
    "32": dict(w=lambda u, q: dict(fr=(-1.75, -.1), sink=SINK), r=lambda u, q: dict(fr=(1.62, path([(0, -13), (.22, -5.0), (.45, -.6), (.62, .1), (1, 0)])(u)))),
    "33": dict(r=lambda u, q: dict(fr=(1.66, 0))),
    "34": dict(w=lambda u, q: dict(fr=(-1.95, -1.2 - .5 * u), sink=SINK), r=lambda u, q: dict(fr=(1.55, path([(0, -.6), (.3, .4), (.62, 4.2), (1, 13.5)])(u)))),
    "37": dict(w=lambda u, q: dict(fr=(0, 0), sink=SINK + .02 * ss(q, .15, .3))),
    "39": dict(r=lambda u, q: dict(fr=(0, 0), sink=.035 * ss(q, .2, .4))),
    "39b": dict(r=lambda u, q: dict(fr=(0, 0), sink=.035)),
    "41": dict(r=lambda u, q: dict(fr=(0, 0), pitch=-1.7 * ss(q, .08, .28), brake=q > .08, a=3.0 * math.sin(q * 16) * ss(q, .55, .8))),
    "42": dict(w=lambda u, q: dict(rd=(path([(0, 246.0), (.5, 256.6), (1, 273.5)])(u), -1.55), sink=SINK, a=5.0, v=20)),
    "43": dict(w=lambda u, q: dict(fr=(0, 0), sink=SINK, a=2.0)),
    "44": dict(w=lambda u, q: dict(rd=(path([(0, 243.0), (1, 276)])(u), -1.7), sink=SINK, a=4.0, v=18), r=lambda u, q: dict(xy=(1.95, path([(0, 233.0), (.5, 241.3), (1, 248.3)])(u)), a=6.0 * math.sin(q * 5.5 + .4), v=0, brake=True)),
    "45": dict(r=lambda u, q: dict(fr=(0, 0), a=3.0 * math.sin(q * 6), v=0)),
    "46": dict(r=lambda u, q: dict(fr=(0, 0), a=3.0 * math.sin(q * 5 + 1), v=0)),
    "46b": dict(r=lambda u, q: dict(fr=(0, 0), a=2.0 * math.sin(q * 5 + 2), v=0, brake=True)),
    "47": dict(r=lambda u, q: dict(fr=(0, 0), v=0)),
}
# at which u the layers are rendered, and how large
KEY = {"03": (5, 1.0), "20": (15, .9), "21": (11, .8), "27": (2, .9), "28": (12, .9), "29": (13, 1.0), "30": (3, 1.0), "31": (3, 1.0), "32": (13, .9), "33": (3, 1.0), "34": (12, .9), "37": (3, 1.0), "39": (3, 1.0), "39b": (3, 1.0), "41": (9, 1.0), "42": (17, .9), "43": (3, 1.0), "44": (11, .8), "45": (3, 1.0), "46": (3, 1.0), "46b": (3, 1.0), "47": (2, 1.0)}


def cars(id, t):
    if id not in M: return []
    s = plan.S[id]; q = t - s.t0; u = q / (s.t1 - s.t0); out = []
    for k, f in M[id].items():
        d = f(u, q); e = dict(k=k, sink=0.0, pitch=0.0, brake=False); da = math.radians(d.get("a", 0.0))
        if "fr" in d: x, y, a = s.frame(min(1, max(0, u))); r, h = d["fr"]; e.update(x=x + r * math.cos(a) - h * math.sin(a), y=y + r * math.sin(a) + h * math.cos(a), a=a + da, v=22.0)
        elif "rd" in d: x, y, a = plan.road(*d["rd"]); e.update(x=x, y=y, a=a + da, v=22.0)
        else: e.update(x=d["xy"][0], y=d["xy"][1], a=da, v=0.0)
        e.update({n: d[n] for n in ("sink", "pitch", "brake", "v") if n in d}); out.append(e)
    return out


def local(c, P):
    """World point(s) -> the car's own frame."""
    P = np.asarray(P, float); d = P - np.array([c["x"], c["y"], 0.0]); k, s = math.cos(c["a"]), math.sin(c["a"]); return np.stack([d[..., 0] * k + d[..., 1] * s, -d[..., 0] * s + d[..., 1] * k, d[..., 2]], -1)


def world(c, P):
    P = np.asarray(P, float); k, s = math.cos(c["a"]), math.sin(c["a"]); return np.stack([c["x"] + P[..., 0] * k - P[..., 1] * s, c["y"] + P[..., 0] * s + P[..., 1] * k, P[..., 2]], -1)


def vel(id, k, t, h=1 / 120):
    """World speed of the car in m/s."""
    a, b = ([c for c in cars(id, q) if c["k"] == k][0] for q in (t - h, t + h)); return np.array([b["x"] - a["x"], b["y"] - a["y"], 0.0]) / (2 * h)
