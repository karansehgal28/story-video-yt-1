"""Every sound on screen in the bank film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/bnk"]
import plan                                                               # this film's pictures first; the older sounds read them from here too
sys.path.append("/home/claude/jet/sub/audio")
from sfx5 import *
import sfx3 as S3

END = plan.END; N = ns(END + 1.5); R = rng(7101); r_ = lambda: rng(int(R.integers(1 << 30))); S3.r_ = r_
c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
flat = lambda x: x[0] if np.ndim(x) == 2 else x
def windy(d, r, lo=260, hi=1500, rate=2.4):
    """Air rushing past."""
    n_ = ns(d); o = []
    for ch in range(2): g = smooth_noise(n_, r, rate); o.append(shape(colored(n_, r, 0.8), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (lo * (hi / lo) ** (0.5 + 0.35 * np.interp(T, np.arange(n_) / SR, g)))[None, :]) / 0.85) ** 2), 1024, 256))
    return fades(np.stack(o), 0.04, 0.08)


def shutter(r):
    """Camera: two clicks and the flash bulb."""
    y = np.zeros(ns(0.30)); place_(y, G.clink(r, 2400, 0.04), 0.0); place_(y, G.clink(r, 1900, 0.04), 0.045); place_(y, hp(r.standard_normal(ns(0.16)), 2500) * np.exp(-tt(0.16) / 0.035) * 0.35, 0.01); return y


def chaching(r):
    y = np.zeros(ns(1.0)); place_(y, G.rattle(0.12, r, 60)[: ns(0.12)], 0.0); place_(y, metal(r, 380, 0.2, 0.04, 1.4) * 0.7, 0.10); place_(y, ding(r, 2637, 0.8), 0.14); place_(y, ding(r, 3322, 0.7) * 0.7, 0.16); return y



def bell(r, d=0.5, a=1.0):
    """An old desk telephone rings: two brass bells and a clapper."""
    n_ = ns(d + .5); y = np.zeros(n_); k = int(d * 24)
    for i in range(k):
        t = tt(.5); f = (1180, 1420)[i % 2]; x = sum(np.sin(TAU * f * m * t * r.uniform(.999, 1.001)) * g * np.exp(-t / tau) for m, g, tau in ((1, 1., .16), (2.72, .6, .08), (5.1, .35, .04))); x[:40] += r.standard_normal(40) * .5; j = ns(i / 24); q = min(len(x), n_ - j); y[j:j + q] += x[:q] * (.8 + .2 * r.random())
    return fades(y * a, .001, .1)


def dialwind(r, d=.42):
    """The finger pulls the dial round: a dry metal purr that climbs."""
    n_ = ns(d); u = np.arange(n_) / n_; p = np.cumsum(38 + 26 * u) / SR; k = np.diff(np.floor(p), prepend=0) > 0; y = np.zeros(n_)
    for i in np.nonzero(k)[0]: x = G.clink(r, 1500 + 500 * u[i], .02); q = min(len(x), n_ - i); y[i:i + q] += x[:q]
    return fades(y + bp(r.standard_normal(n_), 900, 3500, 1) * .06, .005, .02)


def dialback(r, d=.40):
    """And it whirrs back on its own, click by click."""
    n_ = ns(d); t = np.arange(n_) / SR; y = np.zeros(n_); k = 10
    for i in range(k): x = G.clink(r, 2100, .03) + .6 * np.pad(G.clink(r, 900, .02), (0, 0))[: len(G.clink(r, 2100, .03))] if False else G.clink(r, 2100, .03); j = int(i * n_ / k); q = min(len(x), n_ - j); y[j:j + q] += x[:q]
    return fades(y * .8 + np.sin(phase(150 + 40 * np.sin(TAU * 25 * t))) * .10 + bp(r.standard_normal(n_), 500, 2500, 1) * .07, .003, .02)


def flutter(d, r, rate=26, lo=1800, hi=8000):
    """A lot of bank notes in the air."""
    o = []
    for ch in range(2):
        n_ = ns(d); y = bp(r.standard_normal(n_), lo, hi, 1) * .10 * (.4 + .6 * smooth_noise(n_, r, 9))
        for _ in range(int(rate * d)): x = bp(r.standard_normal(ns(.035)), 1500, 9000, 1) * np.hanning(ns(.035)); j = int(r.uniform(0, max(1, n_ - len(x)))); y[j:j + len(x)] += x[: n_ - j] * r.uniform(.2, .9)
        o.append(y)
    return fades(np.stack(o), .03, .10)


def teletype(d, r, rate=13):
    y = np.zeros(ns(d + .1)); t = 0.0
    while t < d: x = hit(r, 190, .05, .4, 2.4) + .0; q = G.clink(r, r.uniform(1100, 1500), .03); j = ns(t); m = min(len(q), len(y) - j); y[j:j + m] += q[:m]; m = min(len(x), len(y) - j); y[j:j + m] += .5 * x[:m]; t += r.uniform(.7, 1.3) / rate if r.random() > .12 else 2.4 / rate
    return y


def comp(f, d=.09): t = tt(d); return fades((np.sign(np.sin(TAU * f * t)) * .5 + np.sin(TAU * f * t)) * .5, .003, .02)


def stones_(d, r, rate=60):
    """Diamonds running down onto the table."""
    o = []
    for ch in range(2):
        n_ = ns(d + .25); y = np.zeros(n_)
        for _ in range(int(rate * d)): x = ding(r, r.uniform(3200, 7600), .16) * r.uniform(.15, 1); j = int(r.uniform(0, ns(d))); m = min(len(x), n_ - j); y[j:j + m] += x[:m]
        o.append(y + bp(r.standard_normal(n_), 4000, 11000, 1) * .05 * np.exp(-np.maximum(0, np.arange(n_) / SR - d) / .05))
    return fades(np.stack(o), .02, .1)


def siren(d, r):
    t = tt(d); f = 760 + 330 * np.sin(TAU * 1.35 * t - 1.2); p = phase(f); return fades(np.tanh(sum(np.sin(k * p) / k for k in (1, 2, 3, 4, 5)) * .8), .05, .12)


def toot(r, d=.32):
    """A paper party horn that unrolls."""
    t = tt(d); f = 330 + 90 * np.minimum(1, t / .08) + 10 * np.sin(TAU * 31 * t); p = phase(f); x = sum(np.sin(k * p) / k ** .5 for k in range(1, 16)); return fades(peq(np.tanh(x * .5), 1500, 8, 1.2), .008, .05)


def scratch(r, d=.38):
    """A record needle dragged across the party."""
    n_ = ns(d); u = np.arange(n_) / n_; x = shape(colored(n_, r, .4), lambda T, F: np.exp(-.5 * (np.log2(np.maximum(F[:, None], 20) / (700 + 3300 * np.abs(np.sin(np.pi * (np.interp(T, np.arange(n_) / SR, u) * 2.2) ** 1.3)))[None, :]) / .45) ** 2), 512, 128); return fades(x * (1 - .5 * u), .003, .04)


def build():
    b = S3.Bus(); a = b.a
    def room(t0, t1, x, lv, fi=0.08, fo=0.08): a("room", fades(x(t1 - t0 + 0.06), fi, fo), t0, lv, 0, 0)
    def env(x, pts): return np.stack([gate(q, pts) for q in x]) if np.ndim(x) == 2 else gate(x, pts)
    whip = lambda t, l=-22.5: a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), t - 0.20, l)
    traffic = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 520, 2) + .25 * reson(colored(ns(d), r_(), 1.0), 130, 5) * (.6 + .4 * smooth_noise(ns(d), r_(), .8)))
    hum = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.10 * np.sin(TAU * 120 * tt(d)))
    tapes = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 420, 2) + .10 * np.sin(TAU * 120 * tt(d)) + .10 * bp(r_().standard_normal(ns(d)), 1200, 3000, 1) * (.5 + .5 * np.sign(np.sin(TAU * 3.1 * tt(d)))))
    cabin = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.3), 900, 2) + .15 * np.sin(TAU * 172 * tt(d)))
    crowd = lambda d: sum((np.stack([lp(G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8), 2600, 1)] * 2) if np.ndim(G.babble(0.3, r_(), f, s)) == 1 else G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8)) for k, (f, s) in enumerate(((120, 1.0), (205, 1.12), (150, 1.04), (235, 1.18))))
    scream = lambda d, b_, f, s=1.04, v="a": hmm(r_(), b_, [(0, v), (d * 0.5, "A"), (d, v)], f, d, s, 0.2)
    shine = lambda t, f=2637, l=-26, p=0.0: a("shine", ding(r_(), f, 0.8), t, l, p, 0.5)
    step = lambda t, l=-24, p=0.0, h=1.0: a("steps", tread(r_(), h), t, l, p, 0.2)
    up = lambda t, l=-22, p=0.0: (a("he pops up", pop(r_(), 420, 0.10), t, l, p, 0.2), a("he pops up", squeak(r_(), 420, 900, 0.12), t, l - 6, p, 0.2))
    air = lambda t, d=.3, l=-24, p=0.0: a("arm", G.whoosh(d, r_(), d * .4, 500, 2400, 0.8, 0.06), t, l, p)
    click = lambda t, l=-20, p=0.0: (a("receiver", G.clink(r_(), 900, .07), t, l, p, .15), a("receiver", hit(r_(), 240, .08, .5, 1.8), t, l - 2, p, .1))
    say = lambda t, f, v, d, l, p, s=1.0, z=1.1: a("they say it", hmm(r_(), f, v, [(0, z), (d * .4, z * 1.12), (d, .85)], d, s, .2), t, l, p, .25)
    # ---------------------------------------------------------- rooms
    for k0, k1 in (("01", "03"), ("16", "16"), ("18", "19"), ("22", "23"), ("47", "48")): room(c[k0], e[k1] if k1 != "48" else END, traffic, -36, .02 if k0 == "01" else .08)
    for k0, k1 in (("05", "10"), ("12", "14"), ("17", "17"), ("19b", "21"), ("31", "32b"), ("40", "41")): room(c[k0], e[k1], tapes, -37)
    for k0, k1, x, l in (("11", "11", hum, -40), ("15", "15", hum, -40), ("24", "25", traffic, -38), ("26", "28b", hum, -42), ("29", "29", crowd, -36), ("30", "30", cabin, -31), ("33", "34", hum, -42), ("35", "38", hum, -42), ("39", "39", hum, -39), ("42", "42", traffic, -38), ("43", "43b", hum, -39), ("44", "44", hum, -41), ("45", "45", traffic, -40)): room(c[k0], e[k1], x, l)
    # ---------------------------------------------------------- 01-03 with a phone call
    click(0.03, -21, .2); a("looks left, looks right", squeak(r_(), 420, 520, .12), .10, -28, 0, .15); a("looks left, looks right", squeak(r_(), 520, 430, .10), .50, -28, 0, .15); a("money goes by", flutter(.9, r_()), .02, -26, .2)
    t = c["02"]; air(t + .04, .35, -23, -.2); a("money leaves the bank", flutter(1.9, r_(), 50), t, -21, .1, .15); a("money leaves the bank", G.whoosh(1.7, r_(), .9, 200, 1500, 1.0, .3), t + .05, -23, .1); [shine(t + .3 + .4 * i, f, -30, p) for i, (f, p) in enumerate(((2093, -.4), (2349, .4), (2637, 0)))]
    t = c["03"]; a("DIAL", dialwind(r_(), .43), t + .07, -17, 0, .12); a("DIAL", dialback(r_(), .40), t + .52, -17.5, 0, .12); a("the phone pays", ding(r_(), 2350, .5), t + .64, -21, .2, .3); a("the phone pays", flutter(.65, r_(), 90), t + .62, -17.5, 0, .1); a("the phone pays", G.whoosh(.5, r_(), .2, 500, 2800, .8, .2), t + .62, -21)
    # ---------------------------------------------------------- 04-06 the secret room
    t = c["04"]; d = e["04"] - t; a("lift", env(two(lambda: lp(colored(ns(d), r_(), 1.5), 300, 2) + .30 * np.sin(phase(np.linspace(150, 92, ns(d))))), [(0, 0), (.15, 1), (d - .35, 1), (d - .15, 0)]), t, -22, 0, .15); a("lift", G.whoosh(d, r_(), d * .55, 160, 900, 1.0, .3), t, -23); [a("floors", G.clink(r_(), 700 - 30 * k, .06), t + .35 + .26 * k, -27, 0, .3) for k in range(5)]; a("ding", ding(r_(), 1568, .9), e["04"] - .28, -21, 0, .4)
    t = c["05"]; a("teletypes", teletype(e["05b"] - t - .1, r_(), 15), t, -27, -.3, .25); a("teletypes", teletype(e["05b"] - t - .2, r_(), 12), t + .06, -29, .4, .25); up(t + .08, -23, -.4); [a("money sent", comp((1175, 1318, 1568, 1760, 1976, 2093)[k], .05), t + .10 + .14 * k, -29, .5 * (-1) ** k, .3) for k in range(6)]
    t = c["05b"]; [(a("money sent", comp((1568, 1760, 1976, 2349, 2637, 3136)[k], .06), t + .08 + .15 * k, -27.5, .5 * (-1) ** k, .3)) for k in range(6)]; up(t + .34, -21.5); a("money in the air", flutter(1.2, r_(), 30), t, -27)
    t = c["06"]; a("she looks", squeak(r_(), 520, 640, .13), t + .44, -26, -.1, .2); a("he is behind her", pop(r_(), 380, .10), t + .56, -21.5, .3, .25); a("he is behind her", squeak(r_(), 300, 700, .20), t + .56, -26, .3, .2); a("she looks", squeak(r_(), 640, 470, .13), t + 1.18, -25, -.1, .2); a("slip", paper_(r_(), .16), t + .06, -25, -.2, .1); a("slip", paper_(r_(), .12), t + 1.25, -25, -.2, .1); a("he hums", hmm(r_(), 150, [(0, "u"), (.3, "u")], [(0, 1.0), (.15, 1.2), (.3, .9)], .32, 1.0, .1), t + .95, -27, .3, .2)
    # ---------------------------------------------------------- 07-10 every single day
    t = c["07"]; k = 0
    while t + .155 * k < e["07"] - .05: a("page", paper_(r_(), .12), t + .155 * k, -21, -.2, .1); a("page", G.whoosh(.16, r_(), .05, 700, 3500, .7, .06), t + .155 * k, -25, -.1); k += 1
    a("in his face", paper_(r_(), .20), t + .62, -17.5, .1, .1); a("in his face", hit(r_(), 230, .10, .5, 2.0), t + .62, -20, .1, .1); a("in his face", hmm(r_(), 140, [(0, "u"), (.12, "o")], [(0, 1.3), (.14, .8)], .16, 1.0, .4), t + .66, -24, .1, .2)
    t = c["08"]; d = e["08"] - t; a("bingo cage", G.rattle(d, r_(), 26), t, -22.5, .1, .2); a("bingo cage", G.creak(d, r_(), 14, 18), t, -29, .1, .2); a("he reads her mind", env(hmm(r_(), 112, [(0, "u"), (1.4, "u")], [(0, .95), (.7, 1.1), (1.4, 1.0)], 1.5, 1.0, .1), [(0, .3), (.7, 1), (1.5, .2)]), t + .2, -26, .4, .3)
    t = c["09"]; [a("scratch", bp(r_().standard_normal(ns(.05)), 1500, 5500, 1) * np.hanning(ns(.05)), t + .06 + .13 * k, -28, (-.4, .4)[k % 2], .1) for k in range(15)]; say(t + .30, 118, [(0, "u"), (.35, "o")], .40, -24, .1, .98, 1.0); say(t + .95, 215, [(0, "e"), (.28, "u")], .32, -25, -.4, 1.12, 1.15); say(t + 1.45, 165, [(0, "a"), (.3, "u")], .34, -25, .4, 1.04, 1.2)
    t = c["10"]; k = 0
    while t + k / 3.4 < e["10"] - .05: a("HAMMER", G.hammer_hit(r_(), .7), t + k / 3.4, -16.5, .1, .2); a("HAMMER", hit(r_(), 160, .14, .6, 1.4), t + k / 3.4, -20, .1, .2); k += 1
    a("he sees it", env(two(lambda: bp(r_().standard_normal(ns(.24)), 900, 5200, 1)), [(0, .1), (.16, 1), (.24, 0)]), t + .62, -24, -.3)
    # ---------------------------------------------------------- 11-15 the computer guy
    t = c["11"]; k = 0
    while t + .13 + .263 * k < e["11"] - .1: step(t + .13 + .263 * k, -21.5, .1 * (-1) ** k, 1.2); a("tools", G.rattle(.10, r_(), 40), t + .15 + .263 * k, -28, -.2, .2); k += 1
    a("badge", G.clink(r_(), 1500, .06), t + 1.10, -21, .1, .2); a("wink", ding(r_(), 3136, .4), t + 1.12, -26, .1, .4)
    t = c["12"]; whip(t); a("door", G.creak(.45, r_(), 60, 120), t + .02, -23, -.3, .3); [step(t + .10 + .31 * k, -22.5, -.2, 1.0) for k in range(4)]; a("tools", G.rattle(.25, r_(), 30), t + .15, -28, -.2, .2); say(t + .42, 150, [(0, "a"), (.24, "e")], .28, -21.5, -.1, 1.0, 1.25)
    t = c["12b"]; [(say(t + .16 + .12 * i, f, [(0, "a"), (.22, "e")], .26, -22, p, s, 1.25), a("bubble", pop(r_(), 520 + 90 * i, .07), t + .20 + .12 * i, -23.5, p, .2)) for i, (f, p, s) in enumerate(((235, -.3, 1.15), (145, .5, 1.02), (215, -.5, 1.1)))]
    t = c["13"]; [a("the code", comp(f, .05), t + .10 + .16 * i, -25, -.4 + .27 * i, .4) for i, f in enumerate((1319, 1865, 1568, 2349))]; a("zoom", G.whoosh(.6, r_(), .4, 300, 1800, .9, .2), t, -24)
    t = c["14"]; [(say(t + .12 + .10 * i, f, [(0, "a"), (.26, "e")], .30, -22, p, s, 1.15), a("bubble", pop(r_(), 620 - 70 * i, .07), t + .20 + .10 * i, -24, p, .2)) for i, (f, p, s) in enumerate(((115, -.5, .98), (235, .3, 1.15), (215, .5, 1.1)))]
    t = c["15"]; whip(t, -24); [step(t + .06 + .16 * k, -23, 0, 1.1) for k in range(2)]; a("jump", squeak(r_(), 300, 780, .20), t + .34, -23, 0, .2); a("heels", G.clink(r_(), 1700, .06), t + .58, -19.5, 0, .3); a("heels", G.clink(r_(), 2200, .05), t + .61, -22, 0, .3); a("yippee", ha(r_(), 170, 3, 6.0, 1.05, "a"), t + .40, -24.5, 0, .3); step(t + .87, -18.5, 0, 1.7); [step(t + 1.02 + .16 * k, -24, 0, 1.0) for k in range(2)]
    # ---------------------------------------------------------- 16-19b the call
    t = c["16"]; click(t + .06, -18.5, .2); a("it rings at the other end", (np.sin(TAU * 440 * tt(.34)) + np.sin(TAU * 480 * tt(.34))) * np.hanning(ns(.34)) ** .3, t + .36, -26, .3, .1)
    t = c["17"]; a("RING", bell(r_(), .46), t + .01, -17, 0, .3); click(t + .60, -19, .2); say(t + .76, 230, [(0, "e"), (.12, "a"), (.3, "o")], .32, -25, .2, 1.15, 1.2)
    t = c["18"]; tm = W(6, 8); a("SLAP", hit(r_(), 180, .16, .7, 1.8), tm, -18, 0, .2); a("SLAP", paper_(r_(), .10), tm, -20, 0, .1); a("shine", ding(r_(), 2637, .5), tm + .10, -25, 0, .4); a("shh", env(bp(r_().standard_normal(ns(.25)), 2500, 8000, 1), [(0, .1), (.1, 1), (.25, 0)]), t + 1.45, -29, -.2, .1)
    t = c["19"]; air(t, .22, -21, -.1); a("palm", hit(r_(), 210, .10, .4, 1.6), t + .16, -22, -.1, .15); t = c["19b"]; whip(t, -24); a("thumb", pop(r_(), 480, .08), t + .58, -22, .2, .2); a("match", ding(r_(), 1568, .5), t + .74, -20.5, .1, .3); a("match", ding(r_(), 2093, .7), t + .83, -20, .1, .3); a("mm-hm", hmm(r_(), 220, [(0, "u"), (.28, "u")], [(0, 1.0), (.12, .85), (.28, 1.25)], .30, 1.12, .1), t + .90, -25, .2, .2)
    # ---------------------------------------------------------- 20-23 sent
    t = c["20"]; [a("cursor", comp(988, .03), t + .02 + .11 * k, -30, 0, .1) for k in range(3)]; air(t + .20, .22, -25, .2); a("THE KEY", G.clink(r_(), 700, .10), t + .45, -14.5, .1, .2); a("THE KEY", hit(r_(), 95, .25, .9, 1.4), t + .45, -16, .1, .25); [a("SENT", comp(f, .09), t + .50 + .085 * i, -20.5, 0, .3) for i, f in enumerate((1047, 1319, 1568, 2093))]
    t = c["21"]; whip(t); [a("wings", G.flag_flutter(.30, r_()), t + .10 + .13 * i, -23, -.4 + .15 * i, .2) for i in range(7)]; a("they fly", G.whoosh(1.4, r_(), .7, 350, 2400, .9, .3), t + .05, -20.5, -.1, .2); a("they fly", flutter(1.5, r_(), 40), t + .05, -23); a("ka-ching", chaching(r_()), t + 1.24, -18.5, .4, .35)
    t = c["22"]; [a("pockets", pop(r_(), 300 + 60 * i, .10), t + .07 + .05 * i, -18.5, .4 * (-1) ** i, .2) for i in range(2)]; a("moth", G.flag_flutter(.42, r_()), t + .38, -26, .3, .2)
    t = c["22b"]; a("stretch", squeak(r_(), 260, 620, .30), t + .06, -20.5, .1, .15); a("stretch", G.creak(.45, r_(), 90, 170), t + .06, -25, .1, .1); a("SNAP", hit(r_(), 240, .12, .7, 2.0), t + .61, -16, .1, .15); a("SNAP", S3.boing(r_(), 320, 170, .30), t + .62, -21, .1, .2); a("ow", hmm(r_(), 160, [(0, "a"), (.12, "u")], [(0, 1.5), (.15, .9)], .17, 1.0, .3), t + .66, -23, 0, .2)
    t = c["23"]; a("coin drops", ratchet(r_(), 5, .22), t + .05, -23, .3, .15); a("coin drops", ding(r_(), 2960, .4), t + .30, -18.5, .3, .3); a("coin drops", ding(r_(), 3520, .3), t + .38, -22, .3, .3); a("dime in the air", ding(r_(), 3951, .9), t + .60, -20, 0, .4); shine(t + .86, 3136, -23); a("heh", ha(r_(), 165, 3, 5.6, 1.0, "a"), t + 1.05, -25, -.1, .2)
    # ---------------------------------------------------------- 24-25 easy to find
    t = c["24"]; a("a mountain of money", flutter(e["24"] - t, r_(), 45), t, -24, 0, .2); [a("searchlight", G.whoosh(.9, r_(), .45, 120, 700, 1.0, .3), t + .1 + .75 * k, -23.5, .5 * (-1) ** k, .3) for k in range(3)]; a("dog far away", hmm(r_(), 260, [(0, "a"), (.09, "o")], [(0, 1.3), (.1, .7)], .11, .9, .7), t + .55, -31, .6, .6); a("dog far away", hmm(r_(), 255, [(0, "a"), (.09, "o")], [(0, 1.3), (.1, .7)], .11, .9, .7), t + .80, -31, .6, .6)
    t = c["25"]; a("newspaper", paper_(r_(), .30), t + .04, -20.5, 0, .1); [a("eyes", squeak(r_(), 700 + 120 * (k % 2), 820 - 60 * (k % 2), .06), t + .20 + .17 * k, -28, 0, .15) for k in range(3)]; a("FOUND", hit(r_(), 80, .5, 1.2, 1.2), t + .73, -15.5, 0, .5); a("FOUND", metal(r_(), 260, .5, .10, 1.2), t + .73, -20, 0, .5); [a("FOUND", G.clink(r_(), 800 + 100 * i, .08), t + .70 + .03 * i, -20, .5 * (i - 1), .4) for i in range(3)]; a("newspaper", G.rattle(.5, r_(), 40) * .3 + 0, t + .85, -30, 0, .1)
    # ---------------------------------------------------------- 26-28b diamonds
    t = c["26"]; a("DIAMONDS", stones_(e["26"] - t - .1, r_(), 70), t, -18.5, 0, .3); a("pouch", bp(r_().standard_normal(ns(.4)), 400, 2000, 1) * np.hanning(ns(.4)), t, -28, .2, .1)
    t = c["27"]; a("glass", squeak(r_(), 380, 900, .18), t + .01, -21, .1, .2); a("eye", pop(r_(), 260, .12), t + .16, -20.5, .1, .2); [a("blink", squeak(r_(), 900, 700, .05), t + q, -26, .1, .1) for q in (.36, .48)]; shine(t + .30, 3520, -22, -.2)
    t = c["28"]; a("scale", G.creak(.55, r_(), 26, 44), t + .02, -22.5, 0, .3); a("scale", metal(r_(), 520, .5, .12, .7), t + .10, -23, .2, .4); [(a("sign", hit(r_(), 190, .12, .6, 1.6), t + q, -18, p, .2), a("sign", pop(r_(), 380, .08), t + q, -23, p, .2)) for q, p in ((.27, -.3), (.87, .3))]
    t = c["28b"]; a("hug", squeak(r_(), 240, 330, .22), t + .10, -22, .1, .15); a("hug", G.creak(.4, r_(), 60, 90), t + .12, -26, .1, .15); a("mmm", hmm(r_(), 140, [(0, "u"), (.45, "u")], [(0, 1.0), (.2, 1.3), (.5, .9)], .5, 1.0, .1), t + .42, -23.5, 0, .15); [a("hearts", pop(r_(), 700 + 120 * i, .06), t + .45 + .22 * i, -25.5, .2 * (i - 1), .3) for i in range(3)]
    # ---------------------------------------------------------- 29-30 home
    t = c["29"]; whip(t); [a("airport", ding(r_(), f, 1.0), t + .02 + .22 * i, -26, 0, .7) for i, f in enumerate((1047, 831))]; a("belt", env(two(lambda: lp(colored(ns(1.2), r_(), 1.2), 700, 2)), [(0, 1), (1.2, 1)]), t, -31, .3); [a("diamond", ding(r_(), f, .25), t + q, l, .1, .3) for q, f, l in ((.02, 4699, -24), (.42, 4186, -19), (.50, 4435, -23))]; a("his foot", hit(r_(), 120, .16, .8, 1.3), t + .58, -18, 0, .2); a("his foot", squeak(r_(), 620, 480, .08), t + .60, -25, 0, .2)
    t = c["30"]; a("seat belt", G.clink(r_(), 1200, .08), t + .05, -23, .1, .1); a("ping", ding(r_(), 988, .8), t + .14, -25, 0, .4); [a("peanuts", paper_(r_(), .07), t + .30 + .17 * k, -24, .2, .1) for k in range(4)]; a("say aah", hmm(r_(), 150, [(0, "a"), (.3, "a")], [(0, 1.0), (.3, 1.25)], .32, 1.0, .15), t + .52, -25, -.2, .15)
    # ---------------------------------------------------------- 31-32b no idea
    t = c["31"]; whip(t, -24); [(a("SLAP", hit(r_(), 200 + 8 * i, .10, .6, 1.8), t + .06 + .205 * i + .09, -18, .2, .2), a("SLAP", paper_(r_(), .09), t + .06 + .205 * i + .07, -21, .2, .1)) for i in range(7)]
    t = c["32"]; room(t, e["32b"], crowd, -30); a("poppers", pop(r_(), 240, .13), t + .02, -16.5, -.3, .3); a("poppers", pop(r_(), 280, .13), t + .38, -18, .4, .3); a("confetti", flutter(1.8, r_(), 50), t + .05, -25); a("cheering", G.hurrah(r_(), 210, 1.1), t + .06, -22, .3, .35); a("cheering", G.hurrah(r_(), 150, 1.0), t + .16, -22.5, -.4, .35); a("clapping", G.applause(1.9, r_(), 10), t, -27, 0, .3)
    t = c["32b"]; [a("HORN", toot(r_(), .30), t + .06 + .87 * k, -19.5, .1, .2) for k in range(2)]; a("giggle", ha(r_(), 240, 5, 6.2, 1.15, "a"), t + .46, -26, .4, .25)
    # ---------------------------------------------------------- 33-34 his mouth
    t = c["33"]; [a("clock", G.clink(r_(), (1500, 1250)[k % 2], .04), t + .05 + .43 * k, -25, .4, .3) for k in range(4)]; k = 0
    while t + .08 + .3125 * k < e["33"] - .05: step(t + .08 + .3125 * k, -23.5, .1, .8); k += 1
    a("mm", hmm(r_(), 150, [(0, "u"), (.5, "u")], [(0, 1.0), (.5, 1.25)], .55, 1.0, .1), t + .70, -26, 0, .1); a("mm", hmm(r_(), 165, [(0, "u"), (.3, "u")], [(0, 1.1), (.3, 1.3)], .34, 1.0, .1), t + 1.35, -25, 0, .1)
    t = c["34"]; d = e["34"] - t; a("it wants out", hmm(r_(), 175, [(0, "u"), (d, "u")], [(0, 1.0), (d * .6, 1.6), (d, 2.0)], d, 1.0, .15), t, -21.5, 0, .1); a("balloon", squeak(r_(), 260, 760, d) * np.linspace(.3, 1, ns(d)), t, -24, 0, .1); a("steam", kettle(.95, r_()), t + .46, -25, 0, .2); a("hands", hit(r_(), 200, .10, .5, 1.6), t + .60, -20, 0, .1)
    # ---------------------------------------------------------- 35-38 the lawyer
    t = c["35"]; whip(t); a("DIAMONDS", stones_(.95, r_(), 60), t + .02, -20, .1, .3); a("huh", hmm(r_(), 128, [(0, "o"), (.2, "o")], [(0, 1.0), (.2, 1.5)], .22, .97, .3), t + .48, -24, .3, .2)
    t = c["36"]; a("eyebrow", G.creak(.28, r_(), 40, 80), t + .46, -22, .1, .2); a("sigh", env(two(lambda: bp(r_().standard_normal(ns(.4)), 500, 3000, 1)), [(0, .1), (.12, 1), (.4, 0)]), t + .85, -28, .1); a("chair", G.creak(.3, r_(), 28, 36), t + .05, -28, .2, .2)
    t = c["37"]; k = 0
    while t + .08 + k / 6 < e["37"] - .1: a("fingers", hit(r_(), 420, .05, .4, 2.0), t + .08 + k / 6, -25, -.1 + .08 * k, .15); k += 1
    a("whistling, sort of", env(np.sin(phase(1500 + 120 * np.sin(TAU * 2.2 * tt(.6)))) + .3 * bp(r_().standard_normal(ns(.6)), 1200, 4000, 1), [(0, 0), (.1, 1), (.6, 0)]), t + .10, -29, -.2, .2)
    t = c["38"]; n_ = W(14, 15); a("DIAL", dialwind(r_(), .30), t + .01, -18.5, .2, .12); a("DIAL", dialback(r_(), .30), t + .33, -19.5, .2, .12); a("bubble", pop(r_(), 360, .10), n_ + .02, -19, -.2, .25); a("whisper", hmm(r_(), 115, [(0, "e"), (.3, "o")], [(0, 1.1), (.3, .9)], .32, .97, .9), n_ + .12, -26, -.1, .1)
    # ---------------------------------------------------------- 39-41 they've been robbed
    t = c["39"]; whip(t); click(t + .32, -19.5, .2); a("pencil", G.clink(r_(), 1500, .04), t + .62, -26, -.2, .1); a("pencil", G.clink(r_(), 1500, .04), t + .90, -26, -.2, .1); a("badge", metal(r_(), 700, .2, .05, .8), t + .06, -26, -.3, .3)
    t = c["40"]; room(t, t + .62, crowd, -31, .02, .02); a("toot", toot(r_(), .22), t + .08, -24, -.4, .3); a("NEEDLE", scratch(r_(), .36), t + .60, -17, 0, .2); a("oh", env(two(lambda: bp(r_().standard_normal(ns(.3)), 800, 4500, 1)), [(0, .1), (.2, 1), (.3, 0)]), t + .82, -23, 0); a("a last toot", squeak(r_(), 420, 190, .30), t + 1.06, -26, .4, .3)
    t = W(15, 13); a("AAAH", scream(e["41"] - t - .02, 330, [(0, 1.1), (.1, 1.6), (.7, 1.3)], 1.16), t, -18.5, -.1, .35); a("AAAH", scream(e["41"] - t - .02, 150, [(0, 1.0), (.1, 1.7), (.7, 1.4)], .98), t + .02, -20, -.4, .35); a("AAAH", scream(e["41"] - t - .04, 190, [(0, 1.0), (.1, 1.7), (.7, 1.4)], 1.02), t + .03, -20, .3, .35); a("AAAH", scream(e["41"] - t - .05, 270, [(0, 1.1), (.1, 1.5), (.7, 1.2)], 1.12), t + .05, -21, .5, .35); a("cup", G.clink(r_(), 1900, .2), t + .22, -21, .3, .4)
    # ---------------------------------------------------------- 42-43b arrested
    t = c["42"]; a("SIREN", siren(e["42"] - t + .05, r_()), t - .02, -22.5, -.3, .4); a("hands up", G.whoosh(.25, r_(), .1, 500, 2200, .8, .05), t + .14, -22); a("cuffs", G.rattle(.22, r_(), 40), t + .36, -21, .3, .2); a("gulp", hmm(r_(), 130, [(0, "u"), (.18, "o")], [(0, .8), (.09, 1.7), (.18, 1.5)], .2), t + .56, -23, 0)
    t = c["43"]; a("sign", hit(r_(), 160, .12, .6, 1.4), t + .02, -25, 0, .2); a("PHOTO", shutter(r_()), t + .325, -14.5, 0, .3); shine(t + .50, 3136, -21, .1)
    t = c["43b"]; a("BARS", metal(r_(), 150, 1.0, .24, 1.2), t + .02, -15.5, 0, .55); a("BARS", hit(r_(), 70, .5, 1.1, 1.2), t + .02, -17, 0, .4); [a("ten", marker(r_(), .05) * .6 + bp(r_().standard_normal(ns(.05)), 1800, 5200, 1) * .5, t + .16 + .085 * i, -23.5, .4, .3) for i in range(10)]
    # ---------------------------------------------------------- 44-48 and again
    t = c["44"]; [a("clock", G.clink(r_(), (1100, 900)[k % 2], .05), t + .04 + .32 * k, -25, -.4, .5) for k in range(4)]; a("hmmm", hmm(r_(), 98, [(0, "u"), (.9, "u")], [(0, 1.0), (.4, 1.15), (.9, .85)], .95, .94, .1), t + .22, -22.5, 0, .4); [a("dots", pop(r_(), 480 + 60 * i, .05), t + .32 * (i + 1), -27, .3, .3) for i in range(3)]; a("GAVEL", hit(r_(), 140, .22, .9, 1.6), e["44"] - .10, -17, .1, .5)
    t = c["45"]; whip(t, -24); k = 0
    while t + .13 + .263 * k < t + .60: step(t + .13 + .263 * k, -23, -.2 + .1 * k, 1.0); k += 1
    a("sparrows", G.bird_chirps(.8, r_(), 6), t + .02, -30, -.5, .4); a("!", pop(r_(), 520, .09), t + .64, -19.5, 0, .25); a("!", ding(r_(), 2349, .6), t + .66, -21, .1, .4); shine(t + .80, 3520, -23, .4)
    t = c["46"]; tw = W(18, 3); a("page", paper_(r_(), .22), t + .02, -22, 0, .1); a("finger", bp(r_().standard_normal(ns(.26)), 1200, 4500, 1) * np.hanning(ns(.26)), tw - .13, -25, 0, .1); a("red pen", squeak(r_(), 900, 1300, .20) * .5 + marker(r_(), .20), tw + .31, -20.5, -.1, .1); a("red pen", squeak(r_(), 1300, 950, .22) * .5 + marker(r_(), .22), tw + .53, -20.5, .1, .1)
    t = c["47"]; a("DIME", G.clink(r_(), 2600, .10), t + .34, -17, .1, .2); a("DIME", ding(r_(), 3136, .5), t + .37, -20, .1, .3); a("DIME", ratchet(r_(), 4, .14), t + .44, -22, .1, .15)
    t = c["48"]; click(t + .10, -19.5, .2); a("dial tone", (np.sin(TAU * 350 * tt(.7)) + np.sin(TAU * 440 * tt(.7))) * .5, t + .22, -31, .3, .05); a("he leans in", squeak(r_(), 430, 520, .12), t + .58, -27, 0, .15); a("money comes", flutter(END - t - 1.0, r_(), 40), t + 1.0, -24, .2, .1); a("he looks left", squeak(r_(), 520, 420, .14), END - .40, -27, 0, .15)
    out = b.x + 0.55 * convolve_st(b.w, make_ir(0.55, 8, pre=0.008))[:, : b.x.shape[1]]; n0 = ns(END); tail = out[:, n0:n0 + ns(0.6)].copy(); out[:, : tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out[:, :n0], b.log          # what still rings at the end rings on at the start


if __name__ == "__main__":
    import json, time
    q = time.time(); x, log = build(); write_wav("/home/claude/jet/bnk/audio/sfx.wav", x * 0.5, 24); json.dump(log, open("/home/claude/jet/bnk/audio/sfx_log.json", "w")); print("sounds", len(log), "%.1f s" % (time.time() - q), "peak %.2f" % np.abs(x).max())
