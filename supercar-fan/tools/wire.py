"""Line drawings of a shot (cars as boxes, road, rails, fence), no rendering: wire.py out.jpg shot "u,u,.." [cam override: "u;x,y,z;tx,ty,tz;lens" ...]"""
import sys, math; sys.path.insert(0, "/home/claude/jet/car"); sys.path.insert(0, "/home/claude/jet/comp")
import numpy as np, cv2, plan, motion
from cam import Cam
from scipy.interpolate import PchipInterpolator
A = sys.argv; s = plan.S[A[2]]; U = [float(x) for x in A[3].split(",")]; W, H = 330, 586; keys = [k.split(";") for k in A[4:]]
def cam(u):
    if not keys: return s.key_cam(u, W, H)
    K = np.array([[float(k[0]), *[float(v) for v in k[1].split(",")], *[float(v) for v in k[2].split(",")], float(k[3])] for k in keys]); f = PchipInterpolator(K[:, 0], K[:, 1:]) if len(K) > 1 else (lambda u: K[0, 1:]); v = f(u); return Cam(v[:3], v[3:6], v[6], W, H)
def line(I, c, P, col, w=1):
    P = np.asarray(P, float); n = []
    for a, b in zip(P[:-1], P[1:]):
        for t in np.linspace(0, 1, 9): n.append(a + (b - a) * t)
    x, y, z = c.project(np.array(n))
    for i in range(len(x) - 1):
        if z[i] > .3 and z[i + 1] > .3 and max(abs(x[i]), abs(y[i]), abs(x[i + 1]), abs(y[i + 1])) < 5000: cv2.line(I, (int(x[i]), int(y[i])), (int(x[i + 1]), int(y[i + 1])), col, w, cv2.LINE_AA)
R = []
for u in U:
    c = cam(u); I = np.full((H, W, 3), 235, np.uint8); hz = c.project(c.loc + np.array([c.f[0], c.f[1], 0]) * 1000)[1]; cv2.line(I, (0, int(hz)), (W, int(hz)), (200, 160, 120), 1)
    S = np.arange(200, 300, 1.0)
    for off, col in ((-4.2, (90, 90, 90)), (4.2, (90, 90, 90)), (0, (190, 190, 190))): line(I, c, [(*plan.road(q, off)[:2], 0) for q in S], col, 1)
    if A[2] == "42":
        for off in (-1.55 - .85, -1.55 + .85): line(I, c, [(*plan.road(q, off)[:2], 0) for q in S], (230, 150, 40), 1)
    t = s.t0 + u * (s.t1 - s.t0)
    for k in motion.cars(s.id, t):
        col = (60, 60, 220) if k["k"] == "r" else (40, 140, 60); a, b = 1.0, 2.25
        for h in (.15, .72): line(I, c, motion.world(k, np.array([(-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h), (-a, -b, h)])), col, 2)
        line(I, c, motion.world(k, np.array([(-.6, -.9, 1.12), (.6, -.9, 1.12), (.6, .3, 1.12), (-.6, .3, 1.12), (-.6, -.9, 1.12)])), col, 1); line(I, c, motion.world(k, np.array([(-.9, 1.1, .72), (-.6, .3, 1.12), (.6, .3, 1.12), (.9, 1.1, .72)])), col, 1)
        for sx in (-a, a):
            for sy in (-b, b): line(I, c, motion.world(k, np.array([(sx, sy, .15), (sx, sy, .72)])), col, 2)
    cv2.putText(I, f"{A[2]}:{u}", (6, 20), 0, .6, (0, 0, 0), 2); R.append(I)
cv2.imwrite(A[1], np.hstack(R))
