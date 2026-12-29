"""What everybody does in the rocket film, pictures 20 to 50: fame, the big day, the flight, the landing and the diner."""
from kit6 import *
import act6
act, bird, wrench, boss, hero, olds, gum, clip, held, tag = (getattr(act6, k) for k in "act bird wrench boss hero olds gum clip held tag".split())
from cdim import *


# ------------------------------------------------------------------ fame
def paper(a, w=1.15, h=1.5):
    im = FX.img("r_paper0"); a.shape(rrect(-w / 2, -h / 2, w, h, .02), "#fffaf0", .05); a.c.drawImageRect(im, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); a.ink(rrect(-w / 2, -h / 2, w, h, .02), .05)


@act("20")
def s20(f):
    """The three smooth ones, front page, flashes from everywhere."""
    q = f.q; s = math.sin(2 * math.pi * 1.8 * q); up = back(q, .05, .35)
    olds(f, [("bun", gp("20", 215, 1650)), ("laugher", gp("20", 545, 1730)), ("beard", gp("20", 880, 1660))], each=dict(bun=dict(hl=(-.95, 2.2), hr=(1.1, lerp(2.1, .9, up)), sr="open", rr=-60, ht=3 * s), beard=dict(hl=(-1.1, lerp(2.1, .8, up)), hr=(.95, 2.3), sl="thumb", ht=-3 * s, lid=.42), laugher=dict(hl=(-.85, lerp(2.0, .62, up)), hr=(.85, lerp(2.0, .62, up)), front="lr", ht=2 * s, over=None)), mouth="grin")
    P = f.at("laugher", gp("20", 545, 1730), (0, 1.75)); f.draw(lambda a: paper(a, 1.55, 1.95), 0.0, P + nrm(f.cam.loc - P) * .12, size=HR, zf=.6, tilt=2 * s, noshadow=True)
    for t0, x, y in ((.18, 120, 700), (.62, 960, 620), (1.02, 420, 560), (1.30, 800, 760)):
        k = pulse(q, t0, .05)
        if k > .02: P_ = dp("20", x, y, 3.0); f.front.append(lambda D, z, P_=P_, k=k: X.screen(D, X.flash(f.cam, P_, 1.1, (1, 1, 1), 1.0 * k) + X.glint(f.cam, P_, .9, k, 20), .3, 10))
    f.focus = 4.2; f.dofk = .5; f.evb = f.evb + .25 * sum(pulse(q, t, .04) for t in (.18, .62, 1.02, 1.30))


_menu = {}
B_R = math.radians(-14.0)


def on_board(x, y, z=0.0):
    """Point of the blackboard: x right, y up from its foot, metres (it leans 9 degrees and stands turned by -14)."""
    b = math.radians(-9.0); yy = -.018 - .012; zz = y - .92; p = np.array([x, yy * math.cos(b) - zz * math.sin(b) - z, .92 + yy * math.sin(b) + zz * math.cos(b)]); c, s = math.cos(B_R), math.sin(B_R); return np.array([BOARD[0] + c * p[0] - s * p[1], BOARD[1] + s * p[0] + c * p[1], p[2]])


def menu(u, small=False):
    """The blackboard, drawn with chalk: u = how much of it is written."""
    k = int(round(u * 24))
    if k not in _menu:
        def fn(a):
            W = "#f6f3e6"; st = lambda t, x, y, h, c, a0: a.text(t[:max(0, int(round(len(t) * act6.tick(u, a0, a0 + .22))))], x, y, h, c)
            a.text("TODAY", 0, -4.55, .95, "#ffd86a"); a.line([(-2.6, -4.2), (2.6, -4.28)], .07, W, .9)
            st("THE ROCKET", 0, -2.82, 1.42, W, .02); st("1 BANANA, 4 WAFFLES", 0, 2.88, .66, "#ffd86a", .42); st("$4.99", 0, 5.22, 1.10, W, .66)
            g = act6.tick(u, .26, .48)
            if g > 0:
                a.c.save(); a.c.translate(0, -.02); a.c.scale(1.03 * (.6 + .4 * g), 1.03 * (.6 + .4 * g)); C7.dish(a, True); a.c.restore()
        _menu[k] = pic(8.0, 11.2, fn, 60)
    return _menu[k]


def board_pic(f, u, where="back"):
    G = np.linspace(0, 1, 15); P = np.array([[on_board(-.385 + .77 * a, 1.465 - 1.09 * b) for a in G] for b in G]); U = np.array([[(a, b) for a in G] for b in G], float); getattr(f, where).append(FX.sheet(f, menu(u), P, U, slack=.12))


@act("21")
def s21(f):
    """His makes the menu."""
    q = f.q; u = .02 + .26 * f.u; board_pic(f, u); T_ = on_board(-.28 + .56 * act6.tick(u, .02, .24), 1.18, .03); pos = gp("21", 335, 1690); h = f.local(4.9, pos, T_); j = .06 * math.sin(26 * q); chalk = lambda a: a.shape(rrect(-.06, -.32, .12, .34, .03), "#ffffff", .036)
    f.draw(lambda a: C7.waitress(a, f.t, .7, {1: (h[0] + j - .06, h[1] + .28 + j), -1: (-.95, 2.25)}, {1: chalk}, "smile", lid=.2, tilt=3, front=(1,)), 4.9, pos, size=HR, zf=.6, contact=True)
    pb = gp("21", 940, 1900); f.focus = 3.4; f.dofk = .6


@act("21b")
def s21b(f):
    """THE ROCKET. 1 banana, 4 waffles. $4.99"""
    q = f.q; u = min(1, .30 + .78 * f.u); board_pic(f, u); T_ = on_board(.05 + .30 * act6.tick(u, .42, .85), .705 - .26 * act6.tick(u, .6, .8), .03); f.focus = 2.1; f.dofk = .6

    def hand(a): a.shape(rrect(-.06, -.36, .12, .40, .03), "#ffffff", .036); limb = rig.limb; limb(a, [(.12, .20), (.95, 1.15), (2.6, 2.4)], .17); a.shape(capsule(1.0, 1.2, 2.6, 2.45, .26, .26), "#7ad0c4", .05, shade="#2f7f78"); rig.fist(a, .05, .14, 200, 1, 1.0)
    f.draw(hand, 0.0, T_ + np.array([.02, -.04, -.05 + .015 * math.sin(30 * q)]), size=.20, zf=.4, noshadow=True)


@act("22")
def s22(f):
    """The news can't get through the sentence."""
    q = f.q; t = f.t

    def scr(a):
        a.lin(rrect(-3.3, -2.5, 6.6, 5.0, 0), (0, -2.5), (0, 2.5), ["#2f7fc8", "#12386e"], None)
        for i in range(7): a.line([(-3.3 + 1.1 * i, -2.5), (-3.3 + 1.1 * i, 2.5)], .02, "#7fc0f0", .35, taper=None)
        with a.at(1.55, -.95, -8): a.shape(rrect(-1.35, -1.15, 2.7, 2.3, .08), "#ffffff", .06); a.fill(rrect(-1.22, -1.02, 2.44, 2.04, .03), "#8fd0ee"); a.c.save(); a.c.translate(0, .02); a.c.rotate(8 + 25 * math.sin(2 * q)); a.c.scale(.46, .46); C7.dish(a, False); a.c.restore()
        with a.at(-1.05, -1.05, 0, 1.0, 1.0): C7.reader(a, t, tilt=8 * math.sin(6.5 * t) + 4)
        a.shape(rrect(-3.4, 1.02, 6.8, 1.6, 0), "#d8261c", .06); a.fill(rrect(-3.3, 1.08, 1.55, 1.4, 0), "#ffffff"); a.text("NEWS", -2.52, 1.98, .60, "#d8261c"); a.text("BREAKFAST", .72, 2.18, 1.05, "#ffffff")
        for i in range(17): a.line([(-3.3, -2.5 + .3 * i), (3.3, -2.5 + .3 * i)], .03, "#000000", .10, taper=None)
    im = pic(6.6, 5.0, scr, 90); on = 1.0 if q > .06 else .3; panel(f, im, (-.13, -.045, 1.66), (1, 0, 0), (0, 0, 1), .98, .74, "back", alpha=on, slack=.10); f.back.append(lambda D, z: X.screen(D, X.flash(f.cam, (-.13, -.2, 1.66), .9, (.35, .55, .9), .10 + .03 * math.sin(40 * q)))); f.shake = .05 * abs(math.sin(13 * q)); f.focus = 2.6; f.dofk = .5


@act("23")
def s23(f):
    """Twenty chairs, one customer, and him with his model."""
    q = f.q; s = math.sin(2 * math.pi * .8 * q); u = back(q, .75, 1.05); P = np.array([5.05, -8.42, 0]); f.draw(lambda a: C7.syrupman(a, f.t, -.6, {1: (lerp(1.0, .95, u), lerp(2.5, -.55, u)), -1: (-.85, 2.6)}, lid=.42 + .5 * blink(q, .5), m="flat"), 4.9, P + np.array([-.02, .02, -.18]), size=HR, zf=.18, noshadow=True)
    pos = gp("23", 205, 1700); boss(f, gp("23", 860, 1790), zf=.6, lean=3, ht=6, lid=.62, mouth="flat", browA=.2, look=-.9, looky=0, hl=(-.95, 2.1), hr=(1.0, 2.1)) if False else None
    hero(f, pos, zf=.6, lean=-2, ht=-3 + 2 * s, mouth="smile", lid=.30 + .6 * blink(q, 1.2), look=.8, hl=(-.95, 2.1), hr=(1.45, 1.65), sr="open", rr=-80, front="r"); f.draw(lambda a: C7.toy(a, 1.8, True), 0.0, f.at("hero", pos, (1.50, 1.45)), size=HR * .95, zf=.6, tilt=3 * s, noshadow=True); f.focus = 5.5; f.dofk = .4


@act("24")
def s24(f):
    """He means business: slap, a sticker as big as he is."""
    q = f.q; hit = .34; k = back(q, hit - .10, hit + .10, 2.0); w = .05 * math.exp(-8 * max(0, q - hit)) * math.sin(50 * q); im = FX.img("r_label"); ar = im.height() / im.width(); W_ = 2.05
    if q > hit - .10: curved(f, im, (0, 5.05, 2.15), 0.0, 1.215 + .45 * (1 - min(1, k)), W_ * (1 + w), W_ * ar * (1 + w), 181, slack=1.1)
    else: pass
    pos = np.array([-1.95, 2.72, 0]); C_ = np.array([-1.18, 3.75, 1.95]); h = f.local(4.9, pos, C_); s = math.sin(2 * math.pi * 3 * q); f.draw(lambda a: C7.syrupman(a, f.t, .5, {1: (lerp(1.3, h[0], min(1, k)), lerp(1.9, h[1], min(1, k)) + .05 * s), -1: (-.95, 2.55)}, lid=.42 + .5 * blink(q, 1.0), m="flat", tilt=2 * s * (q > .6)), 4.9, pos, size=HR, zf=.8, contact=True)
    hero(f, gp("24", 175, 1700), zf=.6, flip=True, lean=3, ht=4, mouth="flat" if q < .7 else "smirk", lid=.20 if q < .7 else .42, look=-.8, looky=-.2, hl=(-.95, 2.1), hr=(1.0, 2.1), browL=.12 * (q < .7), browR=.12 * (q < .7)); f.shake = .6 * pulse(q, hit + .03, .06); f.focus = 4.4; f.dofk = .5


# ------------------------------------------------------------------ the big day
BZ = np.array([0, 0, BELL - .10])


@act("25")
def s25(f):
    """Up it goes, and so do the hats."""
    q = f.q; c = f.thing("hF"); on = f.s.t0 + .10; k = ss(q, .08, .26); B_ = MO.world(c, BZ); G_ = np.array([PAD[0], PAD[1], 1.6]); flame(f, B_, (0, 0, -1), 8.5 * k + .6 * math.sin(40 * q), 1.05, k, 3); smoke(f, G_, on, 1.9, 120, 1.5, 17, (1.4, 5.2), 2.6, .95, 5, rate=.9); smoke(f, G_, on + .1, 1.6, 70, .6, 8, (1.0, 3.6), 5.0, .9, 8, rate=.9)
    I = [(0, 150, 1790, 0), (4, 420, 1850, 1), (2, 700, 1800, 0), (5, 960, 1860, 0)]
    for i, (kind, x, y, hat) in enumerate(I):
        pos = gp("25", x, y); s = abs(math.sin(2 * math.pi * 1.6 * q + i)); f.draw(lambda a, kind=kind, s=s, i=i, hat=hat: C7.behind(a, kind, f.t, {1: (.95, -.65 - .35 * s), -1: (-.95, -.65 - .35 * s)} if i % 2 == 0 else {1: (.9, 2.2), -1: (-.55, -.15)}, tilt=3 * math.sin(5 * q + i), hat=bool(hat)), 4.9, pos, size=HR, zf=.4, contact=True, lift=.06 * s)
    f.shake = .22 * k; f.focus = 60.0; f.dofk = .5; [glint(f, MO.world(c, P), 4.0, math.sin(math.pi * tick(q, .7, 1.2)), 40 * q) for P in ((-1.6, -1.2, 13.4),)]


@act("26")
def s26(f):
    """The nose flies on, the rest turns round."""
    q = f.q; c = f.thing("hS"); T_ = MO.world(f.thing("hT"), (0, 0, 15.2)); [trail(f, (lambda t, s=s, z=z: MO.world([k for k in MO.things("26", t) if k["k"] == "hS"][0], (1.2 * s, 0, z))), f.s.t0 + .25, .55, 40, (.12, 1.0), .75, 3 + i, .10, (.95, .98, 1.0), (.62, .78, .95), (s * 5.0, 0, z * .12 - 1)) for i, (s, z) in enumerate(((1, 13.9), (-1, 1.2)))]
    if q < .5: f.front.append(rays(f, *px(f, MO.world(c, (0, 0, 15.0)))[:2], 90, 240, 16, "#ffffff", .9 * math.exp(-7 * q), 9, 3))
    flame(f, MO.world(f.thing("hT"), (0, 0, 15.0)), MO.rot(f.thing("hT")) @ np.array([0, 0, -1.0]), 3.4, .50, ss(q, .35, .6), 4); f.shake = .4 * math.exp(-6 * q); f.focus = 20


@act("27")
def s27(f):
    """It's back."""
    q = f.q; look = tick(q, .55, .75); L = [(1, 190, 1640, 0, {1: (1.25, -.75), -1: (-.95, 2.3)}), (3, 800, 1660, 0, {-1: (-1.15, -.80), 1: (.95, 2.3)}), (4, 965, 1770, 1, {1: (.55, -.05), -1: (-.95, 2.3)})]
    for i, (k, x, y, h, H_) in enumerate(L): pos = gp("27", x, y); f.draw(lambda a, k=k, h=h, H_=H_, i=i: C7.behind(a, k, f.t, H_, tilt=(3 if i else -3) + 2 * math.sin(3 * q + i), hat=bool(h)), 4.9, pos, size=HR, zf=.4, contact=True)
    pos = gp("27", 480, 1790); hop = .16 * max(0, math.sin(math.pi * tick(q, .55, .85)))
    if q < .62: f.draw(lambda a: C7.behind(a, 2, f.t, None, long=True), 4.9, pos, size=HR, zf=.4, contact=True)
    else: f.draw(lambda a: C5.guest(a, 2, f.t, 0, {1: (1.35, .10 + .06 * math.sin(20 * q)), -1: (-1.25, .95)}, "o", 3 * math.sin(14 * q), shock=1.0, stand=True), 4.9, pos, size=HR, zf=.4, lift=hop, contact=hop < .02)
    c = f.thing("hS"); trail(f, lambda t: MO.world([k for k in MO.things("27", t) if k["k"] == "hS"][0], (0, 0, 17.0)), f.s.t0 - .6 + .6, 1.3, 26, (1.2, 5.0), .75, 4, .4); x, y, _ = px(f, MO.world(c, (0, 0, 8))); f.front.append(rays(f, x, y, 130, 210, 14, "#fff4c8", .75 * math.exp(-3 * q), 8, 3)); f.focus = 60; f.dofk = .5


# ------------------------------------------------------------------ control room
@act("28")
def s28(f):
    """All green."""
    q = f.q; s = math.sin(2 * math.pi * 2.4 * q); pos = np.array([.62, 2.55, 0]); f.card("beard", np.array([-1.15, 2.45, 0]), zf=.3, contact=False, lean=3, ht=6 + 2 * s, look=.5, looky=.6, lid=.45, mouth="flat", hr=(1.25, 1.95 + .18 * abs(s)), sr="point", rr=60, hl=(-.95, 2.3), front="r"); f.card("laugher", np.array([.30, 2.55, 0]), zf=.3, contact=False, ht=-3 + 2 * s, look=-.5, hl=(-1.55, 1.1), hr=(1.55, 1.1), sl="open", sr="open", rl=-150, rr=-30, mouth="o", eyes="wide"); f.focus = 3.4; f.dofk = .8


@act("29")
def s29(f):
    """Nobody touched anything."""
    q = f.q; up = [back(q, .16 + .12 * i, .36 + .12 * i, 2.4) for i in range(3)]; Y = .55; j = math.sin(2 * math.pi * 1.2 * q)
    for i, (n, x) in enumerate((("bun", -.92), ("beard", 0.0), ("laugher", .92))):
        u = up[i]; f.card(n, (x, Y, .10), zf=.25, contact=False, sq=-.04 * math.sin(math.pi * min(1, u)), eyes="wide", mouth="o" if i != 1 else "flat", open=.2, look=(.8, 0, -.8)[i] if q > .75 else (-.7, .7, .7)[i], ht=(3, 0, -3)[i] * j, hl=(lerp(-.55, -1.35, u), lerp(2.3, .95, u)), hr=(lerp(.55, 1.35, u), lerp(2.3, .95, u)), sl="open", sr="open", rl=lerp(90, -100, u), rr=lerp(90, -80, u), front="lr", sweat=tick(q, .5, 1.3) if i == 1 else 0, **(dict(plans=False) if n == "bun" else {}))
    f.focus = 4.4; f.dofk = .6


@act("30")
def s30(f):
    """He has never been so happy."""
    q = f.q; b = abs(math.sin(2 * math.pi * 1.7 * q)); s = math.sin(2 * math.pi * 1.7 * q); boss(f, np.array([-.05, 2.75, 0]), zf=.35, contact=False, lift=.30 * b, lean=8 * s, ht=-6 * s, mouth="grin", eyes="happy", browA=0, hl=(-1.45, .15 + .3 * b), hr=(1.45, .15 + .3 * b), sl="fist", sr="fist", rl=-110, rr=-70, sq=.08 * max(0, .25 - b) * 4, hat=1 + .22 * b)
    confetti(f, (-.9, 2.6, 1.6), f.s.t0 + .10, 60, 3.6, 3, 2.6, .055); confetti(f, (.9, 2.6, 1.6), f.s.t0 + .55, 60, 3.6, 5, 2.6, .055)
    hero(f, np.array([1.12, 2.95, 0]), zf=.3, contact=False, lean=2, ht=3, mouth="flat", lid=.46 + .5 * blink(q, .9), look=-.7, hl=(-.95, 2.1), hr=(1.0, 2.1)); f.focus = 3.3; f.dofk = .8


@act("31")
def s31(f):
    """See? It's so ugly ..."""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 2.6 * q); boss(f, np.array([.12, 4.95, 0]), zf=.5, lean=3 * j, ht=-3 * j, mouth="yell", open=.2 + .8 * v, eyes="happy" if q > .95 else "drop", lid=.12, browA=.35, hl=(-1.55, 1.05 + .2 * j), hr=(1.55, 1.05 - .2 * j), sl="open", sr="open", rl=-150, rr=-30, hat=1 + .10 * v, sq=.03 * v, front="lr"); f.focus = 2.6; f.shake = .10 * v; f.dofk = .9


@act("31b")
def s31b(f):
    """... even space sent it back!"""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 2.6 * q); arm = back(q, .02, .22); boss(f, np.array([.72, 4.55, 0]), zf=.5, lean=-6 + 2 * j, ht=-3 + 3 * v, mouth="yell", open=.2 + .8 * v, lid=.15, look=-.6, looky=-.3, browA=.3, hl=(lerp(-1.2, -1.75, arm), lerp(2.0, -.10, arm) + .08 * j), sl="point", rl=-128, hr=(1.45, 1.75), sr="fist", hat=1 + .08 * v, front="l", eyes="happy" if q > 1.45 else "drop")
    u = tick(q, .25, 1.55); A, W2, H2 = np.array([0, 5.80, 2.55]), 5.0, 2.8                 # the way back, drawn on the screen
    pt = lambda k: np.array([lerp(1.92, -1.92, k), 5.84, 2.55 - 1.02 + 2.0 * 4 * k * (1 - k) * .98 + 0]); n = 40; K = [k for k in np.linspace(0, max(.02, u), n)]; P = [px(f, pt(k))[:2] for k in K]; f.back.append(lambda D, z: ink_lines(f, [(P[i:i + 2], 15, "#ffd23f", .95) for i in range(0, n - 1, 3)])(D, np.full_like(z, 1e6)) * 1.0)
    f.back.append(lambda D, z: X.screen(D, X.flash(f.cam, pt(u), .45, (1.0, .85, .4), .9))); f.focus = 3.6; f.shake = .10 * v; f.dofk = .7


# ------------------------------------------------------------------ the flight
def airflow(f, n=16, a=.5, seed=2, speed=1.0, w=(3, 9)):
    """Fast air rushing up past the falling rocket, world up."""
    r = np.random.default_rng(seed); I = []
    for i in range(n):
        x, y = r.uniform(-4.5, 4.5), r.uniform(-3.5, 3.0); L_ = r.uniform(3, 7); v = r.uniform(38, 60) * speed; z0 = (r.uniform(0, 40) + v * f.t) % 40 - 14; A, B_ = (np.array([x, y, z]) for z in (z0, z0 + L_)); pa, pb = px(f, A), px(f, B_)
        if pa[2] > .6 and pb[2] > .6: I.append(([pa[:2], pb[:2]], r.uniform(*w), "#ffffff", a * r.uniform(.4, 1)))
    f.front.append(ink_lines(f, I, blur=1.2))


@act("32")
def s32(f):
    """Straight down."""
    airflow(f, 34, .75, 3, 1.0, (4, 12)); f.shake = .12; f.focus = 20


@act("33")
def s33(f):
    """No steering wheel."""
    q = f.q; s = math.sin(2 * math.pi * 3.2 * q); see = q > .52; pos = np.array([.34, -.02, -1.10]); legs = C.bent({-1: ((-1.25, 3.35), (-1.62, 4.45)), 1: ((-.75, 3.40), (-1.05, 4.50))}, turn=(0, 0))
    boss(f, pos + np.array([0, 0, .12]), size=.35, zf=.45, noshadow=True, lean=-2, ht=2 * s, mouth="grit" if not see else "o", open=.5, eyes="wide" if see else "drop", look=-.7 if q < .85 else 0, looky=.6 if q < .85 else 0, browA=0, browL=.15 * see, browR=.15 * see, hl=(-1.45, 1.30 + (.28 * s if not see else .06 * s)), hr=(-.72, 1.55 - (.28 * s if not see else .06 * s)), sl="fist", sr="fist", rl=-10, rr=-10, front="lr", legfn=legs, hat=1 + .35 * pulse(q, .56, .10))
    airflow(f, 18, .7, 5, 1.0, (3, 9)); f.shake = .12; f.focus = 7.3
    if see: x, y, _ = px(f, f.at("boss", pos + np.array([0, 0, .12]), (-1.1, 1.4), hr=.35)); f.front.append(ink_lines(f, [([(x + 62 * math.cos(b), y + 62 * math.sin(b)) for b in np.linspace(i * .785, i * .785 + .45, 6)], 7, "#ffffff", .9 * math.exp(-1.2 * (q - .52))) for i in range(8)]))


@act("34")
def s34(f):
    """Clack, clack, clack, clack."""
    q = f.q
    for i in range(4):
        z = q - MO.FOLD[i] - .10; c = f.thing("w%d" % i); P = MO.world(c, (0, .9, 0))
        if z > 0: x, y, _ = px(f, P); f.front.append(rays(f, x, y, 110, 220, 12, "#fff4c8", .95 * math.exp(-8 * z), 9, 3 + i)); glint(f, P + [0, 0, .4], 1.5, math.sin(math.pi * tick(z, 0, .4)), 60 * q)
    airflow(f, 16, .55, 7); f.shake = .10 + .5 * sum(pulse(q, k + .11, .03) for k in MO.FOLD); f.focus = 8


@act("35")
def s35(f):
    """The waffle leans, the air bends."""
    q = f.q; P0 = MO.world(f.thing("w2") if False else f.thing("w1"), (0, .9, 0)); x, y, _ = px(f, P0); k = tick(q, .16, .34)
    for i, (dx, sd) in enumerate(((-190, 2), (-60, 5), (90, 8), (210, 11))):
        A = [(x + dx + 20, 1960), (x + dx + 8, y + 420), (x + dx - 10 - 40 * k, y + 90), (x + dx - 40 - 250 * k, y - 200), (x + dx - 80 - 430 * k, y - 560)]; Q = MO.path([(j / 4, A[j][0]) for j in range(5)]), MO.path([(j / 4, A[j][1]) for j in range(5)]); act6_p = [(Q[0](u), Q[1](u)) for u in np.linspace(0, 1, 24)]; gusts(f, [act6_p], 2.4, .45, 30, .95, sd)
    airflow(f, 10, .45, 9); f.shake = .14; f.focus = 6


@act("36")
def s36(f):
    """The wind does the steering."""
    q = f.q; c = f.thing("hS"); P = MO.world(c, (0, 0, ZW)); x, y, _ = px(f, P); k = ss(q, .05, .3) * (1 - .6 * ss(q, 1.6, 1.9))
    for i, (dy, L_, sd) in enumerate(((-150, 560, 1), (-20, 640, 4), (115, 600, 9), (250, 520, 6))): gusts(f, [[(x - L_ - 90, y + dy + 40 * math.sin(i)), (x - .55 * L_, y + dy), (x - 95, y + dy * .55)]], 2.6, .55, 40, .95 * k, sd)
    airflow(f, 14, .5, 12); trail(f, lambda t: MO.world([z for z in MO.things("36", t) if z["k"] == "hS"][0], (0, 0, 15.5)), f.s.t0 - .4, .7, 34, (.3, 1.8), .55, 6, .25, drift=(0, 0, 14)) if q > .4 else None; f.shake = .10; f.focus = 25


@act("37")
def s37(f):
    """The hand that wants to fly."""
    q = f.q; c = f.thing("rd"); w = lambda *p: MO.world(c, p); up = .5 + .5 * math.sin(2 * math.pi * 1.25 * q - 1.2); an = -26 * math.cos(2 * math.pi * 1.25 * q - 1.2); S_ = .30; pos = w(-.34, -.30, -.06)
    f.card("hero", pos, size=S_, zf=.25, noshadow=True, flip=True, lean=-3, ht=-4 + 3 * up, mouth="smile", lid=.30 + .6 * blink(q, .7), look=.6, gog=1.0, hl=(-.85, 1.8), hr=(.80, 1.75), sr="fist", legfn=C.NOLEGS)
    Ph = w(-1.18, .34, 1.16 + .30 * up); sh = f.at("hero", pos, (.62, 1.30), hr=S_, flip=True); x, y = f.local(0.0, Ph, sh, hr=S_)

    def arm(a):
        rig.limb(a, [(x, y), (x * .45 + .22, max(y * .55, .35) + .20), (.12, .05)], .165); a.shape(capsule(x, y, x * .66 + .12, y * .72 + .10, .26, .22), "#fbf1da", .05, shade="#c8b89a", sa=.5); [a.line([(x + (x * .66 + .12 - x) * k_ - .10, y + (y * .72 + .10 - y) * k_ - .17), (x + (x * .66 + .12 - x) * k_ + .10, y + (y * .72 + .10 - y) * k_ + .17)], .07, "#1f9aa3", taper=None) for k_ in (.2, .5, .8)]
        with a.at(0, 0, 180 + an, 1.55, 1.55): h = smooth([(-.12, -.13), (.16, -.17), (.55, -.13), (.66, -.04), (.55, .06), (.16, .13), (-.12, .12)]); a.shape(h, "#ffffff", .040, shade="#b0b8d0", sa=.5, sdx=.04, sdy=.05, sblur=.04); [a.line([(.20, yy), (.58, yy * .8)], .022, taper=(.2, .1)) for yy in (-.07, .0)]; a.shape(capsule(.06, -.10, .24, -.27, .075, .07), "#ffffff", .036)
    f.draw(arm, 0.0, Ph, size=S_, zf=.35, noshadow=True); X_, Y_, _ = px(f, Ph)
    for i, dy in enumerate((-95, -30, 40, 110)): b = -math.tan(math.radians(an)) * 230; gusts(f, [[(X_ - 640, Y_ + dy), (X_ - 200, Y_ + dy * .9), (X_ - 20, Y_ + dy * .8 - (10 if dy < 0 else -10)), (X_ + 260, Y_ + dy * 1.0 + b * .8)]], 3.0, .40, 22, .9, 3 + i)
    FX.puff(f, [(w(-.9, -1.9 - .5 * i, .15 + .1 * i) , .16 + .10 * i, .35 * (1 - i / 5), i, 60 * i + 200 * q) for i in range(5)], (.98, .95, .88), (.66, .60, .54)); f.focus = 5.0; f.dofk = .8; f.mb = 0; f.mbg = .55


# ------------------------------------------------------------------ plate and waffle in the wind
def steel(a, w=2.7, h=2.9):
    b = rrect(-w / 2, -h / 2, w, h, .12); a.lin(b, (-w / 2, -h / 2), (w / 2, h / 2), ["#e8edf4", "#aab6c6", "#7f8da2"], [0, .5, 1]); a.ink(b, .075); [a.shape(oval(x * (w / 2 - .20), y * (h / 2 - .20), .085), "#6a7688", .034, lite="#ffffff", la=.7) for x in (-1, 0, 1) for y in (-1, 0, 1) if x or y]; a.line([(-w * .28, h * .30), (w * .10, -h * .34)], .16, "#ffffff", .55, taper=(.3, .3)); a.line([(-w * .08, h * .34), (w * .24, -h * .22)], .07, "#ffffff", .45, taper=(.3, .3))


def drag(f, id, P, S_, tilt, k, lift=0.0, hang=0.0):
    """Two old engineers hold on to the plate at P (its middle)."""
    f.draw(steel, 0.0, P, size=S_ * 1.0, zf=.3, tilt=tilt, noshadow=lift > .3)


@act("38")
def s38(f):
    """A plate in the wind. All three hold on."""
    q = f.q; k = ss(q, .25, 1.2); s = math.sin(2 * math.pi * 5 * q); xw = lambda px_: gp("38", px_, 1580); base = lerp(xw(405), xw(535), inn(q, .20, 1.27, 2.0)); r = f.cam.r * [1, 1, 0]; P = base - r * .55 + np.array([0, 0, 1.02 + .05 * s * k])
    for i, n in enumerate(("laugher", "bun", "beard")): pos = base + r * (.18 + .47 * i) + f.cam.f * [1, 1, 0] * .05 * i; h = f.local(n, pos, P + r * (.40 if i == 0 else .0) + np.array([0, 0, .10])) if i == 0 else (-1.15, 1.45); f.card(n, pos, zf=.35, lean=-16 * k - 3 * s * k, ht=-6 * s * k, mouth="grit" if q > .3 else "smile", eyes="wide" if q > .45 else "drop", look=-.7, hl=(min(h[0], -.6), h[1]), hr=(-.55 if i else -.75, 1.75 + .15 * s), sl="fist", sr="fist", front="lr", **(dict(plans=False) if n == "bun" else {}))
    f.draw(steel, 0.0, P, size=.31, zf=.6, tilt=4 * s * k + 5 * k); x, y, _ = px(f, P); [gusts(f, [[(x - 760, y + dy * 1.25), (x - 420, y + dy * 1.1), (x - 170, y + dy)]], 2.8, .5, 38, ss(q, .1, .3), 2 + i) for i, dy in enumerate((-190, -60, 70, 200))]
    FX.puff(f, [(base + r * (.3 * i - .2) + np.array([0, -.1, .08]), .16 + .12 * ((q * 3 + .3 * i) % 1), .55 * k * (1 - (q * 3 + .3 * i) % 1), i, 90 * i) for i in range(7)], (.97, .90, .76), (.66, .56, .42)); f.shake = .16 * k; f.focus = 6.0; f.dofk = .5


@act("38b")
def s38b(f):
    """Up, up and away."""
    q = f.q; s = math.sin(2 * math.pi * 2.6 * q); A, Z_ = dp("38b", 200, 1120, 7.6), dp("38b", 560, 470, 8.6); k = out(q, -.25, 1.35, 1.35); P = lerp(A, Z_, k); r, u = f.cam.r, f.cam.u; S_ = .44; f.draw(steel, 0.0, P, size=S_ * 1.05, zf=.3, tilt=-14 + 7 * s, noshadow=True)
    for i, (n, dx, dz, tl) in enumerate((("bun", 1.0, -.55, -62), ("beard", 2.5, -1.30, -70), ("laugher", 4.1, -2.0, -76))): w = .35 * math.sin(2 * math.pi * 2.6 * q - .9 * i); pos = P + r * (dx * .62) * 1.0 + u * (dz * .60 + .28 * w); f.card(n, pos - np.array([0, 0, 0]), size=S_, zf=.3, tilt=tl + 8 * w + 0, noshadow=True, mouth="yell", open=.8, eyes="wide", hl=(-.45, -1.25), hr=(.45, -1.25), sl="fist", sr="fist", rl=-90, rr=-90, front="lr", **(dict(plans=False) if n == "bun" else {}))
    x, y, _ = px(f, P); gusts(f, [[(-200, y + 520 + 90 * i), (x - 260, y + 210 + 50 * i), (x - 70, y + 40 + 40 * i)] for i in range(3)], 2.4, .5, 34, .9, 5); f.focus = 11; f.dofk = .5


@act("39")
def s39(f):
    """His lets it through."""
    q = f.q; ph = q * 1.45; a, b = gp("39", 830, 1690), gp("39", 470, 1700); pos = lerp(a, b, f.u); s = math.sin(2 * math.pi * ph); h = (-1.72, 1.02 + .06 * s); hero(f, pos, zf=.5, walk=ph, face=-1, lean=-2, ht=-3 + 2 * s, mouth="smile", lid=.42 + .5 * blink(q, .6), look=-.5, hl=h, sl="fist", rl=-90, hr=(1.0, 2.1), front="l"); P = f.at("hero", pos, (h[0], h[1] - .78)); f.draw(lambda a_: C7.metal(a_, 2.15, 2.45), 0.0, P + nrm(f.cam.loc - P) * .05, size=HR, zf=.5, tilt=-4 + 2 * s, noshadow=True); x, y, _ = px(f, P)
    for i, dy in enumerate((-125, -42, 42, 125)): gusts(f, [[(x - 760, y + dy + 12), (x - 200, y + dy), (x + 200, y + dy), (x + 820, y + dy - 20)]], 2.2, .42, 24, .95, 2 + i, where="front" if i % 2 else "front")
    k = f.u; P2 = lerp(dp("39", 640, 560, 16), dp("39", 1010, 330, 19), k); f.draw(steel, 0.0, P2, size=.42, zf=.3, tilt=-20 + 30 * k, noshadow=True); [f.card(n, P2 + f.cam.r * (.75 + .85 * i) + f.cam.u * (-.45 - .5 * i), size=.42, zf=.3, tilt=-70 + 10 * math.sin(9 * q + i), noshadow=True, eyes="wide", mouth="yell", open=.8, hl=(-.4, -1.2), hr=(.4, -1.2), **(dict(plans=False) if n == "bun" else {})) for i, n in enumerate(("bun", "beard", "laugher"))]; f.focus = 5.0; f.dofk = .4


# ------------------------------------------------------------------ the landing
@act("41")
def s41(f):
    """Right in the circle."""
    q = f.q; c = f.thing("hL"); B_ = MO.world(c, BZ); hz = c["z"]; k = 1 - ss(f.u, .90, .99); flame(f, B_, (0, 0, -1), min(7.5, max(.5, hz - .7)) * (1.0 + .05 * math.sin(50 * q)) + 1.0, .62, k, 5); smoke(f, (0, 0, .1), f.s.t0 + .10, 1.7, 110, 1.0, 13, (.8, 3.4), 1.0, .85, 5, (1.03, .99, .93), (.80, .765, .76), rate=.95); f.shake = .30 * ss(f.u, .1, .8) * (1 - .5 * ss(f.u, .92, 1)); [glint(f, MO.world(c, P), 2.0, math.sin(math.pi * tick(q, .25, .7)), 40 * q) for P in ((-1.6, -1.2, 13.9),)]; f.focus = 28


@act("42")
def s42(f):
    """It stands. The bird checks."""
    q = f.q; c = f.thing("hL"); T_ = MO.world(c, (-(HUB + LW + .06) * .7071, -(HUB + LW + .06) * .7071, ZW + TW_ / 2 + .02)); k = out(q, 0, .46, 2.0); A = T_ + np.array([-3.4, -1, 2.6]); bird(f, lerp(A, T_, k) + np.array([0, 0, .06 * abs(math.sin(14 * q)) * (q > .46)]), .42, tilt=lerp(-24, 0, k) + 4 * math.sin(9 * q), zf=.8, noshadow=True); f.under.append(lambda L, z: ((L / (1 + .75 * np.maximum(0, cv2.GaussianBlur(L.max(-1), (0, 0), 7 * f.k) - .80) * (z < 200))[..., None]).astype(np.float32), z)); smoke(f, (0, 0, .1), f.s.t0 - .9, 2.2, 60, 3, 15, (1.6, 3.6), .8, .55, 6, rate=.4); f.focus = 14; f.dofk = .6


@act("43")
def s43(f):
    """And not a cent."""
    q = f.q; go = .62; z = q - go; pos = gp("43", 360, 1740); rel = z > 0; w = ss(q, .30, .58); th = ss(q, .56, .70); hh = (lerp(lerp(1.35, .55, w), 1.75, th), lerp(lerp(1.30, .10, w), .45, th))
    hero(f, pos, zf=.6, lean=-8 * w + 14 * th, ht=-3, mouth="grin", lid=.25 + .6 * blink(q, 1.1), look=.7, looky=-.2, hr=hh, sr="fist" if not rel else "open", rr=-60, hl=(-.95, 2.1), front="r", pr=(lambda a, r, s: turn(a, 0, -.10, -10, lambda b: (b.c.scale(.95, .95), C7.plane(b)))) if not rel else None); A = f.at("hero", pos, (1.9, .35)); Z_ = np.array([4.6, -60.0, 7.0])
    if rel: k = out(z, 0, 1.6, 1.5); P = lerp(A, dp("43", 660, 640, 26), k ** 1.4) + np.array([0, 0, .5 * math.sin(math.pi * k)]); f.draw(C7.plane, 0.0, P, size=lerp(.31, .75, k), zf=.6, tilt=-24 + 18 * math.sin(4.2 * z), noshadow=True); I = [px(f, lerp(A, dp("43", 660, 640, 26), max(0, k - .05 * i) ** 1.4) + np.array([0, 0, .5 * math.sin(math.pi * max(0, k - .05 * i))]))[:2] for i in range(1, 9)]; f.front.append(ink_lines(f, [(I[i:i + 2], 7 - .7 * i, "#ffffff", .8 - .1 * i) for i in range(0, 6, 2)]))
    f.focus = 4.5; f.dofk = .4


@act("44")
def s44(f):
    """The smooth one, past the ship."""
    q = f.q; c = f.thing("sS"); hit = f.s.t0 + .58 * f.d; P = np.array([-2.6, -18.6, -3.6]); splash(f, P, hit, 17.0, 900, (.08, .34), 4, 4.2, (.6, 1.6), 9.0, (0, 0, 1)); splash(f, P, hit + .06, 24.0, 420, (.07, .30), 9, 2.4, (.7, 1.6), 0, (0, 0, 1)); airflow(f, 0); trail(f, lambda t: MO.world([z for z in MO.things("44", t) if z["k"] == "sS"][0], (0, 0, 15.5)), f.s.t0 - .5, .7, 30, (.4, 1.8), .5, 6, .3) if q < .66 * f.d else None; f.shake = .6 * math.exp(-4 * max(0, f.t - hit)) * (f.t > hit); f.focus = 38


@act("45")
def s45(f):
    """Wherever it feels like."""
    q = f.q; u = ss(q, .10, 1.35); lk = lerp(-1.0, 1.0, u); sh = u; olds(f, [("bun", gp("45", 250, 1600)), ("beard", gp("45", 535, 1680)), ("laugher", gp("45", 830, 1610))], look=lk, looky=-.8, ht=10 * lk, eyes="wide", mouth="o", open=.25, each=dict(bun=dict(hl=(-.95, 2.2), hr=(.95, 2.2)), beard=dict(hl=(-.95, 2.4), hr=(.95, 2.4)), laugher=dict(hl=(-.95, 2.0), hr=(.95, 2.0))))
    P = np.array([lerp(12.5, 2.5, u), -6.0, 0]); k = np.exp(-((u - .5) / .42) ** 4)

    def dark(L, z):
        W_ = f.cam.loc + f.cam.rays() * z[..., None]; ax = np.exp(-((W_[..., 0] - P[0] - .10 * (W_[..., 1] + 6)) / .95) ** 4) * np.clip((z < 60).astype(np.float32), 0, 1); return L * (1 - .55 * cv2.GaussianBlur(ax.astype(np.float32), (0, 0), 3 * f.k + .6))[..., None]
    f.under.append(lambda L, z: (dark(L, z).astype(np.float32), z)); x = lerp(-150, 1230, u); wind_lines(f, 250, 700, 6, .35, 4, 1800, dirn=1); f.shake = .14 * u; f.focus = 4.5; f.dofk = .5


# ------------------------------------------------------------------ breakfast
TX, TY = TABLE
SEAT = np.array([TX + .05, TY + .52, -.02]); PLATE = np.array([TX + .02, TY - .06, .775])
sitlegs = C.NOLEGS


def bib(a, p):
    with a.at(0, .06, 0): a.shape(smooth([(-.62, .95, "c"), (.62, .95, "c"), (.72, 1.75), (0, 2.45), (-.72, 1.75)]), "#ffffff", .05, shade="#c0cadc", sa=.5); [a.line([(-.55 + .28 * i, 1.0), (-.55 + .28 * i, 2.0 + .3 * math.sin(math.pi * i / 4))], .05, "#e2483a", .75, taper=None) for i in range(5)]


def plate_side(a, t=0.0, gone=0, syrup=1.0):
    """The dish seen from the side: a banana that stands up like a rocket, waffles round it."""
    a.shape(smooth([(-1.55, 0), (-1.20, .24), (1.20, .24), (1.55, 0), (0, .10)]), "#ffffff", .060, shade="#a8b4cc", sa=.5); a.shape(oval(0, -.01, 1.55, .20), "#ffffff", .05)
    if gone < 4: [turn(a, x, y, q, lambda b: C7.food(b, .72, .72, syrup=syrup, nx=3, ny=3)) for i, (x, y, q) in enumerate(((-.62, -.66, -14), (.62, -.66, 14))) if 4 - gone > i + 2]
    with a.at(0, -.92): C7.banana(a, 1.85, .27)
    [turn(a, x, y, q, lambda b: C7.food(b, .80, .80, syrup=syrup, nx=3, ny=3)) for i, (x, y, q) in enumerate(((-.72, -.34, -24), (.72, -.34, 24))) if 4 - gone > i]


def fk(rot=0.0, piece=False):
    def g(a, r, side):
        with a.at(0, 0, rot, 1.05, 1.05):
            C7.fork(a)
            if piece:
                with a.at(0, -1.30, 12): C7.food(a, .62, .62, nx=2, ny=2, syrup=1)
    return g


@act("46")
def s46(f):
    """The dish THE ROCKET, served."""
    q = f.q; s = math.sin(2 * math.pi * 2.2 * q); down = back(q, .35, .72, 1.0); boss(f, SEAT, zf=.12, noshadow=True, lean=2 * s, ht=3 * s, mouth="grin", eyes="happy" if q > .7 else "drop", lid=.1, browA=0, look=.6, looky=.3, legfn=sitlegs, hl=(-1.05, 1.55 + .10 * s), hr=(1.05, 1.55 - .10 * s), pl=fk(), pr=lambda a, r, sd: C7.knife(a), sl="fist", sr="fist", rl=-90, rr=-90, front="lr", under=None, over=None)
    wp = np.array([TX + .98, TY + .30, 0]); P0 = PLATE + np.array([.62, -.16, .50]); P = lerp(P0, PLATE + np.array([0, -.10, .02]), down); h = f.local(4.9, wp, P + np.array([.22, 0, .04])); f.draw(lambda a: C7.waitress(a, f.t, -.7, {-1: h, 1: (.95, 2.25)}, None, "smile", tilt=-4, front=(-1,)), 4.9, wp, size=HR, zf=.4, contact=True); f.draw(lambda a: plate_side(a, f.t), 0.20, P, size=.20, zf=.6, noshadow=True); f.focus = 5.0; f.dofk = .5


@act("46b")
def s46b(f):
    """From above: banana, four waffles."""
    q = f.q; P = PLATE + np.array([0, -.08, .0]); im = pic(4.4, 4.4, lambda a: C7.dish(a, True, syrup=ss(q, .1, .7)), 130); r = f.cam.r * [1, 1, 0]; r /= np.linalg.norm(r); u = np.array([-r[1], r[0], 0]); panel(f, im, P + [0, 0, .012], r, u, .86, .86, "back", slack=.3); k = 1 - math.exp(-6 * q); s = math.sin(2 * math.pi * 2 * q)
    f.draw(lambda a: (C7.fork(a), a.c.translate(0, .30), rig.limb(a, [(0, .10), (-.5, 1.5), (-1.0, 3.5)], .17), rig.fist(a, 0, -.10, -90, -1, 1.0)), 0.0, dp("46b", lerp(120, 270, k), lerp(1650, 1470, k), 1.65), size=.155, zf=.5, tilt=14 + 4 * s, noshadow=True); f.draw(lambda a: (C7.knife(a), a.c.translate(0, .30), rig.limb(a, [(0, .10), (.5, 1.5), (1.0, 3.5)], .17), rig.fist(a, 0, -.10, -90, 1, 1.0)), 0.0, dp("46b", lerp(980, 850, k), lerp(1650, 1470, k), 1.65), size=.155, zf=.5, tilt=-14 - 4 * s, noshadow=True); f.focus = 2.2; f.dofk = .6


@act("46c")
def s46c(f):
    """He cuts, he chews, he is happy."""
    q = f.q; s = math.sin(2 * math.pi * 3.4 * q); eat = q > 1.02; up = ss(q, .82, 1.02) * (1 - ss(q, 1.22, 1.42)); chew = abs(math.sin(2 * math.pi * 3.0 * q)) * (q > 1.2); PH = PLATE + np.array([0, -.12, .02]); hl, hr = f.local("boss", SEAT, PH + np.array([-.16, 0, .30])), f.local("boss", SEAT, PH + np.array([.17, 0, .30])); hl = (lerp(hl[0], -.30, up), lerp(hl[1], 1.95, up))
    boss(f, SEAT, zf=.12, noshadow=True, lean=3, ht=5 - 6 * (q > 1.1), hy=.04 * chew, mouth="o" if .86 < q < 1.12 else ("grin" if q < 1.2 else "smirk"), open=.8, eyes="drop" if q < 1.2 else "happy", lid=.35, look=.1, looky=.9 if q < .8 else 0, browA=.2, legfn=sitlegs, hl=hl, hr=(hr[0] + .10 * s * (1 - up), hr[1] + .06 * s * (1 - up)), pl=fk(180 if up < .4 else 0, piece=up > .3 and q < 1.08), pr=lambda a, r, sd: turn(a, 0, 0, 168, C7.knife), sl="fist", sr="fist", rl=-90, rr=-90, front="lr", hat=1 + .05 * chew); f.draw(lambda a: plate_side(a, f.t, gone=1 if q > .8 else 0), 0.20, PH, size=.165, zf=.5, noshadow=True, tilt=1.2 * s * (q < .8)); f.focus = 4.2; f.dofk = .5


def see_through(a, w=2.0):
    """A waffle whose holes are eaten through: light comes in."""
    o = rrect(-w / 2, -w / 2, w, w, .15 * w); H, cw, ch = C7.grid_holes(w, w, 4, 4, .10 * w, .062 * w); fr = o
    for q in H: fr = op_sub(fr, q)
    a.lin(fr, (-w / 2, -w / 2), (w / 2, w / 2), ["#ffd27a", "#f0a63c", "#c9741c"], [0, .5, 1])
    with a.clip(fr): [a.fill(xf_(q, .02 * w, .03 * w), "#8a4a12", .35) for q in H]
    [a.ink(q, .030 * w * .8) for q in H]; a.ink(o, .036 * w)


def xf_(p, dx, dy): q = skia.Path(p); q.offset(dx, dy); return q


@act("47")
def s47(f):
    """Through the holes: the ship, the rocket, four waffles."""
    q = f.q; k = back(q, -.04, .20, 1.1); away = back(q, .34, .58, 1.2); R_ = np.array([SHIP[0], SHIP[1], 17.4]); x, y, _ = px(f, R_); W2 = 2.0; cw = (W2 - .2 * W2 - 3 * .062 * W2) / 4; o_ = cw / 2 + .031 * W2; s = 400

    def g(a):
        with a.at(lerp(.6, -1.62, away) if k >= 1 or away > 0 else lerp(2.2, .6, k), lerp(5.5, 0, min(1.05, k)) + .25 * away, lerp(20, 0, k) - 9 * away):
            with a.at(-o_ * (1 - away) - .6 * (1 - away), -o_ * (1 - away)):
                rig.limb(a, [(.10, 1.9), (.4, 3.2), (1.0, 6.4)], .20); a.line([(0, .9), (.02, 2.1)], .20, INK, taper=None); a.line([(0, .9), (.02, 2.1)], .11, "#dfe6ee", taper=None); see_through(a, W2); rig.fist(a, .05, 2.05, -90, 1, 1.5)
    paint2d(f, g, x, y, s); z = q - .46
    if z > 0: X0, Y0, _ = px(f, [SHIP[0], SHIP[1], 12.5]); f.front.append(rays(f, X0, Y0, 360, 500, 16, "#2f6aa8", .42 * math.exp(-2.4 * z), 17, 4)); f.front.append(rays(f, X0, Y0, 360, 500, 16, "#ffffff", .95 * math.exp(-2.4 * z), 10, 4)); [glint(f, R_ + np.array([dx, 1.0, 0]), 5.0, math.sin(math.pi * tick(z, .06 * i, .30 + .06 * i)), 50 * q) for i, dx in enumerate((2.2, -2.2))]
    f.focus = 160.0; f.dofk = .5


@act("48")
def s48(f):
    """Oh."""
    q = f.q; dk = ss(q, .10, .85); tr = .025 * math.sin(75 * q) * ss(q, .3, .6); fall_ = ss(q, .16, .30); boss(f, SEAT, zf=.12, noshadow=True, hx=tr, lean=-2, ht=0, mouth="grin" if q < .16 else "o", open=.35 + .5 * ss(q, .5, .8), eyes="happy" if q < .12 else "wide", look=0 if q < .45 else 0, looky=lerp(0, -1.0, ss(q, .42, .56)), browL=.18 * fall_, browR=.18 * fall_, browA=0, legfn=sitlegs, hl=(-1.0, 1.15 + tr), pl=fk(piece=True), hr=(1.05, 1.65), sl="fist", sr="open", rl=-90, rr=-60, front="lr", hat=1 + .30 * pulse(q, .20, .08) + .12 * ss(q, .5, .9), sweat=ss(q, .2, .7)); f.draw(lambda a: plate_side(a, f.t, gone=2), 0.20, PLATE + np.array([0, -.12, .02 + abs(tr) * .8]), size=.165, zf=.5, noshadow=True, tilt=60 * tr)
    f.under.append(lambda L, z: (L * (1 - .62 * dk), z)); f.evb = f.evb - .10 * dk; light(f, lambda: X.flash(f.cam, (TX, TY - 3.0, 4.2), 4.5, (1.0, .55, .2), .55 * ss(q, .45, .9))); x, y, _ = px(f, PLATE + [.24, -.2, .15])
    f.shake = .10 + .55 * ss(q, .3, .9); f.focus = 3.4; f.dofk = .5; wind_lines(f, 200, 1700, 12, .4 * ss(q, .5, .9), 6, 2600)


@act("49")
def s49(f):
    """The next one, right in front of the diner."""
    q = f.q; c = f.thing("sL"); B_ = MO.world(c, BZ); G_ = np.array([-7.2, -6.6, float(ground(-7.2, -6.6)) + .1]); hz = c["z"]; flame(f, B_, (0, 0, -1), max(.8, hz + .5) + 1.0, .75, 1 - .8 * ss(f.u, .9, 1), 5); smoke(f, G_, f.s.t0 + .02, 1.3, 130, .8, 11, (.6, 2.6), 1.2, .92, 5, (1.0, .945, .83), (.83, .75, .62), rate=.75); f.shake = .55
    go = .16; z = q - go; A = np.array([TX, TY + .3, .4]); k = max(0, z) / .76
    P = A + np.array([-2.0 * k, -2.2 * k, 8.6 * k - 1.2 * k * k]); boss(f, P + np.array([0, 0, .0]), size=.58, zf=.6, noshadow=True, tilt=-300 * k, mouth="yell" if z > 0 else "o", open=1.0, eyes="wide", hl=(-1.5, .2), hr=(1.5, .3), pl=fk(), sl="fist", sr="open", rl=-120, rr=-50, hat=1 + 1.2 * min(1, 2 * k))
    f.draw(lambda a: C7.dish(a, True, gone=2), 0.0, A + np.array([.8 + .6 * k, -1.2 * k, .5 + 6.8 * k - 2.5 * k * k]), size=.44, zf=.5, tilt=500 * k, noshadow=True) if z > 0 else None
    if z > 0:
        for i in range(5): g = np.random.default_rng(i + 3); v = np.array([g.uniform(-3.5, 4), g.uniform(-4, -1), g.uniform(5, 9)]); f.draw(lambda a: C7.food(a, 1.0, nx=3, ny=3, syrup=1), 0.0, A + v * k + np.array([0, 0, .4 - 2.2 * k * k]), size=.30, zf=.5, tilt=g.uniform(-500, 500) * k, noshadow=True)
        f.front.append(rays(f, *px(f, A)[:2], 60, 210, 14, "#ffffff", .9 * math.exp(-9 * z), 9, 3))
    FX.streaks(f, G_, (0, 0, 0), 1, 1, 0, .1) if False else None; f.focus = 11; f.dofk = .5


@act("50", "50h")
def s50(f):
    """Through the roof, with his fork, into picture one."""
    q = f.q; T_ = f.d; go = .34 * T_; hole = np.array([-1.15, 0, 0]); import hdim as HD; H_ = np.array(HD.HOLE, float); up = f.s.id == "50" and q < go; z = q - go; st = max(0, z)
    if q < go: k = q / go; P = H_ + np.array([.2, 1.0, 2.6]) * (1 - k)
    k2 = max(0, z) / (T_ - go)
    if z >= 0:
        f.usez = "50h"; A = H_ + np.array([-.05, -.10, -.2]); E = np.array([-1.62, -2.6, 0.0]); P = np.array(lerp(A, E, k2)) * [1, 1, 0] + np.array([0, 0, lerp(A[2], 1.0, k2 ** 1.7)]); boss(f, P, size=lerp(.46, .36, k2), zf=.6, noshadow=True, tilt=lerp(8, -28, k2), mouth="yell", open=1.0, eyes="wide", hl=(-1.5, .2), hr=(1.5, -.2), sr="fist", pr=fk(), sl="open", rl=-140, rr=-70, hat=1 + .8 * k2)
        g = np.random.default_rng(4)
        for i in range(12): v = np.array([g.uniform(-2.2, 2.2), g.uniform(-2, 1), g.uniform(-1, 2)]); w = g.uniform(.10, .26); f.draw(lambda a, i=i: a.shape(poly([(-1, -.6), (.8, -.8), (1, .4), (-.4, .8)]), ("#f2efe6", "#d8d2c4", "#c8ccd0")[i % 3], .10, shade="#6a6a70", sa=.5), 0.0, H_ + v * st * 1.8 + np.array([0, 0, -.2 - 4.9 * st * st]), size=w, zf=.4, tilt=g.uniform(-700, 700) * st, noshadow=True)
        FX.puff(f, [(H_ + np.array([.9 * math.cos(b), .5 * math.sin(b), -.2 - .6 * st]) * [1, 1, 1] , .35 + 1.1 * st, .7 * math.exp(-3 * st), i, 40 * i) for i, b in enumerate(np.linspace(0, 6.28, 10))], (.98, .96, .92), (.70, .66, .62)); x, y, _ = px(f, H_); f.front.append(rays(f, x, y, 160, 420, 18, "#ffffff", .95 * math.exp(-7 * st), 13, 3))
    f.shake = 1.0 * math.exp(-6 * st) * (z > 0); act6.s01(f, t=f.t - plan.END) if True else None; f.focus = 4.6
