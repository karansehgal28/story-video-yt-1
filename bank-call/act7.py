"""What everybody does in the bank film, pictures 01 to 23.  The rest is in act7b.py."""
from bits7 import *
import wire7 as WI, street7 as SR
ACT = {}
def act(*ids):
    def d(fn):
        for i in ids: ACT[i] = fn
        return fn
    return d
HERO = np.array([-.13, .02, .06]); HOOKP = np.array([.17 - .10, .30, 1.30])
EAR = dict(hr=(1.02, .52), sr="hold", rr=-90, pr=phone(rot=6, dx=-.02), front="r")                       # receiver at his left ear (on our right)
EARL = dict(hl=(-1.02, .52), sl="hold", rl=-90, pl=phone(rot=6, dx=-.02), front="l")
def cordto(f, who, pos, xy=(1.0, 1.35), sag=.10, size=HR, to=HOOKP): cord(f, f.at(4.9, pos, xy, hr=size), to, sag)


# ------------------------------------------------------------------ the street
def booth_man(f, u, q, end=False):
    """Pictures 01 and 48: the same man, the same booth, the same call."""
    lk = 0; br = .0
    return lk, br


@act("01")
def s01(f):
    """He looks left, looks right, leans in: he is about to."""
    q = f.q; t = q; look = lerp(-.9, .9, ss(t, .10, .34)); look = lerp(look, 0, ss(t, .52, .66)); k = back(t, .50, .72); s = wob(f.t, 1.1, 1)
    man(f, "hero", HERO, zf=.5, look=look, turn=.55 * look, lean=2 * s * .4 + 3 * k, hy=.05 * k, ht=2 * s - 5 * k, lid=lerp(.12, .34, k), brL=.10 * k, brR=.02, brA=.35 * k, mouth="smirk", hl=(lerp(-.60, -.42, k), lerp(1.75, 1.13, k)), sl="point", rl=lerp(-60, -72, k), front="rl", **{a: b for a, b in EAR.items() if a != "front"}, hair=.3)
    cordto(f, "hero", HERO, (1.0, 1.34), .16); f.focus = 2.95; f.dofk = .8
    bills(f, bezier((.9, 9, 2.6), (1.9, 5, 3.6), (1.2, 1.4, 2.4), (.55, .75, 1.9)), 26, .30, 3, .62, .30, "back", 1.0, slack=.4)


@act("02")
def s02(f):
    """The bank, and its money already leaving through the windows, towards the telephone."""
    q = f.q; k = back(q, .05, .40); s = wob(f.t, 1.3, 1); P_ = np.asarray(near("02", 385, 1120, 2.15)) - np.array([0, 0, 1.52])
    man(f, "hero", P_, zf=.6, look=.7, looky=-.9, turn=.6, ht=6 + 2 * s, lean=-3, hx=.05, mouth="grin", eyes="n", lid=.05, brL=.12, brR=.12, hr=(lerp(1.0, 1.45, k), lerp(2.2, .10, k)), sr="point", rr=-62, hl=(-.98, 2.35), front="r", hair=.6, contact=False, noshadow=True)
    top = np.array([4, 30, 60.0]); [bills(f, bezier(np.array([x, 31, z]), (x - 9, 16, z * .75), (-3.5, 4, 9.0), (.2, -.3, 2.75)), n, 1.15 if i < 3 else .8, 10 + i, .40, 1.5, "back", slack=2.0) for i, (x, z, n) in enumerate(((3, 62, 40), (7, 44, 36), (1.5, 28, 30), (10, 74, 30)))]; bills(f, bezier((2, 14, 14), (-3.0, 5, 8.0), (-1.4, 1.4, 5.0), (.15, .1, 2.75)), 40, .42, 21, .55, .42, "back", slack=.8); bills(f, bezier((-1.5, 2, 6.0), (-1.7, -.6, 4.6), (-.5, -.9, 3.4), (.1, -.5, 2.75)), 16, .30, 22, .7, .22, "front", slack=.8); f.focus = 6.0; f.dofk = .6; f.shake = .10 * pulse(q, .06, .05)


WHEEL = None
def wheel():
    """The finger wheel seen from the front, made of brushed steel."""
    global WHEEL
    if WHEEL is None:
        def fn(a):
            o = oval(0, 0, 1.0); hs = [oval(.72 * math.cos(b), -.72 * math.sin(b), .158) for b in SRP.DANG]
            for h_ in hs: o = op_sub(o, h_)
            a.fill(o, "#d8d4d6"); a.rad(o, (-.35, -.45), 1.9, ["#ffffff", "#c9c2c6", "#6d6470"], [0, .45, 1]); a.inner(o, "#3a3040", .75, .03, .04, .03); a.inner(o, "#ffffff", .9, -.018, -.022, .010); a.ink(o, .016, "#2a2030", bias=.1); a.fill(oval(0, 0, .42), "#17131f"); a.rad(oval(0, 0, .37), (-.1, -.15), .6, ["#fffdf6", "#efe3c8", "#bfae90"], [0, .6, 1]); a.text("BANK", 0, .03, .20, "#c8261c", SF); a.text("555-0110", 0, .19, .14, "#2a2030", SF); [a.line([(1.0 * .90 * math.cos(b), .90 * math.sin(b)), (.97 * math.cos(b), .97 * math.sin(b))], .012, "#6d6470", taper=None) for b in np.linspace(0, 6.283, 60)]
        WHEEL = pic(2.04, 2.04, fn, 380)
    return WHEEL
import props7 as SRP


def dial_draw(f, ang, C_, R=None, where="front", tilt=0.0, n_=(0, -1, 0)):
    """The wheel turned by ang degrees (clockwise) round C_."""
    R = R or SRP.DR; b = math.radians(-ang); r, u = np.array([1.0, 0, 0]), np.array([0, 0, 1.0]); panel(f, wheel(), np.asarray(C_, float) + np.array([0, -.012, 0]), r * math.cos(b) + u * math.sin(b), u * math.cos(b) - r * math.sin(b), 2.04 * R, 2.04 * R, where, slack=.05)


def dial_curve(q, t0=.10, a=235.0, d1=.46, d2=.42): return a * ss(q, t0, t0 + d1) if q < t0 + d1 + .04 else a * (1 - ss(q, t0 + d1 + .04, t0 + d1 + .04 + d2))


def big_hand(a, sleeve="#a9d2f2", dark="#4f86bd", rot=0.0):
    """Pointing hand from the front, finger tip at the origin, arm to the lower right."""
    with a.at(0, 0, rot):
        tube(a, [(1.35, 1.75), (2.4, 3.3), (3.6, 5.4), (5.6, 9.0), (9.0, 15.0)], 1.10, sleeve, dark, .060, "#e2f3ff"); a.shape(op_or(rrect(-.60, -.30, 1.2, .6, .2), rrect(-.6, -.3, 1.2, .6, .2)), "#ffffff", .06) if False else None
        with a.at(1.20, 1.52, -34): a.shape(rrect(-.62, -.20, 1.24, .46, .10), "#ffffff", .060, shade="#8f9ac4", sa=.5, sdx=.05, sdy=.06, sblur=.05)
        a.shape(smooth([(.16, .56), (.62, .20), (1.16, .40), (1.52, .96), (1.30, 1.46), (.80, 1.50), (.36, 1.18)]), GLOVE_, .062, shade="#a99fc0", sa=.55, sdx=.10, sdy=.08, sblur=.08); a.shape(capsule(.04, .02, .62, .78, .20, .27), GLOVE_, .060, shade="#a99fc0", sa=.5, sdx=.06, sdy=.05, sblur=.05)
        for x, y in ((.96, .62), (1.10, .92), (1.06, 1.20)): a.shape(capsule(x, y, x - .30, y + .20, .19, .17), GLOVE_, .054, shade="#a99fc0", sa=.45, sdx=.05, sdy=.05, sblur=.05)
        a.shape(capsule(.92, 1.42, .44, 1.10, .20, .18), GLOVE_, .056)
from rig import GLOVE as GLOVE_, SKIN, SKIN_SH


@act("03")
def s03(f):
    """The dial goes round, and money comes out of the telephone."""
    q = f.q; g = dial_curve(q, .08, 225, .42, .40); C_ = SR.DC; dial_draw(f, g, C_); R = SRP.DR * .72; a0 = SRP.DANG[-1]; b = a0 - math.radians(min(g, 225) if q < .52 else 225 * (1 - ss(q, .52, .60)) * 0 + 225); T_ = C_ + np.array([R * math.cos(b), -.05, R * math.sin(b)]); off = ss(q, .52, .74); T_ = T_ + np.array([.10, -.10, -.16]) * off
    art(f, big_hand, T_, size=.062, zf=.5); f.focus = .62 + .1; f.dofk = .55; f.shake = .22 * ss(q, .70, .80); k = ss(q, .62, .78)
    if k > 0: [bills(f, bezier((.17 + x, .30, 1.70), (.17 + 2.2 * x, .0, 1.86), (.17 + 5 * x, -.35, 1.74 + abs(x)), (.17 + 7 * x, -.62, 1.35)), 16, .105, 40 + i, 1.5, .030, "front", k, slack=.3) for i, x in enumerate((-.055, .0, .055))]


# ------------------------------------------------------------------ the bank cut open
@act("04")
def s04(f):
    """Bank on top, secret room below; he points it out like an estate agent."""
    q = f.q; u = f.u; t = f.t; s = wob(t, 1.4, 1); f.mb = .25 if u < .7 else 0; u < .74 and man(f, "hero", (-1.75, -.20 + .35, .02), size=.46, zf=.8, hr=(.98, 2.95), sr="point", rr=84, hl=(-1.0, 2.2), look=.3, looky=.8, turn=.2, ht=4, lean=4, mouth="smirk", brL=.12, lid=.25, front="r")
    z = -8.6; [man(f, w, (x, 2.55, z - .30), size=.33, zf=.35, legs=False, look=lk, looky=.6, lid=.45, mouth=m, hl=(-.45, 2.35 + .05 * math.sin(14 * t + i)), hr=(.45, 2.35 + .05 * math.cos(13 * t + i)), ht=2 * math.sin(3 * t + i)) for i, (w, x, lk, m) in enumerate((("hank", -2.2, .5, "flat"), ("bev", 0, 0, "smile"), ("chip", 2.2, -.5, "smirk")))]
    k = back(u, .74, .90)
    if k > 0: P_ = near("04", 300, 1400, 2.2, 1.0); man(f, "hero", P_ + np.array([0, 0, -1.52 - 1.4 * (1 - k)]), size=.31, zf=3.0, legs=False, look=.9, looky=-.7, turn=.7, ht=6 * k, hr=(1.12, lerp(2.0, .30, k)), sr="point", rr=-74, mouth="grin", brL=.12, brR=.12, front="r", contact=False, noshadow=True)
    g = .5 + .5 * math.sin(2 * math.pi * 1.6 * t); spot(f, (0, 4.0, -6.8), 4.2, .22 * ss(u, .45, .8) * (.7 + .3 * g), (.35, 1.0, .9)); f.focus = 16; f.dofk = .0


# ------------------------------------------------------------------ the secret room
SEATS = dict(hank=(-3.0, 1.30), bev=(0.0, 1.30), chip=(3.0, 1.30), dot=(1.2, 3.92)); LOW = -.34
def seat(f, who, at=None, zf=.30, dz=LOW, **k):
    x, y = at or SEATS[who]; return man(f, who, (x, y, dz), zf=zf, legs=False, **k)
def typing(t, i=0, y=2.42): return dict(hl=(-.40, y + .10 * abs(math.sin(11 * t + i))), hr=(.40, y + .10 * abs(math.cos(12 * t + i))))
def bills_map(f, id, A, B, seed, n=10, size=.14, sp=.6):
    P0, P1 = WI.city(*A), WI.city(*B); m = (P0 + P1) / 2 + np.array([0, -.5, .30 * np.linalg.norm(P1 - P0)]); bills(f, bezier(P0 + np.array([0, -.08, 0]), m, m, P1 + np.array([0, -.08, 0])), n, size, seed, sp, .015, "front", slack=.3)
LA, NY = (34.05, -118.25), (40.71, -74.0); WORLD = [(51.5, -.1), (-23.5, -46.6), (35.7, 139.7), (-33.9, 151.2), (30.0, 31.2), (19.1, 72.9), (55.7, 37.6), (6.5, 3.4), (1.35, 103.8), (-34.6, -58.4)]


def lines_map(f, u, targets, src=LA, w=8, h=.24, stag=.08, cols=("#ffd23f", "#ff9a3a", "#ffe98a")):
    for i, c in enumerate(targets):
        k = ss(u, stag * i, stag * i + .34)
        if k <= 0: continue
        A, B = px(f, WI.city(*src)), px(f, WI.city(*c)); glowline(f, arc(A, B, h), k, cols[i % 3], w); (spot(f, WI.city(*c), .22, .9 * pulse(u, stag * i + .36, .10) + .30, (1.0, .8, .3)) if k > .98 else None)


@act("05")
def s05(f):
    """Money goes round the world; he leans in from the side of the picture."""
    q = f.q; t = f.t; lines_map(f, q * 1.35, WORLD[:7], w=5, stag=.06); [bills_map(f, "05", LA, c, 60 + i, 7, .20, .9) for i, c in enumerate(WORLD[:5])]
    seat(f, "hank", **typing(t), look=.2, looky=.7, lid=.5, mouth="flat"); seat(f, "bev", **typing(t, 2), look=-.2, looky=.7, lid=.4, mouth="smile"); seat(f, "chip", **typing(t, 4), look=-.3, looky=.7, lid=.5, mouth="smirk"); seat(f, "dot", **typing(t, 5), looky=.7, lid=.5, mouth="smile")
    k = back(q, .06, .38); P_ = np.asarray(near("05", lerp(-260, 170, k), 1290, 1.55)); man(f, "hero", P_, size=.31, zf=2.0, legs=False, contact=False, noshadow=True, look=lerp(.9, .5, ss(q, .5, .7)), looky=-.5, turn=.8, tilt=14 * k, hr=(.62, 1.02), sr="point", rr=-100, front="r", mouth="smirk", brL=.12, brR=.05, lid=.20) if False else man(f, "hero", P_ - np.array([0, 0, 1.52]), size=.31, zf=2.0, legs=False, contact=False, noshadow=True, look=.8, looky=-.4, turn=.8, ht=10 * k, mouth="grin", brL=.12, brR=.10, lid=.12, hr=(1.02, 2.0), sr="open"); f.focus = 7.0; f.dofk = .7


@act("05b")
def s05b(f):
    """All over the world; he pops up under the map."""
    q = f.q; lines_map(f, .25 + q * .9, [(51.5, -.1), (-23.5, -46.6), (19.4, -99.1), (-34.6, -58.4), (6.5, 3.4), (40.7, -74.0)], w=9, stag=.13); [bills_map(f, "05b", LA, c, 70 + i, 8, .24, .75) for i, c in enumerate(((51.5, -.1), (-23.5, -46.6), (-34.6, -58.4)))]; k = back(q, .30, .62); P_ = np.asarray(near("05b", 640, 1500, 2.6)); man(f, "hero", P_ - np.array([0, 0, 1.52 + 1.3 * (1 - k)]), zf=1.5, legs=False, contact=False, noshadow=True, look=-.5, looky=-.9, turn=-.4, ht=-5, mouth="o", open=.5, eyes="wide", hl=(-1.15, 1.0), sl="open", hr=(1.15, 1.0), sr="open", front="lr", brL=.12, brR=.12, hair=.5)
    f.focus = 3.4; f.dofk = .4


@act("06")
def s06(f):
    """She hides the code like a school test. He is right behind her."""
    q = f.q; k = back(q, .55, .92); lk = lerp(-.9, .9, ss(q, .42, .62)) if q < 1.15 else lerp(.9, -.2, ss(q, 1.15, 1.35)); s = wob(f.t, 1.2, 1)
    man(f, "hero", (.56, 2.05, lerp(-1.75, .18, k)), zf=.5, legs=False, contact=False, noshadow=True, look=-.8, looky=.9, turn=-.6, ht=-9 * k, hx=-.15 * k, eyes="wide" if q > .9 else "n", mouth="grin", brL=.12, brR=.12, lid=0)
    P_ = (-.16, 1.24); seat(f, "bev", P_, dz=-.10, look=lk, turn=.5 * lk, lid=.30, mouth="flat", brA=.8, hx=.02 * s, ht=3 * lk, hl=(-1.34, 1.46), hr=(-.20, 1.56), sl="none", sr="none", front="lr", fl=None)
    def sl(a): slip(a, "4739", 1.02, .72); [rig.fist(a, x, y, r, fl, .95) for x, y, r, fl in ((-.57, .34, 20, 1), (.57, .30, 160, -1))]
    art(f, sl, f.at(4.9, np.array([P_[0], P_[1], -.10]), (-.80, 1.06 + .03 * s)) + np.array([0, -.10, 0]), size=.42, tilt=-8 + 3 * s, zf=.5); f.focus = 3.0; f.dofk = .7


_day = {}
def daypage(i):
    """A page of the wall calendar with the new code."""
    if i not in _day:
        d, c = (("MON", "1158"), ("TUE", "6402"), ("WED", "9917"), ("THU", "3086"), ("FRI", "7520"), ("SAT", "2849"), ("SUN", "5561"), ("MON", "8073"), ("TUE", "4739"))[i % 9]
        def fn(a): a.fill(rrect(-1.1, -1.4, 2.2, 2.8, .04), "#fffdf4"); a.fill(rrect(-1.1, -1.4, 2.2, .82, .04), "#d8341c"); a.text(d, 0, -.76, .74, "#ffffff", SF); a.text(c, 0, .62, 1.22, INK, SF); a.text("TODAY'S CODE", 0, 1.10, .30, "#d8341c", SF); a.ink(rrect(-1.07, -1.37, 2.14, 2.74, .04), .06)
        _day[i] = pic(2.2, 2.8, fn, 150)
    return _day[i]


@act("07")
def s07(f):
    """A new code every single day: the pages fly off the wall, into his face."""
    q = f.q; dt = .155; n = int(q / dt); C_ = np.array([-5.93, -.78, 1.92]); r, up = np.array([0, 1.0, 0]), np.array([0, 0, 1.0]); w, h = 1.04, 1.32
    f.back.append(lambda D, z: D); panel(f, pic_back(), C_ + np.array([-.01, .03, -.03]), r, up, w * 1.10, h * 1.10, "back"); panel(f, daypage(n + 1), C_, r, up, w, h, "back")
    P_ = np.array([-4.35, -.95 - .55, 0]); hit = q > .62; s = wob(f.t, 5, 1); man(f, "hero", P_, zf=.5, look=.0 if hit else -.6, looky=-.4, turn=-.5 if not hit else 0, eyes="wide", mouth="o" if not hit else "worry", open=.4, hl=(-1.0, 1.1 + .06 * s), hr=(1.05, 1.0 - .06 * s), sl="open", sr="open", front="lr", ht=3 * s, lean=5 * ss(q, .5, .8), hair=1.0, brL=.12, brR=.12, headover=(lambda a, p: stuck(a, q)) if q > .70 else None)
    for i in range(max(0, n - 6), n + 1):
        a = q - i * dt; g = np.random.default_rng(i + 3)
        if a <= 0 or a > 1.05: continue
        e = a / .72; T_ = np.array([-4.35, -1.62, 1.62]) + g.uniform(-1, 1, 3) * np.array([.35, .10, .30]); p = C_ + (T_ - C_) * min(1, e) + np.array([.10, -.25, .42]) * 4 * max(0, e * (1 - e)) * g.uniform(.5, 1) + np.array([.25, -.15, -1.6]) * max(0, e - 1) ** 1.2 * 2.6; b = 2.0 * a * g.uniform(-1.2, 1.2); c = .95 * math.sin(7 * a + 1); m = lerp(.95, .62, min(1, e)); r2 = r * math.cos(b) + up * math.sin(b); mv = ss(e, 0, .8) * .75; r2 = r2 + np.array([.8, 0, 0]) * mv * math.cos(b); r2 /= np.linalg.norm(r2); u2 = (up * math.cos(b) - r * math.sin(b)) * math.cos(c) + np.array([.7, -.7, 0]) * math.sin(c); u2 -= r2 * (u2 @ r2); u2 /= np.linalg.norm(u2) / max(.35, math.cos(c)); w1, h1 = w * m, h * m; panel(f, daypage(i), p, r2, u2, w1, h1, "front", slack=.9)
    f.focus = 3.4; f.dofk = .5


_pb = []
def pic_back():
    if not _pb: _pb.append(pic(1.1, 1.4, lambda a: (a.fill(rrect(-.55, -.7, 1.1, 1.4, .03), "#5a2c18"), a.fill(rrect(-.52, -.67, 1.04, 1.34, .02), "#7a4428")), 100))
    return _pb[0]
def stuck(a, q): k = back(q, .70, .80); a.c.save(); a.c.translate(.05, .10); a.c.rotate(-9 + 4 * math.sin(30 * q)); a.c.scale(1.0, .5 + .5 * k); im = daypage(6); a.c.drawImageRect(im, skia.Rect.MakeXYWH(-.92, -1.17, 1.84, 2.34), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); a.c.restore()


def bingo(a, t, ang):
    """Bingo cage: wire ball with numbered balls inside, stand and crank; foot at the origin."""
    a.line([(-.95, .0), (-.80, -.35), (-.95, -1.25)], .16, taper=None); a.line([(.95, .0), (.80, -.35), (.95, -1.25)], .16, taper=None); a.line([(-.95, .0), (-.80, -.35), (-.95, -1.25)], .08, "#f2c14a", taper=None); a.line([(.95, .0), (.80, -.35), (.95, -1.25)], .08, "#f2c14a", taper=None); a.shape(rrect(-1.15, -.10, 2.3, .20, .06), "#8a4a22", .05); c = (0, -1.25); R = .92; o = oval(*c, R); a.fill(o, "#0f2a2a", .55)
    with a.clip(o):
        for i in range(15): b = 2.399 * i + ang * .8 + .5 * math.sin(3 * t + i); r = R * (.42 + .42 * ((i * 37) % 10) / 10); x, y = c[0] + r * math.cos(b), c[1] + .22 * R + r * .72 * math.sin(b); q = oval(x, y, .185); a.fill(q, ("#ff5a4a", "#ffd23f", "#3fa7ff", "#5fd35a", "#ffffff")[i % 5]); a.fill(oval(x - .02, y, .105), "#ffffff"); a.text(str((i * 7) % 10), x - .02, y + .070, .20, INK, SF); a.ink(q, .032)
    for i in range(7): w = math.cos(ang * 1.0 + i * math.pi / 7); a.ink(oval(c[0], c[1], max(.02, abs(w) * R), R), .030, "#f2c14a", bias=0)
    [a.line([(c[0] - math.sqrt(max(0, R * R - y * y)), c[1] + y), (c[0] + math.sqrt(max(0, R * R - y * y)), c[1] + y)], .026, "#e0a93b", taper=None) for y in (-.55, 0, .55)]; a.ink(o, .055); a.line([(.95, -1.25), (1.16, -1.25)], .12, taper=None); h_ = (1.16 + .10 * math.cos(ang * 2), -1.25 + .34 * math.sin(ang * 2)); a.line([(1.16, -1.25), h_], .10, taper=None); a.shape(oval(*h_, .10), "#d8341c", .036); return h_


@act("08")
def s08(f):
    """So nobody can ever guess it: the code is drawn from a bingo cage, he tries to read her mind."""
    q = f.q; t = f.t; ang = 7.5 * q; B_ = np.array([-3.02, .40, .77]); h = [0, 0]
    man(f, "hero", (-2.42, 1.75, .06), zf=.4, legs=False, contact=False, hl=(-.92, .02), hr=(.92, .02), sl="point", sr="point", rl=20, rr=160, front="lr", eyes="shut", brA=1.0, mouth="tight", ht=3 * math.sin(9 * t), sweat=.3 + .3 * q, noshadow=True)
    hp = (1.16 + .10 * math.cos(ang * 2), -1.25 + .34 * math.sin(ang * 2)); P_ = np.array([-3.78, 1.30, -.02]); T_ = f.at(0.0, B_, hp, hr=.27); T = f.local(4.9, P_, T_); seat(f, "hank", (P_[0], P_[1]), look=.7, looky=.2, turn=.4, lid=.45, mouth="smirk", ht=3 + 2 * math.sin(6 * t), hr=(T[0], T[1]), sr="fist", hl=(-.8, 2.2), zf=.3) if False else seat(f, "hank", (P_[0], P_[1]), dz=P_[2], look=.7, looky=.3, turn=.4, lid=.45, mouth="smirk", ht=3 + 2 * math.sin(6 * t), hl=(-.7, 2.3), hr=(1.15 + .12 * math.cos(ang * 2), 1.75 + .22 * math.sin(ang * 2)), sr="fist")
    art(f, lambda a: bingo(a, t, ang), B_, size=.225, zf=.5, noshadow=False); g = back(q, .42, .62); no = back(q, 1.12, 1.30)
    if g > 0: art(f, lambda a: a.c.scale(g, g) or thought(a, lambda b: (b.text(("1 2 3 4 ?", "7 7 7 7 ?")[int(q > .85)], 0, .20, .56, INK, SF), (b.line([(-.62, -.34), (.62, .34)], .15, "#e0261c", taper=None), b.line([(.62, -.34), (-.62, .34)], .15, "#e0261c", taper=None)) if no > .3 else None), 1.7, 1.05, 1), near("08", 690, 470, 3.0), zf=2.0)
    f.focus = 2.5; f.dofk = .7


@act("09")
def s09(f):
    """And nobody can remember it."""
    q = f.q; t = f.t; g = np.random.default_rng(int(t * 9)); sc = lambda: "".join(str(int(g.integers(10))) for _ in range(4)); s = wob(t, 1.0, 1)
    for i, (w, x, y, zz, tx, ty) in enumerate((("dot", -1.12, 1.45, -.12, 210, 640), ("hank", .10, 1.62, -.05, 560, 500), ("chip", 1.32, 1.45, -.12, 890, 660))):
        j = 1 if i % 2 else -1; k = dict(hr=(.62, -.62 + .07 * math.sin(24 * t + i)), sr="point", rr=-140, front="r") if i != 1 else dict(hl=(-.12, 1.05), sl="fist", hr=(.85, 2.3), front="l"); man(f, w, (x, y, zz), zf=.35, legs=False, look=.5 * j, looky=-.9, eyes="n", lid=.10, mouth=("worry", "frown", "worry")[i], brL=.10, brR=-.02, ht=5 * j + 2 * math.sin(2.2 * t + i), **k)
        u = back(q, .08 + .16 * i, .30 + .16 * i); txt = sc() if q < 1.45 + .1 * i else "????"
        if u > 0: art(f, lambda a, u=u, txt=txt, j=j: a.c.scale(u, u) or thought(a, lambda b: b.text(txt, 0, .22, .64, INK if txt != "????" else "#d8341c", SF), 1.5, 1.0, -1 if i == 0 else 1), near("09", tx, ty, 3.2 if i != 1 else 3.4), zf=2.5)
    k = back(q, .75, 1.05); P_ = np.asarray(near("09", 860, 1560, 1.9)); man(f, "hero", P_ - np.array([0, 0, 1.52 + 1.2 * (1 - k)]), zf=2.0, legs=False, contact=False, noshadow=True, look=-.7, looky=-.6, turn=-.5, ht=-6, mouth="smirk", brL=.10, brR=.10, lid=.25, hl=(-.55, 1.12), sl="fist", rl=-70, front="l"); f.focus = 3.4; f.dofk = .6


def hammer(a, r_, side):
    with a.at(0, 0, -20 if side > 0 else 200, 1, side): a.line([(-.25, 0), (1.05, 0)], .19, taper=None); a.line([(-.25, 0), (1.05, 0)], .10, "#c8842c", taper=None); a.shape(smooth([(.92, -.34, "c"), (1.20, -.34, "c"), (1.20, .22, "c"), (1.06, .40), (.92, .22, "c")]), "#c9d3df", .050, shade="#4a5666", sa=.6, sdx=.05, sdy=.05, sblur=.04)


@act("10")
def s10(f):
    """So they stick it on the wall, next to the lunch menu."""
    q = f.q; ph = q * 3.4; b = abs(math.sin(math.pi * ph)); hit = b < .28; P_ = np.array([4.95, -.09, 0]); N_ = np.array(WI.NOTE) + np.array([-.10, .0, .42]); h = f.local(4.9, P_, N_); k = 1 - b
    man(f, "bev", P_, zf=.6, look=-.7, looky=-.4, turn=-.6, lid=.30, mouth="smile", ht=-5, lean=-4, hl=(h[0] + .75 + .25 * (1 - k), h[1] + .50 - .30 * (1 - k)), sl="hold", rl=-120 - 40 * k, pl=hammer, hr=(.95, 2.2), front="l")
    if hit: c = px(f, N_); f.front.append(rays(f, c[0], c[1], 60, 170, 12, "#fff2a0", .95, 14, int(ph)))
    f.shake = .20 * (1 if hit else 0); spot(f, np.array(WI.NOTE) + np.array([-.3, 0, 0]), 1.1, .16, (1.0, .92, .5)); kk = back(q, .62, .92); Q_ = np.asarray(near("10", 60, 1500, 1.75)); man(f, "hero", Q_ - np.array([0, 0, 1.52 + 1.4 * (1 - kk)]), zf=2.0, legs=False, contact=False, noshadow=True, look=.8, looky=-.5, turn=.8, ht=6, mouth="o" if q < 1.2 else "grin", open=.4, eyes="wide", brL=.12, brR=.12, lid=.1); f.focus = 3.0; f.dofk = .6


# ------------------------------------------------------------------ hello, goodbye
@act("11")
def s11(f):
    """Just the computer guy."""
    q = f.q; t = f.t; y = lerp(-3.6, -5.35, f.u); m = t * 1.9; s = math.sin(2 * math.pi * m); k = back(q, .95, 1.2); man(f, "hero", (.02, y, 0), zf=.5, march=m, ht=3 * s, lean=1.6 * s, hy=.03 * abs(s), mouth="whistle" if q < .9 else "smirk", lid=.32, lid2=lerp(.32, 1.0, k) if k > .5 else .32, brL=.08, hl=(-1.02, 2.75 + .10 * s), sl="fist", pl=toolbag, hr=(1.05, lerp(2.5 - .3 * s, .35, k)), sr="point" if k > .3 else "fist", rr=-110 if k > .3 else 80, front="r" if k > .3 else "", hair=.5)
    if q < .95: [art(f, lambda a, i=i: note_(a), f.at(4.9, np.array([.02, y, 0]), (.75 + .5 * ((q * 1.3 + i * .5) % 1), .1 - 1.3 * ((q * 1.3 + i * .5) % 1))), zf=.8, tilt=12 * math.sin(7 * q + i)) for i in range(2)]
    f.focus = abs(f.cam.loc[1] - y); f.dofk = .7


def note_(a): a.shape(oval(-.10, .20, .13, .10, rot=-.3), INK, .02); a.line([(.02, .18), (.02, -.30), (.26, -.20)], .060, taper=None)
def says(f, id, x, y, d, s, k, tail=-1, tx=0.0, size=HR, c="#ffffff", rot=0):
    if k > .02: art(f, lambda a: a.c.scale(k, k) or bubble(a, s, tail=tail, tx=tx, c=c), near(id, x, y, d), size=size, zf=4.0, tilt=rot)


@act("12")
def s12(f):
    """In he walks."""
    q = f.q; u = ss(q, 0, 1.15); m = q * 1.6; P_ = np.array([lerp(-6.35, -4.35, u), lerp(-2.62, -2.35, u), 0]); s = math.sin(2 * math.pi * m * 2); k = back(q, .30, .55); man(f, "hero", P_, zf=.20, walk=m, face=1, turn=.6, look=.5, ht=3 * s, mouth="grin", lid=.12, brL=.10, brR=.10, hr=(1.05, lerp(2.4, .10, k)), sr="open", rr=-80 + 22 * math.sin(16 * q), front="r", hl=(-.92, 2.8), sl="fist", pl=toolbag, hair=.4); f.focus = 4.4; f.dofk = .6


def roomwave(f, word, id, order, xs, at={}):
    q = f.q; t = f.t; R_ = {"hank": -1, "bev": 1, "chip": 1, "dot": 1}
    for i, w in enumerate(order):
        t0 = .10 + .10 * i; k = back(q, t0, t0 + .22); v = 24 * math.sin(17 * q + i); h = dict(hr=(1.08, lerp(2.4, .02, k)), sr="open", rr=-84 + v, hl=(-.38, 2.42), front="r"); seat(f, w, at.get(w), look=0, looky=.95, lid=.52, mouth=("flat", "smile", "smirk", "smile")[i], ht=2 * math.sin(2 * t + i), hy=.05, **(dict(dz=LOW + .20) if w == "bev" else {}), **h)
        P_ = np.array([*at.get(w, SEATS[w]), LOW]); art(f, lambda a, k=back(q, t0 + .12, t0 + .32): a.c.scale(max(.01, k), max(.01, k)) or bubble(a, word, tail=1), f.at(4.9, P_, (-1.15, -1.35 - (.8 if w == "bev" else 0))) + nrm(f.cam.loc - P_) * .25, size=HR * 1.05, zf=1.5, tilt=-5 + 4 * (i % 3))


@act("12b")
def s12b(f): roomwave(f, "HI!", "12b", ("bev", "chip", "dot"), None); f.focus = 5.0; f.dofk = .5; k = back(f.q, .30, .55); P_ = np.asarray(near("12b", 610, 1560, 1.8)); man(f, "hero", P_ - np.array([0, 0, 1.52]), zf=2.5, legs=False, contact=False, noshadow=True, look=.8, looky=-.2, turn=.9, ht=4, mouth="grin", lid=.12, brL=.08, brR=.08, hr=(1.30, .62), sr="open", rr=-70 + 18 * math.sin(18 * f.q), front="r")


@act("13")
def s13(f):
    """He reads the wall: the code slides over his glasses."""
    q = f.q; u = ss(q, .10, .74); lk = lerp(-.95, .95, u); dx = lerp(.32, -.32, u)

    def refl(a, p):
        ex = .15 * p["turn"] * 1.12; ey = .01
        for s, x in ((-1, -.355), (1, .375)):
            o = smooth([(x + ex - .30, ey - .26), (x + ex, ey - .31), (x + ex + .30, ey - .26), (x + ex + .27, ey + .08), (x + ex + s * .10, ey + .30), (x + ex - .16, ey + .27), (x + ex - .28, ey + .05)])
            with a.clip(o):
                a.fill(rrect(x + ex - .5, ey - .5, 1.0, 1.0, 0), "#2a1a10", .22)
                with a.at(x + ex + dx * .30, ey - .03, -3, .56): a.fill(rrect(-.50, -.32, 1.0, .64, .02), "#ffe873", .90); a.text("4739", 0, .20, .56, "#1c1a2a", SF)
                a.fill(poly([(x + ex - .10, ey + .4), (x + ex + .06, ey - .4), (x + ex + .14, ey - .4), (x + ex - .02, ey + .4)]), "#ffffff", .35)
    man(f, "hero", (3.15, 1.12, .02), zf=.6, legs=False, contact=False, look=lk, turn=.28 * lk, ht=2.5 * lk, lid=.06, mouth="smirk" if q > .5 else "flat", brL=.12, brR=.12, headover=refl, noshadow=True); f.focus = 1.5; f.dofk = 1.2


@act("14")
def s14(f): roomwave(f, "BYE!", "14", ("hank", "bev", "dot"), None, at=dict(dot=(-1.2, 3.92), bev=(-.30, 1.24))); f.focus = 5.0; f.dofk = .5


@act("15")
def s15(f):
    """Right back out, with a jump."""
    q = f.q; a = min(1, max(0, (q - .34) / .52)); h = 4 * a * (1 - a) * .46; y = lerp(-2.0, -3.3, f.u); air = a > 0 and a < 1; m = q * 2.4; s = math.sin(2 * math.pi * m); c = ss(a, .15, .42) * (1 - ss(a, .60, .88)); kw = dict(feet=((lerp(-.38, .72, c), lerp(4.74, 4.18, c), 1), (lerp(.38, 1.10, c), lerp(4.74, 4.30, c), 1))) if air else dict(march=m)
    man(f, "hero", (-.02, y, 0), lift=h, zf=.6, tilt=-9 * c, mouth="grin", eyes="happy" if air else "n", lid=.2, brL=.12, brR=.12, hl=(-1.25, lerp(2.4, .75, c)), sl="fist", pl=toolbag if False else None, hr=(1.25, lerp(2.4, .65, c)), sr="open", ht=4 * s, hair=1.0, contact=True, **kw)
    if .30 < a < .62: P_ = f.at(4.9, np.array([-.02, y, h]), (.98, 4.35)); p = px(f, P_); f.front.append(rays(f, p[0] + 30, p[1], 36, 120, 9, "#ffe98a", .95, 13, 4))
    f.focus = abs(f.cam.loc[1] - y); f.dofk = .5


# ------------------------------------------------------------------ the call
@act("16")
def s16(f):
    q = f.q; k = back(q, .05, .30); P_ = HERO + np.array([-.02, -.05, 0]); s = wob(f.t, 1.4, 1); man(f, "hero", P_, zf=.6, look=-.8 if q > .35 else .7, looky=.1, turn=.35, lid=.25, mouth="smirk", ht=4, brL=.10, hr=(1.0, lerp(1.8, .52, k)), sr="hold", rr=-90, pr=phone(rot=6), front="rl", hl=(-.35, 1.55), sl="point", rl=-20 + 10 * s); cordto(f, "hero", P_, (1.0, 1.34), .15, to=HOOKP + np.array([.16, 0, -.03])); f.focus = 2.7; f.dofk = .7


@act("17")
def s17(f):
    """The cream telephone on her desk rings, she picks up."""
    q = f.q; up = ss(q, .50, .70); r = 1 - ss(q, .46, .52); C_ = np.array([-.02, .40, .768]); j = r * .010 * math.sin(75 * q); s = wob(f.t, 1.2, 1)
    seat(f, "bev", (-.10, 1.24), look=lerp(0, .2, up), looky=lerp(.95, 0, up), lid=lerp(.35, .22, up), mouth="smile" if q < .72 else "talk", open=.2 + .6 * loud(f.t), turn=-.2 * up, ht=lerp(0, -6, up) + s, brL=.06, brR=.06, hl=(lerp(-.45, -1.0, up), lerp(1.95, .56, up)), sl="hold", rl=lerp(120, -90, up), pl=phone("#efe3c8", rot=lerp(-150, 6, up), s=.92) if up > 0 else None, front="l" if up > .3 else "", hr=(.55, 2.3), zf=.35)
    if up <= 0:
        def rest(a):
            with a.at(0, 0, 90 + 200 * j): handset(a, "#efe3c8", .60)
        art(f, rest, C_ + np.array([j, -.02, .175 + abs(j)]), size=.31, zf=.4); p = px(f, C_ + np.array([0, 0, .15])); ring_marks(f, p[0], p[1], 250, q, r)
    else: cord(f, f.at(4.9, np.array([-.10, 1.24, LOW]), (-1.0, 1.32)), C_ + np.array([-.150, .02, .020]), .03, "#efe3c8", .012, hook=-.6)
    f.focus = 1.75; f.dofk = .5; f.shake = .12 * r


def mike(a, k=1.0): a.c.save(); a.c.scale(k, k); a.shape(rrect(-.62, -.42, 1.24, .84, .08), "#ffffff", .050, shade="#8f9ac4", sa=.4, sdx=.05, sdy=.05, sblur=.05); a.fill(rrect(-.62, -.42, 1.24, .30, .06), "#d8341c"); a.text("HELLO I'M", 0, -.19, .22, "#ffffff", SF); a.text("MIKE", 0, .33, .46, INK, SF); a.ink(rrect(-.62, -.42, 1.24, .84, .08), .050); a.c.restore()


@act("18")
def s18(f):
    """Says he's Mike, and puts on the badge, although nobody can see him."""
    q = f.q; tm = f.w(6, 8) - f.s.t0; k = ss(q, tm - .30, tm); on = q >= tm; s = wob(f.t, 1.2, 1); P_ = HERO + np.array([.0, -.10, 0]); a2 = f.w(6, 11) - f.s.t0; pr_ = back(q, tm + .12, tm + .35); lk = 0 if q < a2 else lerp(0, -.8, ss(q, a2, a2 + .15))
    wear = (lambda a, p: (a.c.save(), a.c.translate(-.06, 1.92), a.c.rotate(-5), mike(a, 1 + .25 * pulse(q, tm + .03, .05)), a.c.restore())) if on else None
    hl = (lerp(-1.1, -.10, k), lerp(2.3, 1.95, k)) if not on else (lerp(-.30, -1.02, ss(q, tm + .08, tm + .3)), lerp(2.05, 2.32, ss(q, tm + .08, tm + .3)))
    man(f, "hero", P_, zf=.6, tag=False, wear=wear, look=lk, turn=.25 * lk, mouth="talk", open=.15 + .7 * loud(f.t), lid=.18, brL=.10 + .06 * pr_, brR=.04, ht=3 * s - 3 * pr_, hy=-.05 * pr_, hl=hl, sl="none" if not on else "point", rl=(-25 if on else None), pl=(lambda a, r_, sd: (mike(a, .9), rig.fist(a, -.52, .10, 10, 1, .9))) if not on else None, **{a: b for a, b in EAR.items()}); cordto(f, "hero", P_, (1.0, 1.34), .16)
    if on: p = px(f, f.at(4.9, P_, (-.06, 1.92))); (f.front.append(rays(f, p[0], p[1], 150, 230, 12, "#fff2a0", .9, 13, 2)) if q < tm + .16 else None)
    f.focus = 1.95; f.dofk = .5


def palm(a, code="4739"):
    """Open glove seen from inside, the code on it in felt pen; wrist at the bottom."""
    tube(a, [(0, 1.75), (.10, 2.6), (.25, 3.6)], 1.05, "#a9d2f2", "#4f86bd", .060, "#e2f3ff"); a.shape(rrect(-.62, 1.28, 1.24, .46, .12), "#ffffff", .060, shade="#8f9ac4", sa=.5, sdx=.05, sdy=.06, sblur=.05); p = union([smooth([(-.70, .15), (-.55, -.35), (0, -.46), (.55, -.35), (.72, .15), (.66, .85), (.40, 1.36), (-.40, 1.36), (-.64, .85)])] + [capsule(x0, -.2, x1, y1, .20, .185) for x0, x1, y1 in ((-.46, -.62, -1.18), (-.15, -.20, -1.42), (.17, .24, -1.38), (.47, .64, -1.10))] + [capsule(.52, .62, 1.12, .02, .22, .19)]); a.shape(p, GLOVE_, .064, shade="#a99fc0", sa=.5, sdx=.10, sdy=.08, sblur=.08); [a.line([(x, -.42), (x + .01, -.18)], .030, "#a99fc0", .9) for x in (-.31, .01, .33)]; a.text(code, 0, .66, .92, "#1f3fae", SF); a.line([(-.52, .82), (0, .87), (.52, .80)], .045, "#1f3fae", .9)


@act("19")
def s19(f):
    q = f.q; P_ = HERO + np.array([.06, .10, 0]); s = wob(f.t, 1.4, 1); k = back(q, .0, .22); man(f, "hero", P_, zf=.6, look=-.75, looky=.55, turn=-.35, mouth="talk", open=.2 + .7 * loud(f.t), lid=.22, brL=.08, brR=.08, ht=-3, hl=(-1.0, 1.9), sl="none", tag=False, wear=lambda a, p: (a.c.save(), a.c.translate(-.06, 1.92), a.c.rotate(-5), mike(a), a.c.restore()), **EAR); cordto(f, "hero", P_, (1.0, 1.34), .12)
    art(f, palm, near("19", lerp(150, 235, k), lerp(1600, 1300, k) + 8 * s, .92), size=.115, zf=1.5, tilt=-8 + 2 * s); f.focus = 1.12; f.dofk = .5


@act("19b")
def s19b(f):
    """Matches the note on the wall. Perfect."""
    q = f.q; k = back(q, .55, .80); s = wob(f.t, 1.3, 1); P_ = np.array([4.82, -.04, 0]); lk = lerp(.85, -.1, ss(q, .42, .58)); man(f, "bev", P_, zf=.7, look=lk, looky=-.4 * (1 - k), turn=.7 * lk, mouth="talk" if q < .5 else "smile", open=.5 * loud(f.t), lid=.22, brL=.08 * k, brR=.08 * k, ht=4 * s + 6 * abs(math.sin(9 * q)) * (1 - k), hr=(lerp(.9, 1.32, k), lerp(2.2, 1.05, k)), sr="up" if k > .3 else "fist", rr=-90, hl=(-1.0, .54), sl="hold", rl=-90, pl=phone("#efe3c8", rot=6, s=.92), front="lr"); cord(f, f.at(4.9, P_, (-1.0, 1.32)), P_ + np.array([-1.2, -.9, .9]), .25, "#efe3c8"); c = back(q, .72, .92)
    if c > 0: art(f, lambda a: a.c.scale(c, c) or (a.ink(smooth([(-.55, .05, "c"), (-.15, .48, "c"), (.68, -.52, "c")], False), .36, INK, bias=0), a.ink(smooth([(-.55, .05, "c"), (-.15, .48, "c"), (.68, -.52, "c")], False), .22, "#3fcf5a", bias=0)), np.array(WI.NOTE) + np.array([-.25, .26, -.40]), size=.30, zf=1.0)
    f.focus = 2.4; f.dofk = .6


@act("20")
def s20(f):
    """Are you sure? Y or Y."""
    q = f.q; p_ = ss(q, .34, .46) * (1 - ss(q, .62, .74)); T_ = np.array([3.27, .20, .848 + .16 * (1 - ss(q, .30, .46)) + .02 * (q > .64) * ss(q, .62, .8) * 6]); C_ = np.array([3.06, .376, 1.02]); press = q > .44
    seat(f, "chip", (3.62, 1.36), look=-.5, looky=.8, lid=.40, mouth="smirk", ht=-6, zf=.35, dz=-.03)
    art(f, lambda a: big_hand(a, "#f7f0dc", "#a8906a", 0), T_ + np.array([0, -.02, 0]), size=.085, zf=.8, tilt=0); spot(f, C_, .62, (.10 + .55 * pulse(q, .50, .07)), (.4, 1.0, .6))
    if press:
        def scr(a): a.fill(rrect(-1.2, -.86, 2.4, 1.72, 0), "#06180f"); a.text("SENT!" if int(q * 9) % 3 or q > .72 else "", 0, .26, 1.05, "#b8ffd0", SF); a.text("THANKS, MIKE", 0, .62, .28, "#57ff9a", SF); [a.line([(-1.2, -.86 + .06 * i), (1.2, -.86 + .06 * i)], .012, "#000000", .35, taper=None) for i in range(29)]
        panel(f, banner("sent%d" % (int(q * 14) % 2 or q > .72), 2.4, 1.72, scr, 220), C_, (1, 0, 0), (0, 0, 1), .44, .32, "back", slack=.25)
    f.shake = .25 * pulse(q, .47, .05); f.focus = 1.15; f.dofk = .5


@act("21")
def s21(f):
    """Ten million dollars fly to New York."""
    q = f.q; A, B = px(f, WI.city(*LA)), px(f, WI.city(*NY)); u = ss(q, .10, 1.28); P_ = arc(A, B, .46); e = glowline(f, P_, u, "#ffd23f", 16); P0, P1 = WI.city(*LA), WI.city(*NY); m = (P0 + P1) / 2 + np.array([0, -.55, 1.15 * .46 * np.linalg.norm(P1 - P0) * .95]); path = bezier(P0 + np.array([0, -.1, 0]), P0 * .6 + m * .4 + np.array([0, 0, .35]), P1 * .6 + m * .4 + np.array([0, 0, .35]), P1 + np.array([0, -.1, 0]))
    for i in range(6):
        v = ss(q - .13 * i, .08, 1.05)
        if 0 < v < 1: art(f, winged(q + i * .13), path(v) + np.array([0, -.10 - .02 * i, 0]), size=.23, zf=2.0, tilt=lerp(-28, 32, v))
    k = pulse(q, 1.30, .16) + .45 * (q > 1.30); spot(f, P1, .9, k * .9, (1.0, .85, .35)); spot(f, P0, .5, .45, (1.0, .7, .3))
    if q > 1.24: c = px(f, P1); f.front.append(rays(f, c[0], c[1], 70 + 120 * (q - 1.24), 190 + 200 * (q - 1.24), 16, "#fff2a0", max(0, 1 - 1.6 * (q - 1.26)), 14, 3)); confetti(f, P1 + np.array([0, -.25, 0]), f.s.t0 + 1.26, 60, 2.2, 5, 1.4, .06, ("#7fb06a", "#a8d48c", "#ffd23f", "#ffffff"))
    f.focus = 4.2; f.dofk = .3


def winged(t):
    def g(a):
        w = 26 * math.sin(24 * t)
        for s in (-1, 1):
            with a.at(s * .30, -.10, -s * (18 + w), s, 1): a.shape(smooth([(0, 0, "c"), (.30, -.42), (.92, -.62), (.80, -.36), (.88, -.18), (.66, -.12), (.62, .06), (.34, .06)]), "#ffffff", .050, shade="#a9b8d8", sa=.5, sdx=.05, sdy=.05, sblur=.05)
        bundle(a, 1.0)
    return g


# ------------------------------------------------------------------ no gun, no mask
OUTP = np.array([-.66, -1.42, 0.0])
@act("22")
def s22(f):
    """No gun: his pockets are empty."""
    q = f.q; k = back(q, .06, .30); s = wob(f.t, 1.4, 1)
    def pk(a, p):
        for sd in (-1, 1): L = .10 + .62 * k; o = smooth([(sd * .42, 2.62, "c"), (sd * .74, 2.60, "c"), (sd * (.80 + .30 * k), 2.62 + L), (sd * (.62 + .30 * k), 2.70 + L), (sd * (.46 + .24 * k), 2.62 + L * .9)]); a.shape(o, "#ffffff", .046, shade="#a99fc0", sa=.5, sdx=.05, sdy=.05, sblur=.05); (a.line([(sd * .62, 2.75), (sd * (.70 + .2 * k), 2.60 + L * .7)], .022, "#a99fc0"))
    man(f, "hero", OUTP, zf=.6, over=pk, look=0, mouth="smirk" if q > .3 else "o", open=.3, brL=.12 * k, brR=.12 * k, lid=.15, ht=5 * k, hy=-.02, hl=(lerp(-.7, -1.28, k), lerp(2.5, 3.0, k)), hr=(lerp(.7, 1.28, k), lerp(2.5, 3.0, k)), sl="fist", sr="fist", rl=60, rr=120, front="lr", sq=.03 * math.sin(9 * q)) ; P_ = f.at(4.9, OUTP, (1.55, 3.2)); (art(f, moth, P_ + np.array([.10 * math.sin(9 * q), 0, .9 * max(0, q - .25)]), size=HR * .9, zf=.8, tilt=20 * math.sin(16 * q)) if q > .25 else None); f.focus = 3.7; f.dofk = .8


def moth(a):
    for s in (-1, 1): a.shape(smooth([(0, 0), (s * .30, -.28), (s * .42, -.02), (s * .24, .10), (s * .26, .26), (0, .08)]), "#d8c8a8", .036, shade="#8a7a5a", sa=.5, sdx=.03, sdy=.03, sblur=.03)
    a.line([(0, -.10), (0, .20)], .070)


@act("22b")
def s22b(f):
    """No mask: that is his real face."""
    q = f.q; k = back(q, .06, .30) * (1 - back(q, .60, .70)); s = math.sin(40 * q) * math.exp(-9 * max(0, q - .62)) * (q > .60)
    def pull(a, p): x = .80 + .62 * k; o = smooth([(.60, .12, "c"), (.90, .22), (x, .30), (x + .02, .44), (.92, .56), (.62, .72, "c")]); (a.fill(o, SKIN), a.inner(o, SKIN_SH, .5, .04, .05, .05), a.line([(.62, .13), (.90, .22), (x, .30), (x + .02, .44), (.92, .56), (.62, .72)], .060, taper=(.3, .3)), a.line([(.82, .36), (x - .10, .37)], .024, "#a5809a")) if k > .05 else None
    man(f, "hero", OUTP, zf=.6, headover=pull, hx=.03 * k + .03 * s, ht=8 * k + 4 * s, look=.9, turn=.1 * s, looky=.1, mouth="grit" if k > .3 else "smirk", lid=.10, brL=.12, brR=.0, hr=(.98 + .55 * k, .46 + .1 * (1 - k)), sr="fist", rr=180, gr=-1, hl=(-.95, 2.3), front="r", cheeks=.0); f.focus = 1.75; f.dofk = .8


@act("23")
def s23(f):
    """The telephone gives him his dime back."""
    q = f.q; k = back(q, .55, .85); P_ = np.array([-.42, -.02, -.20]); T0 = np.array([.255, .28, 1.09]); s = wob(f.t, 1.6, 1); top = (lerp(.95, .92, k), lerp(1.55, .18, k)); hp = f.local(4.9, P_, T0 + np.array([0, -.06, -.02])); hx_, hy_ = lerp(hp[0], .95, k), lerp(hp[1], .32, k)
    man(f, "hero", P_, zf=.6, look=.8, looky=lerp(.9, -.1, k), turn=.45, mouth="o" if q < .55 else "grin", open=.35, eyes="wide" if q > .55 else "n", lid=.12, brL=.14 * k, brR=.14 * k, hr=(hx_, hy_), sr="hold" if q > .35 else "open", rr=lerp(-20, -80, k), hl=(-.9, 2.1), front="r", ht=5 + 2 * s, tag=True, pr=(lambda a, r_, sd: a.c.translate(.0, -.30) or dime(a, .26)) if q > .42 else None)
    if q < .42: y = min(1, q / .16); art(f, lambda a: dime(a, .20), T0 + np.array([0, -.08, .10 * (1 - y) + .012 * abs(math.sin(22 * q)) * math.exp(-6 * q)]), size=.22, zf=.6); p = px(f, T0); (f.front.append(rays(f, p[0], p[1], 60, 130, 10, "#fff2a0", .9, 11, 2)) if .12 < q < .26 else None)
    if k > .5: glint(f, f.at(4.9, P_, (hx_, hy_ - .55)) + np.array([0, -.2, 0]), .30, .9 * (.6 + .4 * math.sin(12 * q)), 20 * q)
    f.focus = 1.75; f.dofk = .5


import act7b                                                             # noqa: the second half registers itself here
