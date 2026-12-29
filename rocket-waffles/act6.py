"""What everybody does in the rocket film, pictures 01 to 24 (hangar, beach, sea floor, television). The flight is in act6b.py."""
from kit6 import *
ACT = {}


def act(*ids):
    def d(fn):
        for i in ids: ACT[i] = fn
        return fn
    return d


def bird(f, pos, hr=.14, flip=False, tilt=0.0, zf=.6, **k): A4.bird(f, pos, hr, flip, tilt, zf, **k)


def wrench(L=2.3, col="#d8402c", H=None):
    """Tool for a hand: the jaw is H head units away from the hand, the grip in the hand."""
    def f(a):
        with a.at(H or L, 0, 180): C.wrench(a, L + .15, col)
    return f


def boss(f, pos, **k): k.setdefault("ink", 1); k.setdefault("zf", .5); return f.card("boss", pos, **k)
def hero(f, pos, **k): k.setdefault("zf", .5); return f.card("hero", pos, **k)


def olds(f, spots, size=HR, zf=.5, each=None, **k):
    """The three old engineers: spots = (name, pos)."""
    for i, (n, pos) in enumerate(spots):
        q = dict(k); q.update((each or {}).get(n, {}))
        if n == "bun": q.setdefault("plans", False)
        f.card(n, pos, size=size, zf=zf, **q)


def gum(f, r, x=.02, y=.50, left=True):
    def o(a, p): turn(a, p["hx"] + x, p["hy"] + y, 0, lambda b: ((b.c.scale(-1, 1) if left else None), C.bubble(b, r)))
    return o


def mouth_pen(a, p, k=0.0, part=0, s=1.0, bend=0.0):
    """The pen between his teeth."""
    with a.at(p["hx"], p["hy"] + .6, p["ht"]):
        with a.at(-.10, .20, -6, s, s): C7.pen(a, part)


def clip(a, w=.98, h=1.30, n=0, back_=False):
    """Clipboard; n = ticks on it."""
    a.shape(rrect(-w / 2, -h / 2, w, h, .07), "#a8683a", .052, shade="#5a3214", sa=.5, sdx=.06, sdy=.08, sblur=.06)
    if back_: return
    a.shape(rrect(-w / 2 + .08, -h / 2 + .14, w - .16, h - .22, .02), "#fffaf0", .034); a.shape(rrect(-.18, -h / 2 - .06, .36, .20, .05), "#c9d1dc", .036)
    for i in range(4):
        y = -h / 2 + .36 + .24 * i; a.line([(-w * .12, y), (w * .34, y)], .045, "#b8ab90", taper=None); a.ink(rrect(-w * .37, y - .08, .15, .15, .02), .026)
        if i < n: a.line([(-w * .37, y - .02), (-w * .31, y + .07), (-w * .18, y - .13)], .055, C7.BLUE, taper=(.1, .1))


def held(fn, up=0.0, rot=0.0, s=1.0):
    """A thing in a hand, upright whatever the arm does."""
    def g(a, r_, side):
        with a.at(0, -up, rot, s, s): fn(a)
    return g


W_LL, W_UL = np.array([-1.66, -1.0, .49]), np.array([-1.66, -1.0, 3.81])          # middles of the two waffles on the left
W_LR, W_UR = np.array([1.66, -1.0, .49]), np.array([1.66, -1.0, 3.81])


# ------------------------------------------------------------------ hangar
@act("01")
def s01(f, t=None):
    """He bolts on the last waffle, under a hole the shape of the boss with a fork."""
    t = f.t if t is None else t; st = math.sin(2 * math.pi * 1.55 * t - .6); H_ = np.array([-1.10, -1.28, 1.14]); pos = gp("01", 210, 1880); k = dict(lean=-3 + 5 * st, ht=5 - 3 * st, mouth="grit" if st > .1 else "grin", lid=.22, lid2=.16, look=.7, looky=.2, browA=.3, front="r")
    k.update(tool(f, "hero", pos, H_, wrench(2.5), 2.5, "r", off=7 * st)); f.card("hero", pos, zf=.9, **k); f.front.append(rays(f, *px(f, H_)[:2], 80, 165, 12, "#fff4c8", .85 * max(0, st) ** 6, 10, 3))
    bird(f, dp("01", 330, 478, 6.4), .17, tilt=6 * math.sin(3 * t)); [glint(f, P, .8, math.sin(math.pi * tick(t % 1.6, a, a + .4)), 40 * t) for P, a in ((W_UL + [.5, -.2, .5], .15), (W_LL + [-.5, -.2, .3], .55))]; M.shaft(f, .7); f.focus = 4.6; f.dofk = .5


@act("02")
def s02(f):
    """Ta-daa."""
    q = f.q; j = abs(math.sin(math.pi * q / .52)); pos = gp("02", 540, 1640); f.card("hero", pos, lift=.42 * j, zf=.4, lean=3 * math.sin(6 * q), ht=-4 * math.sin(6 * q), mouth="grin", lid=.12, browL=.10, browR=.12, hl=(-1.85, .55 - .25 * j), hr=(1.85, .55 - .25 * j), sl="fist", sr="open", pl=lambda a, r, s: turn(a, 0, 0, -118, lambda b: C.wrench(b, 1.5)), rl=-118, rr=-55, sq=.10 * pulse(j, 0, .12))
    [glint(f, P + [0, -.25, 0], 1.25, math.sin(math.pi * tick(q, .06 + .20 * i, .50 + .20 * i)), 60 * q) for i, P in enumerate((W_UL, W_UR, W_LR, W_LL))]; f.focus = 5.0; f.dofk = .5


def bow(a, t=0.0):
    """A big red ribbon with a tag that says NEW."""
    for s in (-1, 1): a.shape(smooth([(0, 0, "c"), (s * .85, -.62), (s * 1.30, -.30), (s * 1.22, .30), (s * .75, .42)]), "#e2281e", .070, shade="#7d0f0a", sa=.6, sdx=.10, sdy=.10, sblur=.08, lite="#ff9a8a", la=.8); a.shape(smooth([(0, .05, "c"), (s * .35, .45), (s * .72, 1.35, "c"), (s * .42, 1.22, "c"), (s * .20, 1.42, "c"), (s * .02, .5)]), "#e2281e", .064, shade="#7d0f0a", sa=.6); a.line([(s * .25, -.10), (s * .80, -.18)], .05, "#7d0f0a")
    a.shape(oval(0, 0, .27, .25), "#ff4a3a", .064, shade="#7d0f0a", sa=.6)
    with a.at(0, .15, 8 * math.sin(5 * t)): a.line([(0, .1), (.05, .75)], .04, taper=None); a.shape(op_sub(poly([(-.50, .95), (.05, .62), (.60, .95), (.60, 1.72), (-.50, 1.72)]), oval(.05, .82, .06)), "#fffaf0", .052, shade="#d8c8a4", sa=.4); a.text("NEW", .05, 1.52, .52, "#d8261c")


@act("02b")
def s02b(f):
    """Brand-new, ribbon and all; far behind, the boss comes in through the gate."""
    q = f.q; s = math.sin(2 * math.pi * 2.0 * q); f.draw(lambda a: bow(a, f.t), 0.0, dp("02b", 770, 1010, 9.0) , size=.40 * back(q, -.05, .22), zf=1.4, noshadow=True)
    pos = gp("02b", 330, 1640); f.card("hero", pos, zf=.5, lean=-4, ht=-5 + 3 * s, mouth="smile", eyes="happy" if q > .5 else "drop", hl=(-1.0, 2.1), hr=(1.55, .95 + .10 * s), pr=cloth, sr="open", rr=-40, look=.6)
    k = f.u; boss(f, lerp(gp("02b", 120, 1205), gp("02b", 190, 1240), k), ink=0, walk=q * 1.9, face=1, lid=.5, mouth="flat", browA=.6, hl=(-.9, 2.0), hr=(.9, 2.0)); f.focus = 5.5; f.dofk = .5


def clipl(n=0): return held(lambda a: clip(a, n=n), .35, 0, 1.05)


@act("03")
def s03(f):
    """The boss walks in with his nose in his papers and looks up."""
    q = f.q; k = out(q, 0, .74, 1.4); pos = lerp(gp("03", -120, 1560), gp("03", 560, 1690), k); see = ss(q, .66, .80); drop = tick(q, .82, 1.3)
    boss(f, pos, ink=0, lift=.13 * max(0, math.sin(math.pi * tick(q, .74, 1.0))), walk=None if q > .74 else q * 2.4, face=1, lean=lerp(5, -8, see), browA=.8 * (1 - see), mouth="flat", eyes="drop" if q < .68 else "wide", lid=.45, look=lerp(-.2, .9, see), looky=lerp(.8, -.1, see), hl=(-.35, 1.95) if see < .5 else (-1.55, 1.45), pl=clipl(2) if drop <= 0 else None, sl="open" if see > .5 else "fist", rl=-100, hr=(lerp(.6, 1.6, see), lerp(1.75, 1.3, see)), sr="open", rr=lerp(-150, -60, see), front="lr", hat=1 + .32 * pulse(q, .84, .10), browL=.18 * see, browR=.18 * see, over=lambda a, p: mouth_pen(a, p, s=.95))
    if drop > 0: P = pos + np.array([-.45, -.25, 1.15 - .2 - 1.1 * drop ** 2]); f.draw(lambda a: turn(a, 0, 0, -160 * drop, clip), 0.0, P, size=.31, zf=.4)
    f.focus = 5.2; f.dofk = .8


@act("04")
def s04(f):
    """Snap."""
    q = f.q; snap = f.w(1, 9) - f.s.t0; pos = np.array([-3.92, -2.55, 0]); z = q - snap; k = 1 if z > 0 else 0; tr = .02 * math.sin(60 * q) * tick(q, .2, snap) * (1 - k)

    def over(a, p):
        if not k: mouth_pen(a, p, s=1.05)
        else:
            u = z / .55
            with a.at(p["hx"], p["hy"] + .6):
                if u < 1:
                    for s in (-1, 1):
                        with a.at(-.10 + s * (.35 + 1.5 * u), .20 - 1.0 * u + 3.4 * u * u, s * (15 + 420 * u), 1.05, 1.05): C7.pen(a, s)
                if z < .45:
                    with a.at(-.08, .25): C7.ink_splash(a, z / .45, 11)
    boss(f, pos, ink=k * (.4 + .6 * tick(z, 0, .5)), zf=.6, hx=tr, hy=-.06 * pulse(z, 0, .06), eyes="wide" if q < snap - .30 else ("squint" if z < .22 else "drop"), lid=.10, look=.9, looky=-.1, mouth="grit" if z < .22 else "yell", open=.45, browA=1.0 if q > snap - .30 else 0, browL=.16 * (q < snap - .3), browR=.16 * (q < snap - .3), flush=.75 * ss(q, snap - .4, snap + .3), vein=ss(z, .1, .3), hat=1 + .30 * pulse(z, .06, .08), hl=(-1.45, 1.9), hr=(1.45, 1.9), sl="open" if k else "fist", sr="open" if k else "fist", rl=-120, rr=-60, over=over, sq=.04 * pulse(z, .04, .06), steam=.6 * ss(z, .2, .5))
    if k: x, y, _ = px(f, f.at("boss", pos, (-.10, .80))); f.front.append(rays(f, x, y, 130, 330, 16, "#ffffff", .95 * math.exp(-9 * z), 13, 5))
    f.shake = .9 * math.exp(-9 * max(0, z)) * k; f.focus = 2.5; f.dofk = 1.1


@act("05")
def s05(f):
    """Is that a rocket or ..."""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 3.1 * q); pos = gp("05", 380, 1760); arm = back(q, 0, .16)
    boss(f, pos, lean=5 + 3 * v, ht=4 * v - 1.5 * j, mouth="yell", open=.25 + .75 * v, flush=.55 + .35 * v, browA=1.0, lid=.2, look=.8, looky=-.3, vein=ss(q, .2, .4), hr=(lerp(1.2, 1.95, arm), lerp(2.2, .55, arm) - .12 * j), sr="point", rr=-22 + 5 * j, hl=(-1.55, 1.25 + .25 * j), sl="fist", sq=.03 * v, hat=1 + .07 * v, steam=.5 * ss(q, .3, .6), front="r"); M.shaft(f, .4); f.focus = 3.6; f.shake = .10 * v


@act("06")
def s06(f):
    """... breakfast?"""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 4.0 * q); up = back(q, 0, .18); pos = gp("06", 285, 2120); hand = lambda s: (lambda a, r, sd: turn(a, 0, 0, 90 * s, lambda b: C7.pen(b, s)))
    boss(f, pos, zf=1.0, lift=.05 * abs(j) * v, lean=3 * j, ht=-3 * j, mouth="yell", open=.30 + .70 * v, flush=1.0, browA=1.0, eyes="wide" if q > .35 else "drop", look=.5, looky=-.6, vein=1, hl=(lerp(-1.2, -1.55, up), lerp(1.9, -.15, up) + .10 * j), hr=(lerp(1.2, 1.65, up), lerp(1.9, -.25, up) - .10 * j), pl=hand(-1), pr=hand(1), sl="fist", sr="fist", rl=-100, rr=-80, sq=.04 * v, hat=1 + .30 * pulse(q, .16, .10), steam=1.0, front="lr")
    hero(f, gp("06", 860, 1985), zf=.9, lean=-3, ht=-4, mouth="o", open=.1, lid=.45 + .5 * blink(q, .5), look=-.8, hl=(-.95, 2.1), hr=(1.0, 2.1), over=gum(f, .10 + .40 * ss(q, 0, .95))); f.focus = 3.6; f.shake = .16 * v


@act("07")
def s07(f):
    """The company on the beach; out there, the ship."""
    q = f.q; s = math.sin(2 * math.pi * 2.2 * q); olds(f, [("bun", gp("07", 375, 1590)), ("beard", gp("07", 555, 1620)), ("laugher", gp("07", 735, 1590))], each=dict(laugher=dict(ht=3 * s), beard=dict(lid=.5)), look=0)
    boss(f, gp("07", 215, 1830), lean=-3 + 2 * s, ht=2 * s, mouth="grin", eyes="happy", browA=0, hl=(-.95, 2.15), hr=(1.70, .55 + .08 * s), sr="open", rr=-35, front="r"); hero(f, gp("07", 900, 1850), zf=.6, lean=3, ht=4, mouth="smirk", lid=.42 + .6 * blink(q, .5), look=-.7, hl=(-.95, 2.1), hr=(1.0, 2.1)); f.focus = 5.0; f.dofk = .4


@act("08")
def s08(f):
    """He lands a toy rocket on a toy ship, over and over."""
    q = f.q; Z = .87; P = np.array([-7.16, .80, Z]); down = ss(q, .15, .85); hop = .05 * math.exp(-8 * max(0, q - .85)) * abs(math.sin(24 * (q - .85))) if q > .85 else 0; T_ = P + np.array([.0, -.02, .11 + .50 * (1 - down) + hop]); f.draw(lambda a: C7.toy_ship(a, 2.7), .42, P, size=.25, zf=.3, contact=True); f.draw(lambda a: C7.toy(a, 1.9), 0.0, T_, size=.25, zf=.4, tilt=4 * math.sin(9 * q) * (1 - down), noshadow=True)
    pb = dp("08", 285, 900, 3.0) * [1, 1, 0]; h = f.local("boss", pb, T_ + np.array([-.07, 0, .34])); boss(f, pb, zf=.3, lean=6, ht=8 * (1 - down), mouth="grin" if q > .8 else "o", open=.3, eyes="happy" if q > .85 else "drop", lid=.2, look=.7, looky=lerp(-.6, .7, down), browA=0, hr=h, sr="fist", rr=60, hl=(-1.3, 1.9), front="r")
    hero(f, dp("08", 930, 900, 3.6) * [1, 1, 0], zf=.3, lean=-3, ht=-5, mouth="smirk", lid=.40 + .6 * blink(q, .6), look=-.8, looky=.5, hl=(-.95, 2.1), hr=(1.0, 2.1))
    if q > .85: x, y, _ = px(f, P + [0, 0, .2]); f.front.append(rays(f, x, y, 90, 190, 12, "#fff4c8", .9 * math.exp(-6 * (q - .85)), 9, 3))
    f.focus = 2.4; f.dofk = 1.0


@act("09")
def s09(f):
    """The ship on the map is a dot. (Actual size.)"""
    q = f.q; D0 = dp("09", 728, 1012, 3.7); k = back(q, .12, .50, 1.2); L0 = lerp(dp("09", 1060, 1560, 2.5), dp("09", 728, 1012, 2.5), k); pb = gp("09", 215, 2010); h = f.local("boss", pb, dp("09", 560, 1110, 2.55)); j = .05 * math.sin(2 * math.pi * 3 * q)
    boss(f, pb, zf=.4, lean=5, mouth="grin", lid=.3, look=.9, looky=-.2, browA=.2, hr=(h[0] + j, h[1]), sr="point", rr=-18, hl=(-1.3, 2.1), front="r")

    def lens(a):
        a.c.save(); a.c.rotate(34)
        with a.clip(oval(0, 0, .62)): a.fill(oval(0, 0, .7), "#bfe6f2"); a.c.save(); a.fill(rrect(-.7, .10, 1.4, .6, 0), "#3fa6c4"); a.c.translate(0, -.05); a.c.scale(.43, .43); C7.toy_ship(a, 2.45); a.c.restore()
        a.c.restore()
        C7.magnifier(a, .62)
        with a.at(1.12, 1.12, 45): rig.fist(a, 0, 0, 200, 1, 1.0)
    f.draw(lens, 0.0, L0, size=.31, zf=.5, noshadow=True, tilt=-34); f.focus = 3.4; f.dofk = .5


SPL = np.array([23.0, -52.0, SEA])


@act("10")
def s10(f):
    """Another one into the sea; the boss ticks it off."""
    q = f.q; t0 = f.s.t0 + .50 * f.d; [splash(f, SPL, t0 + .03 * i, v_, 420, (.12, .50), 4 + i, 3.0 + .8 * i, (.7, 1.9), 0 if i else 16.0, (.05, 0, 1)) for i, v_ in enumerate((9.0, 17.0, 26.0, 36.0))]; splash(f, SPL, t0 + .10, 46.0, 420, (.10, .42), 9, 2.8, (.8, 1.8), 0, (0, 0, 1))
    tk = tick(q, .62, .74); pos = gp("10", 345, 1690); pen_ = lambda a, r, s: turn(a, 0, -.02, -55, lambda b: (b.c.translate(.35, 0), C7.pen(b, 1)))
    boss(f, pos, zf=.6, lean=3, ht=6 - 5 * tk, mouth="flat", lid=.55, look=-.2, looky=.7, browA=.3, hl=(-.62, 1.75), pl=held(lambda a: clip(a, 1.15, 1.5, 3 if q > .72 else 2), .30, -4), hr=(lerp(.55, .05, 0) - .30 * tk + .12, 1.70 - .10 * math.sin(math.pi * tk)), pr=pen_, sr="fist", rr=-120, front="lr"); f.shake = .35 * math.exp(-5 * max(0, q - .5 * f.d)) * (q > .5 * f.d); f.focus = 6.0; f.dofk = .4


def nodump(a):
    a.shape(rrect(-.09, .1, .18, 2.6, .04), "#8a7a5a", .06, shade="#3a3020", sa=.6); b = rrect(-1.35, -1.05, 2.7, 1.55, .10); a.shape(b, "#f2efe0", .07, shade="#8a9a8a", sa=.5, sdx=.10, sdy=.12, sblur=.08); a.ink(rrect(-1.22, -.92, 2.44, 1.29, .06), .05, "#c8261c", bias=0); a.text("NO", 0, -.28, .62, "#c8261c"); a.text("DUMPING", 0, .22, .46, "#c8261c")


@act("11")
def s11(f):
    """Where rockets go."""
    q = f.q; f.amb = (.42, .66, .78); f.clear = 2.4; f.lift = .15; f.fogk = 1.2; c = f.thing("sS"); f.lamps = [Lamp_((-3, -6, 9), (.25, .55, -1), 34, 3.4)]
    f.draw(nodump, 2.7, gp("11", 300, 1660), size=.46, zf=.4, tilt=-7); tail = MO.world(c, (0, 0, 14.0)); bubbles(f, lambda t: MO.world([k for k in MO.things("11", max(f.s.t0, t)) if k["k"] == "sS"][0], (0, 0, 8.0)), 46, 1.5, 3, 1.1, (.03, .16), 1.9); bubbles(f, lambda t: MO.world([k for k in MO.things("11", max(f.s.t0, t)) if k["k"] == "sS"][0], (0, 0, 13.0)), 30, 1.2, 8, .8, (.03, .12), 1.6); f.snow = .9; f.focus = 10


def Lamp_(p, d, deg, pw): return M6.Lamp(p, d, deg, pw, (.75, .95, 1.0), 16.0, .55)


def rod_(f, A, B, C_):
    """Fishing rod from A to its tip B, line down to C."""
    def fn(D, z):
        l = X.Lay(f.cam); P = [px(f, p) for p in (A, B, C_)]; k = f.k; p = skia.Path(); p.moveTo(P[0][0] * k, P[0][1] * k); p.quadTo((P[0][0] * .45 + P[1][0] * .55) * k, (min(P[0][1], P[1][1]) + .15 * abs(P[0][1] - P[1][1]) - 40) * k, P[1][0] * k, P[1][1] * k); l.c.drawPath(p, X.paint(X.rgb(INK), 1, 15 * k)); l.c.drawPath(p, X.paint(X.rgb("#b8763a"), 1, 8 * k)); q = skia.Path(); q.moveTo(P[1][0] * k, P[1][1] * k); q.lineTo(P[2][0] * k, P[2][1] * k); l.c.drawPath(q, X.paint((1, 1, 1), .9, 2.6 * k)); rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.front.append(fn)


def fish(a, t=0.0):
    b = smooth([(-.62, 0), (-.30, -.30), (.25, -.26), (.60, -.02), (.25, .24), (-.30, .28)]); a.shape(poly([(.50, 0), (.95, -.32), (.86, .02), (.95, .34)]), "#ff9a3c", .05); a.shape(b, "#ffb84a", .054, shade="#c8601c", sa=.6, lite="#fff0b0", la=.8); a.shape(oval(-.34, -.06, .10), "#ffffff", .034); a.fill(oval(-.36, -.06, .045), INK); a.line([(-.60, .06), (-.46, .10)], .04)


@act("12")
def s12(f):
    """He only wanted one fish."""
    q = f.q; hit = f.s.t0 + .10; S_ = np.array([9.6, -29.0, SEA]); splash(f, S_, hit, 13.0, 620, (.05, .22), 6, 3.4, (.6, 1.4), 7.0, (0, .10, 1)); pos = gp("12", 500, 1680); wet = q > .62; splash(f, pos + np.array([0, .1, 1.6]), hit + .48, 3.2, 260, (.010, .045), 8, 2.4, (.3, .7), 0, (0, .3, .4)); drip = lambda a, p=None: None
    h = (.85, 1.75); j = .05 * math.sin(40 * q) * math.exp(-5 * max(0, q - .55)) * (q > .5)

    def man(a):
        C7.fisher(a, f.t, .5, {1: h, -1: (.35, 2.0)}, m="flat" if q < .1 or wet else "o", shock=(1.0 if .12 < q < .62 else 0), tilt=-3 + 60 * j)
        if wet:
            for i, (x, y) in enumerate(((-1.0, .0), (.95, -.1), (-.5, 1.6), (.5, 2.0), (0, 1.1))): u = (f.t * 2.2 + .31 * i) % 1; a.shape(oval(x, y + .9 * u * u, .075, .11), "#8fdcff", .030)
            with a.at(.10, -1.55 - .02 * abs(math.sin(30 * q)), 12 * math.sin(30 * q)): fish(a)
    f.draw(man, 4.9, pos, size=HR, zf=.5, contact=True); A = f.at(4.9, pos, h); rod_(f, A, A + np.array([-1.55, -.5, .62 + .1 * math.sin(20 * q) * math.exp(-3 * q)]), A + np.array([-1.62, -1.6, -2.4])); f.shake = .5 * math.exp(-5 * max(0, q - .1)) * (q > .1); f.focus = 4.5; f.dofk = .5


# ------------------------------------------------------------------ he pays for it
def tag(a, two, x=0.0, y=1.92, col="#2f7fc8"):
    b = rrect(x - .74, y - .40, 1.48, .92, .09); a.shape(b, "#ffffff", .052, shade="#b8c4d8", sa=.5, sdx=.05, sdy=.06, sblur=.04); a.fill(rrect(x - .70, y - .36, 1.40, .30, .06), col); a.text("SINCE", x, y - .11, .24, "#ffffff"); a.text(two, x, y + .43, .46 if len(two) < 5 else .40, "#1c1c22")


@act("13")
def s13(f):
    """Three who have been here for ever, and one since Monday."""
    q = f.q; Y = -6.75; s = math.sin(2 * math.pi * .9 * q); pop = back(q, .10, .42); S_ = HR * 1.02; look = lambda t0: .9 * ss(q, t0, t0 + .12)
    for i, (n, x, yr, side) in enumerate((("bun", -1.14, "1961", 1), ("beard", -.48, "1958", 1), ("laugher", .84, "1964", -1))):
        foot = {"bun": (0, 1.95), "beard": (0, 2.15), "laugher": (0, 1.72)}[n]; f.card(n, (x + .10, Y + (.10 if n == "beard" else 0), 0), size=S_, zf=.5, look=side * look(.55 + .12 * i), ht=side * 4 * ss(q, .55 + .12 * i, .75 + .12 * i) + s, lid=.45, hl=(-.95, 2.55), hr=(.95, 2.55), over=lambda a, p, yr=yr, fy=foot[1]: tag(a, yr, 0, fy, "#8a5a32"), **(dict(plans=False) if n == "bun" else {}))
    pos = np.array([.24, Y - .22, 0]); r = .12 + .42 * ss(q, .75, 1.95); hero(f, pos, size=S_, zf=.5, lift=.0, sq=.12 * (1 - pop), lean=2 * s, ht=3 * s, mouth="grin" if q < .72 else "o", open=.1, eyes="drop", lid=lerp(.12, .42, ss(q, .7, .9)) + .5 * blink(q, 1.2), hl=(-1.0, 2.35), hr=(1.0, 2.35), over=lambda a, p: (tag(a, "MONDAY", 0, 1.88, "#e2483a"), gum(f, r)(a, p) if q > .75 else None)); f.focus = 4.2; f.dofk = .6


BP0, BP1 = np.array([-5.15, -1.1, 0]), np.array([-4.22, -4.55, 0])                                # the bill runs from the boss to the lens
_bill = None


def bill_img():
    global _bill
    if _bill is None:
        def fn(a):
            a.fill(rrect(-.5, -5, 1, 10, 0), "#fffaf0"); [a.line([(s * .47, -5), (s * .47, 5)], .012, "#d8c8a4", taper=None) for s in (-1, 1)]
            for i in range(18):
                y = -4.75 + .56 * i
                if i == 0: a.text("BILL", 0, y + .10, .30, "#b01a12"); continue
                n = ("1 ROCKET", "4 ENGINES", "FUEL", "MORE FUEL", "1 SHIP", "PAINT", "BOLTS", "1 PEN")[(i - 1) % 8]; a.text(n, 0, y + .10, .175, "#1c1c22"); a.line([(-.36, y + .22), (.36, y + .22)], .014, "#b8ab90", taper=None)
        _bill = pic(1, 10, fn, 150)
    return _bill


@act("14")
def s14(f):
    """The bill, all of it."""
    q = f.q; k = tick(q, .10, .95); k = k * k * (3 - 2 * k) * .55 + .45 * k; d = BP1 - BP0; L_ = np.linalg.norm(d); d = d / L_; r = np.array([-d[1], d[0], 0]); w = .36; E = BP0 + d * L_ * max(.03, k); hand = BP0 + np.array([.0, .0, 1.05]); n = 24; pts = []
    for i in range(n):
        u = i / (n - 1) * L_ * k; b = max(0, 1 - u / .75); pts.append(BP0 + d * u + np.array([0, 0, .015 + 1.02 * b ** 2.2]))
    P = np.array([[p + r * w, p - r * w] for p in pts]); U = np.array([[[0, .1 * i / (n - 1) * L_ * k / .72], [1, .1 * i / (n - 1) * L_ * k / .72]] for i in range(n)]); U[..., 1] = np.minimum(U[..., 1], 1); P = P[:, ::-1]; f.front.append(FX.sheet(f, bill_img(), P, U, slack=1.5, edge=("#2a2024", .012), light=np.array([[.86 + .14 * math.sin(i * .9)] * 2 for i in range(n)])))
    pb = BP0 + np.array([0, .16, 0]); hs = [f.local("boss", pb, hand + s * r * (-.33)) for s in (-1, 1)]; hs.sort(); boss(f, pb, zf=.2, lean=-3, ht=3 * math.sin(9 * q), mouth="grin", lid=.3, browA=.7, look=.3, looky=.3, hl=hs[0], hr=hs[1], sl="fist", sr="fist", rl=-90, rr=-90, front="lr")
    R_ = .26 - .10 * k; f.draw(lambda a: (a.shape(rrect(-w / R_, -1, 2 * w / R_, 2, .1), "#fffaf0", .10, shade="#b8a884", sa=.7, sdx=.05, sdy=.5, sblur=.3), [a.line([(-w / R_ + .1, y), (w / R_ - .1, y)], .06, "#d8c8a4", taper=None) for y in (((q * 6 + i * .5) % 2) - 1 for i in range(4))]), 0.0, E + np.array([0, 0, R_]), size=R_, zf=.4, noshadow=False)
    ph = gp("14", 910, 1590); hero(f, ph, zf=.6, lean=2 + 4 * k, ht=-4, mouth="flat", lid=.2, look=-.8, looky=lerp(-.2, .7, k), browL=.12 * k, browR=.12 * k, hl=(-.95, 2.1), hr=(.95, 2.1), sweat=tick(q, .4, 1.2)); f.focus = 5.0; f.dofk = .35


@act("15")
def s15(f):
    """612 years."""
    q = f.q; k = back(q, .02, .32); pos = dp("15", 250, 900, 2.75) * [1, 1, 0]; P = f.at("hero", pos, (2.18, 1.70)); s = math.sin(2 * math.pi * 1.4 * q); hero(f, pos, zf=.4, lean=-3, ht=-5, mouth="flat", lid=.42 + .55 * blink(q, .55, .75), look=.9, looky=.2, hr=(1.55, 2.42), sr="open", rr=-80, hl=(-.95, 2.15), front="r", sweat=tick(q, .3, 1.2))
    f.draw(lambda a: C7.calc(a), 0.0, P + np.array([0, -.05, .06 - .5 * (1 - k)]), size=.31 * .80, zf=.6, tilt=4 + 2 * s, noshadow=True); boss(f, dp("15", 800, 900, 3.5) * [1, 1, 0], zf=.4, lean=-3, ht=4 + 3 * math.sin(2 * math.pi * 3 * q), mouth="grin", eyes="happy" if q > .5 else "drop", browA=.5, look=-.8, looky=.5, hl=(-1.35, 1.6), hr=(1.35, 1.6), sl="open", sr="open", rl=-150, rr=-30); x, y, _ = px(f, P); f.front.append(rays(f, x, y - 120, 260, 360, 18, "#fff4c8", .8 * math.exp(-4 * abs(q - .3)), 10, 6)); f.focus = 2.2; f.dofk = 1.0


@act("16")
def s16(f):
    """The boss pulls. He chews."""
    q = f.q; st = math.sin(2 * math.pi * 2.3 * q); G1, G2 = np.array([-1.98, -1.22, 1.06]), np.array([-2.24, -1.22, .74]); pos = np.array([-2.86, -1.45, 0]); h1, h2 = f.local("boss", pos, G1), f.local("boss", pos, G2)
    boss(f, pos, zf=.8, lean=-17 - 4 * st, ht=-6 * st, mouth="grit", eyes="squint" if st > 0 else "drop", flush=.65 + .25 * st, browA=1, vein=1, look=.8, hl=h1, hr=h2, sl="fist", sr="fist", rl=0, rr=0, front="lr", steam=.5 * max(0, st), hat=1 + .06 * max(0, st)); r = .10 + .42 * ss(q, .1, 1.2)
    hero(f, gp("16", 905, 1700), zf=.6, lean=4, ht=5, mouth="o", open=.1, lid=.46 + .5 * blink(q, .7), look=-.8, hl=(.42, 1.78), hr=(-.42, 1.98), sl="fist", sr="fist", rl=8, rr=188, front="lr", over=gum(f, r)); f.shake = .10 * abs(st); f.focus = 3.7; f.dofk = .6


@act("17")
def s17(f):
    """Pop, and off he flies."""
    q = f.q; go = .46; z = q - go; G1, G2 = np.array([-1.98, -1.22, 1.06]), np.array([-2.24, -1.22, .74]); pos = np.array([-2.86, -1.45, 0]); st = math.sin(2 * math.pi * 4 * q)
    if z < 0: h1, h2 = f.local("boss", pos, G1), f.local("boss", pos, G2); boss(f, pos, zf=.8, lean=-20 - 5 * st, mouth="grit", eyes="squint", flush=1, vein=1, browA=1, hl=h1, hr=h2, rl=0, rr=0, front="lr", steam=1)
    else: u = min(1.0, z / .52); boss(f, pos + np.array([.10 * u, -.35 * u, 0]), lift=max(0, 1.7 * u * (1.0 - u)) + .10, zf=.8, tilt=-66 * out(u, 0, 1, 2), noshadow=False, mouth="yell", open=.9, eyes="wide", flush=.6, hl=(-1.7, .4), hr=(1.8, .5), sl="open", sr="open", rl=-140, rr=-40, hat=1 + 1.1 * min(1, u * 1.4), browL=.2, browR=.2)
    if z > 0: x, y, _ = px(f, (G1 + G2) / 2); f.front.append(rays(f, x, y, 70, 210, 15, "#ffffff", .95 * math.exp(-6 * z), 12, 4)); glint(f, W_LL + [-.1, -.35, .5], 1.0, math.sin(math.pi * tick(z, .12, .55)), 60 * q)
    f.shake = .7 * math.exp(-8 * max(0, z)) * (z > 0); f.focus = 3.4; f.dofk = .6


@act("18")
def s18(f):
    """Smooth and shiny; not even the bird can hold on."""
    q = f.q; s = math.sin(2 * math.pi * 2.4 * q); S_ = HR
    for i, (n, x, y, hx) in enumerate((("laugher", -1.80, -1.75, .55), ("bun", -1.80, .4, .5), ("beard", -1.80, 3.0, .45))): f.card(n, (x, y, 0), size=S_, zf=.4, look=.5, ht=3 * s, lean=2, mouth="smile", hr=(1.35, .62 + .32 * s * (1 if i % 2 else -1)), pr=cloth, sr="open", rr=-50, hl=(-.95, 2.35), **(dict(plans=False) if n == "bun" else {}))
    a0 = lerp(100, 178, inn(q, .45, 1.05, 2.0)); fall = max(0, q - 1.05); th = math.radians(a0); bp = np.array([1.24 * math.cos(th), -1.55 + .15 * q, 2.15 + 1.24 * math.sin(th) + .05 - 4.9 * fall * fall]) + np.array([-.7 * fall, 0, 0]); land = 1 - tick(q, .0, .28)
    if fall < .62: bird(f, bp + np.array([-1.2 * land, 0, 1.0 * land]), .22, tilt=-(a0 - 95) * .55 - 160 * fall, zf=.5, noshadow=True)
    [glint(f, P, 1.3, math.sin(math.pi * tick(q, t0, t0 + .5)), 50 * q) for P, t0 in (((-.9, -2.6, 2.9), .30), ((-1.0, 1.8, 2.9), .75), ((-.8, -4.2, 2.8), 1.2))]; M.shaft(f, .5); f.focus = 5.0; f.dofk = .5


_ph = {}


def photo(k):
    """The same three men, the same smile: 1958, 1979, 2001."""
    if k not in _ph:
        yr, sep, fade, sky_, gr = ((("1958", 1.0, .10, "#d8d2c0", "#a89c80"), ("1979", .55, .22, "#8fc4d8", "#c8a860"), ("2001", .12, .06, "#6fb4e8", "#8fae5a")))[k]

        def fn(a):
            a.fill(rrect(-3.4, -2.6, 6.8, 5.2, 0), sky_); a.fill(rrect(-3.4, 1.25, 6.8, 2, 0), gr); [a.fill(oval(x, y, r_, r_ * .4), "#ffffff", .7) for x, y, r_ in ((-2.2, -1.8, .7), (1.9, -2.0, .9))]
            with a.at(0, 1.62, 0, 1.0, 1.0): C7.toy(a, 3.7)
            for n, x, sc in (("bun", -2.15, .72), ("beard", -.98, .72), ("laugher", 1.55, .74)):
                with a.at(x, 2.05 - rig.FOOT[n] * sc, 0, sc, sc): rig.painter(n, rig.pose(n, mouth="smile", hl=(-.95, 2.5), hr=(.95, 2.5), **(dict(plans=False) if n == "bun" else {})))(a)
        im = shade2d(pic(6.8, 5.2, fn, 120), sep, fade)

        def fr(a):
            a.fill(rrect(-3.95, -3.05, 8.0, 6.6, .1), "#000000", .28, blur=.18); a.shape(rrect(-4.0, -3.2, 8.0, 6.4, .08), ("#7a4a24", "#4a3a34", "#c89a3c")[k], .09, shade="#2a1408", sa=.5, sdx=.12, sdy=.14, sblur=.10, lite="#ffe0b0", la=.5); a.fill(rrect(-3.7, -2.9, 7.4, 5.8, .02), "#fbf6e8"); a.c.drawImageRect(im, skia.Rect.MakeXYWH(-3.4, -2.6, 6.8, 5.2), skia.SamplingOptions(skia.CubicResampler.Mitchell())); a.ink(rrect(-3.4, -2.6, 6.8, 5.2, .0), .05, a=.8); a.shape(rrect(-1.05, 2.42, 2.1, .72, .06), "#e8c86a", .05, shade="#8a6a1c", sa=.5); a.text(yr, 0, 3.02, .62, "#2a1c10")
        _ph[k] = pic(8.6, 7.2, fr, 110)
    return _ph[k]


@act("19")
def s19(f):
    """1958, 1979, 2001, today."""
    q = f.q; X0 = -10.38
    for k, (x, y, w) in enumerate(((300, 640, 1.18), (790, 520, 1.18), (770, 1060, 1.18))): P = dp("19", x, y, 1.0); P = f.cam.loc * 0 + np.array([X0, *(plan.S["19"].pose(.5)[0] + (P - plan.S["19"].pose(.5)[0]) * ((X0 - plan.S["19"].pose(.5)[0][0]) / (P[0] - plan.S["19"].pose(.5)[0][0])))[1:]]); e = back(q, -.02 + .14 * k, .20 + .14 * k); panel(f, photo(k), P, (0, 1, 0), (0, 0, 1), w * max(.01, e), w * 7.2 / 8.6 * max(.01, e), "back")
    u = back(q, .55, .85, 1.2); s = math.sin(2 * math.pi * 1.2 * q); S_ = .27
    for n, xx in (("bun", 230), ("beard", 520), ("laugher", 850)): pos = dp("19", xx, 1560, 2.75) - np.array([0, 0, rig.FOOT[n] * S_]); f.card(n, pos, size=S_, zf=.4, lift=-1.0 * (1 - u), mouth="smile", ht=1.5 * s, hl=(-.95, 2.5), hr=(.95, 2.5), noshadow=True, **(dict(plans=False) if n == "bun" else {}))
    f.focus = 2.6; f.dofk = .35
    if q > .85: f.back.append(lambda D, z: np.clip(D + .9 * math.exp(-11 * (q - .85)), 0, 1))


try: import act6b                                                        # noqa: the second half registers itself
except ModuleNotFoundError as e:
    if "act6b" not in str(e): raise
