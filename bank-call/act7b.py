"""Pictures 24 to 48: the money, the diamonds, the trip home, the party, the lawyer, the FBI, the judge and the telephone booth again."""
from act7 import *


# ------------------------------------------------------------------ easy to find
def sweeps(f, S, a=.30):
    for x0, y0, amp, sp, ph, w in S: b = x0 + amp * math.sin(sp * f.t + ph); beam_light(f, (x0 * .6 + 540 * .4, 1500), (b, y0), 14, w, (.85, .92, 1.0), a)


@act("24")
def s24(f):
    """A mountain of money, and he tries to hide it behind his arms."""
    q = f.q; t = f.t; P_ = np.array([-.35, -1.85, 0]); s = math.sin(2 * math.pi * 1.7 * q); k = ss(q, .9, 1.15); sweeps(f, ((150, -80, 420, 1.3, 0, 90), (930, -120, 420, 1.1, 2, 100)), .26)
    man(f, "hero", P_, zf=.6, look=lerp(.9 * math.sin(4.2 * q), .0, k), looky=-.2, turn=.4 * math.sin(4.2 * q) * (1 - k), hl=(-1.62, .95 + .10 * s), hr=(1.62, .95 - .10 * s), sl="open", sr="open", rl=-170, rr=-10, mouth="whistle" if q < 1.1 else "grin", lid=.12, brL=.12, brR=.12, sweat=.25 + .35 * ((q * .9) % 1), ht=4 * s, lean=2 * s, footx=(-.62, .62), hair=.3); bills(f, lambda u: np.array([lerp(-2.8, 2.8, (u * 7.3) % 1), .2, 6.2 - 6.4 * u]), 26, .30, 5, .22, .5, "front", slack=.5); f.focus = 6.0; f.dofk = .5
    for i, (x, z) in enumerate(((-.9, 2.2), (.7, 3.0), (.1, 4.3), (1.3, 1.4))): glint(f, (x, .1, z), .45, max(0, math.sin(5 * t + 2.1 * i)) ** 3, 15 * i)


def newspaper(a, holes=True):
    im = FX.img("news"); o = rrect(-1.15, -1.45, 2.3, 2.9, .03); a.shape(o, "#f4efe0", .06); a.c.drawImageRect(im, skia.Rect.MakeXYWH(-1.13, -1.43, 2.26, 2.86), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)) if False else None; a.text("THE DAILY NEWS", 0, -1.06, .40, INK, SF); a.line([(-1.02, -.94), (1.02, -.94)], .030, taper=None); a.text("NOTHING", 0, .62, .74, INK, SF); a.text("TO SEE HERE", 0, 1.12, .50, INK, SF); [a.fill(rrect(-1.0, 1.20 + .09 * i, 2.0 - .3 * (i % 2), .04, .01), "#8a8678") for i in range(2)]; a.line([(0, -1.45), (.02, 1.45)], .020, "#8a8678", .7, taper=None)
    for s in (-1, 1): h = oval(s * .36, -.32, .27, .25); a.fill(h, "#ffffff"); a.ink(h, .050)


@act("25")
def s25(f):
    """He hides behind a newspaper with two holes. Three searchlights find him at once."""
    q = f.q; t = f.t; P_ = np.array([.12, -1.35, 0]); hit = q > .72; k = ss(q, .55, .72); T_ = f.at(4.9, P_, (0, .1)); c = px(f, T_); w = lerp(0, 1, k)
    for i, (x0, y0) in enumerate(((60, -60), (1020, -80), (540, -140))): X_ = lerp(c[0] + (420 - 380 * i) * math.cos(3 * q + i), c[0], w); Y_ = lerp(c[1] - 420, c[1] + 40, w); beam_light(f, (x0, y0), (X_ + (X_ - x0) * .5, Y_ + (Y_ - y0) * .5), 26, 190 if hit else 130, (1.0, .97, .85), .34)
    spot(f, T_, 1.2, .55 * w); lk = .9 * math.sin(6 * q) if not hit else 0; man(f, "hero", P_, zf=.6, legs=True, hl=(-1.12, .85), hr=(1.12, .85), sl="none", sr="none", look=0, hy=.06, footx=(-.30, .30), eyes="wide", sq=.05 * pulse(q, .76, .05))
    def np_(a): newspaper(a); r = .10 if hit else .125; [(a.fill(oval(s * .36 + .11 * lk, -.31, r, r * 1.1), INK), a.fill(oval(s * .36 + .11 * lk - .03, -.35, .035), "#ffffff")) for s in (-1, 1)]; [rig.fist(a, s * 1.10, .55, 200 if s < 0 else -20, -s, .95) for s in (-1, 1)]
    j = .02 * math.sin(60 * q) * hit; art(f, np_, f.at(4.9, P_, (j * 2, .12)) + np.array([0, -.12, 0]), zf=.9, tilt=1.5 * math.sin(3 * q)); f.focus = 3.1; f.dofk = .6; f.shake = .15 * pulse(q, .74, .06)
    if hit: f.front.append(rays(f, c[0], c[1], 330, 520, 20, "#fff2a0", .9 * max(0, 1 - 2.2 * (q - .74)), 16, 2))


# ------------------------------------------------------------------ diamonds
GTOP = .80
@act("26")
def s26(f):
    """He pours the diamonds onto the velvet."""
    q = f.q; t = f.t; P_ = np.array([.02, 1.02, -.12]); s = wob(t, 1.5, 1); H_ = np.array([.30, .30, 1.42]); h = f.local(4.9, P_, H_); man(f, "hero", P_, zf=.25, legs=False, contact=False, look=.25, looky=.95, turn=.15, lid=.10, mouth="grin", eyes="n", brL=.13, brR=.13, ht=-4 + 2 * s, hr=(h[0] + .10, h[1] - .25 + .05 * s), sr="hold", rr=200, hl=(-.95, 1.35), sl="open", rl=-60, front="lr", hair=.4)
    art(f, lambda a: a.c.rotate(128) or pouch(a), H_ + np.array([.0, -.02, .02 + .012 * math.sin(20 * t)]), size=.27, zf=.9); art(f, lambda a: rig.fist(a, 0, 0, 200, 1, .95), H_ + np.array([.10, -.04, .0]), size=.27, zf=1.0); stones(f, bezier(H_ + np.array([-.09, -.03, -.08]), H_ + np.array([-.20, -.06, -.12]), H_ + np.array([-.24, -.10, -.35]), (.04, .02, GTOP + .03)), 44, .026, 4, 1.6, .018); g = np.random.default_rng(int(t * 10)); [glint(f, (g.normal(0, .16), g.normal(0, .08), GTOP + .04), .10 + .12 * g.random(), .9, g.uniform(0, 90)) for _ in range(5)]; f.focus = 1.6; f.dofk = .6; spot(f, (0, 0, GTOP + .1), .5, .16, (.7, .9, 1.0))


@act("27")
def s27(f):
    """One huge eye."""
    q = f.q; k = back(q, .0, .20); P_ = np.array([.05, .92, -.14]); man(f, "hero", P_, zf=.25, legs=False, contact=False, look=.0, looky=.4, lid=.12, eyes="wide", mouth="grin", brL=.14, brR=.02, ht=3, hr=(.92, 1.15), sr="hold", rr=-90, pr=None, hl=(-.72, 1.05), sl="hold", front="lr", noshadow=True)
    L_ = f.at(4.9, P_, (.37, .02)) + np.array([0, -.35, 0])
    def big(a): a.shape(rrect(.02 - .10, .84, .24, 1.05, .08), "#f2c14a", .060, shade="#8a5a14", sa=.5, sdx=.05, sdy=.03, sblur=.05); o = oval(0, 0, .90); a.fill(o, "#fff6ea"); a.inner(o, "#a99fc0", .5, .08, .10, .10); a.ink(oval(0, 0, .60, .66), .05); a.fill(oval(0, 0, .60, .66), "#ffffff"); i = .05 * math.sin(9 * f.t); a.rad(oval(i, .06, .37), (i, .06), .37, ["#7a4a20", "#c8843a", "#5a2c10"], [0, .6, 1]); a.fill(oval(i, .06, .19), INK); a.fill(oval(i - .12, -.09, .10), "#ffffff"); gem_at(a, i + .02, .10, .10); a.ink(oval(i, .06, .37), .03); a.fill(poly([(-.55, .6), (-.05, -.86), (.12, -.86), (-.38, .72)]), "#ffffff", .20); a.ink(o, .19, INK); a.ink(o, .11, "#f2c14a", bias=.2); a.ink(oval(0, 0, .83), .03)
    art(f, big, L_ + np.array([0, 0, -.4 * (1 - k)]), size=.23 * (.6 + .4 * k), zf=1.0); art(f, lambda a: gem(a, .55), L_ + np.array([-.34, -.12, -.20]), size=.20, zf=1.0, tilt=10 * math.sin(5 * q)); glint(f, L_ + np.array([-.36, -.2, -.12]), .16, .9, 60 * q); f.focus = 1.3; f.dofk = .6


def gem_at(a, x, y, s):
    with a.at(x, y): gem(a, s)


@act("28")
def s28(f):
    """Diamonds on one side, a car tyre on the other: the same weight."""
    q = f.q; s = wob(f.t, .9, 1); lk = lerp(-.95, .95, ss(q, .75, 1.05)); P_ = np.array([.0, 1.0, .06]); man(f, "hero", P_, zf=.25, legs=False, contact=False, look=lk, turn=.6 * lk, looky=.35, lid=.08, mouth="smirk" if q < .8 else "o", open=.35, brL=.12, brR=.12, ht=4 * lk, hl=(-1.22, 1.45), hr=(1.22, 1.45), sl="open", sr="open", rl=-120, rr=-60, front="lr", hair=.3); g = np.random.default_rng(int(f.t * 9)); [glint(f, (-.52 + g.normal(0, .08), .10, 1.10 + .03 * g.random()), .09 + .12 * g.random(), .9, g.uniform(0, 90)) for _ in range(3)]; f.focus = 2.5; f.dofk = .5
    for x, t0, s_ in ((325, .25, "$8,000,000"), (800, .85, "1 TIRE")): k = back(q, t0, t0 + .22); k > 0 and art(f, lambda a, k=k, s_=s_: a.c.scale(k, k) or tag_(a, s_), near("28", x, 1610, 2.0), size=.255, zf=1.0, tilt=3 * math.sin(3 * q + x))


def tag_(a, s): w = .34 + .23 * len(s); a.shape(rrect(-w / 2, -.34, w, .68, .10), "#fffdf4", .056, shade="#a99fc0", sa=.4, sdx=.05, sdy=.05, sblur=.05); a.text(s, 0, .19, .54, "#2f7a3a" if "$" in s else INK, SF)


@act("28b")
def s28b(f):
    """He hugs the tyre."""
    q = f.q; P_ = np.array([.86, .72, -.14]); s = wob(f.t, 1.6, 1); man(f, "hero", (.62, .95, .24), zf=.22, contact=False, look=-.2, looky=.7, turn=-.2, lid=.30, mouth="smile", eyes="happy" if q > .45 else "n", ht=-8 + 2 * s, lean=-2, hl=(-.95, 1.55), sl="none", hr=(.95, 1.55), sr="none", brL=.1, brR=.1)
    glint(f, (.52, -.1, 1.36), .30, .8 * pulse(q, .55, .2), 20)
    [art(f, heart, f.at(4.9, np.array([.62, .95, .24]), (-.7 + .6 * i, -1.1 - 1.1 * ((q + .33 * i) % 1))), size=.16, zf=1, tilt=12 * math.sin(6 * q + i)) for i in range(3) if q > .35]; f.focus = 1.6; f.dofk = .6


def heart(a, s=.8, c="#ff4d6a"): h = smooth([(0, .75 * s, "c"), (-.75 * s, .02), (-.60 * s, -.50 * s), (-.22 * s, -.52 * s), (0, -.22 * s, "c"), (.22 * s, -.52 * s), (.60 * s, -.50 * s), (.75 * s, .02)]); a.shape(h, c, .07, shade="#8a1230", sa=.5, sdx=.08, sdy=.08, sblur=.06, lite="#ffc0cc", la=.8)


# ------------------------------------------------------------------ flying home
@act("29")
def s29(f):
    """The suitcase rides the belt; a diamond falls out and he puts his foot on it."""
    q = f.q; P_ = np.array([-.62, -1.05, 0]); s = wob(f.t, 1.8, 1); u = min(1, q / .42); D0, D1 = np.array([.12, -.66, .74]), np.array([-.17, -1.12, .05]); st = ss(q, .42, .58); g = D0 + (D1 - D0) * u + np.array([0, 0, .55]) * 4 * u * (1 - u) * .35 - np.array([0, 0, 0]); f_ = f.local(4.9, P_, D1)
    if st < .95: art(f, lambda a: gem(a, .34), g + np.array([0, 0, .06 * abs(math.sin(14 * q)) * (u >= 1)]), size=.30, zf=.8, tilt=300 * q); glint(f, g + np.array([0, -.1, .06]), .22, .9, 90 * q)
    man(f, "hero", P_, zf=.6, look=-.8 if q > .5 else .8, looky=-.5 if q > .5 else .9, turn=-.3 if q > .5 else .4, eyes="n", lid=.15, mouth="whistle" if q > .5 else "o", open=.4, brL=.14, brR=.14, ht=3 * s, feet=((-.38, 4.74, -1), (lerp(.38, f_[0] - .30, st), 4.74 - .5 * math.sin(math.pi * st), 1)), hl=(-.62, 2.5), hr=(.62, 2.5), sl="none", sr="none", front="LR", lean=-2, sweat=.3 + .3 * q, tag=False)
    if q > .5: [art(f, lambda a, i=i: note_(a), f.at(4.9, P_, (-.75 - .6 * ((q * 1.3 + i * .5) % 1), .1 - 1.2 * ((q * 1.3 + i * .5) % 1))), zf=.8) for i in range(2)]
    f.focus = 2.9; f.dofk = .6


@act("30")
def s30(f):
    """The suitcase has its own seat, a seat belt, and gets the peanuts."""
    q = f.q; s = wob(f.t, 1.3, 1); P_ = np.array([-.62, -.02, -.16]); kn = ((-.44, 4.18, -1), (.44, 4.18, 1)); man(f, "hero", P_, zf=.45, feet=kn, contact=False, look=.75, looky=.6, turn=.6, ht=9 + 2 * s, lean=5, lid=.35, mouth="smile", eyes="happy" if q > .55 else "n", hr=(1.52, lerp(1.30, 1.18, abs(math.sin(9 * q)))), sr="open", rr=12, hl=(-.72, 2.25), front="r", tag=False, headover=mask_)
    f.shake = .05; art(f, nuts, (.06, -.42, .82 + .008 * s), size=.24, zf=.8, noshadow=False); f.focus = 2.4; f.dofk = .5


def mask_(a, p): a.shape(smooth([(-.74, -.92, "c"), (-.40, -1.05), (0, -.98), (.40, -1.05), (.74, -.92, "c"), (.70, -.60), (.36, -.50), (0, -.66), (-.36, -.50), (-.70, -.60)]), "#7a3ab0", .050, shade="#2f1250", sa=.5, sdx=.07, sdy=.07, sblur=.06, lite="#c9a0f0", la=.7); a.text("Zzz", 0, -.68, .28, "#ffffff", SF)
def nuts(a): a.shape(poly([(-.52, -.40), (.52, -.40), (.44, .42), (-.44, .42)]), "#2f55d6", .056, shade="#14246a", sa=.5, sdx=.06, sdy=.05, sblur=.05, lite="#a8bcff", la=.7); a.text("PEANUTS", 0, .12, .30, "#ffffff", SF); [a.shape(oval(x, y, .13, .10, rot=r), "#e0a45a", .036) for x, y, r in ((-.25, -.46, .3), (.05, -.54, -.4), (.30, -.44, .8))]


# ------------------------------------------------------------------ a whole week
@act("31")
def s31(f):
    """A new code on the wall every day, on top of the old one."""
    q = f.q; n = 7; dt = .205; Q0 = np.array(WI.NOTE); r = np.array([0, -1.0, 0]); im = ["note%d" % i for i in (3, 4, 5, 6, 7, 8, 9)]; g = np.random.default_rng(8); hit = 0
    for i in range(n):
        t0 = .06 + dt * i; k = min(1, max(0, (q - t0) / .09)); a_ = g.uniform(-13, 13); o = np.array([-.03 - .012 * i, g.uniform(-.22, .22), g.uniform(-.13, .15)])
        if k > 0: wallpic(f, FX.img(im[i]), Q0 + o + np.array([-.45, 0, .1]) * (1 - k), r, .92 * (1.35 - .35 * k), .675 * (1.35 - .35 * k), a_, "back" if k >= 1 else "front", slack=.3); hit = max(hit, pulse(q, t0 + .10, .035))
    i = min(n - 1, max(0, int((q - .06) / dt))); fr = ((q - .06) / dt) % 1; P_ = np.array([4.95, .12, 0]); T_ = f.local(4.9, P_, Q0 + np.array([-.1, -.20, .12])); b = math.sin(math.pi * min(1, fr * 1.6)); man(f, "bev", P_, zf=.6, look=-.7, looky=-.3, turn=-.6, lid=.42, mouth="flat", ht=-4 - 3 * b, lean=-3, hl=(lerp(T_[0], -.95, b), lerp(T_[1], 1.05, b)), sl="open", rl=-160, hr=(.95, 2.2), front="l"); f.shake = .22 * hit
    d = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")[i]; art(f, lambda a: bubble_day(a, d, fr), near("31", 190, 330, 2.0), size=.30, zf=5.0, tilt=-5); f.focus = 2.3; f.dofk = .5


def bubble_day(a, d, fr): k = 1 + .18 * max(0, 1 - fr * 4); a.c.scale(k, k); a.shape(rrect(-.62, -.62, 1.24, 1.24, .08), "#fffdf4", .060, shade="#a99fc0", sa=.35, sdx=.05, sdy=.05, sblur=.05); a.fill(rrect(-.62, -.62, 1.24, .34, .06), "#d8341c"); a.ink(rrect(-.62, -.62, 1.24, 1.24, .08), .060); a.text(d, 0, .40, .72, INK, SF); [a.line([(x, -.74), (x, -.50)], .08, taper=None) for x in (-.32, .32)]


def ban(a):
    a.shape(rrect(-3.0, -.62, 6.0, 1.24, .05), "#fffdf4", .05); a.text("1,000 DAYS", 0, -.04, .74, "#d8341c", SF); a.text("WITHOUT A ROBBERY", 0, .46, .46, INK, SF); [a.fill(oval(-2.75 + .5 * i, y, .07), ("#ff4d4d", "#ffd23f", "#3fa7ff", "#5fd35a")[(i + j) % 4]) for i in range(12) for j, y in enumerate((-.50, .52))]
def party(f, who, at, dz=LOW, hatc="#ff5aa0", over=None, **k):
    y = {"bev": -2.35, "chip": -1.55, "dot": -1.62, "hank": -1.18}[who]
    def ho(a, p): hat_(a, hatc, y=y + .25, rot=-8 if who in ("bev", "hank") else 9); (over(a, p) if over else None)
    seat(f, who, at, dz=dz, headover=ho, **k)


@act("32")
def s32(f):
    """They celebrate one thousand days without a robbery."""
    q = f.q; t = f.t; b = lambda p, sp=2.3: abs(math.sin(math.pi * sp * q + p)); wallpic(f, banner("ban", 6.2, 1.4, ban, 160), (2.15, 5.70, 3.12), (1, 0, 0), 3.7, .84, -2, "back", slack=.4)
    party(f, "chip", (3.0 + .78, 1.60), -.10 + .10 * b(0), "#3fa7ff", mouth="grin", hr=(1.05, .15), hl=(-1.05, .30), sr="open", sl="open", front="lr", ht=5 * math.sin(8 * q), look=-.4, lid=.1); party(f, "hank", (2.02, 1.55), -.12 + .08 * b(1.2), "#5fd35a", mouth="grin", hr=(.98, 1.9), hl=(-1.1, .35), sl="open", front="l", ht=-5 * math.sin(7 * q), look=.5); party(f, "bev", (3.0, 1.75), .06 + .10 * b(.6), "#ffd23f", mouth="yell", open=.6 + .4 * b(.6), hr=(1.0, -.2), hl=(-1.0, -.2), sl="open", sr="open", front="lr", eyes="happy")
    party(f, "dot", (1.35, 3.92), LOW + .06 * b(.3), "#ff5aa0", mouth="smile", hr=(1.0, .2), sr="open", front="r"); art(f, lambda a: cake(a, t), (2.98, .52, .78), size=.25, zf=.45, noshadow=False); confetti(f, (3.0, 1.2, 2.2), f.s.t0 - .25, 120, 4.0, 5, 2.2, .06); confetti(f, (2.2, .8, 2.0), f.s.t0 + .35, 90, 3.6, 9, 2.0, .06); f.focus = 5.0; f.dofk = .3


@act("32b")
def s32b(f):
    """No idea. The party horn goes off."""
    q = f.q; t = f.t; u = max(0, math.sin(2 * math.pi * 1.15 * q)) ** .5; P_ = (3.36, 1.42)
    def ho(a, p):
        with a.at(.10, .64, -4): horn(a, u)
    party(f, "bev", P_, .02, "#ffd23f", over=ho, mouth="o", open=.2, eyes="happy" if u > .5 else "n", cheeks=.9 * u, look=.4, ht=4 * math.sin(5 * q), hl=(-.92, 1.9), hr=(.95, 2.0)); party(f, "chip", (4.72, 2.2), -.05 + .08 * abs(math.sin(8 * q)), "#3fa7ff", mouth="grin", hr=(1.0, .1), sr="open", front="r", look=-.5); party(f, "hank", (2.75, 2.35), -.08 + .06 * abs(math.sin(7 * q)), "#5fd35a", mouth="grin", look=.6); confetti(f, (3.6, .9, 2.35), f.s.t0 - .30, 130, 2.6, 12, 1.6, .045); f.focus = 2.4; f.dofk = .6


# ------------------------------------------------------------------ keep his mouth shut
@act("33")
def s33(f):
    """At home with eight million dollars and nobody to tell."""
    q = f.q; s = wob(f.t, 3.0, 1); P_ = np.array([-.10, .16, .02]); tp = max(0, math.sin(2 * math.pi * 3.2 * q)); man(f, "hero", P_, zf=.5, look=.9 * math.sin(3.3 * q), looky=.2, turn=.3 * math.sin(3.3 * q), mouth="tight", lid=.1, eyes="n", brL=.10, brR=.10, cheeks=.25 + .2 * q, flush=.10 + .12 * q, hl=(-.30, 1.92), hr=(.34, 1.98), sl="fist", sr="fist", feet=((-.40, 4.74, -1), (.42, 4.74 - .22 * tp, 1)), ht=2 * s, hy=.01 * s, sweat=.2 + .3 * q, tag=False); g = np.random.default_rng(int(f.t * 9)); [glint(f, (g.normal(0, .15), -.62, .50 + .10 * g.random()), .10 + .14 * g.random(), .9, g.uniform(0, 90)) for _ in range(3)]; f.focus = 3.2; f.dofk = .5


@act("34")
def s34(f):
    """It almost comes out by itself."""
    q = f.q; k = ss(q, .05, 1.1); j = .03 * k * math.sin(70 * q); P_ = np.array([.0, .20, .0]); man(f, "hero", P_, zf=.5, look=.2 * math.sin(20 * q), looky=-.1, eyes="wide", mouth="tight", cheeks=.4 + 1.0 * k + .10 * math.sin(34 * q), flush=.25 + .75 * k, brL=.14, brR=.14, hx=j, ht=3 * math.sin(38 * q) * k, hl=(-.62 + j, lerp(1.5, .86, ss(q, .35, .6))), hr=(.62 + j, lerp(1.5, .86, ss(q, .45, .7))), sl="open", sr="open", rl=-20, rr=200, front="lr", sweat=.4 + .4 * ((q * 1.4) % 1), hair=1.0 * k, tag=False, over=None, headover=lambda a, p: (rig.steam(a, -1.0, .10, -1, f.t, k), rig.steam(a, 1.0, .10, 1, f.t, k)) if k > .45 else None); f.focus = 1.55; f.dofk = .8; f.shake = .14 * k


# ------------------------------------------------------------------ the old lawyer
LAWP = np.array([.02, .98, -.12])
@act("35")
def s35(f):
    """He empties his bag on the old lawyer's desk."""
    q = f.q; s = wob(f.t, 1.5, 1); man(f, "law", LAWP, zf=.35, legs=False, contact=False, look=-.4, looky=.8, turn=-.2, mouth="o" if q > .35 else "flat", open=.4, eyes="wide" if q > .35 else "n", lid=.2, brL=.12 * (q > .35), brR=.12 * (q > .35), hl=(-.75, 2.35), hr=(.75, 2.35)); P_ = np.array([-.78, -.72, 0]); H_ = np.array([-.30, -.36, 1.38]); h = f.local(4.9, P_, H_); man(f, "hero", P_, zf=.6, look=.8, looky=.4, turn=.7, mouth="grin", lid=.12, brL=.14, brR=.14, ht=4 + 2 * s, lean=6, hr=(h[0], h[1] - .1), sr="hold", rr=-20, hl=(-.98, 2.3), front="r", tag=False); art(f, lambda a: a.c.rotate(140) or pouch(a), H_ + np.array([.03, -.03, .0]), size=.28, zf=.9); stones(f, bezier(H_ + np.array([.10, 0, -.06]), H_ + np.array([.25, .1, -.08]), H_ + np.array([.24, .3, -.30]), (-.10, .02, .88)), 46, .034, 4, 1.7, .025); g = np.random.default_rng(int(f.t * 10)); [glint(f, (-.1 + g.normal(0, .16), 0, .90 + .05 * g.random()), .14 + .14 * g.random(), .9, g.uniform(0, 90)) for _ in range(4)]; art(f, lambda a: [gem_at(a, .30 * math.cos(2.4 * i) * (.3 + .1 * i), -.05 * (12 - i) + .30, .13) for i in range(int(min(12, 2 + 14 * q)))], (-.10, .0, .86), size=.42, zf=.5); f.focus = 2.6; f.dofk = .5


@act("36")
def s36(f):
    """The lawyer does the sum: he is in trouble."""
    q = f.q; k = ss(q, .45, .75); s = wob(f.t, .8, 1); man(f, "law", LAWP + np.array([-.04, 0, .06]), zf=.35, legs=False, contact=False, look=0, looky=lerp(.95, 0, k), turn=0, lid=lerp(.25, .42, k), mouth="flat" if q < .8 else "frown", brL=-.03 * k, brR=.13 * k, ht=2 * s, hy=.03 * (1 - k), hl=(-.22, 1.95), hr=(.26, 2.02)); P_ = near("36", -20, 1760, 1.15); man(f, "hero", P_ - np.array([0, 0, 1.52]), zf=2.0, legs=False, contact=False, noshadow=True, look=.9, looky=-.4, turn=.9, ht=6, mouth="grin", lid=.08, brL=.14, brR=.14, hr=(1.0, 1.10), sr="up", rr=-90, front="r", tag=False); f.focus = 2.4; f.dofk = .6


def crawl(a, q, c="#27366e", cd="#0d1436"):
    """A hand that walks over the desk on two fingers; finger tips at the origin, arm to the left."""
    w = 2 * math.pi * 3.0 * q; y = -.06 * abs(math.sin(w)); tube(a, [(-4.2, -.20), (-2.4, -.95), (-.95, -.78 + y)], .62, c, cd, .060, "#7f93d8"); a.shape(rrect(-1.10, -1.06 + y, .26, .62, .08), "#ffffff", .054); [a.shape(capsule(-.36, -.52 + y, x, -.10 - .16 * max(0, math.sin(w + p)), .15, .12), GLOVE_, .054, shade="#a99fc0", sa=.5, sdx=.04, sdy=.04, sblur=.04) for x, p in ((-.12 + .16 * math.sin(w), math.pi / 2), (-.12 - .16 * math.sin(w), -math.pi / 2))]; a.shape(smooth([(-.92, -.98 + y), (-.45, -1.05 + y), (-.14, -.82 + y), (-.14, -.52 + y), (-.40, -.36 + y), (-.90, -.50 + y)]), GLOVE_, .060, shade="#a99fc0", sa=.5, sdx=.06, sdy=.06, sblur=.05); a.shape(capsule(-.55, -.90 + y, -.22, -1.06 + y, .13, .12), GLOVE_, .050)


@act("37")
def s37(f):
    """His hand walks to the telephone on its own."""
    q = f.q; u = ss(q, .05, .92); man(f, "law", LAWP + np.array([-.16, .05, .02]), zf=.35, legs=False, contact=False, look=-.95, looky=-.6, turn=-.45, lid=.18, mouth="whistle", brL=.14, brR=.14, ht=-5, hl=(-.6, 2.3), hr=(.95, 2.45), sr="none"); T_ = np.array([lerp(.18, .60, u), -.02 - .10 * u, .845]); art(f, lambda a: crawl(a, q), T_, size=.215, zf=.6, noshadow=False); f.focus = 1.8; f.dofk = .6; p = px(f, (.80, .02, 1.05)); (f.front.append(rays(f, p[0], p[1], 210, 300, 14, "#fff2a0", .8, 13, 3)) if q > .86 else None)


@act("38")
def s38(f):
    """He calls the FBI: same dial, other finger."""
    q = f.q; n_ = f.w(14, 15) - f.s.t0; s = wob(f.t, 1.2, 1); man(f, "law", LAWP + np.array([.40, -.06, .02]), zf=.35, legs=False, contact=False, look=.25 if q < n_ else -.8, looky=.8 if q < n_ else -.1, turn=0 if q < n_ else -.4, lid=.25, mouth="flat" if q < .6 else "talk", open=.15 + .6 * loud(f.t), brL=.02, brR=.10, ht=-4 + s, hl=(-.98, .62), sl="hold", rl=-90, pl=phone("#26262e", rot=6, s=.94), front="l", hr=(.62, 2.1)); cord(f, f.at(4.9, LAWP + np.array([.40, -.06, .02]), (-.98, 1.42)), (.66, .02, .90), .06); C_ = np.array([.83, -.12, .93]); g = dial_curve(q, .02, 200, .30, .30); b = math.radians(20 - g); T_ = C_ + np.array([.055 * math.cos(b), -.03, .055 * math.sin(b)]); art(f, lambda a: big_hand(a, "#27366e", "#0d1436"), T_, size=.052, zf=.8); k = back(q, n_, n_ + .2)
    if k > 0: art(f, lambda a: a.c.scale(k, k) or fbi_bub(a), near("38", 290, 330, 1.3), size=.175, zf=4.0, tilt=-5)
    f.focus = 1.6; f.dofk = .5


def fbi_bub(a): o = op_or(rrect(-1.15, -1.0, 2.3, 1.5, .36), poly([(.30, .30), (.80, .30), (1.05, 1.0)])); a.shape(o, "#ffffff", .070, shade="#a99fc0", sa=.35, sdx=.06, sdy=.06, sblur=.06); im = FX.img("fbi"); a.text("HELLO,", 0, -.42, .50, INK, SF); a.text("FBI?", 0, .26, .74, "#23428a", SF)


# ------------------------------------------------------------------ the FBI has news for the bank
@act("39")
def s39(f):
    q = f.q; s = wob(f.t, 1.2, 1); u = ss(q, .10, .35); man(f, "fedA", (-.72, 1.55, 0), zf=.35, legs=False, contact=False, look=.4, turn=.45, mouth="flat", hl=(.34, 2.02), hr=(-.34, 2.10), sl="fist", sr="fist", ht=1.5 * s, brA=.4); P_ = np.array([.20, .92, -.16]); man(f, "fedB", P_, zf=.35, legs=False, contact=False, mouth="talk" if q > .4 else "frown", open=.1 + .7 * loud(f.t), brA=.0, brL=.06, brR=.12 * u, turn=.2, ht=4 + 2 * s, hr=(lerp(.8, 1.04, u), lerp(1.9, .60, u)), sr="hold", rr=-90, pr=phone("#26262e", rot=6, s=.95), front="r", hl=(-.62, 2.32), sl="point", rl=20 + 14 * math.sin(22 * q), ears=0); cord(f, f.at(4.9, P_, (1.04, 1.40)), (.52, .02, .86), .08); f.focus = 3.3; f.dofk = .5


@act("40")
def s40(f):
    """She is still at the party when the telephone tells her."""
    q = f.q; t1 = .62; k = ss(q, t1 - .05, t1 + .25); P_ = (-.04, 1.24); s = wob(f.t, 1.3, 1)
    def ho(a, p):
        with a.at(.05, .64, 14 * k): horn(a, .55 * (1 - k)) if q < t1 + .5 else None
    party(f, "bev", P_, -.22, "#ffd23f", over=ho if q < .0 else None, look=lerp(.3, 0, k), looky=lerp(-.2, 0, k), mouth="smile" if k < .3 else "o", open=.2 + .5 * k, eyes="wide" if k > .3 else "n", lid=.2, brL=.12 * k, brR=.12 * k, ht=lerp(-7, 0, k) + s * (1 - k), turn=-.15, hl=(-1.0, .56), sl="hold", rl=-90, pl=phone("#efe3c8", rot=6, s=.92), front="l", hr=(lerp(.95, .62, k), lerp(1.2, 1.55, k)), sr="open" if k > .2 else "fist", hy=.04 * k, flush=.0)
    cord(f, f.at(4.9, np.array([*P_, -.22]), (-1.0, 1.32)), (-.16, .42, .80), .08, "#efe3c8"); confetti(f, (0, .9, 2.5), f.s.t0 - 1.1, 60, 2.2, 12, 1.2, .04) if False else None; [art(f, lambda a, i=i: a.fill(rrect(-.08, -.05, .16, .10, .01), ("#ff4d4d", "#ffd23f", "#3fa7ff", "#5fd35a")[i % 4]), (-.8 + .27 * i % 1.6, .95, 2.15 - .55 * ((f.t * .55 + i * .37) % 1) * 2.2), size=.3, zf=.6, tilt=90 * math.sin(4 * f.t + i)) for i in range(12)]; f.focus = 2.9; f.dofk = .6; f.evb = -.10 * k


@act("41")
def s41(f):
    """Everybody looks at the wall."""
    q = f.q; t = f.t; tr = f.w(15, 13) - f.s.t0; k = back(q, tr - .06, tr + .12); j = .02 * math.sin(50 * q) * (q > tr)
    for i, (w, at, dz, c) in enumerate((("hank", (-.95, 1.65), -.08, "#5fd35a"), ("bev", (.0, 1.30), -.14, "#ffd23f"), ("chip", (.98, 1.65), -.08, "#3fa7ff"), ("dot", (1.2, 3.92), LOW, "#ff5aa0"))):
        kw = dict(hl=(-1.0, .56), sl="hold", rl=-90, pl=phone("#efe3c8", rot=6, s=.92), front="lr", hr=(.86, .95), sr="open") if w == "bev" else dict(hl=(-.86, .75), hr=(.86, .75), sl="open", sr="open", front="lr"); party(f, w, at, dz + .05 * k, c, look=0, looky=0, eyes="wide", mouth="yell" if k > .3 else "o", open=.35 + .65 * k, brL=.14, brR=.14, hx=j, ht=3 * math.sin(3 * i + 1), **kw)
    art(f, lambda a: cake(a, t), (.55, .50, .78), size=.21, zf=.45, noshadow=False); p = px(f, (0, 1.4, 1.35)); zoomlines(f, p[0], p[1], 620, 40, .75 * ss(q, tr - .1, tr), "#ffffff", 3); f.shake = .35 * pulse(q, tr + .03, .07); f.focus = 4.6; f.dofk = .3


# ------------------------------------------------------------------ caught
@act("42")
def s42(f):
    """Pyjamas, front door, and he hands the bag over."""
    q = f.q; t = f.t; b = .5 + .5 * math.sin(2 * math.pi * 2.6 * t); light(f, lambda: X.flash(f.cam, (-2.2, .4, 1.6), 2.6, (1.0, .12, .10), .42 * b)); light(f, lambda: X.flash(f.cam, (2.2, .4, 1.6), 2.6, (.12, .30, 1.0), .46 * (1 - b))); k = back(q, .15, .42); P_ = np.array([.0, .52, .02]); H_ = (.0, 1.75); man(f, "hero", P_, zf=.6, pj=True, eyes="wide", look=.0, mouth="worry" if q > .3 else "o", open=.4, brL=.13, brR=.13, hl=(-.98, lerp(1.9, .28, k)), hr=(.98, lerp(1.9, .28, k)), sl="open", sr="open", rl=-105, rr=-75, front="lr", sweat=.3 + .5 * q, hair=.8, headover=None, pr=lambda a, r_, sd: (a.c.translate(.10, .55), pouch(a)))
    for i, (w, x, y, tn) in enumerate((("fedA", -.90, -.55, .8), ("fedB", .90, -.55, -.8))): man(f, w, (x, y, 0), zf=.6, look=tn, turn=tn * .9, mouth="flat", brA=.7, **({"hr": (1.15, 1.25), "sr": "open", "rr": -20, "pr": badge_, "front": "r"} if i == 0 else {"hl": (-1.10, 1.45), "sl": "none", "pl": cuffs_, "front": "l"})); f.focus = 4.2; f.dofk = .5


def badge_(a, r_, sd): a.c.translate(.20, -.18); a.shape(rrect(-.24, -.32, .48, .62, .05), "#3a2418", .046); a.shape(poly([(.17 * math.sin(k * math.pi / 5) * (1 if k % 2 == 0 else .55), -.17 * math.cos(k * math.pi / 5) * (1 if k % 2 == 0 else .55)) for k in range(10)]), "#ffd23f", .030)
def cuffs_(a, r_, sd): [(a.ink(oval(x, .28, .20), .12, INK, bias=0), a.ink(oval(x, .28, .20), .06, "#d3dbe4", bias=0)) for x in (-.24, .22)]; a.line([(-.06, .26), (.04, .26)], .07, "#d3dbe4", taper=None); rig.fist(a, 0, 0, 180, -1, .95)


@act("43")
def s43(f):
    """The best photo ever taken of him."""
    q = f.q; fl = pulse(q, .34, .05); k = back(q, .06, .24); s = wob(f.t, 1.3, 1); P_ = np.array([0, .16, 0])
    def board(a): im = FX.img("s_10"); w, h = 2.5, 1.0; o = rrect(-w / 2, -h / 2, w, h, .05); a.shape(o, "#1c1a2a", .06); a.c.drawImageRect(im, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); a.ink(o, .06); [rig.fist(a, x, .20, r, fl_, .95) for x, r, fl_ in ((-1.22, 10, 1), (1.22, 170, -1))]
    man(f, "hero", P_, zf=.6, look=0, mouth="grin", lid=.16, brL=.13, brR=.04, ht=6 * k, hl=(-1.12, 1.95), hr=(1.12, 1.95), sl="none", sr="none", tag=False, hair=.2); art(f, board, f.at(4.9, P_, (0, 1.98)) + np.array([0, -.10, 0]), zf=.6, tilt=1.2 * s, noshadow=False); f.evb = 1.6 * fl; glint(f, f.at(4.9, P_, (.30, .66)) + np.array([0, -.2, 0]), .34, .95 * pulse(q, .50, .12), 20); f.focus = 2.7; f.dofk = .6


@act("43b")
def s43b(f):
    """Ten years."""
    q = f.q; s = wob(f.t, .7, 1); P_ = np.array([.02, -.62, 0]); man(f, "hero", P_, zf=.12, look=lerp(-.6, .0, ss(q, .4, .7)), looky=lerp(-.6, .1, ss(q, .4, .7)), turn=.0, mouth="frown", lid=.38, brL=.12, brR=.12, brA=-.8, ht=5 + s, hl=(-1.25, 1.25), hr=(1.27, 1.25), sl="none", sr="none", tag=False)
    for sd, x in ((-1, -.39), (1, .39)): art(f, lambda a, sd=sd: hand_bar(a, sd), (x, -1.17, f.at(4.9, P_, (0, 1.25))[2] * .96), zf=.4, noshadow=True)
    n = min(10, int(max(0, q - .12) / .085)); wallpic(f, tally(n), (.80, .47, 1.95), (1, 0, 0), 1.0, .4, 0, "back", slack=.3); f.focus = 2.9; f.dofk = .3


def hand_bar(a, sd): [a.shape(capsule(-.20 * sd, y, .13 * sd, y + .01, .088, .085), GLOVE_, .046, shade="#a99fc0", sa=.4, sdx=.03, sdy=.03, sblur=.03) for y in (-.22, -.06, .10, .25)]
def tally(n):
    def fn(a):
        for i in range(n): b = i // 5; j = i % 5; x = -.55 + .72 * b + .12 * j; a.line([(x, -.24), (x + .02, .22)] if j < 4 else [(x - .54, .16), (x - .02, -.18)], .045, "#f4f0e2", taper=(.1, .2))
    return banner("tal%d" % n, 1.5, .6, fn, 220)


# ------------------------------------------------------------------ until the judge decides
@act("44")
def s44(f):
    """The judge takes his time."""
    q = f.q; s = wob(f.t, .6, 1); P_ = np.array([.02, .98, .30]); g = back(q, .9, 1.1); man(f, "judge", P_, zf=.3, legs=False, contact=False, look=.7 * math.sin(2.2 * q), looky=-.95, turn=.12, mouth="flat" if q < .8 else "frown", lid=.30, ht=5 + 2 * s, hl=(-.34, 1.12), sl="point", rl=-60, front="lr", hr=(1.12, 1.72 + .10 * abs(math.sin(7 * q))), sr="hold", rr=-90, pr=gavel)
    d = min(3, int(q / .32)); art(f, lambda a: thought(a, lambda b: [b.fill(oval(-.42 + .42 * i, .02, .13), INK) for i in range(d)], 1.6, .95, -1), near("44", 850, 560, 2.6), size=.28, zf=3.0); f.focus = 3.6; f.dofk = .5


def gavel(a, r_, sd): a.line([(0, .35), (0, -.75)], .20, taper=None); a.line([(0, .35), (0, -.75)], .10, "#8a4a22", taper=None); o = rrect(-.48, -1.12, .96, .46, .08); a.shape(o, "#a85a28", .054, shade="#4a2008", sa=.6, sdx=.06, sdy=.06, sblur=.05, lite="#f0b47a", la=.7); [a.shape(rrect(x, -1.16, .12, .54, .03), "#f2c14a", .036) for x in (-.40, .28)]


@act("45")
def s45(f):
    """Free, and there is a telephone right there."""
    q = f.q; u = ss(q, 0, .62); stop = q > .60; x = lerp(-1.35, .02, u); m = q * 1.9; s = math.sin(2 * math.pi * m * 2); k = back(q, .62, .80); P_ = np.array([x, -3.0, 0]); man(f, "hero", P_, zf=.6, walk=None if stop else m, face=1, look=lerp(-.2, .95, k), looky=0, turn=lerp(.5, .9, k), mouth="whistle" if not stop else "smirk", lid=lerp(.3, .12, k), brL=.14 * k, brR=.14 * k, ht=2 * s * (not stop) + 5 * k, hl=(-.95, 2.6), hr=(.95, 2.6 - .2 * s * (not stop)), tag=False, hair=.4)
    if stop: art(f, bang, f.at(4.9, P_, (-1.05, -1.60 - .15 * k)), size=.34 * max(.01, k), zf=1.0)
    p = px(f, (1.25, -1.5, 2.75)); glint(f, (1.25, -2.3, 2.62), .8, .9 * pulse(q, .78, .16), 30 * q); f.focus = 4.5; f.dofk = .5


def bang(a): a.shape(poly([(-.17, -.80), (.17, -.80), (.10, .20), (-.10, .20)]), "#ffd23f", .070); a.shape(oval(0, .50, .15), "#ffd23f", .070)


@act("46")
def s46(f):
    """His finger moves on to the next bank."""
    q = f.q; ys = lambda i: .350 - (380 + (2100 - 380 - 160) / 7 * (i + .0)) / 2100 * .70; tw = f.w(18, 3) - f.s.t0; k = ss(q, tw - .15, tw + .15); row = [.2145, .120]; y = lerp(row[0], row[1], k) + .004; T_ = np.array([.045, y, .10]); r = ss(q, tw + .30, tw + .75)
    if r > 0:
        n = max(2, int(60 * r)); A = []
        for i in range(n): b = -2.4 - 6.6 * i / 60; A.append((.262 + .222 * math.cos(b) * (1 + .02 * math.sin(3 * b)), row[1] + .030 * math.sin(b) - .002 * i / 60, .092 - .05 * abs(.262 + .2 * math.cos(b) - .2) * .4))
        x_, y_, d_ = f.cam.project(np.array(A)); f.front.insert(0, ink_lines(f, [([(float(a) / f.k, float(b) / f.k) for a, b in zip(x_, y_)], 15, "#e0261c", .95)]))
        T_ = np.array(A[-1]) if r < 1 else np.array(A[-1])
    pen = r > 0
    def hd(a): (a.line([(0, 0), (.62, .72)], .30, taper=(.35, .0)), a.line([(.05, .06), (.62, .72)], .19, "#e0261c", taper=(.3, .0))) if pen else None; big_hand(a) if not pen else (a.c.translate(.30, .28), big_hand(a))
    art(f, hd, T_ + np.array([0, -.004, .01]), size=.052, zf=.5); f.focus = .95; f.dofk = .45


@act("47")
def s47(f):
    """In goes the dime."""
    q = f.q; k = ss(q, .08, .36); S_ = np.array([.17, .335, 1.80]); T_ = S_ + np.array([.10, -.22, -.10]) * (1 - k) + np.array([0, -.03, 0]); inn_ = q > .38
    if not inn_: art(f, lambda a: dime(a, .52), T_, size=.045, zf=.5)
    else: f.front.append(rays(f, *px(f, S_)[:2], 70, 150, 12, "#fff2a0", max(0, .95 - 4 * (q - .38)), 13, 3))
    art(f, lambda a: (a.c.translate(.30, .42), big_hand(a)), T_ + np.array([.08, .0, -.10]) * ss(q, .40, .60), size=.050, zf=.6); f.focus = .75; f.dofk = .5


@act("48")
def s48(f):
    """The same man, the same booth, the same look."""
    q = f.q; d = f.d; r = f.s.t1 - f.t; k = ss(q, .10, .40) * 1.0; e = ss(r, .55, .0); s = wob(f.t, 1.1, 1); lift = ss(q, .05, .35); lk = 0 if q < 1.2 else lerp(0, -.9, ss(q, d - .45, d - .10))
    kk = back(q, .55, .80) * (1 - ss(q, d - .60, d - .25)); man(f, "hero", HERO, zf=.5, look=lk, turn=.55 * lk, lean=.8 * s + 3 * kk, hy=.05 * kk, ht=2 * s - 5 * kk, lid=lerp(.12, .34, kk), brL=.10 * kk, brR=.02, brA=.35 * kk, mouth="smirk", hl=(lerp(-.60, -.42, kk), lerp(1.75, 1.13, kk)), sl="point", rl=lerp(-60, -72, kk), front="rl", hr=(1.02, lerp(1.6, .52, lift)), sr="hold", rr=-90, pr=phone(rot=6, dx=-.02), hair=.3, tag=True); cordto(f, "hero", HERO, (1.0, 1.34), .16); f.focus = 2.95; f.dofk = .8
    a = ss(q, 1.0, 1.6)
    if a > 0: bills(f, bezier((.9, 9, 2.6), (1.9, 5, 3.6), (1.2, 1.4, 2.4), (.55, .75, 1.9)), 26, .30, 3, .62, .30, "back", a, slack=.4)
