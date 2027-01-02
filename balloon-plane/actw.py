"""What everybody does in the balloon plane film, pictures 01 to 22. The rest is in actw2.py."""
from kitw import *
import castw as W
import cast3 as C3
ACT = {}


def act(*ids):
    def d(fn):
        for i in ids: ACT[i] = fn
        return fn
    return d


def bird(f, pos, hr=.14, flip=False, tilt=0.0, zf=.6, **k): A4.bird(f, pos, hr, flip, tilt, zf, **k)
def boss(f, pos, **k): k.setdefault("zf", .5); return f.card("boss", pos, **k)
def hero(f, pos, **k): k.setdefault("zf", .5); return f.card("hero", pos, **k)


def olds(f, spots, size=HR, zf=.5, each=None, **k):
    for n, pos in spots:
        q = dict(k); q.update((each or {}).get(n, {}))
        if n == "bun": q.setdefault("plans", False)
        f.card(n, pos, size=size, zf=zf, **q)


def folk(f, kind, pos, size=HR, zf=.4, flip=False, tilt=0.0, lean=0.0, lift=0.0, foot=None, noshadow=False, contact=True, over=None, paint=None, **k):
    k.setdefault("t", f.t)
    def p(a):
        (paint or (lambda a: W.folk(a, kind, tilt=tilt, **k)))(a)
        if over: over(a)
    return f.draw(p, 5.0 if foot is None else foot, pos, size=size, zf=zf, flip=flip, tilt=lean, lift=lift, noshadow=noshadow, contact=contact and not noshadow)


def gum(r, x=.02, y=.50, left=True, sq=1.0):
    def o(a, p): turn(a, p["hx"] + x, p["hy"] + y, 0, lambda b: (b.c.scale(-1 if left else 1, 1), b.c.scale(sq, 1 / sq ** .5), C.bubble(b, max(.02, r))))
    return o


def held(fn, up=0.0, rot=0.0, s=1.0):
    def g(a, r_, side):
        with a.at(0, -up, rot, s, s): fn(a)
    return g


def onhead(fn):
    def o(a, p):
        with a.at(p["hx"], p["hy"] + .6, p["ht"]):
            with a.at(0, -.6): fn(a)
    return o


def both(*F):
    def o(a, p): [q(a, p) for q in F if q]
    return o


def tick(q, a, b): return min(1.0, max(0.0, (q - a) / (b - a)))


def sp(id, x, d, u=.5, z=0.0):
    """Spot on the floor straight under pixel column x, at distance d from the lens."""
    c, r = ray(id, x, 960, u); P = c.loc + d * r; P[2] = z; return P


def face_cam(f): r = f.cam.r * [1, 1, 0]; return r / np.linalg.norm(r), np.array([0, 0, 1.0])


# ------------------------------------------------------------------ snow, mist, pieces of ice
def flurry(f, n=260, box=(9, 9, 7), v=(.5, 0, -1.0), size=(.008, .022), seed=1, a=.95, c=(1, 1, 1), shutter=1 / 50, near=.9, zlo=None, where="front", region=None, wob_=.25):
    """Snow in the air: flakes in a box that travels with the lens. v = how they move in the world."""
    r = np.random.default_rng(seed); B_ = np.array(box, float); P = r.uniform(0, 1, (n, 3)) * B_; S = r.uniform(*size, n); ph = r.uniform(0, 6.28, n); C_ = f.cam.loc + f.cam.f * (B_[1] * .5 + .3); V_ = np.array(v, float)
    def at(t): q = P + V_ * t; q = q + np.stack([wob_ * np.sin(1.7 * t + ph), wob_ * np.cos(1.3 * t + 2 * ph), 0 * ph], 1); return C_ - B_ / 2 + np.mod(q - (C_ - B_ / 2), B_)
    A_ = at(f.t); D_ = A_ - V_ * shutter; ok = np.ones(n, bool) if region is None else region(A_)

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, o = X.vis(f.cam, z, A_, .02); x0, y0, _ = f.cam.project(D_ + f.vcam() * shutter)
        for i in np.argsort(-d):
            if not o[i] or not ok[i] or d[i] < near: continue
            w = S[i] * f.cam.fpx / d[i]; al = a * min(1.0, (d[i] - near) / .6) * min(1, 1.6 / max(w / (9 * f.k), 1)); X_ = X.paint(c, al, max(1.1, w)); l.c.drawLine(float(x0[i]), float(y0[i]), float(x[i]) + .01, float(y[i]), X_)
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    getattr(f, where).append(fn)


def mist(f, n=16, seed=3, a=.16, size=(2.5, 6.0), wide=(16, 11), c=(.97, .985, 1.0), d=(.55, .66, .84), gap=70.0, keep=3.2):
    """Shreds of cloud that the plane flies through."""
    a *= 2.0; g = np.random.default_rng(seed); it = []; y0 = f.cam.loc[1]
    for i in range(n): x, y, z_ = g.uniform(-1, 1) * wide[0], g.uniform(0, gap), g.uniform(-1, 1) * wide[1]; y = y0 - gap / 2 + (y - y0 + gap / 2) % gap; s = g.uniform(*size); m = math.hypot(x, z_ - 1.5); it.append(((x, y, z_ + 1.5), s, a * g.uniform(.5, 1.0) * min(1, max(0.0, (gap / 2 - abs(y - y0)) / 10)), i, g.uniform(0, 360)))
    FX.puff(f, it, c, d)


NF = dict(chunk0=18, chunk1=18, chunk2=18, big=30, fridge=32)


def pieces(f, items, where="front"):
    """items: (world point, half size in metres, name, view number, world speed). Every piece is tested against the depth of the picture."""
    if not items: return
    def fn(D, z):
        cam = f.cam; H_, W_ = z.shape
        for P, s, nm, i, v in sorted(items, key=lambda q: -float((np.asarray(q[0]) - cam.loc) @ cam.f)):
            P = np.asarray(P, float); x, y, d = (float(q) for q in cam.project(P))
            if d < .45: continue
            R = s * cam.fpx / d; im = W.image(nm, i % NF.get(nm, 1)); x2, y2, _ = (float(q) for q in cam.project(P - (np.asarray(v, float) - f.vcam()) / 70)); dx, dy = x - x2, y - y2; m = math.hypot(dx, dy); b = int(R + m + 3); X0, Y0, X1, Y1 = max(0, int(x) - b), max(0, int(y) - b), min(W_, int(x) + b), min(H_, int(y) + b)
            if X1 - X0 < 2 or Y1 - Y0 < 2: continue
            n = max(1, min(14, int(m / max(2.5, R * .10)) + 1)); su = skia.Surface.MakeRasterN32Premul(X1 - X0, Y1 - Y0); c = su.getCanvas(); c.clear(0); acc = np.zeros((Y1 - Y0, X1 - X0, 4), f32)
            for j in range(n): u = (j + .5) / n - .5; c.clear(0); c.drawImageRect(im, skia.Rect.MakeXYWH(x - X0 - R - dx * u, y - Y0 - R - dy * u, 2 * R, 2 * R), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None); acc += np.frombuffer(su.makeImageSnapshot().tobytes(), np.uint8).reshape(Y1 - Y0, X1 - X0, 4).astype(f32)
            acc /= 255.0 * n; k = np.clip((z[Y0:Y1, X0:X1] - d + .05) / .08, 0, 1)[..., None]; acc = acc * k; fade = min(1.0, (d - .45) / .5); q = D[Y0:Y1, X0:X1]; D[Y0:Y1, X0:X1] = q * (1 - acc[..., 3:] * fade) + acc[..., [2, 1, 0]] * fade
        return D
    getattr(f, where).append(fn)


def shed(f, k, t0, t1, n, seed=1, back_=14.0, out_=1.2, size=(.22, .42), sides=(-1, 1), xr=(1.2, 6.4), g=9.8, life=1.6, names=("chunk0", "chunk1", "chunk2"), spin=1.0, kick=0.0, y0=.05, big=0.0):
    """Pieces that come off the front edge of a wing between t0 and t1 (seconds of the film)."""
    r = np.random.default_rng(seed); it = []
    for i in range(n):
        tb = t0 + (t1 - t0) * (i + r.random()) / n; s = r.choice(sides); x = r.uniform(*xr); w = r.uniform(*size) * (1 + big * (r.random() < .2)); vx, vz, vy = s * r.uniform(-.3, 1) * out_, r.uniform(-.2, 1.0) * out_, r.uniform(0, 1) * kick; ph, nm = r.integers(18), names[r.integers(len(names))]; sg = r.choice((-1, 1)) * r.uniform(.6, 1.5) * spin; q = f.t - tb
        if q < 0 or q > life: continue
        c = [c for c in MO.things(f.s.id, min(tb, f.s.t1 - 1e-3)) if c["k"] == k][0] if tb >= f.s.t0 else [c for c in MO.things(f.s.id, f.s.t0) if c["k"] == k][0]; P0 = MO.world(c, (s * x, *(wp(x, r.uniform(-.25, .1), .10)[1:] + [y0, 0]))) - np.array([0, MO.V * max(0, f.s.t0 - tb), 0]); P = P0 + np.array([vx * q, MO.V * q + vy * q - .5 * back_ * q * q, vz * q - .5 * g * q * q]); it.append((P, w, nm, int(ph + sg * 30 * q), (vx, MO.V + vy - back_ * q, vz - g * q)))
    return it


# ------------------------------------------------------------------ planes in the air
_disc = []


def disc():
    """A turning propeller: a veil with four soft blades and a yellow ring."""
    if not _disc:
        def p(a):
            a.fill(oval(0, 0, 1, 1), "#3a424e", .16); [a.c.drawPath(skia.Path().moveTo(0, 0).arcTo(skia.Rect.MakeLTRB(-1, -1, 1, 1), 90 * i - 24, 48, False).close(), skia.Paint(AntiAlias=True, Color4f=skia.Color4f(.10, .12, .15, .30), MaskFilter=None)) for i in range(4)]; a.ink(oval(0, 0, .95, .95), .085, "#ffc81e"); a.fill(oval(0, 0, .2, .2), "#2a2d33", .5)
        im = pic(2.04, 2.04, p, 180); _disc.append(im)
    return _disc[0]


def props(f, k, speed=1.0, alpha=.9):
    c = f.thing(k); im = disc(); n = 9
    for s in (-1, 1):
        an = f.t * 23.0 * speed + s; U = np.array([[(i / (n - 1), j / (n - 1)) for i in range(n)] for j in range(n)]); q = (U - .5) * 2.1; ca, sa = math.cos(an), math.sin(an); P = np.stack([s * ENG + q[..., 0] * ca - q[..., 1] * sa, np.full(q.shape[:2], 2.30), zw(ENG) + .02 + q[..., 0] * sa + q[..., 1] * ca], -1); f.back.append(FX.sheet(f, im, MO.world(c, P.reshape(-1, 3)).reshape(P.shape), U, alpha=alpha, slack=.02))


def pilot(f, k, who, size=.215, x=None, dz=0.0, dy=0.0, zf=.05, **pose):
    """The one who flies it, seen through the window."""
    c = f.thing(k); cl = MO.local(c, f.cam.loc); x = (.26 if cl[0] > 0 else -.26) if x is None else x; P = MO.world(c, (x, SEAT[1] + dy, SEAT[2] + .28 + dz)); ft = rig.FOOT[who]; P = P - np.array([0, 0, 1.0]) * ft * size; ov = pose.pop("over", None); f.card(who, P, size=size, zf=zf, noshadow=True, over=ov, **pose); return P


def lean(f, k, who, size=.40, side=None, cut=2.15, out_=.16, dy=0.0, dz=0.0, **pose):
    """Who flies it leans out of the big side window: only what is above the sill is drawn."""
    c = f.thing(k); cl = MO.local(c, f.cam.loc); s = (1 if cl[0] > 0 else -1) if side is None else side; up = MO.world(c, (0, 0, 1)) - MO.world(c, (0, 0, 0)); P = MO.world(c, (s * (.93 + out_), 2.0 + dy, 2.10 + dz)) - np.array([0, 0, 1.0]) * (rig.FOOT[who] - cut) * size; ov = pose.pop("over", None); hl, hr = pose.pop("hl", (-.95, cut - .18)), pose.pop("hr", (.95, cut - .18)); q = f.card(who, P, size=size, zf=.05, noshadow=True, over=ov, hl=hl, hr=hr, front="lr", **pose); q = q or f.cards[-1]; pt = q["painter"]
    def cl_(a): a.c.save(); a.c.clipRect(skia.Rect.MakeLTRB(-20, -20, 20, cut), skia.ClipOp.kIntersect, True); pt(a); a.c.restore()
    q["painter"] = cl_; return MO.world(c, (s * (.93 + out_), 2.0 + dy, 2.10 + dz + cut * size))


def leather(a, p): onhead(W.goggles)(a, p)


def fly_sky(f, k="h", n=150, mi=14, a=.16): flurry(f, n, (16, 16, 12), (.6, 0, -1.2), (.010, .030), 5, .8, shutter=1 / 75, near=1.6); mist(f, mi, a=a); f.dofk = 0


# ------------------------------------------------------------------ 01, 42: the hangar
D42 = plan.S["42"].t1 - plan.S["42"].t0
TUBP = np.array([TUB[0], TUB[1] - .08, 0.0])


def shaftlight(f, amt=.5):
    """Sunlight and snow that fall through his hole."""
    H_ = np.array([HOLE[0], HOLE[1], 5.0]); d = -np.array([.02, .10, -1.0]) * -1
    def fn(L, z):
        h, w = z.shape; k = 4; acc = np.zeros((h // k, w // k), f32); S_ = SHP * .64; n = 22
        for i in range(n):
            u = (i + .5) / n; C0 = np.array([HOLE[0], HOLE[1], 5.05]) + np.array([.02, .10, -1.0]) * 5.0 * u; Q = np.stack([C0[0] + S_[:, 0], C0[1] + S_[:, 1] * 1.8, np.full(len(S_), C0[2])], 1); x, y, e = f.cam.project(Q)
            if e.min() < .5: continue
            m = np.zeros_like(acc); cv2.fillPoly(m, [np.round(np.stack([x, y], 1) / k * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4); m *= cv2.resize((z > float(e.mean()) - .3).astype(f32), (w // k, h // k), interpolation=cv2.INTER_AREA); acc += m * (1 - .5 * u)
        acc = cv2.GaussianBlur(acc / n, (0, 0), 3.6 * f.k); acc = cv2.resize(acc, (w, h)); return L + acc[..., None] * np.array((.92, .96, 1.0), f32) * amt
    f.lin.append(fn)
    flurry(f, 420, (3.0, 5.5, 5.4), (.15, -.1, -.95), (.010, .024), 7, 1.0, near=.8, region=lambda P: (np.abs(P[:, 0] - HOLE[0]) < 1.15) & (np.abs(P[:, 1] - HOLE[1] - .3) < 2.3) & (P[:, 2] < 4.9)) if False else snowin(f)


from setsshape import SHP


def snowin(f, n=230, seed=7):
    r = np.random.default_rng(seed); x = HOLE[0] + r.uniform(-1, 1, n) * .95; y = HOLE[1] + .1 + r.uniform(-1, 1, n) * 1.75; v = r.uniform(.65, 1.15, n); ph = r.uniform(0, 5.0, n); S_ = r.uniform(.012, .028, n); z_ = 5.0 - (ph + v * (f.t + 4)) % 5.0; P = np.stack([x + .18 * np.sin(1.6 * f.t + ph * 4), y + .18 * np.cos(1.2 * f.t + ph * 3), z_], 1)

    def fn(D, z):
        l = X.Lay(f.cam); px_, py_, d, o = X.vis(f.cam, z, P, .02)
        for i in range(n):
            if o[i] and d[i] > .8: l.c.drawCircle(float(px_[i]), float(py_[i]), max(1.0, .5 * S_[i] * f.cam.fpx / d[i] * 1.3), X.paint((1, 1, 1), .92))
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.front.append(fn)


def steam_tub(f, k=1.0):
    g = np.random.default_rng(4); it = []
    for i in range(16): ph = g.random(); u = (f.t * .55 + ph) % 1.0; a_ = g.uniform(0, 6.28); it.append(((TUB[0] + .45 * math.cos(a_) * (1 + .5 * u), TUB[1] + .35 * math.sin(a_) + .25, .42 + 1.5 * u), .10 + .30 * u, .34 * k * min(1, u * 6) * (1 - u) ** 1.2, i, 360 * ph + 50 * u))
    FX.puff(f, it, (1.0, 1.0, 1.0), (.80, .86, .94))


def bossub(f, t, pos=TUBP, sink=.50, cup_=True, **k):
    """The boss in his blanket, his feet in hot water."""
    sh = .018 * math.sin(2 * math.pi * 8.5 * t); q = dict(mouth="flat", eyes="wide", look=-.4, lid=.2, browA=.6, flush=1.0, hat=0, hl=(-.2, 2.6), hr=(.2, 2.6), hair=.25, zf=.10); q.update(k); ov = q.pop("more", None); boss(f, np.asarray(pos, float) + [sh, 0, -sink], contact=False, over=both(W.blanket(t, cup_, .8, 1.0), ov), **q); steam_tub(f)


def heropos(): return np.array([4.15, 1.62, 0.0])


def bucket_(f, P):
    f.draw(lambda a: (C6.bucket(a, "#f4f1e4") if False else glue(a)), 1.0, P, size=.30, zf=.2, contact=True)


def glue(a):
    """Bucket of glue with a white run down its side."""
    b = smooth([(-.78, -.40, "c"), (.78, -.40, "c"), (.60, 1.0, "c"), (-.60, 1.0, "c")], k=.05); a.line([(-.74, -.36), (-.3, -1.05), (.3, -1.05), (.74, -.36)], .07, INK, taper=None); a.shape(b, "#ffc81e", .058, shade="#a8660f", sa=.5, lite="#ffffff", la=.6); a.text("GLUE", 0, .52, .50, "#26242e"); a.shape(oval(0, -.40, .78, .20), "#fffdf4", .05); a.shape(smooth([(-.5, -.34, "c"), (-.44, .05), (-.33, .18), (-.24, -.02), (-.12, -.30, "c")]), "#fffdf4", .036)


def gluebrush(a):
    """Held in the middle of its handle; the wet end points up."""
    a.shape(rrect(-.10, -.9, .20, 1.5, .08), "#c98a4a", .046, lite="#ffe0b0", la=.5); a.shape(rrect(-.34, -1.22, .68, .36, .05), "#c9d3de", .046); a.shape(smooth([(-.34, -1.22, "c"), (.34, -1.22, "c"), (.38, -1.9), (.1, -2.05), (-.12, -1.98), (-.38, -1.86)]), "#fffdf4", .05, shade="#c8c0a0", sa=.4)


def s01_(f, T):
    """He paints glue on the next balloon; the boss sits in the snow that falls through his own hole."""
    st = 1.45 * 2 * math.pi * T; up = .5 + .5 * math.sin(st); P = heropos(); B = wp(5.0, -.02, .10) * [1, 1, 1] + np.array([-.15 + .55 * up, .10, .02]); h = f.local("hero", P, B + [0, 0, .02]); hx, hy = h[0] * .80, h[1] * .80 + .45
    hero(f, P, lean=-3 - 3 * up, ht=-4, mouth="smirk", lid=.44 + .5 * blink(T, 1.15, 2.4), look=-.8, looky=.2, hl=(hx, hy), sl="fist", rl=0, pl=held(gluebrush, 0, -58 + 16 * up, .95), hr=(.72, 2.2), front="l", over=gum(.10 + .30 * ss(T, .6, D42 + 1.2)) if T > .5 else None)
    bucket_(f, P + [.62, .50, 0]); lk = ss(T, D42 + .25, D42 + .55); bossub(f, T, look=lerp(.5, .9, lk), looky=.1, eyes="wide" if T < D42 + .30 else "drop", lid=.25, mouth="o" if D42 + .3 < T < D42 + 1.0 else "flat", open=.6, browA=.5 + .4 * lk, ht=4 * lk, sweat=0)
    bird(f, wp(3.58, -.2, .24) * [1, 1, 1] + [0, .0, .0], .125, flip=False, zf=.3)
    shaftlight(f, .34); f.focus = 6.2; f.dofk = .5


@act("01")
def s01(f): s01_(f, D42 + f.q)


@act("42")
def s42(f): s01_(f, f.q)


@act("02")
def s02(f):
    """Along the whole row of balloons: the bird uses one as a trampoline."""
    q = f.q; tr = (q * 1.55 + .35) % 1.0; hgt = 1.55 * 4 * tr * (1 - tr) * .62; land = math.exp(-9 * tr) * math.sin(26 * tr); B = wp(4.8, -.18, .25); bird(f, B + [0, 0, hgt + .02], .15, flip=True, tilt=(-360 * ss(tr, .15, .85) if int(q * 1.55 + .35) % 2 else 0), zf=.4); y = f.w(0, 7)
    P = np.array([3.55, 2.15, 0]); hero(f, P, zf=.4, lean=3, ht=6, mouth="smirk", lid=.42, look=.3, looky=-.6 * (hgt / 1.0), hl=(-1.35, 2.15 + .1 * math.sin(7 * q)), sl="open", rl=170, hr=(.9, 2.2), pr=held(gluebrush, 0, 15, .9), over=gum(.34 + .10 * ss(q, 0, 1.3), left=False)); glint(f, wp(4.9, -.16, .24) + [0, .05, .04], .5, .8 * math.sin(math.pi * tick(q, .2, .75)), 60 * q); glint(f, wp(5.9, -.14, .2) + [0, .05, .04], .4, .8 * math.sin(math.pi * tick(q, .7, 1.2)), 90 * q); f.focus = 4.2; f.dofk = .9


@act("03")
def s03(f):
    """Whose BIRTHDAY is it?  The bird is ready for a party."""
    v = loud(f.t); q = f.q; w = f.w(1, 1) - f.s.t0; u = back(q, w + .02, w + .22, 2.0) * (1 - ss(q, w + .62, w + .80)); j = math.sin(2 * math.pi * 2.6 * q); sh = .012 * math.sin(2 * math.pi * 9 * f.t); P = TUBP + [sh + .10, 0, -.50]
    boss(f, P, contact=False, zf=.10, lean=-3 + 1.5 * j, ht=-5 + 3 * v, mouth="yell", open=.2 + .8 * v, lid=.12, eyes="drop", look=-.8, looky=.15, browA=1.0, flush=1.0, steam=.95 * ss(q, .15, .5), vein=1.0, hat=0, hair=.35 + .2 * v, hl=(-.2, 2.6), hr=(1.95, .55 - .25 * v + .08 * j), sr="point", rr=-50, over=W.blanket(f.t, False, .9, 1.0)); steam_tub(f)
    c = ray("03", 300, 960)[0]; B = sp("03", 300, 3.1, z=0.0); r_, up_ = face_cam(f); S_ = .185; BP = np.array([B[0], B[1], 1.02 + .05 * abs(math.sin(2 * math.pi * 1.6 * q))]); f.draw(lambda a: (C3.bird(a, f.t), a.at(.06, -1.02, -12).__enter__(), W.party(a)), 1.0, BP, size=S_, zf=.1, noshadow=True); f.draw(lambda a: W.blower(a, max(0, u), f.t), 0.0, BP + up_ * S_ * 1.56 + r_ * S_ * 1.75, size=S_, zf=.16, tilt=3, noshadow=True)
    f.draw(lambda a: (a.shape(rrect(-.75, 0, 1.5, .18, .05), "#8a5a32", .045), a.shape(rrect(-.08, .2, .16, 7.0, .02), "#6a4022", .045)), 0.0, BP - [0, 0, .0], size=S_, zf=.02, noshadow=True)
    if u > .8: x, y, _ = px(f, BP + up_ * S_ * 1.56 + r_ * S_ * 4.6); f.front.append(rays(f, x, y, 30, 95, 10, "#ffe23f", .9 * math.exp(-6 * (q - w - .15)), 8, 3))
    shaftlight(f, .30); wind_lines(f, 700, 1200, 8, .35 * v, 3, 2600, L=(120, 300)); f.shake = .22 * v; f.focus = 3.6; f.dofk = .8


# ------------------------------------------------------------------ the town
def townsnow(f, n=420, a=1.0, seed=2): flurry(f, n, (14, 14, 10), (.45, .1, -1.05), (.010, .028), seed, a, near=.9)
def smoke_(f, P, s=1.0, n=10, seed=1, a=.5):
    g = np.random.default_rng(seed); it = []
    for i in range(n): u = (f.t * .22 + i / n) % 1.0; it.append((np.asarray(P, float) + np.array([1.6 * u * u + .15 * math.sin(9 * u + i), .3 * u, 3.4 * u]) * s, (.25 + .9 * u) * s, a * min(1, 8 * u) * (1 - u), i, 360 * g.random() + 30 * u))
    FX.puff(f, it, (.98, .98, 1.0), (.72, .78, .88))


@act("04")
def s04(f):
    """A mountain town far below."""
    for i, (x, y) in enumerate(((-13, 6), (-5, 17), (8, 17), (17, 7), (-19, -7), (20, -6), (-30, 24), (28, 30))): smoke_(f, (x, y, 7.2), 2.2, 9, i, .6)
    flurry(f, 500, (70, 70, 50), (1.5, .4, -3.5), (.10, .24), 3, .95, near=7); f.dofk = 0
    for k in range(3): q = f.q; f.draw(lambda a, k=k: C5.gull_fly(a, f.t + .2 * k, hair=False), 0.0, np.array([24 - 9 * k - 6 * q, -62 - 7 * k, 41 + 3 * k]), size=.9, zf=2, flip=True, noshadow=True) if False else None


def zzz_(f, P, s=.30, ph=0.0):
    u = (f.t * .7 + ph) % 1.0; f.draw(lambda a: C3.zzz(a, 0, 0, 1.25), 0.0, np.asarray(P, float) + np.array([.10 * math.sin(4 * u), 0, .22 * u]), size=s, zf=.3, noshadow=True)


@act("05")
def s05(f):
    """Snowed in: only the hats still walk about."""
    q = f.q
    for i, (k, x, d, v, dz) in enumerate((("s0", 250, 5.2, .55, .38), ("s1", 560, 6.6, .50, .30), ("w1", 800, 5.9, .55, .40), ("p0", 130, 9.0, -.5, .30), ("s2", 930, 10.5, -.5, .30))):
        b = .035 * math.sin(2 * math.pi * 2.1 * q + i); P = sp("05", x, d) + np.array([v * (q - .55) * 1.0, 0, 0]); z0 = 0.0; f.draw(lambda a, k=k, i=i: W.folk(a, k, f.t, snow=.5 + .15 * i, eyes="drop", lid=.35, look=.9 if v > 0 else -.9, pom=math.sin(2 * math.pi * 2.1 * q + i)), .12 + dz * 2.1 - .2, P + [0, 0, b], size=.34, zf=.0, flip=False, noshadow=True); plow(f, P, 1 if v > 0 else -1, i)
    f.draw(lambda a: W.folk(a, "w2", f.t, hands={1: (1.35 + .1 * math.sin(12 * q), .2), -1: (-.9, 2.3)}, m="o", eyes="wide", feet=False), 3.5, np.array([-4.5, 12.2, 1.05]), size=.32, zf=.6, noshadow=True)
    townsnow(f); f.focus = 6.5; f.dofk = .5


def plow(f, P, s, i):
    """Snow that a walking hat pushes up."""
    g = np.random.default_rng(i); it = [(P + np.array([s * (.10 + .25 * g.random()) - s * .9 * u, -.1 + .3 * g.normal(), .05 + .30 * 4 * u * (1 - u)]), .10 + .10 * g.random(), .7 * (1 - u), j, 90 * j) for j in range(10) for u in ((f.t * 1.9 + j / 10) % 1.0,)]; FX.puff(f, it, (1, 1, 1), (.78, .85, .95))


CAFE = (8.1, 1.2, -66)
def bar(p): a = math.radians(CAFE[2]); return np.array([CAFE[0] + p[0] * math.cos(a) - p[1] * math.sin(a), CAFE[1] + p[0] * math.sin(a) + p[1] * math.cos(a), p[2]])


@act("06")
def s06(f):
    """The very last drop."""
    q = f.q; t0 = .42; S_ = bar((0, -.07, 1.33)); CP = bar((0, -.08, 1.100)); g = ss(q, .0, .40); fall = min(1.0, max(0, (q - t0) / .15)); D0 = S_ + [0, 0, -.02]; dz = .11 * fall ** 2
    f.draw(lambda a: cupw(a, .35), .0, CP, size=.115, zf=.10, noshadow=True)
    if fall < 1: f.draw(lambda a: (a.shape(smooth([(0, -.9 * (g if q < t0 else .8), "c"), (.30 * g, .05), (0, .36 * g + .05), (-.30 * g, .05)]), "#6a3416", .05, lite="#ffd0a0", la=.9)), 0.0, D0 - [0, 0, dz + .02 * g], size=.075, zf=.14, noshadow=True)
    k = q - t0 - .15
    if 0 < k < .35: x, y, _ = px(f, CP + [0, 0, .10]); f.front.append(rays(f, x, y, 26, 70, 9, "#ffffff", .95 * math.exp(-8 * k), 6, 3, .2)); spray(CP + [0, 0, .09], (0, 0, .8), f.t - k, 12, 5, life=(.15, .3), sz=(.004, .010), cols=("#6a3416", "#a8683a"), sp=.25)(f)
    f.draw(lambda a: W.folk(a, "wa", f.t, tilt=8 + 5 * ss(q, .5, .7), turn=.5, look=.95, looky=-.35 + .25 * fall, eyes="wide", m="o" if q > .55 else "flat", hatted=True), 3.0, bar((-.43, -.40, .50 + .05 * ss(q, 0, .3) - .012 * math.sin(24 * max(0, k)) * (k > 0))), size=.235, zf=.3, noshadow=True); f.focus = 2.6; f.dofk = .9


def cupw(a, full=.3):
    """A white cup of coffee, almost empty."""
    a.ink(oval(.72, -.55, .28, .28), .17); a.ink(oval(.72, -.55, .28, .28), .085, "#ffffff"); b = smooth([(-.66, -1.05, "c"), (.66, -1.05, "c"), (.56, -.30), (.34, 0, "c"), (-.34, 0, "c"), (-.56, -.30)]); a.shape(b, "#ffffff", .06, shade="#9aa6cc", sa=.5); a.shape(oval(0, -1.05, .66, .17), "#c9d3e6", .045); a.fill(op_and(oval(0, -1.05, .60, .14), oval(0, -.96, .50, .12)), "#5a2c14"); a.shape(oval(0, .04, .98, .17), "#ffffff", .05, shade="#9aa6cc", sa=.5)


@act("07")
def s07(f):
    """Asleep on their feet. One of them goes over."""
    q = f.q; fl_ = tick(q, .12, .62) ** 2.2; hit = .62
    for i, (k, x, d, ln, sn) in enumerate((("s0", 205, 5.6, 7, .8), ("w1", 400, 5.5, -5, .6), ("s2", 830, 5.7, -4, .9))): folk(f, k, sp("07", x, d), lean=ln + 2.5 * math.sin(2.2 * f.t + i), snow=sn, eyes="shut", m="o", op=.35 + .25 * math.sin(3 * f.t + i), tilt=(6, -14, 8)[i], over=(lambda a, i=i: W.snore(a, .20 + .12 * math.sin(3 * f.t + 2 * i))) if i != 1 else None); zzz_(f, sp("07", x + 40, d, z=2.35), .24, .3 * i)
    P = sp("07", 620, 4.9); folk(f, "p1", P + [0, 0, .30 * fl_], lean=-88 * fl_ + (4 * math.exp(-7 * (q - hit)) * math.sin(30 * (q - hit)) if q > hit else 0), eyes="shut", m="o", tilt=0, snow=.9 * (q < .4), zf=.5)
    if q > hit - .03: smoke(f, P + [-.9, -.2, .05], f.s.t0 + hit - .03, .8, 26, .2, 1.5, (.12, .42), .35, .95, 4, (1, 1, 1), (.76, .84, .95)); f.shake = .5 * math.exp(-9 * max(0, q - hit))
    townsnow(f); f.focus = 5.3; f.dofk = .5


@act("08")
def s08(f):
    """The youngest engineer on the job."""
    q = f.q; s = math.sin(2 * math.pi * 1.35 * q); pop = 1.52; r = .10 + .50 * ss(q, .15, 1.45); hp = sp("08", 430, 4.3)
    olds(f, (("beard", sp("08", 150, 5.5)), ("laugher", sp("08", 660, 6.2)), ("bun", sp("08", 850, 5.2))), each=dict(beard=dict(ht=6 + 5 * s, look=.8, looky=.4, lid=.35, hr=(1.45, 1.4), sr="point", rr=0), laugher=dict(ht=5 * s, hx=.05 * s), bun=dict(ht=-5 - 5 * s, look=-.9, lid=.42, hl=(-1.55, 1.35 + .1 * s), sl="point", rl=180)))
    hero(f, hp, size=.31, ht=2 - 2 * s, mouth="smirk", lid=.44 if q < pop else .28, look=-.1 + .9 * ss(q, 1.6, 1.8), hl=(-.72, 2.1), hr=(1.05, 1.95), pr=held(gluebrush, 0, 10, .9), over=gum(r, left=False) if q < pop else None, hat=1)
    if q > pop: x, y, _ = px(f, hp + [0, 0, 1.45]); f.front.append(rays(f, x, y, 45, 150, 13, "#ff8fc0", .95 * math.exp(-8 * (q - pop)), 10, 3))
    f.focus = 4.5; f.dofk = .8


@act("09")
def s09(f):
    """Out there is the cloud he has to get through."""
    q = f.q; fl_ = (math.exp(-9 * max(0, q - .48)) * (q > .48) + .8 * math.exp(-12 * max(0, q - .62)) * (q > .62)); b = abs(math.sin(2 * math.pi * 1.7 * q)); P = np.array([1.80 - .10 * q, -5.1 - 1.15 * q, .03 * b])
    def li(L, z): m = ((z > 420) & (z < 2500)).astype(f32); m = cv2.GaussianBlur(m, (0, 0), 20 * f.k) * (z > 300); return L * (1 + 2.2 * fl_ * m)[..., None] + np.array((.35, .42, .60), f32) * (fl_ * m)[..., None] * .6
    f.lin.append(li); bolt(f, (-70, -640, 300), (-10, -660, 120), .48, 3); bolt(f, (40, -650, 260), (70, -660, 130), .62, 8)
    hero(f, P, size=.33, zf=.4, walk=(q * 1.7) % 1, face=1, lean=4, ht=-4, mouth="smirk", lid=.42, look=-.7, looky=-.3, hl=(-1.0, .35), sl="open", rl=-60, hr=(.95, 2.0), flip=True, under=lambda a, p: sackon(a, -1.15, -.25, 24, mir=True), over=gum(.30)) ; bird(f, P + [.55, 0, 2.05 + .0], .13, flip=False, zf=.5)
    bold = None; f.focus = 5.0; f.dofk = .5


def sackon(a, x, y, rot, s=3.1, mir=False):
    """mir: the one who carries it is drawn turned round, the letters must not be."""
    with a.at(x, y, rot):
        if mir: a.c.scale(-1, 1)
        W.put(a, "sack", s)


def bolt(f, A_, B_, t0, seed):
    """Lightning in the cloud."""
    q = f.q - t0
    if not 0 <= q < .16: return
    r = np.random.default_rng(seed); A_, B_ = np.asarray(A_, float), np.asarray(B_, float); n = 9; P = [A_ + (B_ - A_) * i / n + (r.normal(0, 9, 3) if 0 < i < n else 0) for i in range(n + 1)]
    def fn(D, z): x, y, _ = f.cam.project(np.array(P)); l = X.Lay(f.cam); p = skia.Path(); p.moveTo(float(x[0]), float(y[0])); [p.lineTo(float(a), float(b)) for a, b in zip(x[1:], y[1:])]; l.c.drawPath(p, X.paint((.75, .88, 1), .8, 15 * f.k, blur=8 * f.k)); l.c.drawPath(p, X.paint((1, 1, 1), 1.0, 5 * f.k)); rgb, a = l.arr(); m = (z > 300).astype(f32); return X.alpha_over(D, rgb * m[..., None], a * m)
    f.back.append(fn)


MAY = sp("10", 540, 4.35)


def mayor(f, deep=1.02, snow=.8, flower=0.0, eyes="shut", m="o", op=.5, hands=None, prop=None, tilt=0.0, over=None, size=.34, bubble=0.0, pos=None, look=0.0, looky=0.0, brow=0.0, lean=0.0):
    """Up to his chin in the snow. deep: what of him is under the snow, 1.02 = the chin."""
    def p(a):
        C9.cit(a, "p1", f.t, eyes=eyes, m=m, op=op, tilt=tilt, hands=hands, props=prop, look=look, looky=looky, brow=brow); W.chain(a)
        with a.at(0, .6, tilt):
            with a.at(0, -.6): W.bowler(a, snow, flower, f.t)
        if bubble > 0: W.snore(a, bubble)
        if over: over(a)
    return f.draw(p, deep, MAY if pos is None else pos, size=size, zf=0.0, noshadow=True, tilt=lean)


def heap(f, P, r=.62, n=13, h=.13):
    """The snow right in front of somebody who stands in it."""
    it = [(np.asarray(P, float) + np.array([r * math.cos(a), r * .7 * math.sin(a), h * .2]), .18 + .07 * math.sin(7 * i), .96, i, 50 * i) for i, a in enumerate(np.linspace(math.pi * 1.05, math.pi * 1.95, n))]; FX.puff(f, it, (.97, .98, 1.0), (.86, .90, .97))


@act("10")
def s10(f):
    """The mayor snores, snow up to his chin."""
    q = f.q; b = .5 - .5 * math.cos(2 * math.pi * .85 * q); mayor(f, snow=.75 + .12 * q, op=.25 + .5 * b, bubble=.10 + .36 * b, tilt=3 * math.sin(2 * math.pi * .42 * q)); heap(f, MAY); zzz_(f, MAY + np.array([.42, 0, .55]), .30, .1)
    for i, (k, x, d, t_) in enumerate((("s3", 185, 6.6, 12), ("w0", 905, 6.2, -10))): P = sp("10", x, d); f.draw(lambda a, k=k, t_=t_: W.folk(a, k, f.t, snow=.9, eyes="shut", m="o", op=.3, tilt=t_), 2.1, P, size=.32, zf=0.0, noshadow=True); heap(f, P, .55); zzz_(f, P + np.array([.35, 0, .95]), .24, .4 * i)
    bird(f, MAY + np.array([.0, .05, .99 + .03 * q]), .12, zf=.4) if False else None; townsnow(f); f.focus = 4.4; f.dofk = .7


@act("11")
def s11(f):
    """Till SPRING: a flower comes up on his hat."""
    q = f.q; w = f.w(3, 19) - f.s.t0; g = max(0.0, back(q, w - .12, w + .20, 1.9)); b = .5 - .5 * math.cos(2 * math.pi * .85 * (q + 1.28)); mayor(f, snow=.95, flower=g, op=.25 + .5 * b, bubble=.10 + .36 * b); heap(f, MAY + np.array([0, 0, .10]), .50); zzz_(f, MAY + np.array([.42, 0, .55]), .30, .1)
    if g > .9: x, y, _ = px(f, MAY + np.array([.02, 0, 1.55])); f.front.append(rays(f, x, y, 70, 140, 11, "#ffe23f", .9 * math.exp(-6 * (q - w - .1)), 9, 3))
    B = MAY + np.array([.62 - .5 * ss(q, .3, .8) + .12 * math.sin(9 * q), 0, 1.72 + .10 * math.sin(13 * q)]); f.draw(bee, 0.0, B, size=.20, zf=.4, noshadow=True, flip=True); townsnow(f, 260); f.focus = 2.9; f.dofk = .7


def bee(a): [a.shape(oval(-.10 + .2 * i, -.45, .22, .34, rot=-20 + 40 * i), "#dff4ff", .036) for i in (0, 1)]; b = oval(0, 0, .52, .36); a.shape(b, "#ffc81e", .05, shade="#a8660f", sa=.4); a.fill(op_and(b, op_or(rrect(-.18, -.5, .14, 1, 0), rrect(.10, -.5, .14, 1, 0))), INK); a.ink(b, .05); a.shape(oval(.40, -.06, .11, .13), "#ffffff", .03); a.fill(oval(.43, -.05, .05, .06), INK)


# ------------------------------------------------------------------ the boss and his normal plane
@act("12")
def s12(f):
    """A normal plane: look at that."""
    q = f.q; u = ss(q, .05, .55); ar = back(q, .80, 1.02, 2.0); b = abs(math.sin(2 * math.pi * 1.8 * q)) * (1 - ss(q, .6, .7)); P = np.array([lerp(-1.9, -.70, u), -32.0, .04 * b]); P = sp("12", lerp(60, 400, u), 4.5)
    boss(f, P, size=.33, walk=(q * 1.8) % 1 if u < .98 else None, face=1, lean=3 - 5 * ar, ht=-3 - 4 * ar, mouth="grin", eyes="drop" if q < .8 else "happy", lid=.3, look=.5, browA=.4, hat=0, hl=(-1.3, 2.0), hr=(lerp(1.5, 1.95, ar), lerp(2.0, .95, ar)), sr="open", rr=-10, over=both(leather, lambda a, p: W.shawl(a, f.t)), zf=.4); bird(f, MO_wing(f, 5.2, -.2), .17, zf=.5) if False else None
    R = np.array([3.0, -27, 0]); n = R + np.array([-1.4, -3.6, 2.2]); glint(f, n, 1.4, math.sin(math.pi * tick(q, .95, 1.55)), 70 * q); flurry(f, 200, (12, 12, 8), (.4, 0, -.8), (.008, .02), 4, .8); f.focus = 5.0; f.dofk = .5


BW = dict(x=3.0, y=-27.0, z=0.0, a=152.0, p=0.0, r=0.0)
def onb(P): return MO.world(BW, P)


@act("13")
def s13(f):
    """So smooth that the bird can't hold on."""
    q = f.q; s = math.sin(2 * math.pi * 1.5 * q); bp = onb((4.35, 1.75, 0)); H = onb(wp(5.15 + .45 * s, -.25, .03)); h = f.local("boss", bp, H, hr=.30); u = tick(q, .12, .98); x = lerp(2.9, 7.0, u ** 1.7); W_ = onb(wp(min(x, 6.65), -.45, .02)) + (np.array([0, 0, -3.0]) * max(0, u - .93) ** 1.2)
    boss(f, bp, zf=.25, lean=5 * s, ht=9, mouth="grin", eyes="happy", browA=.2, hat=0, hr=(1.2, 2.3), hl=(h[0], h[1]), sl="open", rl=180, front="l", over=both(leather, lambda a, p: W.shawl(a, f.t, .6)))
    f.draw(lambda a: (C3.bird(a, f.t)), 1.0, W_, size=.17, zf=.5, tilt=-16 - 10 * u + 5 * math.sin(14 * q), flip=True, noshadow=True); [glint(f, onb(wp(x_, -.5, .02)), .55, .9 * math.sin(math.pi * tick(q, t, t + .5)), 80 * q) for x_, t in ((5.4, .05), (4.6, .55))]; f.focus = 3.8; f.dofk = .6


@act("13b")
def s13b(f):
    """Off they go, side by side."""
    q = f.q; f.blur = .12
    for k in ("h", "b"): props(f, k); c = f.thing(k); [smoke(f, MO.world(dict(c, z=0), (s * ENG, .0, .2)) + [0, 1.2, 0], f.s.t0 + .0, .9, 20, .3, 2.2, (.35, 1.2), .5, .75, 3 + s, (1, 1, 1), (.76, .84, .95)) for s in (-1, 1)]
    pilot(f, "h", "hero", x=-.0, mouth="smirk", lid=.4, hl=(-.7, 2), hr=(.7, 2), over=gum(.4)); pilot(f, "b", "boss", x=.0, mouth="grin", eyes="happy", hat=0, over=leather); flurry(f, 200, (14, 14, 9), (.4, 0, -1), (.01, .024), 4, .8); f.dofk = 0; f.shake = .10


@act("14")
def s14(f):
    """Two little planes, one very large cloud."""
    q = f.q; [props(f, k) for k in ("h", "b")]; fl_ = math.exp(-8 * max(0, q - .62)) * (q > .62) + .8 * math.exp(-10 * max(0, q - .78)) * (q > .78)
    def li(L, z): m = ((z > 90) & (z < 600)).astype(f32); m = cv2.GaussianBlur(m, (0, 0), 22 * f.k); return L * (1 + 1.9 * fl_ * m)[..., None]
    f.lin.insert(0, li); skycloud(f); bolt(f, (-60, 250, 90), (-10, 262, -20), .62, 4); bolt(f, (80, 290, 110), (60, 300, 10), .78, 9); flurry(f, 160, (40, 40, 26), (1, 0, -2), (.03, .08), 4, .8, near=4); f.dofk = 0


def skycloud(f):
    """Soft shreds round the edge of the big cloud."""
    g = np.random.default_rng(9); it = [((g.uniform(-230, 190), g.uniform(150, 210), g.uniform(-130, 150)), g.uniform(22, 50), .20, i, g.uniform(0, 360) + 3 * f.t) for i in range(26)]; FX.puff(f, it, (.62, .68, .80), (.34, .40, .53))


@act("15")
def s15(f):
    """Something weird: his wings turn white, and then it cracks."""
    q = f.q; props(f, "h"); props(f, "b", alpha=.7); lean(f, "h", "hero", mouth="smirk", lid=.40, look=-.5, over=gum(.28 + .10 * math.sin(3 * q)), ht=3 * math.sin(20 * q)); pilot(f, "b", "boss", mouth="o", open=.5, eyes="wide", look=.9, hat=0, over=leather); it = shed(f, "h", f.s.t0 + .95, f.s.t1, 9, 4, size=(.12, .24), sides=(-1,)); pieces(f, it); fly_sky(f); f.shake = .10 + .25 * (q > 1.2) * abs(math.sin(40 * q)) * .5
    for t_ in (1.22, 1.52): k = q - t_; x, y, _ = px(f, f.on("h", wp(4.1 if t_ < 1.4 else 5.2, 0, .1) * [-1, 1, 1])); (0 <= k < .3) and f.front.append(rays(f, x, y, 30, 120, 12, "#ffffff", .95 * math.exp(-9 * k), 9, 3 + int(10 * t_)))


@act("16")
def s16(f):
    """Big white chunks fall off his plane."""
    q = f.q; props(f, "h"); lean(f, "h", "hero", mouth="smirk", lid=.42, look=-.6, over=gum(.40)); it = shed(f, "h", f.s.t0 - .25, f.s.t1, 44, 7, back_=9.0, out_=1.6, size=(.24, .50), g=8.0, life=1.8, kick=5.0, big=.5); pieces(f, it); fly_sky(f); f.shake = .35 * math.exp(-5 * max(0, q - .30)) * (q > .30)


# ------------------------------------------------------------------ in the boss's cockpit
def outside(f, seed=1, a=.9, n=9, v=-7.0, ice=0, zc=1.3):
    """What goes past the windows: shreds of cloud, and pieces of his rival's plane. The room itself hides the rest."""
    g = np.random.default_rng(seed)

    def fog(L, z):
        m = (z > 30).astype(f32); m = cv2.GaussianBlur(m, (0, 0), .8 * f.k) ; R = f.cam.rays(); el = R[..., 2] / np.linalg.norm(R, axis=-1); az = np.arctan2(R[..., 0], R[..., 1]); T_ = M7._tex()[0]; u = ((az * 700 + f.t * 900 * (np.sign(R[..., 0]))) % 1024).astype(f32); w = ((el * 900 + 300) % 1024).astype(f32); N = cv2.remap(T_, u, w, cv2.INTER_LINEAR); c = M7.FOG * (1.12 + .9 * np.clip(el, -.4, .5)[..., None] + .75 * N[..., None]); return L * (1 - m[..., None]) + c * m[..., None]
    f.lin.insert(0, fog)
    if ice:
        it = []; r = np.random.default_rng(seed + 50)
        for i in range(ice): tb = f.s.t0 - .6 + (f.d + .7) * (i + r.random()) / ice; q = f.t - tb; s = 1 if r.random() < .80 else -1; s *= (1 if f.cam.loc[0] < .05 else -1); x = s * r.uniform(2.0, 3.4); y = -2.2 + 5.5 * q; z_ = r.uniform(1.5, 2.9) - 1.5 * q - 1.6 * q * q; (0 < q < 1.3) and it.append(((x, y, z_), r.uniform(.22, .42), ("chunk0", "chunk1", "chunk2")[i % 3], int(r.integers(18) + 26 * q), (0, 5.5, -1.5 - 3.2 * q)))
        pieces(f, it, "back")


def seat_boss(f, **k):
    q = dict(size=.30, zf=.30, hat=0, contact=False, noshadow=True, over=leather); q.update(k); z = q.pop("dz", 0.0); x = q.pop("dx", 0.0); boss(f, np.array([x, -.02, .62 - rig.FOOT["boss"] * .30 + 3.05 * .30 + z]), **q)
def seat_hero(f, **k): q = dict(size=.30, zf=.30, contact=False, noshadow=True); q.update(k); z = q.pop("dz", 0.0); x = q.pop("dx", 0.0); hero(f, np.array([x, -.02, .62 - rig.FOOT["hero"] * .30 + 3.0 * .30 + z]), **q)


def yoke(f, ang=0.0, y=-.66, z=.98, c="#1c2026", lo=0.0):
    """Steering wheel in front of the pilot."""
    def p(a): a.shape(rrect(-.12, .1, .24, 3.0, .05), "#3a4048", .05, lite="#aab4c4", la=.6); b = smooth([(-1.25, -.75), (-1.02, -.95), (-.80, -.70), (-.72, -.18, "c"), (.72, -.18, "c"), (.80, -.70), (1.02, -.95), (1.25, -.75), (1.12, .12), (.8, .28), (-.8, .28), (-1.12, .12)]); a.shape(b, c, .06, shade="#000000", sa=.5, lite="#9aa6b8", la=.7); a.shape(oval(0, .05, .26, .24), "#ffc81e", .05)
    f.draw(p, 0.0, np.array([0, y, z]), size=.17, zf=.1, tilt=ang, noshadow=True)


@act("17")
def s17(f):
    """Pieces tumble past the boss's window."""
    q = f.q; outside(f, 3, ice=15); u = ss(q, .10, .34); b = ss(q, .8, 1.0); seat_boss(f, lean=6 * u, hx=.10 * u, ht=5 * u, mouth="o" if b < .5 else "grin", open=.35 + .3 * u, eyes="wide", look=lerp(-.4, .95, u), looky=.5 * math.sin(2 * math.pi * 1.6 * q) * u, browL=.10 * u, browR=.10 * u, hl=(-.72, 2.15), hr=(.72, 2.15)); yoke(f, 4 * math.sin(3 * q)); f.focus = 2.2; f.shake = .06


@act("18")
def s18(f):
    """Thrilled."""
    q = f.q; w = f.w(7, 4) - f.s.t0; outside(f, 5, ice=8); j = abs(math.sin(2 * math.pi * 1.9 * max(0, q - w))) * (q > w); g = ss(q, .15, .55); cl = math.sin(2 * math.pi * 3.6 * q); seat_boss(f, dz=.10 * j, ht=4 * math.sin(2 * math.pi * .95 * q), mouth="grin", eyes="drop" if q < w else "happy", lid=lerp(.1, .35, g), look=.5 * (1 - g), browA=.5 * (1 - g), browL=.14 * j, browR=.14 * j, sq=-.05 * j, hl=(-.34 - .16 * cl if q > w else -.5, 1.9), hr=(.34 + .16 * cl if q > w else .5, 1.9), sl="open", sr="open", rl=-60, rr=-120, front="lr"); glint(f, np.array([.10, -.35, 1.33 + .1 * j]), .32, math.sin(math.pi * tick(q, .5, .95)), 70 * q); f.focus = 1.85; f.shake = .05


@act("19")
def s19(f):
    """See? It's falling ..."""
    v = loud(f.t); q = f.q; outside(f, 8, ice=13); j = math.sin(2 * math.pi * 2.8 * q); seat_boss(f, lean=-5 + 1.5 * j, ht=-4 + 3 * v, hx=-.1, mouth="yell" if v > .10 else "grin", open=.2 + .8 * v, eyes="happy" if v < .1 else "drop", lid=.1, look=.2, browA=-.3, browL=.1, browR=.1, hl=(-1.95, 1.05 + .10 * j), sl="point", rl=176, hr=(1.2, 1.5 - .3 * v), sr="fist", front="l"); yoke(f, 3 * j); f.shake = .18 * v; f.focus = 2.1


@act("20")
def s20(f):
    """A picture with the falling pieces, for the album."""
    v = loud(f.t); q = f.q; outside(f, 12, ice=14); fl_ = math.exp(-9 * max(0, q - .42)) * (q > .42); seat_boss(f, lean=-3, ht=-7 + 2 * v, mouth="grin" if v < .12 else "yell", open=.3 + .7 * v, eyes="happy", look=-.1, browL=.1, browR=.1, hl=(-1.1, .45), sl="open", rl=-110, hr=(1.45, 2.3), sr="fist")
    def fr(D, z): D = D * (1 - .0) + fl_ * .85 * (1 - D); return D
    f.post.append(fr); phoneframe(f); f.shake = .10 * v; f.focus = 2.0


def phoneframe(f):
    """The picture as his phone sees it."""
    def p(a): a.ink(rrect(-4.35, -7.1, 8.7, 11.0, .55), .16, "#ffffff"); [a.line(q, .09, "#ffffff", .55, taper=None) for q in ([(-1.45, -7.1), (-1.45, 3.9)], [(1.45, -7.1), (1.45, 3.9)], [(-4.35, -3.4), (4.35, -3.4)], [(-4.35, .2), (4.35, .2)])]; a.shape(oval(0, 5.05, .62, .62), "#ffffff", .05); a.ink(oval(0, 5.05, .80, .80), .10, "#ffffff"); a.shape(oval(-3.7, -6.45, .17, .17), "#ff2d2d", .03); [a.ink(smooth(q, closed=True), .07, "#ffe23f") for q in ([(-1.25, -2.0), (1.15, -2.0), (1.15, .5), (-1.25, .5)],)] if False else None
    paint2d(f, p, 540, 960, 108, "post")


@act("21")
def s21(f):
    """It isn't his plane that breaks: calm behind the window, bubble gum and all."""
    q = f.q; props(f, "h"); lean(f, "h", "hero", mouth="smirk", lid=.44 + .5 * blink(q, .9), look=.4, looky=.1, hr=(lerp(.95, 1.5, ss(q, .75, .95)), lerp(1.97, .3 + .25 * math.sin(14 * q), ss(q, .75, .95))), sr="open", rr=-70, over=gum(.22 + .25 * ss(q, 0, .7), left=False)); it = shed(f, "h", f.s.t0 - .8, f.s.t0 + .35, 16, 9, back_=8.0, size=(.20, .36), g=7.0, life=2.2, kick=3.0); pieces(f, it); fly_sky(f, a=.12); B = f.on("h", wp(4.9, -.3, .03) * [1, 1, 1]); bird(f, B, .17, flip=True, zf=.5, tilt=-8 + 3 * math.sin(9 * q)); [glint(f, f.on("h", wp(x_, -.1, .06)), .6, .9 * math.sin(math.pi * tick(q, t, t + .5)), 60 * q) for x_, t in ((3.6, .5), (4.8, .9))]


@act("22")
def s22(f):
    """ICE: inside it still has the shape of the wing."""
    q = f.q; P = np.array([0, 6 * q, 0]); i = min(29, int(q / f.d * 29.99)); pieces(f, [(P + [0, 0, .03 * math.sin(3 * q)], 1.20, "big", i, (0, 6, 0))] + [((x + .1 * q, 6 * q + y, z_ - .5 * q), s, "chunk%d" % (j % 3), int(14 * q + 5 * j), (0, 6, -.5)) for j, (x, y, z_, s) in enumerate(((-.9, 1.3, 1.15, .22), (.95, 1.8, -.9, .26), (-.7, 2.4, -1.5, .30), (.8, 2.6, 1.9, .24)))]); flurry(f, 170, (5, 5, 5), (.3, 0, -.8), (.006, .016), 6, .95, near=.6); mist(f, 8, a=.10); k = tick(q, .32, .85); glint(f, P + [.48, -.5, .32], .30, .9 * math.sin(math.pi * k), 90 * q); glint(f, P + [-.55, -.5, -.09], .25, .9 * math.sin(math.pi * tick(q, .6, 1.1)), 60 * q); f.dofk = 0
