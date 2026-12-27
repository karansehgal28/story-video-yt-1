"""Effects of the train film: printed cloth and paper, air, blast, leaves, dust and signs."""
import math, sys
sys.path[:0] = ["/home/claude/jet/" + q for q in ("train", "shots", "art", "comp")]
import cv2, numpy as np, skia
import film3 as M
from film3 import G, back, f32, inn, lerp, nrm, out, pulse, sect, ss
import vfx as X, vol, moves

_img = {}


def img(name, w=0):
    """A printed picture; w = shrink it to this width first (for signs that are small in the frame)."""
    if (name, w) not in _img:
        a = cv2.imread(M.T3 + "tex/" + name + ".png")
        if w: a = cv2.resize(a, (w, int(round(a.shape[0] * w / a.shape[1]))), interpolation=cv2.INTER_AREA); a = np.clip(a * 1.5, 0, 255).astype(np.uint8)      # signs that shine
        _img[(name, w)] = skia.Image.fromarray(np.ascontiguousarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGBA)), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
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


# ------------------------------------------------------------------ the banner across the track
def banner(f, y0=-72.0, hit=0.0, W=6.4, z0=1.55, H=1.92):
    """Hangs across the track; the nose tears it in two at time `hit` and the halves whip away."""
    t = f.t; k = t - hit; r, c = 9, 13
    for sd in (-1, 1):
        r0 = np.random.default_rng(5 + sd); v = np.linspace(0, 1, r); jag = 0.10 * W * np.array([0, .5, -.35, .6, -.1, .45, -.5, .3, 0])[:r] * (0.35 if k > 0 else 0); u = np.linspace(0, 1, c); L = W / 2 + jag
        ph = 0.0 if k <= 0 else math.radians(70) * (1 - math.exp(-12 * k)) + math.radians(10) * math.sin(31 * t + sd) * math.exp(-1.2 * k)
        rr = u[None, :] * L[:, None]; am = 0.05 * u[None, :] if k <= 0 else 0.42 * u[None, :] ** 1.3 * math.exp(-0.7 * k); wv = am * np.sin((9 if k <= 0 else 46) * -t + 5.2 * rr + 1.6 * v[:, None] + sd); dw = np.gradient(wv, axis=1) / np.maximum(np.gradient(rr, axis=1), 1e-3)
        X_ = -sd * 0 + sd * (W / 2) - sd * (rr * math.cos(ph) - wv * math.sin(ph)); Y_ = y0 - (rr * math.sin(ph) + wv * math.cos(ph)); Z_ = z0 + H * (1 - v[:, None]) * np.ones((1, c)) - 0.10 * u[None, :] * (k <= 0) + 0.10 * np.sin(22 * t + 3 * u[None, :]) * (k > 0) * u[None, :]
        P = np.stack([X_, Y_, Z_], -1); tu = (rr / W) if sd < 0 else 1 - rr / W; U = np.stack([tu, np.broadcast_to(v[:, None], rr.shape)], -1); sh = np.clip(0.88 + 0.55 * dw * (1 if sd < 0 else -1), 0.35, 1.0); f.front.append(sheet(f, img("banner"), P, U, light=sh, slack=0.35))

    def poles(D, z):
        l = X.Lay(f.cam)
        for sd in (-1, 1):
            p = skia.Path(); A = f.cam.project(np.array([[sd * (W / 2 + 0.06), y0, -0.4], [sd * (W / 2 + 0.06), y0, z0 + H + 0.35]])); w = 0.13 * f.cam.fpx / float(A[2][0]); p.moveTo(float(A[0][0]), float(A[1][0])); p.lineTo(float(A[0][1]), float(A[1][1])); l.c.drawPath(p, X.paint(X.rgb("#2b1a10"), 1, w * 1.5)); l.c.drawPath(p, X.paint(X.rgb("#c98f4e"), 1, w)); l.c.drawCircle(float(A[0][1]), float(A[1][1]), w * 1.05, X.paint(X.rgb("#2b1a10"), 1)); l.c.drawCircle(float(A[0][1]), float(A[1][1]), w * 0.78, X.paint(X.rgb("#ffcf4a"), 1))
        rgb, a = l.arr(); d = float(A[2][0]); m = (z > d - 0.3).astype(f32); return X.alpha_over(D, rgb * m[..., None], a * m)
    f.front.insert(max(0, len(f.front) - 2), poles)


# ------------------------------------------------------------------ air
def axes(yaw):
    a = math.radians(yaw); d = np.array([-math.sin(a), math.cos(a), 0.0]); return d, np.array([d[1], -d[0], 0.0])


def on(f, s, th=90.0, gap=0.0, i=0):
    """World spot on the skin of the moving train: s metres behind the tip, th degrees round it (90 = top, 0 and 180 = sides)."""
    k, tip, yaw = moves.T(f.s.id, f.t)[i][:3]; d, r = axes(yaw); w, tp, bt = sect(k, max(s, 0.02)); zc = bt + (tp - bt) * 0.47; a = math.radians(th); z = zc + ((tp - zc) if math.sin(a) > 0 else (zc - bt)) * math.sin(a) + gap * math.sin(a)
    tipz = tip[2]; return np.array([tip[0], tip[1], 0.0]) - d * s + r * (w + gap) * math.cos(a) + np.array([0, 0, z + tipz])


def ribbons(f, ths, amt=1.0, s0=-9.0, s1=24.0, gap=0.16, speed=26.0, col="#7fe3ff", core="#ffffff", wid=0.085, seed=3, back_=False, wave=0.05):
    """Calm air: thin bright ribbons that part at the tip and slide along the nose."""
    k, tip, yaw = moves.T(f.s.id, f.t)[0][:3]; d, r = axes(yaw); S = np.concatenate([np.linspace(s0, -0.4, 26), np.linspace(-0.3, 3.0, 22), np.linspace(3.2, s1, 46)]); s_ = np.maximum(S, 0.0); w, tp, bt = (np.array([sect(k, q)[i] for q in np.maximum(s_, 0.01)]) for i in range(3)); zt = float(sect(k, 0.01)[1] + sect(k, 0.01)[2]) / 2; zc = np.where(S < 0, zt, bt + (tp - bt) * 0.47); w, hu, hd = np.where(S < 0, 0, w), np.where(S < 0, 0, tp - zc), np.where(S < 0, 0, zc - bt); g = np.clip((S + 1.5) / 2.1, 0, 1); g = gap * g * g * (3 - 2 * g); cap = 15.0 * f.k        # they part softly in front of the tip and stay slim right at the lens

    def fn(D, z):
        l1, l2 = X.Lay(f.cam), X.Lay(f.cam)
        for i, th in enumerate(ths):
            a = math.radians(th); o = 0.20 + 0.10 * (i % 3); q = np.sin(1.1 * S + 5 * f.t + 2.1 * i) * wave * np.clip(1 - s_ / 14, 0.25, 1); ry = np.sqrt((w + g) ** 2 + o * o) + q; rz = np.sqrt(((hu if math.sin(a) > 0 else hd) + g) ** 2 + o * o) + q
            P = np.array([tip[0], tip[1], tip[2]]) - S[:, None] * d + (ry * math.cos(a))[:, None] * r + np.stack([0 * S, 0 * S, zc + rz * math.sin(a)], 1); x, y, dd, v = X.vis(f.cam, z, P, 0.12); ok = dd > 0.4
            if ok.sum() < 4: continue
            ph = 0.55 * (S + speed * -f.t) * 0.9 + 1.7 * i; pu = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(ph)) ** 2; al = amt * v * pu * np.clip((S - s0) / 3.5, 0, 1) * np.clip((s1 - S) / 6, 0, 1); W_ = cap * np.tanh(wid * f.cam.fpx / np.maximum(dd, 0.4) / cap); pt = np.stack([x, y], 1)[ok]
            X.ribbon(l1.c, pt, W_[ok] * 2.6, X.rgb(col), 0.55 * al[ok], blend=skia.BlendMode.kSrcOver); X.ribbon(l2.c, pt, W_[ok], X.rgb(core), 0.95 * al[ok], blend=skia.BlendMode.kSrcOver)
        a_, m = l1.arr(); D = X.alpha_over(D, a_, m); b_, m = l2.arr(); D = X.alpha_over(D, b_, m); return X.screen(D, b_ * np.array(X.rgb(col), f32) * 0.5, 0.9, 12 * f.k, X.rgb(col))
    f.front.append(fn)


FIRE = vol.ramp((0.0, "#7a1d10", 0.9), (0.20, "#c93a14", 1.0), (0.45, "#ff6a1c", 1.1), (0.70, "#ff8f2e", 1.25), (0.88, "#ffb648", 1.45), (1.0, "#ffd98a", 1.7))
HOT = vol.ramp((0.0, "#6a1c10", 0.9), (0.18, "#c23a14", 1.1), (0.40, "#ff6a1c", 1.3), (0.62, "#ff9a35", 1.6), (0.82, "#ffc864", 2.0), (1.0, "#fff3cc", 3.0))


def blast(f, stage="lin", **kw):
    """Angry orange air. Put into the 3D picture before colour (lin) so that it lights and hides things properly."""
    kw.setdefault("rmp", HOT); kw.setdefault("soft", 0.5); amt, mask = kw.pop("amt", 1.0), kw.pop("mask", None)

    def fn(L, z):
        c, a = vol.blast(f.cam, z, t=f.t, **kw)
        if mask is not None: m = mask(z); c, a = c * m[..., None], a * m
        return vol.put(L, c, a, amt)
    getattr(f, stage).append(fn)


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
