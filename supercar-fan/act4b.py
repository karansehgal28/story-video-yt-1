"""The race: pictures 27 to 50, and the three pictures that explain (cut-open car, under the car, vacuum cleaner)."""
import math, sys
import cv2, numpy as np, skia
import film4 as M
from film4 import HR, back, f32, inn, lerp, nrm, out, pulse, ss
import vfx as X
import rig, cast3 as C3, cast4 as C, cast5 as C5, fx4 as FX
from rig import capsule, cloth, mug, union
from ink import INK, col, mix, oval, poly, rrect, smooth, op_sub, op_or
import plan, motion
from act4 import (act, wob, blink, loud, ink_lines, rays, px, gp, dp, sz, light, glint, confetti, wind_lines, spray, bird, turn, papers, person, hearts_over, hat_card, feather, tear, STOOLT, GULL, rimpt, shopfan, _sp1, drench)

SW, SR = HR * .62, HR * .72                                                  # size of the people in the white and in the red car


def hero_in(f, at=(0, .16, .02), size=SW, zf=.04, **k):
    k.setdefault("hl", (-.62, 2.35)); k.setdefault("hr", (.62, 2.35)); k.setdefault("front", "lr"); return f.card("hero", f.incar("w", at), size=size, zf=zf, noshadow=True, **k)


def dog_in(f, at=(.43, -.30, .84), size=.165, zf=.04, tilt=0.0, **k):
    kw = dict(k); f.draw(lambda a: C5.poodle(a, "car", f.t, **kw), 0.0, f.incar("w", at), size=size, zf=zf, noshadow=True, tilt=tilt)


def boss_in(f, at=(-.33, -.02, .06), size=SR, zf=.04, **k):
    k.setdefault("hl", (-.55, 2.25)); k.setdefault("hr", (.65, 2.25)); k.setdefault("front", "lr"); return f.card("boss", f.incar("r", at), size=size, zf=zf, noshadow=True, **k)


def seated(p, knees=((1.02, 2.30), (1.30, 2.62)), feet=((1.62, 3.12), (1.92, 3.46))):
    """The hero on a seat, seen from the side: his body as always, his legs bent toward the pedals."""
    def sit(a, p, hipx, hipy, footx, ankle, w, bootfn, **k):
        for s, (kx, ky), (fx, fy) in zip((-1, 1), knees, feet):
            rig.limb(a, [(s * hipx * .6, hipy - .10), (kx, ky), (fx, fy - .06)], w)
            with a.at(fx, fy, -24): bootfn(0, 0, 1)

    def paint(a):
        keep, rig.legs = rig.legs, sit
        try: rig.painter("hero", p)(a)
        finally: rig.legs = keep
    return paint


def lap(card):
    """Seen so close that the seat should hide his legs: draws the same character without them."""
    full = card["painter"]

    def paint(a):
        keep, rig.legs = rig.legs, lambda *q, **k: None
        try: full(a)
        finally: rig.legs = keep
    card["painter"] = paint


def carcam(f, k):
    """This frame's camera in a moving car's own frame."""
    c, m = f.car(k), f.cam; return M.Cam(motion.local(c, m.loc), motion.local(c, m.target), m.lens, m.W, m.H, m.roll)


def spin(f, speed=2300.0, blur=150): f.fanang = speed * f.t; f.fanblur = blur


def rush(f, n=16, a=.5, seed=1, y=(200, 1700), back_=False):
    """Air rushing past, in the picture."""
    wind_lines(f, *y, n, a, seed, 3800, dirn=-1 if not back_ else 1)


def smoke(f, items, c=(.97, .96, .95), d=(.62, .62, .66)): FX.puff(f, items, c, d)


def tyre_smoke(f, k, wheels, t0, amt=1.0, n=16, seed=3, size=(.12, .75), dur=.75):
    """Smoke rolling off locked wheels of a moving car."""
    q = f.t - t0
    if q <= 0: return
    r = np.random.default_rng(seed); it = []
    for wi, W_ in enumerate(wheels):
        for i in range(n):
            b = (i + r.random()) / n * dur; age = (q - b)
            if age <= 0 or age > .8: continue
            c = [z for z in motion.cars(f.s.id, f.t - age) if z["k"] == k][0]; P = motion.world(c, np.array(W_, float)); u = age / .8; it.append((P + np.array([r.normal(0, .16), r.normal(0, .16), .12 + .55 * u + .1 * r.random()]), lerp(size[0], size[1], u ** .7) * r.uniform(.7, 1.3), amt * .62 * (1 - u) ** 1.1 * min(1, age * 14), i + 7 * wi, r.uniform(0, 360) + 90 * age))
    smoke(f, it)


# ------------------------------------------------------------------ race day
@act("27")
def s27(f):
    """Two cars, one banner, one very happy boss."""
    q = f.q; v = .5 + .5 * math.sin(2 * math.pi * 6 * q)
    hero_in(f, mouth="smirk", lid=.35 + .4 * blink(q, .7), look=-.2 if q < .5 else .5, ht=2 * math.sin(9 * q)); dog_in(f, m="smile", eye="drop", lk=.4, tilt=3 * math.sin(6 * q))
    boss_in(f, eyes="happy" if q > .35 else "drop", mouth="grin", browA=0.0, lid=.3, look=.8, ht=6 + 3 * math.sin(14 * q), hr=(1.35, 1.0 + .12 * math.sin(20 * q)), sr="thumb", rr=0)
    f.card("beard", (0, -6.4, 0), zf=.4, hr=(1.0, -.55), sr="fist", pr=lambda a, rot, sd: C5.flag(a, f.t, -72 + 6 * math.sin(5 * q)), rr=-90, hl=(-.7, 2.5), lid=.3)
    it = [((s + dx, -5.35 - .9 * u, .32 + .30 * u), .10 + .30 * u, .55 * (1 - u), i, 80 * u + 60 * i) for s in (1.85,) for dx in (-.35, .35) for i in range(6) for u in [((q * 2.2 + i / 6) % 1.0)]]; smoke(f, it); f.shake = .10 * v; f.focus = 11.0; f.dofk = .5


@act("28")
def s28(f):
    """Go! The fan roars, and a pair of trousers leaves."""
    q = f.q; go = .34; k = ss(q, go, go + .10); r = ss(q, .46, .56); f.fanang = 300 * q + 2600 * max(0, q - go) ** 2 * 6 if q < go + .3 else 300 * q + 1400 + 2600 * (q - go - .3); f.fanblur = lerp(5, 170, k)
    pos = np.array([-1.10, -6.1, 0]); lift = lerp(-.62, 1.4, ss(q, go - .06, go + .06)); kw = dict(legfn=C5.heart_shorts) if r > .3 else {}
    f.card("beard", pos, zf=.5, hr=(1.15, lift), sr="fist", rr=-60, pr=lambda a, rot, sd: C5.flag(a, f.t, lerp(-80, 20, ss(q, go - .06, go + .06)) + 10 * math.sin(40 * q) * k), hl=(-1.0, 2.4) if r < .3 else (-.30, 3.35), sl="open", lid=.3 if r < .3 else 0.0, mouth="flat" if r < .3 else "o", open=.8, lean=-9 * k + 2 * math.sin(45 * q) * k, ht=-7 * k, **kw)
    if r > .05:
        u = q - .46; P = pos + [.05 - .5 * u, -.35 - 5.2 * u, .55 + 2.1 * u - 1.0 * u * u]; f.draw(lambda a: C5.trousers(a, f.t), 0.0, P, size=.30, tilt=-150 * u, zf=.4, noshadow=True)
    if q > go: FX.streaks(f, (-1.85, -5.25, .66), (-.2, -11, .30), 44, 4, f.s.t0 + go, .3, .016, .05, "#ffffff", .75, 1.0, (.4, .5, .35)); FX.leaves(f, (-1.85, -5.4, .3), (0, -7, 1.0), f.s.t0 + go, 40, 6, 1.6, 1.0, .07, box=.7); FX.ring(f, (-1.85, -5.0, .1), (0, -1, .2), .3, 1.7, f.s.t0 + go, .8, n=36, size=(.12, .5), alpha=.5)
    tyre_smoke(f, "r", ((-.85, -1.35, 0), (.85, -1.35, 0)), f.s.t0 + .62, .9); tyre_smoke(f, "w", ((-.85, -1.35, 0), (.85, -1.35, 0)), f.s.t0 + .60, .5, seed=5); f.shake = .55 * k * (1 - ss(q, .9, 1.4)); f.focus = 6.0; f.dofk = .5


# ------------------------------------------------------------------ on the road
_sp29 = X.Sparks([(1.16, 2.0, 380, lambda t: (-1.0, .95, .035), (-.10, -1, .12), .13, 9.0), (1.16, 2.0, 520, lambda t: (-1.0, -.05, .035), (-.10, -1, .13), .15, 9.0)], seed=9, life=(.10, .38))


@act("29")
def s29(f):
    """It goes down, slowly and all by itself."""
    q = f.q; k = ss(q, .30, 1.35); spin(f); hero_in(f, at=(0, .06, .27), size=SW * .82, mouth="smirk" if q < .55 else "o", open=.35, lid=.35 if q < .55 else .1, eyes="drop" if q < .7 else "wide", look=-.2, looky=.2 + .8 * k, ht=8 * k, lean=3 * k); dog_in(f, at=(.30, -.56, 1.035), size=.142, eye="drop" if q < .6 else "wide", m="smile" if q < .6 else "o", v=.3, lk=-.5, ears=.35 - .7 * k)
    f.front.append(lambda D, z: X.screen(D, _sp29.draw(carcam(f, "w"), z, q, w=.010), .9, 12, (1, .70, .34)))             # so low that it scrapes the road
    f.shake = .35 * ss(q, 1.15, 1.35)
    rush(f, 12, .35, 3); f.focus = 4.7; f.dofk = .5


def crumpled(a, t, k):
    """The bird after it met the tyre: beak folded like an accordion."""
    if k <= 0: C3.bird_fly(a, math.sin(2 * math.pi * 7 * t)); return
    with a.clip(poly([(-3, -4), (1.13, -4), (1.13, 4), (-3, 4)])): C3.bird_fly(a, math.sin(2 * math.pi * 7 * t))
    P = [(1.12, -.33)]
    for i in range(7): P.append((1.20 + .115 * i, -.33 + (.19 if i % 2 else -.19)))
    P.append((1.98, -.30)); a.ink(smooth([(x, y, "c") for x, y in P], closed=False), .21, INK, bias=0); a.ink(smooth([(x, y, "c") for x, y in P], closed=False), .10, "#59678a", bias=0)
    for i in range(3): b = 5 * t + 2.1 * i; a.shape(star(1.0 + .75 * math.cos(b), -1.15 + .22 * math.sin(b), .17), "#ffd23f", .036)


def star(x, y, r): return poly([(x + (r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5), y - (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5)) for i in range(10)])


@act("30")
def s30(f):
    """The bird checks the tyre with its beak. Full of air."""
    q = f.q; hit = .40; W_ = f.incar("w", (-1.02, 1.50, .40)); k = (inn(q, .12, hit, 2.2) if q < hit else 1 - .55 * out(q, hit, hit + .30)); A = f.incar("w", (-2.00, 2.55, .84)); P = np.asarray(A) + (np.asarray(W_) - A) * k * .62 + [0, 0, .03 * math.sin(22 * q)]
    f.draw(lambda a: crumpled(a, f.t, 1.0 if q >= hit else 0.0), 0.0, P, size=.155, zf=.5, noshadow=True, tilt=lerp(8, 24, k) + (14 * math.exp(-8 * (q - hit)) * math.sin(45 * (q - hit)) if q > hit else 0))
    if q > hit: x, y, _ = px(f, P + (W_ - A) * .16); f.front.append(rays(f, x, y, 60, 190, 14, "#fff4c8", .95 * math.exp(-9 * (q - hit)), 11, 3))
    f.shake = .8 * pulse(q, hit + .02, .05); rush(f, 14, .45, 4); f.focus = 2.4; f.dofk = .5


@act("31")
def s31(f):
    """One leaf. She really only had one leaf."""
    q = f.q; ch = q > 1.19; f.dofk = .6                                    # q in seconds; the word "salad" starts at .98
    e = ss(q, .90, 1.17); px, py = lerp(-1.42, -.62, e), lerp(1.25, .92, e); at = (.46, -.22, .87)
    dog_in(f, at=at, size=.185, m="chew" if ch else "o", eye="shut" if ch else "drop", lid=.25, lk=-.5 + .2 * e, napkin=True, v=.4, paws={-1: (px, py), 1: (.72, 1.55)}, ears=.12 * math.sin(9 * q))
    if not ch: f.draw(lambda a: turn(a, px, py, 0, lambda b: C5.fork_leaf(b, lerp(-88, -38, e) + 4 * math.sin(9 * q), 1.35)), 0.0, f.incar("w", (at[0], at[1] + .005, at[2])), size=.185, zf=.05, noshadow=True)
    hero_in(f, look=.95, looky=.3, mouth="flat", lid=.30 + .5 * blink(q, .95), ht=5, browR=.12); f.focus = 4.4


@act("32")
def s32(f):
    """Here comes the boss, in the best mood of his life."""
    q = f.q; spin(f); g = ss(q, .55, .75); hero_in(f, at=(-.11, .10, .115), size=SW * .95, look=.5 * g, mouth="flat", lid=.35); dog_in(f, at=(.225, -.08, .92), m="chew", lk=.7 * g, eye="drop")
    boss_in(f, eyes="happy", mouth="grin" if q < .9 else "yell", open=.4 + .3 * math.sin(26 * q), browA=0.0, look=-.9, ht=-6 + 5 * math.sin(13 * q), lean=-4, hl=(-1.55, .55 + .25 * math.sin(16 * q)), sl="point", rl=175, hat=1 + .10 * abs(math.sin(13 * q)), mo=1.0)
    rush(f, 12, .35, 5); f.shake = .08; f.focus = 7.3; f.dofk = .5


@act("33")
def s33(f):
    """He leans over his door and points down at it."""
    v = loud(f.t); q = f.q
    boss_in(f, at=(-.42, -.02, .10), size=SR * 1.06, eyes="happy" if q > .5 else "drop", lid=.25, mouth="yell", open=.30 + .70 * v, browA=0.0, look=-.9, looky=.7, lean=-15 - 3 * v, ht=-8 - 3 * v, hl=(-1.95, .62 + .16 * math.sin(20 * q)), sl="point", rl=128, hr=(.75, 2.3), hat=1 + .16 * v, mo=1.0 + v)
    rush(f, 14, .4, 6); f.shake = .25 * v; f.focus = 3.7; f.dofk = .6


@act("34")
def s34(f):
    """And gone he is, laughing."""
    v = loud(f.t); q = f.q; spin(f); u = q / f.d; hero_in(f, at=(-.11, .10, .115), size=SW * .95, look=.7, mouth="flat", lid=.42, ht=3); dog_in(f, at=(.225, -.08, .92), m="sad" if u > .3 else "smile", eye="drop", lid=.4, lk=.6)
    boss_in(f, eyes="happy", mouth="yell", open=.35 + .65 * v, browA=0.0, look=-.7, lean=-6, ht=-9 + 5 * math.sin(18 * q), hl=(-1.35, -.10 + .35 * math.sin(24 * q)), sl="fist", hr=(.70, 2.3), hat=1 + .22 * v, mo=1.5)
    rush(f, 16, .45, 7); f.shake = .15 + .3 * v; f.focus = 8.0; f.dofk = .5


# ------------------------------------------------------------------ why
AIR = np.array([(0, 4.6, .30), (0, 3.2, .16), (0, 2.1, .075), (0, 1.2, .070), (0, .62, .095), (0, .10, .120), (0, -.42, .145), (0, -.86, .22), (0, -1.20, .38), (0, -1.50, .55), (0, -1.80, .650), (0, -2.15, .665), (0, -2.9, .70), (0, -4.2, .85), (0, -6.0, 1.15)])


def airflow(f, n=11, amt=1.0, x0=.02, speed=2.4, wid=.030, col_="#39b6ff", core="#eaffff"):
    """Bright blue air: in at the nose, along the floor, up the channel, out through the fan."""
    from scipy.interpolate import CubicSpline
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(AIR, axis=0), axis=1))]); cs = CubicSpline(s, AIR); S = np.linspace(0, s[-1], 150); B = cs(S); rad = np.interp(S, [0, 1.5, 2.6, 4.2, 5.4, 6.4, 7.0, 7.4, 8.3, s[-1]], [.34, .13, .035, .040, .08, .13, .19, .20, .25, .60])

    def fn(D, z):
        l1, l2 = X.Lay(f.cam), X.Lay(f.cam)
        for i in range(n):
            o = (i + .5) / n * 2 - 1; ph = 2.4 * i; P = B + np.stack([np.full(len(S), x0 + .03 * math.sin(ph)), 0 * S, o * rad * .92 + .02 * np.sin(5 * S - 9 * f.t + ph) * (S > 6)], 1); P[:, 2] = np.maximum(P[:, 2], .02); x, y, d, v = X.vis(f.cam, z, P, .30); w = wid * f.cam.fpx / np.maximum(d, .5); out = np.interp(P[:, 1], (-6, -3.4, -2.5, -2.2, -1.80, -1.50), (0, .40, .30, 0, 0, 1)); pu = .35 + .65 * (.5 + .5 * np.sin(4.2 * S - 2 * math.pi * speed * f.t + ph)) ** 2; al = amt * v * pu * out * np.clip(S / .8, 0, 1) * np.clip((s[-1] - S) / 1.6, 0, 1); pt = np.stack([x, y], 1)
            X.ribbon(l1.c, pt, w * 2.8, X.rgb(col_), .62 * al, blend=skia.BlendMode.kSrcOver); X.ribbon(l2.c, pt, w, X.rgb(core), .98 * al, blend=skia.BlendMode.kSrcOver)
        a_, m = l1.arr(); D = X.alpha_over(D, a_, m); b_, m = l2.arr(); D = X.alpha_over(D, b_, m); return X.screen(D, b_ * np.array(X.rgb(col_), f32) * .5, .9, 12 * f.k, X.rgb(col_))
    f.front.append(fn)


@act("35")
def s35(f):
    """Cut open: where the air goes."""
    q = f.q; airflow(f, 11, ss(q, .05, .35)); f.fans.append((M.fan_of(), 1300 * q, 42)); f.shake = .10
    p = rig.pose("hero", t=f.t, hl=(-1.35, 1.75), sl="thumb", rl=-70, hr=(1.62, 1.35), mouth="grin", lid=.25 + .5 * blink(q, 1.0), look=.15, looky=.1, ht=-3 + 3 * pulse(q, .5, .2), front="r")
    f.draw(seated(p), rig.FOOT["hero"], (.16, .14, -.075), size=SW * 1.04, zf=.5, noshadow=True)
    f.focus = 5.4; f.dofk = .4


@act("36")
def s36(f):
    """Under the car everything flies to the fan, even his own sign."""
    q = f.q; F_ = np.array([0, -2.75, .56]); T0 = f.s.t0
    FX.streaks(f, (0, 1.4, .34), (0, -9.5, .30), 80, 5, T0 - 1, .42, .010, .06, "#bfeeff", .85, .5, (.95, .6, .22)); FX.leaves(f, (0, 1.6, .25), (0, -5.5, .55), T0 - .5, 60, 6, .45, .1, .035, .4, 0, .9, (.8, .5, .16), loop=.85)
    for i, (dr, t0, dur, x0, z0) in enumerate((("cup", .00, .50, -.46, .26), ("hat", .17, .50, .42, .30), ("sign", .33, .60, .10, .34))):
        u = (q - t0) / dur
        if not 0 < u < 1: continue
        e = u ** 1.7; A = np.array([x0, 1.35, z0]); P = A + (F_ - A) * e + np.array([.10 * math.sin(7 * u + i), 0, .04 * math.sin(9 * u)]); k = 1 - .85 * ss(u, .80, 1.0); r_ = 260 * u * (1 if i % 2 else -1)
        if dr == "sign":
            c, s = math.cos(math.radians(r_ * .5)), math.sin(math.radians(r_ * .5)); w, h = .26 * k, .156 * k; p = lambda a, b: P + np.array([a * c - b * s, .10 * a, a * s + b * c]); f.front.append(FX.quad(f, "s_dryer", p(w, h), p(-w, h), p(w, -h), p(-w, -h)))
        elif dr == "cup": f.draw(lambda a: C5.cup(a), 0.0, P, size=.16 * k, tilt=r_, zf=.2, noshadow=True)
        else: f.draw(lambda a: C5.straw_hat(a), 0.0, P, size=.12 * k, tilt=r_, zf=.2, noshadow=True)
    f.shake = .12; f.focus = 3.2; f.dofk = .5


@act("37")
def s37(f):
    """Pressed onto the road, ears and all."""
    q = f.q; k = ss(q, .10, .28); spin(f); hero_in(f, at=(-.12, .40, .335), size=SW * .78, mouth="grin", lid=.25, look=.3, sq=.05 * k, ht=2); dog_in(f, at=(.63, -.40, 1.02), size=.148, ears=-k, m="o" if k > .5 else "smile", eye="wide" if k > .5 else "drop", v=.2, lk=0)
    for i, (x, y) in enumerate(((.8, 1.7), (.0, 1.2), (.95, .3), (.95, -.9), (-.8, 1.5))):
        u = (q * 2.1 + .21 * i) % 1.0; P = f.incar("w", (x, y, 1.75 - .62 * u), sink=False); a_, b_, d = px(f, P); s = .13 * f.cam.fpx / d / f.k; al = k * math.sin(math.pi * u); f.front.append(ink_lines(f, [([(a_, b_ - 1.2 * s), (a_, b_ + .7 * s)], .34 * s, "#ffffff", al * .9), ([(a_ - .55 * s, b_ + .15 * s), (a_, b_ + .8 * s), (a_ + .55 * s, b_ + .15 * s)], .34 * s, "#ffffff", al * .9)]))
    FX.streaks(f, f.incar("w", (0, 2.7, .10)), (0, -7, 0), 26, 8, f.s.t0 - 1, .35, .014, .06, "#8fdcff", .85, .3, (.9, .3, .05)); f.shake = .5 * pulse(q, .22, .06); rush(f, 12, .4, 8); f.focus = 5.0; f.dofk = .5


VACN = np.array([.98 - .38, -.95, .27])


def hose(f, P0, P1, sag, wd=.060, wave=0.0):
    """Ribbed hose between two world points."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float); u = np.linspace(0, 1, 40)

    def fn(D, z):
        P = P0 + (P1 - P0) * u[:, None] + np.outer(4 * u * (1 - u), sag) + np.outer(np.sin(math.pi * u) * np.sin(11 * u - 24 * f.t), [wave, 0, wave]); x, y, d = f.cam.project(P); w = float(wd * f.cam.fpx / d.mean()); p = skia.Path(); p.moveTo(float(x[0]), float(y[0])); [p.lineTo(float(a), float(b)) for a, b in zip(x[1:], y[1:])]; l = X.Lay(f.cam); l.c.drawPath(p, X.paint(X.rgb("#1a1016"), 1, w * 1.32)); l.c.drawPath(p, X.paint(X.rgb("#5b6474"), 1, w))
        L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); n = max(6, int(L[-1] / (w * .52)))
        for s in np.linspace(0, L[-1], n)[1:-1]:
            i = min(len(L) - 2, max(0, int(np.searchsorted(L, s)) - 1)); q = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); cx, cy = x[i] + (x[i + 1] - x[i]) * q, y[i] + (y[i + 1] - y[i]) * q; tx, ty = x[i + 1] - x[i], y[i + 1] - y[i]; m = math.hypot(tx, ty) + 1e-6; nx, ny = -ty / m, tx / m; l.c.drawLine(float(cx - nx * w * .46), float(cy - ny * w * .46), float(cx + nx * w * .46), float(cy + ny * w * .46), X.paint(X.rgb("#2a303c"), 1, w * .16)); l.c.drawLine(float(cx - nx * w * .30), float(cy - ny * w * .30), float(cx - nx * w * .10), float(cy - ny * w * .10), X.paint(X.rgb("#aab6c8"), .9, w * .16))
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    return fn


def nozzle(a):
    """Suction pipe with its foot: mouth at the origin, looking to the left."""
    a.shape(capsule(.55, 0, 2.6, .55, .24, .24), "#c9d3df", .070, shade="#5f6e84", sa=.6, sdx=.02, sdy=.10, sblur=.07, lite="#ffffff", la=.9); a.shape(smooth([(-.02, -1.05, "c"), (.34, -1.05), (.86, -.34), (.90, .34), (.34, 1.05), (-.02, 1.05, "c")]), "#d8261c", .075, shade="#6d0a0a", sa=.6, sdx=.08, sdy=.12, sblur=.09, lite="#ff9a84", la=.8); a.shape(rrect(-.16, -1.10, .18, 2.20, .05), "#2a303c", .055)


@act("38")
def s38(f):
    """The mayor's new hair meets the vacuum cleaner."""
    q = f.q; t1 = f.w(18, 18) - f.s.t0; pull = ss(q, t1 - .16, t1); off = q > t1; u = max(0.0, q - t1); pos = np.array([-.12, -.95, .03]); hd = f.at("mayor", pos, (.15, -.75)); N0 = np.array([.95, -1.10, 1.98]); Nn = lerp(np.array([1.45, -1.05, 2.5]), N0, ss(q, .02, .30)); Nn = np.array(Nn) + [-.16 * pull * (not off), 0, -.05 * pull]
    f.card("mayor", pos, zf=.4, hairdo="ginger" if not off else "bald", up=.9 * pull, eyes="drop" if q < .35 else "wide", lid=.4, look=-.5 if q < .28 else .8, looky=0 if q < .28 else -.5, mouth="smile" if q < .32 else "yell" if off else "o", open=.7, hl=(-1.0, -.25) if q < .32 else ((-.95, -.85) if not off else (-.55, -1.05)), hr=(1.15, 2.4) if q < .32 else ((.95, -.95) if not off else (.55, -1.05)), sl="open", sr="open", rl=-70, rr=-110, front="lr", lean=5 * pull * (not off) - 4 * off, ht=6 * pull * (not off))
    if off and u < .22: P = lerp(np.array(hd), Nn + [-.05, 0, 0], (u / .22) ** 1.5); f.draw(lambda a: C5.wig(a, "ginger", f.t, .8, 1.0), -.9, P, size=HR * lerp(1, .35, u / .22), tilt=60 * u / .22, zf=.5, noshadow=True)
    k = 1 + (.55 * math.sin(math.pi * min(1, u / .5)) if off else 0); f.draw(lambda a: turn(a, 0, 0, 18, lambda b: (b.c.scale(1 + .25 * (k - 1), k), nozzle(b))), 0.0, Nn, size=.125, zf=.6, noshadow=True, tilt=4 * math.sin(40 * q))
    end = np.array(Nn) + np.array([.30, 0, .02]); f.front.append(hose(f, VACN, end, [.75, 0, .05], .075, .03)); f.shake = .4 * pulse(q, t1, .06) + .06
    x, y, _ = px(f, Nn + [-.1, 0, 0]); xh, yh, _ = px(f, hd)
    if q > .28: r = np.random.default_rng(int(f.t * 30)); f.front.append(ink_lines(f, [([(lerp(xh - 160 + 320 * a, x, .25 * b), lerp(yh - 210 + 300 * c_, y, .25 * b)), (lerp(xh - 160 + 320 * a, x, .25 * b + .35), lerp(yh - 210 + 300 * c_, y, .25 * b + .35))], 4 + 4 * b, "#ffffff", .75) for a, b, c_ in r.random((9, 3))]))
    if off: f.front.append(rays(f, xh, yh + 40, 190, 300, 18, "#fff4c8", .95 * math.exp(-7 * u), 11, 5))
    f.focus = 3.6; f.dofk = .6


# ------------------------------------------------------------------ the wing and the hand made of wind
@act("39")
def s39(f):
    """While he is fast, a big hand holds his wing down."""
    q = f.q; k = back(q, .0, .34, 1.4); p = .5 + .5 * math.sin(2 * math.pi * 2.2 * q); P = f.incar("r", (0, -2.22, 1.66 + 2.2 * (1 - min(1, k)) - .02 * p)); f.draw(lambda a: C5.wind_grip(a, f.t, p, min(1, q / .15)), 0.0, P, size=.335, zf=1.2, noshadow=True)
    boss_in(f, look=.5, eyes="happy", mouth="grin", browA=0, ht=4 * math.sin(9 * q)); FX.streaks(f, f.incar("r", (0, .2, 1.9)), (0, -14, 0), 34, 9, f.s.t0 - 1, .4, .016, .05, "#ffffff", .7, .6, (1.5, .5, .5)); rush(f, 14, .4, 9); f.focus = 5.0; f.dofk = .5


@act("39b")
def s39b(f):
    """Fast means happy."""
    q = f.q; p = .5 + .5 * math.sin(2 * math.pi * 2.2 * q + 1); f.draw(lambda a: C5.wind_grip(a, f.t + .5, p, .9), 0.0, f.incar("r", (0, -1.95, 1.66 - .02 * p)), size=.335, zf=.02, noshadow=True)
    boss_in(f, eyes="happy" if q > .4 else "drop", lid=.2, mouth="grin", browA=0.0, look=.3, ht=5 * math.sin(11 * q), hr=(1.30, .85), sr="thumb", rr=0, hat=1 + .08 * abs(math.sin(20 * q)), mo=1.0); rush(f, 22, .6, 10); f.shake = .15; f.focus = 5.2; f.dofk = .5


def wheel2d(a, turn_=0.0):
    """Steering wheel with two fists, seen by the driver.  Rim radius 2.4 at the origin."""
    with a.at(0, 0, turn_):
        o = op_sub(oval(0, 0, 2.55, 2.55), oval(0, 0, 2.08, 2.08)); a.shape(o, "#2a2430", .10, shade="#0c0a10", sa=.6, sdx=.10, sdy=.12, sblur=.10, lite="#8b7f9c", la=.8)
        for b in (180, 0, 90): a.shape(capsule(.5 * math.cos(math.radians(b)), .5 * math.sin(math.radians(b)), 2.15 * math.cos(math.radians(b)), 2.15 * math.sin(math.radians(b)), .26, .18), "#c9d3df", .08, shade="#5f6e84", sa=.6)
        a.shape(oval(0, 0, .72, .72), "#d3170f", .10, shade="#5c0606", sa=.6, sdx=.10, sdy=.10, sblur=.09, lite="#ff9a84", la=.8); a.shape(star(0, 0, .40), "#ffd23f", .05)
        for s in (-1, 1): limb_(a, s)


def limb_(a, s):
    E = (s * 2.30, -.35); a.line([(s * 3.9, 4.2), (s * 3.3, 1.6), E], .52, INK, taper=None); a.shape(capsule(s * 3.9, 4.2, s * 3.35, 1.9, .62, .52), "#f6f8ff", .09, shade="#8d9ac6", sa=.6); rig.fist(a, E[0], E[1], -90, s, 2.35)


@act("40")
def s40(f):
    """A sharp corner. Others have been here before."""
    q = f.q; w = 2.5 * math.sin(9 * q); y = 40 * ss(q, .55, .7); f.front.append(_dash(f, w, y)); rush(f, 10, .3, 11); f.shake = .10 + .5 * ss(q, .5, .62); f.focus = 25.0; f.dofk = .3


def _dash(f, w, dy):
    def fn(D, z):
        from ink import Art
        k = f.k; s = 86.0 * k; h, wd = D.shape[:2]; a = Art(wd / s, h / s, 540 * k / s, (1690 + dy) * k / s, s); a.shape(smooth([(-9, 3.0), (-6.4, .55), (-2.5, -.35), (2.5, -.35), (6.4, .55), (9, 3.0), (9, 9, "c"), (-9, 9, "c")]), "#d3170f", .12, shade="#6d0808", sa=.6, sdx=.0, sdy=-.35, sblur=.25, lite="#ff8f7a", la=.8); a.shape(smooth([(-1.0, -.42, "c"), (1.0, -.42, "c"), (1.35, 9, "c"), (-1.35, 9, "c")]), "#f4f3ee", .0); a.shape(smooth([(-9, 5.2), (-4, 1.7), (4, 1.7), (9, 5.2), (9, 12, "c"), (-9, 12, "c")]), "#241d28", .12)
        with a.at(0, 1.2, 0, 1, .92): wheel2d(a, w)
        im = a.premul().astype(np.float32) / 255.0; return X.alpha_over(D, im[..., :3], im[..., 3])
    return fn


@act("41")
def s41(f):
    """He brakes, and the hand says goodbye."""
    q = f.q; gone, off = ss(q, .28, .37), ss(q, .33, .46); P = f.incar("r", (0, -2.22, 1.66))
    if gone < 1: f.draw(lambda a: C5.wind_grip(a, f.t, 0, 1 - gone), 0.0, P + np.array([0, 0, .8 * gone]), size=.335, zf=1.2, noshadow=True)
    if off > 0: f.draw(lambda a: C5.wind_wave(a, f.t, off, 20 * math.sin(2 * math.pi * 2.6 * (q - .3))), 1.2, P + np.array([.10, 0, .34 + .10 * off + .16 * max(0, q - .5)]), size=.225, zf=1.4, noshadow=True)
    boss_in(f, eyes="happy" if q < .4 else "drop", lid=.2, look=.2, mouth="grin", browA=0, ht=-6 * ss(q, .1, .25) + 4); tyre_smoke(f, "r", ((-.85, -1.35, 0), (.85, -1.35, 0), (-.85, 1.38, 0), (.85, 1.38, 0)), f.s.t0 + .10, 1.0, 21, dur=1.1); f.shake = .5 * ss(q, .08, .2); f.focus = 5.4; f.dofk = .5


# ------------------------------------------------------------------ the corner
def rails(f, o, y0, y1, k, gauge=.74, step=1.05):
    """Two see-through rails with sleepers laid along the road (offset o from its middle), growing toward y1 as k goes 0 -> 1."""
    from plan import road

    def fn(D, z):
        l = X.Lay(f.cam); c = l.c; e = y0 + (y1 - y0) * k
        for y in np.arange(y0, e, step):
            q = np.array([[*road(y + a, o + b)[:2], .03] for a, b in ((-.13, -gauge - .28), (-.13, gauge + .28), (.13, gauge + .28), (.13, -gauge - .28))]); x, yy, d = f.cam.project(q)
            if d.min() < .5: continue
            c.drawPath(poly(list(zip(map(float, x), map(float, yy)))), X.paint(X.rgb("#9fdcff"), .55))
        for s in (-1, 1):
            P = np.array([[*road(y, o + s * gauge)[:2], .05] for y in np.linspace(y0, e, 90)]); x, yy, d = f.cam.project(P); v = (d > .5).astype(f32); w = f.cam.fpx / np.maximum(d, .5); pt = np.stack([x, yy], 1); X.ribbon(c, pt, .17 * w, X.rgb("#2f7fb8"), .75 * v, blend=skia.BlendMode.kSrcOver); X.ribbon(c, pt, .10 * w, X.rgb("#f2fcff"), .98 * v, blend=skia.BlendMode.kSrcOver)
        rgb, a = l.arr(); m = cv2.GaussianBlur((M.fast.world_of(f.cam, z)[..., 2] < .13).astype(f32), (0, 0), .7 * f.k); return X.alpha_over(D, rgb * m[..., None], a * m)     # on the road only, never over a car
    f.back.append(fn)


@act("42")
def s42(f):
    """Round the bend as if on rails."""
    q = f.q; spin(f); hero_in(f, at=(-.11, .10, .115), size=SW * .95, mouth="smirk", lid=.4, look=.4); dog_in(f, at=(.25, -.08, .92), m="smile", eye="happy", ears=.8); rails(f, -1.55, 240, 292, out(q, .02, .55)); FX.leaves(f, f.incar("w", (0, -2.6, .3)), f.incar("w", (0, -5, 0)) - f.incar("w", (0, 0, 0)), f.s.t0 - .4, 44, 7, 1.2, 1.2, .07, .7, 1.2, 1.0, .5, loop=.7); rush(f, 12, .35, 12); f.focus = 9.0; f.dofk = .4


def cap2d(a):
    """Conductor's cap, brim line at the origin."""
    a.shape(smooth([(-.78, -.05, "c"), (-.98, -.62), (-.60, -.98), (0, -1.04), (.60, -.98), (.98, -.62), (.78, -.05, "c")]), "#2f4f9e", .056, shade="#12234f", sa=.6, sdx=.10, sdy=.09, sblur=.08, lite="#9ab4ff", la=.7); a.shape(smooth([(-.80, -.30, "c"), (.80, -.30, "c"), (.80, -.02, "c"), (-.80, -.02, "c")]), "#d62f38", .046); a.shape(smooth([(-.82, -.02), (0, .10), (.82, -.02), (.70, .24), (0, .36), (-.70, .24)]), "#17141c", .050, lite="#7f86b8", la=.8); a.shape(oval(0, -.17, .14), "#ffcf4a", .036)


@act("43")
def s43(f):
    """Not a drop spilled."""
    q = f.q; s = ss(q, .25, .50) * (1 - ss(q, 1.0, 1.2)); spin(f)
    hero_in(f, at=(-.05, .10, .02), size=SW * 1.05, eyes="shut" if .35 < q < .95 else "drop", lid=.4, mouth="flat" if s > .4 else "smirk", hr=(lerp(1.05, .62, s), lerp(1.35, .62, s)), pr=lambda a, rot, sd: turn(a, 0, 0, -14 * s, lambda b: (b.c.scale(.8, .8), mug(.02, f.t, .8, 0.0)(b, 0, 1))), sr="none", hl=(-.62, 2.2), ht=-5 * s, front="lr"); lap(f.cards[-1])
    f.draw(lambda a: (C5.poodle(a, "car", f.t, m="smile", eye="happy" if q > .5 else "drop", ears=.25 * math.sin(7 * q), lk=-.4), turn(a, 0, -.72, -4, cap2d)), 0.0, f.incar("w", (.30, -.12, .88)), size=.17, zf=.04, noshadow=True); rush(f, 14, .45, 13); f.focus = 1.6; f.dofk = .5


@act("44")
def s44(f):
    """One of them takes the corner."""
    q = f.q; spin(f); hero_in(f, mouth="smirk"); boss_in(f, eyes="happy", mouth="yell", open=.4 + .3 * math.sin(24 * q), browA=0.0, look=.4, hr=(1.30, -.2 + .3 * math.sin(17 * q)), sr="open", lean=5); W4 = ((-.85, -1.35, 0), (.85, -1.35, 0), (-.85, 1.38, 0), (.85, 1.38, 0)); tyre_smoke(f, "r", W4, f.s.t0 - .5, 1.0, 48, dur=2.2)
    skid(f, "r", 233.0); f.shake = .2; f.focus = 9.0; f.dofk = .5


def skid(f, k, y0):
    """Black lines behind the locked wheels."""
    def fn(L, z):
        l = X.Lay(f.cam); c = f.car(k); w = motion.world(c, np.array([(-.85, -1.35, .02), (.85, -1.35, .02)]))
        for i, s in enumerate((-1, 1)):
            P = np.stack([np.linspace(c["x"] + s * .85, w[i][0], 60) + .03 * np.sin(np.linspace(0, 9, 60)), np.linspace(y0 - 1.5, w[i][1], 60), np.full(60, .015)], 1); P = P[(P - f.cam.loc) @ f.cam.f > .8]
            if len(P) > 1: x, y, d, v = X.vis(f.cam, z, P, .3); X.ribbon(l.c, np.stack([x, y], 1), .22 * f.cam.fpx / np.maximum(d, .5), X.rgb("#ffffff"), .75 * v, blend=skia.BlendMode.kSrcOver)
        _, a = l.arr(); return L * (1 - .80 * a[..., None])
    f.lin.insert(0, fn)


@act("45")
def s45(f):
    """He looks back and enjoys it."""
    q = f.q; boss_in(f, eyes="happy", mouth="yell", open=.45 + .35 * abs(math.sin(15 * q)), browA=0.0, look=1.0, ht=10 + 5 * math.sin(15 * q), lean=6, hl=(-.55, 2.2), hr=(1.45, .55 + .2 * math.sin(15 * q)), sr="point", rr=-20, hat=1 + .18 * abs(math.sin(15 * q)), mo=1.5); tyre_smoke(f, "r", ((-.85, -1.35, 0), (.85, -1.35, 0), (-.85, 1.38, 0), (.85, 1.38, 0)), f.s.t0 - .6, .8, 28, dur=1.5); f.shake = .25; f.focus = 4.6; f.dofk = .6


def bye(q, sp=2.6): s = math.sin(2 * math.pi * sp * q); return dict(hl=(-1.42 - .26 * s, -1.06), hr=(1.42 + .26 * s, -1.06), sl="open", sr="open", rl=-90 - 20 * s, rr=-90 + 20 * s, front="lr")


@act("46")
def s46(f):
    """Bye bye! With both hands."""
    q = f.q; boss_in(f, at=(-.33, -.02, .16), eyes="happy", mouth="yell" if q % .5 < .32 else "grin", open=.55, browA=0.0, look=.8, ht=5 * math.sin(2 * math.pi * 1.3 * q), hat=1 + .14 * abs(math.sin(16 * q)), mo=1.4, **bye(q)); tyre_smoke(f, "r", ((-.85, -1.35, 0), (.85, -1.35, 0), (-.85, 1.38, 0), (.85, 1.38, 0)), f.s.t0 - .6, .8, 36, seed=9, dur=1.9); f.shake = .25; f.focus = 4.9; f.dofk = .6


@act("46b")
def s46b(f):
    """He is the only one who doesn't see it coming."""
    q = f.q; f.shake = .35; boss_in(f, at=(-.33, -.02, .20), size=SR * 1.05, eyes="happy", mouth="grin", browA=0.0, look=-.6, ht=5 * math.sin(2 * math.pi * 1.3 * q + 1), **bye(q + .2)); tyre_smoke(f, "r", ((-.85, -1.35, 0), (.85, -1.35, 0), (-.85, 1.38, 0), (.85, 1.38, 0)), f.s.t0 - .6, .9, 32, seed=4, dur=1.55); f.focus = 5.6; f.dofk = .5


@act("47")
def s47(f):
    """He turns round. The grin goes first, then the colour."""
    q = f.q; tr = ss(q, .10, .24); see = ss(q, .26, .36)
    if q < .17: kw = dict(eyes="happy", mouth="grin", look=.9, ht=6 * (1 - tr), **bye(q))
    else: kw = dict(eyes="wide", mouth="grin" if q < .28 else "o", open=1.0 * see, look=.0, looky=.1, ht=-3 * tr, hl=(-1.35, lerp(-.7, .15, see)), hr=(1.35, lerp(-.7, .15, see)), sl="open", sr="open", rl=-90, rr=-90, front="lr", browL=.22 * see, browR=.22 * see, sweat=min(1, max(0, (q - .3) * 1.6)))
    boss_in(f, at=(-.33, -.02, .25 + .15 * see + .04 * pulse(q, .36, .05)), browA=0.0, flush=0.0, hat=1 + .55 * pulse(q, .32, .06), hy=-.06 * see, **kw); f.shake = .2 + .4 * see; f.evb += -.10 * see; f.focus = 3.7; f.dofk = .7


def planks(f, P, t0, n, seed, V=(0, 7, 3.0), sp=2.6, size=(.10, .95), cols=("#f7f3e8", "#efe8d6", "#e2483a")):
    """Boards knocked out of the fence."""
    q = f.t - t0
    if q <= 0: return
    r = np.random.default_rng(seed); V0 = np.asarray(V, float) + r.normal(0, sp, (n, 3)); S = np.asarray(P, float) + r.uniform(-1, 1, (n, 3)) * [1.2, .2, .9] + V0 * q + np.array([0, 0, -4.6]) * q * q; S[:, 2] = np.maximum(S[:, 2], .06); ph, fr = r.uniform(0, 6.28, n), r.uniform(-14, 14, n); L_ = r.uniform(.35, 1.0, n) * size[1]

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, S, .3)
        for i in np.argsort(-d):
            if not v[i] or d[i] < .4: continue
            m = f.cam.fpx / d[i]; w, h = size[0] * m, L_[i] * m; c = l.c; c.save(); c.translate(float(x[i]), float(y[i])); c.rotate(math.degrees(ph[i] + fr[i] * q)); p = smooth([(-w / 2, -h / 2, "c"), (-w * .1, -h * .42, "c"), (w * .15, -h * .55, "c"), (w / 2, -h * .44, "c"), (w / 2, h / 2, "c"), (w * .1, h * .40, "c"), (-w * .2, h * .52, "c"), (-w / 2, h * .42, "c")]); c.drawPath(p, X.paint(X.rgb("#2a1a14"), 1, max(1.6, .05 * m * .5))); c.drawPath(p, X.paint(X.rgb(cols[i % 3 if i % 5 == 0 else i % 2]), 1)); c.drawLine(float(-w * .1), float(-h * .3), float(-w * .1), float(h * .3), X.paint(X.rgb("#b9a98a"), .8, max(1, w * .10))); c.restore()
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.front.append(fn)


@act("48")
def s48(f):
    """A fresh hole in the fence, with both arms up."""
    q = f.q; T0 = f.s.t0 - .06; x, y, a = plan.road(240.0 + 13.4, 6.3); P = np.array([x, y, 1.1]); n_ = np.array([math.cos(a), math.sin(a), 0.0]); planks(f, P, T0, 46, 5, V=-3.2 * n_ + np.array([0, 0, 3.4]), sp=2.3)
    FX.ring(f, P, n_, .3, 3.0, T0, .8, n=50, size=(.35, 1.15), alpha=.75, c=(.98, .95, .88), d=(.66, .60, .54)); FX.ring(f, P - [0, 0, .9], (0, 0, 1), .4, 3.4, T0, .9, n=40, size=(.3, 1.0), alpha=.6, seed=9)
    u = q + .03; B = dp("48", np.interp(u, [0, .30, .55, .80], [500, 610, 660, 640]), np.interp(u, [0, .15, .30, .55, .80], [1010, 640, 430, 290, 240]), np.interp(u, [0, .30, .80], [10.6, 8.2, 5.6]), min(1, q / f.d)); p = rig.pose("boss", t=f.t, eyes="wide", mouth="yell", open=1.0, browA=0.0, hat=0.0, hair=1.0, legfn=C.bent({-1: ((-.95, 3.35), (-1.25, 4.05)), 1: ((.95, 3.35), (1.30, 4.0))}, turn=(20, -20)), hl=(-1.55, -.55), hr=(1.55, -.55), sl="open", sr="open", rl=-110, rr=-70, front="lr"); f.draw(lambda a_: rig.boss(a_, p), 2.6, B, size=HR, tilt=-420 * u, zf=.3, noshadow=True); hat_card(f, B + np.array([-.5 - .5 * u, 0, .55 + .5 * u]), HR, 300 * u)
    f.shake = 1.5 * math.exp(-6 * q); f.focus = 9.0; f.dofk = .4
    if q < .12: f.post.append(lambda D, z: D * (1 - .75 * (1 - q / .12)) + .75 * (1 - q / .12) * np.array((1.0, .97, .90), f32))


# ------------------------------------------------------------------ the way home
@act("49")
def s49(f):
    """Off the café's awning, past the gull with the good hair."""
    q = f.q; A = np.array([-6.55, .55, 3.05]); hit = .30; S0, S2 = np.array([-1.0, 5.5, 9.0]), np.array([-3.1, -2.6, 9.5])
    if q < hit: u = q / hit; P = S0 + (A - S0) * u ** 1.25
    else: u = (q - hit) / (f.d - hit); P = A + (S2 - A) * u ** .85
    sq = pulse(q, hit, .05); p = rig.pose("boss", t=f.t, eyes="wide", mouth="yell", open=.9, browA=0.0, hat=0.0, hair=1.0, sq=.45 * sq, legfn=C.bent({-1: ((-.95, 3.35), (-1.25, 4.05)), 1: ((.95, 3.35), (1.30, 4.0))}, turn=(20, -20)), hl=(-1.6, .1 + .2 * math.sin(30 * q)), hr=(1.6, .1 - .2 * math.sin(30 * q)), sl="open", sr="open", rl=-160, rr=-20, front="lr"); f.draw(lambda a: rig.boss(a, p), 3.0, P + [0, 0, .75], size=HR * 1.25, tilt=-300 * q if q < hit else -90 + 420 * (q - hit), zf=2.5, noshadow=True)
    if q > hit: x, y, _ = px(f, A); f.front.append(rays(f, x, y - 20, 80, 230, 16, "#fff4c8", .95 * math.exp(-8 * (q - hit)), 11, 3)); FX.ring(f, A + [0, 0, .1], (0, 0, 1), .3, 1.8, f.s.t0 + hit, .6, n=30, size=(.12, .42), alpha=.6); papers(f, A, (0, -1, 2.4), f.s.t0 + hit, 12, 5, .15, 1.6, 1.6); FX.leaves(f, A + [0, 0, .3], (0, -1, 3), f.s.t0 + hit, 40, 3, 2.0, 1.6, .08, box=.8, cols=("#f04f8a", "#ff8ab8", "#6fae2e", "#9fcf3a"))
    G = np.array([lerp(-1.1, -2.6, q / f.d), -1.4, 3.25 + .1 * math.sin(6 * q)]); f.draw(lambda a: C5.gull_fly(a, f.t), 0.0, G, size=.27, zf=.5, noshadow=True); f.shake = .8 * pulse(q, hit + .03, .07); f.focus = 7.0; f.dofk = .4


def crash_pose(f, **k): return rig.pose("boss", t=f.t, browA=0.0, hat=0.0, hair=1.0, legfn=C.bent({-1: ((-.95, 3.35), (-1.25, 4.05)), 1: ((.95, 3.35), (1.30, 4.0))}, turn=(20, -20)), hl=(-1.55, -.55), hr=(1.55, -.55), sl="open", sr="open", rl=-110, rr=-70, front="lr", **k)


@act("50")
def s50(f):
    """Through the roof of his own workshop: and there is the hole from the first picture."""
    q = f.q; hit = .27; H, _ = M.hole3(); C0 = H.mean(0); pos = np.array([.98, -2.62, 0])
    if q >= hit: f.usez = "50h"
    k = max(0.0, q - hit); saw = q > .56
    if q >= hit:
        P = C0 + np.array([-.05, -.42, -.905]) * (1.0 + 13.0 * k); p = crash_pose(f, eyes="wide", mouth="yell", open=1.0)
        if k < .30: f.draw(lambda a: rig.boss(a, p), 2.4, P, size=HR * 1.05, tilt=10 + 30 * k, zf=.4, noshadow=True)
        after_crash(f, f.s.t0 + hit); f.shake = 1.6 * math.exp(-7 * k); M.shaft(f, min(1, k / .15))
    st = .30 * math.sin(2 * math.pi * 5.2 * (f.t - plan.END)); Q = rimpt(150); kw = dict(lean=-9 + 2.2 * st, ht=-7 + 3 * st, mouth="grin", lid=.12, lid2=.10, look=-.8, looky=.5, browA=.4, front="l") if q < hit - .02 or saw else dict(lean=-4, ht=6, mouth="o", open=.6, eyes="wide", look=0, looky=-.9, front="l")
    from act4 import tool
    if saw: f.front.append(lambda D, z: X.screen(D, _sp1.draw(f.cam, z, f.t - plan.END, w=.012), .9, 14, (1, .72, .38))); light(f, lambda: X.flash(f.cam, Q, .42, (1.0, .72, .35), .45))
    f.card("hero", pos, zf=.5, **{**kw, **tool(f, "hero", pos, Q, lambda a: C5.padsaw(a, 2.45), 2.05 + (st if q < hit or saw else 0), "l")}); bird(f, (-.62, -1.86, 1.02), .115, tilt=3 * math.sin(40 * f.t)); f.focus = 4.2


def after_crash(f, t0):
    """Tiles and dust under the hole in the roof; t0 = when he came through."""
    H, _ = M.hole3(); C0 = H.mean(0); tiles(f, C0, t0, 44, 6); FX.ring(f, C0 + [0, 0, -.2], nrm((-.05, -.42, -.905)), .5, 2.4, t0, .8, n=44, size=(.22, .8), alpha=.7, fwd=1.0)


def tiles(f, P, t0, n, seed):
    """Roof tiles and splinters coming down with him."""
    q = f.t - t0
    if q <= 0: return
    r = np.random.default_rng(seed); V = r.normal(0, 1.7, (n, 3)) + np.array([-.1, -1.6, -2.0]); S = np.asarray(P, float) + r.uniform(-1, 1, (n, 3)) * [1.2, .9, .3] + V * q + np.array([0, 0, -4.9]) * q * q; ph, fr = r.uniform(0, 6.28, n), r.uniform(-12, 12, n); z_ = r.uniform(.05, .17, n); up = S[:, 2] > .04; S[:, 2] = np.maximum(S[:, 2], .04)

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, S, .3)
        for i in np.argsort(-d):
            if not v[i] or d[i] < .4: continue
            s = float(z_[i] * f.cam.fpx / d[i]); c = l.c; c.save(); c.translate(float(x[i]), float(y[i])); c.rotate(math.degrees(ph[i] + fr[i] * (q if up[i] else .3))); w = i % 4 == 0; p = rrect(-s * (.28 if w else .8), -s * (1.6 if w else .55), s * (.56 if w else 1.6), s * (3.2 if w else 1.1), s * .2); c.drawPath(p, X.paint(X.rgb("#2a120a"), 1, max(1.5, .22 * s))); c.drawPath(p, X.paint(X.rgb("#b9793a" if w else ("#d8603a", "#c24a2a", "#e8804e")[i % 3]), 1)); c.restore()
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.front.append(fn)
