"""What everybody does in the submarine film, pictures 01 to 26 (workshop and harbor). The dive is in act5b.py."""
from kit5 import *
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
def tick(q, a, b): return min(1.0, max(0.0, (q - a) / (b - a)))


# ------------------------------------------------------------------ workshop
def hub(id, x, y, dist): return dp(id, x, y, dist)


@act("01")
def s01(f, t=None):
    """He undoes the last wheel of the boss's truck, under a hole the shape of the boss."""
    t = f.t if t is None else t; st = math.sin(2 * math.pi * 1.55 * t - .6); H_ = dp("01", 632, 1722, 3.02); pos = gp("01", 262, 1915); k = dict(lean=-3 + 5 * st, ht=5 - 3 * st, mouth="grit" if st > .1 else "grin", lid=.22, lid2=.16, look=.7, looky=.7, browA=.3, front="r")
    k.update(tool(f, "hero", pos, H_, wrench(2.5), 2.5, "r", off=9 * st)); f.card("hero", pos, zf=.9, **k)
    f.front.append(rays(f, *px(f, H_)[:2], 80, 150, 12, "#fff4c8", .8 * max(0, st) ** 6, 9, 3)); bird(f, dp("01", 640, 1124, 3.9), .15, tilt=6 * math.sin(3 * t)); M.shaft(f, .9); f.focus = 3.2; f.dofk = .6


@act("02")
def s02(f):
    """The truck lands on bricks; he rolls its wheels away."""
    q = f.q; hit = f.s.t0 + .15; k = out(q, 0, f.d, 1.3); pos = lerp(gp("02", 500, 1560), gp("02", 1010, 1590), k); R = .43; w = pos + np.array([-.02, 0, 0]) + .60 * f.cam.r * 1.0; w = np.array([w[0], w[1], 0]); ph = q * 2.1
    f.card("hero", pos, zf=.6, walk=ph, face=1, lean=9, ht=-3, mouth="smile", lid=.3, look=.6, hl=(1.05, 1.65 + .08 * math.sin(9 * q)), hr=(1.35, 1.40 + .08 * math.sin(9 * q + 1)), sl="open", sr="open", rl=20, rr=20, front="lr")
    f.draw(lambda a: wheel2(a, 1.0, 360 * k * .75), 1.0, w - .02 * f.cam.f, size=R, zf=.6)
    for i, (x, y) in enumerate(((640, 1290), (900, 1230))): FX.ring(f, gp("02", x, y, .02), (0, 0, 1), .2, 1.2, hit, .7, n=26, size=(.08, .38), alpha=.6, seed=i)
    f.shake = .9 * math.exp(-7 * max(0, q - .15)) * (q > .15); f.focus = 3.6; f.dofk = .7


@act("03")
def s03(f):
    """The same wheel goes onto the submarine."""
    q = f.q; st = math.sin(2 * math.pi * 1.9 * q); H_ = dp("03", 658, 1135, 2.65); pos = gp("03", 900, 1500); k = dict(lean=-2 - 5 * st, ht=-6 + 3 * st, mouth="grin", lid=.18, lid2=.14, look=-.8, looky=.3, browA=.3, front="l")
    k.update(tool(f, "hero", pos, H_, wrench(1.55), 1.55, "l", off=-10 * st)); f.card("hero", pos, zf=.6, **k); f.front.append(rays(f, *px(f, H_)[:2], 70, 135, 12, "#fff4c8", .85 * max(0, st) ** 6, 8, 3)); f.focus = 2.8; f.dofk = .7


@act("03b")
def s03b(f):
    """There it stands: a submarine on truck wheels."""
    q = f.q; k = back(q, .10, .45); s = math.sin(2 * math.pi * 1.1 * q); pos = gp("03b", 700, 1640)
    f.card("hero", pos, zf=.6, lean=-5 + 2 * s, ht=-5 + 3 * s, mouth="smile" if q > .3 else "smirk", lid=.32 + .6 * blink(q, .95), look=-.4 if q < .7 else .4, hl=(lerp(-1.0, -1.95, k), lerp(2.2, .55, k) + .05 * s), sl="open", rl=lerp(-120, -165, k), hr=(1.05, 2.15), browL=.08, browR=.10)
    dome(f); bird(f, dp("03b", 468, 612, 7.0), .16, tilt=4 * s); G = f.thing("y"); [glint(f, MO.world(G, P), .7, math.sin(math.pi * tick(q, t0, t0 + .45)), 40 * q) for P, t0 in (((1.16, 1.55, .55), .35), ((-1.16, 1.55, .55), .62), ((0, 2.3, 3.05), .85))]; M.shaft(f, .55); f.focus = 4.6


BWH = (-.09, .72)


@act("04")
def s04(f):
    """The boss marches in, whistle first, and stops dead."""
    q = f.q; k = out(q, 0, .66, 1.5); A = gp("04", 1290, 1560); pos = lerp(A, gp("04", 760, 1690), k); see = ss(q, .60, .76); hop = .11 * max(0, math.sin(math.pi * tick(q, .66, .90))); t = f.t; blow = (.55 + .45 * abs(math.sin(9 * q))) * (1 - see)
    f.card("boss", pos, lift=hop, zf=.5, walk=None if q > .66 else q * 2.5, face=-1, lean=lerp(-4, 7, see), browA=.8 * (1 - see), mouth="flat", eyes="drop" if q < .60 else "wide", lid=.3, look=lerp(-.3, -.8, see), looky=-.2 * see, hl=(-1.35, 2.2 + .25 * math.sin(16 * q) * (1 - see)), hr=(1.35, 2.2 - .25 * math.sin(16 * q) * (1 - see)), sq=.05 * pulse(q, .94, .06), browL=.16 * see, browR=.16 * see, hat=1 + .28 * pulse(q, .74, .09), over=lambda a, p: mic_whistle(a, p, blow, t))
    dome(f); M.shaft(f, .6); f.focus = 5.0


@act("05")
def s05(f):
    """Gulp."""
    q = f.q; t = f.t; pos = np.array([-.30, -2.60, 0]); inh = ss(q, .16, .42); gone = q > .44; g = tick(q, .46, 1.05); hic = pulse(q, 1.22, .07)

    def over(a, p):
        if not gone:
            with a.at(p["hx"], p["hy"] + .6, p["ht"]):
                with a.at(-.12 + .06 * inh, .17, 0, -(.64 - .34 * inh), .64 - .34 * inh): C6.whistle(a)
        elif g < 1: C6.gulp(a, g)
        if q > 1.16: toot_mouth(a, p, max(hic, .55 * pulse(q, 1.46, .07)), t)
    f.card("boss", pos, zf=.6, eyes="wide", mouth="o" if q < .44 or 1.14 < q < 1.36 else "flat", open=.75 * inh if q < .44 else .35, look=0 if q > .5 else -.5, looky=.9 * ss(q, .5, .7) * (1 - ss(q, 1.12, 1.2)), browA=0, browL=.16, browR=.16, hy=-.08 * inh * (q < .44) - .05 * hic, sq=-.03 * inh * (q < .44) + .05 * pulse(q, .50, .08) - .03 * hic, hl=(lerp(-1.4, -.45, ss(q, .5, .7)), lerp(1.9, 1.75, ss(q, .5, .7))), sl="open", rl=lerp(-120, -20, ss(q, .5, .7)), hr=(1.5, 1.45), sr="open", rr=-60, front="l", flush=.35 * ss(q, .5, 1.2), hat=1 + .20 * hic + .10 * pulse(q, .46, .06), over=over, sweat=tick(q, .8, 1.6))
    f.shake = .3 * hic; f.focus = 2.6; f.dofk = 1.2


@act("06")
def s06(f):
    """He yells, and it whistles."""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 3.1 * q); pos = gp("06", 800, 1690); t = f.t; arm = back(q, 0, .16)
    f.card("boss", pos, zf=.5, lean=-7 + 3 * v, ht=-4 * v + 1.5 * j, mouth="yell", open=.25 + .75 * v, flush=.55 + .35 * v, browA=1.0, lid=.2, look=-.7, looky=-.1, vein=ss(q, .2, .4), hl=(lerp(-1.2, -1.98, arm), lerp(2.2, .72, arm) - .12 * j), sl="point", rl=-172 + 5 * j, hr=(1.55, 1.25 + .25 * j), sr="fist", sq=.03 * v, hat=1 + .07 * v, over=lambda a, p: toot_mouth(a, p, v, t), steam=.5 * ss(q, .3, .6))
    dome(f); M.shaft(f, .5); f.focus = 4.2; f.shake = .10 * v


@act("07")
def s07(f):
    """One wheel wobbles and squeaks, like every shopping cart."""
    q = f.q; k = pulse(q, .13, .07); rest = ss(q, .20, .42); pos = gp("07", 1085, 1600); P = dp("07", 700, 1190, 2.5); fx, fy = f.local("boss", pos, P, size=HR) if False else f.local("boss", pos, P); w = max(0, 1 - k); ft = (lerp(fx + .1, -.9, rest if q > .13 else 1 - tick(q, 0, .12)), lerp(fy, 4.14, rest if q > .13 else 1 - tick(q, 0, .12))); v = loud(f.t)
    f.card("boss", pos, zf=.6, lean=9 - 10 * rest, mouth="yell", open=.2 + .7 * v, flush=.6, look=-.9, looky=.5, browA=1.0, hl=(-1.5, 1.2), hr=(1.5, 1.3), legfn=C.bent({-1: ((-.75, 3.55), ft), 1: ((.55, 3.55), (.46, 4.14))}, turn=(-10 * (1 - rest), 0)), over=lambda a, p: toot_mouth(a, p, v, f.t))
    a = 34 * math.sin((q - .14) * 21) * math.exp(-(q - .14) * 1.25) if q > .14 else 0; I = []; cx, cy = 520, 1010
    if q > .14:
        e = math.exp(-1.1 * (q - .14))
        for s in (-1, 1):
            for i in range(3): r = 255 + 38 * i + 14 * math.sin(33 * q + i); c0 = 0 if s > 0 else math.pi; I.append(([(cx + r * math.cos(c0 + b), cy + r * .92 * math.sin(c0 + b)) for b in np.linspace(-.30, .30, 9)], 15 - 3 * i, INK, .75 * e)); I.append(([(cx + r * math.cos(c0 + b), cy + r * .92 * math.sin(c0 + b)) for b in np.linspace(-.30, .30, 9)], 8 - 1.5 * i, "#fff27a", e))
        f.front.append(ink_lines(f, I))
    if q > .12: f.front.append(rays(f, 720, 1200, 40, 120, 11, "#ffffff", .9 * math.exp(-10 * (q - .12)), 9, 2))
    f.shake = .7 * k; f.focus = 2.6; f.dofk = .8


@act("08")
def s08(f):
    """The whole company under its banner. He chews gum."""
    q = f.q; s = math.sin(2 * math.pi * 2.6 * q); f.card("boss", gp("08", 500, 1330), zf=.5, lean=3 * s, mouth="grin", eyes="happy", browA=0, hl=(-1.3, 2.1), hr=(1.75, .35 + .10 * s), sr="point", rr=-28, over=lambda a, p: toot_mouth(a, p, .5 * pulse(q, .9, .08), f.t))
    for n, x, y, d in (("bun", 330, 1400, 0), ("laugher", 95, 1420, 1), ("beard", 215, 1475, 2)): h = .16 * abs(math.sin(2 * math.pi * 2.6 * q + d)); f.card(n, gp("08", x, y), zf=.5, ht=wob(q, 1.3, 2, d), look=.5, hl=(-.30 - h, 1.75), hr=(.30 + h, 1.75), sl="open", sr="open", rl=-60, rr=-120, front="lr", **(dict(plans=False) if n == "bun" else {}))
    r = .10 + .42 * ss(q, .15, 1.5); pos = gp("08", 850, 1800); f.card("hero", pos, zf=.6, lean=-4, ht=-4, mouth="o", open=.1, lid=.42 + .6 * blink(q, .5), look=-.7, hl=(-.95, 2.1), hr=(1.0, 2.1), over=lambda a, p: turn(a, p["hx"] + .02, p["hy"] + .50, 0, lambda b: (b.c.scale(-1, 1), C.bubble(b, r))))
    dome(f); M.shaft(f, .8); f.focus = 5.0


@act("08b")
def s08b(f):
    """One cable, one island."""
    q = f.q; u = ss(q, .25, 1.45); L = [(304, 1048), (430, 1072), (520, 1040), (620, 965), (720, 904)]; x, y = (float(np.interp(u * 4, range(5), [p[i] for p in L])) for i in (0, 1)); c = f.cam; P = dp("08b", x, y, 3.2); pos = gp("08b", 150, 1900) + np.array([0, .3, 0])
    k = dict(lean=-6, ht=-6, mouth="talk", open=.2 + .5 * loud(f.t), browA=.4, look=.8, looky=-.4, hl=(-1.3, 2.1), front="r"); LS = max(2.6, math.hypot(*(np.array(f.local("boss", pos, P)) - [.88, 1.36])) - .70); k.update(tool(f, "boss", pos, P, lambda a: (a.shape(capsule(-.4, 0, LS, 0, .075, .045), "#e8c48e", .05, shade="#7a4a1c", sa=.5), a.shape(oval(LS, 0, .12), "#d8261c", .04)), LS, "r")); f.card("boss", pos, zf=.6, over=lambda a, p: toot_mouth(a, p, .8 * pulse(q, 1.70, .08), f.t), **k)
    X0, Y0, _ = px(f, P); f.front.append(rays(f, X0, Y0, 26, 60, 10, "#ffd23f", .9 * (1 - tick(q % .4, 0, .4)), 6, 2)); f.focus = 3.4; f.dofk = .6


@act("13")
def s13(f):
    """Three wise old engineers, and him with his bubble gum."""
    q = f.q; Y = -1.15; pop = 1.45; r = .14 + .56 * ss(q, .10, pop) if q < pop else 0.0; gum = q >= pop; s = wob(q, 1.1, 2)
    f.card("bun", (-1.04, Y + .16, 0), zf=.5, lid=.5, look=.8 if q > .5 else 0, ht=wob(q, .7, 2)); f.card("beard", (-.44, Y, 0), zf=.5, lid=.42, look=.8 if q > .5 else 0, ht=s, mouth="flat"); f.card("laugher", (.19, Y - .02, 0), zf=.5, ht=3 + s + (8 * math.exp(-5 * (q - pop)) * math.sin(36 * (q - pop)) if gum else 0))
    pos = np.array([.80, Y - .10, 0]); f.card("hero", pos, zf=.5, lean=-4, ht=-5, mouth="o" if not gum else "smirk", open=.15, lid=.30 if not gum else .5, look=-.5, hl=(-.95, 2.1), hr=(1.0, 2.1), over=(lambda a, p: turn(a, p["hx"] + .02, p["hy"] + .50, 0, lambda b: C.bubble(b, r))) if not gum else None)
    if gum: x, y, _ = px(f, f.at("hero", pos, (.75, .5))); f.front.append(rays(f, x, y, 60, 150, 14, "#ff8fc0", .95 * math.exp(-9 * (q - pop)), 11, 4)); confetti(f, f.at("hero", pos, (.75, .5)), f.s.t0 + pop, 26, 1.8, 4, .4, .045, ("#ff8fc0", "#ffb3d6"))
    f.focus = 4.0


@act("14")
def s14(f):
    """The boss puts an empty box on his desk."""
    q = f.q; hit = .52; k = inn(q, .12, hit, 2.0); P = np.array([4.42, .30, .845]); Q = P + np.array([.25, -.1, .62 * (1 - k)]) * [1 - k, 1 - k, 1]; w = .5 * math.exp(-9 * max(0, q - hit)) * math.sin(38 * (q - hit)) if q > hit else 0; pb = gp("14", 900, 1650); sz_ = .19
    f.draw(lambda a: C6.box(a, wob=w), 0.0, Q, size=sz_, zf=.5, contact=q > hit)
    h1, h2 = (f.local("boss", pb, Q + np.array([dx, 0, .16])) for dx in (-.18, .20)); th = ss(q, .78, .98); j = math.sin(2 * math.pi * 3.2 * q)
    f.card("boss", pb, zf=.8, lean=-8 * (1 - th) + 4 * th, mouth="scowl" if q < .8 else "grin", browA=1.0 if q < .8 else .5, lid=.35, look=-.8, hl=tuple(lerp(np.array(h1), np.array([-1.35, 2.2]), th)), hr=tuple(lerp(np.array(h2), np.array([1.75, .70 + .14 * j]), th)), sl="open", sr="open" if th < .5 else "point", rl=-120, rr=lerp(-100, -20, th), front="l", flush=.15, over=lambda a, p: toot_mouth(a, p, .7 * pulse(q, 1.72, .08), f.t))
    f.card("hero", gp("14", 165, 1690), zf=.7, lean=-2 - 4 * pulse(q, hit + .05, .10), ht=wob(q, .8, 3) + 6 * pulse(q, hit + .05, .08), lid=.42 if q > hit + .3 else .20, look=.8, looky=.2, mouth="flat", hl=(-.95, 2.1), hr=(.95, 2.1), browL=.12 * ss(q, hit, hit + .1), browR=.12 * ss(q, hit, hit + .1), sweat=tick(q, .9, 2.0))
    if q > hit: FX.ring(f, P, (0, 0, 1), .15, .75, f.s.t0 + hit, .6, n=22, size=(.04, .16), alpha=.6)
    f.shake = .5 * pulse(q, hit + .03, .06); f.focus = 3.7


@act("15")
def s15(f):
    """Take them off. No."""
    q = f.q; s = math.sin(2 * math.pi * 3.4 * q); pb, ph = gp("15", 300, 1660), gp("15", 800, 1680); v = .5 + .5 * s
    f.card("boss", pb, zf=.5, lean=6 + 2 * s, mouth="yell", open=.3 + .4 * v, flush=.45, look=.8, browA=1.0, hl=(-1.4, 1.5), hr=(1.55, 1.15 + .12 * s), pr=lambda a, r, sd: turn(a, 0, 0, -62 + 5 * s, lambda b: C.wrench(b, 1.9)), rr=-20, sr="fist", front="r", over=lambda a, p: toot_mouth(a, p, .8 * v, f.t))
    f.card("hero", ph, zf=.5, lean=3, ht=7 * s, mouth="flat", eyes="shut", hl=(.42, 1.72), hr=(-.42, 1.92), sl="fist", sr="fist", rl=8, rr=188, front="lr"); dome(f); M.shaft(f, .4); f.focus = 4.0


@act("16")
def s16(f):
    """He tightens the bolt instead."""
    q = f.q; st = math.sin(2 * math.pi * 1.7 * q + .4); H_ = dp("16", 505, 1125, 2.75); pos = gp("16", 830, 1640); k = dict(lean=2 - 6 * st, ht=-4 + 3 * st, mouth="grin", lid=.30, lid2=.24, look=-.7, looky=.3, browA=.3, front="l")
    k.update(tool(f, "hero", pos, H_, wrench(1.7), 1.7, "l", off=-11 * st)); f.card("hero", pos, zf=.6, **k); f.front.append(rays(f, *px(f, H_)[:2], 80, 160, 12, "#fff4c8", .9 * max(0, st) ** 6, 9, 3)); f.focus = 2.9; f.dofk = .8


# ------------------------------------------------------------------ harbor
def on_slip(x, y): return np.array([x, y, MO.slip_z(y)])


@act("17")
def s17(f):
    """The others make theirs smooth and shiny."""
    q = f.q; s = math.sin(2 * math.pi * 2.6 * q); S_ = .40
    for i, (n, x, y, hz) in enumerate((("bun", -5.35, 1.3, 0), ("beard", -5.15, -1.35, 1))):
        pos = on_slip(x, y); P = np.array([x - .95, y - .1 + .35 * s * (1 if i else -1), pos[2] + 1.55 + .15 * s]); h = f.local(n, pos, P, hr=S_); f.card(n, pos, size=S_, zf=1.2, hl=h, sl="fist", pl=cloth, rl=-140, look=-.7, ht=3 * s, lean=-3, hr=(.9, 2.2), front="l", mouth="smile", **(dict(plans=False) if n == "bun" else {}))
    f.card("laugher", (-4.35, -4.0, .02), size=S_, zf=.5, ht=3 * s, hl=(-1.45, .9 + .1 * s), hr=(1.45, .9 - .1 * s), sl="open", sr="open", rl=-150, rr=-30) if False else None
    c = f.thing("b"); [glint(f, MO.world(c, P), 1.6, math.sin(math.pi * tick(q, t0, t0 + .5)), 50 * q) for P, t0 in (((1.2, -1.5, 2.2), .15), ((1.1, 3.5, 2.2), .45), ((.4, 1.9, 3.6), .75))]; f.focus = 12.0


@act("18")
def s18(f):
    """It slips into the water like something born there."""
    q = f.q; c = f.thing("b"); N = MO.world(c, (0, 6.6, .4)); hit = f.s.t0 + .02; splash(f, (N[0], -9.0, SEA + .1), hit, 7.5, 420, (.02, .10), 2, 3.0, (.5, 1.3), 4.6, (.1, -.35, 1)); g = np.random.default_rng(5); pts = [(c["x"] + s * (1.3 + .4 * abs(g.normal())), y, .85) for y in np.arange(N[1], -6.0, .5) for s in (-1, 1)]; foam(f, pts, (.45, 1.15), .9); f.shake = .35 * math.exp(-3 * q); f.focus = 12.0


@act("19")
def s19(f):
    """A whale. It could be family."""
    q = f.q; f.amb = (.26, .52, .66); f.clear = 2.2; f.fogk = 1.25; f.glows = [((0, -4, 33), 1.6, (.7, .95, 1.0), 6.0)]; P = np.array([-.35 - 1.35 * f.u, -.6, 29.0 + .20 * math.sin(1.7 * q + 1)]); f.draw(lambda a: C6.whale(a, f.t * 1.6, look=.6), 0.0, P, size=1.02, zf=1.0, noshadow=True, tilt=2 * math.sin(1.5 * q)); bubbles(f, lambda t: P + np.array([-1.4, -.3, 1.2]), 16, 1.5, 3, .25, (.02, .10)); f.snow = .8


@act("20")
def s20(f):
    """Twice as fast."""
    c = f.thing("b"); x1 = c["x"] + 7.0; g = np.random.default_rng(7); n = 60; X_ = np.linspace(x1, x1 - 26, n); age = (x1 - X_) / 29.0; foam(f, [(x, c["y"] + s * (.5 + 2.2 * a), max(0, 1 - a * 1.1)) for x, a in zip(X_, age) for s in (-1, 1)], (.55, 1.9), .9, seed=2); P = np.array([x1 - .6, c["y"], SEA + .2]); [spray(P + np.array([-.6 * i, 0, 0]), (17, 1.5 * s, 4.2), f.t - .10 * i - .05, 26, 40 + int(f.t * 30) % 3 + i, (.35, .8), (.10, .32), ("#ffffff", "#d8f2ff"), 9.8, 1.8)(f) for i in range(8) for s in (-1, 1)]
    X0 = float(gp("20", 540, 1500, SEA)[0])                                # its wave reaches the quay
    for i, dx in enumerate((-1.1, -.35, .45, 1.2)): splash(f, (X0 + dx, -.55, SEA + .5), f.s.t0 + .84 + .06 * i, 6.2 - .5 * abs(i - 1.5), 420, (.010, .055), 20 + i, 1.3, (.4, .85), 0, (.10, .16, 1))
    wind_lines(f, 900, 1130, 9, .55, 4, 3600, dirn=1); f.shake = .5 * math.exp(-5 * max(0, f.q - .9)) * (f.q > .9); f.focus = 20.0


@act("21")
def s21(f):
    """His comes up the ramp like a wet dog."""
    q = f.q; c = f.thing("y"); f.wheel = -360 * (c["y"] + 5.2) / (2 * math.pi * CD.WR); f.wheelblur = 24; crew(f, c, mouth="smile", ht=4 * math.sin(16 * q), lid=.3); dome(f, c=c); g = np.random.default_rng(int(f.t * 30) % 4)
    for i in range(7): P = MO.world(c, ((-1) ** i * g.uniform(.3, 1.1), g.uniform(-2.0, 2.4), 1.0)); spray(P, (0, 0, -.4), f.t - .02 - .06 * i, 14, 60 + i, (.2, .5), (.02, .05), ("#e6f8ff", "#a8dcf0", "#ffffff"), 9.8, .35)(f)
    for s in (-1, 1):
        for y in CD.WY: spray(MO.world(c, (s * 1.2, y - .3, .25)), (s * .8, -2.4, 2.4), f.t - .10, 22, 80 + int(f.t * 15) + s, (.25, .6), (.02, .07), ("#ffffff", "#cfeef8"), 9.8, .9)(f)
    foam(f, [(c["x"] + s * g.uniform(.6, 1.9), g.uniform(-4.4, -2.2), .7 * (1 - f.u * .6)) for s in (-1, 1) for _ in range(9)], (.2, .6), .7); f.shake = .12; f.focus = 9.0


def offs(a, x, y, fn):
    with a.at(x, y): fn(a)


@act("22")
def s22(f):
    """The one policeman of the island has waited years for this."""
    q = f.q; w = ss(q, .42, .60); s = math.sin(34 * q) * (1 - w); pp = gp("22", 235, 1690)
    h1 = tuple(lerp(np.array([.55 + .05 * s, 1.72 + .03 * s]), np.array([1.58, -.28]), back(w, 0, 1) if 0 < w < 1 else w))
    f.draw(lambda a: C6.police(a, f.t, .6, {-1: (-.42, 1.98) if w < .5 else (-1.0, 2.5), 1: h1}, {1: (lambda b: offs(b, .60 * w, 0, lambda b_: C6.ticket(b_, 5 * w))) if w > .25 else (lambda b: b.shape(capsule(-.05, -.42, .12, .25, .06, .05), "#2f6fd8", .04)), **({-1: lambda b: C6.ticket(b, -8)} if w <= .25 else {})}, look=.5 if w < .3 else .9), 4.9, pp, size=HR, zf=.6)
    f.card("hero", gp("22", 870, 1720), zf=.6, look=-.8, lid=.42, mouth="flat" if q > .5 else "smirk", ht=wob(q, 1.0, 3), hl=(-.95, 2.1), hr=(.95, 2.1), lean=2, browL=.12 * w, browR=.12 * w); dome(f); f.focus = 4.4
    if w > .5: P = dp("22", 470, 900, 4.6); x, y, _ = px(f, f.at(4.9, pp, (2.15, -.92))); f.front.append(rays(f, x, y, 150, 230, 14, "#fff4c8", .9 * math.exp(-7 * (q - .52)), 10, 3))


def laughs(f, id, L, m="grin", phones=False):
    """A row of islanders who laugh: (x, y, kind, turn)."""
    for i, (x, y, kind, tn) in enumerate(L):
        b = abs(math.sin(2 * math.pi * 2.4 * f.q + 1.1 * i)); H_ = {-1: (-.85, 2.3 - .15 * b), 1: (1.45, 1.05 - .15 * b)} if tn > 0 else {-1: (-1.45, 1.05 - .15 * b), 1: (.85, 2.3 - .15 * b)}; pr = {}
        if phones and i % 2: H_ = {-1: (-.95, 2.3), 1: (.95 * (1 if tn > 0 else 1), .75)} if tn > 0 else {1: (.95, 2.3), -1: (-.95, .75)}; pr = {(1 if tn > 0 else -1): lambda b_: hold(lambda c: C6.phone(c, back_=True), .40)(b_, 0, 1)}
        f.draw(lambda a, kind=kind, H_=H_, pr=pr, tn=tn, b=b: C6.islander(a, kind, f.t, H_, turn=tn, m=m, props=pr, tilt=-7 + 14 * b if not pr else 3 * b), 4.9, gp(id, x, y), size=HR * (1 if i % 3 else .95), zf=.5, lift=.06 * b)


@act("23a")
def s23a(f):
    laughs(f, "23a", ((845, 1570, 4, -1), (1000, 1720, 0, -1), (600, 1750, 1, -1)), phones=True); f.card("hero", gp("23a", 205, 1660), zf=.6, look=.7, lid=.45, mouth="smirk", ht=wob(f.q, .9, 2), hl=(-.95, 2.1), hr=(.95, 2.1)); f.focus = 5.0


@act("23")
def s23(f):
    """Now it is official."""
    q = f.q; y0 = 985 + 22 * math.sin(11 * q); S_ = .235; pos = dp("23", 890, 1890, 3.0); P = dp("23", 895 + 14 * math.sin(7 * q), y0, 3.05); x, y = f.local(4.9, pos, P, hr=S_); L = 1.35; an = math.atan2(y - 1.3, x + .6); H_ = {-1: (x - L * math.cos(an), y - L * math.sin(an)), 1: (1.05, 2.45)}
    f.draw(lambda a: C6.islander(a, 3, f.t, H_, turn=-.5, m="grin", props={-1: lambda b: turn(b, 0, 0, math.degrees(an), lambda c: C6.brush(c, 1.35)), 1: lambda b: turn(b, .05, .80, 3 * math.sin(6 * q), C6.bucket)}, tilt=-6), 4.9, pos, size=S_, zf=.9); f.focus = 3.4; f.dofk = .6


@act("24")
def s24(f):
    """Everybody wants the fast one."""
    q = f.q
    for i in range(7):
        x = .1 + i * 1.02 - .35 * q; tn = -1; f.draw(lambda a, i=i: C6.sailor(a, f.t + i, -.8, {-1: (-.9, 2.5), 1: (.9, 2.5 - (.9 if i % 3 == 1 else 0))}, m=("smile", "grin", "smile")[i % 3], lid=.3, walk=(q * 1.6 + .31 * i) % 1), 4.9, (x, .55 + .05 * (i % 2), 0), size=.47, zf=.5)
    f.card("hero", (-5.05, 5.6, 0), zf=.6, size=.47, look=.8 * math.sin(5 * q), lid=.4, mouth="flat", hl=(-.95, 2.1), hr=(.95, 2.1)); f.focus = 14.0; foam(f, [(x, -3.95, .35) for x in np.arange(-8, 6, .7)], (.12, .3), .5)


@act("25")
def s25(f):
    """One. And he does not look happy."""
    q = f.q; k = q / f.d; pos = lerp(gp("25", 880, 1690), gp("25", 560, 1710), k); f.draw(lambda a: C6.sailor(a, f.t, -.7, {-1: (-.80, 2.65), 1: (.80, 2.65)}, m="frown", lid=.62, walk=q * 1.5 % 1, tilt=-7, sweat_=tick(q, .2, .9)), 4.9, pos, size=HR * 1.05, zf=.6); dome(f); f.focus = 4.0


@act("26")
def s26(f):
    """His friends did well."""
    q = f.q; b = [abs(math.sin(2 * math.pi * 2.5 * q + d)) for d in (0, 1.3)]; f.draw(lambda a: C6.sailor(a, f.t, 0, {-1: (-.80, 2.65), 1: (.80, 2.65)}, m="frown", lid=.66, tilt=4 * math.sin(3 * q), sweat_=tick(q, 0, 1.0)), 4.9, gp("26", 540, 1600), size=HR, zf=.5)
    for i, (x, tn) in enumerate(((205, 1), (875, -1))): f.draw(lambda a, i=i, tn=tn: (C6.sailor(a, f.t, .5 * tn, {-tn: (-tn * .95, 2.2 - .2 * b[i]), tn: (tn * .55, 1.55 - .1 * b[i])}, m="grin", lid=.15, tilt=tn * (4 - 9 * b[i])), turn(a, tn * .55, 1.50 - .1 * b[i], 6 * math.sin(20 * q), lambda c: C6.money(c, 4)), rig.fist(a, tn * .52, 1.55 - .1 * b[i], -60 if tn > 0 else -120, tn, .95)), 4.9, gp("26", x, 1720), size=HR, zf=.6, lift=.05 * b[i])
    f.focus = 4.2


from act5b import *      # noqa: the dive
