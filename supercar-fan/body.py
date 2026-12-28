"""Shape of the two supercars as one smooth distance function each, turned into a fine mesh with exact normals.
Front is +y, z up, wheels stand on z = 0, X = |x|.  body.make(kind, step) -> dict of arrays (cached in tex/)."""
import math, os
import numpy as np
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes

C4 = "/home/claude/jet/car/"
f32 = np.float32
FA, RA = (1.38, 0.385), (-1.30, 0.410)              # axles: y, wheel radius
FRA, RRA = 0.426, 0.462                             # arch radii
from fandim import FZ as FANZ, HOLE_R as FANR             # hole for the fan: height of its middle, radius


def spl(pts):
    p = np.array(sorted(pts), float); f = PchipInterpolator(p[:, 0], p[:, 1], extrapolate=True); x = np.linspace(p[0, 0] - 0.4, p[-1, 0] + 0.4, 900); y = f(np.clip(x, p[0, 0], p[-1, 0])); return lambda q: np.interp(q, x, y).astype(f32)


def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k): return -smin(-a, -b, k)


def gs(d, s): return np.exp(-(d / s) ** 2)


def bell(u): u = np.clip(np.abs(u), 0, 1); return (1 - u * u) ** 2


def rbox(X, y, z, c, h, r):
    a, b, d = np.abs(X - c[0]) - h[0] + r, np.abs(y - c[1]) - h[1] + r, np.abs(z - c[2]) - h[2] + r
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2 + np.maximum(d, 0) ** 2) + np.minimum(np.maximum(a, np.maximum(b, d)), 0) - r


def ell(X, y, z, c, r):
    p, q, s = (X - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]; k0 = np.sqrt(p * p + q * q + s * s); k1 = np.sqrt((p / r[0]) ** 2 + (q / r[1]) ** 2 + (s / r[2]) ** 2) + 1e-6; return k0 * (k0 - 1) / k1


def poly(u, v, P):
    """Signed distance to a polygon in the plane, positive inside."""
    P = np.asarray(P, float); d = np.full(np.shape(u), 1e9, f32); s = np.zeros(np.shape(u), bool); n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; e = b - a; wu, wv = u - a[0], v - a[1]; t = np.clip((wu * e[0] + wv * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wu - e[0] * t) ** 2 + (wv - e[1] * t) ** 2)
        c = (a[1] <= v) & (b[1] > v) | (b[1] <= v) & (a[1] > v); q = np.where(c, a[0] + (v - a[1]) * e[0] / (e[1] if abs(e[1]) > 1e-9 else 1e-9), 1e9); s ^= c & (u < q)
    return np.where(s, 1, -1) * np.sqrt(d)


class Car:
    """kind 'w' the white closed one, 'r' the red open one."""

    def __init__(self, kind):
        self.kind = kind; w = kind == "w"
        self.W = spl([(-2.17, .90), (-1.9, .97), (-1.3, 1.03), (-.7, .985), (0, .94), (.6, .935), (1.0, .965), (1.38, .985), (1.75, .95), (2.0, .86), (2.15, .74), (2.28, .50)] if w else
                     [(-2.25, .93), (-1.9, 1.0), (-1.3, 1.045), (-.7, .985), (0, .945), (.6, .945), (1.0, .98), (1.38, 1.0), (1.75, .96), (2.05, .82), (2.25, .62), (2.40, .34)])
        self.Zt = spl([(2.28, .47), (2.15, .55), (1.9, .635), (1.5, .715), (1.1, .775), (.6, .83), (0, .865), (-.6, .895), (-1.2, .93), (-1.7, .945), (-2.17, .93)] if w else
                      [(2.40, .40), (2.25, .46), (1.9, .555), (1.5, .645), (1.1, .73), (.6, .82), (0, .87), (-.6, .905), (-1.2, .95), (-1.7, .97), (-2.25, .955)])
        self.Zb = spl([(2.4, .20), (2.0, .15), (1.5, .13), (-1.2, .13), (-1.6, .17), (-2.25, .40)])
        self.A = spl([(.05, .09), (.2, .055), (.35, .03), (.5, .012), (.62, 0), (.74, .006), (.85, .04), (.95, .10), (1.05, .18), (1.2, .30)])
        self.Zg = spl([(1.24, .765), (1.0, .885), (.7, 1.065), (.4, 1.235), (.1, 1.340), (-.2, 1.385), (-.5, 1.385), (-.85, 1.34), (-1.2, 1.235), (-1.55, 1.10), (-1.9, .975), (-2.1, .90)])
        self.wg = spl([(1.24, .44), (1.0, .605), (.7, .710), (.3, .765), (-.2, .780), (-.7, .735), (-1.2, .60), (-1.7, .42), (-2.1, .28)])
        self.nose, self.tail = (2.28, -2.17) if w else (2.40, -2.25)

    # ---- pieces
    def arches(self, X, y, z):
        df, dr = np.sqrt((y - FA[0]) ** 2 + (z - FA[1]) ** 2), np.sqrt((y - RA[0]) ** 2 + (z - RA[1]) ** 2); return df, dr

    def lower(self, X, y, z):
        df, dr = self.arches(X, y, z); w = self.kind == "w"
        W = self.W(y) - self.A(z) - (.060 if w else .075) * gs(z - .42, .13) * bell((y - .1) / 1.05) + .030 * (gs(df - FRA - .03, .05) + gs(dr - RRA - .03, .055)) * (z > .10)
        top = self.Zt(y) + (.150 if w else .215) * gs(X - .82, np.where(X < .82, .27, .17)) * bell((y - 1.36) / (.70 if w else .74)) + (.120 if w else .150) * gs(X - .84, np.where(X < .84, .26, .20)) * bell((y + 1.28) / .84) + .035 * gs(y - self.tail - .06, .10) - .020 * gs(X - .46, .20) * bell((y - 1.5) / .6)
        f = smax((X - W) * .96, (z - top) * .92, .10); f = smax(f, self.Zb(y) - z, .05); f = smax(f, y - self.nose + .25 * (z - .33) ** 2, .11); f = smax(f, self.tail + .16 * np.clip(.95 - z, 0, 1) ** 2 - y, .035); return f

    def green(self, X, y, z):
        w = self.wg(y) - .36 * np.maximum(z - .87, -.06) - .35 * np.maximum(0, z - 1.12) ** 2; f = smax((X - w) * .93, (z - self.Zg(y) + .13 * X * X) * .86, .13); return np.maximum(f, np.maximum(y - 1.22, .72 - z))

    def boss(self, X, y, z):
        """Round spine in the middle of the white car's tail, where the fan goes."""
        k = np.clip((y + 1.80) / 1.15, 0, 1); return np.maximum(np.sqrt(X * X + (z - FANZ + .10 * k) ** 2) - .352 + .40 * k ** 1.4, np.maximum(self.tail + .050 - y, y + .80))

    def cuts(self, X, y, z):
        """Everything that is cut away; every entry is negative inside the cut."""
        df, dr = self.arches(X, y, z); w = self.kind == "w"; q = {}
        q["fa"] = smax(df - FRA, .69 - X, .02); q["ra"] = smax(dr - RRA, .60 - X, .02)
        q["mouth"] = rbox(X, y, z, (0, 2.30, .275), (.43 if w else .34, .26, .050), .035); q["side"] = rbox(X, y, z, (.68, 2.12, .285), (.125, .32, .075), .05)
        q["scoop"] = ell(X, y, z, (1.05, -.66, .53), (.17, .36, .155) if w else (.20, .42, .18))
        q["tail"] = rbox(X, y, z, (0, self.tail - .02, .655), (.80, .085, .150), .05)
        if not w: q["pit"] = rbox(X, y, z, (0, .02, 1.02), (.63, .64, .60), .12)
        return q

    def f(self, X, y, z, hole=0.0, slot=0.0, parts=False):
        lo = self.lower(X, y, z); g = self.green(X, y, z)
        if self.kind == "w": b = smin(smin(lo, g, .030), self.boss(X, y, z), .075)
        else:
            hump = ell(X, y, z, (.37, -1.02, .93), (.23, .62, .245)); b = smin(lo, hump, .07)
        c = self.cuts(X, y, z)
        for k, q in c.items(): b = smax(b, -q, .012 if k in ("fa", "ra") else .020)
        if hole or slot:
            r = np.sqrt(X * X + (z - FANZ) ** 2); th = np.arctan2(z - FANZ, X); rr = FANR + .006 * np.sin(9 * th + 1) + .004 * np.sin(23 * th + y * 9)
            if hole: h = np.maximum(r - rr, y + 1.42); c["hole"] = h; b = np.maximum(b, -h)
            if slot: h = np.maximum(np.abs(r - rr) - .013, np.maximum(y + 1.55, slot - th)); c["slot"] = h; b = np.maximum(b, -h)
        return (b, lo, g, c) if parts else b


def _grid(car, step):
    x = np.arange(0, 1.14, step); y = np.arange(car.tail - 4.5 * step, car.nose + 5 * step, step); z = np.arange(.06, 1.46, step); return x, y, z


DOOR = {"w": [(.80, .84), (.74, .55), (.66, .30), (.58, .235), (-.36, .235), (-.46, .34), (-.40, .60), (-.30, .90), (.2, .95), (.80, .90)], "r": [(.70, .80), (.66, .50), (.58, .26), (-.40, .26), (-.50, .36), (-.42, .62), (-.36, .85), (.1, .87)]}


def make(kind, step=.0125, hole=0, slot=0.0, tag=""):
    p = f"{C4}tex/body_{kind}{tag}_{int(step * 1e4)}.npz"
    if os.path.exists(p): return dict(np.load(p))
    c = Car(kind); x, y, z = _grid(c, step); Xg, Yg, Zg_ = np.meshgrid(x.astype(f32), y.astype(f32), z.astype(f32), indexing="ij")
    D = np.empty(Xg.shape, f32)
    for i in range(0, len(x), 12): D[i:i + 12] = c.f(Xg[i:i + 12], Yg[i:i + 12], Zg_[i:i + 12], hole=hole, slot=slot)
    F = np.concatenate([D[:0:-1], D], 0); V, T, _, _ = marching_cubes(F, 0.0, spacing=(step,) * 3); V = V + [-(len(x) - 1) * step, y[0], z[0]]; V = V.astype(f32)
    q = lambda P: c.f(np.abs(P[:, 0]), P[:, 1], P[:, 2], hole=hole, slot=slot); e = .003; N = np.stack([q(V + np.eye(3, dtype=f32)[k] * e) - q(V - np.eye(3, dtype=f32)[k] * e) for k in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    V = V - N * q(V)[:, None] * .9                                         # onto the exact surface
    a = V[T]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); bad = (n * N[T[:, 0]]).sum(1) < 0; T[bad] = T[bad][:, ::-1]
    X, Y, Z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; b, lo, g, cu = c.f(X, Y, Z, hole=hole, slot=slot, parts=True)
    # windows of the white car
    if kind == "w":
        A, B = np.array((1.07, .80)), np.array((.205, 1.315)); t = (B - A) / np.linalg.norm(B - A); dp = (Y - A[0]) * -t[1] * -1 - (Z - A[1]) * -t[0] * -1; dp = (Y - A[0]) * t[1] - (Z - A[1]) * t[0]      # ahead of the pillar line > 0
        belt = lo - .030; rail = c.Zg(Y) - .100 - Z - .02 * bell((Y + .4) / 1.2); ws = np.minimum(np.minimum(dp - .020, belt), Y - .235 + .10 * X * X); sd = np.minimum(np.minimum(-dp - .024, belt), np.minimum(rail, X - .30)); s1 = np.minimum(sd, Y + .62); s2 = np.minimum(sd, np.minimum(-.665 - Y, Y + 1.42))
        gls = np.maximum(ws, np.maximum(s1, s2)); gls = np.where(g < lo + .012, gls, -1).astype(f32); lou = np.where((g < lo + .02) & (X < .5), np.minimum(np.minimum(-1.02 - Y, Y + 1.98), .33 + .10 * (Y + 1.4) - X), -1)
    else: gls = np.full(len(V), -1, f32); lou = np.where((Z > .7), np.minimum(np.minimum(-1.45 - Y, Y + 2.02), .20 - X), -1)
    trm = np.maximum.reduce([.008 - q for k, q in cu.items() if k not in ("hole", "slot")] + [.205 + .02 * np.clip(-Y - 1.2, 0, 1) - Z, np.where(np.abs(N[:, 2]) > .5, lou, -1)])
    raw = np.maximum.reduce([.006 - q for k, q in cu.items() if k in ("hole", "slot")] + [np.full(len(V), -1, f32)])
    deep = -np.minimum(lo, g); trm = np.maximum(trm, np.minimum(raw, deep - .030)); raw = np.minimum(raw, .030 - deep)          # bare metal only at the edge, dark further in
    door = np.where(X > .55, poly(Y, Z, DOOR[kind]), -1); hood = np.where((Z > .5) & (lo < g), poly(X, Y, [(-.60, 1.02), (.60, 1.02), (.50, 1.75), (.36, 2.06), (-.36, 2.06), (-.5, 1.75)]), -1); pan = np.maximum(door, hood); pan = np.where(gls > -.03, -1, pan)
    d = dict(V=V, T=T.astype(np.int32), N=N.astype(f32), gls=gls.astype(f32), trm=trm.astype(f32), raw=raw.astype(f32), pan=pan.astype(f32)); np.savez(p, **d); return d


if __name__ == "__main__":
    import sys, time
    st = float(sys.argv[1]) if len(sys.argv) > 1 else .025
    for k in ("w", "r"): t = time.time(); d = make(k, st, tag="t"); print(k, len(d["V"]), len(d["T"]), d["V"].min(0), d["V"].max(0), "%.1fs" % (time.time() - t))
