"""Small painted things of the bank film: handsets, notes, bills, diamonds, bags, cake ... and drawing steps for the air (bills, light lines, cords, speech)."""
from kit7 import *
from crew import tube, _st, SF, P as PO, fig, _badge
SLB = "SLAB"

# ------------------------------------------------------------------ people
def man(f, who, pos, zf=.35, size=HR, flip=False, tilt=0.0, lift=0.0, contact=True, noshadow=False, legs=True, kw=None, **k):
    k.setdefault("t", f.t); p = PO(who, legs=legs, **k); f.draw(lambda a: fig(a, p), C7.FOOT, pos, size=size, zf=zf, flip=flip, tilt=tilt, lift=lift, contact=contact and legs and lift < .02, noshadow=noshadow, kw=kw or {}); return p


def art(f, fn, P_, size=HR, zf=.35, tilt=0.0, noshadow=True, foot=0.0, **k): return f.draw(fn, foot, P_, size=size, zf=zf, tilt=tilt, noshadow=noshadow, **k)
def near(id, x, y, d, u=.5): return np.asarray(dp(id, x, y, d, u), float)


# ------------------------------------------------------------------ hand-held things: fn(a) with the origin in the hand
def handset(a, c="#26262e", s=1.0, rot=0.0):
    """Telephone receiver, standing: ear piece on top, mouth piece below, cups towards +x... the hand holds the middle."""
    with a.at(0, 0, rot, s):
        o = smooth([(-.02, -.80), (.20, -.86), (.30, -.70), (.26, -.52), (.10, -.44), (.04, -.20), (.04, .20), (.10, .44), (.26, .52), (.30, .70), (.20, .86), (-.02, .80), (-.17, .52), (-.20, 0), (-.17, -.52)]); a.shape(o, c, .054, shade="#000000" if c == "#26262e" else mix(c, "#000000", .6), sa=.6, sdx=.05, sdy=.05, sblur=.05, lite=mix(c, "#ffffff", .55), la=.8)
        for y in (-.66, .66): a.line([(.27, y - .14), (.31, y), (.27, y + .14)], .030, mix(c, "#ffffff", .35), taper=(.3, .3))
def phone(c="#26262e", rot=0.0, s=1.0, dx=0.0, dy=0.0):
    def g(a, r_, side):
        with a.at(dx * side, dy, 0, side, 1): handset(a, c, s, rot)
    return g


def dime(a, r=.17):
    o = oval(0, 0, r); a.rad(o, (-.3 * r, -.4 * r), 1.7 * r, ["#ffffff", "#d3dbe4", "#7f8b99"], [0, .5, 1]); a.ink(oval(0, 0, r * .80), .016, "#6d7a8a"); a.text("10\u00a2", 0, .30 * r, .95 * r, "#4a5666", SF); a.ink(o, .042)


def gem(a, s=.3, k=1.0):
    """Cut diamond from the side."""
    A = lambda *q: poly([(x * s, y * s) for x, y in q]); o = A((-1, -.30), (-.62, -.72), (.62, -.72), (1, -.30), (0, .95)); a.lin(o, (-s, -s), (s, s), ["#f4fdff", "#a8e4fb", "#4fb0e0"], [0, .5, 1])
    for q, c, al in (((-1, -.3), (-.36, -.3), (0, .95)), "#d8f6ff", .9), (((.36, -.3), (1, -.3), (0, .95)), "#3f9fd4", .55), (((-.62, -.72), (-.36, -.3), (-1, -.3)), "#ffffff", .95), (((-.62, -.72), (0, -.72), (-.36, -.3)), "#8fd8f6", .8), (((0, -.72), (.36, -.3), (-.36, -.3)), "#ffffff", .9), (((.62, -.72), (1, -.3), (.36, -.3)), "#7cc8ec", .9): a.fill(A(*q), c, al)
    [a.line([(x0 * s, y0 * s), (x1 * s, y1 * s)], .10 * s, "#2a6f9a", .7, taper=None) for x0, y0, x1, y1 in ((-1, -.3, 1, -.3), (-.36, -.3, 0, .95), (.36, -.3, 0, .95))]; a.ink(o, max(.030, .16 * s))


def pouch(a, open_=0.0, c="#5a2a8a"):
    o = smooth([(-.20, -.42), (.20, -.42), (.24, -.28), (.46, .10), (.42, .46), (0, .58), (-.42, .46), (-.46, .10), (-.24, -.28)]); a.shape(o, c, .054, shade="#24103c", sa=.6, sdx=.08, sdy=.06, sblur=.07, lite="#c9a0f0", la=.7); a.line([(-.24, -.30), (0, -.25), (.24, -.30)], .060, "#f2c14a", taper=None); [a.line([(x, -.22), (x * 1.6, .05)], .024, "#24103c", .8) for x in (-.12, .02, .15)]


def bundle(a, s=1.0):
    with a.at(0, 0, 0, s): a.shape(poly([(-.52, -.10), (-.36, -.28), (.62, -.28), (.46, -.10)]), "#a8d48c", .040); b = rrect(-.52, -.12, .98, .34, .02); a.shape(b, "#7fb06a", .044, shade="#2f5a30", sa=.6, sdx=.05, sdy=.05, sblur=.04); [a.line([(-.50, y), (.44, y)], .016, "#2f5a30", .8, taper=None) for y in (-.04, .04, .12)]; a.shape(poly([(-.12, -.12), (.04, -.28), (.22, -.28), (.06, -.12), (.06, .22), (-.12, .22)]), "#fff4dc", .034); a.text("$", -.03, .14, .26, "#2f7a3a", SF)


def toolbag(a, r_=0, side=1):
    a.line([(-.28, .16), (-.22, -.06), (.22, -.06), (.28, .16)], .11, taper=None); a.line([(-.28, .16), (-.22, -.06), (.22, -.06), (.28, .16)], .055, "#8a4a22", taper=None); o = smooth([(-.52, .16, "c"), (.52, .16, "c"), (.62, .74), (.56, .86, "c"), (-.56, .86, "c"), (-.62, .74)]); a.shape(o, "#c8742c", .054, shade="#5a2c10", sa=.6, sdx=.08, sdy=.06, sblur=.07, lite="#ffc58a", la=.6); [a.shape(rrect(x - .06, .10, .12, .34, .02), "#8a4a22", .030) for x in (-.32, .32)]; a.shape(rrect(-.24, .44, .48, .22, .03), "#fff4dc", .030); a.text("IT", 0, .63, .22, INK, SF)


def slip(a, code="4739", w=.80, h=.56):
    o = rrect(-w / 2, -h / 2, w, h, .02); a.shape(o, "#ffe873", .044, shade="#b8962a", sa=.4, sdx=.04, sdy=.04, sblur=.04); a.text("TODAY'S CODE", 0, -h / 2 + .15, .12, "#c8261c", SF); a.text(code, 0, h / 2 - .08, .36, INK, SF)


def loupe(a): a.line([(.0, .34), (.0, .95)], .19, taper=None); a.line([(.0, .34), (.0, .95)], .10, "#f2c14a", taper=None)
def specs_flash(a, x, y, s): a.fill(poly([(x - .1 * s, y + .3 * s), (x + .1 * s, y - .3 * s), (x + .22 * s, y - .3 * s), (x + .02 * s, y + .3 * s)]), "#ffffff", .85)


def bubble(a, s, w=None, h=.62, tail=-1, c="#ffffff", fg=INK, size=.46, tx=.0):
    w = w or (.30 + .21 * len(s)); o = op_or(rrect(-w / 2, -h, w, h, .24), poly([(tail * .02 + tx, -.10), (tail * .30 + tx, -.10), (tail * .34 + tx, .26)])); a.shape(o, c, .056, shade="#a99fc0", sa=.35, sdx=.05, sdy=.05, sblur=.05); a.text(s, 0, -h / 2 + size * .35, size, fg, SF)


def thought(a, fn, w=1.5, h=1.05, side=1):
    o = union([oval(x * w / 2, y * h / 2 - h / 2, r * h) for x, y, r in ((-.70, .1, .36), (-.35, -.5, .38), (.15, -.6, .42), (.62, -.3, .38), (.75, .3, .32), (.30, .55, .40), (-.25, .55, .40), (0, 0, .5))]); a.shape(o, "#ffffff", .054, shade="#a99fc0", sa=.35, sdx=.06, sdy=.06, sblur=.06); [a.shape(oval(-side * (.38 + .13 * i), .12 + .20 * i, .11 - .035 * i), "#ffffff", .040) for i in range(2)]
    with a.at(0, -h / 2): fn(a)


def hat_(a, c="#ff5aa0", c2="#ffd23f", y=-1.25, x=0.0, rot=0, s=1.0):
    with a.at(x, y, rot, s): o = poly([(-.36, .30), (0, -.62), (.36, .30)]); a.shape(o, c, .050, shade=mix(c, "#000000", .5), sa=.5, sdx=.08, sdy=.03, sblur=.05); a.c.save(); a.c.clipPath(o, skia.ClipOp.kIntersect, True); [a.fill(oval(q, w_, .075), c2) for q, w_ in ((-.16, .14), (.10, .10), (0, -.18), (.22, .26), (-.02, .28))]; a.c.restore(); a.ink(o, .050); [a.line([(0, -.62), (.16 * math.cos(b), -.62 + .16 * math.sin(b))], .045, c2, taper=None) for b in np.arange(8) * math.pi / 4]


def horn(a, u=0.0):
    """Party blower along +x, u = how far it is unrolled."""
    L = .15 + 1.25 * u; a.shape(poly([(0, -.05), (.24, -.08), (.24, .08), (0, .05)]), "#ffd23f", .036); n = int(4 + 6 * u); o = rrect(.24, -.10, L, .20, .06); a.shape(o, "#3fa7ff", .044); a.c.save(); a.c.clipPath(o, skia.ClipOp.kIntersect, True); [a.fill(poly([(.24 + .22 * i, -.12), (.34 + .22 * i, -.12), (.34 + .22 * i, .12), (.24 + .22 * i, .12)]), "#ffffff") for i in range(n)]; a.c.restore(); a.ink(o, .044)
    if u < .95: c = oval(.24 + L + .06, .02 + .10 * (1 - u), .16 * (1 - .5 * u)); a.shape(c, "#3fa7ff", .044); a.line([(.24 + L + .06 + .08 * math.cos(b), .10 * (1 - u) + .02 + .08 * math.sin(b)) for b in np.linspace(0, 4.5, 7)], .026, "#ffffff")


def cake(a, t=0.0, s=1.0):
    """Two layers, pink icing, candles; foot at the origin."""
    with a.at(0, 0, 0, s):
        a.shape(oval(0, -.02, 1.25, .16), "#e8edf6", .046, shade="#8a94a8", sa=.5, sdx=.08, sdy=.04, sblur=.05)
        for w_, y0, h_, c in ((1.02, -.05, .56, "#fff4dc"), (.70, -.58, .48, "#fff4dc")):
            b = smooth([(-w_, y0, "c"), (-w_, y0 - h_, "c"), (w_, y0 - h_, "c"), (w_, y0, "c"), (0, y0 + .10)]); a.shape(b, c, .050, shade="#c89a6a", sa=.5, sdx=.12, sdy=.03, sblur=.08); a.shape(oval(0, y0 - h_, w_, .13), "#ff9ac0", .046)
            d = smooth([(-w_, y0 - h_, "c")] + [q for i in range(8) for q in ((-w_ + w_ / 4 * (i + .25), y0 - h_ + .26 + .06 * math.sin(3 * i)), (-w_ + w_ / 4 * (i + .75), y0 - h_ + .12))] + [(w_, y0 - h_, "c"), (0, y0 - h_ + .10)]); a.shape(d, "#ff9ac0", .040, shade="#c23a78", sa=.4, sdx=.05, sdy=.03, sblur=.04); [a.fill(oval(-w_ * .8 + i * w_ * .32, y0 - .10, .045), q) for i, q in enumerate(("#ff4d4d", "#ffd23f", "#3fa7ff", "#5fd35a", "#ff4d4d", "#ffd23f"))]
        for i, x in enumerate((-.42, -.14, .14, .42)): a.shape(rrect(x - .035, -1.44, .07, .40, .02), ("#3fa7ff", "#ffd23f")[i % 2], .028); j = .02 * math.sin(17 * t + 2 * i); a.fill(oval(x + j, -1.56, .13, .19), "#ffb84a", .5, .06); a.fill(smooth([(x + j, -1.72, "c"), (x + .065, -1.54), (x, -1.45), (x - .065, -1.54)]), "#ffd23f"); a.fill(oval(x, -1.51, .028, .05), "#ffffff")


# ------------------------------------------------------------------ drawing steps in the air
def bills(f, path, n=26, size=.16, seed=1, speed=.5, spread=.25, where="front", a=1.0, u0=0.0, u1=1.0, im="bill", slack=.05, tumble=1.0):
    """Banknotes that stream along path(u) -> world point, for ever."""
    g = np.random.default_rng(seed); ph = g.random(n); J = g.normal(0, 1, (n, 3)) * spread; fr = g.uniform(3, 8, (n, 3)); pp = g.uniform(0, 6.28, (n, 3)); U = (ph + f.t * speed * g.uniform(.8, 1.2, n)) % 1.0; W = np.array([np.asarray(path(float(u)), float) + J[i] * (math.sin(math.pi * u) ** .5) for i, u in enumerate(U)]); I = FX.img(im, 256)

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, W, slack)
        for i in np.argsort(-d):
            if not v[i] or d[i] < .3 or not (u0 <= U[i] <= u1): continue
            s = size * f.cam.fpx / d[i]; c1, c2 = math.cos(fr[i, 0] * f.t + pp[i, 0]), math.cos(fr[i, 1] * f.t * .7 + pp[i, 1]); l.c.save(); l.c.translate(float(x[i]), float(y[i])); l.c.rotate(math.degrees(pp[i, 2] + .5 * fr[i, 2] * f.t * tumble)); l.c.skew(.35 * c2, 0); l.c.scale(.35 + .65 * abs(c2), .22 + .78 * abs(c1)); r = skia.Rect.MakeXYWH(-s / 2, -s * .22, s, s * .44); al = min(1, 9 * U[i], 9 * (1 - U[i])) * a; l.c.drawRect(r, X.paint(X.rgb("#17131f"), al, max(1.2, .07 * s))); p = skia.Paint(AntiAlias=True, Alphaf=float(al)); l.c.drawImageRect(I, r, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p); (l.c.drawRect(r, X.paint((0, 0, 0), .28 * al * (1 - abs(c1)))) if abs(c1) < .7 else None); l.c.restore()
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    getattr(f, where).append(fn)


def stones(f, path, n=26, size=.05, seed=1, speed=1.0, spread=.02, where="front", u0=0.0, t0=-9, t1=99):
    """Diamonds that pour along path(u)."""
    g = np.random.default_rng(seed); ph = g.random(n); J = g.normal(0, 1, (n, 3)) * spread; fr = g.uniform(-400, 400, n); S = g.uniform(.6, 1.2, n) * size; rel = f.q - t0; U = (ph + f.t * speed) % 1.0; W = np.array([np.asarray(path(float(u)), float) + J[i] for i, u in enumerate(U)])

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, W, .15); q = Art.__new__(Art); q.c = l.c; q.s = 1.0; G = np.zeros_like(D)
        for i in range(n):
            if d[i] < .1 or U[i] * (1 / speed) > rel or f.q - U[i] / speed > t1: continue
            s = S[i] * f.cam.fpx / d[i]; l.c.save(); l.c.translate(float(x[i]), float(y[i])); l.c.rotate(float(fr[i] * f.t)); l.c.scale(float(s), float(s)); gem(q, 1.0); l.c.restore()
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    getattr(f, where).append(fn)


def glowline(f, pts, u=1.0, c="#ffd23f", w=9, a=1.0, where="back", tail=1.0, core="#fff8d8"):
    """Shining line along pixel points (of 1080), drawn up to u."""
    Q = np.array(pts, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); s /= s[-1]; u0 = max(0.0, u - tail); q = np.linspace(u0, min(1, u), 40); R_ = np.stack([np.interp(q, s, Q[:, 0]), np.interp(q, s, Q[:, 1])], 1)

    def fn(D, z):
        l = X.Lay(f.cam); k = f.k; p = skia.Path(); p.addPoly([skia.Point(float(x * k), float(y * k)) for x, y in R_], False)
        for w_, c_, al, b in ((w * 3.4, c, .45, w * 1.6), (w * 1.4, c, .95, w * .3), (w * .55, core, 1.0, 0)): m = X.paint(X.rgb(c_), al * a, w_ * k, blur=b * k); m.setStrokeJoin(skia.Paint.kRound_Join); l.c.drawPath(p, m)
        rgb, al = l.arr(); return 1 - (1 - np.clip(D, 0, 1)) * (1 - np.clip(rgb, 0, 1))
    if u > .001: getattr(f, where).append(fn)
    return R_[-1]


def arc(A, B, h=.22, n=30):
    """Pixel arc from A to B, bent upwards."""
    A, B = np.array(A[:2], float), np.array(B[:2], float); u = np.linspace(0, 1, n)[:, None]; L = np.hypot(*(B - A)); return A + (B - A) * u + np.array([0, -h * L])[None] * (4 * u * (1 - u))


def cord(f, A, B, sag=.25, c="#26262e", r=.017, n=None, where="front", w=.0095, hook=1.0):
    """Curly telephone cord: hangs in a soft U between two world points, every coil drawn on its own like a spring."""
    A, B = np.asarray(A, float), np.asarray(B, float)

    def fn(D, z):
        (ax, bx), (ay, by), dd = f.cam.project(np.stack([A, B])); pm = f.cam.fpx / dd.mean(); g = max(2.0 * sag * pm, .45 * math.hypot(bx - ax, by - ay)); C = np.array([[ax, ay], [ax + .10 * (bx - ax), ay + g], [bx - .10 * (bx - ax), by + g * hook], [bx, by]]); u = np.linspace(0, 1, 400)[:, None]
        Q = (1 - u) ** 3 * C[0] + 3 * u * (1 - u) ** 2 * C[1] + 3 * u ** 2 * (1 - u) * C[2] + u ** 3 * C[3]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; R_ = r * pm; N = n or max(6, int(L[-1] / (1.05 * R_))); K = 28; s_ = np.linspace(0, L[-1], N * K + 1); x, y = np.interp(s_, L, Q[:, 0]), np.interp(s_, L, Q[:, 1]); tx, ty = np.gradient(x), np.gradient(y); m = np.hypot(tx, ty) + 1e-6; tx, ty = tx / m, ty / m
        v = s_ / L[-1]; e = R_ * np.clip(np.minimum(v, 1 - v) * 14, 0, 1); q = 2 * math.pi * N * v; X_, Y_ = x - np.cos(q) * e * ty + .55 * np.sin(q) * e * tx, y + np.cos(q) * e * tx + .55 * np.sin(q) * e * ty; W = max(1.0, w * pm); l = X.Lay(f.cam); hi = X.rgb(mix(c, "#ffffff", .30))
        for i in range(N):
            j0, j1 = max(0, i * K - 1), min(N * K, (i + 1) * K + 1)
            for ww, col in ((W * 2.1, X.rgb("#0c0a12")), (W, hi)):
                p = skia.Path(); p.addPoly([skia.Point(float(a_), float(b_)) for a_, b_ in zip(X_[j0:j1 + 1], Y_[j0:j1 + 1])], False); l.c.drawPath(p, X.paint(col, 1, ww))
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    getattr(f, where).append(fn)


def ring_marks(f, cx, cy, r, q, a=1.0, c="#ffffff", n=3, side=(-1, 1)):
    """Curved lines of a ringing telephone (pixels of 1080)."""
    I = []
    for s in side:
        for i in range(n): R_ = r * (1 + .32 * i) * (1 + .05 * math.sin(40 * q)); b = np.radians(np.linspace(-32, 32, 9)); I.append(([(cx + s * R_ * math.cos(v), cy + R_ * math.sin(v) - .15 * r) for v in b], 17 - 2 * i, c, a * (1.0 - .12 * i)))
    if a > 0: f.front.append(ink_lines(f, [(p, w + 12, INK, al) for p, w, _, al in I])); f.front.append(ink_lines(f, I))


def beam_light(f, A, B, w0, w1, c=(1.0, .96, .80), a=.35, where="back"):
    """Searchlight between two pixel points (of 1080), wide at the far end."""
    def fn(D, z):
        k = f.k; A_, B_ = np.array(A, float) * k, np.array(B, float) * k; d = B_ - A_; L = np.hypot(*d); d /= L; n_ = np.array([-d[1], d[0]]); yy, xx = np.mgrid[0:f.H, 0:f.W].astype(np.float32); s = ((xx - A_[0]) * d[0] + (yy - A_[1]) * d[1]) / L; e = np.abs((xx - A_[0]) * n_[0] + (yy - A_[1]) * n_[1]); w = np.maximum(1, (w0 + (w1 - w0) * np.clip(s, 0, 1)) * k); g = np.clip(1.15 - e / w, 0, 1) ** 1.2 * np.clip(s * 20, 0, 1) * np.clip(1.25 - s, 0, 1) * a; return 1 - (1 - np.clip(D, 0, 1)) * (1 - np.clip(g[..., None] * np.array(c, np.float32), 0, 1))
    getattr(f, where).append(fn)


def spot(f, P_, r, a=.6, c=(1.0, .95, .78)): light(f, lambda: X.flash(f.cam, P_, r, c, a))


def zoomlines(f, cx, cy, r0, n=44, a=.8, c="#ffffff", seed=0): f.front.append(rays(f, cx, cy, r0, 1500, n, c, a, 20, seed + int(f.t * 15)))


def banner(name, w, h, fn, res=160):
    if name not in _B: _B[name] = pic(w, h, fn, res)
    return _B[name]
_B = {}
def wallpic(f, im, c, r, w, h, rot=0.0, where="back", alpha=1.0, slack=.12):
    """Flat picture hung on a wall: r = its right side seen from the front, rot in degrees."""
    r = np.asarray(r, float); u = np.array([0, 0, 1.0]); b = math.radians(rot); panel(f, im, c, r * math.cos(b) - u * math.sin(b), u * math.cos(b) + r * math.sin(b), w, h, where, alpha, slack)
def bezier(*P_):
    P_ = [np.asarray(q, float) for q in P_]
    def g(u):
        Q = P_
        while len(Q) > 1: Q = [a + (b - a) * u for a, b in zip(Q, Q[1:])]
        return Q[0]
    return g
