"""What everyone does in every shot."""
import math
import sys

import numpy as np

sys.path.insert(0, "/home/claude/jet/shots")
import defs
import vfx as X
from film import HR, back, lerp, nrm, out, pulse, ss
from rig import _binoc, _binoc_up, _file, _knife, bar_prop, clipboard, cloth, mug, snips
from cast import capsule
from ink import INK, col, mix, op_or, oval, poly, rrect, smooth

ACT = {}


def act(id):
    def d(fn):
        ACT[id] = fn
        return fn
    return d


def wob(t, f, a, p=0.0):
    return a * math.sin(2 * math.pi * f * t + p)


def blink(t, *at):
    """Extra eyelid for quick blinks."""
    return max([0.0] + [max(0.0, 1 - abs(t - q) / 0.07) for q in at])


# ------------------------------------------------------------------ 01  the cut, and the pull-back
STOOL = (1.36, -0.95, 0.0)
CUTS = [(-0.45, 0.36), (0.50, 0.86), (1.02, 1.30), (1.55, 1.80), (2.05, 2.30)]


def _bite(t):
    """World point where the blades meet the metal, and how open they are."""
    A = X.HERO_ENG(X.rim(np.array(9.0), -1.90, 1.43)); B = X.HERO_ENG(X.rim(np.array(1.0), -1.52, 1.45)); C = X.HERO_ENG(X.rim(np.array(-8.0), -1.86, 1.43))
    D = X.HERO_ENG(X.rim(np.array(-20.0), -1.62, 1.45))
    if t < 0.40:
        k = ss(t, -0.35, 0.34); P = A + (B - A) * k
    elif t < 0.95:
        k = ss(t, 0.46, 0.84); P = B + (C - B) * k
    else:
        k = ss(t, 0.95, 1.1); P = C + (D - C) * k
    o = 0.75
    for a, b in CUTS:
        if a - 0.10 <= t <= b + 0.06:
            o = 0.75 * (1 - ss(t, a, b - 0.05)) + 0.75 * ss(t, b, b + 0.06)
    return P, max(0.0, o)


_sp1 = X.Sparks([(a, b, 260, lambda t: _bite(t)[0], (-0.45, -0.65, 0.42), 0.42, 4.2) for a, b in CUTS] + [(0.36, 0.40, 1500, lambda t: _bite(0.36)[0], (-0.3, -0.7, 0.5), 0.7, 5.5)], seed=3)


def chip(a):
    """The piece of metal that falls out of the notch."""
    p = smooth([(-0.62, 0.30, "c"), (0.0, -0.52, "c"), (0.62, 0.30, "c"), (0.0, 0.40)])
    a.lin(p, (-0.5, -0.4), (0.5, 0.4), ["#f6fbff", "#9fb0c2", "#e8f1fa"], [0, 0.5, 1])
    a.ink(p, 0.075)


@act("01")
def s01(f):
    t = f.t
    P, o = _bite(t)
    pos = STOOL[:2] + (0.90,)
    near = 1 - ss(t, 1.25, 1.5)
    x, y = f.local("hero", pos, P)
    ang = 226 + 3 * math.sin(t * 7)
    a = math.radians(ang)
    jol = sum(pulse(t, b, 0.05) for _, b in CUTS)
    H = (x - 1.72 * math.cos(a), y - 1.72 * math.sin(a))
    f.card("hero", pos, hl=H, rl=ang, pl=snips(round(o, 2)), front="l", hr=(1.02, 2.12), look=-1, looky=0.25, lid=0.30 + 0.3 * jol, lid2=0.26 + 0.3 * jol, mouth="smile" if t < 0.9 else "smirk", browA=0.35, ht=-5 - 2 * jol,
           hx=-0.05, lean=-3 - 2 * jol, sq=0.02 * jol)
    if 0.38 < t < 1.25:
        q = t - 0.38
        C = X.HERO_ENG(X.rim(np.array(0.0), -1.80, 1.45)) + np.array([-0.55 * q, -0.55 * q, 0.55 * q - 4.4 * q * q])
        f.draw(chip, 0.0, C, size=0.30, tilt=-360 * q * 1.2, front=0.6, noshadow=True)
    f.front.append(lambda D, z: X.screen(D, X.screen(np.zeros_like(D), _sp1.draw(f.cam, z, t)) , 0.9, 14, (1, 0.75, 0.42)))
    hot = max((pulse(t, 0.5 * (a_ + b_), 0.12) for a_, b_ in CUTS))
    f.back.append(lambda D, z: X.screen(D, X.flash(f.cam, P, 0.55, (1.0, 0.66, 0.30), 0.55 * hot * (0.8 + 0.2 * math.sin(t * 130)))))
    f.focus = 3.0 if t < 1.2 else 3.0 + 5 * ss(t, 1.2, 1.7)
    f.dofk = 1.0


# ------------------------------------------------------------------ 03  "You see,"
@act("03")
def s03(f):
    t = f.t
    k = back(t, 2.85, 3.12)
    pos = STOOL[:2] + (0.90,)
    f.card("hero", pos, look=lerp(-1.0, 0.1, ss(t, 2.88, 3.0)), hx=lerp(-0.10, 0.03, k), ht=lerp(-9, 5, k), hy=-0.05 * k, lean=lerp(-4, 3, k), browR=0.16 * k, browL=-0.02, lid=0.34 + 0.6 * blink(t, 3.55), lid2=0.26 + 0.6 * blink(t, 3.55),
           mouth="smirk", hl=(lerp(-1.3, -1.12, k), lerp(1.1, 0.95, k)), rl=lerp(-120, -108, k), pl=snips(0.25), hr=(lerp(1.0, 1.24, k), lerp(2.0, 0.62 + 0.05 * math.sin(t * 9), k)), sr="point" if t > 2.98 else "fist", rr=-86, front="lr")
    f.focus = 2.7


# ------------------------------------------------------------------ 04  flying down the hall
@act("04")
def s04(f):
    t = f.t
    f.card("bun", (4.95, 3.1, 0), hl=(-1.0, 1.1 + 0.2 * math.sin(t * 9)), pl=cloth, plans=False, hr=(0.9, 1.5), look=-1)
    f.card("laugher", (5.05, 10.0, 0), hl=(-1.35 + 0.2 * math.sin(t * 8), 0.7), pl=cloth, hr=(1.2, 1.6), sr="fist")
    x = 0.9 - 0.5 * (t - 3.9)
    f.card("beard", (x, 13.0, 0), walk=t * 1.7, face=-1)
    f.card("pilot", (-2.6, 16.0, 0), flip=True)
    f.focus = 9.0
    f.dofk = 0.6


# ------------------------------------------------------------------ 08  the youngest on the job
@act("08")
def s08(f):
    t = f.t
    nod = lambda p: 2.5 * math.sin(t * 6 + p)
    f.card("beard", (-3.1, -7.2, 0), ht=nod(0), look=0.8, lid=0.42)
    f.card("bun", (-1.98, -7.15, 0), ht=-nod(1), look=0.9)
    ha = abs(math.sin(t * 9.0))
    f.card("laugher", (-0.96, -7.2, 0), ht=4 * math.sin(t * 13), lift=0.035 * ha, sq=0.03 * ha)
    h = max(0.0, math.sin((t - 12.25) * 11)) * ss(t, 12.2, 12.4) * (1 - ss(t, 12.9, 13.1))
    f.card("hero", (0.80, -7.2, 0), lift=0.05 * h, sq=-0.04 * h, mouth="grin", lid=0.16, lid2=0.12, browL=0.12, browR=0.14, ht=4 * math.sin(t * 7), hr=(1.36, 0.30), rr=-90 + 26 * math.sin(t * 17), sr="open", hl=None, front="r")
    f.focus = 3.4


# ------------------------------------------------------------------ 09  the boss walks in
@act("09")
def s09(f):
    t = f.t
    st = 14.12
    k = min(1.0, (t - 13.12) / (st - 13.12))
    x = lerp(-3.05, -1.35, 1 - (1 - k) ** 1.15)
    stop = ss(t, st, st + 0.06)
    jump = pulse(t, st + 0.10, 0.07)
    f.card("boss", (x, -2.3, 0), face=1, walk=None if stop > 0.5 else (t - 13.12) * 2.6, pr=mug(0.2 + 1.2 * stop, t, 1.0, 0.9 * ss(t, st + 0.02, st + 0.10)), sr="none", hr=(1.55, 1.02 - 0.15 * jump),
           hl=lerp((-1.35, 2.1 + 0.2 * math.sin(t * 16)), (-1.75, 1.55), stop), sl="fist" if stop < 0.5 else "open", eyes="drop" if stop < 0.5 else "wide", look=lerp(0.3, 1.0, stop), looky=-0.7 * stop, mouth="flat" if stop < 0.5 else "o",
           open=0.6, browA=lerp(0.8, 0.0, stop), browL=0.12 * stop, browR=0.12 * stop, hat=1 + 0.35 * jump, lift=0.10 * jump, lean=3 * (1 - stop) - 5 * jump, ht=-4 * stop)
    f.focus = 4.4


# ------------------------------------------------------------------ 10  teeth where a smooth ring should be
@act("10")
def s10(f):
    t = f.t
    a = pulse(t, 14.72, 0.16)
    if a > 0.02:
        P = X.HERO_ENG(X.rim(np.array(33.75), -1.95, 1.42))
        f.front.append(lambda D, z: X.screen(D, X.glint(f.cam, P, 0.55 * a, a, 20 + 60 * (t - 14.6)), 0.6))
    b = pulse(t, 15.48, 0.20)
    if b > 0.02:
        c, s = math.cos(math.radians(-9)), math.sin(math.radians(-9))
        Q = np.array([2.72 + 0.30 * c + 0.06 * s, -0.35 + 0.30 * s - 0.06 * c, 1.62 + 0.42])
        f.front.append(lambda D, z: X.screen(D, X.glint(f.cam, Q, 0.45 * b, b, 10 + 50 * (t - 15.2)), 0.6))
    f.focus = lerp(2.6, 3.7, ss(t, 14.8, 15.5))


# ------------------------------------------------------------------ 11  bright red
@act("11")
def s11(f):
    t = f.t
    k = ss(t, 16.05, 16.95)
    sh = 0.02 * k * math.sin(t * 95)
    f.card("boss", (-1.12, -2.2, 0.08), flush=k, steam=ss(t, 16.45, 16.8), vein=ss(t, 16.35, 16.6), eyes="drop", lid=lerp(0.15, 0.42, k), browA=1.0, browL=-0.05 * k, mouth="grit" if t > 16.3 else "scowl", mo=0.8 * k * abs(math.sin(t * 40)), hx=sh, hy=-0.05 * k + sh * 0.6,
           sq=-0.05 * k, pr=mug(0.4 + 2.0 * k, t, 1.0, k), sr="none", hr=(1.62 + sh, 1.35), hl=(-1.52, 1.75 + sh), hat=1 + 0.10 * ss(t, 16.7, 17.0) * abs(math.sin(t * 34)))
    f.evb = -0.10 * k
    f.focus = 1.9


# ------------------------------------------------------------------ 12  "Is that an engine or a bread knife?"
def mouth_open(t):
    import voice_env
    return voice_env.at(t)


@act("12")
def s12(f):
    t = f.t
    o = mouth_open(t)
    kn = ss(t, 18.35, 18.62)
    j = 0.05 * o * math.sin(t * 60)
    B = (-0.38, -1.95, 0)
    # he jabs a finger at the ring first, then slaps the bread knife up beside the teeth
    f.card("boss", B, flush=0.62, steam=0.7 * ss(t, 18.4, 18.8), vein=1.0, mouth="yell", open=o, browA=1.0, look=0.7, lid=0.18, hx=j, ht=lerp(-3, 5, kn) + 2 * o, lean=lerp(2, 5, kn) + 2 * o, hy=-0.06 * o,
           hl=(-1.42, 1.95 + 0.1 * j), hr=lerp((1.62, 0.30 + 0.25 * j), (1.10, -0.16 + 0.8 * j), back(t, 18.35, 18.62)), sr="point" if kn < 0.5 else "fist", rr=lerp(-32, -74 + 5 * math.sin(t * 26) * o, kn), pr=bar_prop("knife", _knife, 0, 0.18, 0) if kn > 0.3 else None, front="r", hat=1 + 0.05 * o)
    b = blink(t, 17.9, 18.95)
    f.card("hero", (1.06, -1.80, 0), look=-0.9, lid=0.52 + 0.45 * b, lid2=0.52 + 0.45 * b, mouth="flat", hl=(-0.72, 2.12), hr=(0.95, 2.1), ht=2 + 1.5 * ss(t, 18.6, 18.9), browL=-0.03, browR=0.05)
    f.focus = 3.9
    if o > 0.35:
        f.shake = 0.05 * o


# ------------------------------------------------------------------ 13  won't file down a single tooth
BIN = (1.98, -1.80, 0.62)


@act("13")
def s13(f):
    t = f.t
    give = ss(t, 19.35, 19.62)
    got = 19.66
    let = 20.92
    B = (0.02, -1.95, 0)
    away = ss(t, 19.95, 20.35)
    hx = 1.06
    Hb = f.local("boss", B, np.array([hx - 0.30, -1.95, 1.03]))
    f.card("boss", B, flush=0.45, browA=1.0, look=0.8, lid=0.30, mouth="grit" if t < 20.3 else "scowl", lean=6 * give * (1 - away), hl=(-1.42, 1.95), sr="fist" if t < got + 0.05 else ("point" if t < 20.3 else "fist"), hr=lerp(lerp((1.2, 1.9), Hb, back(t, 19.35, 19.62)), (1.55, 1.55), away), rr=0 if away < 0.5 else None,
           pr=bar_prop("file", _file, 0, 0.0, 0.0) if t < got else None, front="r", vein=0.8)
    k = ss(t, 20.15, 20.72)
    rch = f.local("hero", (hx, -1.80, 0), np.array([BIN[0] - 0.34, BIN[1], 1.16]))
    hr = lerp((0.98, 1.72), rch, back(t, 20.15, 20.72, 0.9))
    hold = got <= t < let
    f.card("hero", (hx, -1.80, 0), look=lerp(-0.8, 1.0, ss(t, 20.0, 20.2)) if t < 21.0 else -0.6, looky=0.5 * k, lid=0.46 + 0.5 * blink(t, 19.7, 20.05), lid2=0.42 + 0.5 * blink(t, 19.7, 20.05), mouth="flat" if t < 21.0 else "smirk", hr=hr if t > 19.5 else (0.98, 1.72), rr=lerp(-20, 62, k),
           pr=bar_prop("file", _file, 0) if hold else None, sr="fist" if t < let else "open", hl=(-0.72, 2.12), front="r", ht=lerp(-2, 5, k), sq=0.03 * pulse(t, got, 0.06), browR=0.10 * ss(t, 21.0, 21.2))
    if let <= t < 21.6:
        q = t - let
        C = np.array([BIN[0] - 0.30 + 0.9 * min(q, 0.35), BIN[1] - 0.02, 1.22 - 4.6 * q * q])
        if C[2] > 0.62:
            f.draw(lambda a: _file(a), 0.0, C, tilt=62 + 220 * q, zf=0.4, noshadow=True)
    f.focus = 3.8


# ------------------------------------------------------------------ 14  everyone else polishes
@act("14")
def s14(f):
    t = f.t
    c = lambda p, a=0.20: (a * math.cos(t * 13 + p), a * math.sin(t * 13 + p))
    a, b, d = c(0), c(2), c(4)
    f.card("bun", (4.95, 3.1, 0), hr=(1.42 + a[0], 0.10 + a[1]), pr=cloth, plans=False, hl=(-0.75, 2.05), look=1.0, ht=4 + 2 * math.sin(t * 13), lean=3)
    f.card("laugher", (4.98, 10.05, 0), hr=(1.85 + b[0], 0.0 + b[1]), pr=cloth, sr="fist", hl=(-1.0, 2.0), ht=3 + 3 * math.sin(t * 13 + 1), lean=4)
    f.card("beard", (4.95, 17.0, 0), hr=(1.42 + d[0], 0.3 + d[1]), pr=cloth, front="r")
    f.focus = lerp(6.5, 6.0, f.u)
    f.evb = 0.22


# ------------------------------------------------------------------ 15  admires himself
@act("15")
def s15(f):
    t = f.t
    k = ss(t, 24.2, 24.5)
    f.card("beard", (-4.42, 10.2, 0.24), look=-1.0, lid=0.30 + 0.6 * blink(t, 24.95), ht=lerp(-3, -8, k) + 2 * math.sin(t * 5), hx=-0.06 * k, hl=(-1.05, 1.32 + 0.14 * math.sin(t * 9)), sl="fist", hr=(1.0, 1.9 + 0.1 * math.sin(t * 11)), pr=cloth, front="lr", lean=-3)
    for a0, P in ((24.35, (-5.80, 11.28, 3.29)), (24.78, (-5.31, 11.39, 2.45)), (25.2, (-5.86, 10.39, 2.20))):
        a = pulse(t, a0, 0.17)
        if a > 0.02:
            f.front.append(lambda D, z, P=P, a=a, a0=a0: X.screen(D, X.glint(f.cam, P, 0.52 * a, a, 60 * (t - a0)), 0.6))
    f.focus = 3.0
    f.evb = 0.12


# ------------------------------------------------------------------ 19  nobody wants it
@act("19")
def s19(f):
    t = f.t
    x = lerp(1.75, -0.95, f.u)
    sh = math.sin(t * 13)
    f.card("pilot", (x, -3.5, 0), walk=(t - 32.35) * 2.0, face=-1, ht=3 * sh, hsx=0.90 + 0.10 * abs(math.cos(t * 6.5)), hx=0.09 * sh, case=True)
    k = ss(t, 33.1, 33.6)
    f.card("hero", (0.66, -1.75, 0), look=lerp(0.3, -1.0, ss(t, 32.6, 33.4)), lid=lerp(0.30, 0.52, k), lid2=lerp(0.26, 0.52, k), mouth="smile" if t < 33.2 else ("flat" if t < 33.8 else "frown"), hl=(-0.72, 2.12), hr=lerp((1.35, 0.55), (0.95, 2.2), k), sr="open" if k < 0.5 else "fist",
           browL=-0.06 * k, browR=lerp(0.1, -0.08, k), sq=0.035 * k, hy=0.05 * k)
    f.focus = 4.6


# ------------------------------------------------------------------ 16/17  the test stand
import vol

CELL_ENG = (0.0, 5.0, 3.0)
CELL_DIAL = ((1.62, -0.9, 2.05), 6.0, 0.86)


def swing(t, t0, rise, top, over=0.06, w=26.0, damp=5.0):
    """Needle: climbs, overshoots, trembles."""
    k = out(t, t0, t0 + rise, 2)
    q = max(0.0, t - t0 - rise)
    return top * k + over * math.exp(-damp * q) * math.sin(w * q) * (q > 0) + 0.006 * math.sin(t * 73) * k


def cell_blast(f, k, rmp, glow, length, dens, billow, jag, heat=5.0, light=((1.0, 0.36, 0.12), 9.0)):
    kw = dict(pos=CELL_ENG, rot=0.0, t=f.t, rmp=rmp, length=length, radius=1.18, spread=0.05, billow=billow, speed=13.0, dens=dens * k, heat=heat, glow=glow, ground=0.0, soft=0.7, jag=jag, light=0.5, n=26)
    if k > 0:
        fl = 1 + 0.10 * math.sin(f.t * 47) + 0.07 * math.sin(f.t * 83 + 1)
        f.fires.append(([(0, 5.0 - 1.9 - 0.9 * q, 3.0) for q in range(4)], light[0], light[1] * k * fl, 1.5))

    def go(L, z):
        if k > 0:
            L = vol.floor_glow(L, f.cam, f.P, 0.26, 16 * f.k, tint=light[0], **kw)
        c, a = vol.blast(f.cam, z, **kw)
        f.hot = a
        return vol.put(L, c, a)
    return go


@act("16")
def s16(f):
    t = f.t
    k = ss(t, 25.85, 26.35)
    v = 0.03 + swing(t, 26.25, 0.95, 0.84, 0.07)
    f.lin.append(cell_blast(f, k, vol.FURY, 0.6, 6.2, 0.50, 0.45, 0.55, 8.0))
    f.back.append(lambda D, z: X.needle(f.cam, D, *CELL_DIAL, v))
    f.post.append(lambda D, z: X.shimmer(D, f.hot * 0.9, t, 5))
    j = ss(t, 27.10, 27.28)
    h = abs(math.sin((t - 27.1) * 12)) * j
    f.card("beard", (-0.35, -0.75, 0), look=lerp(0.6, 1.0, k), ht=lerp(2, -4, j) + 2 * math.sin(t * 9), hl=lerp((-0.75, 2.4), (-1.28, -0.35 + 0.18 * math.sin(t * 22)), j), hr=lerp((0.95, 2.0), (1.30, -0.35 + 0.18 * math.sin(t * 22 + 1)), j), sl="fist", sr="fist", lift=0.07 * h, sq=-0.03 * h, front="lr", mouth="o" if j > 0.4 else "smirk", open=0.9)
    f.card("laugher", (0.52, -1.15, 0), ht=3 * math.sin(t * 11), hr=lerp((1.35, 1.25), (1.45, -0.05), j), hl=lerp((-1.0, 1.9), (-1.35, 0.15), j), sr="thumb" if False else "fist", lift=0.06 * abs(math.sin((t - 27.05) * 12)) * j, look=1)
    f.shake = 0.10 * k
    f.focus = 6.2
    f.evb = 0.10


@act("17")
def s17(f):
    t = f.t
    k = ss(t, 27.90, 28.20)
    v = 0.03 + swing(t, 28.02, 0.80, 0.615, 0.035, 22, 4)
    v -= 0.05 * ss(t, 28.95, 29.25)
    f.lin.append(cell_blast(f, k, vol.GENTLE, 0.6, 4.8, 0.085, 0.25, 0.25, light=((0.22, 0.90, 0.85), 2.4)))
    f.back.append(lambda D, z: X.needle(f.cam, D, *CELL_DIAL, v))
    f.post.append(lambda D, z: X.shimmer(D, f.hot * 0.7, t, 4))
    d = ss(t, 28.85, 29.15)
    tap = max(0.0, math.sin((t - 29.2) * 20)) * ss(t, 29.2, 29.25)
    f.card("hero", (0.42, -1.25, 0), look=lerp(0.9, 1.0, d), looky=-0.8, lid=lerp(0.10, 0.34, d), lid2=lerp(0.06, 0.34, d), eyes="drop", mouth="smile" if t < 28.85 else "worry", hl=lerp((-0.95, 0.9), (-0.72, 2.12), d), sl="fist", hr=lerp((1.15, 0.75), (1.42 - 0.12 * tap, 0.62), d),
           sr="fist" if d < 0.5 else "point", rr=None if d < 0.5 else -38, front="lr" if d < 0.5 else "r", sweat=min(1.0, max(0.0, (t - 28.95) / 0.75)), browL=0.10, browR=0.14, sq=0.03 * d, ht=lerp(-3, 4, d))
    f.focus = 4.6
    f.shake = 0.05 * k
    f.evb = 0.10


# ------------------------------------------------------------------ 05  the giant new jet
@act("05")
def s05(f):
    import film
    t = f.t
    f.layers = [lambda L, z: film.merge(L, z, *film.keys("05", "E", alpha=True, off=defs.crane_off).frame(t, f.cam, off=defs.crane_off(t)))]
    w = math.sin(t * 10)
    f.card("beard", (-14.3, 16.25, 0), look=0.8, hl=(-1.15, 0.0 + 0.35 * w), hr=(1.20, 0.0 - 0.35 * w), sl="open", sr="open", rl=-110 + 20 * w, rr=-70 - 20 * w, front="lr", ht=-5, mouth="o", open=0.4)
    f.card("bun", (-12.8, 16.85, 0), look=0.6, ht=-6 + 2 * math.sin(t * 6), hr=(1.15, 0.45), sr="point", rr=-64, plans=True)
    f.focus = 11.0


# ------------------------------------------------------------------ 06  all over the world
def _map(lon, lat):
    w, h = 4.4, 4.4 * 1700 / 3200
    return np.array([(lon / 360.0) * w, -0.125, 2.72 - (lat / 165.0 + 0.5 - 0.5) * h * -1.0])


ROUTES = [((-74, 41), (0, 51)), ((0, 51), (77, 28)), ((77, 28), (139, 36)), ((0, 51), (18, -34)), ((-74, 41), (-46, -23)), ((77, 28), (151, -34)), ((-118, 34), (-74, 41)), ((103, 1), (77, 28)), ((37, 55), (103, 1)), ((-46, -23), (18, -34))]


@act("06")
def s06(f):
    t = f.t

    def go(D, z):
        import skia
        l = X.Lay(f.cam)
        for i, (a, b) in enumerate(ROUTES):
            t0 = 9.00 + 0.045 * i
            k = out(t, t0, t0 + 0.42, 2)
            if k <= 0:
                continue
            A, B = _map(*a), _map(*b)
            n = 40
            s = np.linspace(0, 1, n)[:, None]
            d = np.linalg.norm(B - A)
            P = A + (B - A) * s + np.array([0, -0.10 * d, 0.22 * d]) * (4 * s * (1 - s))
            x, y, q = f.cam.project(P)
            m = max(2, int(round(k * n)))
            pts = np.stack([x, y], -1)[:m]
            px = f.cam.px_per_m(A)
            wv = np.linspace(0.55, 1.0, m) ** 1.0
            X.ribbon(l.c, pts, 0.050 * px * wv, X.rgb("#ff8a1e"), 0.28 * wv)
            X.ribbon(l.c, pts, 0.017 * px * wv, X.rgb("#ffe3a0"), 1.0 * wv)
            for C, kk in ((A, ss(t, t0 - 0.05, t0 + 0.06)), (B, ss(t, t0 + 0.34, t0 + 0.46))):
                cx, cy, cd = f.cam.project(C); r = 0.030 * px * kk
                l.c.drawCircle(float(cx), float(cy), r * 2.6, X.paint(X.rgb("#ff7a1a"), 0.35, blur=max(0.5, r)))
                l.c.drawCircle(float(cx), float(cy), r, X.paint(X.rgb("#fff4d0"), 1.0))
            # a little white plane at the tip
            if m > 3:
                dx, dy = pts[-1] - pts[-3]
                l.c.save(); l.c.translate(*map(float, pts[-1])); l.c.rotate(math.degrees(math.atan2(dy, dx))); u = 0.075 * px
                p = skia.Path()
                for j, (a_, b_) in enumerate(((1, 0), (0.62, -0.13), (0.25, -0.14), (-0.25, -0.86), (-0.46, -0.86), (-0.18, -0.13), (-0.70, -0.12), (-0.92, -0.42), (-1.06, -0.42), (-0.95, 0), (-1.06, 0.42), (-0.92, 0.42), (-0.70, 0.12), (-0.18, 0.13), (-0.46, 0.86), (-0.25, 0.86), (0.25, 0.14), (0.62, 0.13))):
                    (p.moveTo if j == 0 else p.lineTo)(a_ * u, b_ * u)
                p.close()
                l.c.drawPath(p, X.paint((0.10, 0.07, 0.12), 1.0, 0.028 * px)); l.c.drawPath(p, X.paint((1, 1, 1), 1.0)); l.c.restore()
        c, a = l.arr()
        g = X.screen(np.zeros_like(D), c, 0.55, 14, (1, 0.6, 0.25)) - c
        return X.screen(X.alpha_over(D, c, a), np.clip(g, 0, 1))
    f.back.append(go)
    f.focus = 4.6
    f.evb = 0.05


# ------------------------------------------------------------------ 07  over the clouds
@act("07")
def s07(f):
    t = f.t
    f.joff = (0.5 * math.sin(t * 2.1), 1.2 * (t - 10.5), 0.35 * math.sin(t * 2.9))
    f.focus = 80


# ------------------------------------------------------------------ 18  "the bread knife"
@act("18")
def s18(f):
    t = f.t
    b = lambda p, q=13.0: abs(math.sin(t * q / 2 + p))
    f.card("laugher", (-0.80, -1.70, -0.10), zf=0.9, ht=-6 + 5 * math.sin(t * 13), lift=0.035 * b(0), sq=0.03 * b(0.7), hr=(1.55, -0.18 + 0.12 * math.sin(t * 13)), sr="point", rr=-52, hl=(-0.55, 1.95), look=1)
    f.card("bun", (0.86, -1.45, -0.12), zf=0.9, ht=4 * math.sin(t * 11), hl=(-1.12, 0.22 + 0.08 * math.sin(t * 11)), sl="point", rl=-128, plans=False, hr=(0.85, 1.75), look=-0.8, sq=0.02 * b(1.2, 11), lift=0.02 * b(1.2, 11))
    k = ss(t, 30.6, 31.0)
    f.card("beard", (lerp(2.1, 0.12, out(t, 30.45, 31.05)), -2.15, -0.10), zf=0.9, walk=None if t > 31.0 else t * 2.4, face=-1, ht=5 * math.sin(t * 12 + 1), hl=(-0.55, 2.35), hr=(1.10, 0.55 + 0.08 * math.sin(t * 12)), sr="point", rr=-100, front="r", mouth="o", open=0.5 + 0.5 * b(0.4, 24), sq=0.03 * b(0, 12))
    f.focus = 4.9


# ------------------------------------------------------------------ runway helpers
METER = ((14.35, -3.4, 1.62), 3.0, 0.46)
HERO_R = (13.02, -3.25, 0.0)
import film as _film


def fire(f, amt, pos, rot, length, col, I, r=2.2):
    """The blast as a light: flickering points along its axis that colour the ground, the machines and the characters."""
    if amt <= 0:
        return
    fn = X.frame_of(pos, rot)
    fl = 1 + 0.10 * math.sin(f.t * 47) + 0.07 * math.sin(f.t * 83 + 1)
    f.fires.append(([fn(np.array([0.0, -1.5 - length * q, 0.0])) for q in (0.04, 0.13, 0.26, 0.42)], col, I * amt * fl, r))


def gentle(f, amt, length=11.0, dens=0.16, glow=1.0):
    fire(f, min(1.0, amt), (9.9, 4.2, 2.55), 0.0, length, (0.20, 0.85, 0.80), 2.2)

    def go(L, z):
        c, a = vol.blast(f.cam, z, (9.9, 4.2, 2.55), 0.0, f.t, vol.GENTLE, length=length, radius=1.25, spread=0.05, billow=0.30, speed=9.0, dens=dens * amt, heat=9.0, glow=glow, ground=0.0, soft=0.9, jag=0.2, light=0.9, n=26)
        f.hot = a
        return vol.put(L, c, a)
    return go


def angry(f, amt=1.0, pos=(55.9, 58.2, 2.55), rot=0.0, length=30.0, dens=0.85, front=1e3, wall=0.0, splash=0.0, billow=1.0, glow=0.7, radius=1.34, n=40, jag=0.75, soft=0.5, heat=6.5, light=5.2):
    fire(f, amt, pos, rot, length, (1.0, 0.34, 0.10), light)

    def go(L, z):
        c, a = vol.blast(f.cam, z, pos, rot, f.t, vol.FURY, length=length, radius=radius, spread=0.085, billow=billow, speed=17.0, dens=dens * amt, heat=heat, front=front, wall=wall, splash=splash, glow=glow, ground=0.02, soft=soft, jag=jag, light=0.8, n=n)
        f.hot = a
        f.gas.append((a, float(f.cam.project(np.array(pos, float) + X.frame_of((0, 0, 0), rot)(np.array([0, -4.0, 0])))[2])))
        return vol.put(L, c, a)
    return go


def hiss_on(f, amt, length, w=0.024, seed=1):
    def go(D, z):
        c, a = X.hiss(f.cam, z, X.JET_A, f.t, amt, length, seed=seed, w=w)
        return X.alpha_over(D, c, a)
    return go


def hot_mask(f):
    return getattr(f, "hot", None)


def shim(f, amt=5, k=1.0, **q):
    f.post.append(lambda D, z: X.shimmer(D, np.clip(f.hot * k, 0, 1), f.t, amt, **q) if getattr(f, "hot", None) is not None else D)


def walkie(a, rot, side):
    """Handheld radio, upright in the fist."""
    with a.at(0, 0, 0):
        a.ink(smooth([(0.13, -0.42), (0.13, -1.02)], closed=False), 0.090, INK, bias=0)
        a.ink(smooth([(0.13, -0.42), (0.13, -1.00)], closed=False), 0.040, "#59606e", bias=0)
        a.shape(rrect(-0.23, -0.46, 0.46, 0.86, 0.07), "#e0a42e", 0.052, shade="#7a4a08", sa=0.6, sdx=0.07, sdy=0.05, sblur=0.05, lite="#ffe7ae", la=0.7)
        a.shape(rrect(-0.16, -0.38, 0.32, 0.19, 0.03), "#12343c", 0.030)
        a.fill(rrect(-0.13, -0.35, 0.18, 0.05, 0.01), "#7ff5e0")
        for i in range(3):
            a.line([(-0.13, -0.10 + 0.07 * i), (0.13, -0.10 + 0.07 * i)], 0.028, "#7a4a08")


def talkback(a, rot, side):
    """Desk radio microphone with a curly lead."""
    q = [(0.10 + 0.055 * math.sin(i * 1.9), 0.30 + i * 0.105) for i in range(16)]
    a.line(q, 0.070, INK, taper=None)
    a.shape(rrect(-0.25, -0.74, 0.50, 1.02, 0.15), "#2f3542", 0.052, shade="#0c0e16", sa=0.6, sdx=0.07, sdy=0.05, sblur=0.05, lite="#8792a8", la=0.7)
    for i in range(4):
        a.line([(-0.14, -0.60 + 0.085 * i), (0.14, -0.60 + 0.085 * i)], 0.034, "#0c0e16")
    a.fill(oval(0.13, -0.245, 0.045), "#ff4a36")


# ------------------------------------------------------------------ 20/21  takeoff day
@act("20")
def s20(f):
    f.li["shk"] = 0.75
    t = f.t
    h = abs(math.sin((t - 34.35) * 8.5))
    # him, bouncing on his toes in front of his big day; the pilot trudging out, the others tagging along to laugh
    f.card("hero", (-6.55, -21.9, 0), hl=(-0.72, 2.12), hr=(0.95, 2.1), look=0.6, looky=-0.5, mouth="grin", lift=0.045 * h, sq=-0.03 * h, ht=-4 + 2 * math.sin(t * 6), browL=0.10, browR=0.12, lid=0.16, lid2=0.12)
    f.card("pilot", (lerp(-9.6, -8.15, f.u), -20.6, 0), walk=(t - 34.35) * 1.9, face=1, case=True, ht=-2, sweat=0.4)
    f.focus = 10.0
    f.dofk = 0.7


@act("21")
def s21(f):
    t = f.t
    k = ss(t, 35.6, 36.4)
    f.lin.append(gentle(f, k, 9.0, 0.072, 0.75))
    f.lin.append(lambda L, z: X.screen(L, X.flash(f.cam, X.JET_A(np.array([0, -1.3, 0])), 0.9, (1.0, 0.55, 0.22), 0.55 * k)) if False else L + X.flash(f.cam, X.JET_A(np.array([0, -1.3, 0])), 0.75, (1.0, 0.45, 0.16), 0.9 * k) * (z > 9)[..., None])
    j = ss(t, 36.30, 36.65)
    f.front.append(hiss_on(f, 0.75 * j, 0.55, 0.030))
    shim(f, 6, 2.2)
    f.shake = 0.06 * k
    f.focus = 11.0


# ------------------------------------------------------------------ 22  hissing
@act("22")
def s22(f):
    t = f.t
    k = ss(t, 37.95, 38.10)
    f.lin.append(gentle(f, 0.8, 9.0, 0.10))
    f.front.append(hiss_on(f, 0.65 + 0.35 * k, lerp(0.55, 0.95, k), 0.030))
    shim(f, 5, 2.0)
    f.card("hero", HERO_R, mouth="grin" if t < 37.95 else "grit", lid=lerp(0.16, 0.02, k), lid2=lerp(0.12, 0.02, k), look=lerp(0.1, -1.0, ss(t, 38.12, 38.25)), browL=0.14 * k, browR=0.18 * k, hl=lerp((-0.95, 0.80), (-0.98, 0.95), k), hr=lerp((1.05, 0.80), (1.02, 0.95), k), sl="thumb" if False else "fist", front="lr",
           ht=lerp(4 * math.sin(t * 9), -3, k), lift=0.03 * abs(math.sin(t * 9)) * (1 - k), sq=0.03 * pulse(t, 38.05, 0.07), sweat=max(0.0, (t - 38.35) * 1.4))
    f.focus = 6.2


def hand_on_lever(a, blue="#23386e"):
    """The pilot's glove resting on the throttle, arm coming in from below."""
    limb_ = smooth([(0.02, 0.10), (0.45, 1.25), (0.95, 3.4), (1.9, 9.5)], closed=False)
    a.ink(limb_, 0.86, INK, bias=0); a.ink(limb_, 0.74, blue, bias=0)
    a.ink(smooth([(-0.16, 0.45), (0.22, 1.35), (0.68, 3.4), (1.6, 9.5)], closed=False), 0.07, "#6f8fd6", 0.7, bias=0)
    for i in range(3):
        c, s = math.cos(math.radians(-18)), math.sin(math.radians(-18))
        y = 0.62 + i * 0.17
        a.line([(-0.24 + y * 0.30, y + 0.12), (0.52 + y * 0.30, y - 0.13)], 0.085, "#f2bd3f", taper=None)
    a.shape(capsule(-0.12, 0.36, 0.42, 0.18, 0.27, 0.27), "#ffffff", 0.05, shade="#a99fc0", sa=0.5, sdx=0.05, sdy=0.05, sblur=0.04)
    pm = smooth([(-0.46, -0.24), (-0.10, -0.40), (0.34, -0.36), (0.50, -0.05), (0.40, 0.28), (0.05, 0.38), (-0.36, 0.30), (-0.52, 0.03)])
    a.shape(pm, "#ffffff", 0.056, shade="#a99fc0", sa=0.5, sdx=0.08, sdy=0.07, sblur=0.06)
    for i in range(4):
        x = -0.36 + i * 0.235
        a.shape(capsule(x, -0.34, x + 0.02, 0.02, 0.125, 0.115), "#ffffff", 0.048, shade="#a99fc0", sa=0.4, sdx=0.04, sdy=0.04, sblur=0.03)


def lever(f):
    """Throttle layer sliding up its slot with the glove on it."""
    t = f.t
    off = defs.LAYOFF[f.s.id + "L"]
    dz = off(t)[2]
    f.layers = [lambda L, z: _film.merge(L, z, *_film.keys(f.s.id, "L", alpha=True, off=off).frame(t, f.cam, off=off(t)))]
    f.draw(hand_on_lever, 0.0, (0.012, -0.258, 0.245 + dz - 0.012), size=0.100, zf=1.7, noshadow=True)
    f.focus = 1.35


@act("23a")
def s23a(f):
    lever(f)


@act("24a")
def s24a(f):
    lever(f)


@act("30a")
def s30a(f):
    lever(f)
    f.shake = 0.20 * ss(f.t, 52.35, 52.42) * (1 - ss(f.t, 52.42, 52.62)) + 0.05


@act("23b")
def s23b(f):
    t = f.t
    f.lin.append(gentle(f, 0.8, 9.0, 0.10))
    f.front.append(hiss_on(f, 0.8, 0.60, 0.026))
    v = 0.05 + 0.07 * max(0.0, math.sin((t - 39.55) * 11)) + 0.05 * ss(t, 39.6, 39.8)
    f.back.append(lambda D, z: X.needle(f.cam, D, *METER, v))
    f.card("hero", HERO_R, look=1.0, looky=-0.1, lid=0.10, lid2=0.06, mouth="worry", hr=(1.05, 1.0), hl=(-1.08, 0.12), sl="open", rl=-62, front="lr", ht=5, browL=0.10, browR=0.12)
    f.focus = 5.9


@act("24b")
def s24b(f):
    t = f.t
    k = ss(t, 41.0, 41.5)
    f.lin.append(gentle(f, 1.0, 11.0, 0.13))
    f.front.append(hiss_on(f, 1.0, 1.55, 0.036))
    f.front.append(hiss_on(f, 0.8, 1.1, 0.026, seed=9))
    shim(f, 5, 1.8)
    v = lerp(0.12, 0.27, k) + 0.012 * math.sin(t * 41)
    f.back.append(lambda D, z: X.needle(f.cam, D, *METER, v))
    d = ss(t, 41.7, 41.9)
    f.card("hero", HERO_R, look=lerp(-1.0, 0.6, d), looky=0.0, lid=lerp(0.05, 0.5, d), lid2=lerp(0.02, 0.5, d), mouth="worry" if t < 41.8 else "flat", hl=(-1.05, 0.10), sl="open", rl=-64, hr=(1.05, 0.10), sr="open", rr=-116, front="lr", ht=3 * math.sin(t * 24) * (1 - d), browL=0.12 * (1 - d), browR=0.12 * (1 - d),
           sweat=min(1.0, (t - 41.0) * 0.8), sq=0.04 * d)
    f.shake = 0.05
    f.focus = 5.9


# ------------------------------------------------------------------ 25/26  the boss loves it
@act("25")
def s25(f):
    t = f.t
    dn = ss(t, 42.78, 42.95)
    h = abs(math.sin((t - 42.9) * 10)) * ss(t, 42.9, 43.05)
    k = 1 - dn
    f.card("boss", (0.05, 0.1, 0.0), muffs=1.0, hat=1.0, mouth="grin", browA=lerp(0.7, 0.0, dn), browL=0.10 * dn, browR=0.10 * dn, lid=0.18, look=0.4 * math.sin(t * 5), hl=lerp((-0.62, 1.62), (-0.50, 0.42), k), hr=lerp((0.45, 1.66), (0.30, 0.42), k), pr=bar_prop("binU", _binoc_up if False else _binoc_up, 0, 0, 0) if False else None,
           front="lr", lift=0.05 * h, sq=-0.04 * h, ht=3 * math.sin(t * 10) * dn, f_bin=k)
    B = f.at("boss", (0.05, 0.1, 0.0), (-0.09, lerp(1.75, 0.08, k)), lift=0.05 * h)
    f.draw(lambda a: _binoc_up(a), 0.0, B - f.cam.f * 0.02, size=HR * 1.02, zf=0.3, noshadow=True)
    f.focus = 2.7


@act("26a")
def s26a(f):
    t = f.t
    o = mouth_open(t)
    b = abs(math.sin(t * 9))
    f.card("boss", (0.12, 0.1, 0.17), muffs=1.0, mouth="yell" if o > 0.12 else "grin", open=0.75 * o, browA=0.0, browL=0.10 + 0.05 * o, browR=0.10 + 0.05 * o, lid=0.34, look=0.5, ht=-3 + 4 * o * math.sin(t * 7), lean=2 * math.sin(t * 5), hl=(-0.78, 1.28 + 0.03 * b), sl="fist", rl=-60, pl=talkback, front="l",
           hr=(1.45, 1.75), sq=0.02 * b, flush=0.10)
    f.focus = 2.3


@act("26b")
def s26b(f):
    t = f.t
    f.lin.append(gentle(f, 1.0, 9.0, 0.12))
    f.front.insert(0, hiss_on(f, 0.8, 0.9, 0.026))
    o = mouth_open(t)
    j = 0.03 * o * math.sin(t * 70)
    b = blink(t, 45.55)
    f.card("hero", HERO_R, hl=(-1.18 + j, 0.42 + j), rl=-84, pl=walkie, front="l", look=lerp(0.0, -1.0, ss(t, 45.15, 45.3)) if t < 45.85 else lerp(-1.0, 0.15, ss(t, 45.85, 45.98)), lid=0.50 + 0.45 * b, lid2=0.50 + 0.45 * b, mouth="flat", browL=-0.05, browR=0.10 * ss(t, 45.9, 46.0), hr=(0.98, 2.12),
           sweat=min(1.0, max(0.0, (t - 45.25) * 0.95)), ht=-2)
    if o > 0.2:
        def go(D, z):
            import skia
            l = X.Lay(f.cam); P = f.at("hero", HERO_R, (-1.45, -0.35)); x, y, d = f.cam.project(P); s = HR * f.cam.fpx / float(d)
            for i in range(3):
                r = s * (0.32 + 0.20 * i + 0.10 * ((t * 7) % 1))
                p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(float(x) - r, float(y) - r, float(x) + r, float(y) + r), 180 - 32 + 30, 64)
                l.c.drawPath(p, X.paint((0.09, 0.06, 0.12), 0.9 * o, s * 0.085)); l.c.drawPath(p, X.paint((1, 1, 1), 0.95 * o, s * 0.045))
            return X.alpha_over(D, *l.arr())
        f.front.append(go)
    f.focus = 3.4


# ------------------------------------------------------------------ 27  behind the smooth engines
DUST_SRC = (55.9, 49.5, 0.0)


def rwdust(f, t0, n=46, alpha=0.30, speed=11.0, src=DUST_SRC, dirn=(0, -1, 0), **k):
    its = X.ground_dust(f.t, t0, src, dirn, n=n, speed=speed, alpha=alpha, **k)
    f.front.append(lambda D, z: X.dust(D, f.cam, z, its))


@act("27")
def s27(f):
    t = f.t
    k = ss(t, 46.10, 46.6)
    f.lin.append(angry(f, k, length=lerp(5, 24, ss(t, 46.2, 48.2)), dens=0.95, billow=0.95, n=36, glow=0.75, heat=5.5))
    shim(f, 7, 0.8)
    rwdust(f, 46.0, 40, 0.22, src=(55.9, 53.0, 0), size=(0.4, 1.8))
    f.shake = 0.12 + 0.06 * k
    f.focus = lerp(6.0, 14.0, ss(t, 46.5, 48.0))


# ------------------------------------------------------------------ 28/29  a wave hitting a wall
WALL = 7.6          # metres behind the ring where the still air begins
HIT = 49.16
FACE = (55.9, 58.2 - 1.5 - WALL, 2.55)
_spray = X.Spray([(HIT, 70, 0.75), (49.75, 40, 0.8), (50.25, 40, 0.8), (50.86, 170, 1.25), (51.30, 90, 1.1), (51.74, 170, 1.35)], FACE)


def wave_on(f, light=5.2, **k):
    fire(f, 1.0, (55.9, 58.2, 2.55), 0.0, min(WALL * 1.6, k.get("front", 1e3) * 1.6), (1.0, 0.34, 0.10), light)

    def go(L, z):
        c, a = vol.wave(f.cam, z, (55.9, 58.2, 2.55), f.t, wall=WALL, **k)
        f.hot = a * np.clip((c[..., 0] - c[..., 2]) * 1.2, 0, 1)
        f.gas.append((f.hot * 1.6, float(f.cam.project(np.array(FACE))[2])))
        return vol.put(L, c, a)
    return go


def bricks(f, amt, q, R=6.5):
    """The still air shows itself as a wall of glass bricks, brightest where it is being hit."""
    import skia

    def go(D, z):
        cam = f.cam
        l = X.Lay(cam)
        bw, bh, y = 1.30, 0.62, FACE[1] - 0.02
        px = cam.px_per_m((FACE[0], y, 2.5))
        hot = getattr(f, "hot", None)

        def seg(a, b):
            n = 7
            s = np.linspace(0, 1, n)[:, None]
            P = np.array([a[0], y, a[1]]) * (1 - s) + np.array([b[0], y, b[1]]) * s
            r = np.hypot(P[:, 0] - FACE[0], P[:, 2] - FACE[2])
            if q > 0:                       # the whole wall jolts back where it is hit
                P[:, 1] -= 0.55 * np.exp(-(r / 3.2) ** 2) * math.exp(-q * 3.5) * math.cos(q * 26) + 0.10 * np.sin(r * 2.2 - q * 22) * math.exp(-q * 1.6)
            u, v, d, vs = X.vis(cam, z, P, 0.3)
            g = 0.0
            if q > 0:
                g = sum((0.9 - 0.25 * m) * np.exp(-((r - 7.5 * q + 1.5 * m) / 0.7) ** 2) for m in range(3)) * math.exp(-q * 0.7)
            al = amt * np.clip(1.10 - r / R, 0, 1) ** 0.9 * (0.60 + 0.9 * g) * vs
            if hot is not None and cam.loc[1] > y:
                xi, yi = np.clip(u.astype(int), 0, cam.W - 1), np.clip(v.astype(int), 0, cam.H - 1)
                al = al * (1 - np.clip(hot[yi, xi] * 1.3, 0, 1))
            w = 0.066 * cam.fpx / np.maximum(d, 0.5)
            pts = np.stack([u, v], -1)
            X.ribbon(l.c, pts, w * 2.0, X.rgb("#2f9fe8"), al * 0.45, blend=skia.BlendMode.kSrcOver)
            X.ribbon(l.c, pts, w * 0.8, X.rgb("#e9faff"), al, blend=skia.BlendMode.kSrcOver)
        rows = int((FACE[2] + R) / bh) + 1
        for j in range(rows + 1):
            zz = j * bh + 0.02
            for i in range(-6, 6):
                x0 = FACE[0] + (i + (0.5 if j % 2 else 0.0)) * bw
                seg((x0, zz), (x0 + bw, zz))
                if j < rows:
                    seg((x0, zz), (x0, zz + bh))
        return X.lay_glow(D, *l.arr(), glow=0.6, gs=10, tint=(0.35, 0.75, 1.0))
    return go


def spray_on(f):
    def go(D, z):
        c, a = _spray.draw(f.cam, z, f.t)
        return X.lay_glow(D, c, a, 0.5, 10, (1.0, 0.55, 0.25))
    return go


@act("28")
def s28(f):
    t = f.t
    q = t - HIT
    front = lerp(1.6, WALL + 0.8, ss(t, 48.38, HIT)) if t < HIT else 1e3
    sp = 0.0 if q < 0 else 2.5 * out(t, HIT, HIT + 0.45, 2) + 0.45 * math.sin(q * 8.5) * math.exp(-q * 0.9) + 0.35 * q
    f.lin.append(wave_on(f, front=front, splash=max(0.0, sp), since=q, air=ss(t, 48.25, 48.7), dens=1.35))
    f.back.append(bricks(f, ss(t, 48.45, 48.9), q))
    f.front.append(spray_on(f))
    rwdust(f, 48.2, 34, 0.20, src=(55.9, 55.0, 0), size=(0.4, 1.5))
    shim(f, 6, 0.8)
    f.shake = 0.10 + 0.60 * pulse(t, HIT + 0.05, 0.13)
    f.focus = 14.0


@act("29")
def s29(f):
    t = f.t
    a, b = 50.86, 51.74                 # "wave", "wall"
    sp = 2.7 + 2.3 * out(t, a, a + 0.35, 2) * (1 - 0.45 * ss(t, a + 0.4, b)) + 2.6 * out(t, b, b + 0.30, 2)
    q = t - (b if t > b else a if t > a else HIT + 0.9)
    f.lin.append(wave_on(f, splash=sp, since=q, air=0.05, dens=2.4, glow=0.34, billow=1.1, ht=12.0, hw=8.5, curl=1.4))
    f.back.append(bricks(f, 1.0, q, 8.0))
    f.front.append(spray_on(f))
    its = X.ground_dust(t, 49.0, (55.9, FACE[1] + 0.6, 0), (1, 0.25, 0), n=26, speed=4.5, alpha=0.24, width=2.5, size=(0.6, 2.2), seed=5) + X.ground_dust(t, 49.0, (55.9, FACE[1] + 0.6, 0), (-1, 0.25, 0), n=20, speed=9, alpha=0.24, width=2.5, size=(0.6, 2.2), seed=6)
    f.front.append(lambda D, z: X.dust(D, f.cam, z, its))
    shim(f, 6, 0.7)
    f.shake = 0.15 + 0.55 * pulse(t, a + 0.06, 0.13) + 0.65 * pulse(t, b + 0.06, 0.13)
    f.focus = 12.8


# ------------------------------------------------------------------ 30b  goggles down
@act("30b")
def s30b(f):
    t = f.t
    f.pan = 31.0                        # keeps the microphone just out of the picture
    k = back(t, 52.66, 52.80, 2.4)
    f.lin.append(gentle(f, 1.4, 11.0, 0.12))
    f.card("hero", HERO_R, gog=min(1.12, max(0.0, k)), hr=lerp((0.62, -0.62), (0.70, 0.02), min(1, k)) if t < 52.92 else lerp((0.70, 0.02), (1.0, 1.95), ss(t, 52.92, 53.06)), hl=lerp((-0.62, -0.62), (-0.70, 0.02), min(1, k)) if t < 52.92 else lerp((-0.70, 0.02), (-0.8, 2.0), ss(t, 52.92, 53.06)),
           rub=lerp(1.32, 1.0, min(1.0, max(0.0, k))), front="lr", mouth="smirk", hy=0.05 * pulse(t, 52.78, 0.05), ht=lerp(-4, 3, ss(t, 52.66, 52.85)), look=0.0)
    a = pulse(t, 52.90, 0.10)
    if a > 0.03:
        P = f.at("hero", HERO_R, (0.55, -0.10)) - f.cam.f * 0.05
        f.front.append(lambda D, z: X.screen(D, X.glint(f.cam, P, 0.42 * a, a, 40 * (t - 52.7)), 0.6))
    f.focus = 2.9
    f.shake = 0.06


# ------------------------------------------------------------------ 31/32/33  tiny, gentle swirls
def swirl_on(f, t0, **k):
    def go(D, z):
        c, a = X.swirls(f.cam, z, X.JET_A, f.t, t0, **k)
        return X.lay_glow(D, c, a, 0.7, 12)
    return go


@act("31")
def s31(f):
    t = f.t
    f.lin.append(gentle(f, 1.0, 9.0, 0.05))
    f.front.append(swirl_on(f, 53.02, curls=90, length=4.6, speed=2.6, size=0.85, thick=0.85, life=1.7))
    f.focus = 3.4
    f.dofk = 1.2


@act("32")
def s32(f):
    f.lin.append(gentle(f, 1.0, 14.0, 0.06))
    f.front.append(swirl_on(f, 51.0, curls=150, length=10.0, speed=3.0, size=1.45, thick=1.25, life=3.2, spread=0.14))
    f.focus = 9.5


@act("33")
def s33(f):
    t = f.t
    f.lin.append(gentle(f, 1.0, 14.0, 0.06))
    f.front.append(swirl_on(f, 50.0, curls=150, length=10.0, speed=2.8, size=1.25, thick=1.15, life=3.2, spread=0.13))
    v = 0.30 + 0.008 * math.sin(t * 37)
    f.back.append(lambda D, z: X.needle(f.cam, D, *METER, v))
    f.card("hero", HERO_R, gog=1.0, mouth="smile", hl=(-0.72, 2.12), hr=(1.12, 1.18 + 0.05 * math.sin(t * 8)), sr="point", rr=-14, front="r", ht=-3 + 2 * math.sin(t * 5), lean=-1)
    f.focus = 5.9


# ------------------------------------------------------------------ 34  the smooth one at full power
@act("34")
def s34(f):
    t = f.t
    k = ss(t, 57.20, 57.45)
    f.lin.append(angry(f, 1.0, length=30.0, dens=1.15, billow=1.25, glow=0.85, n=44, jag=0.9, heat=8.0))
    shim(f, 11, 1.2, speed=15)
    rwdust(f, 55.0, 70, 0.40, speed=17.0, size=(0.6, 2.8))
    f.shake = 0.42 * k
    f.focus = 13.0


@act("34b")
def s34b(f):
    t = f.t
    hit = 58.98
    k = out(t, hit, hit + 0.16, 2)
    j = max(0.0, t - hit)
    v = lerp(0.30, 1.0, k) + 0.022 * math.sin(t * 160) * k
    f.back.append(lambda D, z: X.needle(f.cam, D, *METER, v))
    f.front.append(swirl_on(f, 50.0, curls=110, length=10.0, speed=2.8, size=1.25, thick=1.15, life=3.2, spread=0.13, amt=0.8))
    # wind and grit from the other plane, coming in from the right
    its = X.ground_dust(t, hit - 0.10, (19.5, -1.5, 0), (-1, -0.35, 0), n=44, speed=19, life=0.9, width=4.5, size=(0.35, 1.5), alpha=0.34, rise=1.8, seed=12)
    f.front.append(lambda D, z: X.dust(D, f.cam, z, its))
    f.card("hero", HERO_R, gog=1.0, mouth="grit" if t > hit else "smile", hl=lerp((-0.72, 2.12), (-1.02, -0.05), ss(t, hit, hit + 0.12)), hr=lerp((1.12, 1.2), (1.02, -0.05), ss(t, hit, hit + 0.12)), sl="open", sr="open", rl=-55, rr=-125, front="lr", lean=-9 * k + 1.5 * math.sin(t * 60) * k, hx=0.02 * math.sin(t * 90) * k, tilt=0)
    if t > hit:
        f.post.append(lambda D, z: cracks(f, D, min(1.0, j / 0.10)))
    f.shake = 0.55 * k
    f.focus = 5.9


def cracks(f, D, k):
    """The gauge glass gives up."""
    import skia
    l = X.Lay(f.cam)
    c, rot, r = METER
    a = math.radians(rot); ex, ez = np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.0]); c = np.asarray(c) + np.array([math.sin(a), -math.cos(a), 0]) * 0.04
    g = np.random.default_rng(3)
    o = np.array([0.42, 0.30]) * r
    for i in range(13):
        th = i * 2 * math.pi / 13 + g.uniform(-0.2, 0.2); q = o.copy(); pts = [q]
        for s in range(5):
            q = q + np.array([math.cos(th), math.sin(th)]) * r * 0.24 * g.uniform(0.6, 1.2); th += g.uniform(-0.4, 0.4)
            if np.hypot(*q) > 0.97 * r:
                break
            pts.append(q)
        n = max(2, int(round(k * len(pts))))
        P = np.array([c + ex * u + ez * w for u, w in pts[:n]])
        if len(P) < 2:
            continue
        x, y, d = f.cam.project(P); px = f.cam.px_per_m(c)
        w = np.linspace(0.016, 0.004, len(P)) * px
        X.ribbon(l.c, np.stack([x + 0.004 * px, y + 0.004 * px], -1), w * 1.5, X.rgb("#3a3040"), np.full(len(P), 0.6), blend=skia.BlendMode.kSrcOver)
        X.ribbon(l.c, np.stack([x, y], -1), w, (1, 1, 1), np.full(len(P), 0.95), blend=skia.BlendMode.kSrcOver)
    return X.alpha_over(D, *l.arr())


# ------------------------------------------------------------------ 35-37  inside the tower
def room(P, var="red"):
    """World point -> tower room coordinates."""
    (x, y, z), r = dict(teal=((-37.0, -13.0, 3.3), -57.0), red=((9.0, 41.0, 3.3), -57.0))[var]
    c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
    dx, dy = P[0] - x, P[1] - y
    return np.array([dx * c + dy * s, -dx * s + dy * c, P[2] - z])


def outside_roar(f, amt=1.0):
    # the red blast flickers in through the glass
    t = f.t
    fl = 0.72 + 0.20 * math.sin(t * 41) * math.sin(t * 17 + 1) + 0.12 * math.sin(t * 73)
    f.fires.append(([(1.6, 4.0, 1.9), (-0.8, 4.2, 1.9)], (1.0, 0.38, 0.12), 4.5 * amt * fl, 1.0))
    for ex in (36.1, 55.9):
        f.lin.append(angry(f, amt, pos=tuple(room((ex, 58.2, 2.55))), rot=57.0, length=30.0, dens=1.0, billow=1.2, glow=0.9, n=30, heat=9.0))


def rattle(f, amt):
    """Window view and glass shake against the frame."""
    def go(D, z):
        import cv2
        t = f.t
        h, w = z.shape
        m = cv2.GaussianBlur((z > 6.0).astype(np.float32), (0, 0), 2.0 * f.k)
        dx, dy = 5.5 * amt * f.k * math.sin(t * 190), 4.0 * amt * f.k * math.sin(t * 233 + 1)
        q = cv2.warpAffine(D.astype(np.float32), np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), borderMode=cv2.BORDER_REFLECT)
        return D * (1 - m[..., None]) + q * m[..., None]
    return go


@act("35")
def s35(f):
    t = f.t
    k = ss(t, 59.75, 59.95) * (0.75 + 0.25 * math.sin(t * 23))
    outside_roar(f)
    f.back.append(rattle(f, 1.4 * k))
    hop = lambda p, a: a * abs(math.sin(t * 21 + p)) * k
    f.layers = [lambda L, z: _film.merge(L, z, *_film.keys("35", "M", alpha=True).frame(t, f.cam, off=(0.012 * math.sin(t * 57) * k, 0, hop(0, 0.075))))]
    f.card("boss", (0.12, 0.15, 0.0), muffs=1.0, mouth="grin", browA=0.0, browL=0.10, browR=0.10, eyes="happy", hl=(-0.95, 1.65 + 0.10 * math.sin(t * 9)), hr=(1.02, 1.65 - 0.10 * math.sin(t * 9)), ht=5 * math.sin(t * 9), hx=0.05 * math.sin(t * 9), lift=0.02 * abs(math.sin(t * 9)), front="lr", hat=1.0 + 0.05 * abs(math.sin(t * 40)) * k)
    f.shake = 0.50 * k
    f.focus = 3.3


def paper(k, bend):
    """A sheet off the desk, folding as it flies."""
    def go(a):
        c = 0.35 * bend
        p = smooth([(-0.72, -0.95, "c"), (0.0, -0.95 + c * 0.5), (0.72, -0.95, "c"), (0.72 - abs(c) * 0.3, 0.0), (0.72, 0.95, "c"), (0.0, 0.95 + c * 0.5), (-0.72, 0.95, "c"), (-0.72 + abs(c) * 0.3, 0.0)])
        a.shape(p, "#fffaf0", 0.050, shade="#c8b8a8", sa=0.5, sdx=0.12 * bend, sdy=0.08, sblur=0.10)
        for i in range(5):
            y = -0.62 + i * 0.29
            a.line([(-0.46, y), (0.46 if i % 2 == 0 else 0.20, y + c * 0.1)], 0.050, ("#7f8aa6", "#c4574a", "#5f9a94")[k])
    return go


@act("36")
def s36(f):
    t = f.t
    hit = 62.78                 # the muffs clear his ears
    UP = 0.22                   # keeps his face above the words
    outside_roar(f)
    up = ss(t, 62.05, 62.62)
    go = ss(t, 62.62, hit)
    b = ss(t, hit, hit + 0.07)
    q = max(0.0, t - hit)
    vib = 0.035 * math.sin(t * 110) * b
    f.back.append(rattle(f, 0.8 + 0.8 * b))
    if b < 0.5:
        mf = lerp(1.0, 0.86, up) if t < 62.62 else lerp(0.86, 0.30, go)
        hy = lerp(0.10, -0.12, up) if t < 62.62 else lerp(-0.12, -1.05, go)
        f.card("boss", (0.0, 0.1, UP), muffs=mf, mouth="grin", browA=0.0, browL=0.08, browR=0.08, lid=lerp(0.36, 0.20, up), look=lerp(-0.4, 0.4, ss(t, 61.5, 61.8)), hl=(-1.36, hy), hr=(1.36, hy), sl="fist", sr="fist", rl=-90, rr=-90, front="lr", ht=3 * math.sin(t * 7) * (1 - up), hat=1.0 if t < 62.62 else 1.0 + 0.25 * go)
    else:
        f.card("boss", (0.0, 0.1, UP), hat=0, hair=min(1.0, q / 0.08) if q < 0.08 else 1.0, muffs=0.0, eyes="wide", mouth="wobble" if q > 0.10 else "yell", open=0.9, browA=0.0, browL=0.16, browR=0.16, mo=1.0, hl=(-1.72 + vib, 0.55 + vib), hr=(1.78 - vib, 0.40 + vib), sl="open", sr="open", rl=-150, rr=-30,
               front="lr", hx=0.05 * b + vib, hy=vib * 0.7, ht=6 * b + 3 * math.sin(t * 80) * b, lean=5 * b, sq=-0.03 * b + 0.02 * math.sin(t * 95), look=0.0)
        from rig import B_hat, _muff, _muff_band, layer

        def hat(a):
            with a.at(0, 1.2):
                layer(a, "b_hat", B_hat)

        def muf(a):
            layer(a, "b_band", _muff_band); layer(a, "b_muff", _muff, -1); layer(a, "b_muff", _muff, 1)
        H0 = f.at("boss", (0, 0.1, UP), (0, -0.6)); r = f.cam.r; u = np.array([0, 0, 1.0])
        f.draw(hat, 0.0, H0 + r * (2.6 * q) + u * (0.15 + 2.6 * q - 2.2 * q * q), tilt=250 * q, zf=0.4, noshadow=True)
        f.draw(muf, 0.0, H0 + r * (1.5 * q) + u * (0.55 + 3.4 * q - 2.0 * q * q) - f.cam.f * 0.1, tilt=-190 * q, size=HR * 0.9, zf=0.5, noshadow=True)
    if b > 0:
        def wind(D, z):
            import skia
            l = X.Lay(f.cam)
            g = np.random.default_rng(int(t * 30) // 2)
            W, H = f.cam.W, f.cam.H
            for i in range(34):
                y = g.uniform(0.05, 0.95) * H; x = g.uniform(-0.3, 1.0) * W; L = g.uniform(0.18, 0.55) * W
                if abs(y - 0.45 * H) < 0.10 * H and 0.25 * W < x + L / 2 < 0.75 * W:
                    continue
                s = np.linspace(0, 1, 10)
                X.ribbon(l.c, np.stack([x + s * L, y + 10 * f.k * np.sin(s * 3 + i)], -1), g.uniform(3, 9) * f.k * np.sin(np.pi * (0.05 + 0.9 * s)), (1, 1, 1), 0.55 * b * np.sin(np.pi * s), blend=skia.BlendMode.kSrcOver)
            return X.alpha_over(D, *l.arr())
        f.front.append(wind)
        fl = math.exp(-q * 9)
        f.post.append(lambda D, z: 1 - (1 - D) * (1 - 0.45 * fl * np.array([1.0, 0.75, 0.55], np.float32)))
    if b > 0:
        g = np.random.default_rng(5)
        for i in range(15):
            sp, y0, z0, x0, a0 = g.uniform(3.0, 5.5), g.uniform(-0.25, 0.9), g.uniform(0.75, 2.6), g.uniform(-2.2, -0.9) - g.uniform(0, 3.2), g.uniform(0, 360)
            x_ = x0 + sp * q
            if abs(x_) < 1.7 and not (abs(x_) < 0.62 and y0 < 0.3 and 0.9 + UP < z0 < 2.1 + UP):
                f.draw(paper(g.integers(0, 3), math.sin(q * 9 + i)), 0.0, (x_, y0, z0 + 0.25 * math.sin(q * 5 + i)), tilt=a0 + 420 * q * (1 if i % 2 else -1), size=0.155, zf=0.3, noshadow=True)
    f.shake = 0.35 * (1 - up) + 0.14 * up + 0.62 * b * math.exp(-q * 0.8)
    f.focus = 1.95
