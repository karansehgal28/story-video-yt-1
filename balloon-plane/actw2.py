"""What everybody does in the balloon plane film, pictures 23 to 41."""
from actw import *
import actw as A_


def frost(f, pts, r=.05, where="front"):
    """Little white crystals (world points, strength)."""
    def fn(D, z):
        l = X.Lay(f.cam); W_ = np.array([p for p, _ in pts]); x, y, d, o = X.vis(f.cam, z, W_, .15)
        for i, (_, k) in enumerate(pts):
            if not o[i] or k <= 0: continue
            R = r * k * f.cam.fpx / d[i]; [l.c.drawLine(float(x[i] - R * math.cos(a)), float(y[i] - R * math.sin(a)), float(x[i] + R * math.cos(a)), float(y[i] + R * math.sin(a)), X.paint((1, 1, 1), min(1, 1.6 * k), max(1.0, R * .16))) for a in (.3, 1.35, 2.4)]
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.front.append(fn)


@act("23")
def s23(f):
    """In a cold cloud every drop that touches the wing freezes."""
    q = f.q; g = np.random.default_rng(3); pts = []; dr = []
    for i in range(90):
        x = -g.uniform(3.2, 5.9); u = g.uniform(-.45, .25); tb = g.uniform(-.1, f.d); k = q - tb; P = wp(x, u, .03 + .10 * q / f.d) + [0, MO.V * q, 0]
        if k > 0: pts.append((P, back(k, 0, .12, 2.5) * (1 - ss(k, .35, .8))))
        elif k > -.10: dr.append((P + np.array([0, 7.0, .8]) * -k, P + np.array([0, 7.0, .8]) * (-k + .02)))
    frost(f, pts, .045)
    def fn(D, z):
        if not dr: return D
        l = X.Lay(f.cam); x, y, d = f.cam.project(np.array([a for a, _ in dr])); x0, y0, _ = f.cam.project(np.array([b for _, b in dr])); [l.c.drawLine(float(x[i]), float(y[i]), float(x0[i]), float(y0[i]), X.paint((.62, .86, 1.0), .95, max(1.5, .020 * f.cam.fpx / d[i]))) for i in range(len(x))]; rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.front.append(fn); flurry(f, 260, (7, 7, 6), (.4, 0, -.8), (.006, .014), 5, .85, near=.9); mist(f, 12, a=.14); glint(f, f.on("b", wp(-4.4, -.1, .12)), .5, .8 * math.sin(math.pi * tick(q, 1.0, 1.5)), 60 * q); f.dofk = 0


@act("24")
def s24(f):
    """Ice all over the wings; he whistles."""
    q = f.q; props(f, "b"); n_ = .5 + .5 * math.sin(2 * math.pi * 1.6 * q); lean(f, "b", "boss", mouth="o", open=.28 + .12 * n_, eyes="happy", browA=-.5, hat=0, ht=6 * math.sin(2 * math.pi * .8 * q), over=leather); P = f.on("b", (-1.2, 2.2, 2.9))
    for i in range(3): u = (q * .8 + i / 3) % 1.0; f.draw(lambda a, u=u: C6note(a, 1.0), 0.0, P + np.array([-.25 * u, -1.0 * u, .25 + .75 * u]), size=.34 * min(1, 4 * u), zf=.4, tilt=14 * math.sin(6 * u + i), noshadow=True)
    fly_sky(f, a=.13); f.shake = .08 * ss(q, 1.0, 1.8)


def C6note(a, k):
    import cast6 as C6; C6.note(a, k)


@act("25")
def s25(f):
    """Heavy."""
    q = f.q; props(f, "b"); j = math.sin(2 * math.pi * 2.2 * q); lean(f, "b", "boss", mouth="grit" if False else "o", open=.4, eyes="wide", browA=.4, hat=0, look=-.3, lean=6 * j, ht=-5 * j, sweat=1.0, over=leather); fly_sky(f, a=.14); f.shake = .22 + .10 * abs(j)


@act("26")
def s26(f):
    """... like a FRIDGE."""
    q = f.q; u = q / f.d; props(f, "b"); P = f.cam.loc + f.cam.f * 5.6 + f.cam.r * lerp(1.15, .25, u) + np.array([0, 0, 1.0]) * (3.6 - 2.6 * u - 4.9 * u * u); pieces(f, [(P, 1.12 * .92, "fridge", int(min(31, u * 31.9)), np.array([0, MO.V, -5.5 - 5 * u]))]); lk = tick(q, .15, .55); lean(f, "b", "boss", mouth="o", open=.7, eyes="wide", look=.9, looky=lerp(-.9, .9, lk), hat=0, ht=lerp(-8, 10, lk), sweat=1.0, over=leather); fly_sky(f, a=.13); f.shake = .18


@act("27")
def s27(f):
    """Ice can't stretch."""
    q = f.q; w = f.w(12, 3) - f.s.t0; outside(f, 21); pl = ss(q, .15, w) * (1 - ss(q, w, w + .05)); br = q > w + .03; k = max(0, q - w - .03); tr = math.sin(2 * math.pi * 13 * q) * .03 * pl; gap = .62 * (1 - math.exp(-9 * k)) if br else 0; hx = 1.12 + .16 * pl + gap * .9 + tr; hy = 1.62 - .05 * pl + .10 * ss(k, .1, .4)
    L = 2.3
    def ic(a, p):
        with a.at(0, hy - .12, 0): W.icicle(a, L + .25 * 0, 1.0 if br else 0.0, gap)
    seat_hero(f, dz=-.02, mouth="flat" if br else "smirk", lid=.40 if not br else .25, eyes="drop", look=0, looky=.9 - .3 * ss(k, .2, .5), browL=.10 * br, browR=.10 * br, ht=(3 * math.sin(2 * math.pi * 11 * q) * pl) * .5, hl=(-hx, hy), hr=(hx, hy), sl="fist", sr="fist", front="lr", under=None, over=None); seat_ic(f, ic, hy)
    if 0 <= k < .4 and br: x, y, _ = px(f, np.array([0, -.10, ICZ(hy)])); f.front.append(rays(f, x, y, 40, 190, 14, "#ffffff", .95 * math.exp(-8 * k), 12, 5)); spray((0, -.14, ICZ(hy)), (0, -.6, 1.2), f.t - k, 34, 5, life=(.25, .6), sz=(.008, .022), cols=("#ffffff", "#c9ecfb", "#9fd8f2"), sp=1.1)(f)
    f.shake = .25 * math.exp(-9 * k) * br; f.focus = 1.95


def ICZ(hy): return .62 + 3.0 * .30 - (hy - .12) * .30 - .02
def seat_ic(f, fn, hy): f.draw(lambda a: fn(a, None), 0.0, np.array([0, -.06, .62 + 3.0 * .30 - .02]), size=.30, zf=.35, noshadow=True)


@act("28")
def s28(f):
    """Balloons can: his bubble gum grows right out of its coat of ice."""
    q = f.q; w = f.w(12, 6) - f.s.t0; outside(f, 24); g = ss(q, .05, w); r = .26 + .20 * g + .34 * max(0, back(q, w, w + .22, 2.2)); k = q - w; cr = ss(q, .25, w)
    def o(a, p):
        gum(r, left=False)(a, p); x, y = p["hx"] + .02 + r * .95, p["hy"] + .50 + r * .1
        if k < 0: c = oval(x, y, r * 1.10, r * 1.08); a.shape(c, "#dff4ff", .050, shade="#7fbfe4", sa=.5, lite="#ffffff", la=1.0) if False else (a.fill(c, "#e6f7ff", .72), a.ink(c, .050, "#6fb0d8"), a.line([(x - r * .6, y - r * .5), (x - r * .2, y - r * .8)], .07, "#ffffff", .95), [a.line([(x + r * 1.05 * math.cos(b) * v0, y + r * 1.02 * math.sin(b) * v0) for v0, b in ((.15, b0), (.45, b0 + .25), (.72, b0 - .12), (1.0, b0 + .1))][: 1 + int(3.99 * cr)], .045, "#3f7fb0") for b0 in (.3, 1.5, 2.7, 3.9, 5.1) if cr > .1])
    seat_hero(f, ht=-3 - 3 * g, mouth="smirk", lid=.42 - .2 * (k > 0), look=.5, looky=.3, browL=.08 * (k > 0), browR=.08 * (k > 0), hl=(-.72, 2.1), hr=(.72, 2.1), over=o); G = np.array([.16, -.10, .62 + 3.0 * .30 - .5 * .30])
    if k >= 0: x, y, _ = px(f, G); f.front.append(rays(f, x, y, 150, 330, 16, "#ffffff", .95 * math.exp(-7 * k), 13, 4)); r_ = np.random.default_rng(3); I = []; [I.append((G + np.array([math.cos(a) * (.12 + 1.5 * k), -.05 - .5 * k, math.sin(a) * (.12 + 1.5 * k) - 3.0 * k * k]), r_.uniform(.035, .07), "chunk%d" % (i % 3), int(9 * i + 30 * k), (1.5 * math.cos(a), -.5, 1.5 * math.sin(a) - 6 * k))) for i, a in enumerate(np.linspace(0, 6.28, 14)[:-1])]; pieces(f, I); spray(G, (0, -.4, .5), f.t - k, 40, 5, life=(.2, .6), sz=(.006, .018), cols=("#ffffff", "#c9ecfb"), sp=1.5)(f)
    f.shake = .20 * math.exp(-9 * max(0, k)) * (k > 0); f.focus = 1.9


def cracks(f, k, n=12, seed=3, amt=1.0, s=1):
    """Dark lines that run through the ice."""
    r = np.random.default_rng(seed); L = []
    for i in range(n):
        x = r.uniform(3.0, 5.9); u = -.35; P = []
        for j in range(8): P.append(f.on("h", wp(x, u, .17) * [s, 1, 1])); x += r.normal(0, .07); u += .075
        m = int(round(7 * min(1, max(0, amt * 1.4 - .4 * r.random())))); (m > 0) and L.append(P[: m + 1])
    def fn(D, z):
        l = X.Lay(f.cam)
        for P in L:
            x, y, d, o = X.vis(f.cam, z, np.array(P), .3)
            for a in range(len(x) - 1):
                if o[a] and o[a + 1]: l.c.drawLine(float(x[a]), float(y[a]), float(x[a + 1]), float(y[a + 1]), X.paint((.12, .32, .50), .85, max(1.5, .012 * f.cam.fpx / d[a])))
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.front.append(fn)


@act("29")
def s29(f):
    """The balloons puff up under the ice."""
    q = f.q; u = q / f.d; sh = ss(u, .3, 1.0); it = shed(f, "h", f.s.t0 + .45, f.s.t1, 14, 12, back_=5.0, size=(.05, .12), sides=(1,), xr=(3.1, 6.2), g=7.0, kick=1.5); pieces(f, it); flurry(f, 170, (7, 7, 6), (.4, 0, -.8), (.006, .014), 5, .85, near=.9); mist(f, 10, a=.10); f.shake = .05 + .22 * sh; f.dofk = 0
    for s in (-1, 1): x, y, _ = px(f, f.on("h", wp(4.25 + s * .9, -.1, .2))); f.front.append(rays(f, x, y, 150, 250, 9, "#ffffff", .7 * sh * (.5 + .5 * math.sin(36 * q + s)), 9, 4 + s))


@act("30")
def s30(f):
    """CRACK."""
    q = f.q; k = q; r = np.random.default_rng(6); I = []
    for i in range(46): x = r.uniform(2.9, 6.3); P0 = f.on("h", wp(x, r.uniform(-.4, .2), .26)); v = np.array([r.normal(0, 1.1), r.uniform(1.0, 5.5), r.uniform(-.8, 3.4)]); e = (1 - math.exp(-2.2 * k)) / 2.2; I.append((P0 + v * e + np.array([0, 0, -4.9]) * k * k, r.uniform(.07, .30) * (1.25 if i % 6 == 0 else 1), "chunk%d" % (i % 3), int(r.integers(18) + r.uniform(-1, 1) * 34 * k), np.array([0, MO.V, 0]) + v * math.exp(-2.2 * k) + [0, 0, -9.8 * k]))
    pieces(f, I); x, y, _ = px(f, f.on("h", wp(4.2, -.05, .2))); f.front.append(rays(f, x, y, 420, 900, 18, "#ffffff", .8 * math.exp(-7 * k), 13, 5)); spray(f.on("h", wp(4.2, 0, .25)) - np.array([0, MO.V * k, 0]), (0, MO.V + 2.5, 1.2), f.s.t0 - .01, 90, 8, life=(.25, .6), sz=(.004, .011), cols=("#ffffff", "#c9ecfb", "#9fd8f2"), sp=2.4)(f); f.shake = 1.0 * math.exp(-6 * k); f.dofk = 0
    f.post.append(lambda D, z: D + (1 - D) * .75 * math.exp(-16 * k)); mist(f, 8, a=.10)


@act("31")
def s31(f):
    """It all falls off, out into the sun."""
    q = f.q; props(f, "h"); u = ss(q, .35, .6); lean(f, "h", "hero", mouth="smirk", lid=.42, look=.4, hr=(lerp(.95, 1.5, u), lerp(1.97, .25 + .25 * math.sin(15 * q), u)), sr="open", rr=-70, over=gum(.35, left=False)); it = shed(f, "h", f.s.t0 - .45, f.s.t0 + .75, 46, 21, back_=7.0, out_=1.6, size=(.22, .44), g=8.0, life=2.0, kick=4.0, big=.5); pieces(f, it); flurry(f, 160, (14, 14, 10), (.5, 0, -1.0), (.010, .024), 5, .9, near=1.4); mist(f, 9, a=.14, c=(1.0, .98, .94), d=(.80, .84, .92)); f.dofk = 0; skycloud(f) if False else None
    [glint(f, f.on("h", wp(x_, -.12, .24)), .8, .95 * math.sin(math.pi * tick(q, t, t + .55)), 60 * q) for x_, t in ((5.0, .45), (3.5, .7), (-4.9, .6))]


@act("32")
def s32(f):
    """He looks out at his own wings."""
    q = f.q; outside(f, 31); w = f.w(14, 2) - f.s.t0; u = ss(q, w - .05, w + .25); d_ = ss(q, w + .25, w + .5); seat_boss(f, lean=5 * u, hx=.14 * u, ht=5 * u, mouth="grin" if u < .5 else "o", open=.3 + .4 * d_, eyes="happy" if u < .3 else "drop" if d_ < .3 else "wide", lid=.3, look=.95 * u, looky=.4 * u, browA=-.5 * d_, browL=.12 * d_, browR=.12 * d_, hl=(-.72, 2.15), hr=(.72, 2.15), sweat=ss(q, w + .35, w + .5)); yoke(f, 3 * math.sin(3 * q)); f.focus = 2.0; f.shake = .10


@act("33")
def s33(f):
    """The bird is frozen to the wing."""
    q = f.q; P = f.on("b", wp(-4.55, -.42, .20)); lk = -.9 if q < .45 else lerp(-.9, .9, ss(q, .45, .58)); f.draw(lambda a: W.frostbird(a, f.t, lk), 1.05, P + [.006 * math.sin(60 * q), 0, 0], size=.33, zf=.5, noshadow=True); flurry(f, 220, (6, 6, 5), (.4, 0, -.8), (.006, .014), 5, .9, near=.9); mist(f, 10, a=.12); glint(f, P + [-.18, 0, .70], .24, .9 * math.sin(math.pi * tick(q, .6, 1.05)), 50 * q); f.shake = .12; f.dofk = 0


@act("34")
def s34(f):
    """FATTER."""
    q = f.q; props(f, "b", .55); j = math.sin(2 * math.pi * 4 * q); lean(f, "b", "boss", side=1, size=.52, out_=.35, mouth="yell", open=.5 + .5 * abs(j), eyes="wide", look=.8 * (1 if int(q * 4) % 2 else -1), hat=0, hl=(-1.2, .9 + .3 * j), hr=(1.2, .9 - .3 * j), sl="open", sr="open", sweat=1.0, over=leather); fly_sky(f, a=.12); f.shake = .20 + .25 * q; wind_lines(f, 300, 1700, 14, .35 * q / f.d, 4, 200, L=(5, 9)) if False else None


# ------------------------------------------------------------------ the coffee lands
def parasack(f, P, sway=0.0, s=1.0): f.draw(lambda a: W.put(a, "para", 2 * 1.95, 0, 1.0, 0, 0), .0, np.asarray(P, float) + [0, 0, 1.18 * s], size=s, zf=.6, tilt=sway, noshadow=True)
def sackon_(f, P, s=.42, tilt=0.0, sq=0.0): f.draw(lambda a: (a.c.scale(1 + sq, 1 - sq), W.put(a, "sack", 2 * .72 / .42, 0, 1.0, 0, -.0)), .46 / .42 * .55, np.asarray(P, float) + [0, 0, .30], size=s, zf=.5, tilt=tilt, contact=False, noshadow=True)


@act("35")
def s35(f):
    """The coffee lands."""
    q = f.q; w = f.w(16, 3) - f.s.t0
    for i, (x, y, z0, v, t_) in enumerate(((1.35, -4.6, 2.6, 3.4, 0), (-1.5, -1.6, 4.9, 4.2, 1.3), (3.0, 2.5, 7.2, 3.6, 2.2), (-3.4, 4.0, 9.0, 3.6, .6), (.4, 7.0, 11.4, 3.8, 3.0))): z = max(0.0, z0 - v * q); parasack(f, (x + .12 * math.sin(2.2 * q + t_), y, z), (6 * math.sin(2.6 * q + t_)) * (z > 0) + (22 * ss(q, z0 / v, z0 / v + .4) if z == 0 else 0), 1.0 if i else 1.05); k = q - z0 / v; (0 < k < .6) and smoke(f, (x, y - .1, .05), f.t - k, .8, 22, .2, 1.5, (.12, .45), .3, .95, 5 + i, (1, 1, 1), (.78, .86, .96))
    for i, (k, x, d) in enumerate((("s0", 165, 7.2), ("w1", 900, 7.6), ("s2", 800, 10.5))): folk(f, k, sp("35", x, d), eyes="shut", m="o", op=.4, tilt=(8, -12, 9)[i], snow=.9); zzz_(f, sp("35", x + 30, d, z=2.4), .26, .3 * i)
    townsnow(f, 300); f.shake = .25 * math.exp(-9 * max(0, q - 2.6 / 3.4)) * (q > 2.6 / 3.4); f.focus = 7.6; f.dofk = .35


@act("36")
def s36(f):
    """The mayor wakes up."""
    q = f.q; t0, t1 = .38, .72; P = MAY + np.array([.06, 0, 0]); u = back(q, t1, t1 + .24, 1.8); sip = ss(q, .0, .25); M_ = lambda a: W.mug(a, 1.0)
    if q < t1: mayor(f, deep=1.02, snow=.9, eyes="shut" if q < t0 else "wide", m="o", op=.3 if q < t0 else .8, tilt=0 if q < t0 else 2.5 * math.sin(70 * q), pos=P, flower=1.0, brow=.12 * (q > t0), look=-.5 * (q > t0)); heap(f, P); mg = P + np.array([-.62 + .22 * sip, -.08, .30]); f.draw(lambda a: (W.mug(a, .95), W.steamy(a, f.t, 0, -.62, .9)), 0.0, mg, size=.30, zf=.5, tilt=24 * sip, noshadow=True); f.draw(lambda a: W.C7._arms(a, {1: (0, 0)}, "#e2487a", "#8a1c44", S0=(-3.2, .9), w=.24, only=1, k=.4) if False else None, 0.0, mg, size=.3, noshadow=True)
    else:
        k = q - t1; z = 1.25 * u - .0; J = math.sin(2 * math.pi * 3.2 * k); mayor(f, deep=lerp(1.02, 4.7, min(1.1, u)), snow=.9 * max(0, 1 - 6 * k), eyes="wide", m="grin", tilt=5 * J, pos=P, flower=1.0, hands={1: (1.25, -.35 + .12 * J), -1: (-1.35, .55 - .2 * J)}, prop={1: lambda a: (W.mug(a, .85), W.steamy(a, f.t, 0, -.62, .9))}, brow=.16, lean=3 * J); smoke(f, P + [0, 0, .1], f.s.t0 + t1, .55, 30, .2, 2.0, (.08, .26), 1.2, .9, 5, (1, 1, 1), (.80, .87, .96)); spray(P + [0, 0, .2], (0, -.3, 3.0), f.s.t0 + t1, 70, 5, life=(.4, .9), sz=(.02, .07), cols=("#ffffff", "#dfeeff"), sp=1.3)(f); x, y, _ = px(f, P + [0, 0, 1.1]); f.front.append(rays(f, x, y, 260, 520, 18, "#ffe23f", .8 * math.exp(-5 * k), 13, 3))
    for i, (kk, x, d) in enumerate((("s3", 130, 6.2), ("w0", 950, 5.9))): aw = q > t1 + .12 + .1 * i; B = sp("36", x, d); f.draw(lambda a, kk=kk, aw=aw: W.folk(a, kk, f.t, snow=.9 * (not aw), eyes="wide" if aw else "shut", m="o" if not aw else "grin", tilt=10 * (not aw), look=(.8, -.8)[i]), 2.1 if not aw else 2.1 + 1.0 * ss(q, t1 + .12 + .1 * i, t1 + .3 + .1 * i), B, size=.32, zf=0.0, noshadow=True); heap(f, B, .55)
    townsnow(f, 260); f.shake = .35 * math.exp(-8 * max(0, q - t1)) * (q > t1); f.focus = 4.4; f.dofk = .7


CROWD = (("s0", 200, 5.4), ("w1", 420, 5.9), ("s2", 655, 5.5), ("w0", 880, 6.0), ("p0", 310, 7.6), ("s3", 780, 7.8), ("s1", 545, 8.2))


@act("37")
def s37(f):
    """Every head goes up, and follows him down."""
    q = f.q; u = ss(q, .10, .32); dn = ss(q, .62, 1.10)
    for i, (k, x, d) in enumerate(CROWD): v = ss(q, .08 + .03 * i, .28 + .03 * i); ly = lerp(.5, -1.0, v) + 1.7 * dn; folk(f, k, sp("37", x, d), eyes="wide" if v > .5 else "happy", m="o" if v > .5 else "smile" if k[0] == "w" else "grin", op=.5 + .4 * dn, look=.15 * (1 if x < 540 else -1) * 3 * dn, looky=ly, tilt=(-1 if x > 540 else 1) * (6 * v - 10 * dn), hy=-.14 * v + .16 * dn, brow=.12 * v, hands={1: (1.0, 1.75)}, props={1: lambda a: (W.mug(a, .85, ("#e2382c", "#2f8f86", "#ffb52e")[i % 3]), W.steamy(a, f.t + i, 0, -.6, .8))}, front=(1,))
    def shade(L, z):                                                   # his shadow slides over them
        P = f.cam.loc.astype(f32) + z[..., None] * f.cam.rays().astype(f32); c = np.array([lerp(-6, 1.0, ss(q, .25, 1.1)), lerp(-9, -4.2, ss(q, .25, 1.1))]); m = np.clip((1.0 - np.hypot(P[..., 0] - c[0], (P[..., 1] - c[1]) * .8)) / .25, 0, 1) * (P[..., 2] < .5); return L * (1 - .55 * m[..., None]), z
    f.under.append(shade); townsnow(f, 260); f.focus = 5.8; f.dofk = .6


def iceboss(a, t, hand=True, look=0.0, looky=0.0, yell=.0, cap=True):
    """The boss inside a block of ice."""
    p = rig.pose("boss", t=0.3, mouth="o" if yell < .5 else "yell", open=.55 + .4 * yell, eyes="wide", look=look, looky=looky, hat=0, browA=0, browL=.14, browR=.14, hl=(-1.45, .75), hr=(1.45, .75), sl="open", sr="open", rl=-150, rr=-30, flush=0); W.put(a, "block0", 7.6, 0, 1, 0, 2.25); rig.painter("boss", p)(a); W.onhead_ = None
    if cap: leather(a, p)
    W.put(a, "block1", 7.6, 0, 1, 0, 2.25)


Z55 = (-16.0 + math.sqrt(256 + 4 * 11.0 * 40.5)) / 22.0


@act("38")
def s38(f):
    """Here he comes."""
    q = f.q; u = q / f.d; z = 46.0 - 16.0 * q - 11.0 * q * q; y = 30.0; x = lerp(2.5, 12.5, u); P = np.array([x, y, z]); an = -20 + 300 * u; f.draw(lambda a: iceboss(a, f.t, look=.6 * math.sin(20 * q), yell=1.0 if int(q * 9) % 2 else .6), 2.25, P, size=2.05, zf=.5, tilt=an, noshadow=True, blur=0.0)
    r = np.random.default_rng(4); pieces(f, [(P + np.array([r.normal(0, 2.0), r.normal(0, 1), 2.0 + 8 * r.random()]), r.uniform(.25, .75), "chunk%d" % (i % 3), int(9 * i + 20 * q), (2, 0, -8 - 13 * q)) for i in range(11)]); it = [(P + np.array([-.4 * i, 1.2, 2.3 * i]), .75 + .30 * i, .42 * (1 - i / 9), i, 40 * i) for i in range(1, 9)]; FX.puff(f, it, (1, 1, 1), (.80, .88, .97))
    k = q - Z55
    if k > -.03:
        g = np.random.default_rng(7); u_ = 1 - math.exp(-14 * (k + .03)); FX.puff(f, [((x0 + .8, y - 8.0, 4.5 + zz * u_), rr * (.35 + .65 * u_), .97 * min(1, 1.6 - 1.6 * max(0, k - .25)), i, 40 * i) for i, (x0, zz, rr) in enumerate(zip(9.0 + 7.0 * np.linspace(-1, 1, 16) * u_, 2.0 + 7.5 * g.random(16), 1.3 + 1.5 * g.random(16)))], (1, 1, 1), (.76, .85, .97)); f.shake = .5 * math.exp(-8 * max(0, k))
    for i, (k, xx, d) in enumerate((("s0", 170, 9.0), ("w1", 330, 9.6), ("s2", 820, 9.2), ("p0", 950, 10.0))): folk(f, k, sp("38", xx, d, 1.0), eyes="wide", m="o", looky=lerp(-1, .6, u), look=(1 if xx < 540 else -1) * .7, tilt=(1 if xx < 540 else -1) * 8, hands={1: (1.05, 1.8)}, props={1: lambda a: W.mug(a, .85)})
    townsnow(f, 320); f.focus = 20; f.dofk = 0


@act("39")
def s39(f):
    """They get their coffee HOT."""
    q = f.q; w = f.w(17, 4) - f.s.t0; c = back(q, w - .12, w + .12, 2.0); J = math.sin(2 * math.pi * 1.8 * q)
    for i, (k, x, d) in enumerate((("s0", 930, 5.1), ("w1", 640, 4.9), ("s2", 800, 6.4), ("w0", 470, 6.6), ("s1", 120, 6.4))): j = math.sin(2 * math.pi * 1.8 * q + .8 * i); folk(f, k, sp("39", x, d, 1.0) + [0, 0, .05 * abs(j)], eyes="happy", m="grin" if k[0] != "w" else "smile", tilt=5 * j, hands={-1 if x > 500 else 1: ((-1.15 if x > 500 else 1.15), lerp(1.5, .15, c) - .08 * j)}, props={-1 if x > 500 else 1: lambda a, i=i: (W.mug(a, .9, ("#e2382c", "#2f8f86", "#ffb52e", "#3f7fd0", "#e2487a")[i]), W.steamy(a, f.t + i, 0, -.6, 1.0))}, front=(-1 if x > 500 else 1,))
    hp = sp("39", 270, 4.1); hero(f, hp, size=.31, ht=2 * J, mouth="smirk", lid=.45, look=.7, hl=(-.72, 2.1), hr=(1.25, lerp(1.6, .5, c)), pr=held(lambda a: (W.mug(a, .95, "#ff8a1e"), W.steamy(a, f.t, 0, -.6, 1.0)), .0, 0), over=gum(.28, left=True)); bird(f, hp + [0, 0, 1.93], .13, zf=.3, tilt=4 * J) if False else None
    for k in range(3): sackon_(f, sp("39", 560 + 130 * k, 8.5), .55, 4 * k - 4)
    if c > .9: x, y, _ = px(f, sp("39", 470, 4.6, z=1.75)); f.front.append(rays(f, x, y, 60, 190, 14, "#ffe23f", .9 * math.exp(-6 * (q - w)), 10, 3))
    townsnow(f, 240); f.focus = 4.9; f.dofk = .6


# ------------------------------------------------------------------ ... and the boss gets his
FP = np.array([6.35, 3.55, 0.0])


@act("40")
def s40(f):
    """Through the roof."""
    q = f.q; hit = .24; z = max(0.0, 4.6 * (1 - (q / hit) ** 1.5)) if q < hit else 0.0; k = q - hit; w_ = (6 * math.exp(-5 * k) * math.sin(22 * k)) if k > 0 else 8 * (1 - q / hit); f.draw(lambda a: iceboss(a, f.t, look=.0 if k < .35 else .85 * (1 if int(k * 5) % 2 else -1), yell=0), 5.05, FP + [0, 0, z + .14], size=.34, zf=.5, tilt=w_, contact=(k > 0), noshadow=k < 0)
    r = np.random.default_rng(9); I = []
    for i in range(26): P0 = np.array([HOLE[0] + r.normal(0, .5), HOLE[1] + r.normal(0, .9), 4.8]); v = np.array([r.normal(0, 1.2), r.normal(.4, 1.2), r.uniform(-4, 1)]); P = P0 + v * q + [0, 0, -4.9 * q * q]; P[2] = max(.06, P[2]); I.append((P, r.uniform(.07, .2), "chunk%d" % (i % 3), int(r.integers(18) + 20 * q * (P[2] > .07)), v + [0, 0, -9.8 * q]))
    pieces(f, I); planks_(f, q)
    if k > 0: smoke(f, FP + [0, .2, .05], f.t - k, .7, 30, .3, 2.6, (.10, .34), .5, .9, 5, (1, 1, 1), (.80, .86, .95)); f.shake = .9 * math.exp(-7 * k)
    hp = np.array([4.1, 1.9, 0]); hero(f, hp, mouth="flat" if k < .3 else "smirk", lid=.42, look=-.9, looky=lerp(-.8, .1, ss(q, 0, hit)), ht=-5, hl=(-.72, 2.1), hr=(.72, 2.2), pr=held(gluebrush, 0, 12, .9), over=gum(.34)); shaftlight(f, .42); f.focus = 6.5; f.dofk = .35


def planks_(f, q, seed=5):
    """Broken boards that come down with him."""
    r = np.random.default_rng(seed)
    for i in range(12): P0 = np.array([HOLE[0] + r.normal(0, .6), HOLE[1] + r.normal(0, 1.0), 4.9]); v = np.array([r.normal(0, 1.4), r.normal(.5, 1.0), r.uniform(-1.5, 1.5)]); P = P0 + v * q + [0, 0, -4.9 * q * q]; P[2] = max(.04, P[2]); L = r.uniform(.5, 1.3); a0, w_ = r.uniform(0, 180), r.uniform(-500, 500); f.draw(lambda a, L=L: (a.shape(poly([(-L, -.13), (L * .9, -.13), (L, 0), (L * .92, .13), (-L * .95, .13), (-L * 1.05, 0)]), "#a8703c", .05, shade="#5a3219", sa=.5, lite="#e0a868", la=.5)), 0.0, P, size=.30, zf=.3, tilt=a0 + w_ * min(q, .9 if P[2] > .05 else .5), noshadow=True)


@act("41")
def s41(f):
    """ICED."""
    q = f.q; w = f.w(18, 4) - f.s.t0; u = back(q, w - .30, w - .02, 1.3); cl = math.exp(-8 * max(0, q - w)) * math.sin(40 * max(0, q - w)) * (q > w); BP = sp("41", 400, 4.0); ex = .85 * (1 if q > .12 else -1)
    f.draw(lambda a: (iceboss(a, f.t, look=ex if q < w else .9, looky=.25 + .3 * (q > w)), hand_(a, q > w - .02, cl)), 5.05, BP + [0, 0, .24], size=.325, zf=.5, tilt=.8 * cl, contact=True)
    H_ = BP + np.array([0, 0, .24 + (5.05 - 1.62) * .325]) + f.cam.r * [1, 1, 0] * 1.95 * .325; hp = sp("41", lerp(1290, 850, ss(q, .0, .42)), 4.15); h = f.local("hero", hp, H_ + np.array([0, 0, .25 * (1 - u)]) + f.cam.r * .04, hr=.30); out_ = ss(q, w + .12, w + .4)
    hero(f, hp, walk=(q * 2.0) % 1 if q < .40 else None, face=-1, flip=False, ht=-3, mouth="smirk", lid=.45, look=-.8, looky=.1, hl=(lerp(h[0], -.9, out_), lerp(h[1] + .1, 1.9, out_)), sl="fist" if q < w else "open", hr=(.72, 2.1), pl=held(lambda a: W.iced(a, .85), .35, 0) if q < w - .02 else None, front="l", over=gum(.10 + .36 * ss(q, .2, 1.1), left=False))
    if q > w: x, y, _ = px(f, H_ + [0, 0, .1]); f.front.append(rays(f, x, y, 70, 180, 12, "#ffffff", .9 * math.exp(-7 * (q - w)), 9, 3)); glint(f, H_ + [0, 0, .3], .5, math.sin(math.pi * tick(q, w + .05, w + .55)), 60 * q)
    shaftlight(f, .32); f.focus = 4.1; f.dofk = .8


def hand_(a, full, cl):
    """His frozen hand, the only thing that sticks out."""
    C7._arms(a, {1: (1.95, 1.75)}, "#fbfbf8", "#9aa6c4", S0=(1.35, 1.80), props={1: (lambda b: b.at(0, -.45, 6 * cl).__enter__() and None) if False else None} if False else None, only=1, k=.5, w=.22)
    if full:
        with a.at(1.98, 1.35, 5 * cl): W.iced(a, .85)
    rig.fist(a, 1.95, 1.75) if hasattr(rig, "fist") else a.shape(oval(1.95, 1.75, .26, .24), "#ffffff", .05)
