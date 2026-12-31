"""What everybody does in the ship film, pictures 14 to 34 (the storm, the bridge, the pool, the toilet, the roof)."""
import act7 as A7
from act7 import *
from act7 import _im


def shipat(id, k): return lambda t: [c for c in MO.things(id, t) if c["k"] == k][0]


def bolt(f, t0, a=.45, c=(.80, .90, 1.0)):
    """Lightning: the whole sky flashes twice."""
    q = f.t - t0
    if 0 <= q < .5: k = a * (math.exp(-14 * q) + .7 * math.exp(-60 * (q - .13) ** 2 * 10) * (q > .08)); f.back.append(lambda D, z: X.screen(D, np.broadcast_to(np.array(c, f32) * np.clip((z > 40), .35, 1)[..., None] * k, D.shape).astype(f32)))


def flyrolls(f, k, t0, n=14, seed=1, up=(5, 11), size=.55, life=1.6, y=(-16, -4)):
    """Rolls thrown off the heap on the ship."""
    r = np.random.default_rng(seed); c = shipat(f.s.id, k)(t0); P = [MO.world(c, (r.uniform(-3, 3), r.uniform(*y), 7.4)) for _ in range(n)]; V = [np.array([r.normal(0, 4), r.uniform(-7, 1), r.uniform(*up)]) for _ in range(n)]; rolls(f, P, V, t0, seed, size, life=life)


# ------------------------------------------------------------------ the storm
@act("14")
def s14(f):
    q = f.q; f.shake = .18; bolt(f, f.s.t0 + .10, .38); spindrift(f, -60, 120, -70, 70, 1100, al=.26, size=(.15, .8), zmin=3.5); bow_spray(f, shipat("14", "n"), 700, seed=3, al=.42); flyrolls(f, "n", f.s.t0 - .2, 9, 4)


@act("15")
def s15(f):
    """The coffee slides away on its own."""
    q = f.q; k = ss(q, .10, .62) ** 1.4; b = ss(q, .74, 1.25); x = lerp(-.42, .86, k) - .55 * b; P = np.array([.15 + x * .92, 1.28 - .10 * k, .81]); s = math.sin(2 * math.pi * 1.6 * q); f.shake = .10 + .5 * math.exp(-14 * max(0, q - .62)) * (q > .62); rl_ = 14 * math.sin(2 * math.pi * .62 * q)
    pos = np.array([.62, 2.02, 0]); rch = back(q, .16, .40, 1.2) * (1 - .4 * ss(q, .74, .95)); T_ = P + np.array([-.10, .1, .14]); h = f.local("boss", pos, T_); boss(f, pos, lean=-7 * rch + 2 * s, hx=-.12 * rch, ht=-5 * rch, zf=.2, mouth="o", open=.5 + .4 * rch, eyes="wide", look=lerp(-1, 1, k) * .8, looky=.9, browA=0, browL=.12, browR=.12, hl=(lerp(-1.2, h[0], .82 * rch), lerp(2.0, h[1] - .2, .82 * rch)), sl="open", rl=lerp(-100, 160, rch), hr=(1.45, 1.4 + .2 * s), sr="open", rr=-50, front="l", hat=1 + .10 * rch)
    f.draw(lambda a: C5.cup(a, 1.0), 0.0, P, size=.155, zf=.6, tilt=-16 * k * (1 - b) + 9 * b, noshadow=False)
    if q > .62: spray(P + [.10, -.02, .18], (1.2, -.3, 1.3), f.s.t0 + .62, 34, 3, sz=(.010, .028), cols=(A4.COF, A4.COFD, A4.COFL), sp=.5)(f)
    f.focus = 2.6; f.dofk = .6


def wiped(f, path, u, w, a=.62):
    """Steam on the window glass, wiped away along a path (pixels of 1080)."""
    def fn(D, z):
        h_, w_ = z.shape; m = np.zeros((h_, w_), np.uint8); n = 40; Q = [(np.interp(k, np.linspace(0, 1, len(path)), [p[0] for p in path]), np.interp(k, np.linspace(0, 1, len(path)), [p[1] for p in path])) for k in np.linspace(0, max(.001, u), n)]
        for p, q in zip(Q, Q[1:]): cv2.line(m, (int(p[0] * f.k), int(p[1] * f.k)), (int(q[0] * f.k), int(q[1] * f.k)), 255, max(1, int(w * f.k)), cv2.LINE_AA)
        g = (z > 50).astype(f32); g = cv2.GaussianBlur(g, (0, 0), 1.0 * f.k + .2); k = (g * (1 - cv2.GaussianBlur(m, (0, 0), 5 * f.k + .2).astype(f32) / 255) * a)[..., None]; B_ = cv2.GaussianBlur(D, (0, 0), 16 * f.k); return D * (1 - k) + (B_ * .45 + np.array((.80, .86, .90), f32) * .55) * k
    f.back.append(fn)


@act("16")
def s16(f):
    """He wipes the window with his sleeve: something is out there."""
    q = f.q; w = ss(q, .05, .72); see = q > .78; path = [(560, 620), (900, 660), (590, 770), (930, 800), (640, 900)]; x = np.interp(w, np.linspace(0, 1, 5), [p[0] for p in path]); y = np.interp(w, np.linspace(0, 1, 5), [p[1] for p in path]); wiped(f, path, w, 190); pos = sp("16", 285, 2.05); T_ = dp("16", x, y, 2.15); h = f.local("boss", pos, T_)
    boss(f, pos, lean=3 + 2 * ss(q, .78, .95), hx=.16 * ss(q, .78, .95), ht=3, mouth="scowl" if not see else "o", open=.7, eyes="drop" if not see else "wide", lid=.40, look=.9, looky=-.1, browA=.8 if not see else 0, browL=.15 * see, browR=.15 * see, hr=h if q < .95 else (h[0] - .2 * ss(q, .95, 1.1), h[1] + .3 * ss(q, .95, 1.1)), sr="open", rr=-25, hl=(-1.3, 2.0), front="r", hat=1 + .14 * back(q, .78, .92) * see); f.focus = 2.1; f.dofk = .6; bolt(f, f.s.t0 + .74, .45)


@act("17")
def s17(f):
    q = f.q; f.shake = .10; bolt(f, f.s.t0 + .02, .75); f.wake = dict(xe=dict(foam=1.0, bump=1.5)); bow_spray(f, shipat("17", "xe"), 900, kind="x", y0=12, y1=22, v=(3, 6), up=(1.5, 4), al=.42, mist=.10); spindrift(f, -10, 90, -60, 40, 700, al=.20)


def heroface(a, q, nod=0.0, hb=0.0):
    """He stands at his window, dry and calm."""
    a.fill(rrect(-3, -3, 6, 6, 0), "#ffdf9a"); a.lin(rrect(-3, -3, 6, 6, 0), (0, -2), (0, 2), ["#fff0c4", "#f2b765"], [0, 1]); a.fill(rrect(-3, -2.2, 6, .22, 0), "#b86a30"); a.fill(rrect(1.55, -1.3, .9, .7, .05), "#8a4f28"); a.fill(rrect(1.62, -1.23, .76, .56, .03), "#bfe0ea")
    with a.at(0, .28 + hb, 0, .98, .98): rig.painter("hero", rig.pose("hero", hy=.16 * nod, ht=6 * nod, mouth="smirk", lid=.46, look=.45, hl=(-.75, 2.2), hr=(1.02, .15), sr="open", rr=-80, t=q))(a)


@act("17b")
def s17b(f):
    """He nods as he slides past."""
    q = f.q; f.shake = .08; c = f.thing("xe"); u = math.sin(math.pi * tick(q, .45, .80)) + .6 * math.sin(math.pi * tick(q, .86, 1.12)); y0 = 8.4; hw = float(half("x", y0, 11.8)); C_ = MO.world(c, (-(hw + .10), y0, 11.78)); R_ = MO.rot(c); r = R_ @ np.array([0, -1.0, 0]); up = R_ @ np.array([.10, 0, 1.0]); up /= np.linalg.norm(up); im = pic(3.9, 1.50, lambda a: (a.c.scale(.56, .56), heroface(a, q, u)), 190); panel(f, im, C_, r, up, 3.9, 1.50, "front", slack=.8)
    A_, B_ = C_ - r * 1.95, C_ + r * 1.95; e = up * .75; f.front.append(ink_lines(f, [([px(f, P)[:2] for P in (A_ + e, B_ + e, B_ - e, A_ - e, A_ + e)], 13, "#e8edf0", 1.0)])); bow_spray(f, shipat("17b", "xe"), 500, kind="x", y0=14, y1=22, v=(3, 5), up=(1, 3), al=.35, mist=.06)


@act("18")
def s18(f):
    """He is thrilled."""
    q = f.q; g = ss(q, .22, .75); j = math.sin(2 * math.pi * 2.6 * q); hop = abs(math.sin(2 * math.pi * 1.3 * (q - .95))) * ss(q, .95, 1.1); pos = sp("18", 500, 1.72); boss(f, pos, zf=.4, contact=False, lift=.05 * hop, hy=-.03 * g, ht=lerp(4, -4, g) + 3 * j * (q > .95), lean=2 * j * (q > .95), mouth="smirk" if q < .30 else "grin", eyes="wide" if q < .24 else ("drop" if q < .95 else "happy"), lid=.22, look=.5 if q < .95 else 0, browA=.25 * (q < .95), browL=.10 * g, browR=.10 * g, mo=g * 1.1, hl=(lerp(-1.3, -.42, ss(q, .9, 1.1)), lerp(2.4, 1.75, ss(q, .9, 1.1)) + .06 * j), hr=(lerp(1.3, .42, ss(q, .9, 1.1)), lerp(2.4, 1.75, ss(q, .9, 1.1)) - .06 * j), sl="fist", sr="fist", rl=-30, rr=210, front="lr", hat=1 + .16 * hop)
    x, y, _ = px(f, pos + [0, -.15, 1.45]); glint(f, dp("18", x + 92, y + 268, 1.40), .10, math.sin(math.pi * tick(q, .72, 1.05)), 60 * q); f.focus = 1.75; f.dofk = .7; bolt(f, f.s.t0 + 1.25, .35)


@act("19")
def s19(f):
    """See? He's going the ..."""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 2.6 * q); boss(f, sp("19", 400, 2.35), lean=3 * j, ht=-3 * j - 3 * v, mouth="yell", open=.2 + .8 * v, eyes="happy" if q > .85 else "drop", lid=.12, look=.2, browA=.3, hl=(-1.52, .72 + .16 * j), sl="point", rl=-150, hr=(1.45, 1.5 - .2 * j), sr="open", rr=-30, hat=1 + .12 * v, front="lr", sq=.03 * v)
    s = math.sin(2 * math.pi * 3.0 * q); man(f, "cap", sp("19", 850, 3.3), size=.33, eyes="happy", m="grin", tilt=4 * s, hands={-1: (-.35, 2.6 + .05 * s), 1: (.95, 2.5)}, front=(-1,)); f.focus = 2.4; f.shake = .12 * v; f.dofk = .8


@act("19b")
def s19b(f):
    """... WRONG WAY!  The whole crew laughs."""
    v = loud(f.t); q = f.q; s = [math.sin(2 * math.pi * (2.7 + .25 * i) * q + 1.3 * i) for i in range(5)]
    man(f, "cap", sp("19b", 610, 4.0), size=.33, eyes="happy", m="grin", op=1, tilt=5 * s[0], hands={-1: (-.45, 2.6 + .06 * s[0]), 1: (.45, 2.7 + .06 * s[0])}, front=(-1, 1), hy=.05 * s[0]); man(f, "m1", sp("19b", 905, 3.5), size=.33, eyes="happy", m="grin", tilt=-7 * s[1], hands={-1: (-1.35, .5 + .2 * s[1]), 1: (.5, 2.5)}, front=(1,)); man(f, "m2", sp("19b", 830, 5.2), size=.32, eyes="happy", m="grin", op=1, tilt=7 * s[2], hands={-1: (-1.2, .2 + .2 * s[2]), 1: (1.2, .2 - .2 * s[2])})
    boss(f, sp("19b", 260, 2.7), lean=-3 + 3 * s[3], ht=4 * s[3], mouth="yell", open=.25 + .75 * v, eyes="happy", lid=.1, browA=0, hl=(-.55, 2.35 + .05 * s[3]), sl="open", rl=60, hr=(1.62, .55 + .12 * s[3]), sr="point", rr=-24, hat=1 + .14 * v, front="lr"); f.focus = 3.0; f.shake = .22 * v; f.dofk = .7


@act("20")
def s20(f):
    """Not lost: his deck is empty."""
    q = f.q; no = math.sin(2 * math.pi * 1.7 * q) * ss(q, .15, .3) * (1 - ss(q, .95, 1.15)); hero(f, f.on("xe", (.2, 3.95, DECK + 3.50)), size=.95, zf=1.5, contact=False, noshadow=True, ht=2, hx=.10 * no, look=.8 * no, mouth="smirk", lid=.44, hl=(-1.10, 2.0), hr=(1.10, 2.0), sl="fist", sr="fist", over=gum(.12 + .30 * ss(q, .7, 1.25)))
    x = 3.4 * math.sin(2 * math.pi * .55 * q + .4); f.draw(lambda a: C8.tp(a, .35), 0.0, f.on("xe", (x, -13.0, DECK + .36)), size=.52, zf=1.0, tilt=-x * 95 + 90, noshadow=True); spindrift(f, -10, 90, -60, 60, 700, al=.18); f.shake = .06


@act("21")
def s21(f):
    """Home, and behind him a rig wrapped in paper."""
    q = f.q; r = np.random.default_rng(5); n = 15
    for i in range(n): j = math.sin(2 * math.pi * (1.8 + .5 * r.random()) * q + 6 * r.random()); man(f, "r%d" % (i % 6), f.on("rw", (-15.4 + 30.8 * i / (n - 1), 16.2, 17.05)), size=.85, zf=2.5, noshadow=True, eyes="happy", m="grin", hands={-1: (-1.35, -.3 + .35 * j), 1: (1.35, -.3 - .35 * j)}, tilt=4 * j, lift=.4 * abs(j))
    for i in range(9): z = (q * .55 + i / 9) % 1.0; P0 = f.on("rw", (-15 + 30 * r.random(), 16.6, 18.0)); v = np.array([r.uniform(-6, 6), r.uniform(4, 9), r.uniform(9, 14)]); f.draw(lambda a: C8.tp(a, .5), 0.0, P0 + v * z * 1.8 + np.array([0, 0, -9 * z * z * 1.8]), size=.62, zf=1, tilt=400 * z + 50 * i, noshadow=True)
    hero(f, f.on("xe", (0, 13.2, 13.2)), size=.70, zf=2.5, contact=False, noshadow=True, mouth="smirk", lid=.42, hl=(-.62, 1.95), hr=(1.35, .15 + .15 * math.sin(2 * math.pi * 1.5 * q)), sr="open", rr=-80, over=gum(.22))
    for k in range(3): f.draw(lambda a: C5.gull_fly(a, f.t + .2 * k, hair=False), 0.0, np.array([-8 + 7 * k + 3 * q, 14 - 4 * k, 15.5 + 1.6 * k + .4 * math.sin(3 * q + k)]), size=.45, zf=2, noshadow=True)
    bow_spray(f, shipat("21", "xe"), 350, kind="x", y0=16, y1=22.5, v=(2, 4), up=(1, 2.5), al=.35, mist=.05)


# ------------------------------------------------------------------ climbs, flops, crawls: his glides
@act("22")
def s22(f): f.shake = .10; bow_spray(f, shipat("22", "n"), 900, seed=4, al=.45); spindrift(f, -10, 60, -40, 30, 800, al=.22); flyrolls(f, "n", f.s.t0 + .35, 10, 2, (3, 8))


@act("22b")
def s22b(f): f.shake = .12; bow_spray(f, shipat("22b", "n"), 1100, seed=6, al=.45, up=(3, 8)); spindrift(f, -10, 60, -40, 40, 800, al=.22); flyrolls(f, "n", f.s.t0 + .30, 12, 3, (5, 10)); bolt(f, f.s.t0 + .2, .4)


def hit(id): s = plan.S[id]; return s.t0 + dict([("23", .32), ("33", .33)])[id] * (s.t1 - s.t0)


@act("23")
def s23(f):
    """The belly flop."""
    t0 = hit("23"); z = f.t - t0; f.shake = .10 + 1.5 * math.exp(-7 * max(0, z)) * (z > 0); slam_spray(f, shipat("23", "n")(t0 + .05), t0, y0=7, y1=23.6, bow=1.7, n=13000, v=(14, 34), up=(12, 34), size=(.04, .20), al=.7, mist=.9); flyrolls(f, "n", t0 - .02, 16, 5, (6, 12)); spindrift(f, -10, 60, -40, 40, 600, al=.18)


@act("23b")
def s23b(f):
    """Like this man."""
    q = f.q; h = .20; z = q - h; k = q / h; P = np.array([-.25, 0, max(.02, 1.75 * (1 - k * k) + .10)]); f.shake = .7 * math.exp(-8 * max(0, z)) * (z > 0); f.draw(lambda a: C8.flat_man(a, f.t, flop=1.0 if z > 0 else 0.0), .35, P - np.array([0, 0, .10 * ss(z, .12, .4)]), size=.34, zf=.3, tilt=-4 if z < 0 else 1.5 * math.sin(20 * z) * math.exp(-5 * z), noshadow=True)
    if z > 0:
        for x, s in ((-1.1, 1), (0, 2), (1.1, 3)): splash(f, (x, .35, .05), f.s.t0 + h, 4.8, 120, seed=s, sp=1.5, ring=1.7, mist=.35)
        x, y, _ = px(f, P); f.front.append(rays(f, x, y, 330, 560, 18, "#ffffff", .9 * math.exp(-8 * z), 12, 4))
    f.focus = 7.2; f.dofk = .5


@act("24")
def s24(f):
    """So it has to crawl: even the bird is faster."""
    q = f.q; bow_spray(f, shipat("24", "n"), 500, seed=8, al=.40, up=(2, 5)); spindrift(f, -20, 60, -30, 40, 700, al=.20); pass
    f.draw(lambda b: C5.gull_fly(b, f.t, hair=False), 0.0, np.array([-9.5, -12 + 22 * q, 11.0 + .5 * math.sin(7 * q)]), size=1.15, zf=3, noshadow=True); f.shake = .06


def part(f, k, a=1.0, n=30, wide=.55, y1=-10):
    """The water opens to both sides of his nose: two clean white folds that run back along the hull."""
    c = f.thing(k); T = MO.clock(f.s.id, f.t - f.s.t0); r = np.random.default_rng(3); it = []
    for s in (-1, 1):
        for i in range(n): u = i / (n - 1); y = 22.6 - (22.6 - y1) * u; hw = float(half("x", y, .4)); P = MO.world(dict(c, z=0.0, p=0, r=0), (s * (hw + .35 + wide * (22.6 - y) * .22 + .15 * math.sin(11 * f.t + i)), y, 0)); it.append((P[0], P[1], a * (1 - .7 * u)))
    h = OC.height(f.seaname, np.array([p[0] for p in it]), np.array([p[1] for p in it]), T); g = np.random.default_rng(3); C_ = np.array(SPRAYC[f.seaname]) * 1.2
    spray3(f, np.array([(p[0], p[1], q + .25) for p, q in zip(it, h)]), np.zeros((len(it), 3)), f.t - .2, 1.0, g.uniform(.5, 1.1, len(it)), np.array([.62 * p[2] for p in it]), wind=(0, 0, 0), g=0.0, grow=0.0)


@act("25")
def s25(f): f.shake = .03; f.wake = dict(x=dict(bump=1.4, foam=.9)); part(f, "x", .8); bow_spray(f, shipat("25", "x"), 600, kind="x", y0=14, y1=22.5, v=(3, 6), up=(1, 3), al=.40, mist=.06); spindrift(f, -10, 60, -40, 30, 600, al=.18)


@act("25b")
def s25b(f): f.shake = .03; f.wake = dict(x=dict(bump=1.4, foam=.9)); part(f, "x", 1.0); bow_spray(f, shipat("25b", "x"), 900, kind="x", y0=14, y1=22.5, v=(4, 8), up=(1.2, 3.5), al=.42, mist=.08); spindrift(f, -10, 60, -40, 40, 600, al=.18)


@act("26")
def s26(f): f.focus = 1.2; f.mb = .2


@act("27")
def s27(f): f.shake = .03; f.wake = dict(x=dict(bump=1.6, foam=1.0)); part(f, "x", .7, wide=.28, y1=4); bow_spray(f, shipat("27", "x"), 900, kind="x", y0=14, y1=22.5, v=(5, 9), up=(1.2, 3.5), al=.42, mist=.08)


# ------------------------------------------------------------------ the rig is happy
@act("28")
def s28(f):
    """The first man may go."""
    q = f.q; u = tick(q, 0, 1.28); P = np.array(lerp(np.array([-2.35, .2, 0]), np.array([-3.30, 3.6, 0]), u)); j = lambda i: math.sin(2 * math.pi * 1.9 * q + 1.7 * i); man(f, "r0", P, size=.37, walk=2.3 * q, face=-1, turn=-.4, look=-.5, m="grin", eyes="drop", lid=.40, hands={1: (.78, 2.35), -1: (-1.05, 2.35 + .15 * j(0))}, props={1: lambda a: (a.c.translate(.18, -.10), a.c.rotate(80), a.c.scale(.62, .62), C8.tp(a, .4))}, front=(1,), brow=.05, tilt=2 * j(0))
    for i, (x, y, k) in enumerate(((-.9, .1, 2), (-.45, -1.1, 5), (.05, -2.3, 1), (-.1, 1.6, 4), (.9, .9, 3), (.75, -.9, 0))): man(f, "r%d" % k, (x, y, 0), size=.35, eyes="happy", m="grin", op=1, tilt=4 * j(i), lift=.10 * abs(j(i)), hands={-1: (-1.35, -.1 + .3 * j(i)), 1: (1.35, -.1 - .3 * j(i))}, turn=-.3)
    confetti(f, (-1.0, 1.5, 3.2), f.s.t0 - .35, 60, 4.0, 4, 1.4, .07, cols=("#ffffff", "#fdfcf6", "#eef2f8")); f.focus = 7.5; f.dofk = .5


@act("28b")
def s28b(f):
    """The door shuts.  Taken."""
    q = f.q; sl = .62; z = q - sl; j = lambda i: math.sin(2 * math.pi * 1.9 * q + 1.7 * i); f.usez = "28s" if z >= 0 else None; f.shake = .6 * math.exp(-9 * max(0, z)) * (z > 0)
    if z < 0: man(f, "r0", np.array([-3.58, 5.55, .04]), size=.315, m="grin", eyes="happy" if q > .3 else "drop", hands={1: (.70, 1.7), -1: (-.75, 2.3)}, props={1: lambda a: (a.c.translate(0, -.55), a.c.scale(.55, .55), C8.tp(a, .4))}, front=(1,), tilt=2 * j(0), foot=5.0, contact=False)
    if z >= 0: x, y, _ = px(f, (-3.55, 5.1, 1.3)); f.front.append(rays(f, x, y, 330, 520, 16, "#ffffff", .9 * math.exp(-8 * z), 11, 3)); FX.puff(f, [((-3.55 + .45 * math.cos(a), 5.0, .10 + .02 * i), .18 + .5 * z, .55 * math.exp(-4 * z), i, 50 * i) for i, a in enumerate(np.linspace(0, 3.14, 8))], (.98, .98, .98), (.7, .72, .76))
    if z > .12:
        for i in range(3): k = (z - .12) * 1.2 - .16 * i; (f.draw(lambda a, i=i: C6_note(a, i), 0.0, np.array([-3.35 + .22 * i + .08 * math.sin(7 * k), 5.0, 2.05 + .9 * k]), size=.12, zf=.6, noshadow=True) if k > 0 else None)
    for i, (x, d, k) in enumerate(((95, 3.7, 5), (1000, 3.5, 2))): man(f, "r%d" % k, sp("28b", x, d), size=.33, eyes="happy", m="grin", op=1, tilt=4 * j(i), lift=.08 * abs(j(i)), hands={-1: (-1.25, .0 + .3 * j(i)), 1: (1.25, .0 - .3 * j(i))}, turn=.3 if x < 540 else -.3)
    f.focus = 5.4; f.dofk = .5


def C6_note(a, i):
    c = ("#fff27a", "#ffffff", "#fff27a")[i % 3]; a.line([(.30, 0), (.30, -1.5), (.85, -1.15)], .17, INK, taper=None); a.shape(oval(0, .05, .36, .27, -20), c, .10); a.line([(.30, .0), (.30, -1.5)], .10, c, taper=None)


# ------------------------------------------------------------------ the boss and the smallest door
@act("29")
def s29(f):
    """With the newspaper, to the smallest door on board."""
    q = f.q; u = tick(q, 0, 1.59); P = np.array(lerp(np.array([-.98, -2.75, 0]), np.array([-.12, -.42, 0]), u ** 1.1)); s = math.sin(2 * math.pi * 2.2 * q); boss(f, P, walk=2.2 * q, face=1, lean=2.5 * s, ht=-2 * s, mouth="smirk" if q < .8 else "grin", eyes="drop" if q < .95 else "happy", lid=.35, look=.5, browA=.1, hl=(-.72, 2.45), sl="fist", rl=70, pl=held(lambda a: (a.c.scale(.55, .55), C8.paper(a, 1.6, 2.6) if False else foldpaper(a)), .1, 14), hr=(1.42, 1.9 + .25 * s), sr="fist", front="l", hat=1 + .04 * abs(s)); f.focus = 4.8; f.dofk = .5


def foldpaper(a):
    """The newspaper, folded, under his arm."""
    a.shape(rrect(-.95, -1.35, 1.9, 2.7, .05), "#f3efe2", .085, shade="#b9b09a", sa=.5); a.text("HAVNEPOSTEN", 0, -.90, .34, "#1c1c22"); a.text("THE HARBOUR POST", 0, -.66, .18, "#b01a12"); a.shape(rrect(-.75, -.50, 1.5, .85, .02), "#a9cfe0", .05); a.shape(poly([(-.5, .02), (.1, .02), (.22, -.22), (.42, .12), (.30, .22), (-.48, .22)]), "#d8402c", .045); [a.line([(-.75, .60 + .2 * i), (.75, .60 + .2 * i)], .045, "#8f897c", taper=None) for i in range(4)]


SITP = np.array([0, .52, 0.0])
sit = C.bent({-1: ((-.82, 3.45), (-.70, 4.48)), 1: ((.82, 3.45), (.70, 4.48))})


def reading(y=2.45, w=3.4, h=2.35, drop=0.0, tilt=0.0):
    """He holds the open newspaper in front of himself."""
    def o(a, p):
        with a.at(0, y + drop, tilt): C8.paper(a, w, h); [rig.fist(a, s * (w / 2 - .02), .25, 180 if s > 0 else 0, s, 1.0) for s in (-1, 1)]
    return o


@act("30")
def s30(f):
    """He sits down."""
    q = f.q; d = back(q, .26, .46, 1.2); z = q - .42; s = math.sin(2 * math.pi * 1.1 * q); boss(f, SITP + np.array([0, -.10 * (1 - d), 0]), zf=.35, lift=.26 * (1 - d), sq=.10 * math.exp(-8 * max(0, z)) * (z > 0), noshadow=True, legfn=sit, ht=2 * s, mouth="grin", eyes="happy" if q > .5 else "drop", lid=.25, browA=0, looky=.4, hl=(-1.55, 2.45), hr=(1.55, 2.45), sl="fist", sr="fist", front="lr", hat=1 + .20 * math.exp(-6 * max(0, z)) * (z > 0) + .10 * (1 - d), over=reading(2.72 - .25 * (1 - d), drop=.10 * math.exp(-8 * max(0, z)) * (z > 0), tilt=1.2 * s)); f.shake = .25 * math.exp(-9 * max(0, z)) * (z > 0); f.focus = 3.0; f.dofk = .5


def rigpic():
    """The wrapped rig, cut out of the picture where he sails home."""
    if "rig" not in _im:
        import look, glob; d = [p for p in ("layers/21_rw", "layers_s/21_rw") if os.path.exists(T7 + p + "/00.exr")][0]; e = look.load(T7 + d + "/00.exr"); a = np.clip(e["a"], 0, 1); ys, xs = np.where(a > .3); sl = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)); C_ = np.clip(e["rgb"][sl], 0, 4); a = a[sl]; C_ = C_ / np.maximum(a, 1e-3)[..., None]; v = np.clip(C_ * .62, 0, 1) ** .52 * np.array((.86, .95, 1.0)); I = np.concatenate([v * a[..., None], a[..., None]], -1); _im["rig"] = skia.Image.fromarray(np.ascontiguousarray((np.clip(I, 0, 1) * 255).astype(np.uint8)), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
    return _im["rig"]


def rig_outside(f, cx, cy, h, a=1.0):
    """The rig behind the glass of the round window; cx, cy = its foot in pixels of 1080, h = height."""
    im = rigpic(); k = f.k; w = h * im.width() / im.height()

    def fn(D, z):
        l = X.Lay(f.cam); l.c.drawImageRect(im, skia.Rect.MakeXYWH((cx - w / 2) * k, (cy - h) * k, w * k, h * k), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True, Alphaf=a)); rgb, al = l.arr(); m = (z > 50).astype(f32); return X.alpha_over(D, rgb * m[..., None], al * m)
    f.back.append(fn)


@act("31")
def s31(f):
    """What is that out there?"""
    q = f.q; see = ss(q, .34, .50); rig_outside(f, 765, 1010 + 8 * math.sin(3 * q), 215, .95); pos = sp("31", 225, 1.40); boss(f, pos, size=.25, lift=.34, zf=.2, noshadow=True, contact=False, legfn=sit, front="lr", over=reading(lerp(2.75, 3.20, ss(q, .10, .40)), 3.35, 2.2, tilt=2 + 1.5 * see), lean=4, ht=6 * see, hx=.10 * see, mouth="grin" if q < .42 else "o", open=.35, eyes="happy" if q < .20 else ("drop" if q < .42 else "wide"), lid=.25, look=1.0 * ss(q, .10, .26), browA=0, browL=.14 * see, browR=.14 * see, hl=(-1.60, lerp(2.95, 3.40, ss(q, .10, .40))), hr=(1.60, lerp(3.05, 3.50, ss(q, .10, .40))), sl="fist", sr="fist", hat=1 + .12 * back(q, .42, .56) * (q > .42)); f.focus = 1.6; f.dofk = .35


@act("31b")
def s31b(f):
    """The roll in his hand.  The paper out there.  Oh."""
    q = f.q; dk = ss(q, .05, .6); up = ss(q, .30, .42); tr = .02 * math.sin(75 * q) * ss(q, .3, .6); boss(f, SITP, zf=.35, noshadow=True, legfn=sit, hx=tr, ht=lerp(5, 0, up), mouth="smirk" if q < .16 else "o", open=.2 + .6 * ss(q, .36, .6), eyes="drop" if q < .16 else "wide", lid=.3, look=lerp(.55, 0, up), looky=lerp(.9, 0, up), browA=0, browL=.16 * dk, browR=.16 * dk, hl=(-1.0, 2.55), sl="fist", rl=60, hr=(1.02, 1.72 + tr), sr="fist", rr=-90, pr=held(lambda a: (a.c.scale(.80, .80), C8.tp(a, .42)), .62), front="lr", hat=1 + .22 * ss(q, .36, .6), sweat=ss(q, .3, .6), over=None)
    f.draw(lambda a: foldpaper(a), 0.0, SITP + np.array([-.33, -.12, .62]), size=.19, zf=.5, tilt=-74, noshadow=True); f.under.append(lambda L, z: (L * (1 - .55 * dk), z)); f.evb = f.evb - .06 * dk; f.shake = .5 * ss(q, .45, .72); f.focus = 1.9; f.dofk = .7


# ------------------------------------------------------------------ the biggest belly flop
@act("32")
def s32(f): q = f.q; f.shake = .06; bow_spray(f, shipat("32", "n"), 900, seed=6, al=.42); spindrift(f, -20, 60, -40, 40, 1000, al=.26, size=(.12, .7)); bolt(f, f.s.t0 + .10, .32); flyrolls(f, "n", f.s.t0 + .22, 16, 9, (6, 9), .60)


@act("33")
def s33(f):
    """Down it comes, up he goes."""
    t0 = hit("33"); z = f.t - t0; f.shake = .12 + 1.9 * math.exp(-5.5 * max(0, z)) * (z > 0); slam_spray(f, shipat("33", "n")(t0 + .05), t0, y0=6, y1=23.6, bow=1.6, n=18000, v=(16, 42), up=(14, 46), size=(.05, .24), al=.7, mist=1.0); flyrolls(f, "n", t0, 26, 7, (12, 26), .62)
    if z > .03:
        q = z - .03; c = shipat("33", "n")(t0 + .03); B_ = MO.world(c, (-1.0, 9.0, 7.6)); V = np.array([2.0, 2.5, 34.0]); at_ = lambda u: B_ + V * u + np.array([0, 0, -9.0]) * u * u; P = at_(q); boss(f, P, size=1.75, zf=3, noshadow=True, tilt=-18 + 90 * q, mouth="yell", open=1.0, eyes="wide", browA=0, hl=(-1.5, .2), hr=(1.5, .1), sl="open", sr="fist", rl=-140, rr=-60, pr=held(lambda a: (a.c.scale(.9, .9), C8.paper(a, 2.6, 1.8)), .6, 20), hat=1 + 1.2 * min(1, 3 * q), over=lambda a, p: C8.pockets(a, 2.55, .95, "#4a5270", "#1c2236", True, .95, 3.0))
        U = np.linspace(max(0, q - .55), q, 18); ribbon(f, np.array([at_(u) + np.array([.6 * math.sin(16 * u + 3), 0, -1.2]) for u in U]), .75, .9, slack=2.0); x, y, _ = px(f, B_); f.front.append(rays(f, x, y, 90, 330, 16, "#ffffff", .9 * math.exp(-8 * q), 13, 3)); r = np.random.default_rng(3); [f.draw(lambda a, i=i: a.shape(poly([(-1, -.3), (.9, -.4), (1, .3), (-.8, .4)]), ("#8a5a34", "#e9eef2", "#6b4326")[i % 3], .12), 0.0, B_ + np.array([r.normal(0, 7), r.normal(0, 4), r.uniform(9, 24)]) * q + np.array([0, 0, -9]) * q * q, size=.55, zf=1, tilt=700 * q * r.uniform(-1, 1), noshadow=True) for i in range(12)]


@act("34")
def s34(f):
    """Through the shipyard's roof, paper behind him, into picture one."""
    q = f.q; T_ = f.d; go = .26; z = q - go; st = max(0.0, z)
    E = np.array([-3.05, -11.9, .15]); fall = .52; k = min(1.25, st / fall); at_ = lambda k: HOLE * [1, 1, 0] * (1 - k) + E * [1, 1, 0] * k + np.array([0, 0, lerp(HOLE[2], E[2], k ** 1.55)]) + np.array([.55 * math.sin(math.pi * k), 0, 0])
    if z >= 0: f.usez = "34h"
    s01(f, t=f.t - plan.END, strip=False); f.cards = [c for c in f.cards]
    if z >= 0:
        kk = min(1.0, k); set_ = ss(st, fall * .8, fall + .25); U = np.linspace(0, kk, 26); W1 = np.array([at_(u) + np.array([.10 * math.sin(14 * u + 9 * st), 0, .25]) * (1 - u) for u in U]); W2 = hang(HOLE + [0, 0, .3], SNIP, 2.1, 26); s_ = .05 * math.sin(1.7 * f.t); W2[:, 0] += s_ * np.sin(np.linspace(0, math.pi, 26)); ribbon(f, W1 * (1 - set_) + W2 * set_, .34, .55, piece=5, slack=.5)
        if set_ > 0: ribbon(f, hang(SNIP, SNIP + [.34, -.25, -1.55], -.10, 9) * set_ + (1 - set_) * np.linspace(W1[-1], W1[-1] + [0, 0, -.2], 9), .34, .5, seed=2, slack=.5)
        if k < 1.2: boss(f, at_(k), size=lerp(.50, .36, min(1, k)), zf=.6, noshadow=True, tilt=lerp(6, -24, k), mouth="yell", open=1.0, eyes="wide", browA=0, hl=(-1.5, .2), hr=(1.5, -.1), sl="open", sr="fist", rl=-140, rr=-70, pr=held(lambda a: (a.c.scale(.75, .75), C8.tp(a, .4)), .6), hat=1 + .8 * min(1, k), over=lambda a, p: C8.pockets(a, 2.55, .95, "#4a5270", "#1c2236", True, .95, 3.0))
        g = np.random.default_rng(4)
        for i in range(13): v = np.array([g.uniform(-2.2, 2.2), g.uniform(-2, 1), g.uniform(-1, 2)]); w = g.uniform(.10, .26); f.draw(lambda a, i=i: a.shape(poly([(-1, -.6), (.8, -.8), (1, .4), (-.4, .8)]), ("#f2efe6", "#d8d2c4", "#c8ccd0")[i % 3], .10, shade="#6a6a70", sa=.5), 0.0, HOLE + v * st * 1.8 + np.array([0, 0, -.2 - 4.9 * st * st]), size=w, zf=.4, tilt=g.uniform(-700, 700) * st, noshadow=True)
        FX.puff(f, [(HOLE + np.array([.9 * math.cos(b), .5 * math.sin(b), -.2 - .6 * st]), .35 + 1.1 * st, .7 * math.exp(-3 * st), i, 40 * i) for i, b in enumerate(np.linspace(0, 6.28, 10))], (.98, .96, .92), (.70, .66, .62)); x, y, _ = px(f, HOLE); f.front.append(rays(f, x, y, 160, 420, 18, "#ffffff", .95 * math.exp(-7 * st), 13, 3))
    lz = st - fall * 1.08; f.shake = 1.0 * math.exp(-6 * st) * (z > 0) + .8 * math.exp(-8 * max(0, lz)) * (lz > 0)
    if lz > 0: FX.puff(f, [(E * [1, 1, 0] + np.array([1.3 * math.cos(b) * (.4 + lz), .3, .05 + .5 * lz]), .30 + 1.0 * lz, .6 * math.exp(-5 * lz), i, 40 * i) for i, b in enumerate(np.linspace(0, 3.14, 9))], (.98, .96, .92), (.70, .66, .62))
    f.focus = 9.0; f.dofk = .35
