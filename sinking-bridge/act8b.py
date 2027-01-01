"""What everybody does in the bridge film, pictures 20 to 36."""
import act8 as A8
from act8 import *


# ------------------------------------------------------------------ under water
FISH = (("#ff8a1c", "#a8400a", "#ffe0a0"), ("#ffd23f", "#a8660f", "#fff6c0"), ("#3fa7ff", "#144a8a", "#d0ecff"), ("#ff5a7a", "#8a1434", "#ffd0dc"))


def fish(a, c=0, t=0.0, eye=0.0):
    """Little fish, swimming to the left."""
    c, d, l = FISH[c % 4]; w = .22 * math.sin(14 * t); a.shape(smooth([(.62, 0), (1.25, -.48 + w, "c"), (1.12, w * .6), (1.25, .48 + w, "c")]), c, .056, shade=d, sa=.5); a.shape(smooth([(-.12, -.42), (.20, -.86), (.52, -.34)]), c, .050, shade=d, sa=.5); b = smooth([(-.98, .02), (-.55, -.40), (.10, -.48), (.74, -.10), (.74, .10), (.10, .48), (-.55, .42)]); a.shape(b, c, .060, shade=d, sa=.55, sdx=.10, sdy=.10, sblur=.07, lite=l, la=.8)
    with a.clip(b): [a.fill(oval(x, 0, .07, .6), l, .75) for x in (-.05, .30)]
    a.shape(oval(-.56, -.10, .19 + .06 * eye, .19 + .06 * eye), "#ffffff", .040); a.fill(oval(-.62, -.10, .08, .09), INK); a.line([(-.94, .16), (-.78, .20)], .05, INK, taper=(.2, .2)) if not eye else a.shape(oval(-.88, .17, .06, .08), "#5a1020", .03); a.shape(smooth([(-.10, .10), (.20 + .1 * w, .36), (-.06, .30)]), l, .040)


def school(f, L, seed=1, s=.30, zf=.6):
    """L = (world point, colour, flip, phase)."""
    for P, c, fl, ph in L: f.draw(lambda a, c=c, ph=ph: fish(a, c, f.t + ph, 1.0 if fl == 2 else 0), 0.0, np.asarray(P, float), size=s, zf=zf, flip=bool(fl), noshadow=True, tilt=6 * math.sin(3 * f.t + 5 * ph))


@act("20")
def s20(f):
    """Dive: it lies there on the bottom, and the fish use it."""
    q = f.q; k = math.exp(-3.4 * q); g = np.random.default_rng(3); c = f.cam
    for i in range(34): P = c.loc + c.f * g.uniform(1.6, 4.5) + c.r * g.uniform(-1.4, 1.4) + c.u * (g.uniform(-2.4, 2.2) + 1.6 * q); bubbles_still(f, P, g.uniform(.02, .12), min(1, 1.7 * k))
    L = []
    for i in range(7): x = -6.5 + 2.0 * i - 1.6 * q + .5 * math.sin(i); L.append(((x, -1.2 + .8 * math.sin(2.1 * i), EDOWN + .75 + .35 * math.sin(1.7 * i + 2 * q)), i % 4, 0, .13 * i))
    school(f, L, s=.42); bubbles(f, lambda t: (2.0, 2.4, EDOWN + .2), 9, 1.7, 5, .4, (.04, .16), 1.3); bubbles(f, lambda t: (-5.5, -3.0, EDOWN + .2), 7, 1.7, 6, .4, (.04, .14), 1.3); f.wat = dict(rough=.07, b=.050, a=(.17, .036, .030)); f.mb = .2


def bubbles_still(f, P, r, a):
    if a < .03: return
    f.draw(lambda q: (q.fill(oval(0, 0, r * 8, r * 8), "#c8f4ff", .30 * a), q.ink(oval(0, 0, r * 8, r * 8), .10, "#eafcff", .9 * a), q.fill(oval(-r * 2.8, -r * 3.0, r * 1.7, r * 1.7), "#ffffff", .9 * a)), 0.0, P, size=.12, zf=3, noshadow=True)


@act("21")
def s21(f):
    """The ship glides right over it."""
    q = f.q; c = f.thing("s"); f.shake = .10; L = []
    for i in range(6): d = ss(q, .05 * i, .35 + .05 * i); L.append(((3.4 - 1.25 * i + .9 * q * (1 if i % 2 else -1), -2.6 + .5 * math.sin(3 * i), EDOWN + lerp(1.9 + .3 * math.sin(2 * i), .50, d)), i, 2, .2 * i))
    school(f, L, s=.34); bubbles(f, lambda t: MO.world([k for k in MO.things("21", t) if k["k"] == "s"][0], (0, 10, -4.9)), 60, 1.2, 8, 2.6, (.03, .15), .5); bubbles(f, lambda t: MO.world([k for k in MO.things("21", t) if k["k"] == "s"][0], (0, 24, -3.0)), 50, 1.1, 9, 1.6, (.03, .16), .5); f.wat = dict(rough=.08, b=.066, a=(.20, .045, .036))


# ------------------------------------------------------------------ a bridge that lifts is like a doorway
@act("22")
def s22(f):
    """Posts left and right, something hard on top."""
    q = f.q; u = ss(q, .32, .62); I = []
    if u > 0:
        y = BB - BH - .2; pts = [(-TX + 1.0, y, 1.0), (-TX + 1.0, y, BUP - 1.9), (TX - 1.0, y, BUP - 1.9), (TX - 1.0, y, 1.0)]; P = np.array([px(f, p)[:2] for p in pts]); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); w = np.linspace(0, d[-1] * u, 60); L = [(float(np.interp(s, d, P[:, 0])), float(np.interp(s, d, P[:, 1]))) for s in w]; I = [(L, 34, "#14386e", .95), (L, 21, "#ffe23f", 1.0)]; f.front.append(ink_lines(f, I))
    for k in range(3): gull(f, (-6 + 5 * k + 5 * q, 76, 20 + 2.5 * k + .5 * math.sin(3 * q + k)), .7, .2 * k, flip=True)
    f.dofk = 0


@act("22b")
def s22b(f):
    """Most people fit."""
    q = f.q; u = q / 1.69; y = lerp(3.2, -2.6, u); cit(f, "w2", (.0 + .02 * math.sin(6 * q), y, 0), size=.285, legs=steps(q, 1.75), m="smile", lid=.15, turn=.15, tilt=2.5 * math.sin(11 * q), hands={1: (1.0, 1.9 + .06 * math.sin(11 * q)), -1: (-.95, 2.5 + .2 * math.sin(11 * q))}, props={1: lambda a: C9.cup(a, .8, .62)}); f.focus = 5.2; f.dofk = .6


@act("23")
def s23(f):
    """He only loses his hat."""
    q = f.q; u = q / .97; y = lerp(1.5, -1.35, u); L = 2.55; b = .035 * abs(math.sin(11 * q)); th = .47; k = max(0, q - th); hit = k > 0; cit(f, "tl", (0, y, b), size=.30, L=L, legs=steps(q, 1.6, .5), m="flat" if q < th + .05 else "o", lid=.35, looky=-.9 * (q > th + .03), hands={-1: (-.95, 2.5), 1: (lerp(.95, .80, ss(k, .08, .22)), lerp(2.5, -1.2, ss(k, .08, .22)))}, hatup=(3.0 * k - 6.5 * k * k + .0) if hit else 0, hatrot=-170 * k if hit else 0, front=(1,)); x, yy, _ = px(f, (0, -.3, 2.62))
    if hit: f.front.append(rays(f, x, yy, 60, 130, 10, "#ffffff", .9 * math.exp(-8 * k), 8, 2)); dustfall(f, f.s.t0 + th, 24)
    f.shake = .12 * math.exp(-10 * k) * hit; f.focus = 5.0; f.dofk = .5


def dustfall(f, t0, n): spray((0, -.30, 2.62), (0, -.5, -.1), t0, n, 4, sz=(.012, .035), cols=("#ffffff", "#e8e2d4", "#d8d0c0"), sp=.5, life=(.4, .8))(f)


@act("24")
def s24(f):
    """BONK."""
    q = f.q; th = f.w(15, 4) - f.s.t0 + .02; k = q - th; hit = k > 0; e = math.exp(-7 * max(0, k)); L = 2.62; u = ss(q, 0, th); y = lerp(1.7, -.02, q / th) if not hit else -.02 + .30 * (1 - math.exp(-9 * k)); s = math.sin(20 * k) * math.exp(-4 * max(0, k)); cit(f, "bb", (0, y, 0), size=.325, zf=.1, L=L, legs=steps(q, 2.0, .5) if not hit else None, m="smile" if not hit else "o", op=.8, eyes="drop" if not hit else ("x" if k < .55 else "drop"), lid=.3 if not hit else .5, tilt=-13 * (1 - math.exp(-16 * max(0, k))) * hit + 7 * s, hx=.0, hy=.22 * e * hit, hands={-1: (-1.3, 2.25), 1: (lerp(1.0, 1.55, min(1, max(0, k) * 9)), lerp(2.4, 1.2, min(1, max(0, k) * 9)))}, props={-1: lambda a: (a.c.translate(-.30, .25), ball(a, f.t if not hit else 0))}, bump=ss(k, .12, .42) if hit else 0)
    x, yy, _ = px(f, (0, -.3, 2.64)); f.shake = 1.0 * e * hit
    if hit:
        f.front.append(rays(f, x, yy, 120, 330, 18, "#ffe23f", .98 * math.exp(-5 * k), 15, 2)); dustfall(f, f.s.t0 + th, 60)
        for i in range(4): a = 2 * math.pi * (i / 4 + .55 * k); paint2d(f, lambda A, a=a: C9.star(A, .42, "#ffd23f"), x + 175 * math.cos(a), yy + 30 + 48 * math.sin(a), 62 * min(1, k * 7)) if math.sin(a) > -.99 else None
    f.focus = 4.3; f.dofk = .5


def ball(a, t): b = oval(0, 0, .74, .74); a.shape(b, "#ff8a2c", .062, shade="#a8400a", sa=.55, lite="#ffd8a0", la=.7); a.line([(-.74, .02), (.74, -.02)], .045, INK, taper=None); a.line([(0, -.74), (.02, .74)], .045, INK, taper=None); [a.line([(s * .55, -.50), (s * .22, 0), (s * .55, .50)], .045, INK, taper=None) for s in (-1, 1)]


# ------------------------------------------------------------------ nothing above it but sky
@act("26")
def s26(f):
    """Cut open: it goes down to the bottom."""
    q = f.q; c = f.thing("e"); hero(f, (14.6, -4.3, Q), size=.85, zf=.5, noshadow=True, contact=False, mouth="smirk", look=-.8, looky=.6, hl=(-1.3, 1.2), sl="thumb", hr=(.7, 2.2)); td = f.s.t0 + .80 * f.d
    bubbles(f, lambda t: (-6, -4.3, [k for k in MO.things("26", t) if k["k"] == "e"][0]["z"]), 34, .9, 3, 3.5, (.08, .30), 2.6); bubbles(f, lambda t: (6, -4.3, [k for k in MO.things("26", t) if k["k"] == "e"][0]["z"]), 34, .9, 4, 3.5, (.08, .30), 2.6); mud(f, (-5, -4.2, BED + .3), td, 1.2, 16, .5, 4.5, (.6, 1.7), .55, .5, 4, (.90, .84, .62), (.55, .58, .44)); mud(f, (5, -4.2, BED + .3), td, 1.2, 16, .5, 4.5, (.6, 1.7), .55, .5, 5, (.90, .84, .62), (.55, .58, .44))
    L = []
    for i, (x, z, d) in enumerate(((-7, -4.0, -1), (-3.5, -6.6, -1), (4.2, -5.0, 1), (8.0, -7.0, 1), (1.0, -7.6, -1))): r = ss(q, .1 + .06 * i, 1.0 + .05 * i); L.append(((x + d * 5.5 * r * (1 if abs(x + d * 5.5 * r) < 10.8 else 0) if abs(x + d * 5.5 * r) < 10.8 else d * 10.8, -4.4, z + .5 * math.sin(2 * i + 3 * q)), i, 0 if d < 0 else 2, .2 * i))
    school(f, L, s=.62); f.shake = .18 * math.exp(-8 * max(0, f.t - td)) * (f.t > td); f.wat = dict(caust=1.1); f.dofk = 0


@act("27")
def s27(f):
    """Up along the mast."""
    q = f.q; c = f.thing("s"); bowfoam(f, size=(.5, 1.5)); [gull(f, (5 - 3 * k - 2 * q, c["y"] + 14, 34 + 11 * k + math.sin(2 * q + k)), .7, .2 * k) for k in range(3)]; f.dofk = 0


@act("27b")
def s27b(f):
    """Nothing but sky, and one blue bird."""
    c = f.thing("s"); P = MO.world(c, (0, TD.MASTS[1][0], TD.MASTS[1][1] + .35)); bird(f, P, .36, flip=False, zf=1.0, noshadow=True); f.dofk = .0


# ------------------------------------------------------------------ over his, under the boss's
def crowd(f, L, jump=.16, seed=2):
    """People who cheer: (kind, x pixel, distance, colour of the cloth they wave)."""
    for i, (k, x, d, c) in enumerate(L):
        b = abs(math.sin(2 * math.pi * 1.9 * f.t + 1.9 * i)); s = math.sin(2 * math.pi * 1.9 * f.t + 1.9 * i); wv = lambda a, s=s, c=c: (a.shape(smooth([(0, .05, "c"), (.45, -.18 - .1 * s), (.95, -.06 + .18 * s), (1.35, -.20 - .1 * s, "c"), (1.30, .38 - .1 * s, "c"), (.9, .50 + .18 * s), (.45, .34 - .1 * s), (.02, .34, "c")]), c, .05, shade="#3a4a7a", sa=.3))
        cit(f, k, sp(f.s.id, x, d), lift=jump * b, m="grin" if i % 2 else "yell", op=.5 + .3 * b, eyes="happy", tilt=4 * s, turn=(.5 if x < 540 else -.5), hands={-1: (-1.15, -1.05 + .25 * s), 1: (1.15, -1.05 - .25 * s)}, props={(1 if x < 540 else -1): (wv if x < 540 else (lambda a, wv=wv: (a.c.scale(-1, 1), wv(a))))} if c else None)


@act("28")
def s28(f):
    """The whole town cheers."""
    bowfoam(f, size=(.5, 1.6)); crowd(f, (("w1", 185, 4.8, "#ffffff"), ("p0", 420, 5.6, None), ("s1", 690, 6.6, "#ffd23f"), ("p2", 895, 5.1, "#ffffff"))); confetti(f, sp("28", 520, 6.0) + [0, 0, 4.2], f.s.t0 - .25, 90, 6.0, 4, 3.0, .07); [gull(f, (2 - 4 * k - 3 * f.q, -20 - 4 * k, 15 + 5 * k), .6, .2 * k) for k in range(3)]; f.focus = 9; f.dofk = .25


@act("28b")
def s28b(f):
    """Right over his."""
    bowfoam(f, size=(.5, 1.7), spread=.34); f.dofk = 0; f.wat = dict(b=.10)


@act("29")
def s29(f):
    """CRUNCH."""
    q = f.q; k = q - MO.HIT; hit = k > 0; e = math.exp(-6 * max(0, k)); f.shake = .9 * e * hit; c = f.thing("b"); P = np.array([0.0, BB - BH - .2, BUP - .6]); s = math.sin(2 * math.pi * 4 * q)
    if hit:
        x, y, _ = px(f, P); f.front.append(rays(f, x, y, 90, 330, 20, "#ffffff", .95 * math.exp(-6 * k), 13, 4)); spray(P, (.5, -3.5, 2.5), f.s.t0 + MO.HIT, 90, 6, sz=(.05, .16), cols=("#f0b93a", "#a8662a", "#e2382c", "#ffffff"), sp=3.2, life=(.5, 1.1))(f); FX.ring(f, P, (0, 1, 0), .4, 4.0, f.s.t0 + MO.HIT, .6, n=26, size=(.3, 1.1), alpha=.6, seed=3)
    bp = MO.world(c, (-3.9, -2.55, 0)) + np.array([0, 0, 1.5 * math.sin(min(1, max(0, k) / .5) * math.pi) * hit]); boss(f, bp, size=.74, zf=1.0, contact=False, noshadow=True, tilt=-14 * ss(k, 0, .3) * hit, mouth="grin" if not hit else "yell", open=.7, eyes="happy" if q < .12 else "wide", look=.8, looky=.4, browA=.2, hl=(-1.5, .9 - .9 * hit + .2 * s), hr=(1.5, .9 - .9 * hit - .2 * s), sl="open", sr="open", rl=-140, rr=-40, hat=1 + .9 * math.sin(min(1, max(0, k) / .5) * math.pi) * hit); f.dofk = 0


@act("30")
def s30(f):
    """Stuck, with the boss's bridge on her mast like a hat."""
    q = f.q; c = f.thing("b"); s = math.sin(2 * math.pi * 1.5 * q); H = MO.world(c, (9.6, -3.7, .2)); boss(f, H + np.array([0, 0, -2.0]), size=.62, zf=3.0, foot_=None, contact=False, noshadow=True, tilt=7 * s, mouth="yell", open=.6, eyes="wide", looky=1.0, browA=0, hl=(-.42, -1.75), hr=(.42, -1.75), sl="fist", sr="fist", rl=-90, rr=-90, walk=(q * 2.4) % 1, hat=1.12, front="lr", sweat=.7) if False else boss(f, H + np.array([0, 0, -7.2]), size=1.08, zf=3.0, contact=False, noshadow=True, tilt=7 * s, mouth="yell", open=.6, eyes="wide", looky=1.0, browA=0, hl=(-.42, -1.75), hr=(.42, -1.75), rl=-90, rr=-90, walk=(q * 2.4) % 1, hat=1.12, front="lr", sweat=.7)
    for k in range(3): a = 2 * math.pi * (k / 3 + .35 * q); gull(f, c_ := MO.world(c, (0, 0, 7)) + np.array([9 * math.cos(a), 4 * math.sin(a), .8 * math.sin(3 * a)]), .9, .2 * k, flip=math.cos(a + 1.57) > 0)
    f.dofk = 0


# ------------------------------------------------------------------ the boss's new car
def atwindow(f, c, draw_, x0=-.10, w=.46, h=.42, zc=1.27, where="front"):
    """Somebody behind the side window of the car: painted on the glass.  c = the car (nose to the west); w, h half sizes of the window in metres."""
    R = MO.rot(c); P = MO.world(c, (.0, 0, 0)); sd = 1 if (f.cam.loc - P) @ (MO.world(c, (1, 0, 0)) - P) > 0 else -1; o = MO.world(c, (.775 * sd, x0, zc)); S = .245

    def paint(a):
        win = smooth([(-w / S, h * .62 / S, "c"), (-w * .74 / S, -h * .58 / S, "c"), (w * .62 / S, -h * .58 / S, "c"), (w * .96 / S, h * .62 / S, "c")], k=.12)
        with a.clip(win): a.fill(win, "#20303c"); draw_(a); a.fill(poly([(-w * .2 / S, -h / S), (w * .16 / S, -h / S), (-w * .24 / S, h / S), (-w * .62 / S, h / S)]), "#ffffff", .16)
        a.ink(win, .050, "#1a1c22")
    f.draw(paint, 0.0, o, size=S, zf=.35, noshadow=True)


def bossin(t, **k):
    """His head and shoulders at the wheel; driver looks out to us."""
    def g(a):
        with a.at(.15, .15, 0, .98, .98): rig.boss(a, rig.pose("boss", t=t, **k))
    return g


PC = dict(k="kw", x=PARK[0], y=PARK[1], z=PARK[2], a=90.0, p=0.0, r=0.0)


def carshade(f, c):
    """Soft dark under a car that is a layer of its own."""
    def fn(L, z):
        P = f.cam.loc.astype(f32) + z[..., None] * f.cam.rays().astype(f32); u = (P - MO.pos(c).astype(f32)) @ MO.rot(c).astype(f32); x, y = u[..., 0], u[..., 1]; m = np.clip((1.02 - np.abs(x)) / .22, 0, 1) * np.clip((2.25 - np.abs(y)) / .30, 0, 1); s = np.clip((1.0 - np.abs(x - .75)) / .30, 0, 1) * np.clip((2.2 - np.abs(y + .7)) / .4, 0, 1); k = np.maximum(m * .84, s * .52) * (np.abs(u[..., 2]) < .2); return (L * (1 - k[..., None])).astype(f32), z
    f.under.append(fn)


@act("31")
def s31(f):
    """He parks his new car on it."""
    q = f.q; c = f.thing("kw"); carshade(f, c); b = math.sin(2 * math.pi * 2.2 * q); atwindow(f, c, bossin(f.t, mouth="grin", eyes="happy" if .8 < q < 1.5 else "drop", lid=.3, look=-.5, browA=.3, hat=1, ht=3 * b, hl=(-1.0, 1.6)))
    for i, x in enumerate((-9, -4.5, .5, 5.0, 9.5)): bubbles(f, lambda t: (0, 0, 0), 1, .1, 1) if False else drip(f, (x, -EH - .05, Q - ET + .05), i)
    k = tick(q, 1.45, 1.80); glint(f, MO.world(c, (-.9, 1.95, .85)), .9, math.sin(math.pi * k), 60 * k); f.focus = 12; f.dofk = .2; gl = [(3.0, -3.9, 3.0), (-2.4, -3.9, 3.0), (8.0, -3.8, 2.4)]
    for i, P in enumerate(gl): glint(f, P, .5, max(0, math.sin(5 * q + 2.1 * i)) ** 6, 30 * i)


def drip(f, P, i, L=1.1):
    """Water still runs off the bridge."""
    r = np.random.default_rng(i); n = 7
    for j in range(n):
        ph = (f.t * 1.7 + r.random()) % 1.0; x = P[0] + r.uniform(-1.8, 1.8); z0 = P[2]; A = np.array([x, P[1], z0 - 2.6 * ph * ph]); B_ = A + [0, 0, .10 + .25 * ph]; a, b = px(f, A), px(f, B_); w = max(2.5, 52 / a[2]); f.front.append(ink_lines(f, [([a[:2], b[:2]], w, "#ffffff", .9)]))


@act("32")
def s32(f):
    """To see how it works: he measures it."""
    q = f.q; s = math.sin(2 * math.pi * 1.1 * q); dn = ss(q, .15, .9); p = np.array([6.95, -3.12, Q]); hn = (-1.10, 1.62 + .05 * s); boss(f, p, zf=.30, size=.30, lean=-9, hx=-.28, hy=.12, ht=-11 + 1.5 * s, mouth="flat" if q < 1.1 else "o", open=.25, lid=.35, look=-.45, looky=1.2, browA=.5, browL=.10 * ss(q, 1.1, 1.25), browR=.10 * ss(q, 1.1, 1.25), hat=1, hl=hn, sl="fist", rl=-170, hr=(.95, 1.9), sr="fist", front="l")
    A = f.at("boss", p, hn, hr=.30); f.draw(lambda a: C9.tape(a, lerp(.5, 7.2, dn)), 0.0, A + np.array([0, -1.05, 0]), size=.30, zf=1.2, tilt=1.2 * s, noshadow=True)
    e = A + np.array([0, -1.05, 0]); f.rings = [(float(e[0]), float(e[1]), f.s.t0 + .75, .5, 1.6, .5, 1.6)]
    for i, x in enumerate((1.5, 5.0, 9.0)): drip(f, (x, -EH - .05, Q - ET + .05), 20 + i)
    bird(f, (9.6, -3.86, Q + 1.16), .17, zf=.4); f.focus = 7.2; f.dofk = .6


@act("33")
def s33(f):
    """TOOOT."""
    q = f.q; c = f.thing("s"); tt = f.w(19, 2) - f.s.t0 - .05; k = max(0, q - tt); on = k > 0; bowfoam(f, size=(.9, 2.6)); p = sp("33", 690, 3.9); e = math.exp(-9 * k); s = math.sin(40 * k) * math.exp(-5 * k); sl = ss(k, .15, .45)
    boss(f, p, zf=.5, size=.29, ht=lerp(-7, 2, min(1, k * 12)) + 3 * s, hy=-.10 * e * on, hx=-.05, mouth="flat" if not on else "o", open=.30 + .25 * sl, eyes="drop" if not on else "wide", lid=.35, look=lerp(-.3, .95, sl) if on else -.5, looky=1.0 if not on else lerp(.1, .15, sl), browA=.3 if not on else 0, browL=.14 * on, browR=.14 * on, hat=1 + .5 * e * on, hl=(-1.0, 1.9), sl="fist", rl=-170, pl=None, hr=(1.0, 2.3), front="l", sweat=ss(k, .3, .5), sq=-.07 * e * on)
    A = f.at("boss", p, (-1.0, 1.9), hr=.29); f.draw(lambda a: C9.tape(a, 2.2), 0.0, A, size=.29, zf=.9, tilt=2 * s, noshadow=True)
    F_ = MO.world(c, (0, 12, 11)); u = [(F_ + np.array([2.2 * math.sin(4 * i), 0, 1.5 + 7 * ((k * 1.1 + i / 9) % 1)]), 1.6 + 4.5 * ((k * 1.1 + i / 9) % 1), .8 * on * (1 - (k * 1.1 + i / 9) % 1), i, 60 * i) for i in range(9)]; FX.puff(f, u, (1, 1, 1), (.80, .86, .92)) if on else None
    x, y, _ = px(f, MO.world(c, (0, 20, 22)))
    if on:
        for i in range(3): z = (k * 1.5 - .22 * i); R_ = 90 + 420 * z; f.front.append(ink_lines(f, [([(x + R_ * math.cos(a), y + R_ * math.sin(a)) for a in np.linspace(-.6 + b, .6 + b, 16)], 15 * (1 - z), "#ffffff", max(0, .9 * (1 - z))) for b in (0, math.pi)])) if 0 < z < 1 else None
    f.shake = .35 * e * on + .05 * on; f.focus = 4.0; f.dofk = .45


@act("34")
def s34(f):
    """The gate comes down in front of him, the lamp goes red."""
    q = f.q; b = math.sin(2 * math.pi * 3.4 * q) > -.1
    for i, z in enumerate((3.08, 2.74)):
        P = np.array([14.2 - .2, -4.3, Q + z]); on = (i == 0) == b; f.draw(lambda a: (a.fill(oval(0, 0, .46, .46), "#ff2414"), a.fill(oval(-.1, -.12, .16, .14), "#ffd0c0", .9)) if on else None, 0.0, P, size=.27, zf=.5, noshadow=True) if on else None; glint(f, P, .9, .85 * on, 0, (1, .25, .15))
    pos = np.array([14.75, -6.9, Q]); hero(f, pos + [.5, .1, 0], zf=.4, mouth="smirk", lid=.46, look=-.8, hl=(-1.0, .9), hr=(.7, 2.2), over=gum(.28 + .3 * q, left=True)); f.focus = 9; f.dofk = .3; f.shake = .25 * math.exp(-12 * max(0, q / f.d - .70)) * (q / f.d > .70)
    bp = np.array([6.9, -1.95, Q]); boss(f, bp, zf=.2, size=.30, flip=False, ht=6, hx=.0, mouth="o", open=.4, eyes="wide", look=.9, browA=0, hat=1, hl=(-1.1, 1.9), hr=(1.1, 1.9), sweat=.8) if False else None


@act("35")
def s35(f):
    """Back into the car: as if that helped."""
    q = f.q; s = math.sin(2 * math.pi * 6 * q); u = back(q, .02, .16, 2.0); atwindow(f, PC, bossin(f.t, mouth="wobble" if q < .42 else "yell", open=.8, eyes="wide", look=.0, looky=lerp(.9, .1, ss(q, .25, .4)), browA=0, browL=.1, browR=.1, hat=1.0, ht=3 * s, hy=.3 * (1 - u), hl=(-1.15, .75 + .1 * s), hr=(1.15, .75 - .1 * s), sl="open", sr="open", rl=-95, rr=-85, front="lr", sweat=1.0)); f.shake = .25; f.focus = 2.9; f.dofk = .5; P = MO.world(PC, (-1.02, 0, .9))
    if q < .3: x, y, _ = px(f, P); f.front.append(rays(f, x, y + 30, 250, 340, 12, "#ffffff", .9 * math.exp(-9 * q), 9, 4))


@act("36")
def s36(f):
    """And he pulls."""
    q = f.q; u = ss(q, .12, .52) ** 1.3; ang = lerp(-34, 24, u); r, up = face_cam(f); pos = np.array([LEV[0], LEV[1], Q]) + r * 1.02 + np.array([-.06, .10, 0]); G = lever(f, ang); h = f.local("hero", pos, G); hero(f, pos, lean=-5 + 9 * u, hx=-.1 + .15 * u, ht=-5 + 6 * u, mouth="smirk", lid=.44 + .5 * blink(q, .08), look=-.9 if q > .1 else .1, hl=h, sl="fist", hr=(.66, 2.15), front="l", over=gum(.16 + .12 * q), zf=.4); f.focus = 3.7; f.dofk = .6; f.shake = .25 * math.exp(-14 * max(0, q - .52)) * (q > .52)


ACT = A8.ACT
