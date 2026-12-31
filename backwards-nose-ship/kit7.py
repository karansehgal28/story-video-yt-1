"""Tools for the acting of the ship film: pictures in the world, engine fire, smoke, wind that you can see, foam, splashes, bubbles."""
import math, os, sys
sys.path.insert(0, "/home/claude/jet/ship")
import plan, motion7 as MO, film7 as M7
import cv2, numpy as np, skia
import act4 as A4
from act4 import (M, X, FX, C, C5, C3, rig, wob, blink, loud, px, gp, dp, sz, light, glint, confetti, wind_lines, spray, rays, ink_lines, tool, turn, ray, capsule, cloth, union)
from film7 import HR, B, back, f32, inn, lerp, nrm, out, pulse, ss
from ink import INK, Art, col, mix, op_and, op_or, op_sub, oval, poly, rrect, smooth
sys.path.append("/home/claude/jet/rkt")
import cast7 as C7
import cast8 as C8
from sdim import *
import ocean as OC
T7 = M7.T6
SEA = -1.3
MUD, MUDD = (.66, .64, .52), (.36, .38, .33)
_sr = np.random.default_rng(0)

def pic(w, h, fn, res=220):
    """skia image painted by fn(Art) on a w x h canvas whose origin is the middle."""
    a = Art(w, h, w / 2, h / 2, res); fn(a); return a.surf.makeImageSnapshot().withDefaultMipmaps()

def panel(f, im, c, r, u, w, h, where="front", alpha=1.0, slack=.06):
    """Flat picture in the world: middle c, right r, up u, size w x h metres."""
    c, r, u = (np.asarray(q, float) for q in (c, r, u)); A = c - r * w / 2 + u * h / 2; n = 9; U = np.array([[[i / (n - 1), j / (n - 1)] for i in range(n)] for j in range(n)]); P = A + r * w * U[..., :1] - u * h * U[..., 1:]; getattr(f, where).append(FX.sheet(f, im, P, U, alpha=alpha, slack=slack))

def bubbles(f, src, rate=26, life=1.6, seed=1, box=.3, size=(.015, .07), up=1.3, t0=None, t1=1e9, a=1.0, wide=.10):
    """Bubbles born at src(t) (world point) and rising."""
    r = np.random.default_rng(seed); t0 = f.s.t0 - life if t0 is None else t0; n0, n1 = int(math.floor((f.t - life - t0) * rate)), int(math.floor((min(f.t, t1) - t0) * rate)); I = []
    for i in range(max(0, n0), n1 + 1):
        g = np.random.default_rng(seed * 7919 + i); tb = t0 + (i + g.random()) / rate; q = f.t - tb
        if q < 0 or q > life or tb > t1: continue
        s = g.uniform(0, 1) ** 2 * (size[1] - size[0]) + size[0]; P = np.asarray(src(tb), float) + g.uniform(-1, 1, 3) * box + np.array([wide * math.sin(5 * q + 6 * g.random()), 0, up * q * (.7 + .5 * g.random()) + .25 * q * q]); I.append((P, s * min(1, q * 8), min(1, (life - q) * 4) * a))
    if not I: return

    def fn(D, z):
        l = X.Lay(f.cam); W = np.array([p for p, _, _ in I]); x, y, d, v = X.vis(f.cam, z, W, .3); q = Art.__new__(Art); q.c = l.c; q.s = 1.0
        for i in np.argsort(-d):
            if not v[i] or d[i] < .5: continue
            s = I[i][1] * f.cam.fpx / d[i]
            if s < 1.0: l.c.drawCircle(float(x[i]), float(y[i]), max(.6, float(s)), X.paint((.75, .95, 1.0), .7 * I[i][2])); continue
            c = (float(x[i]), float(y[i])); al = I[i][2]; l.c.drawCircle(*c, float(s), X.paint((.70, .93, 1.0), .22 * al)); l.c.drawCircle(*c, float(s), X.paint((.86, .98, 1.0), .85 * al, max(1.0, .16 * float(s)))); l.c.drawCircle(c[0] - .34 * float(s), c[1] - .36 * float(s), .20 * float(s), X.paint((1, 1, 1), .95 * al))
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.front.append(fn)

def mud(f, P, t0, dur=1.6, n=36, r0=.4, r1=2.6, size=(.35, 1.2), alpha=.6, up=.5, seed=4, c=MUD, d=MUDD, flat=.35, V=(0, 0, 0)):
    """A slow cloud of mud, thrown up at t0."""
    q = f.t - t0
    if q <= 0 or q > dur: return
    u = q / dur; e = 1 - (1 - u) ** 3; g = np.random.default_rng(seed); it = []
    for i in range(n): th = g.uniform(0, 6.28); R = lerp(r0, r1, e) * g.uniform(.25, 1.1); it.append((np.asarray(P, float) + np.asarray(V, float) * q + np.array([R * math.cos(th), R * math.sin(th), .1 + up * e * g.uniform(.2, 1.5) + flat * g.random()]), lerp(size[0], size[1], e) * g.uniform(.7, 1.25), alpha * min(1, q * 9) * (1 - u) ** .8 * g.uniform(.6, 1), i, g.uniform(0, 360) + 40 * u))
    FX.puff(f, it, c, d)

def foam(f, pts, size=(.25, .7), alpha=.8, seed=3, z=SEA + .05, n=None):
    """White water along world points (x, y, strength)."""
    g = np.random.default_rng(seed); it = [((p[0] + g.normal(0, .15), p[1] + g.normal(0, .15), z + g.uniform(0, .12)), lerp(*size, g.random()) * p[2] ** .5, alpha * p[2], i, g.uniform(0, 360) + 60 * f.t) for i, p in enumerate(pts) if p[2] > .03]; FX.puff(f, it, (.97, .99, 1.0), (.58, .74, .82))

def splash(f, P, t0, v=5.0, n=130, size=(.03, .11), seed=2, sp=1.6, life=(.5, 1.2), ring=2.2, dirn=(0, 0, 1), mist=1.0):
    """Water thrown up: many fine drops and a few big ones, each a tear of water with light in it, and mist that hangs behind them."""
    q = f.t - t0
    if q <= 0 or q > life[1] + .3: return
    r = np.random.default_rng(seed); g = 9.8; d_ = np.asarray(dirn, float); V = d_ * v * r.uniform(.45, 1.08, (n, 1)) + r.normal(0, sp, (n, 3)); L = r.uniform(*life, n); S = size[0] * .7 + (size[1] - size[0] * .7) * r.random(n) ** 2.8; P0 = np.asarray(P, float); G = np.array([0, 0, -g / 2]); A, Q = (P0 + V * k + G * k * k for k in (q, max(0, q - .030)))

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, ok = X.vis(f.cam, z, A, .2); x0, y0, _ = f.cam.project(Q)
        for i in np.argsort(-d):
            if not ok[i] or q > L[i]: continue
            R_ = .5 * S[i] * f.cam.fpx / d[i]; al = min(1.0, 3.5 * (1 - q / L[i])); hx, hy = float(x[i]), float(y[i]); tx, ty = float(x0[i]) - hx, float(y0[i]) - hy; m = math.hypot(tx, ty) + 1e-6
            if R_ < 1.5 * f.k: l.c.drawLine(hx + tx * .6, hy + ty * .6, hx, hy, X.paint(X.rgb(("#ffffff", "#dff5ff", "#a8dff2")[i % 3]), al * .9, max(1.0, 1.7 * R_))); continue
            T = min(7.0 * R_, max(1.9 * R_, m)); ux, uy = tx / m, ty / m; nx, ny = -uy, ux; p = skia.Path(); p.moveTo(hx + ux * T, hy + uy * T); p.quadTo(hx + ux * R_ * 1.2 + nx * R_ * .95, hy + uy * R_ * 1.2 + ny * R_ * .95, hx + nx * R_, hy + ny * R_); p.cubicTo(hx + nx * R_ - ux * R_ * 1.33, hy + ny * R_ - uy * R_ * 1.33, hx - nx * R_ - ux * R_ * 1.33, hy - ny * R_ - uy * R_ * 1.33, hx - nx * R_, hy - ny * R_); p.quadTo(hx + ux * R_ * 1.2 - nx * R_ * .95, hy + uy * R_ * 1.2 - ny * R_ * .95, hx + ux * T, hy + uy * T); p.close()
            l.c.drawPath(p, X.paint(X.rgb("#4fa9cf"), al * .80)); l.c.save(); l.c.translate(-.10 * R_, -.13 * R_); l.c.translate(hx, hy); l.c.scale(.84, .84); l.c.translate(-hx, -hy); l.c.drawPath(p, X.paint(X.rgb(("#c9eefa", "#b4e4f6", "#def6ff")[i % 3]), al * .92)); l.c.restore(); l.c.drawCircle(hx - .30 * R_, hy - .32 * R_, .30 * R_, X.paint(X.rgb("#ffffff"), al)); l.c.drawCircle(hx + .28 * R_, hy + .34 * R_, .14 * R_, X.paint(X.rgb("#ffffff"), al * .7))
        rgb, a_ = l.arr(); return X.alpha_over(D, rgb, a_)
    if mist:
        it = []; h = np.random.default_rng(seed + 90)
        for i in range(18): k = h.uniform(.25, .95); w = 1 - math.exp(-2.2 * q); it.append((P0 + (d_ * v * k + h.normal(0, sp * .8, 3)) * w / 2.2 + np.array([0, 0, -1.6]) * q * q, (size[1] * 3.2 + sp * .16) * (1 + 3.0 * q) * h.uniform(.7, 1.3), .34 * mist * max(0, 1 - q / life[1]) ** 1.2 * min(1, q * 10), i, h.uniform(0, 360) + 40 * q))
        FX.puff(f, it, (.98, 1.0, 1.0), (.74, .87, .93))
    f.front.append(fn)
    if ring: FX.ring(f, P, (0, 0, 1), .3, ring, t0, .9, n=34, size=(.18, .75), alpha=.85, seed=seed, fwd=.7, c=(.98, 1.0, 1.0), d=(.58, .76, .85))


def spinner(f, x, y, r, a=1.0, c="#ffffff", n=10, w=None, speed=1.0):
    """Loading ring in frame pixels of a 1080-wide picture."""
    def fn(D, z):
        l = X.Lay(f.cam); k = f.k
        for i in range(n): q = 2 * math.pi * i / n; b = (i / n - f.t * speed) % 1.0; l.c.drawCircle((x + r * math.sin(q)) * k, (y - r * math.cos(q)) * k, (w or .15 * r) * k * (.55 + .55 * (1 - b)), X.paint(X.rgb(c), a * (.18 + .82 * (1 - b) ** 1.4)))
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.front.append(fn)

def paint2d(f, fn, x, y, s, where="front"):
    """Free drawing in frame pixels: s = pixels (of 1080) per unit, origin at x, y."""
    def g(D, z):
        h, w = D.shape[:2]; q = s * f.k; a = Art(w / q, h / q, x * f.k / q, y * f.k / q, q); fn(a); im = a.premul().astype(np.float32) / 255.0; return X.alpha_over(D, im[..., :3], im[..., 3])
    getattr(f, where).append(g)

def hold(fn, up=0.0, rot=0.0):
    """Turns a painter into something a hand can hold, upright whatever the arm does."""
    def g(a, r_, side):
        with a.at(0, -up, rot): fn(a)
    return g


def curved(f, im, c, axis_x, r, w, h, a0, where="front", n=14, slack=.35):
    """A sticker on the round hull: the hull runs along y, its middle line is at x = axis_x, z = c[2]; a0 = angle of the sticker's middle (180 = left side), w along y, h round the hull."""
    P, U = [], []
    for i in range(n):
        v = i / (n - 1); b = math.radians(a0) - (0.5 - v) * h / r; row = [(axis_x + r * math.cos(b), c[1] + (0.5 - u) * w, c[2] + r * math.sin(b)) for u in np.linspace(0, 1, 11)]; P.append(row); U.append([(u, v) for u in np.linspace(0, 1, 11)])
    getattr(f, where).append(FX.sheet(f, im, np.array(P), np.array(U), slack=slack, light=np.array([[.80 + .20 * math.sin(math.pi * min(1, .25 + .75 * (1 - i / (n - 1))))] * 11 for i in range(n)])))


# ------------------------------------------------------------------ spray: thousands of fine drops, in linear light
import numba as nb


@nb.njit(cache=True, fastmath=True)
def _splat(A, z, x, y, d, r, al):
    h, w = A.shape
    for i in range(len(x)):
        if d[i] < .3 or al[i] <= .003: continue
        R = r[i]; k = al[i]
        if R < .7: k *= (R / .7) ** 2; R = .7
        q = int(R * 2.2) + 1; cx, cy = x[i], y[i]
        if cx < -q or cy < -q or cx > w + q or cy > h + q: continue
        for j in range(max(0, int(cy) - q), min(h, int(cy) + q + 1)):
            for m in range(max(0, int(cx) - q), min(w, int(cx) + q + 1)):
                g = np.exp(-((m + .5 - cx) ** 2 + (j + .5 - cy) ** 2) / (R * R) * 1.1) * k
                if g < .004: continue
                e = (z[j, m] - d[i]) / (.25 + 2.0 * r[i] * d[i] / 1500.0) + .5
                if e <= 0: continue
                if e < 1: g *= e
                A[j, m] = 1 - (1 - A[j, m]) * (1 - g)


SPRAYC = dict(storm=(.42, .48, .50), giant=(.42, .48, .50), grey=(.80, .85, .88), clear=(1.0, .97, .90))


def spray3(f, P, V, t0, L, S, al=.6, drag=.9, g=9.0, c=None, grow=1.6, where="lin", wind=(0, -3.0, 0)):
    """Drops: born at P with speed V at t0 (numbers or one per drop), living L seconds, S metres big."""
    q = np.asarray(f.t - np.asarray(t0, float)); P, V = np.asarray(P, float), np.asarray(V, float); n = len(P); q = np.broadcast_to(q, (n,)); L = np.broadcast_to(np.asarray(L, float), (n,)); S = np.broadcast_to(np.asarray(S, float), (n,)); al = np.broadcast_to(np.asarray(al, float), (n,)); m = (q > 0) & (q < L)
    if not m.any(): return
    q, L, S, al, P, V = q[m], L[m], S[m], al[m], P[m], V[m]; k = (1 - np.exp(-drag * q)) / drag; W = np.asarray(wind, float); X_ = P + (V - W) * k[:, None] + W * q[:, None]; X_[:, 2] -= g * (q - k) / drag; u = q / L; col_ = np.array(c or SPRAYC.get(f.seaname, (.8, .85, .88)), f32)

    def fn(L_, z):
        x, y, d = f.cam.project(X_); r = S * (1 + grow * u) * f.cam.fpx / np.maximum(d, .3); a = al * np.minimum(1, q * 12) * (1 - u) ** 1.1; A = np.zeros(z.shape, f32); o = np.argsort(-d); _splat(A, np.ascontiguousarray(z, f32), x[o], y[o], d[o], r[o], a[o]); A = A[..., None]; return (L_ * (1 - A) + col_ * (1 if where == "lin" else 1) * A).astype(f32)
    getattr(f, where).append(fn)


def slam_spray(f, c, t0, side=(-1, 1), y0=4.0, y1=19.5, n=5200, v=(9, 17), up=(5, 15), size=(.05, .30), life=(.6, 1.9), seed=3, kind="n", al=.55, mist=1.0, bow=1.0):
    """Water that shoots out on both sides where the hull hits the sea; c = the ship at that moment."""
    r = np.random.default_rng(seed); y = y0 + (y1 - y0) * r.random(n) ** (1 / bow); s = r.choice(side, n); hw = half(kind, y, np.full(n, .3)); P = np.stack([s * (hw + .1), y, r.uniform(-.4, .5, n)], 1); e = r.random(n) ** .6; V = np.stack([s * r.uniform(*v, n) * e, r.normal(1.0, 2.2, n) + 3.0 * (y - y0) / (y1 - y0), r.uniform(*up, n) * (1.15 - e * .55)], 1); W = P @ MO.rot(dict(c, p=0, r=0)).T + MO.pos(dict(c, z=0.0)); V = V @ MO.rot(dict(c, p=0, r=0)).T; tb = t0 + r.uniform(0, .09, n); W[:, 2] = OC.height(f.seaname, W[:, 0], W[:, 1], MO.clock(f.s.id, t0 + .05 - f.s.t0)) + r.uniform(-.3, .7, n)          # out of the water that is really there
    spray3(f, W, V, tb, r.uniform(*life, n), size[0] + (size[1] - size[0]) * r.random(n) ** 2.6, al); m = int(420 * mist)
    if m: i = r.integers(0, n, m); spray3(f, W[i], V[i] * .8, tb[i], r.uniform(1.0, 2.4, m), r.uniform(.5, 1.4, m), .10, drag=1.3, g=2.2)


def bow_spray(f, src, rate=900, life=(.4, 1.0), v=(4, 8), up=(2, 6), size=(.04, .16), seed=5, al=.5, kind="n", y0=8.0, y1=19.0, mist=.12, head=1.0):
    """Spray that keeps flying off a moving nose; src(t) = the ship at that time."""
    T = life[1]; n0, n1 = int((f.t - T) * rate), int(f.t * rate); n = n1 - n0; r = np.random.default_rng(seed * 1000003 + 1); idx = np.arange(n0, n1); h = lambda k: np.modf(np.abs(np.sin(idx * (12.9898 + k * 3.17) + seed + k) * 43758.5453))[0]; tb = idx / rate; y = y0 + (y1 - y0) * h(1) ** .6; s = np.where(h(2) > .5, 1.0, -1.0); hw = half(kind, y, np.full(n, .4)); P = np.stack([s * (hw + .05), y, .2 + .6 * h(3)], 1); V = np.stack([s * (v[0] + (v[1] - v[0]) * h(4)), -2.0 * h(5) + 2.0, up[0] + (up[1] - up[0]) * h(6) ** 1.4], 1); W = np.zeros_like(P); U = np.zeros_like(V)
    for a in np.array_split(np.arange(n), 14):
        if len(a): c = src(float(tb[a].mean())); R = MO.rot(c); W[a] = P[a] @ R.T + MO.pos(c); U[a] = V[a] @ R.T
    keep = W[:, 2] < 6; w = OC.height(f.seaname, W[:, 0], W[:, 1], MO.clock(f.s.id, f.t - f.s.t0)); W[:, 2] = np.maximum(W[:, 2] * 0 + w + .1, np.minimum(W[:, 2], w + 1.5)); q = np.stack([W, U], 0); L = life[0] + (life[1] - life[0]) * h(7); spray3(f, W, U, tb, L, size[0] + (size[1] - size[0]) * h(8) ** 2.4, al * keep)
    i = idx % 12 == 0
    if mist > 0 and i.any(): spray3(f, W[i], U[i] * .5, tb[i], L[i] * 1.3, .35 + .7 * h(9)[i], mist, drag=1.6, g=2.0)


def spindrift(f, y0=-40, y1=90, x0=-60, x1=60, n=900, seed=8, al=.22, size=(.10, .5), zmin=2.6):
    """Foam blown off the tops of the big waves."""
    T = MO.clock(f.s.id, f.t - f.s.t0); r = np.random.default_rng(seed); x, y = r.uniform(x0, x1, n), r.uniform(y0, y1, n); ph = r.random(n); u = (ph + f.t * .9) % 1.0; h = OC.height(f.seaname, x, y, T - u * .7); ok = h > zmin; P = np.stack([x, y, h + .15 + u * r.uniform(.2, 1.4, n)], 1) + np.stack([0 * u, -5.0 * u, 0 * u], 1); P = P[ok]; u = u[ok]; S = r.uniform(*size, n)[ok]; A_ = al * np.sin(np.pi * u) * np.clip((h[ok] - zmin) / 1.0, 0, 1)

    def fn(L_, z): X1, Y1, d = f.cam.project(P); A = np.zeros(z.shape, f32); o = np.argsort(-d); _splat(A, np.ascontiguousarray(z, f32), X1[o], Y1[o], d[o], (S * (1 + u) * f.cam.fpx / np.maximum(d, .3))[o], A_[o]); A = A[..., None]; return (L_ * (1 - A) + np.array(SPRAYC[f.seaname], f32) * A).astype(f32)
    if len(P): f.lin.append(fn)


def rolls(f, P, V, t0, seed=1, s=.30, g=9.8, spin=300, life=2.5, where="front", trail_=False, wind=(0, 0, 0)):
    """Toilet rolls that fly: P, V = lists of world points and speeds."""
    q = f.t - t0
    if q <= 0 or q > life: return
    r = np.random.default_rng(seed)
    for i, (p, v) in enumerate(zip(P, V)): X_ = np.asarray(p, float) + np.asarray(v, float) * q + np.array([0, 0, -g / 2]) * q * q; a0, w, sq = r.uniform(0, 360), r.uniform(-1, 1) * spin, r.uniform(.35, 1.0); f.draw((lambda sq: (lambda a: C8.tp(a, sq)))(sq), 0.0, X_, size=s, zf=.1, tilt=a0 + w * q, noshadow=True)


def smoke(f, P, t0, dur=2.0, n=60, r0=.6, r1=9.0, size=(.8, 3.2), up=1.2, alpha=.9, seed=5, c=(1.02, .985, .93), d=(.78, .75, .75), rate=0.0, flat=1.0, sq=1.0):
    """Rolling clouds that run outwards over the ground from t0 on. rate > 0: new ones keep coming for that many seconds."""
    q = f.t - t0
    if q <= 0: return
    g = np.random.default_rng(seed); it = []
    for i in range(n):
        tb = g.random() * rate; a = (q - tb) / dur; th, s, v, w_ = g.uniform(0, 6.28), g.uniform(.45, 1.1), g.random(), g.uniform(0, 360)
        if a <= 0 or a >= 1: continue
        e = 1 - (1 - a) ** 2.6; R_ = lerp(r0, r1, e) * s; it.append((np.asarray(P, float) + np.array([R_ * math.cos(th), sq * R_ * math.sin(th), .3 * size[0] + up * e * v * (1.6 - s) * 2 * flat]), lerp(size[0], size[1], e) * g.uniform(.7, 1.2), alpha * min(1, a * 14) * min(1, (1 - a) * 2.6), i, w_ + 50 * a))
    if it: FX.puff(f, it, c, d)


def trail(f, src, t0, life=1.0, rate=34, size=(.3, 1.6), alpha=.8, seed=3, spread=.12, c=(.99, .98, .97), d=(.70, .72, .78), drift=(0, 0, 0)):
    """Smoke left behind by something that moves: src(t) = where it is born."""
    n0, n1 = int(math.floor((f.t - life - t0) * rate)), int(math.floor((f.t - t0) * rate)); it = []
    for i in range(max(0, n0), n1 + 1):
        g = np.random.default_rng(seed * 991 + i); tb = t0 + i / rate; a = (f.t - tb) / life
        if a < 0 or a > 1: continue
        it.append((np.asarray(src(tb), float) + g.normal(0, spread, 3) * (1 + 3 * a) + np.asarray(drift) * (f.t - tb), lerp(*size, a ** .6) * g.uniform(.8, 1.2), alpha * min(1, a * 10) * (1 - a) ** .8, i, g.uniform(0, 360)))
    if it: FX.puff(f, it, c, d)


# ------------------------------------------------------------------ wind that you can see
def gust(f, path, u0, u1, w=26, c="#ffffff", ink_="#2a6fa8", a=1.0, head=True, where="front"):
    """One drawn stroke of wind with an arrow head: path = points in pixels of 1080, visible from u0 to u1 of the way."""
    u0, u1 = max(0.0, u0), min(1.0, u1)
    if u1 - u0 < .02 or a <= 0: return
    Q = np.array(path, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); s /= s[-1]; from_ = lambda q: np.array([np.interp(q, s, Q[:, 0]), np.interp(q, s, Q[:, 1])]).T

    def fn(D, z):
        l = X.Lay(f.cam); k = f.k; n = 30; P = from_(np.linspace(u0, u1, n)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-6; N = np.stack([-T[:, 1], T[:, 0]], 1); wd = w * .5 * np.sin(np.pi * np.clip(np.linspace(0, 1, n) * .62 + .02, 0, 1)) ** .8; sh = []
        body = smooth([tuple(p) for p in (P + N * wd[:, None]) * k] + [tuple(p) for p in ((P - N * wd[:, None])[::-1]) * k]); sh.append(body)
        if head: e, t, m = P[-1], T[-1], N[-1]; sh.append(poly([tuple(k * (e + t * w * 1.7)), tuple(k * (e + m * w * 1.15 - t * w * .1)), tuple(k * (e + t * w * .25)), tuple(k * (e - m * w * 1.15 - t * w * .1))]))
        p = union(sh); l.c.drawPath(p, X.paint(X.rgb(ink_), .55 * a, 7 * k)); l.c.drawPath(p, X.paint(X.rgb(c), .92 * a)); rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    getattr(f, where).append(fn)


def gusts(f, paths, speed=1.5, L_=.42, w=26, a=1.0, seed=1, c="#ffffff", ink_="#2a6fa8", head=True, where="front"):
    """Several of them, again and again."""
    g = np.random.default_rng(seed)
    for p in paths: ph = g.random(); u = ((f.q * speed + ph) % (1 + L_)); gust(f, p, u - L_, u, w * g.uniform(.75, 1.15), c, ink_, a, head, where)


def shade2d(im, sep=0.0, fade=0.0):
    """An old photo out of a picture: sepia and a little faded."""
    a = im.toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32) / 255; g = (a[..., :3] @ np.array([.30, .59, .11], np.float32))[..., None]; s = g * np.array([1.06, .92, .70], np.float32) + np.array([.10, .07, .03], np.float32); o = a[..., :3] * (1 - sep) + s * sep; o = o * (1 - fade) + np.array([.93, .86, .72], np.float32) * fade; a[..., :3] = np.clip(o, 0, 1); return skia.Image.fromarray(np.ascontiguousarray((a * 255).astype(np.uint8)), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).withDefaultMipmaps()


def tick(q, a, b): return min(1.0, max(0.0, (q - a) / (b - a)))
