"""Tools for the acting of the submarine film: cable, glass dome, bubbles, mud, water, northern lights, screens."""
import math, os, sys
sys.path.insert(0, "/home/claude/jet/sub")
import plan, motion5 as MO, film5 as M5
import cv2, numpy as np, skia
import act4 as A4
from act4 import (M, X, FX, C, C5, C3, rig, wob, blink, loud, px, gp, dp, sz, light, glint, confetti, wind_lines, spray, rays, ink_lines, tool, turn, ray, capsule, cloth, union)
from film5 import HR, B, back, f32, inn, lerp, nrm, out, pulse, ss
from ink import INK, Art, col, mix, op_and, op_or, op_sub, oval, poly, rrect, smooth
import cast6 as C6, craft_dim as CD
T5 = M5.T5
SEA = -1.3


# ------------------------------------------------------------------ mud floor (same numbers as deep.py)
def floor_z(x, y):
    from noise5 import fbm
    x, y = np.asarray(x, float), np.asarray(y, float); far = np.clip((np.hypot(x, y * 1.2) - 26) / 40, 0, 1); return .16 * fbm(x, y, .10, 3, 4) + .05 * fbm(x, y, .7, 7, 3) + 7.0 * far ** 1.6 * (.35 + fbm(x, y, .025, 11, 4) + .4) - .02


# ------------------------------------------------------------------ pictures as textures
def pic(w, h, fn, res=220):
    """skia image painted by fn(Art) on a w x h canvas whose origin is the middle."""
    a = Art(w, h, w / 2, h / 2, res); fn(a); return a.surf.makeImageSnapshot().withDefaultMipmaps()


def panel(f, im, c, r, u, w, h, where="front", alpha=1.0, slack=.06):
    """Flat picture in the world: middle c, right r, up u, size w x h metres."""
    c, r, u = (np.asarray(q, float) for q in (c, r, u)); A = c - r * w / 2 + u * h / 2; P = np.array([[A, A + r * w], [A - u * h, A - u * h + r * w]]); U = np.array([[[0, 0], [1, 0]], [[0, 1], [1, 1]]], float); getattr(f, where).append(FX.sheet(f, im, P, U, alpha=alpha, slack=slack))


_wh = None


def wheel_img():
    """The truck's wheel seen straight from the side, as a picture."""
    global _wh
    if _wh is None:
        import look
        e = look.load(T5 + "tex/wheel.exr"); a = np.clip(e["a"], 0, 1); c = M5.fast.agx(np.ascontiguousarray(e["rgb"] * 1.0, f32), .8); im = np.dstack([np.clip(c, 0, 1), a]); im[..., :3] *= a[..., None]; _wh = skia.Image.fromarray(np.ascontiguousarray((im * 255).astype(np.uint8)), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
    return _wh


def wheel2(a, r, rot=0.0):
    """Painter: the wheel, middle at the origin."""
    im = wheel_img(); k = r * 2.12 / im.width(); a.c.save(); a.c.rotate(rot); a.c.scale(k, k); a.c.drawImage(im, -im.width() / 2, -im.height() / 2, skia.SamplingOptions(skia.CubicResampler.Mitchell())); a.c.restore()


# ------------------------------------------------------------------ glass
def dome(f, k="y", amt=1.0, c=None):
    """The big window of the wheeled one: thin glass that shows sky at its edge and two bright reflections."""
    c = c or f.thing(k); R = MO.rot(c).astype(f32); O = MO.world(c, CD.DOME[0]); rad = CD.DOME[1]

    def fn(D, z):
        cam = f.cam; h, w = z.shape; xc, yc, d = cam.project(O); d = float(d)
        if d < .3: return D
        r = rad * cam.fpx / max(.4, d - .4) * 1.15; x0, x1, y0, y1 = max(0, int(xc - r)), min(w, int(xc + r) + 1), max(0, int(yc - r)), min(h, int(yc + r) + 1)
        if x1 - x0 < 4 or y1 - y0 < 4: return D
        V = cam.rays()[y0:y1, x0:x1].astype(f32); n = np.linalg.norm(V, axis=-1, keepdims=True); V = V / n; q = (cam.loc - O).astype(f32); b = V @ q; di = b * b - (q @ q - rad * rad); e = 2.2 / (rad * cam.fpx / d); cov = np.clip(di / (2 * rad * rad * e) + .5, 0, 1); s = -b - np.sqrt(np.maximum(di, 0)); P = cam.loc.astype(f32) + V * s[..., None]; N = (P - O.astype(f32)) / rad; L = N @ R; ok = np.clip(L[..., 1] / .03 + .5, 0, 1) * cov * (s > 0) * np.clip(((z[y0:y1, x0:x1] * n[..., 0]) - s) / .10 + .5, 0, 1); ca = np.clip(-(V * N).sum(-1), 0, 1); fr = .05 + .75 * (1 - ca) ** 3.2; Rf = V + 2 * ca[..., None] * N
        if f.wet: sky = np.array((.20, .50, .62), f32) * .55; k1 = .5
        elif f.s.set == "shop": sky = np.array((1.0, .86, .68), f32) * .8; k1 = 1
        else: sky = np.array((.90, .96, 1.0), f32); k1 = 1
        up = np.clip(.5 + .7 * Rf[..., 2], 0, 1)[..., None]; add = sky * fr[..., None] * (.35 + .65 * up)
        # two painted highlights in the drawn style, fixed to the lens side
        a_, b_ = N @ cam.r.astype(f32), N @ cam.u.astype(f32); th = np.arctan2(b_, a_); ra = np.hypot(a_, b_); arc = np.exp(-((ra - .80) / .035) ** 4) * np.clip(1 - np.abs(th - 2.35) / .42, 0, 1) ** .5 + .8 * np.exp(-((ra - .80) / .030) ** 4) * np.clip(1 - np.abs(th - 1.70) / .10, 0, 1) ** .5 + .45 * np.exp(-((ra - .86) / .025) ** 4) * np.clip(1 - np.abs(th + .75) / .30, 0, 1) ** .5; add = add + arc[..., None] * np.array((1, 1, 1), f32) * .62 * k1; m = (ok * amt)[..., None]; D[y0:y1, x0:x1] = 1 - (1 - D[y0:y1, x0:x1]) * (1 - np.clip(add, 0, 1) * m); return D
    f.front.append(fn)


def crew(f, c=None, who="hero", size=.27, mate=None, **pose):
    """Him at the wheel behind the glass (and the sailor beside him); seen from the side they sit further forward."""
    c = c or f.thing("y"); O = MO.world(c, CD.DOME[0]); ax = MO.rot(c) @ np.array([0, 1.0, 0]); vw = nrm(f.cam.loc - O); side = float(np.sqrt(max(0, 1 - (vw @ ax) ** 2))); side = max(0.0, (side - .45) / .55); size = size * (1 - .16 * side); sgn = np.sign((ax @ f.cam.r) or 1); H0 = MO.world(c, [0, 2.35 + .52 * side, CD.HZ + .20]); pose.setdefault("legfn", C.NOLEGS)
    k = dict(lid=.36, mouth="smirk", hl=(-.62, 1.72), hr=(.62, 1.72), sl="fist", sr="fist", look=0.0); k.update(pose); k.setdefault("t", f.t); p = rig.pose(who, **k); x0 = .75 * (1 - side) if mate else 0.0

    def paint(a):
        cam = f.cam; x, y, d = cam.project(O); hx, hy, hd = cam.project(H0); s = size * cam.fpx / float(hd); ox, oy, R = (float(x) - float(hx)) / s, (float(y) - float(hy)) / s, 1.03 * cam.fpx / float(d) / s; clip = op_and(oval(ox, oy, R), rrect(-6, -9, 12, 11.6, .1)) if side < .3 or not mate else op_and(oval(ox, oy, R), rrect(-6, -9, 12, 11.6, .1))
        with a.clip(clip):
            if mate:
                with a.at(-1.55 + x0 if side < .3 else -sgn * 1.55, .10, 0, .90, .90): C6.sailor(a, f.t, **mate)
            with a.at(x0, 0): rig.painter(who, p)(a)
        with a.at(x0, 1.86): o2 = oval(0, 0, .70, .28); a.ink(o2, .17, INK, bias=0); a.ink(o2, .085, "#ffd23f", bias=0); [rig.fist(a, s_ * .62, -.10, -90 + 20 * s_, s_, .9) for s_ in (-1, 1)]
        w0, w1 = (-2.55 + x0, 1.35 + x0) if side < .3 else (-1.45, 1.25)
        with a.clip(oval(ox, oy, R)): a.shape(rrect(w0, 2.12, w1 - w0, .92, .30), "#2f5a66", .062, shade="#0f2630", sa=.6, sdx=.08, sdy=.12, sblur=.08, lite="#a8dce8", la=.7); [a.shape(oval(w0 + .42 + .42 * i, 2.52, .12), cc, .036, lite="#ffffff", la=.7) for i, cc in enumerate(("#ffd23f", "#5fd35a", "#ff5a4a"))]; a.shape(rrect(w1 - 1.05, 2.34, .72, .42, .08), "#7fe8d8", .036, lite="#ffffff", la=.6)
    f.draw(paint, 0.0, H0, size=size, zf=.75, noshadow=True)


# ------------------------------------------------------------------ the cable on the sea floor
RC = .075


def cable_y(x): return -4.45 * MO.ss(x, 5.0, 11.5) + .16 * math.sin(.7 * x) * min(1, abs(x) / 3)


def cable_pts(side, end=None, x0=.12, far=46.0, stretch=1.3):
    """Middle line of one half, from its end (x0 from the break, or a world point) outwards."""
    x = side * np.concatenate([np.linspace(x0, 3, 34), np.linspace(3.1, far, 90)]); y = np.array([cable_y(a) for a in x]); z = floor_z(x, y) + RC * .8; P = np.stack([x, y, z], 1)
    if end is not None: s = np.abs(x) - abs(x[0]); k = np.clip(1 - s / stretch, 0, 1); k = k * k * (3 - 2 * k); P = P + (np.asarray(end, float) - P[0]) * k[:, None]
    return P


def tube(f, P, r=RC, col=(.80, .10, .05), glow=None, frayed=True, wires=True):
    """Puts a round cable into the picture before the water is added. glow(points) -> 0..1 light inside it."""
    P = np.asarray(P, float); Q = np.concatenate([P[:-1] + (P[1:] - P[:-1]) * u for u in (0,)] + [P[-1:]]); g = np.zeros(len(Q)) if glow is None else np.asarray(glow(Q), float)

    def fn(L, z):
        cam = f.cam; h, w = z.shape; x, y, d = cam.project(Q); ok = d > .25; m = np.zeros((h, w), f32); al = np.zeros((h, w, 3), f32); zz = np.full((h, w), 1e6, f32); col_ = np.array(col, f32); idx = [i for i in range(len(Q) - 1) if ok[i] and ok[i + 1]]; idx.sort(key=lambda i: -d[i]); S = 8
        sh = np.zeros((h, w), f32)
        for i in idx: wd = max(1, int(round(2.9 * r * cam.fpx / d[i]))); cv2.line(sh, (int(x[i]), int(y[i] + .9 * r * cam.fpx / d[i])), (int(x[i + 1]), int(y[i + 1] + .9 * r * cam.fpx / d[i + 1])), 1.0, wd)
        sh = cv2.GaussianBlur(sh, (0, 0), 2 + .004 * w); L = L * (1 - .55 * sh * (np.abs(z - 0) < 1e5))[..., None]
        idx = [i for i in idx if max(abs(x[i]), abs(y[i]), abs(x[i + 1]), abs(y[i + 1])) < 60000]; hi = np.zeros((h, w, 3), f32)
        for lay, (o, k_, s_) in enumerate(((0, 1.0, .30), (.16, .80, .75), (.30, .52, 1.20), (.42, .20, 2.3))):
            for i in idx:
                R = r * cam.fpx / float(d[i]); wd = max(1, int(round(2 * R))); dx, dy = x[i + 1] - x[i], y[i + 1] - y[i]; n = math.hypot(dx, dy) + 1e-6; nx, ny = (dy / n, -dx / n) if dx > 0 else (-dy / n, dx / n); q = (int((x[i] + nx * R * o) * S), int((y[i] + ny * R * o) * S)); q2 = (int((x[i + 1] + nx * R * o) * S), int((y[i + 1] + ny * R * o) * S)); ga = float(g[i])
                if lay == 0: cv2.line(m, q, q2, 1.0, wd, cv2.LINE_AA, 3); cv2.line(zz, q, q2, float(min(d[i], d[i + 1])) - r, wd, 8, 3)
                c_ = col_ * s_ + np.array((3.4, 2.7, 1.1), f32) * ga * (.35 + .9 * k_); cv2.line(al, q, q2, tuple(float(v) for v in c_), max(1, int(round(wd * k_))), 8, 3)
            al = cv2.GaussianBlur(al, (0, 0), max(.5, .10 * r * cam.fpx / float(np.median(d[idx]))) if idx else .5) if lay < 3 else al
        v = cv2.GaussianBlur(np.clip((z + .12 - zz) / .06, 0, 1), (0, 0), .8); m = m * v; L = L * (1 - m[..., None]) + cv2.GaussianBlur(al, (0, 0), .6) * m[..., None]; return L.astype(f32), np.where(m > .5, np.minimum(z, zz), z).astype(f32)
    f.under.append(fn)
    if wires and d_ok(f, Q[0]):
        t = nrm(Q[0] - Q[2]); xs = []
        for i, cc in enumerate(("#ffd23f", "#5fd35a", "#4aa8ff", "#ffffff", "#ff8a3c")):
            a = i * 1.257 + .5; o = np.array([0, math.cos(a), math.sin(a)]) * r * .55; e = Q[0] + t * (.16 + .05 * math.sin(3 * a)) + o * 2.2 + np.array([0, 0, -.02]); xs.append((Q[0] + o, Q[0] + t * .08 + o * 1.2, e, cc))
        f.front.append(lambda D, z: _wires(f, D, z, xs, r))


def d_ok(f, P): return float((np.asarray(P, float) - f.cam.loc) @ f.cam.f) > .3


def _wires(f, D, z, xs, r):
    l = X.Lay(f.cam)
    for a, b, e, cc in xs:
        x, y, d = f.cam.project(np.array([a, b, e]))
        xi, yi = int(np.clip(x[1], 0, f.cam.W - 1)), int(np.clip(y[1], 0, f.cam.H - 1))
        if z[yi, xi] < d[1] - .25: continue
        p = skia.Path(); p.moveTo(float(x[0]), float(y[0])); p.quadTo(float(x[1]), float(y[1]), float(x[2]), float(y[2])); w = .26 * r * f.cam.fpx / float(d[1]); l.c.drawPath(p, X.paint(X.rgb("#0c1418"), 1, w * 1.9)); l.c.drawPath(p, X.paint(tuple(.75 * v for v in X.rgb(cc)), 1, w))
    rgb, a = l.arr(); return X.alpha_over(D, rgb, a)


def bolt(r, A, B, k=9, amp=.16):
    """A jagged line from A to B on the picture."""
    A, B = np.array(A, float), np.array(B, float); d = B - A; L = np.hypot(*d) + 1e-6; n_ = np.array([-d[1], d[0]]) / L; o = r.normal(0, amp * L, k + 1) * np.sin(np.pi * np.linspace(0, 1, k + 1)) ** .6; return [tuple(A + d * u + n_ * v) for u, v in zip(np.linspace(0, 1, k + 1), o)]


def zap(f, P, t0, dur=.45, n=9, seed=1, size=.5, c=(.75, .92, 1.0), ends=None):
    """Electric sparks around a point, and arcs that jump between two ends (world points)."""
    q = f.t - t0
    if q <= 0 or q > dur: return
    r = np.random.default_rng(seed + int(q * 30)); x, y, d = px(f, P); s = size * f.cam.fpx / d / f.k; I = []; fade = 1 - .6 * q / dur
    if ends is not None:
        a, b = (px(f, e)[:2] for e in ends)
        for j in range(3): B_ = bolt(r, a, b, 10, .13); w = (1.0, .7, .5)[j] * fade; I += [(B_, 34 * w, "#2a9cff", .22), (B_, 15 * w, "#7fd4ff", .65), (B_, 7 * w, "#ffffff", 1.0)]
    for i in range(n):
        a = r.uniform(0, 6.28); L = s * r.uniform(.35, 1.0) * fade; e = (x + L * math.cos(a), y + L * .8 * math.sin(a)); B_ = bolt(r, (x + .12 * L * math.cos(a), y + .1 * L * math.sin(a)), e, 7, .10); I += [(B_, 15, "#2a9cff", .20), (B_, 7, "#7fd4ff", .6), (B_, 3.2, "#ffffff", .95)]
    f.front.append(ink_lines(f, I, blur=.6)); light(f, lambda: X.flash(f.cam, np.asarray(P, float), size * 1.6, c, .9 * math.exp(-6 * q)))


# ------------------------------------------------------------------ water things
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


MUD, MUDD = (.66, .64, .52), (.36, .38, .33)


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


def splash(f, P, t0, v=5.0, n=130, size=(.03, .11), seed=2, sp=1.6, life=(.5, 1.2), ring=2.2, dirn=(0, 0, 1)):
    """Water thrown up."""
    q = f.t - t0
    if q <= 0: return
    spray(P, np.asarray(dirn, float) * v, t0, n, seed, life, size, ("#ffffff", "#d8f2ff", "#9adcf0", "#f2fcff"), 9.8, sp)(f)
    if ring: FX.ring(f, P, (0, 0, 1), .3, ring, t0, .9, n=34, size=(.18, .75), alpha=.85, seed=seed, fwd=.7, c=(.98, 1.0, 1.0), d=(.58, .76, .85))


def aurora(f, amt=1.0):
    """Northern lights over the dark village."""
    def fn(D, z):
        R = f.cam.rays(); n = np.linalg.norm(R, axis=-1); el = R[..., 2] / n; az = np.arctan2(R[..., 0], R[..., 1]); sky = cv2.GaussianBlur((z > 2.8e4).astype(f32), (0, 0), 1.0); t = f.t; o = np.zeros(z.shape + (3,), f32)
        for i, (e0, a0, w, c1, c2) in enumerate(((.24, .055, .16, (.10, .95, .55), (.10, .35, .75)), (.33, .07, .20, (.05, .75, .62), (.45, .20, .80)))):
            b = e0 + a0 * np.sin(5.2 * az + .5 * t + 2 * i) + .4 * a0 * np.sin(13 * az - .8 * t + i); q = (el - b) / w; v = np.where(q > 0, np.exp(-q * 2.6), np.exp(-(q * 14) ** 2)); st = .62 + .24 * np.sin(61 * az + 2.2 * t + 3 * np.sin(9 * az)) + .16 * np.sin(143 * az - 3.1 * t); k = np.clip(q * 1.1, 0, 1)[..., None]; o += (v * st * (1 - .45 * i))[..., None] * (np.array(c1, f32) * (1 - k) + np.array(c2, f32) * k)
        return 1 - (1 - D) * (1 - np.clip(o * 1.15 * amt * sky[..., None], 0, 1))
    f.back.append(fn)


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


def ping(f, P, t0, r=.55, col="#4fe08a"):
    """A message arrives: rings that run outwards from a phone."""
    q = f.t - t0
    if q <= 0 or q > .75: return
    x, y, d = px(f, P); s = r * f.cam.fpx / d / f.k; I = []
    for i in range(3):
        u = (q - .09 * i) / .5
        if 0 < u < 1: rr = s * (.25 + .85 * out(u, 0, 1)); I.append(([(x + rr * math.cos(b), y + rr * math.sin(b)) for b in np.linspace(0, 6.283, 40)], 13 * (1 - u) + 2, "#0c3a22", .75 * (1 - u))); I.append(([(x + rr * math.cos(b), y + rr * math.sin(b)) for b in np.linspace(0, 6.283, 40)], 8 * (1 - u) + 1, col, 1 - u))
    if I: f.front.append(ink_lines(f, I))
    if q < .3: f.front.append(rays(f, x, y, s * .5, s * .95, 12, "#eafff2", .9 * (1 - q / .3), 7, 5))


def hold(fn, up=0.0, rot=0.0):
    """Turns a painter into something a hand can hold, upright whatever the arm does."""
    def g(a, r_, side):
        with a.at(0, -up, rot): fn(a)
    return g


def mic_whistle(a, p, k, t, out_=True, s=.62):
    """The whistle between his lips, pointing away to the left of the picture."""
    with a.at(p["hx"], p["hy"] + .6, p["ht"]):
        with a.at(-.12, .17, 0, -s, s): C6.whistle(a)
        if k > 0:
            with a.at(-1.0, .20): a.c.scale(-1, 1); C6.tootle(a, k, t)


def toot_mouth(a, p, k, t, x=-.09, y=.80):
    """A whistle that sounds out of his open mouth."""
    if k <= .05: return
    with a.at(p["hx"], p["hy"] + .6, p["ht"]):
        with a.at(x - .55, y - .55): a.c.scale(-1, 1); C6.tootle(a, k, t)
