"""The dive, the cable, the soap and the way home: pictures 27 to 50, the night of 11 and 12, and the anchor of 09 and 10."""
from kit5 import *
import act5
act, bird, wrench, tick, laughs = act5.act, act5.bird, act5.wrench, act5.tick, act5.laughs


# ------------------------------------------------------------------ the cable breaks
def whole(**k):
    """The unbroken cable: both halves as one line."""
    return np.concatenate([cable_pts(-1, **k)[::-1], cable_pts(1, **k)[1:]])


@act("09")
def s09(f):
    """The one cable, full of light, and an old anchor."""
    q = f.q; f.amb = (.30, .50, .60); f.clear = 2.6; f.glows = [((0, -1.0, 1.6), 1.5, (1.0, .95, .85), 1.6)]; f.lift = .15; pull = ss(f.u, .62, 1.0); mid = (-.10 * pull, .10 * pull * 0, .10 + .16 * pull); gl = lambda P: np.exp(-((np.mod(P[:, 0] * .55 + f.t * 3.2, 1.0) - .5) / .14) ** 2)
    tube(f, whole(end=(-.10 * pull, -.30 * pull, float(floor_z(0, 0)) + RC * .8 + .16 * pull), x0=.001), glow=gl, wires=False)
    c = f.thing("an"); mud(f, (c["x"] + .5, c["y"] + .3, .05), f.t - .4, 1.4, 16, .1, .7, (.10, .38), .5, .18, int(f.t * 0) + 3); mud(f, (c["x"], c["y"], .05), f.t - .2, 1.4, 14, .1, .5, (.08, .30), .55, .16, 8); f.focus = 4.6; f.shake = .25 * pull


@act("10")
def s10(f):
    """Snap. Dark."""
    q = f.q; t0 = .12; k = out(q, t0, t0 + .22, 2.4); on = q < t0; f.amb = tuple(np.array((.30, .50, .60)) * (1 if on else .55)); f.clear = 2.6; f.lift = .1; f.glows = [((0, -.6, 1.3), 1.4 if on else .8, (1.0, .95, .85), 1.2)]
    if not on: f.glows.append(((0, 0, .35), 5.0 * math.exp(-7 * (q - t0)), (.6, .85, 1.0), .5))
    z0 = float(floor_z(0, 0)) + RC * .8; w = .10 * math.exp(-4 * max(0, q - t0)) * math.sin(38 * (q - t0)) * (q > t0); gl = (lambda P: np.exp(-((np.mod(P[:, 0] * .55 + f.t * 3.2, 1.0) - .5) / .14) ** 2)) if on else (lambda P: np.clip(1 - (q - t0) * 6, 0, 1) * np.ones(len(P)))
    E = [(s * (.004 + .30 * k), -.06 * k * s, z0 + .16 * (1 - k) + .30 * k + s * w) for s in (-1, 1)]
    if on: tube(f, whole(end=(0, 0, E[0][2]), x0=.004), glow=gl, wires=False)
    else: [tube(f, cable_pts(s, end=e_, x0=.004 + .30 * k), glow=gl, wires=True) for s, e_ in zip((-1, 1), E)]
    zap(f, (0, 0, E[0][2]), f.s.t0 + t0, .50, 7, 4, .34, ends=E); f.shake = 1.0 * math.exp(-7 * max(0, q - t0)) * (q > t0); f.focus = 2.4; mud(f, (0, 0, .05), f.s.t0 + t0, 1.2, 22, .1, .9, (.08, .34), .45, .3, 5); bubbles(f, lambda t: (0, 0, .4), 34, .8, 5, .12, (.008, .03), 1.4, t0=f.s.t0 + t0)


# ------------------------------------------------------------------ the night without internet
_W = None


def windows():
    global _W
    if _W is None: import json; _W = json.load(open(T5 + "tex/wins.json"))
    return _W


def rings(f, amt=1.0, only=None, rmin=5.0):
    """Every lit window shows a loading ring."""
    I = [w for k, v in windows().items() for w in v if w[5] and (only is None or only(w))]; P = np.array([w[:3] for w in I], float); H_ = np.array([w[4] for w in I]); ph = np.random.default_rng(3).random(len(I))

    def fn(D, z):
        x, y, d, v = X.vis(f.cam, z, P + [0, -.12, 0], .8); l = X.Lay(f.cam)
        for i in range(len(I)):
            r = .27 * H_[i] * f.cam.fpx / d[i]
            if not v[i] or r < 1.2 or not (0 < x[i] < f.cam.W and 0 < y[i] < f.cam.H): continue
            for j in range(8): q = 2 * math.pi * j / 8; b = (j / 8 - f.t * 1.1 - ph[i]) % 1; l.c.drawCircle(float(x[i] + r * math.sin(q)), float(y[i] - r * math.cos(q)), float(r * .24), X.paint(X.rgb("#123a78"), amt * (.12 + .88 * (1 - b) ** 1.3)))
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.back.append(fn)


@act("11")
def s11(f):
    """A whole island waits for a page to load."""
    aurora(f, 1.5); rings(f); q = f.q; x, y = 540, 330; spinner(f, x, y, 118, ss(q, .10, .35), "#eafcff", 12, 17, 1.05); paint2d(f, lambda a: (a.text("LASTER ...", 0, 0, 1.0, "#ffffff", a=ss(q, .15, .4)), a.text("LOADING ...", 0, .72, .56, "#9ff0d8", a=ss(q, .15, .4))), x, y + 225, 82); f.focus = 60.0


@act("12")
def s12(f):
    """They have tried everything."""
    aurora(f, 1.9); rings(f); q = f.q; L = ((210, 1660, 1, 1.0, "load"), (545, 1520, 4, -.2, "load"), (850, 1640, 0, -1.0, "load"))
    for i, (x, y, kind, tn, scr) in enumerate(L):
        s = math.sin(2 * math.pi * (1.0 + .13 * i) * q + 1.7 * i); sd = (1, -1, 1)[i]; H_ = {sd: (sd * 1.42 + .24 * s, -1.30 + .10 * s), -sd: (-sd * .95, 2.4)}; pos = gp("12", x, y); f.draw(lambda a, kind=kind, H_=H_, sd=sd, s=s, tn=tn: C6.islander(a, kind, f.t, H_, turn=.3 * tn, m="o" if kind != 4 else "flat", props={sd: lambda b: hold(lambda c: C6.phone(c, "load", f.t), .40, 8 * s)(b, 0, 1)}, tilt=-4 * sd), 4.9, pos, size=HR, zf=.5, lift=.05 * max(0, s)); P = f.at(4.9, pos, (sd * 1.42 + .24 * s, -1.72), hr=HR); light(f, lambda P=P: X.flash(f.cam, P, .55, (.65, .85, 1.0), .35))
    f.focus = 9.0


# ------------------------------------------------------------------ the dive
def back_view(a, kind, t, b=0.0, up=0.0):
    """An islander from behind, one arm up."""
    c, d = C5.SHIRTS[kind % 6]; HC = ("#2b2430", "#6b4a2e", "#8d8a99", "#3a2a22", "#b5542a", "#3b3a52")[kind % 6]
    for s in (-1, 1): rig.limb(a, [(s * .34, 3.2), (s * .36, 3.9), (s * .36, 4.62)], .16); rig.layer_boot(a, "guest%d" % (kind % 3), s * .36, 4.62, s, ("#5f3a26", "#2a2433", "#7a2f22")[kind % 3], "#1a1016", None, .90)
    a.shape(smooth([(0, .90), (.46, .94), (.78, 1.25), (.84, 2.2), (.80, 3.6, "c"), (-.80, 3.6, "c"), (-.84, 2.2), (-.78, 1.25), (-.46, .94)]), c, .062, shade=d, sa=.6, sdx=.12, sdy=.10, sblur=.09, lite="#ffffff", la=.35)
    for s, E in ((-1, (-.95, 2.55)), (1, (.95 + .25 * b, 2.55 - 3.4 * up))): S_ = (s * .66, 1.30); K = ((S_[0] + E[0]) / 2 + s * .34, (S_[1] + E[1]) / 2 + .22); rig.limb(a, [S_, K, E], .155); a.shape(capsule(S_[0], S_[1], S_[0] + (K[0] - S_[0]) * .75, S_[1] + (K[1] - S_[1]) * .75, .25, .23), c, .050, shade=d, sa=.5); rig.fist(a, E[0], E[1], math.degrees(math.atan2(E[1] - K[1], E[0] - K[0])), s, .95)
    a.shape(oval(0, 0, 1.02, 1.0), HC, .062, shade="#0c0a12", sa=.5); c1, c2 = (("#d8382c", "#ffffff"), ("#2f6fb0", "#ffe08a"), ("#3f8a4a", "#ffffff"), ("#f0a02c", "#7a2f22"), ("#7a4fb0", "#ffd0e4"), ("#3f66b8", "#ffffff"))[kind % 6]; a.shape(smooth([(-1.08, .02, "c"), (-1.06, -.80), (-.60, -1.40), (0, -1.54), (.60, -1.40), (1.06, -.80), (1.08, .02, "c"), (0, .14)]), c1, .060, shade="#1a1020", sa=.35, lite="#ffffff", la=.5); a.line([(-1.03, -.62), (-.5, -.74), (0, -.78), (.5, -.74), (1.03, -.62)], .09, c2, taper=None); a.shape(smooth([(-1.12, .16, "c"), (-1.12, -.18, "c"), (0, -.06), (1.12, -.18, "c"), (1.12, .16, "c"), (0, .28)]), c2, .050, shade="#8a7a8a", sa=.4); a.shape(oval(0, -1.58, .24, .22, wob=.05), c2, .048, shade="#8a7a8a", sa=.5)


@act("27")
def s27(f):
    """The whole island comes to watch, and both go under."""
    q = f.q; cy, cb = f.thing("y"), f.thing("b")
    for c, w in ((cy, 1.7), (cb, 2.2)): dn = ss(f.u, .2, .7); foam(f, [(c["x"] + w * math.cos(a) * (1 + .3 * f.u), c["y"] + 2.2 * w * math.sin(a), .55 + .4 * dn) for a in np.linspace(0, 6.28, 20)], (.25, .75), .85, seed=int(c["x"]) % 9); spray((c["x"], c["y"], SEA + .1), (0, 0, 3.4), f.t - (f.t * 2 % 1) * .6, 26, 7 + int(f.t * 2), (.3, .7), (.04, .12), ("#ffffff", "#cfeef8"), 9.8, 1.2)(f)
    for i, (x, y, kind) in enumerate(((330, 1500, 5), (770, 1520, 2), (150, 1760, 1), (930, 1790, 0))): b = math.sin(2 * math.pi * 2.0 * q + i * 1.4); f.draw(lambda a, kind=kind, b=b, i=i: back_view(a, kind, f.t, b, .95 if i in (1, 2, 3) else .1), 4.9, gp("27", x, y), size=HR, zf=.5, lift=.04 * max(0, b))
    f.focus = 14.0


def deep_look(f, amb=1.0, clear=1.7, warm=1.0):
    """Lets the yellow stay yellow: clearer water and a warm glow around the wheeled one."""
    f.amb = tuple(np.array((.17, .27, .33)) * amb); f.clear = clear
    for c in MO.things(f.s.id, f.t) + MO.still(f.s.id):
        if c["k"] == "y": f.glows += [(MO.world(c, (s * 2.6, y, 3.2)), 1.15 * warm, (1.0, .82, .52), 1.6) for s, y in ((1, 1.4), (-1, 1.4), (1, -1.6), (-1, -1.6))] + [(MO.world(c, (0, 2.3, 2.3)), .9 * warm, (1.0, .85, .6), .9)]
        else: f.glows += [(MO.world(c, (s * 3.0, y, 3.0)), .42 * warm, (.7, .92, 1.0), 2.2) for s in (-1, 1) for y in (-3, 1, 5)]


SAD = dict(m="frown", lid=.5)


@act("28")
def s28(f):
    """Down they go, one light beside the other."""
    deep_look(f, 1.1, 2.2); f.beamk = .55; f.snowv = .9; cy, cb = f.thing("y"), f.thing("b"); crew(f, cy, mate=SAD, mouth="smirk", ht=3 * math.sin(3 * f.q)); dome(f, c=cy); bubbles(f, lambda t: MO.world([c for c in MO.things("28", min(max(t, f.s.t0), f.s.t1)) if c["k"] == "y"][0], (0, -1.0, 3.2)), 34, 1.7, 4, .5, (.02, .10), 1.9); bubbles(f, lambda t: MO.world(cb, (0, -2, 2.8)), 20, 1.7, 9, .8, (.02, .09), 1.9); f.focus = 14.0


@act("29")
def s29(f):
    """One stops. The other keeps going."""
    deep_look(f, 1.1, 2.2); f.beamk = .5; f.snowv = 1.6; cy = f.thing("y"); q = f.q; crew(f, cy, mate=dict(m="o", lid=.05, sweat_=.3), mouth="o" if q > .3 else "flat", open=.4, eyes="wide" if q > .3 else "drop", looky=.8, dash=True); dome(f, c=cy); y_ = lambda t: [c for c in MO.things("29", min(max(t, f.s.t0), f.s.t1 - 1e-4)) if c["k"] == "y"][0]; bubbles(f, lambda t: MO.world(y_(t), (0, 0, 3.4)), 90, 1.5, 6, .8, (.02, .13), 1.4, t0=f.s.t0 - .6); f.focus = 13.0


@act("30")
def s30(f):
    """Thud."""
    hit = f.s.t0 + .36 * f.d; q = f.t - hit; deep_look(f, 1.2, 1.9, 1.1); f.beamk = .45; c = f.thing("y"); P = (c["x"], c["y"], .05); crew(f, c, mate=dict(m="o", lid=.05, sweat_=.3), mouth="grit" if q < .35 else "flat", eyes="wide" if q < .35 else "drop", lid=.3, sq=.10 * pulse(q, .06, .07), look=.6 * (q > .6)); dome(f, c=c)
    mud(f, P, hit, 2.6, 70, 1.2, 5.2, (.4, 1.7), .80, 1.1, 4); mud(f, (c["x"] - 1.0, c["y"] + 1.0, .05), hit + .03, 2.2, 34, .8, 3.6, (.3, 1.2), .7, .6, 9); bubbles(f, lambda t: MO.world(c, (0, 0, 3.4)), 30, 1.6, 6, .7, (.02, .09), 1.5); f.shake = 1.3 * math.exp(-5 * q) * (q > 0); f.focus = 9.0


def clods(f, c, v, seed=3, k=1.0):
    """Lumps of mud that fly off the tyres."""
    L = []
    for w, wy in enumerate(CD.WY):
        for s in (-1, 1):
            for j in range(int(math.floor(f.t * 26)) - 17, int(math.floor(f.t * 26)) + 1):
                t0 = j / 26.0; q = f.t - t0
                if t0 < f.s.t0 - .7 or q < 0 or q > .62: continue
                g = np.random.default_rng(abs(j) * 11 + w * 3 + (s > 0) + seed); r = g.uniform(.030, .085) * k; V = np.array([s * g.uniform(-.1, .7), -g.uniform(1.2, 3.0), g.uniform(1.5, 3.3)]); P0 = MO.world(c, (s * (1.16 + g.uniform(-.13, .13)), wy - .44, .16)) - np.array([0, v * q, 0]); P = P0 + V * q + np.array([0, 0, -3.6 * q * q])
                x, y, d = px(f, P); L.append((x, y, d, r * f.cam.fpx / d / f.k, 1 - max(0, q - .45) / .17, g.uniform(.75, 1.3), g.uniform(0, 180)))

    def g(D, z):
        h, w = z.shape; q = 100 * f.k; a = Art(w / q, h / q, 0, 0, q)
        for x, y, d, r, al, st, th in L:
            i, j = int(y * f.k), int(x * f.k)
            if not (0 <= i < h and 0 <= j < w) or z[i, j] < d - .12: continue
            with a.at(x / 100, y / 100, th): a.fill(oval(0, 0, r / 100 + .025, r / 100 / st + .025), INK, .85 * al); a.fill(oval(0, 0, r / 100, r / 100 / st), "#7f6b4c", al); a.fill(oval(-.2 * r / 100, -.3 * r / 100, .5 * r / 100, .3 * r / 100), "#a08a64", .7 * al)
        im = a.premul().astype(np.float32) / 255.0; return X.alpha_over(D, im[..., :3], im[..., 3])
    f.front.append(g)


@act("35")
def s35(f):
    """Mud everywhere. He puts it in gear."""
    q = f.q; go = 1.25; deep_look(f, 1.2, 1.9, 1.15); f.beamk = .42; c = f.thing("y"); P = (c["x"], c["y"], .05); v = c["v"]; f.wheel = 90 / math.pi * 2 * .6 * max(0, q - go) ** 2 * 2 / CD.WR; f.wheelblur = 3 + 14 * min(1, v / 2.4); crew(f, c, mate=dict(m="o" if q > go else "frown", lid=.1 if q > go else .5), mouth="grin" if q > .8 else "smirk", lid=.25, look=0, ht=-4 * ss(q, .7, 1.0), lean=-6 * ss(q, go, go + .3)); dome(f, c=c)
    mud(f, P, f.s.t0 - 1.1, 3.4, 60, 1.2, 5.6, (.6, 2.0), .72, 1.2, 4)
    f.track = -14.5
    if q > go: [mud(f, MO.world(c, (s * 1.2, y - .5, .1)), f.s.t0 + go + .07 * j, .9, 9, .1, .7, (.10, .45), .75, .4, 3 + j, V=(0, -1.6, .5)) for s in (-1, 1) for y in CD.WY for j in range(4)]
    bubbles(f, lambda t: MO.world(c, (0, 0, 3.3)), 16, 1.6, 6, .5, (.02, .07), 1.3); f.focus = 9.0


def mudspray(f, c, v, rate=3, seed=1):
    """What the tyres throw backwards."""
    for s in (-1, 1):
        for y in CD.WY:
            for j in range(rate): t0 = math.floor(f.t * 12) / 12 - j / 12; mud(f, MO.world(c, (s * 1.18, y - .55, .12)) - np.array([0, v * (f.t - t0) * .9, 0]), t0, .55, 5, .05, .45, (.08, .34), .7, .45, seed + int(t0 * 12) % 50, V=(0, -.6, .3))


@act("36")
def s36(f):
    """Truck wheels do not care about mud."""
    c = f.thing("y"); v = 2.45; deep_look(f, 1.2, 2.3, .95); f.beamk = .4; f.glows += [((3.6, c["y"] - .2, 1.6), .95, (1.0, .88, .66), 1.8)]; f.wheel = 360 * v * f.q / (2 * math.pi * CD.WR); f.wheelblur = 10; f.wheelk = 1.05; mudspray(f, c, v, 4); clods(f, c, v); f.track = -14.4; f.shake = .16; f.focus = 4.2; f.snow = .6


@act("37")
def s37(f):
    """And there is the end of the cable."""
    q = f.q; c = f.thing("y"); deep_look(f, 1.0, 2.1, 1.0); f.beamk = .12; f.fogk = 1.0; f.wheel = 360 * 2.0 * q / (2 * math.pi * CD.WR); f.wheelblur = 8; f.glows.append(((.0, .7, 1.2), 1.0, (1.0, .92, .72), 1.0)); z0 = float(floor_z(0, 0)) + RC * .8
    for s in (-1, 1): tube(f, cable_pts(s, end=(s * .34, .0, z0 + .24), x0=.34))
    crew(f, c, mate=dict(m="o", lid=.1), mouth="grin", lid=.2, browL=.1, browR=.1); dome(f, c=c); mudspray(f, c, 2.0, 2, 5); f.track = -14.4; k = ss(q, .45, .75); x, y, _ = px(f, (0, 0, z0 + .24)); f.front.append(rays(f, x, y, 60, 130, 12, "#fff4c8", .8 * math.sin(math.pi * tick(q, .45, 1.0)), 7, 3)); f.focus = 4.0; f.snow = .7


@act("38")
def s38(f):
    """The smooth one has to lie down for it."""
    q = f.q; c = f.thing("b"); deep_look(f, 1.35, 2.1, 1.15); f.beamk = .5; [tube(f, cable_pts(1, x0=1.0), wires=False)]; land = f.s.t0 + .62 * f.d; mud(f, (c["x"] - 2.0, c["y"] - .4, .05), land, 2.2, 60, 1.5, 4.6, (.35, 1.3), .7, .5, 6); mud(f, (c["x"] + 3.0, c["y"] - .4, .05), land + .04, 2.2, 40, 1.2, 4.0, (.35, 1.2), .7, .5, 7); bubbles(f, lambda t: MO.world(c, (0, 1, 2.8)), 22, 1.6, 4, 1.4, (.02, .09), 1.5); f.shake = .6 * math.exp(-5 * (f.t - land)) * (f.t > land); f.focus = 10.0


@act("39")
def s39(f):
    """The mud climbs up to the window."""
    q = f.q; c = f.thing("b"); deep_look(f, 1.5, 2.0, 1.3); f.beamk = .3; [tube(f, cable_pts(1, x0=1.0), wires=False)]
    W_ = MO.world(c, CD.BWIN[0] if abs((f.cam.loc - MO.world(c, CD.BWIN[0])) @ np.array([0, 1, 0])) < abs((f.cam.loc - MO.world(c, CD.BWIN[1])) @ np.array([0, 1, 0])) else CD.BWIN[1]); x, y, d = px(f, W_); r = .485 * f.cam.fpx / d / f.k; lk = lambda q0: math.sin(2.2 * q0)

    def face(a):
        with a.clip(oval(0, 0, 1.0)):
            a.fill(oval(0, 0, 1.2), "#ffe9b0")
            with a.at(.05 + .06 * math.sin(20 * q), .10, 5 * math.sin(16 * q), .80, .80): rig.painter("beard", rig.pose("beard", t=f.t, eyes="wide", mouth="o", open=.7, looky=.8, look=-.4, legfn=C.NOLEGS, hl=(-.8, .8), hr=(.8, .8), sl="open", sr="open", rl=-90, rr=-90, front=True))(a)
        a.ink(oval(0, 0, 1.0), .05, "#2a1c10", bias=0); a.line([(-.72, -.40), (-.45, -.72)], .10, "#ffffff", .9, taper=(.3, .3))
    paint2d(f, face, x, y, r); mud(f, (c["x"] - 4.6, c["y"] - 1.5, .0), f.s.t0 - .2, 2.0, 34, .4, 1.8, (.15, .6), .6, .5, 3); bubbles(f, lambda t: MO.world(c, (-1.0, 3, .9)), 26, 1.2, 4, .9, (.02, .08), 1.3); f.shake = .22; f.focus = 5.0


@act("40")
def s40(f):
    """Full power. Deeper."""
    q = f.q; c = f.thing("b"); deep_look(f, 1.5, 2.1, 1.3); T = MO.world(c, (0, -7.6, 1.1)); f.glows.append((T + [0, -2, 1.5], 1.3, (.9, .95, 1.0), 2.0)); [mud(f, (g_.uniform(19.5, 25.6), -3.4 - .5 * g_.random(), .05), math.floor(f.t * 10) / 10 - j / 10, 1.0, 6, .1, .7, (.12, .5), .42, .7, int(f.t * 10) - j, V=(-.3, -.6, .5)) for j in range(6) for g_ in (np.random.default_rng(int(f.t * 10) - j),)]; mud(f, (25.2, -3.0, .4), f.s.t0 - .5, 2.4, 24, .3, 1.7, (.25, .9), .6, .8, 5); bubbles(f, lambda t: MO.world(c, (0, -7.4, 1.2)), 90, .9, 4, .5, (.02, .09), 1.0)
    for i in range(3): x, y, _ = px(f, MO.world(c, (0, -2 + 2 * i, 2.9))); s = math.sin(40 * q + i); f.front.append(ink_lines(f, [([(x - 40, y - 60 - 8 * s), (x, y - 78 - 8 * s), (x + 40, y - 60 - 8 * s)], 9, INK, .8), ([(x - 40, y - 60 - 8 * s), (x, y - 78 - 8 * s), (x + 40, y - 60 - 8 * s)], 4, "#ffffff", .95)])) if i < 0 else None
    f.shake = .5; f.focus = 9.0


@act("41")
def s41(f):
    """Click."""
    q = f.q; j = .66; k = ss(q, .10, j); on = q > j; f.amb = (.34, .46, .52); f.clear = 2.6; f.beamk = .04; f.fogk = .9; f.glows = [((.3, -1.2, 1.5), 1.6, (1.0, .92, .74), 1.4)]; z0 = float(floor_z(0, 0)) + RC * .8; J = dp("41", 665, 1035, float(px(f, (.05, -.2, .5))[2])); L_ = lerp(np.array([-.62, .10, z0 + .02]), J - np.array([.02, 0, 0]), k); R_ = J + np.array([lerp(.62, .02, k), lerp(-.10, 0, k), lerp(-.22, 0, k)]); w = .012 * math.sin(60 * q) * math.exp(-8 * (q - j)) if on else 0
    gl = (lambda P: np.exp(-(np.linalg.norm(P - J, axis=1) / (.2 + 7 * (q - j))) ** 2)) if on else None
    tube(f, cable_pts(-1, end=L_ + np.array([0, 0, w]), x0=abs(L_[0]) + .01, stretch=1.6), glow=gl, wires=q < j - .05); tube(f, cable_pts(1, end=R_ + np.array([0, 0, w]), x0=max(.05, abs(R_[0])), stretch=1.6), glow=gl, wires=q < j - .05)
    if on:
        x, y, d = px(f, J); s = 1 / (d / f.cam.fpx) / f.k * .16; f.front.append(rays(f, x, y, 110, 260, 16, "#fff4c8", math.exp(-6 * (q - j)), 13, 3)); f.glows.append((J, 3.5 * math.exp(-3 * (q - j)) + .8, (1.0, .85, .5), .8)); paint2d(f, lambda a: (a.shape(rrect(-.95, -.62, 1.9, 1.24, .16), "#ffc23a", .11, shade="#a86a0c", sa=.6, sdx=.1, sdy=.2, sblur=.1, lite="#fff2c0", la=.95), [a.line([(b, -.58), (b, .58)], .09, taper=None) for b in (-.52, .52)]), x, y, s)
    light(f, lambda: X.flash(f.cam, J, .9, (1.0, .9, .6), .9 * math.exp(-7 * (q - j)) if on else 0)); f.focus = 2.6; f.shake = .5 * pulse(q, j + .03, .05); f.snow = .5


@act("42")
def s42(f):
    """The light runs home."""
    q = f.q; f.amb = (.20, .34, .42); f.clear = 2.4; x0 = lerp(-1.2, -30.0, (q / f.d) ** 1.25); f.glows = [((x0 + .6, -.2, .7), 5.0, (1.0, .80, .40), 1.8), ((x0 + 3, -.4, .8), 1.6, (1.0, .8, .4), 2.4)]; gl = lambda P: np.where(P[:, 0] > x0, .30 + .70 * np.exp(-np.maximum(0, P[:, 0] - x0) / 1.5) + .12 * np.sin(P[:, 0] * 5 + f.t * 40), 0) * (P[:, 0] > x0 - .01); tube(f, cable_pts(-1, x0=.02, far=21.0), glow=gl, wires=False)
    P = (x0, cable_y(x0), float(floor_z(x0, cable_y(x0))) + .08); light(f, lambda: X.flash(f.cam, np.array(P), .9, (1.0, .85, .5), .85 * ss(x0, -17.6, -15.6))); wind_lines(f, 700, 1500, 10, .28, 4, 2400, c="#bfeaff", dirn=1); f.focus = 8.0; f.dofk = .5


@act("43")
def s43(f):
    """Ping. Ping. Ping."""
    q = f.q; L = ((205, 1560, 1, 1), (430, 1430, 4, -1), (665, 1450, 0, 1), (890, 1570, 5, -1)); w = f.w(19, 12) - f.s.t0
    for i, (x, y, kind, tn) in enumerate(L):
        t0 = w - .34 + .09 * i; on = q > t0; j = max(0, math.sin(2 * math.pi * 2.6 * (q - t0))) if on else 0; sd = 1 if i % 2 == 0 else -1; H_ = {sd: (sd * (1.35 if on else .62), .1 - .35 * j) if on else (sd * .62, 1.75), -sd: (-sd * (1.45 if on else .95), (-.2 - .4 * j) if on else 2.4)}; pos = gp("43", x, y); f.draw(lambda a, kind=kind, H_=H_, sd=sd, on=on, tn=tn: C6.islander(a, kind, f.t, H_, turn=0, m="grin" if on else "flat", props={sd: lambda b: hold(lambda c: C6.phone(c, "ping" if on else "load", f.t), .40)(b, 0, 1)}, shock=0), 4.9, pos, size=HR, zf=.5, lift=.12 * j); P = f.at(4.9, pos, (H_[sd][0], H_[sd][1] - .4), lift=.12 * j); ping(f, P, f.s.t0 + t0, .46)
    f.focus = 7.5


@act("44")
def s44(f):
    """The mud lets go."""
    q = f.q; pop = f.s.t0 + 1.05; c = f.thing("b"); p = f.t - pop; deep_look(f, 1.4, 2.1, 1.2); P0 = np.array([18.0, -2.6, .1])
    for i in range(6): b = np.random.default_rng(int(f.t * 8) * 13 + i); mud(f, P0 + np.array([b.uniform(-5, 4), b.uniform(-1.6, .2), 0]), math.floor(f.t * 8) / 8, .5, 4, .05, .4, (.10, .4), .65, .5, 31 + i)
    mud(f, P0, pop, 1.6, 90, .8, 5.6, (.5, 2.2), .92, 1.6, 4); mud(f, P0, pop + .02, 1.4, 40, .4, 2.0, (.4, 1.5), .85, 3.2, 8); spray(P0 + [0, 0, .3], (0, -.4, 6.5), pop, 160, 5, (.4, 1.1), (.03, .13), ("#6a705a", "#4a564c", "#8a8c70"), 6.0, 2.6)(f); bubbles(f, lambda t: P0 + [0, 0, .4], 60, 1.3, 4, 2.6, (.02, .11), 1.8); f.shake = .35 + 1.6 * math.exp(-5 * p) * (p > 0); f.focus = 10.0


@act("44b")
def s44b(f):
    """Up, up, up."""
    deep_look(f, 1.5, 2.6, 1.3); f.beamk = .25; f.lift = .15 + .5 * f.u; f.fogk = 1.0 + .8 * f.u; f.snowv = -9; y_ = lambda t: [c for c in MO.things("44b", min(max(t, f.s.t0), f.s.t1 - 1e-4)) if c["k"] == "b"][0]; bubbles(f, lambda t: MO.world(y_(t), (0, -4.5, 1.0)), 420, .8, 6, 1.1, (.05, .30), .8, t0=f.s.t0 - .3); wind_lines(f, 0, 1920, 0, 0); r = np.random.default_rng(4); I = []
    for i in range(16): x = r.uniform(0, 1080); L = r.uniform(240, 620); y = (r.uniform(0, 2600) + 3400 * f.t * r.uniform(.8, 1.2)) % 2600 - 400; I.append(([(x, y), (x, y - L)], r.uniform(2, 6), "#d8f6ff", .34 * r.uniform(.4, 1)))
    f.front.append(ink_lines(f, I, blur=1.2)); f.focus = 14.0


# ------------------------------------------------------------------ the bath
@act("45")
def s45(f):
    """Everybody has lost a soap like this."""
    q = f.q; sq = .24; k = ss(q, 0, sq); fly = max(0, q - sq); y = 1175 - 2400 * fly; wv = math.sin(50 * q) * .02 * k

    def hands(a):
        for s in (-1, 1):
            x = s * (1.55 - .52 * k + .10 * min(1, fly * 6)); rig.limb(a, [(s * 5.4, 5.6), (s * 3.6, 2.4), (x + s * .35, .32)], .56, "#17131f"); a.shape(capsule(s * 5.4, 5.6, s * 3.7, 2.6, .92, .84), "#fbfbf8", .10, shade="#9aa6c4", sa=.5)
            with a.at(x + s * .34, .30 + wv, 0, 2.5, 2.5): rig.fist(a, 0, 0, 180 if s > 0 else 0, -1 if s > 0 else 1, 1.0)
    if q > sq - .02: paint2d(f, lambda a: (a.c.scale(1 + .0 * fly, 1), C6.soap(a, -8 + 500 * fly * .5)), 540 + 30 * math.sin(9 * fly), y, 150)
    paint2d(f, hands, 540, 1175, 118)
    if q <= sq - .02: paint2d(f, lambda a: (a.c.scale(1 - .16 * k, 1 + .22 * k), C6.soap(a, 90 * 0 + 4 * math.sin(40 * q))), 540, 1150 - 60 * k, 142)
    if fly > 0:
        f.front.append(rays(f, 540, 1110, 90, 230, 14, "#ffffff", math.exp(-8 * fly), 12, 3)); f.front.append(ink_lines(f, [([(540 + dx, y + 170), (540 + dx * 1.3, min(1110, y + 170 + 700 * min(1, fly * 8)))], 8, "#ffffff", .8 * math.exp(-3 * fly)) for dx in (-95, -30, 40, 100)])); g = np.random.default_rng(3)

        def bb(a):
            for i in range(26): an = g.uniform(3.4, 6.0); v = g.uniform(3, 9); xx, yy = v * math.cos(an) * fly * 1.4, v * math.sin(an) * fly * 1.6 + 5 * fly * fly; C6.bub(a, xx, yy, g.uniform(.08, .30))
        paint2d(f, bb, 540, 1110, 118)
    f.shake = .5 * pulse(q, sq + .03, .05); f.focus = 2.4; f.dofk = .5


# ------------------------------------------------------------------ the boss on his boat
DECK = .44
RQ, UQ = np.array([1.0, 0, 0]), np.array([0, math.sin(math.radians(10)), math.cos(math.radians(10))])
SCR = np.array([-.27, .744, 1.690])


def radar(t, yq, bx, k=1.0):
    """The boss's screen: the sea floor, the cable, two dots."""
    def p(a):
        a.lin(rrect(-2.3, -1.8, 4.6, 3.6, .0), (0, -1.8), (0, 1.8), ["#0d4a52", "#062a30"])
        for i in range(-4, 5): a.line([(i * .55, -1.8), (i * .55, 1.8)], .018, "#2f9a8a", .35, taper=None); a.line([(-2.3, i * .45), (2.3, i * .45)], .018, "#2f9a8a", .35, taper=None)
        fl = smooth([(-2.3, 1.18, "c"), (-1.6, 1.30), (-.8, 1.22), (.1, 1.34), (.9, 1.24), (1.7, 1.32), (2.3, 1.22, "c"), (2.3, 1.8, "c"), (-2.3, 1.8, "c")]); a.shape(fl, "#7a6a48", .03, shade="#3a3222", sa=.5); a.line([(.95, 1.20), (2.3, 1.20)], .085, "#ff4a34", taper=None); a.line([(-2.3, 1.22), (-1.9, 1.24)], .085, "#ff4a34", taper=None); a.text("KABEL", 1.65, 1.62, .30, "#ffd8c8")
        an = (t * 2.4) % 6.28; a.fill(poly([(0, 0)] + [(3.4 * math.cos(an - d * .10), 3.4 * math.sin(an - d * .10)) for d in range(6)]), "#5fffd0", .10)
        for x, y, c, r, no in ((-1.30, yq, "#ffc21a", .20, "HANDLEVOGN"), (bx, .20 + .55 * ss((bx + .6) / 2, 0, 1), "#7fd8ff", .20, "")):
            for m, al in ((2.2, .18), (1.5, .30)): a.fill(oval(x, y, r * m * (1 + .15 * math.sin(9 * t))), c, al)
            a.shape(oval(x, y, r), c, .045, lite="#ffffff", la=.9)
            if no: a.text(no, x + .10, y - .40, .34, "#ffe08a"); a.text("SHOPPING CART", x + .10, y - .72 + .0, .20, "#ffffff") if False else None
        a.text("DYBDE", -1.80, -1.42, .30, "#9ff0d8"); a.text("DEPTH", -1.80, -1.18, .20, "#d8fff2")
    return p


def screen(f, yq=.98, bx=-.2): panel(f, pic(4.6, 3.6, radar(f.t, yq, bx), 160), SCR + np.array([0, -.004, 0]), RQ, UQ, .42, .325, slack=.10)


def deckboss(f, x, y, **k): f.card("boss", (x, y, DECK), **{**dict(zf=.35, contact=False), **k})


@act("31")
def s31(f):
    """The alarm lamp stays dark."""
    q = f.q; deckboss(f, .06, -.02, look=-.8, looky=.4, lid=.10, mouth="flat", browA=.2, browR=.18 * ss(q, .3, .45), lean=-6 * ss(q, 0, .3), ht=-6 * ss(q, .1, .35), hl=(-1.2, 1.9), hr=(1.3, 2.2)); L = np.array([.40, .98, 1.60]); x, y, _ = px(f, L); f.front.append(ink_lines(f, [([(x + 105 * math.cos(b), y - 25 + 105 * math.sin(b)) for b in np.linspace(3.5, 5.9, 12)], 5, "#ffffff", .0)])); f.focus = 4.2


@act("32")
def s32(f):
    """Nor does the radio say a word."""
    q = f.q; P = dp("32", 175, 1300, 1.20); f.draw(rig.painter("boss", rig.pose("boss", t=f.t, look=.9, looky=.1, lid=.12, mouth="smirk", browA=0, browL=.1, browR=.16, ht=14 + 3 * math.sin(4 * q), hr=(1.32, .10 + .04 * math.sin(9 * q)), sr="open", rr=-75, hl=(-1.4, 2.2), front="r", legfn=C.NOLEGS, over=None)), 0.0, P, size=.1355, zf=.2, noshadow=True); x, y, _ = px(f, (.36, .80, 1.62)); I = []
    paint2d(f, lambda a: [(a.fill(oval(.42 * i, 0, .155), INK, ss(q, .15 + .22 * i, .22 + .22 * i)), a.fill(oval(.42 * i, 0, .11), "#ffffff", ss(q, .15 + .22 * i, .22 + .22 * i))) for i in range(3)], x - 130, y - 215, 110); bird(f, dp("32", 690, 850, 1.65), .055, flip=True, tilt=-6 * ss(q, .4, .6), noshadow=True); f.focus = 1.6; f.dofk = .5


@act("33")
def s33(f):
    """One dot at the bottom. The other one races to the cable."""
    q = f.q; screen(f, 1.02, lerp(-.9, .85, ss(q, 0, 1.05))); k = back(q, .55, .72); th = dp("33", 905, 1500 - 270 * k, .88); f.draw(lambda a: (a.shape(capsule(.1, 6.5, 0, .9, .78, .70), "#fbfbf8", .10, shade="#9aa6c4", sa=.5), a.c.scale(1, -1), rig.thumb_down(a, 0, -.2, 1, 2.6)) if False else (a.shape(capsule(.25, 7.0, 0, 1.1, .78, .70), "#fbfbf8", .10, shade="#9aa6c4", sa=.5), thumb_up(a)), 0.0, th, size=.052, zf=.4, noshadow=True) if k > 0 else None; f.focus = 1.05; f.dofk = .5


def thumb_up(a):
    a.c.save(); a.c.scale(2.7, -2.7); rig.thumb_down(a, 0, -.08, 1, 1.0); a.c.restore()


@act("34")
def s34(f):
    """He has never been this happy."""
    q = f.q; t1 = f.w(16, 0) - f.s.t0; v = loud(f.t) if q > t1 else 0; s = math.sin(2 * math.pi * 3.0 * q); j = .10 * abs(s) * (1 - ss(q, t1 - .1, t1)); a_ = back(q, t1, t1 + .15); screen(f)
    deckboss(f, -.66, -.30, lift=j, mouth="grin" if q < t1 else "yell", open=.25 + .7 * v, eyes="happy" if q < t1 else "drop", lid=.15, browA=0 if q < t1 else .4, browL=.1, browR=.1, look=-.5, hr=(1.7, .3 - .3 * abs(s) if q < t1 else 1.1), hl=(lerp(-1.7, -1.85, a_), lerp(.3 - .3 * abs(s), .95, a_)), sl="fist" if q < t1 else "point", rl=-90 if q < t1 else 180, ht=4 * s * (.3 + .7 * (q < t1)), hat=1 + .12 * abs(s) * (q < t1), over=lambda a, p: toot_mouth(a, p, v if q > t1 else .0, f.t)); f.focus = 3.7


@act("34b")
def s34b(f):
    """He writes the word, and laughs until he whistles."""
    q = f.q; v = loud(f.t); B_ = np.array([-.60, -2.33, .915]); k = tick(q, .08, 1.15); f.draw(lambda a: C6.box(a, [("SPARKET", -1.00, .62, "#17131f"), ("FIRED", -.36, .50, "#c01a12")], k), 0.0, B_, size=.185, zf=.35, contact=True); pos = np.array([.60, -2.12, DECK]); s = math.sin(2 * math.pi * 4.4 * q); laugh = q > 1.20; b = abs(s)
    if not laugh: u = k * 2; row = min(1, int(u)); uu = u - row; P = B_ + np.array([lerp(-.24, .26, uu), 0, (.22, .10)[row] + .02 * math.sin(50 * q)]); kk = tool(f, "boss", pos, P, lambda a: (a.shape(capsule(0, 0, .62, 0, .10, .10), "#c01a12", .045, shade="#5a0a08", sa=.5), a.shape(capsule(.64, 0, .80, 0, .06, .03), "#17131f", .03)), .82, "r"); f.card("boss", pos, zf=.6, mouth="yell", open=.2 + .7 * v, lid=.25, browA=.5, look=.8, looky=.4, lean=6, ht=5, hl=(-1.4, 1.9), front="r", over=lambda a, p: toot_mouth(a, p, .7 * v, f.t), **kk)
    else: f.card("boss", pos, zf=.6, mouth="yell", open=.6 + .4 * b, eyes="shut" if False else "happy", browA=0, lean=8 + 5 * s, ht=10 + 6 * s, hl=(-.35, 2.35), hr=(.45, 2.45), sl="open", sr="open", rl=20, rr=160, front="lr", flush=.4, sq=.04 * b, hat=1 + .15 * b, sweat=tick(q, 1.2, 2.0), over=lambda a, p: toot_mouth(a, p, .5 + .5 * b, f.t))
    f.focus = 3.0


@act("46")
def s46(f):
    """His phone wakes up too. He must look good for this."""
    q = f.q; t0 = .10; s = math.sin(2 * math.pi * 2.6 * q); h = ss(q, .34, .55); pos = (.02, -.05, DECK)

    def pr(a, r_, sd): hold(lambda c: C6.phone(c, "ping", f.t), .42)(a, r_, sd)
    deckboss(f, pos[0], pos[1], hat=0, hair=.12 + .1 * abs(s) * h, mouth="grin" if q > .2 else "o", open=.3, lid=.20, browA=0, browL=.12, browR=.12, look=-.8 if q < .4 else 0, looky=-.3, eyes="drop", hl=(-1.62, -.55), pl=pr, sl="fist", hr=(lerp(1.3, .75 + .50 * s, h), lerp(1.9, -1.10 - .10 * abs(s), h)), pr=lambda a, r_, sd: turn(a, -.75, -.06, 8, C6.comb), sr="fist", rr=lerp(-90, -135, h), front="lr", ht=6 * h, contact=False); P = f.at("boss", pos, (-1.62, -.97)); ping(f, P, f.s.t0 + t0, .55); f.focus = 3.8


def live_ui(f, a0=1.0, hearts=True):
    """What everybody sees on their phone: a live stream."""
    t = f.t

    def g(a):
        a.fill(rrect(.42, 1.55, 3.05, .92, .2), "#e8212b", a0); a.fill(oval(.86, 2.01, .17), "#ffffff", a0 * (.55 + .45 * math.sin(9 * t))); a.text("DIREKTE", 2.12, 2.20, .62, "#ffffff", a=a0); a.text("LIVE", 2.12, 2.42 - .02, .24, "#ffd8d8", a=a0) if False else None; a.fill(rrect(3.62, 1.55, 1.75, .92, .2), "#101418", .62 * a0); a.text("LIVE", 4.50, 2.24, .62, "#ffffff", a=a0)
        n = int(1200 + 5200 * f.q); a.fill(rrect(7.35, 1.55, 3.0, .92, .2), "#101418", .62 * a0); a.fill(oval(7.85, 1.88, .17), "#ffffff", a0); a.fill(smooth([(7.56, 2.32, "c"), (7.62, 2.12), (7.85, 2.05), (8.08, 2.12), (8.14, 2.32, "c")]), "#ffffff", a0); a.text("%d" % n, 9.25, 2.23, .62, "#ffffff", a=a0)
        if hearts:
            r = np.random.default_rng(8)
            for i in range(12):
                u = (t * r.uniform(.7, 1.1) + r.random()) % 1.0; x = 9.7 + .5 * math.sin(6 * u + i) - .25 * (i % 3); y = 15.6 - 6.2 * u; s = .34 * min(1, u * 6) * r.uniform(.7, 1.2)
                with a.at(x, y, 8 * math.sin(7 * u + i)): a.shape(C5.heart_path(s), ("#ff3a5a", "#ff8ab0", "#ffd23f", "#4fc3ff")[i % 4], .04, a=1) if False else a.fill(C5.heart_path(s * 1.12), INK, a0 * (1 - u) ** .5); a.fill(C5.heart_path(s), ("#ff3a5a", "#ff8ab0", "#ffd23f", "#4fc3ff")[i % 4], a0 * (1 - u) ** .5)
    paint2d(f, g, 0, 0, 100, "post")


@act("47")
def s47(f):
    """Live, with the boss. His submarine, of course."""
    q = f.q; v = loud(f.t); s = math.sin(2 * math.pi * 2.2 * q); pos = np.array([.12, -1.72, DECK]); k = back(q, 0, .2)
    f.card("boss", pos, zf=.02, mouth="grin" if q > 1.15 else "yell", open=.25 + .6 * v, lid=.15, lid2=.35 if q < 1.15 else 1.0 * (q < 1.38), browA=0, browL=.08, browR=.16, look=0, ht=-6 + 3 * s, lean=-4, hl=(-1.45, -1.05), sl="open", rl=-150, hr=(.95, 1.75), sr="point", rr=195, front="lr", hat=1, contact=False); live_ui(f, ss(q, .02, .18)); f.focus = 2.6; bubbles_sea(f, .35 * ss(q, .7, 1.4))


def bubbles_sea(f, k, where=((-2.6, 7.0), (-1.2, 9.5), (1.5, 11.0))):
    """The sea starts to boil behind him."""
    if k <= 0: return
    g = np.random.default_rng(int(f.t * 15)); foam(f, [(x + g.normal(0, .9), y + g.normal(0, .9), k * g.uniform(.4, 1)) for x, y in where for _ in range(12)], (.15, .6), .9, seed=int(f.t * 15), z=.05); [spray((x, y, .1), (0, 0, 2.4 * k + 1), f.t - .12, 12, 20 + int(f.t * 10) + i, (.2, .5), (.03, .08), ("#ffffff", "#cfeef8"), 9.8, .8)(f) for i, (x, y) in enumerate(where)]


@act("48")
def s48(f):
    """Bubbles. He understands. One very small whistle."""
    q = f.q; u = ss(q, .22, .42); t0 = .52; tw = max(pulse(q, t0 + .06, .10), .7 * pulse(q, t0 + .30, .08)); pos = np.array([.02, -.95, DECK])
    f.card("boss", pos, zf=.6, eyes="drop" if q < .24 else "wide", mouth="grin" if q < .24 else "o", open=.10 + .30 * tw, lid=.15, look=lerp(0, .9, u) if q < .5 else 0, looky=.6 * u * (q < .5), browA=0, browL=.06 + .12 * u, browR=.06 + .12 * u, ht=-4 * u, hl=(-1.5, lerp(-.6, .2, u)), pl=lambda a, r_, sd: hold(lambda c: C6.phone(c, back_=True), .40, 8 * math.sin(40 * q) * u)(a, r_, sd), sl="fist", hr=(1.4, lerp(1.4, 1.9, u)), sr="open", front="lr", sweat=tick(q, .35, 1.0), hat=1 + .10 * tw, flush=0, over=lambda a, p: toot_mouth(a, p, .8 * tw, f.t)); bubbles_sea(f, .5 + .8 * q); g = np.random.default_rng(int(f.t * 12)); f.shake = .15 + .5 * q; f.focus = 2.6
    bubs = np.random.default_rng(9)

    def bb(a):
        for i in range(20): u_ = (q * bubs.uniform(.8, 1.6) + bubs.random()) % 1.0; C6.bub(a, bubs.uniform(-5, 5) + .2 * math.sin(9 * u_ + i), 3.4 - 5.5 * u_, bubs.uniform(.10, .34) * min(1, q * 4))
    paint2d(f, bb, 540, 1200, 100, "back")


FLYP = dict(eyes="wide", mouth="yell", open=.95, browA=0.0, hat=0.0, hair=1.0)


def flyboss(f, P, size, tilt, scr=None, zf=2.0, **k):
    """In the air, one arm up, still filming: the shape of the hole."""
    w = math.sin(26 * f.t); im = scr; po = {**dict(legfn=C.bent({-1: ((-.95, 3.35), (-1.25, 4.05)), 1: ((.95, 3.35), (1.30, 4.0))}, turn=(20, -20)), hl=(-1.95, -1.05), pl=lambda a, r_, sd: hold(lambda c: C6.phone(c, "ping", f.t, .80, 1.42, im=im) if im is not None else C6.phone(c, back_=True, w=.80, h=1.42), .52, -tilt * 0 - 6)(a, r_, sd), sl="fist", hr=(1.65, 1.5 + .15 * w), sr="open", rr=20, front="lr"), **FLYP, **k}; p = rig.pose("boss", t=f.t, **po); f.draw(lambda a: rig.boss(a, p), 2.2, P, size=size, tilt=tilt, zf=zf, noshadow=True)


@act("49")
def s49(f):
    """Out it comes, and up he goes, still live."""
    q = f.q; hit = f.s.t0 + .30; splash(f, (-.9, 0, .1), hit, 11.0, 520, (.05, .24), 3, 3.4, (.6, 1.5), 7.0); c = f.thing("b"); up = max(0, f.t - hit); g = np.random.default_rng(3)
    if up > 0: FX.puff(f, [((-.9 + 2.2 * math.cos(a) * b, 2.0 * math.sin(a) * b, .3 + 5.2 * min(1, up * 3) * h * (1 - b * .5)), (.5 + 1.1 * min(1, up * 3)) * w, .85, i, 57 * i) for i, (a, b, h, w) in enumerate(zip(g.uniform(0, 6.28, 46), g.uniform(.2, 1, 46), g.random(46), g.uniform(.6, 1.2, 46)))], (.98, 1.0, 1.0), (.58, .76, .85)); foam(f, [(-.9 + r * math.cos(a), r * math.sin(a), .9) for r in (2.6, 3.6, 4.6 * min(1, up * 2.5) + .5) for a in np.linspace(0, 6.28, 20)], (.4, 1.2), .9, z=.1)
    else: foam(f, [(-.9 + g.normal(0, 1.2), g.normal(0, 1.2), .9) for _ in range(24)], (.3, .9), .9, z=.1)
    if up > 0:
        P = np.array([1.2 + 1.6 * up, -1.0, 2.2 + 13.5 * up - 4.0 * up * up]); flyboss(f, P, .85, 14 - 40 * up, zf=3.0); w = P + np.array([-1.6 - 2.0 * up, 0, 1.0 + 1.5 * up]); f.draw(lambda a: rig.layer(a, "b_hat", rig.B_hat), -.9, w, size=.85, tilt=-300 * up, zf=3, noshadow=True)
    f.shake = 1.4 * math.exp(-4 * up) * (up > 0); f.focus = 22.0


@act("49b")
def s49b(f):
    """The whole village watches him, on their phones."""
    q = f.q; u = q / f.d; P = np.array([lerp(11.5, -5.5, u), 6.0, 9.6 + 3.4 * math.sin(math.pi * (.15 + .75 * u))]); flyboss(f, P, .74, 20 - 60 * u, zf=9.0); I = []; x, y, _ = px(f, P)
    f.front.append(ink_lines(f, [([(x + 70 + 260 * j, y + dy * 1.0 + 30 * j), (x + 330 + 200 * j, y + dy + 20 + 34 * j)], 7, "#ffffff", .65) for j, dy in ((0, -70), (.1, 0), (0, 80))])); sd = 1 if u > .5 else -1
    for i, (px_, y_, kind) in enumerate(((130, 2290, 1), (420, 2200, 4), (700, 2310, 0), (965, 2230, 5))):
        tn = lerp(1, -1, u); f.draw(lambda a, kind=kind, tn=tn, i=i: C6.islander(a, kind, f.t, {1: (.95 * tn + .3, -1.15), -1: (-.95, 2.4)}, turn=.9 * tn, m="grin", tilt=8 * tn, props={1: lambda b: hold(lambda c: C6.phone(c, back_=True), .40, 14 * tn)(b, 0, 1)}, shock=0), 4.9, dp("49b", px_, y_, 6.6), size=.50, zf=3.5, noshadow=True)
    f.focus = 14.0


# ------------------------------------------------------------------ home, through the roof
_live = None


def live_img():
    """Picture 1, as his phone shows it."""
    global _live
    if _live is None:
        p = T5 + "tex/live.png"
        if os.path.exists(p): a = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGBA); _live = skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
    return _live


def hole_mid(): H, _ = M.hole3(); return H.mean(0)


@act("50")
def s50(f):
    """Through the roof of his own workshop: that is where the hole comes from."""
    q = f.q; hit = .24; C0 = hole_mid(); k = max(0.0, q - hit)
    act5.s01(f, f.t - plan.END)
    if q >= hit:
        f.usez = "50h"; P = C0 + np.array([.06, -.55, -.85]) * (.5 + 9.0 * k); flyboss(f, P, HR * 1.35, 4 + 24 * k, scr=live_img(), zf=.6); fall_bits(f, C0, f.s.t0 + hit); f.shake = 1.6 * math.exp(-7 * k)
    f.lin = []; M.shaft(f, .9 * min(1, k / .15)) if k > 0 else None; f.focus = 3.4; f.dofk = .6


def fall_bits(f, C0, t0):
    import act4b as AB
    H, _ = M.hole3(); AB.tiles(f, C0, t0, 44, 6); FX.ring(f, C0 + [0, 0, -.2], nrm((-.05, -.42, -.905)), .5, 2.4, t0, .8, n=44, size=(.22, .8), alpha=.7, fwd=1.0)
