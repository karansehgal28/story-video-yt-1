"""What everybody does in the bridge film, pictures 01 to 19b. The rest is in act8b.py."""
from kit8 import *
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


def cit(f, kind, pos, size=HR, zf=.4, flip=False, tilt=0.0, lift=0.0, foot=None, noshadow=False, contact=True, L=0.0, **k): k.setdefault("t", f.t); return f.draw(lambda a: C9.cit(a, kind, L=L, **k), 5.0 + L if foot is None else foot, pos, size=size, zf=zf, flip=flip, tilt=tilt, lift=lift, noshadow=noshadow, contact=contact and not noshadow)


def steps(t, f_=1.75, h=.30): s = math.sin(2 * math.pi * f_ * t); return ((-.36, 4.72 - h * max(0, s)), (.36, 4.72 - h * max(0, -s)))          # somebody who walks straight at us


def sitter(f, kind, pos, size=HR, **k): return cit(f, kind, np.asarray(pos, float) + [0, 0, .56], size=size, foot=3.45, feet=False, contact=False, **k)


def gum(r, x=.02, y=.50, left=True, sq=1.0):
    def o(a, p): turn(a, p["hx"] + x, p["hy"] + y, 0, lambda b: (b.c.scale(-1 if left else 1, 1), b.c.scale(sq, 1 / sq ** .5), C.bubble(b, max(.02, r))))
    return o


def held(fn, up=0.0, rot=0.0, s=1.0):
    """A thing in a hand, upright whatever the arm does."""
    def g(a, r_, side):
        with a.at(0, -up, rot, s, s): fn(a)
    return g


def tick(q, a, b): return min(1.0, max(0.0, (q - a) / (b - a)))


def sp(id, x, d, u=.5, z=Q):
    """Spot on the floor straight under pixel column x, at distance d from the lens."""
    c, r = ray(id, x, 960, u); P = c.loc + d * r; P[2] = z; return P


def face_cam(f): r = f.cam.r * [1, 1, 0]; return r / np.linalg.norm(r), np.array([0, 0, 1.0])


HIN = np.array(LEV, float) + [0, 0, .70]                             # hinge of the lever
LL = 5.0 * HR


def lever(f, ang):
    """The lever at an angle (degrees to the right of upright); returns the place to hold it."""
    r, up = face_cam(f); a = math.radians(ang); f.draw(C9.lever, 0.0, HIN, size=HR, zf=.35, tilt=ang, noshadow=False); return HIN + (r * math.sin(a) + up * math.cos(a)) * LL * .80


def gull(f, P, s=.45, ph=0.0, flip=False, zf=2): f.draw(lambda a: C5.gull_fly(a, f.t + ph, hair=False), 0.0, np.asarray(P, float), size=s, zf=zf, flip=flip, noshadow=True)


def wetboss(t, hat=False, star_=True, weed_=True):
    """Water that runs off him, a starfish and some weed."""
    def o(a, p):
        C9.drops(a, t, [(-1.15, 2.5), (1.5, 1.7), (.35, 3.62), (-.45, 3.62), (-.95, .25), (.98, .25)], 2)
        if star_:
            with a.at(.42, 2.25, 14): C9.star(a, .36)
        if weed_:
            with a.at(p["hx"] - .42, p["hy"] - .98, 24 + p["ht"]): C9.weed(a, .95, t)
            with a.at(-.80, 1.10, -6): C9.weed(a, 1.15, t + 1)
    return o


def puddle(f, P, w=.9):
    """A wet patch on the stones."""
    P = np.asarray(P, float)
    def fn(L, z):
        W_ = f.cam.loc.astype(f32) + z[..., None] * f.cam.rays().astype(f32); d = np.hypot((W_[..., 0] - P[0]), (W_[..., 1] - P[1])) / w; m = np.clip((1.0 + .18 * np.sin(5 * np.arctan2(W_[..., 1] - P[1], W_[..., 0] - P[0])) - d) / .12, 0, 1) * (np.abs(W_[..., 2] - Q) < .2); return L * (1 - .50 * m[..., None]) + np.array((.10, .14, .17), f32) * m[..., None] * .5, z
    f.under.append(fn)


# ------------------------------------------------------------------ the lever: first and last picture
T01, D37, ROOF = MO.T01, MO.D37, MO.ROOF
SB = .45                                                             # size of the boss when he hangs in the air: he fits his hole
LAND = D37 + .74                                                     # he is back in the water


def carp(T, P):
    """Point on the boss's car (x towards its nose, y to the side nearest to us, z up) while it goes down."""
    return np.array([PARK[0] - P[0], PARK[1] - P[1], MO.DROP(T) + P[2]])


def fly(f, T):
    """He goes through the roof, hangs in the air for a moment, and drops back through his own hole."""
    top = 5.45; q = T - ROOF
    if q < 0 or T > LAND + .1: return
    z0 = MO.DROP(ROOF) + 1.0; up = z0 + (top - z0) * out(q, 0, .26, 3); hang = D37 + .12; dn = 0.0 if T < hang else 11.5 * (T - hang) ** 2; z = up + .06 * math.sin(7 * q) - dn; run = T < hang; s = math.sin(2 * math.pi * 3.4 * T); look = ss(T, ROOF + .42, ROOF + .60); aw = ss(T, ROOF + .80, ROOF + .95)
    P = np.array([PARK[0] + .32, PARK[1], z]); boss(f, P, size=SB, zf=.05, contact=False, lift=0.0, mouth="o" if q > .30 else "yell", open=.55 + .2 * aw, eyes="wide", look=.9 * aw, looky=lerp(-.3, 1.0, look) * (1 - aw) + .35 * aw, browA=0, browL=.15, browR=.15, hl=(-1.62, .55 + .22 * s), hr=(1.62, .55 - .22 * s), sl="open", sr="open", rl=-160, rr=-20, walk=(T * 3.1) % 1 if run else None, hat=0, sq=-.10 * (1 - ss(q, 0, .2)) - .06 * (dn > 0), hair=.0 if run else .8, sweat=aw if run else 0)


def hat01(f, T):
    """His helmet takes its own way: high up, down into the water, and there it floats."""
    q = T - ROOF
    if q < 0: return
    fl = 1.95; u = q / fl; x, y = PARK[0] + .3 + 1.5 * min(1, 2.2 * u) + .3 * min(1, u), PARK[1] - 3.0 * min(1, u); z = (2.7 + 21.0 * u - 23.67 * u * u) if u < 1 else .03 + .05 * math.sin(6 * (q - fl)) - .20 * math.exp(-5 * (q - fl)); f.draw(C9.bosshat, -.35 if u >= 1 else -.9, np.array([x, y, z]), size=.36, zf=.1, tilt=(360 * u + 12) if u < 1 else 12 + 9 * math.sin(4.2 * (q - fl)), noshadow=True)


@act("01")
def s01(f, T=None):
    """The bridge goes down with the boss's new car; the boss hangs in the air above his own hole."""
    T = D37 + f.q if T is None else T; r, up = face_cam(f); pos = np.array([LEV[0], LEV[1], Q]) + r * .98 + np.array([-.06, .10, 0]); G = lever(f, 58 + 3 * math.exp(-5 * T) * math.sin(22 * T)); h = f.local("hero", pos, G); b = .10 + .36 * ss(T, .5, D37 + 1.1)
    hero(f, pos, lean=2, ht=-3, mouth="smirk", lid=.46 + .5 * blink(T, .95, 2.3), look=-.95, looky=.1, hl=h, sl="fist", hr=(.66, 2.15), front="l", over=gum(b) if T > .45 else None, zf=.4)
    if T < ROOF: f.hidden.add("eh")
    else: f.hidden.add("ec")
    hat01(f, T); fly(f, T)
    k = T - ROOF
    if 0 <= k < .5:
        A = carp(ROOF, (-.3, 0, 1.75)); x, y, _ = px(f, A); f.front.append(rays(f, x, y, 60, 210, 16, "#ffffff", .95 * math.exp(-7 * k), 10, 3)); spray(A, (0, 0, 5.5), f.t - k, 46, 4, sz=(.05, .13), cols=("#fff3d6", "#f4dca8", "#c9ced6"), sp=2.2, life=(.5, 1.0))(f)
    sp_ = f.t - T
    if T < D37 + 1.3: splash(f, (6.0, -2.2, .05), sp_ + .42, 5.0, 150, (.04, .15), 2, 1.9, ring=2.6); splash(f, (10.6, -3.6, .05), sp_ + .46, 4.2, 110, (.04, .14), 5, 1.6, ring=2.2); splash(f, (2.0, -3.8, .05), sp_ + .44, 4.6, 110, (.04, .15), 7, 1.8, ring=2.6)
    splash(f, carp(LAND, (-.3, 0, 1.7)), sp_ + LAND, 8.0, 260, (.05, .20), 9, 2.0, ring=0)
    f.rings = [(8.0, 0, sp_ + .40, .75, 3.0, 1.9, 4.0), (8.0, 0, sp_ + .75, .55, 2.8, 1.6, 4.0), (8.3, 1, sp_ + LAND, .8, 3.0, 1.5, 3.0)]; f.wat = dict(foam=1.0); f.shake = .5 * math.exp(-6 * max(0, T - .32)) * (T > .32) + .25 * math.exp(-7 * max(0, T - LAND)) * (T > LAND)
    f.focus = 9.0; f.dofk = .25


@act("37")
def s37(f):
    s01(f, f.q)


@act("02")
def s02(f):
    """Gurgle. The last railing goes, the bird changes to the helmet."""
    T = D37 + T01 + f.q; q = f.q; z = MO.DROP(T); H = np.array([9.3, -2.1, .02 + .04 * math.sin(5 * q)]); j = tick(q, .50, .78); R_ = np.array([10.6, -3.86, z + 1.16]); B0 = R_ if q < .5 else np.array([10.6, -3.86, MO.DROP(D37 + T01 + .5) + 1.16]); B1 = H + [0, 0, .36]
    f.draw(C9.bosshat, -.35, H, size=.34, zf=.1, tilt=10 + 8 * math.sin(4.2 * q) + 9 * pulse(q, .84, .07), noshadow=True)
    P = B0 + (B1 - B0) * j + np.array([0, 0, 2.6 * j * (1 - j)]); bird(f, P, .17, flip=False, tilt=-14 * math.sin(math.pi * j), zf=.3)
    for i, (x, y, t0) in enumerate(((9.6, -3.4, .05), (4.5, -3.3, .25), (8.5, .9, .45), (8.7, 1.0, .85), (8.1, .7, 1.15))): bubbles(f, lambda t, x=x, y=y: (x, y, -.05), 26, .55, 30 + i, .55, (.03, .14), .45, t0=f.s.t0 + t0, t1=f.s.t0 + t0 + .9)
    splash(f, (8.6, .95, .05), f.s.t0 + 1.18, 3.4, 90, (.03, .11), 4, .9, ring=1.5); splash(f, (10.2, -3.7, .05), f.s.t0 + .66, 2.2, 46, (.02, .07), 6, .6, ring=0, mist=.25)
    f.rings = [(7, 0, f.s.t0 - .9, .55, 2.6, 1.5, 3.5), (9.9, -3.7, f.s.t0 + .66, .5, 2.2, .8, 2.0), (8.6, .95, f.s.t0 + 1.18, .8, 2.4, 1.0, 2.0)]; f.focus = 8.0; f.dofk = .35


# ------------------------------------------------------------------ the quarrel
@act("03")
def s03(f):
    """So how do I get to work?"""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 2.6 * q); r = .12 + .34 * ss(q, .2, 1.3); f.shake = .20 * v; bp = sp("03", 745, 4.25); puddle(f, bp, .85)
    boss(f, bp, lean=-8 + 1.5 * j, hx=-.2 - .06 * v, ht=-5 + 3 * v, mouth="yell", open=.2 + .8 * v, lid=.12, look=-.8, looky=.1, browA=1.0, flush=min(1, .65 + .4 * q), steam=.95 * ss(q, .1, .4), vein=1.0, hl=(-1.85, .95 + .15 * j), sl="point", rl=176, hr=(1.45, 1.4 - .3 * v), sr="fist", hat=0, front="l", over=wetboss(f.t))
    hero(f, sp("03", 235, 4.6), lean=-3 - 3 * v, ht=-4 - 2 * v, mouth="smirk", lid=.48, look=.8, hl=(-.70, 2.1), hr=(.66, 2.25), over=gum(r, left=False, sq=1 - .22 * v)); wind_lines(f, 700, 1250, 9, .5 * v, 3, 2600, L=(120, 300)); spit_water(f, bp, v, q); f.focus = 4.4; f.dofk = .8


def spit_water(f, bp, v, q):
    A = f.at("boss", bp, (-.35, .72)); spray(A, (-2.6, -.4, 1.2), f.s.t0 + .12, 26, 5, sz=(.012, .03), cols=("#bfeaff", "#ffffff", "#8fd8f0"), sp=.9, life=(.4, .9))(f); spray(A, (-2.6, -.4, 1.2), f.s.t0 + .75, 26, 6, sz=(.012, .03), cols=("#bfeaff", "#ffffff", "#8fd8f0"), sp=.9, life=(.4, .9))(f)


@act("04")
def s04(f):
    """With a SNORKEL?  He already holds one."""
    v = loud(f.t); q = f.q; u = back(q, .24, .48, 1.8); j = math.sin(2 * math.pi * 2.6 * q); hp = sp("04", 320, 4.0); bp = sp("04", 925, 3.85); puddle(f, bp, .8); dr = ss(q, .80, 1.0)
    hero(f, hp, lean=2 * u, ht=2, mouth="smirk", lid=.46 + .5 * blink(q, .9), look=.8, hl=(-.68, 2.15), hr=(lerp(.95, 1.62, u), lerp(2.4, 1.15, u)), sr="fist", rr=-90, pr=held(lambda a: C9.snorkel(a, .62), -.05, 6 * math.sin(9 * max(0, q - .45)) * math.exp(-4 * max(0, q - .45))) if u > .02 else None, front="r")
    boss(f, bp, lean=-7 + 1.5 * j * v, hx=-.18, ht=-4 + 3 * v, mouth="yell" if dr < .5 else "flat", open=.2 + .8 * v, lid=lerp(.12, .42, dr), look=-.9, looky=.5 * dr, browA=1.0 - .5 * dr, flush=1.0 - .25 * dr, steam=.8 * (1 - dr), vein=1.0 - dr, hl=(lerp(-1.35, -1.05, dr), 1.2 + .8 * dr), sl="open" if dr < .5 else "fist", rl=-150, hr=(1.42, 1.6), hat=0, over=wetboss(f.t)); f.shake = .14 * v; f.focus = 3.95; f.dofk = .8
    if u > .3: x, y, _ = px(f, f.at("hero", hp, (1.75, 1.2))); f.front.append(rays(f, x, y, 120, 210, 12, "#ffffff", .8 * math.exp(-6 * (q - .33)), 8, 3))


# ------------------------------------------------------------------ the ship, the town, the two bridges
def cloud(f, P, r, n=26, seed=1, a=.92, flat=.45, drift=.6):
    """A soft white cloud that hangs round the top of a mast."""
    g = np.random.default_rng(seed); P = np.asarray(P, float); B_ = [(P + np.array([(g.uniform(-1, 1)) * r + drift * f.t, g.normal(0, .25) * r, 0]), g.uniform(.34, .62) * r * flat * 1.5) for i in range(n)]; B_ = [(p + np.array([0, 0, s * .55 - .15 * r * flat]), s * (1.15 - .55 * abs(p[0] - P[0] - drift * f.t) / r)) for p, s in B_]

    def fn(L, z):
        h, w = z.shape; q = 2; H_, W_ = h // q, w // q; X_, d = [], f.cam.project(P)[2]
        if d < 1: return L
        yy, xx = np.mgrid[0:H_, 0:W_].astype(f32); D = np.zeros((H_, W_), f32); T = np.zeros((H_, W_), f32)
        for p, s in B_:
            x, y, e = f.cam.project(p); R_ = s * f.cam.fpx / e / q; x, y = x / q, y / q; k = np.exp(-(((xx - x) / R_) ** 2 + ((yy - y) / (R_ * .8)) ** 2) * 1.4); D = 1 - (1 - D) * (1 - .8 * k); T = np.maximum(T, k * np.clip(.62 - .62 * (yy - y) / (R_ * .9), 0, 1.25))
        N = _noise(H_, W_, f.cam, P, f.t); m = np.clip((D + .30 * (N - .5) - .34) / .42, 0, 1); m = m * m * (3 - 2 * m) * a; m = cv2.resize(m, (w, h)); T = cv2.resize(cv2.GaussianBlur(T, (0, 0), max(1, W_ / 120)), (w, h)); c = np.array((.60, .70, .82), f32) + np.clip(T, 0, 1)[..., None] * (np.array((1.25, 1.22, 1.16), f32) - np.array((.60, .70, .82), f32)); m = m[..., None] * (z > d - 12)[..., None]; return (L * (1 - m) + c * m).astype(f32)
    f.lin.append(fn)


_nz = []


def _noise(h, w, cam, P, t):
    if not _nz: r = np.random.default_rng(5); A = sum(cv2.resize(r.random((k, k)).astype(f32), (512, 512), interpolation=cv2.INTER_CUBIC) * s for k, s in ((9, .42), (19, .28), (41, .18), (90, .12))); _nz.append(A)
    x, y, d = cam.project(P); s = 512 * d / (cam.fpx * 60.0) * 2; yy, xx = np.mgrid[0:h, 0:w].astype(f32); return cv2.remap(_nz[0], (((xx - float(x) / 2) * s + 9 * t) % 511).astype(f32), (((yy - float(y) / 2) * s) % 511).astype(f32), cv2.INTER_LINEAR)


def bowfoam(f, k="s", amp=1.0, n=34, spread=.30, size=(.5, 1.6), L=40):
    """Two white lines that run back from the nose."""
    c = f.thing(k); o = []; r = np.random.default_rng(2)
    for s in (-1, 1):
        for i in range(n): u = i / (n - 1); y = 29.3 - L * u; h = float(TD.half(y, 0.0)) if y > -29 else 3.0; P = MO.world(dict(c, z=0, p=0, r=0), (s * (h + .2 + spread * (29.3 - y) * .5 * u + .2 * math.sin(7 * f.t + i)), y, 0)); o.append((P[0], P[1], .9 * amp * (1 - .8 * u)))
    foam(f, o, size=size, alpha=.75, z=.12)


@act("05")
def s05(f):
    """The tallest ship: even the clouds are too low for her."""
    c = f.thing("s"); q = f.q; [cloud(f, (c["x"] + dx, c["y"] + 6, z), r, 24, 3 + i, .80) for i, (dx, z, r) in enumerate(((-9, 62, 15), (10, 69, 12)))]; bowfoam(f, size=(1.2, 3.6)); B_ = np.array([-2.6, -82, .55 + .06 * math.sin(2.4 * f.t)]); s = math.sin(2 * math.pi * 1.2 * q); u = ss(q, .15, .45)
    f.draw(lambda a: C7.fisher(a, f.t, -.4, {-1: (-1.0, 2.2), 1: (1.05, 2.0)}, None, "o", u, -6 * u), 3.9, B_ + [0, 0, .25], size=.42, zf=1.2, noshadow=True)
    for k in range(3): gull(f, (14 - 9 * k - 5 * q, -120 - 12 * k, 19 + 5 * k + .6 * math.sin(3 * q + k)), 1.0, .2 * k)
    f.dofk = 0


@act("05b")
def s05b(f):
    c = f.thing("s"); [cloud(f, (c["x"] + dx, c["y"] + dy, z), r, 22, 9 + i, .82) for i, (dx, dy, z, r) in enumerate(((-8, 10, 61, 11), (9, 2, 67, 10)))]; bowfoam(f, size=(.6, 2.0), L=30); q = f.q
    for k in range(4): gull(f, (12 - 7 * k + 4 * q, -118 - 5 * k, 9 + 5 * k + .5 * math.sin(3 * q + k)), .75, .23 * k, flip=True)
    f.dofk = 0; f.shake = .03


def ring2d(f, P, rx, ry, t0, c="#ffd23f", w=13):
    """A drawn ring round a place on the map, thrown on with a little bounce."""
    q = f.t - t0
    if q <= 0: return
    k = back(q, 0, .26, 2.4); x, y, _ = px(f, P); n = 60; u = min(1, q / .22); pts = [(x + rx * k * math.cos(a), y + ry * k * math.sin(a)) for a in np.linspace(-2.2, -2.2 + 2 * math.pi * 1.04 * u, n)]; f.front.append(ink_lines(f, [(pts, w + 9, "#1c1420", .9), (pts, w, c, 1.0)]))


@act("06")
def s06(f):
    """From above: two bridges are in its way."""
    bowfoam(f, size=(1.4, 4.0), L=64, n=50); tw = f.w(2, 11) - .06; ring2d(f, (0, EB, 2), 120, 62, tw); ring2d(f, (0, BB, 2), 84, 46, tw + .22); f.dofk = 0
    for k in range(3): gull(f, (26 - 9 * k - 5 * f.q, -96 - 9 * k, 84 + 3 * k), 1.0, .2 * k)


def swimring(c1="#ff4a3c", c2="#ffffff", y=2.55, w=1.35, duck=False):
    """An inflatable ring round somebody's waist."""
    def o(a, p):
        b = oval(0, y, w, .46); a.shape(b, c1, .062, shade="#7a1020", sa=.45, sdx=.10, sdy=.12, sblur=.08, lite="#ffffff", la=.7)
        with a.clip(b): [a.fill(rrect(x - .17, y - .6, .34, 1.2, 0), c2) for x in (-.95, -.05, .85)]
        a.ink(b, .062); a.line([(-w * .78, y - .10), (-w * .2, y - .24), (w * .4, y - .22)], .07, "#ffffff", .8, taper=(.3, .3))
        if duck: a.shape(smooth([(w * .55, y - .2, "c"), (w * .62, y - .75), (w * .95, y - 1.05), (w * 1.28, y - .85), (w * 1.24, y - .42), (w * .98, y - .05, "c")]), c1, .056, shade="#a8660f", sa=.4, lite="#ffffff", la=.6); a.shape(poly([(w * 1.24, y - .80), (w * 1.60, y - .66), (w * 1.22, y - .54)]), "#ff8a1c", .044); a.fill(oval(w * 1.04, y - .78, .06, .08), INK)
    return o


def maskon(a, p):
    """Diving mask and snorkel, worn."""
    with a.at(p["hx"], p["hy"] - .30, p["ht"]): C9.snorkel(a, .92)


@act("07")
def s07(f):
    """The youngest engineer on the job; the old ones are ready for the worst."""
    q = f.q; s = math.sin(2 * math.pi * 1.35 * q); pop = q > 1.35; r = .10 + .46 * ss(q, .1, 1.3); p2 = max(0, q - 1.35); hp = sp("07", 545, 4.75)
    olds(f, (("beard", sp("07", 205, 5.5)), ("bun", sp("07", 900, 5.45)), ("laugher", sp("07", 705, 6.9))), size=.33, each=dict(beard=dict(ht=5 + 4 * s, look=.8, looky=.6, lid=.42, hr=(1.35, 1.25), sr="open", rr=20, hl=(-.95, 2.1), over=lambda a, p: (swimring("#ffd23f", "#ffd23f", 2.62, 1.38, True)(a, p))), bun=dict(ht=-5 - 4 * s, look=-.8, lid=.45, hl=(-1.15, 1.95), hr=(1.1, 2.05), over=swimring("#ff4a3c", "#ffffff", 2.62, 1.30)), laugher=dict(ht=4 * s, hl=(-1.2, 1.2), over=maskon)))
    hero(f, hp, size=.27, ht=2 - 2 * s, mouth="smirk", lid=.44 if not pop else .30, look=-.2 + .9 * ss(q, 1.5, 1.7), hl=(-.70, 2.1), hr=(.70, 2.15), over=gum(r, left=False) if not pop else None)
    if pop: x, y, _ = px(f, hp + [0, 0, 1.22]); f.front.append(rays(f, x, y, 40, 130, 12, "#ff8fc0", .95 * math.exp(-8 * p2), 10, 3))
    f.focus = 4.9; f.dofk = .8


@act("08")
def s08(f):
    """The model ship meets the model of his bridge."""
    q = f.q; c = f.thing("ms"); hit = .40; k = math.exp(-7 * max(0, q - hit)) * (q > hit); S_ = MO.world(c, np.array([0, -30, 6]) * MO.SC["ms"]); bp = np.array([18.10, TAB[1] + 1.15, Q]); h = f.local("boss", bp, S_ + np.array([-.02, 0, .08]))
    boss(f, bp, zf=.15, lean=6 + 5 * ss(q, 0, .5), ht=4, mouth="grin", eyes="drop" if q < .5 else "happy", lid=.25, look=.9, looky=.5, browA=.6, hr=h, sr="open", rr=10, hl=(-1.2, 2.0), hat=1 + .1 * k, front="r")
    hp = np.array([20.62, TAB[1] + 1.25, Q]); hero(f, hp, zf=.15, mouth="flat", lid=.42, look=-.6, looky=lerp(.3, 1.2, ss(q, .6, .9)), browL=.10 * ss(q, .45, .6), browR=.10 * ss(q, .45, .6), ht=-3 - 4 * ss(q, .6, .9), hl=(-.7, 2.2), hr=(.7, 2.2))
    x, y, _ = px(f, (19.28, TAB[1], Q + 1.28)); f.front.append(rays(f, x, y, 50, 150, 14, "#ffffff", .95 * k, 9, 4)); f.shake = .35 * k; f.focus = 3.8; f.dofk = .6; f.blur = .3


# ------------------------------------------------------------------ swimming to work
def swimmer(f, kind, P, up=-1, bag=True, size=HR, deep=1.75, ph=0.0, **k):
    """In the water up to his chest, the briefcase over his head."""
    t = f.t; b = math.sin(2 * math.pi * 1.5 * t + ph); P = np.asarray(P, float) + [0, 0, .035 * b]; H = {up: (up * .92, -1.25 + .10 * b), -up: (-up * (1.45 + .25 * math.sin(2 * math.pi * 1.5 * t + ph + 1)), 1.25 + .22 * math.cos(2 * math.pi * 1.5 * t + ph + 1))}; H.update(k.pop("hands", {})); pr = {up: lambda a: (a.c.rotate(180 + 6 * b), C9.briefcase(a, *((("#7a4524", "#3a1c0a"), ("#2b2a33", "#0c0b10"), ("#8a2a2a", "#3a0a0a"))[int(ph) % 3]), s=.95))} if bag else {}; pr.update(k.pop("props", {}))

    def paint(a):
        with a.clip(rrect(-6, -6, 12, 6 + deep, 0)): C9.cit(a, kind, t, hands=H, props=pr, feet=False, **k)
        for i, (w, al) in enumerate(((1.25, .95), (1.75, .55), (2.3, .30))): w = w + .12 * math.sin(5 * t + ph + i); a.line([(w * math.cos(u), deep + .10 + .17 * w * math.sin(u)) for u in np.linspace(-.35, math.pi + .35, 26)], .085 - .018 * i, "#ffffff", al, taper=(.3, .3))
    f.draw(paint, deep, P, size=size, zf=2.5, noshadow=True); return P


@act("09")
def s09(f):
    """The whole town has to SWIM to work."""
    q = f.q
    for i, (k, x, d, m) in enumerate((("s1", 330, 5.2, "flat"), ("s0", 720, 6.4, "flat"), ("w1", 180, 8.6, "o"), ("s3", 905, 9.4, "flat"), ("s2", 560, 11.5, "o"))): P = sp("09", x, d, z=0.0) + np.array([-.55 * (q - .66), .25 * (q - .66), 0]); swimmer(f, k, P, up=-1 if i % 2 else 1, ph=1.7 * i + .2, m=m, lid=.35, look=-.5, tilt=3 * math.sin(3 * q + i), sweat_=.5 if i == 1 else 0)
    bird(f, sp("09", 330, 5.15, z=0.0) + np.array([-.55 * (q - .66), .25 * (q - .66), .0]) + np.array([.40, 0, 1.33]), .11) if False else None; f.wat = dict(rough=.06); f.focus = 5.6; f.dofk = .4; f.mb = .3


@act("10")
def s10(f):
    """One of them is late."""
    q = f.q; lk = ss(q, .10, .28) * (1 - ss(q, .74, .84)); P = sp("10", 560, 3.5, z=0.0) + np.array([-.10 - .9 * ss(q, .8, 1.3), 0, 0]); wr = (-1.18, .55 - .20 * lk); swimmer(f, "s2", P, up=1, ph=2.2, hands={-1: wr}, props={-1: lambda a: a.at(-.02, .16).__enter__() and None}, m="flat" if q < .45 else "o", eyes="drop" if q < .42 else "wide", lid=.3, look=-.95 * lk, looky=.6 * lk, sweat_=ss(q, .45, .55), tilt=-7 * lk, brow=.10 * ss(q, .42, .5), front=(-1,))
    W_ = f.at(1.75, P + [0, 0, .035 * math.sin(2 * math.pi * 1.5 * f.t + 2.2)], (wr[0] + .22, wr[1] + .20)); f.draw(C9.watch, 0.0, W_, size=.30, zf=.4, tilt=-20, noshadow=True)
    for i, (k, x, d) in enumerate((("s3", 120, 7.8), ("s0", 960, 9.5))): swimmer(f, k, sp("10", x, d, z=0.0) + np.array([.6 * q, 0, 0]), up=1, ph=i + .3, m="flat", look=.6)
    if q > .45: x, y, _ = px(f, W_); f.front.append(rays(f, x, y, 70, 130, 9, "#ffe23f", .9 * math.exp(-5 * (q - .45)), 8, 5))
    f.focus = 3.6; f.dofk = .6; f.mb = .3


# ------------------------------------------------------------------ the boss's bridge
@act("11")
def s11(f):
    """Up, higher than the church."""
    c = f.thing("b"); q = f.q; s = math.sin(2 * math.pi * 1.6 * q); boss(f, (-4.6, BB - 2.5, c["z"]), size=1.05, zf=2.5, contact=False, noshadow=True, mouth="grin", eyes="happy", browA=.3, hl=(-1.45, .0 + .3 * s), sl="open", rl=-110, hr=(1.5, .0 - .3 * s), sr="open", rr=-70, hat=1 + .06 * abs(s))
    for k in range(5): a = tick(q, .55 + .05 * k, 1.9); gull(f, (-26 + 5 * k - 7 * a, 70 - 2 * k, 24 + 2.2 * k + 7 * a), .8, .17 * k, flip=k % 2 == 0)
    f.dofk = .0; f.shake = .05


@act("12")
def s12(f):
    """He salutes himself."""
    q = f.q; u = back(q, .12, .32, 2.2); s = math.sin(2 * math.pi * 1.2 * q); p = np.array([.2, 90.3, BUP]); boss(f, p, zf=.6, size=.42, lean=-2, ht=-5 * u + 1.5 * s, mouth="grin", eyes="drop", lid=.55, look=.5, browA=.3, browL=.06, browR=.06, hr=(lerp(1.4, .98, u), lerp(2.2, -.55, u)), sr="open", rr=-150, hl=(-1.05, 2.35), front="r", hat=1 + .05 * u, sq=-.03 * u); glint(f, p + [.1, .1, 2.7], .8, math.sin(math.pi * tick(q, .38, .85)), 60 * q)
    bird(f, np.array([-4.6, BB - BH + .08, BUP + 1.12]), .30, flip=True); f.focus = 9.0; f.dofk = .5


# ------------------------------------------------------------------ the ship comes, something weird happens
def sailshade(f, k="s", amt=.58, soft=1.6):
    """The shadow of her sails on the town."""
    c = f.thing(k); d = -nrm(f.s.o.get("sun", tuple(M7.SH)))

    def fn(L, z):
        P = f.cam.loc.astype(f32) + z[..., None] * f.cam.rays().astype(f32); t = (0 - P[..., 0]) / d[0]; y = P[..., 1] + t * d[1] - c["y"]; h = P[..., 2] + t * d[2]; m = np.zeros(z.shape, f32)
        for y0, top in TD.MASTS: w = 7.6 * (1 - .55 * np.clip(h / top, 0, 1)); m = np.maximum(m, np.clip((w - np.abs(y - y0)) / soft + .5, 0, 1) * np.clip((top - h) / 4, 0, 1) * np.clip((h - 8) / 3, 0, 1))
        m = np.maximum(m, np.clip((31 - np.abs(y)) / soft, 0, 1) * np.clip((6.5 - h) / 1.5, 0, 1)); m = m * (t > 0) * (z < 400); return (L * (1 - amt * m[..., None] * np.array((1.0, .94, .84), f32))).astype(f32), z
    f.under.append(fn)


@act("13")
def s13(f):
    """Her shadow slides over the houses; every head turns with her."""
    q = f.q; u = ss(q, .15, .75); lk = lerp(.3, .95, u); sailshade(f); T_ = TABLES; bowfoam(f, size=(.4, 1.3))
    for i, (k, x, y, sz_) in enumerate((("p1", -17.1, -28.6, HR), ("w0", -15.1, -26.2, HR), ("p0", -17.6, -24.0, HR), ("w2", -15.2, -21.9, HR))): v = ss(q, .12 + .08 * i, .5 + .08 * i); sitter(f, k, (x, y, Q), m="flat" if v < .5 else "o", eyes="drop" if v < .6 else "wide", turn=lerp(-.5, .9, v), look=lerp(-.5, .9, v), looky=-.9 * v, tilt=9 * v, hands={-1: (-.8, 2.5), 1: (.8, 2.5)})
    cit(f, "s3", sp("13", 200, 4.3), turn=lerp(-.4, .9, u), look=lk, looky=-1.0 * u, tilt=10 * u, m="o", eyes="wide" if u > .5 else "drop", hands={1: (lerp(.95, 1.15, u), lerp(2.5, 2.0, u))}, props={-1: lambda a: C9.briefcase(a, s=.9)}); f.focus = 6.5; f.dofk = .5; f.shake = .05


TABLES = ((-17.6, -29.6), (-15.6, -27.2), (-18.0, -25.0), (-15.7, -22.9), (-18.2, -20.6))


@act("14")
def s14(f):
    """The waiter looks at the ship and pours, and pours."""
    q = f.q; TP = np.array([-15.6, -27.2, Q + .84]); CP = TP + np.array([.06, -.18, 0]); r, up = face_cam(f); wp = np.array([-16.15, -26.1, Q]); full = ss(q, .0, .42); ov = ss(q, .42, 1.6); SP = CP + up * .62 - r * .01
    h = f.local(5.0, wp, SP + r * .56 + up * .02, hr=.30); cit(f, "wa", wp, size=.30, zf=.1, turn=.95, look=1.0, looky=-.9, tilt=8, m="o" if q > .5 else "flat", eyes="wide", hands={1: (h[0], h[1]), -1: (-.95, 2.35)}, props={1: lambda a: (a.c.rotate(-16), C9.briki(a))}, front=(1,))
    f.draw(lambda a: C9.cup(a, full), 0.0, CP, size=.135, zf=.35, noshadow=True)

    def pool(L, z):
        P = f.cam.loc.astype(f32) + z[..., None] * f.cam.rays().astype(f32); d = np.hypot(P[..., 0] - CP[0], P[..., 1] - CP[1]); a = np.arctan2(P[..., 1] - CP[1], P[..., 0] - CP[0]); R = (.10 + .36 * ov) * (1 + .22 * np.sin(3 * a + 1) + .12 * np.sin(7 * a)); m = np.clip((R - d) / .02, 0, 1) * (np.abs(P[..., 2] - TP[2]) < .07) * (ov > 0); m = np.maximum(m, (np.abs(np.sin(9 * a)) > .80) * np.clip(ov * 1.6 - .5, 0, 1) * (P[..., 2] < TP[2] - .03) * (P[..., 2] > TP[2] - .03 - .55 * np.clip(ov * 1.6 - .5, 0, 1) * (.6 + .4 * np.sin(23 * np.round(a * 9 / math.pi)))) * (d < .70)).astype(f32)[..., None]; return L * (1 - m * .90) + np.array((.10, .038, .012), f32) * m, z
    f.under.append(pool); A, B_ = SP - r * .03, CP + up * .10 - r * .01
    A4.gush(f, A, B_, 0, 1, .016, .020, 3, 0.0, 4)
    if ov > .02: k = f.q; FX.puff(f, [], ) if False else None
    for i, (kd, x, d) in enumerate((("p2", 170, 5.1), ("w1", 905, 6.4))): cit(f, kd, sp("14", x, d), turn=.9 if i == 0 else .6, look=.95, looky=-.9, m="o", eyes="wide", tilt=8, hands={-1: (-.8, 2.5), 1: (.8, 2.45)})
    f.focus = 3.9; f.dofk = .8


# ------------------------------------------------------------------ gone
def ghost(f, a, t0=0.0):
    """Dotted line where the bridge was, with a thin white veil inside it."""
    def veil(L, z):
        d = f.cam.rays().astype(f32); k = (Q - float(f.cam.loc[2])) / np.where(np.abs(d[..., 2]) < 1e-5, -1e-5, d[..., 2]); X = float(f.cam.loc[0]) + d[..., 0] * k; Y = float(f.cam.loc[1]) + d[..., 1] * k; m = ((k > .2) & (k < z + .3) & (np.abs(X) < EL) & (np.abs(Y) < EH)).astype(f32); st = .55 + .45 * ((X - Y * .0 + .6 * f.t) % 1.6 < .8); m = cv2.GaussianBlur(m * st * .34 * a, (0, 0), 1.2)[..., None]; return (L * (1 - m) + np.array((1.15, 1.2, 1.25), f32) * m).astype(f32)
    f.lin.append(veil)
    I = []; E_ = [((-EL, s * EH, z), (EL, s * EH, z)) for s in (-1, 1) for z in (Q, Q + 1.1)] + [((e * EL, -EH, Q), (e * EL, EH, Q)) for e in (-1, 1)]
    for s in (-1, 1): E_ += [((x, s * EH, Q), (x, s * EH, Q + 1.1)) for x in np.linspace(-EL, EL, 9)]
    for A, B_ in E_:
        A, B_ = np.array(A, float), np.array(B_, float); n = max(1, int(np.linalg.norm(B_ - A) / .9))
        for i in range(n):
            P0, P1 = A + (B_ - A) * (i + .12) / n, A + (B_ - A) * (i + .68) / n; p0, p1 = px(f, P0), px(f, P1)
            if p0[2] > .4 and p1[2] > .4: w = min(15, 74 / p0[2] + 4); I += [([p0[:2], p1[:2]], w, "#ffffff", a)]
    f.front.append(ink_lines(f, I))


@act("15")
def s15(f):
    """His bridge is GONE."""
    q = f.q; wd = f.w(6, 3) - f.s.t0; u = ss(q, 0, .9); P = np.array([lerp(15.6, 12.75, u), lerp(-.5, .62, u), Q]); g = q > .95; cit(f, "s0", P, zf=.4, walk=(q * 1.9) % 1 if not g else None, face=-1, turn=-.8, look=-.9, looky=.2, m="flat" if not g else "o", eyes="drop" if not g else "wide", hands={-1: (-.95, 2.3), 1: (1.0, 2.45)}, props={1: lambda a: C9.briefcase(a, s=.9)}, tilt=-4)
    k = q - wd
    if k > -.05: b = max(0, math.cos(2 * math.pi * 3.2 * max(0, k))) ** .5; ghost(f, (.95 if b > .35 else .22) * min(1, (k + .05) * 12))
    f.focus = 7; f.dofk = .3


@act("16")
def s16(f):
    """No road."""
    q = f.q; s = math.sin(2 * math.pi * 2.6 * q); P = np.array([12.52, .55, Q]); w = 5 * s * math.exp(-.8 * q); cit(f, "s0", P, zf=.3, turn=-.8, look=-.7, looky=1.0, m="o", eyes="wide", legs=((-1.05 + .05 * s, 4.20 + .12 * s), (.16, 4.72)), face=-1, hands={-1: (-1.55, 1.0 + .35 * s), 1: (1.55, 1.1 - .35 * s)}, props={1: lambda a: C9.briefcase(a, s=.9)}, tilt=-6 + w, brow=.10); [spray((12.2, .5, Q), (-.9, 0, -.2), f.s.t0 + .02, 12, 4, sz=(.012, .03), cols=("#cfc4ae", "#a59a84"), sp=.5)(f)]; f.focus = 6.0; f.dofk = .6


@act("16b")
def s16b(f):
    """No railing: his hand finds only air."""
    q = f.q; P = np.array([12.75, .75, Q]); g = math.sin(2 * math.pi * 2.4 * q); lean = ss(q, .1, .35); cit(f, "s0", P, zf=.3, turn=-.5, look=-.5, looky=.8, m="flat" if q < .55 else "o", eyes="drop" if q < .55 else "wide", lid=.2, hands={-1: (-1.45 - .12 * g, 1.95 + .32 * g), 1: (1.0, 2.45)}, props={1: lambda a: C9.briefcase(a, s=.9)}, front=(-1,), tilt=-7 * lean, hx=-.08 * lean, brow=.06); x, y, _ = px(f, f.at(5.0, P, (-1.75, 2.1)))
    for i in range(2): e = .5 + .5 * g; f.front.append(ink_lines(f, [([(x - 70 - 22 * i + 20 * math.cos(a), y + 50 * math.sin(a)) for a in np.linspace(-.8, .8, 8)], 8, "#ffffff", .8 * e)]))
    f.focus = 5.0; f.dofk = .8


@act("17")
def s17(f):
    """NOTHING. One bubble."""
    q = f.q; tb = .40; r, up = face_cam(f); P = np.array([.7, .0, .02])
    if .04 < q < tb: k = ss(q, .04, .34); f.draw(lambda a: bub(a, .62 * k + .05), 0.0, P, size=.9, zf=.5, noshadow=True)
    else:
        if q >= tb: x, y, _ = px(f, P + up * .3); f.front.append(rays(f, x, y, 46, 110, 10, "#ffffff", .95 * math.exp(-9 * (q - tb)), 9, 2)); splash(f, P, f.s.t0 + tb, 1.8, 30, (.02, .06), 3, .5, ring=0, mist=.3)
    f.rings = [(P[0], P[1], f.s.t0 + .02, .5, 2.2, .9, 2.0), (P[0], P[1], f.s.t0 + tb, .9, 2.6, 1.0, 2.0)]; f.wat = dict(b=.34, a=(.55, .12, .09)); f.dofk = 0


def bub(a, r):
    b = oval(0, -r * .55, r, r * .92); a.fill(b, "#c8f4ff", .45); a.ink(b, .055, "#2a7fb0"); a.line([(-r * .6, -r * .75), (-r * .35, -r * 1.15), (0, -r * 1.28)], .09, "#ffffff", taper=(.3, .3)); a.fill(oval(r * .45, -r * .25, r * .10, r * .10), "#ffffff", .9)


# ------------------------------------------------------------------ the boss on top
@act("18")
def s18(f):
    """He sees it through his telescope."""
    q = f.q; s = math.sin(2 * math.pi * .9 * q); g = ss(q, .45, .8); p = np.array([.15, 87.95, BUP]); boss(f, p, zf=.5, lean=-5, ht=-6 + 1.0 * s, mouth="scowl" if g < .5 else "grin", eyes="drop", lid=.55, look=-.6, browA=.6 - .4 * g, browR=.16 * g, hat=1, hl=(-1.85, .32), sl="open", rl=-160, hr=(1.02, .95), sr="fist", rr=-150, front="lr", over=lambda a, p_: turn(a, p_["hx"] - .52, p_["hy"] + .10, 11, lambda b: C9.telescope(b, 2.5))); f.focus = 7.2; f.dofk = .6


@act("18b")
def s18b(f):
    """Thrilled."""
    q = f.q; v = loud(f.t) * (q > .55); g = back(q, .05, .26, 1.6); s = math.sin(2 * math.pi * 5.2 * q) * ss(q, .6, .7); p = np.array([.12, 87.7, BUP]); boss(f, p, zf=.5, lean=3 * s * .5, ht=-4 * ss(q, .6, .75) + 2.5 * s, hy=-.05 * abs(s), mouth="grin" if v < .18 else "yell", open=.35 + .6 * v, eyes="drop" if q < .42 else "happy", lid=.15, browA=.2, browL=.14 * g, browR=.14 * g, flush=.25 * ss(q, .6, 1.2), hat=1 + .08 * abs(s), hl=(-1.25, 2.25 - .2 * abs(s)), hr=(1.35, 1.9), sr="fist", rr=-60, pr=lambda a, r_, sd: turn(a, .5, .1, 118, lambda b: C9.telescope(b, 2.2))); f.focus = 4.9; f.dofk = .8; f.shake = .08 * v


@act("19")
def s19(f):
    """See? It's so UGLY ..."""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 2.2 * q); pt = back(q, .0, .2, 1.8); p = np.array([.5, 87.75, BUP]); boss(f, p, zf=.5, lean=-5 + 2 * j, hx=-.1, ht=-5 + 4 * v, mouth="yell", open=.15 + .85 * v, eyes="happy" if .9 < q < 1.3 else "drop", lid=.15, look=-.5, looky=.5, browA=.8, flush=.35 + .3 * v, hat=1 + .12 * v, hl=(-1.75, lerp(1.8, 2.05, pt) + .22 * j), sl="point", rl=142, hr=(1.45, .5 - .3 * v), sr="open", rr=-60, front="l"); wind_lines(f, 600, 1150, 7, .4 * v, 5, 2400, L=(120, 280)); f.shake = .14 * v; f.focus = 6.5; f.dofk = .6


@act("19b")
def s19b(f):
    """The whole terrace laughs."""
    q = f.q; b = lambda p_: abs(math.sin(2 * math.pi * 3.0 * q + p_)); v = loud(f.t)
    for i, (k, x, y) in enumerate((("p1", -17.1, -28.7), ("w0", -15.0, -26.3), ("p0", -17.6, -24.1), ("w2", -15.2, -22.0), ("p2", -17.9, -19.7))): sitter(f, k, (x, y, Q), m="grin" if i % 2 else "yell", op=.5 + .4 * b(i), eyes="happy", tilt=-7 + 8 * b(1.3 * i), hy=-.06 * b(i), turn=.2 - .4 * (i % 2), hands={-1: (-.6, 2.2 + .2 * b(i)), 1: (1.3, 1.2 - .3 * b(i))})
    cit(f, "wa", sp("19b", 850, 5.2), m="yell", op=.5 + .4 * b(2), eyes="happy", tilt=8 * b(.5) - 3, hands={-1: (-.55, 2.5), 1: (.55, 2.55)}, hy=-.06 * b(2)); cit(f, "s3", sp("19b", 130, 4.9), m="grin", eyes="happy", tilt=6 * b(1), turn=.6, hands={1: (1.75, 1.3), -1: (-.7, 2.5)}); f.focus = 7.0; f.dofk = .5; f.shake = .05 * v
