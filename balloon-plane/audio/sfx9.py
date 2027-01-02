"""Every sound on screen in the balloon plane film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/wing"]
import plan                                                               # this film's pictures first; the older sounds read them from here too
sys.path.append("/home/claude/jet/sub/audio")
from sfx5 import *
import sfx3 as S3

END = plan.END; N = ns(END + 1.5); R = rng(9101); r_ = lambda: rng(int(R.integers(1 << 30))); S3.r_ = r_
c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
SNAP = W(12, 3) + .03; CAN = W(12, 6); CRACK = c["30"]; FRI = W(11, 16); WAKE = c["36"] + .72; HITF = c["40"] + .24; CLINK = W(18, 4) - .02; BLOOM = W(3, 19)
flat = lambda x: x[0] if np.ndim(x) == 2 else x


def windy(d, r, lo=260, hi=1500, rate=2.4):
    """Air rushing past."""
    n_ = ns(d); o = []
    for ch in range(2): g = smooth_noise(n_, r, rate); o.append(shape(colored(n_, r, 0.8), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (lo * (hi / lo) ** (0.5 + 0.35 * np.interp(T, np.arange(n_) / SR, g)))[None, :]) / 0.85) ** 2), 1024, 256))
    return fades(np.stack(o), 0.04, 0.08)


def swell(d, r, peak=0.5, lo=70, hi=1700, foam=0.6):
    """One big wave that goes by: deep water, then hissing foam."""
    n_ = ns(d); t = np.arange(n_) / SR / d; o = []
    for ch in range(2): w = np.exp(-((t - peak) / 0.26) ** 2); f = np.exp(-((t - peak - 0.14) / 0.22) ** 2); o.append(lp(colored(n_, r, 1.5), lo * 3, 2) * 1.6 * w + bp(colored(n_, r, 1.0), lo, hi, 1) * w * (0.75 + 0.25 * smooth_noise(n_, r, 9)) + hp(colored(n_, r, 0.4), 2200, 1) * f * foam * 0.4)
    return fades(np.stack(o), 0.03, 0.06)


def thunder(r, d=1.6, near=1.0):
    """A crack, then the rumble rolls away."""
    n_ = ns(d); t = np.arange(n_) / SR; o = []
    for ch in range(2): g = np.clip(0.55 + 0.6 * smooth_noise(n_, r, 7), 0.05, 2) * np.exp(-t / (0.42 * d)); o.append(np.tanh(lp(colored(n_, r, 1.6), 190, 2) * 3.2 * g + bp(colored(n_, r, 0.8), 200, 3800, 1) * 1.6 * near * np.exp(-t / 0.055) * (0.6 + 0.4 * np.sign(np.sin(TAU * 43 * t)))))
    return fades(np.stack(o), 0.001, 0.25)


def shiphorn(r, d=0.6, f=92):
    t = tt(d); return fades(np.tanh(sum(np.sin(TAU * f * k * t * (1 + 0.0009 * k)) / k ** 0.75 for k in range(1, 14)) * 0.45) + 0.03 * bp(r.standard_normal(len(t)), 300, 1800, 1), 0.03, 0.10)


def slam(r, d=1.7, a=1.0):
    """A thousand tons of ship land flat on the water."""
    y = np.zeros((2, ns(d))); t = tt(d); x = hit(r, 34, min(d, 1.3), 1.7, 1.3); y[:, :len(x)] += x * a; s = hit(r, 150, 0.35, 0.5, 2.2); y[:, :len(s)] += 0.8 * s; g = G.splash_big(r); g = np.stack([g] * 2) if np.ndim(g) == 1 else g; m = min(y.shape[1], g.shape[1]); y[:, :m] += 0.9 * g[:, :m]
    for ch in range(2): y[ch] += bp(r.standard_normal(len(t)), 300, 6000, 1) * (0.5 * np.exp(-t / 0.20) + 0.16 * np.exp(-((t - 0.65) / 0.35) ** 2))
    return fades(np.tanh(y), 0.0, 0.2)


def tear(r, d=0.6, f0=1500, f1=4200):
    """Scissors glide through wrapping paper."""
    n_ = ns(d); t = np.arange(n_) / SR; o = []
    for ch in range(2): g = 0.55 + 0.45 * np.abs(np.sin(TAU * 31 * t + 0.6 * smooth_noise(n_, r, 6))); o.append(shape(r.standard_normal(n_), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (f0 * (f1 / f0) ** (T / d))[None, :]) / 0.75) ** 2), 512, 128)[:n_] * g)
    return fades(np.stack(o), 0.02, 0.05)


def latch(r):
    """The little sign on a toilet door turns to red."""
    y = np.zeros(ns(0.4)); place_(y, metal(r, 1250, 0.10, 0.02, 1.4), 0.0); place_(y, metal(r, 820, 0.16, 0.03, 1.6), 0.07); return y


def crash_(r):
    """Through a tin roof."""
    y = np.zeros(ns(1.3)); place_(y, hit(r, 58, 0.8, 1.2, 1.5), 0.0); place_(y, metal(r, 240, 0.9, 0.20, 1.5) * 0.9, 0.0); place_(y, metal(r, 410, 0.7, 0.14, 1.2) * 0.7, 0.03); place_(y, G.rattle(0.9, r, 36, None, heavy=True)[: ns(0.9)] * 0.7, 0.06); return y


def winch(d, r, f0=48, f1=70):
    """The motor that lifts or lowers a bridge, with its chain."""
    return np.stack([fades(engine(d, r, f0, f1, 1.0, 0.5, 4)[0] if np.ndim(engine(0.2, r, f0, f1, 1.0, 0.5, 4)) == 2 else engine(d, r, f0, f1, 1.0, 0.5, 4), 0.05, 0.05)] * 2)


def gush(d, r, peak=0.3, a=1.0):
    """Water pours over the edge of something that goes under."""
    n_ = ns(d); t = np.arange(n_) / SR / d; o = []
    for ch in range(2): w = np.minimum(1, t / peak) * np.minimum(1, (1 - t) / (1 - peak)) ** 1.2; o.append((lp(colored(n_, r, 1.3), 500, 1) * 1.1 + bp(colored(n_, r, 0.6), 500, 5200, 1) * (0.7 + 0.3 * smooth_noise(n_, r, 13))) * w * a)
    return fades(np.stack(o), 0.02, 0.05)


def prop(d, r, f0=96, f1=None, a=1.0):
    """Two propellers, slightly out of step, and the engines behind them."""
    o = [engine(d, r, f0 * k, (f1 or f0) * k, .9, .6, 6) for k in (1.0, 1.013)]; o = [q[0] if np.ndim(q) == 2 else q for q in o]; m = min(len(q) for q in o); x = .5 * np.stack([o[0][:m] + .6 * o[1][:m], .6 * o[0][:m] + o[1][:m]]); return fades(x * a, .04, .06)


def icecrack(r, big=1.0):
    """Ice breaks: a sharp snap, then many small bright pieces."""
    y = np.zeros(ns(.9)); place_(y, hit(r, 210 / big, .18, .8, 2.2), 0); place_(y, metal(r, 1900, .25, .03, 1.5) * .6, 0); [place_(y, G.clink(r, 1400 + 2600 * r.random(), .06) * .5 * r.random(), .02 + .5 * r.random() ** 1.6) for _ in range(int(16 * big))]; return y


def frost(r, d=1.2):
    """Ice that grows: tiny ticks, more and more of them."""
    y = np.zeros(ns(d + .2)); [place_(y, G.clink(r, 2600 + 3200 * r.random(), .03) * (.25 + .5 * r.random()), d * r.random() ** .6) for _ in range(int(46 * d))]; return y


def blowerz(r, d=.34):
    """A paper party blower."""
    t = tt(d); f = 410 * (1 + .25 * np.minimum(1, t / .12)) * (1 + .02 * np.sin(TAU * 31 * t)); p = phase(f); x = np.tanh(2.2 * (np.sin(p) + .6 * np.sin(2 * p) + .4 * np.sin(3 * p))) * (.75 + .25 * np.sin(TAU * 46 * t)); return fades(bp(x, 300, 4200, 1), .012, .05)


def snap_(r):
    """Gloved hands that clap."""
    return bp(r.standard_normal(ns(.09)), 500, 3800, 1) * np.exp(-tt(.09) / .016)


def build():
    b = S3.Bus(); a = b.a
    def room(t0, t1, x, lv, fi=0.10, fo=0.10): a("room", fades(x(t1 - t0 + 0.08), fi, fo), t0, lv, 0, 0)
    def env(x, pts): return np.stack([gate(q, pts) for q in x]) if np.ndim(x) == 2 else gate(x, pts)
    whip = lambda t, l=-22: a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), t - 0.20, l)
    hum = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.10 * np.sin(TAU * 100 * tt(d)))
    sea = lambda d: two(lambda: bp(colored(ns(d), r_(), 1.1), 110, 1500, 1) * (0.60 + 0.40 * smooth_noise(ns(d), r_(), 0.7)))
    storm = lambda d: windy(d, r_(), 170, 900, 1.8) + 0.8 * two(lambda: bp(colored(ns(d), r_(), 1.1), 90, 1300, 1) * (0.55 + 0.45 * smooth_noise(ns(d), r_(), 1.1)))
    cabin = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.7), 300, 2) + 0.22 * np.sin(TAU * 58 * tt(d)) + 0.12 * lp(colored(ns(d), r_(), 1.0), 800, 1) * (0.5 + 0.5 * smooth_noise(ns(d), r_(), 1.0)))
    crowd = lambda d: sum((np.stack([lp(G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8), 2600, 1)] * 2) if np.ndim(G.babble(0.3, r_(), f, s)) == 1 else G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8)) for k, (f, s) in enumerate(((120, 1.0), (165, 1.05), (100, 0.94), (185, 1.08))))
    gulls = lambda t, l=-30, p=0.3: [a("gull", squeak(r_(), 1500, 1050, 0.17) + 0.4 * squeak(r_(), 3000, 2100, 0.17), t + q, l - k, p, 0.4) for k, q in enumerate((0, 0.24, 0.45))]
    bub = lambda d, l, t, p=0.0, rate=26, lo=260, hi=1300: a("bubbles", G.bubbles(d, r_(), rate, lo, hi), t, l, p, 0.3)
    scream = lambda d, b_, f, s=1.04, v="a": hmm(r_(), b_, [(0, v), (d * 0.5, "A"), (d, v)], f, d, s, 0.2)
    shine = lambda t, f=2637, l=-26, p=0.0: a("shine", ding(r_(), f, 0.8), t, l, p, 0.5)
    step = lambda t, l=-24, p=0.0, h=1.0: a("steps", tread(r_(), h), t, l, p, 0.2)
    gasp = lambda t, l=-25: a("gasp", env(two(lambda: bp(r_().standard_normal(ns(0.24)), 900, 5200, 1)), [(0, 0.1), (0.16, 1), (0.24, 0)]), t, l, 0, 0.1)
    hey = lambda t, d=0.7, l=-22, n=4: [a("men shout", hmm(r_(), f, [(0, "e"), (d * 0.6, "e"), (d, "o")], [(0, 1.0), (0.10, 1.35), (d, 0.95)], d, s, 0.3), t + 0.035 * i, l - 0.7 * i, p, 0.3) for i, (f, s, p) in enumerate(((150, 1.0, -0.4), (190, 1.06, 0.4), (125, 0.95, 0.1), (220, 1.1, -0.1), (170, 1.03, 0.3))[:n])]
    foil = lambda t, d, l=-22: a("water opens", swell(d, r_(), 0.45, 160, 2600, 0.9), t, l)
    # ---------------------------------------------------------- rooms: hangar with wind outside, village, flight, cockpit
    for k0, k1, l in (("01", "03", -37), ("08", "08", -38), ("40", "42", -37)): room(c[k0], e[k1], lambda d: windy(d, r_(), 180, 800, 1.4), l, .01 if k0 == "01" else .1, .01 if k1 == "42" else .1)
    for k0, k1, l in (("04", "05", -33), ("07", "07", -36), ("10", "11", -36), ("12", "13", -36), ("35", "39", -36)): room(c[k0], e[k1], lambda d: windy(d, r_(), 240, 1300, 1.6), l)
    for k0, k1, l in (("14", "16", -31), ("21", "26", -32), ("29", "31", -31), ("33", "34", -31)): room(c[k0], e[k1], lambda d: windy(d, r_(), 260, 1500, 2.2), l, .04, .05)
    for k0, k1, l in (("17", "20", -32), ("27", "28", -33), ("32", "32", -33)): room(c[k0], e[k1], cabin, l, .04, .05)
    for k0, k1, f0, f1, l in (("14", "16", 92, 98, -29), ("21", "21", 98, 98, -31), ("23", "23", 90, 88, -33), ("24", "24", 88, 80, -30), ("25", "26", 78, 54, -26), ("29", "31", 96, 102, -32), ("33", "33", 62, 58, -31), ("34", "34", 60, 38, -25)): a("propellers", prop(e[k1] - c[k0] + .05, r_(), f0, f1), c[k0], l, 0, .1)
    # ---------------------------------------------------------- 01-03 balloons, his boss with cold feet
    a("glue", squelch(r_(), .34, 230), .10, -23, .2, .1); a("glue", squelch(r_(), .30, 270), .62, -24, .2, .1); [a("balloon rubs", squeak(r_(), 620 + 90 * k, 1050 + 80 * k, .13), .46 + .17 * k, -24, .2, .2) for k in range(2)]; a("slurp", bp(r_().standard_normal(ns(.34)), 700, 2600, 1) * (.5 + .5 * np.sign(np.sin(TAU * 34 * tt(.34)))) * np.linspace(.3, 1, ns(.34)), 1.10, -27, -.3, .1); a("teeth chatter", two(lambda: np.zeros(ns(.01))), 0.0, -60); [a("teeth chatter", hit(r_(), 1500, .03, .3, 1.0), .22 + .06 * k, -31, -.3, .05) for k in range(6)]
    t = c["02"]; whip(t, -25); [a("trampoline", boing(r_(), 260 + 40 * k, 520 + 60 * k, .34), t + .10 + .44 * k, -23, -.3 + .2 * k, .2) for k in range(3)]; a("chirp", G.bird_chirps(.28, r_(), 8), t + .95, -24, .1, .3); shine(t + .45, 2637, -28, -.2); a("squeak", squeak(r_(), 500, 900, .12), t + 1.20, -26, .3, .1)
    t = c["03"]; whip(t); a("gust of the yell", G.whoosh(.9, r_(), .2, 180, 900, 1.0, .4), t, -27); a("steam", kettle(.8, r_()), t + .25, -28, .2, .2); a("party blower", blowerz(r_()), W(1, 1) + .34, -21, -.4, .3); a("splash of feet", G.bubbles(.3, r_(), 30, 300, 900), t + .1, -28, 0, .2)
    # ---------------------------------------------------------- 04-07 a mountain town without coffee
    t = c["04"]; a("fly in", G.whoosh(1.3, r_(), .4, 200, 1400, .9, .4), t, -24); [a("far bell", ding(r_(), 523, 1.8), t + .30 + .70 * k, -28, -.3, .7) for k in range(2)]; t = c["05"]; [a("snow crunch", crunch(r_(), .35)[: ns(.14)], t + .10 + .19 * k, -27, .5 * (-1) ** k, .1) for k in range(6)]
    t = c["06"]; whip(t, -25); a("last drop", G.bubbles(.08, r_(), 40, 900, 1900), t + .18, -25, 0, .2); a("PLINK", ding(r_(), 1568, .45), t + .57, -18, 0, .4); a("empty machine", air(.34, r_(), 1800, 7000), t + .66, -29, 0, .2)
    t = c["07"]; a("snore", snore(r_(), .55), t + .0, -24, .2, .2); a("down", slide(r_(), 900, 300, .46, .8), t + .16, -27, 0, .2); a("WHUMP", hit(r_(), 64, .5, 1.1, .6), t + .62, -15, 0, .2); a("WHUMP", crunch(r_(), .5), t + .62, -23, 0, .1)
    # ---------------------------------------------------------- 08-11 the youngest engineer, the cloud, asleep till spring
    t = c["08"]; a("gum grows", squeak(r_(), 240, 640, 1.30) * np.linspace(.3, 1, ns(1.30)), t + .15, -29, 0, .1); a("POP", pop(r_(), 330, .12), t + 1.52, -18, 0, .25); [a("tsk", hit(r_(), 2400, .03, .3, 1.0), t + .5 + .16 * k, -29, .5, .1) for k in range(3)]
    t = c["09"]; [step(t + .02 + .30 * k, -25, .3, .9) for k in range(4)]; a("THUNDER", thunder(r_(), 1.1), t + .48, -17, -.2, .4); a("sack", hit(r_(), 130, .2, .6, .8), t + .04, -28, .3, .1)
    t = c["10"]; a("snore", snore(r_(), .60), t + .02, -21, 0, .2); a("snore out", air(.4, r_(), 600, 2200), t + .62, -28, 0, .2); a("snore", snore(r_(), .55), t + 1.14, -22, 0, .2); t = BLOOM - .12; a("a flower", slide(r_(), 380, 1100, .26, 1.0, 0), t, -21, 0, .2); a("a flower", pop(r_(), 620, .09), t + .20, -19, 0, .25); a("bee", two(lambda: lp(np.sign(np.sin(TAU * 210 * tt(.7) + 2 * np.sin(TAU * 5 * tt(.7)))), 1500, 1)) * .5, c["11"] + .05, -31, .3, .1)
    # ---------------------------------------------------------- 12-13b the boss's normal plane, take-off
    t = c["12"]; whip(t, -24); shine(t + .55, 3136, -24, -.2); a("scarf", G.flag_flutter(1.0, r_()), t + .5, -28, .3, .1); a("proud hum", hmm(r_(), 120, [(0, "u"), (.3, "a")], [(0, 1.0), (.15, 1.2), (.3, .9)], .32, .97, .2), t + 1.5, -26, 0, .1); t = c["13"]; [a("strokes the wing", squeak(r_(), 900, 1400, .18), t + .12 + .36 * k, -26, -.2, .2) for k in range(2)]; shine(t + .80, 2637, -25, .2)
    t = c["13b"]; a("they take off", passby(.95, r_(), .62, 100, 1.2), t - .05, -15.5, 0, .2); a("they take off", G.whoosh(.8, r_(), .45, 200, 1800, 1.0, .3), t, -20, 0, .2)
    # ---------------------------------------------------------- 14-17 the cloud, something weird, big white chunks
    t = c["14"]; a("THUNDER", thunder(r_(), 1.5, .5), t + .10, -19, .2, .5); t = c["15"]; whip(t, -25); [a("tick", icecrack(r_(), .35), t + q, l, .4, .2) for q, l in ((.55, -27), (.92, -26), (1.22, -20), (1.52, -19))]; a("creak", G.creak(.6, r_(), 60, 110), t + .9, -27, .3, .3)
    t = c["16"]; whip(t, -23); [a("chunks", icecrack(r_(), 1.0), t + .04 + .30 * k, -16 - k, .3 * (-1) ** k, .25) for k in range(4)]; [a("they fall", G.whoosh(.3, r_(), .1, 500, 2000, .8, .1), t + .1 + .3 * k, -25, -.3 * (-1) ** k, .1) for k in range(3)]; a("bump", hit(r_(), 70, .3, .9, 1.0), t + .30, -18, 0, .2)
    t = c["17"]; [a("past the window", G.whoosh(.22, r_(), .09, 600, 2600, .8, .06), t + .08 + .21 * k, -24, (-.5, .5)[k % 2], .05) for k in range(7)]; a("bonk", hit(r_(), 240, .12, .5, 1.6), t + .62, -22, .4, .1); a("bonk", hit(r_(), 210, .12, .5, 1.6), t + 1.22, -23, -.4, .1)
    # ---------------------------------------------------------- 18-20 thrilled, falling APART
    t = c["18"]; [a("claps", snap_(r_()), t + 1.09 + .138 * k, -23, 0, .2) for k in range(5)]; a("giggle", ha(r_(), 170, 4, 6.0, 1.0, "i") if False else ha(r_(), 170, 4, 6.0, 1.0, "e"), t + .40, -27, 0, .15); shine(t + .70, 3136, -24, .1); t = c["19"]; a("gust of the yell", G.whoosh(.8, r_(), .2, 180, 900, 1.0, .4), t, -28); t = c["20"]; a("camera", metal(r_(), 1900, .07, .015, 1.5), t + .42, -20, 0, .1); a("camera", air(.12, r_(), 2600, 9000), t + .44, -23, 0, .1); a("camera", ratchet(r_(), 4, .14), t + .56, -27, 0, .1)
    # ---------------------------------------------------------- 21-22 not his plane: ICE
    t = c["21"]; a("gum grows", squeak(r_(), 240, 520, .9) * np.linspace(.3, 1, ns(.9)), t + .05, -30, 0, .1); shine(t + .55, 2637, -27, .2); shine(t + .95, 3136, -26, .3); a("chirp", G.bird_chirps(.25, r_(), 7), t + 1.15, -26, .4, .3); t = W(10, 1); a("it turns", shimmer_(r_(), .8), t - .1, -23, 0, .5); shine(t + .05, 3520, -20, .1); shine(t + .35, 4186, -24, -.2); a("it turns", G.whoosh(.9, r_(), .4, 300, 1500, .9, .3), c["22"], -24)
    # ---------------------------------------------------------- 23-26 ice grows, like a FRIDGE
    t = c["23"]; a("drops freeze", frost(r_(), 1.5), t + .02, -21, 0, .3); a("drops freeze", G.bubbles(1.2, r_(), 26, 900, 2400), t, -29, .2, .2); t = c["24"]; a("ice grows", frost(r_(), 1.7), t, -25, .3, .2); a("ice grows", G.creak(1.2, r_(), 50, 80), t + .4, -28, .3, .3)
    for k, (n0_, x) in enumerate(((1047, 0), (1397, .31), (1319, .78), (1047, .93), (1175, 1.24), (1319, 1.40), (1397, 1.55))): a("he whistles", slide(r_(), n0_ * .97, n0_, .22, .4, .012), c["24"] + x, -29, -.2, .25)
    t = c["25"]; a("it groans", G.creak(1.0, r_(), 34, 60), t, -21, 0, .3); [a("rattle", hit(r_(), 200, .06, .4, 1.3), t + .1 + .12 * k, -27, .2, .1) for k in range(8)]; gasp(t + .30, -26); t = c["26"]; a("a fridge", slide(r_(), 1500, 420, .85, .7), t + .06, -21, .1, .3); a("a fridge", G.whoosh(.9, r_(), .5, 260, 1500, 1.0, .2), t + .05, -20, .1, .1); a("fridge door", G.rattle(.30, r_(), 26), FRI, -23, .1, .15); a("gulp", hmm(r_(), 130, [(0, "u"), (.18, "o")], [(0, .8), (.09, 1.8), (.18, 1.5)], .2), FRI + .42, -23, -.1, .1)
    # ---------------------------------------------------------- 27-28 ice can't stretch, balloons can
    t = c["27"]; a("he pulls", G.creak(SNAP - t - .05, r_(), 90, 170), t + .05, -22, 0, .15); a("SNAP", icecrack(r_(), 1.1), SNAP, -13.5, 0, .25); a("SNAP", hit(r_(), 900, .07, .5, 2.0), SNAP, -17, 0, .1)
    t = c["28"]; a("ice creaks", frost(r_(), .6), t + .05, -25, .1, .2); a("gum grows", squeak(r_(), 220, 520, .70) * np.linspace(.3, 1, ns(.70)), t, -26, 0, .1); a("ice bursts", icecrack(r_(), 1.0), CAN, -15, 0, .25); a("gum bounces", boing(r_(), 190, 420, .4), CAN + .02, -19, 0, .2)
    # ---------------------------------------------------------- 29-31 they puff up. CRACK. It all falls off.
    t = c["29"]; a("they puff up", air(1.25, r_(), 900, 5200) * np.linspace(.3, 1, two(lambda: air(1.25, r_(), 900, 5200)).shape[-1])[None, :] if np.ndim(air(.1, r_(), 900, 5200)) == 2 else air(1.25, r_(), 900, 5200), t, -23, 0, .15); a("rubber stretches", squeak(r_(), 160, 420, 1.2) * np.linspace(.2, 1, ns(1.2)), t + .05, -23, 0, .15); [a("ice gives", icecrack(r_(), .5), t + .40 + .22 * k, -23 + k, .3 * (-1) ** k, .2) for k in range(4)]
    t = CRACK; a("CRACK", icecrack(r_(), 2.0), t, -10.5, 0, .35); a("CRACK", hit(r_(), 52, .9, 1.4, 1.8), t, -12, 0, .3); a("CRACK", thunder(r_(), .9, 1.0), t, -16, 0, .3); [a("pieces", icecrack(r_(), .9), t + .18 + .17 * k, -20 - .6 * k, .5 * (-1) ** k, .25) for k in range(8)]
    t = c["31"]; a("out into the sun", shimmer_(r_(), 1.0), t, -23, 0, .5); a("it falls off", G.whoosh(1.1, r_(), .4, 300, 2200, .9, .3), t, -22, .1, .1); [shine(t + q, f, -24, p) for q, f, p in ((.45, 2637, .3), (.62, 3136, -.3), (.80, 3520, .1))]
    # ---------------------------------------------------------- 32-34 his own wings, FATTER
    t = c["32"]; a("the grin goes", squeak(r_(), 1200, 420, .40), W(14, 2) + .20, -23, 0, .15); gasp(t + .80, -24); t = c["33"]; a("frozen stiff", frost(r_(), 1.0), t, -25, 0, .2); [a("eye moves", squeak(r_(), 1500, 1900, .06), t + .47 + .05 * k, -25, 0, .15) for k in range(2)]; a("tiny chirp", lp(G.bird_chirps(.16, r_(), 4), 1500, 2), t + .75, -25, 0, .3)
    t = c["34"]; a("FATTER", G.creak(1.3, r_(), 30, 56), t, -18, 0, .3); a("FATTER", squeak(r_(), 130, 330, 1.25) * np.linspace(.3, 1, ns(1.25)), t, -22, 0, .2); a("FATTER", frost(r_(), 1.2), t, -23, 0, .2); a("nooo", scream(1.0, 290, [(0, 1.0), (.2, 1.5), (1.0, 1.1)]), t + .20, -23, 0, .25); a("it sinks", slide(r_(), 700, 240, 1.2, .6), t + .1, -26, 0, .2)
    # ---------------------------------------------------------- 35-39 the coffee lands, the town wakes up, he comes down
    t = c["35"]; [a("parachutes", G.flag_flutter(.6, r_()), t + .25 * k, -26, .4 * (-1) ** k, .1) for k in range(3)]; a("coffee lands", hit(r_(), 72, .35, 1.0, .7), t + .765, -15, .1, .2); a("coffee lands", crunch(r_(), .5), t + .765, -21, .1, .1); a("coffee lands", hit(r_(), 80, .3, .8, .6), t + 1.16, -21, -.4, .2)
    t = c["36"]; a("sips", bp(r_().standard_normal(ns(.28)), 800, 2800, 1) * np.linspace(.3, 1, ns(.28)), t + .05, -25, 0, .1); [a("eyes open", pop(r_(), 800 + 200 * k, .05), t + .38 + .04 * k, -21, .15 * (-1) ** k, .15) for k in range(2)]; a("shakes", G.rattle(.3, r_(), 34), t + .42, -26, 0, .1); a("OUT HE COMES", hit(r_(), 60, .5, 1.2, 1.2), WAKE, -13.5, 0, .25); a("OUT HE COMES", G.splash_big(r_())[..., : ns(.5)] * np.linspace(1, 0, ns(.5)), WAKE, -20, 0, .15); hey(WAKE + .06, .65, -22, 5); a("bell", ding(r_(), 1047, 1.0), WAKE + .08, -25, .3, .5)
    t = c["37"]; a("they murmur", crowd(.5) * .8, t, -29, 0, .2); [gasp(t + .12 + .05 * k, -22 - k) for k in range(3)]; a("something falls", slide(r_(), 2000, 1500, .7, .4), t + .42, -25, 0, .4)
    t = c["38"]; d = c["39"] - t; a("he comes down", slide(r_(), 1700, 380, d - .06, .6), t, -18, 0, .35); a("he comes down", G.whoosh(d, r_(), d * .8, 240, 1700, 1.0, .2), t, -19, 0, .1); a("aaah", lp(scream(d - .1, 300, [(0, 1.5), (d - .1, .8)]), 1500, 2), t + .05, -20, 0, .35)
    a("far WHUMP", hit(r_(), 58, .6, 1.2, .5), c["38"] + 1.325, -17, .4, .45)
    t = c["39"]; whip(t, -24); a("cheers", G.hurrah(r_(), 170, 1.03), t + .05, -22, -.3, .3); a("cheers", G.hurrah(r_(), 240, 1.10), t + .18, -23, .3, .3); t = W(17, 4); [a("CLINK", ding(r_(), f, .5), t - .02 + .05 * k, -19 - k, p, .35) for k, (f, p) in enumerate(((1568, -.2), (1760, .2), (2093, 0)))]; a("steam", air(.7, r_(), 2200, 8000), t + .1, -29, 0, .2)
    # ---------------------------------------------------------- 40-42 through the roof, ICED, and round again
    t = c["40"]; a("THROUGH THE ROOF", crash_(r_()), t, -13, 0, .25); a("THROUGH THE ROOF", G.timber_tear(r_(), .5), t, -14, 0, .25); a("BOOM", hit(r_(), 40, .9, 1.5, 1.2), HITF, -11.5, 0, .3); a("BOOM", icecrack(r_(), 1.4), HITF, -15, 0, .3); [a("boards", hit(r_(), 300 + 60 * k, .1, .5, 1.5), HITF + .16 + .11 * k, -23, .4 * (-1) ** k, .15) for k in range(5)]
    t = c["41"]; [step(t + .02 + .2 * k, -24, .3, .9) for k in range(2)]; [a("eyes", squeak(r_(), 1400, 1800, .05), t + .12 + .04 * k, -26, -.2, .1) for k in range(2)]; a("ICED", ding(r_(), 2637, .7), CLINK, -16, 0, .45); [a("ice cubes", G.clink(r_(), 2100 + 400 * k, .06), CLINK + .03 + .06 * k, -20, .1, .3) for k in range(4)]; a("icy shiver", frost(r_(), .5), CLINK + .1, -27, -.2, .2)
    t = c["42"]; a("the ice melts", icecrack(r_(), .6), t + .02, -22, -.3, .2); a("warm water", G.bubbles(.8, r_(), 24, 260, 900), t + .10, -26, -.3, .2); [a("teeth chatter", hit(r_(), 1500, .03, .3, 1.0), t + .30 + .06 * k, -28, -.3, .05) for k in range(12)]; a("glue", squelch(r_(), .30, 250), t + .9, -25, .2, .1); a("gum grows", squeak(r_(), 260, 480, .6), t + .5, -31, .3, .1)
    out = b.x + 0.55 * convolve_st(b.w, make_ir(0.55, 8, pre=0.008))[:, : b.x.shape[1]]; n0 = ns(END); tail = out[:, n0:n0 + ns(0.6)].copy(); out[:, : tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out[:, :n0], b.log          # what still falls at the end falls on at the start


if __name__ == "__main__":
    import json, time
    q = time.time(); x, log = build(); write_wav("/home/claude/jet/wing/audio/sfx.wav", x * 0.5, 24); json.dump(log, open("/home/claude/jet/wing/audio/sfx_log.json", "w")); print("sounds", len(log), "%.1f s" % (time.time() - q), "peak %.2f" % np.abs(x).max())
