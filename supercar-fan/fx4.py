"""Effects of the supercar film: printed cloth and paper, dust, leaves, fast air."""
import math, sys
sys.path[:0] = ["/home/claude/jet/" + q for q in ("car", "shots", "art", "comp")]
import cv2, numpy as np, skia
import film4 as M
from film4 import back, f32, inn, lerp, nrm, out, pulse, ss
import vfx as X

_img = {}


def img(name, w=0):
    """A printed picture; w = shrink it to this width first (for signs that are small in the frame)."""
    if (name, w) not in _img:
        a = cv2.imread(M.T4 + "tex/" + name + ".png", cv2.IMREAD_UNCHANGED); a = cv2.cvtColor(a, cv2.COLOR_BGR2BGRA) if a.shape[2] == 3 else a
        if w: a = cv2.resize(a, (w, int(round(a.shape[0] * w / a.shape[1]))), interpolation=cv2.INTER_AREA); a = np.clip(a * 1.5, 0, 255).astype(np.uint8)      # signs that shine
        _img[(name, w)] = skia.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
    return _img[(name, w)]


def sheet(f, im, P, U, light=None, alpha=1.0, slack=0.1, edge=None, tex=None):
    """Printed cloth or paper. P (r,c,3) world points, U (r,c,2) picture position 0..1, light (r,c) 0..2."""
    r, c = P.shape[:2]; iw, ih = (im.width(), im.height()) if im is not None else (1, 1)

    def fn(D, z):
        x, y, d = f.cam.project(P); n = r * c; l = X.Lay(f.cam)
        if np.min(d) < 0.15: return D
        pos = [skia.Point(float(a), float(b)) for a, b in zip(x.ravel(), y.ravel())]; txs = [skia.Point(float(a) * iw, float(b) * ih) for a, b in U.reshape(-1, 2)]; L = np.clip(np.ones((r, c)) if light is None else light, 0, 1); cl = [int(skia.Color4f(float(v), float(v), float(v), 1).toColor()) for v in L.ravel()]; ix = []
        o = []
        for i in range(r - 1):
            for j in range(c - 1): o.append((float(d[i:i + 2, j:j + 2].mean()), i, j))
        for _, i, j in sorted(o, reverse=True): a, b, e, g = i * c + j, i * c + j + 1, (i + 1) * c + j, (i + 1) * c + j + 1; ix += [a, b, g, a, g, e]
        p = skia.Paint(AntiAlias=True, Alphaf=alpha); p.setShader(im.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)))
        l.c.drawVertices(skia.Vertices(skia.Vertices.kTriangles_VertexMode, pos, txs, cl, ix), p, skia.BlendMode.kModulate)
        if edge:
            q = [(0, j) for j in range(c)] + [(i, c - 1) for i in range(1, r)] + [(r - 1, j) for j in range(c - 2, -1, -1)] + [(i, 0) for i in range(r - 2, 0, -1)]; path = skia.Path(); path.addPoly([pos[i * c + j] for i, j in q], True); l.c.drawPath(path, X.paint(X.rgb(edge[0]), alpha, edge[1] * f.cam.fpx / float(d.mean())))
        rgb, a = l.arr(); m = (z > float(d.mean()) - slack).astype(f32); return X.alpha_over(D, rgb * m[..., None], a * m)
    return fn


def quad(f, name, A, B, C_, D_, alpha=1.0, w=0):
    """Flat picture between four world corners (top left, top right, bottom left, bottom right)."""
    A, B, C_, D_ = (np.asarray(q, float) for q in (A, B, C_, D_)); P = np.array([[A, B], [C_, D_]]); U = np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float); return sheet(f, img(name, w), P, U, alpha=alpha)


# ------------------------------------------------------------------ things that fly
LEAF = ("#6fae2e", "#9fcf3a", "#3f7f24", "#d8d24a", "#f7a8c4", "#ffd0e0")


def leaves(f, P, V, t0, n=60, seed=1, sp=2.0, up=2.0, size=0.10, drag=1.5, g=1.2, life=2.5, box=0.6, cols=LEAF, loop=None, wind=(0, 0, 0)):
    """Leaves and petals torn off by moving air."""
    q = f.t - t0
    if q <= 0 and loop is None: return
    r = np.random.default_rng(seed); ag = np.full(n, q) if loop is None else (q + r.uniform(0, loop, n)) % loop; W_ = np.asarray(wind, float); V0 = np.asarray(V, float) + r.normal(0, 1, (n, 3)) * sp + np.array([0, 0, up]); S = np.asarray(P, float) + r.uniform(-1, 1, (n, 3)) * box + (V0 - W_) * ((1 - np.exp(-drag * ag)) / drag)[:, None] + W_ * ag[:, None] + np.array([0, 0, -g / 2]) * (ag ** 2)[:, None]; ph, fr = r.uniform(0, 6.28, (n, 3)), r.uniform(5, 16, (n, 3)); S += 0.12 * np.sin(ph + fr * ag[:, None] * 0.6); ci = r.integers(len(cols), size=n); z_ = size * r.uniform(0.6, 1.4, n)

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, S, 0.15)
        for i in range(n):
            if not v[i] or d[i] < 0.5: continue
            s = z_[i] * f.cam.fpx / d[i]; al = min(1.0, ag[i] * 12) * min(1.0, (life - ag[i]) * 3)
            if al <= 0 or s < 0.8: continue
            p = skia.Path(); p.moveTo(-s, 0); p.quadTo(0, -s * 0.72, s, 0); p.quadTo(0, s * 0.72, -s, 0); l.c.save(); l.c.translate(float(x[i]), float(y[i])); l.c.rotate(math.degrees(ph[i, 0] + fr[i, 0] * ag[i])); l.c.scale(1, abs(math.cos(ph[i, 1] + fr[i, 1] * ag[i])) * 0.85 + 0.15); l.c.drawPath(p, X.paint(X.rgb(cols[ci[i]]), al)); l.c.restore()
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.front.append(fn)


def puff(f, items, c=(0.98, 0.93, 0.84), d=(0.60, 0.54, 0.50)): f.front.append(lambda D, z: X.dust(D, f.cam, z, items, c, d))


def ring(f, P, axis, r0, r1, t0, dur, n=44, size=(0.4, 1.1), alpha=0.6, seed=3, fwd=0.0, c=(0.98, 0.93, 0.84), d=(0.60, 0.54, 0.50), half=False):
    """Dust shooting outwards in a ring (axis = direction the ring faces)."""
    q = (f.t - t0) / dur
    if q <= 0 or q >= 1: return
    ax = nrm(axis); a = nrm(np.cross(ax, [0, 0, 1])); b = np.cross(a, ax); r = np.random.default_rng(seed); it = []; e = 1 - (1 - q) ** 2.6
    for i in range(n):
        th = (math.pi if half else 2 * math.pi) * (i + r.random()) / n; R = lerp(r0, r1 * r.uniform(0.75, 1.15), e); it.append((np.asarray(P, float) + a * R * math.cos(th) + b * R * math.sin(th) + ax * (fwd * e * r.uniform(0.4, 1.2)), lerp(size[0], size[1], e) * r.uniform(0.7, 1.3), alpha * (1 - q) ** 1.2 * min(1, q * 14), i, r.uniform(0, 360) + 140 * q))
    puff(f, it, c, d)


def streaks(f, P, V, n, seed, t0, life, w=0.05, L=0.05, col="#fff3da", a=0.8, sp=1.0, box=1.0):
    """Fast air: short bright lines moving through the world."""
    q = f.t - t0
    if q <= 0: return
    r = np.random.default_rng(seed); b = r.uniform(0, life, n); ag = (q - b) % life; ok0 = q > b; S = np.asarray(P, float) + r.uniform(-1, 1, (n, 3)) * box; V_ = np.asarray(V, float) * r.uniform(0.7, 1.3, (n, 1)) + r.normal(0, sp, (n, 3)); A, B = S + V_ * ag[:, None], S + V_ * np.maximum(0, ag - L)[:, None]

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, A, 0.2); x0, y0, d0 = f.cam.project(B)
        for i in range(n):
            if ok0[i] and v[i] and d0[i] > 0.3: u = ag[i] / life; l.c.drawLine(float(x0[i]), float(y0[i]), float(x[i]), float(y[i]), X.paint(X.rgb(col), a * math.sin(math.pi * u) ** 0.6 * min(1.0, max(0.0, (d[i] - 0.5) / 1.5)), min(9.0 * f.k, max(1.0, w * f.cam.fpx / d[i]))))        # one right in front of the lens must not become a plank
        rgb, a_ = l.arr(); return X.alpha_over(D, rgb, a_)
    f.front.append(fn)


def quakes(f, C, n=3, a=0.6, amp=9.0, t0=0.0, speed=1500.0, w=130.0):
    """The air itself shakes: a bent ring that races outwards from a pixel spot (1080 wide picture)."""
    q = f.t - t0
    if q <= 0: return

    def fn(D, z):
        h, wd = D.shape[:2]; yy, xx = np.mgrid[0:h, 0:wd].astype(f32); dx, dy = xx - C[0] * f.k, yy - C[1] * f.k; R = np.sqrt(dx * dx + dy * dy) + 1e-3; o = 0
        for i in range(n): u = (R - (speed * (q - 0.10 * i)) * f.k) / (w * f.k); o = o + np.exp(-u * u) * np.sign(-u) * np.minimum(1, np.abs(u) * 2) * (0.75 ** i)
        o = o * amp * f.k * math.exp(-2.2 * q); return cv2.remap(np.ascontiguousarray(D, f32), xx + o * dx / R, yy + o * dy / R, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f.post.append(fn)
