"""Every sound on screen in the bridge film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/bridge"]
import plan                                                               # this film's pictures first; the older sounds read them from here too
sys.path.append("/home/claude/jet/sub/audio")
from sfx5 import *
import sfx3 as S3

END = plan.END; N = ns(END + 1.5); R = rng(8101); r_ = lambda: rng(int(R.integers(1 << 30))); S3.r_ = r_
c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
LAND = c["01"] + .74; MODEL = c["08"] + .40; BUB = c["17"] + .40; HATK = c["23"] + .47; BONK = W(15, 4) + .02; HIT = c["29"] + .30; TOOT = W(19, 2) - .05; BURST = c["37"] + .30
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
    # ---------------------------------------------------------- rooms: harbour, high wind, under water, courtyard
    under = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.8), 260, 2) + 0.10 * lp(colored(ns(d), r_(), 1.0), 900, 1) * (0.5 + 0.5 * smooth_noise(ns(d), r_(), 1.2)))
    yard = lambda d: two(lambda: bp(colored(ns(d), r_(), 1.2), 160, 1800, 1) * (0.7 + 0.3 * smooth_noise(ns(d), r_(), 0.9)))
    for k0, k1, l in (("01", "04", -35), ("05", "06", -33), ("07", "08", -37), ("09", "11", -32), ("13", "14", -36), ("15", "17", -35), ("19b", "19b", -37), ("22", "22", -35), ("28", "28b", -34), ("31", "36", -36)): room(c[k0], e[k1], sea, l, 0.02 if k0 == "01" else 0.1)
    for k0, k1, l in (("12", "12", -31), ("18", "19", -33), ("27b", "27b", -29), ("29", "30", -32)): room(c[k0], e[k1], lambda d: windy(d, r_(), 230, 1000, 1.6), l)
    for k0, k1, l in (("20", "21", -27), ("26", "26", -29)): room(c[k0], e[k1], under, l, 0.05, 0.05)
    room(c["22b"], e["24"], yard, -39); room(c["37"], END, sea, -35, 0.05, 0.01)
    for k, dt, p in (("03", 0.9, 0.4), ("05", 0.3, -0.4), ("06", 0.5, 0.3), ("11", 0.55, -0.3), ("13", 0.8, 0.4), ("18", 0.3, 0.4), ("28", 0.9, -0.4), ("31", 0.2, 0.3)): gulls(c[k] + dt, -31, p)
    # ---------------------------------------------------------- 01-02 he hangs, he drops, the bridge goes under
    a("aaah", scream(LAND - 0.10, 330, [(0, 1.5), (0.25, 1.45), (LAND - 0.1, 0.9)]), 0.06, -23, 0, 0.3); a("down", slide(r_(), 1100, 300, 0.42, 0.8), LAND - 0.44, -25, 0, 0.2); a("PLUNGE", hit(r_(), 52, 0.7, 1.2, 1.4), LAND, -14.5, 0, 0.3); a("PLUNGE", G.splash_big(r_()), LAND, -14, 0, 0.3); a("back into his own car", metal(r_(), 260, 0.4, 0.10, 1.2), LAND + 0.02, -23, 0, 0.2)
    a("the water closes", gush(1.9, r_(), 0.25), 0.30, -20, 0, 0.15); a("winch", winch(1.2, r_(), 62, 50), 0, -32, 0.2, 0.2); t = c["02"]; a("the road goes under", gush(1.66, r_(), 0.35), t, -19, 0, 0.15)
    bub(0.9, -23, t + 0.05, -0.3); bub(0.9, -22, t + 0.45, 0.2, 34, 180, 900); bub(0.5, -23, t + 1.16, 0.2, 40, 150, 700); a("helmet floats up", pop(r_(), 300, 0.09), t + 0.30, -26, 0, 0.2); a("flap", G.flag_flutter(0.24, r_()), t + 0.52, -27, 0.2, 0.1); a("chirp", G.bird_chirps(0.28, r_(), 8), t + 0.84, -24, 0.1, 0.3)
    # ---------------------------------------------------------- 03-04 dripping boss, snorkel
    t = c["03"]; whip(t); a("gust of the yell", G.whoosh(0.9, r_(), 0.2, 180, 900, 1.0, 0.4), t, -27); a("steam", kettle(0.8, r_()), t + 0.34, -29, 0.3, 0.2); [a("squelch", squelch(r_(), 0.20, 220 + 30 * k), t + 0.05 + 0.33 * k, -25, 0.3, 0.1) for k in range(3)]; a("gum grows", squeak(r_(), 260, 620, 0.80) * np.linspace(0.3, 1, ns(0.80)), t + 0.25, -31, -0.3)
    t = c["04"]; a("the snorkel", pop(r_(), 420, 0.10), t + 0.30, -20, -0.1, 0.2); a("drip", G.bubbles(0.10, r_(), 34, 700, 1900), t + 0.12, -26, 0.3, 0.4); a("drip", G.bubbles(0.10, r_(), 34, 800, 2100), t + 0.66, -26, 0.3, 0.4); a("blub", G.bubbles(0.22, r_(), 40, 180, 600), t + 0.96, -23, 0.2, 0.2); shine(t + 0.52, 2637, -27, -0.2)
    # ---------------------------------------------------------- 05-06 the tallest ship in the world
    t = c["05b"]; a("she comes", swell(1.6, r_(), 0.5, 80, 1700, 0.8), t, -20, 0, 0.2); a("sails", G.flag_flutter(0.9, r_()), t + 0.1, -27, 0.2, 0.2); a("rigging", G.creak(0.9, r_(), 42, 78), t + 0.35, -26, -0.1, 0.4); a("ship's bell", ding(r_(), 988, 1.2), t + 0.04, -26, 0.2, 0.5)
    t = c["06"]; whip(t, -22); a("a ring", slide(r_(), 420, 900, 0.16, 1.0, 0), W(2, 11) - 0.02, -24, -0.2, 0.2); a("a ring", slide(r_(), 480, 1000, 0.16, 1.0, 0), W(2, 11) + 0.24, -24, 0.2, 0.2)
    # ---------------------------------------------------------- 07-08 swim rings, the model
    t = c["07"]; a("gum grows", squeak(r_(), 240, 640, 1.15) * np.linspace(0.3, 1, ns(1.15)), t + 0.14, -30, 0, 0.1); a("POP", pop(r_(), 330, 0.12), t + 1.35, -19, 0, 0.25); [a("rubber duck", squeak(r_(), 980, 1500, 0.09), t + 0.25 + 0.37 * k, -28, -0.4, 0.15) for k in range(3)]; a("blub", G.bubbles(0.25, r_(), 34, 220, 800), t + 0.80, -28, 0.3, 0.2)
    t = c["08"]; a("model ship slides", bp(r_().standard_normal(ns(0.36)), 700, 3400, 1) * np.linspace(0.3, 1, ns(0.36)), t + 0.02, -26, 0, 0.1); a("CRACK", G.wood_crack(r_()), MODEL, -18, 0, 0.2); a("CRACK", hit(r_(), 240, 0.12, 0.6, 1.8), MODEL, -18, 0, 0.2); a("the model falls", G.rattle(0.40, r_(), 40), MODEL + 0.30, -23, 0.2, 0.15); a("mean chuckle", ha(r_(), 150, 3, 5.4, 1.0, "a"), MODEL + 0.20, -27, -0.3, 0.2)
    # ---------------------------------------------------------- 09-10 swimming to work
    for k in range(6): a("a stroke", G.splash_big(r_())[..., : ns(0.34)] * np.linspace(1, 0, ns(0.34)), c["09"] + 0.10 + 0.38 * k, -24 - (k % 2), 0.35 * (-1) ** k, 0.15)
    bub(0.5, -26, c["09"] + 0.5, -0.3); t = c["10"]; [a("tick tock", hit(r_(), 900 + 300 * (k % 2), 0.05, 0.3, 1.0), t + 0.30 + 0.15 * k, -25, -0.1, 0.15) for k in range(3)]; gasp(t + 0.44, -24)
    # ---------------------------------------------------------- 11-12 the boss's bridge goes up
    t = c["11"]; whip(t, -23); a("motor", winch(1.95, r_(), 44, 88), t, -23.5, 0.3, 0.3); a("chain", ratchet(r_(), 20, 1.85), t + 0.05, -25, 0.3, 0.3); a("iron groans", G.creak(0.9, r_(), 38, 70), t + 0.5, -27, 0.2, 0.4); t = c["12"]; a("it locks", hit(r_(), 92, 0.35, 1.0, 1.4), t + 0.02, -18, 0, 0.3); a("it locks", metal(r_(), 330, 0.5, 0.11, 1.2), t + 0.02, -22, 0, 0.35); shine(t + 0.28, 3136, -22, 0.1); [a("church bell", ding(r_(), 523, 1.6), t + 0.55 + 0.5 * k, -29, -0.5, 0.6) for k in range(2)]
    # ---------------------------------------------------------- 13-14 the ship, the coffee
    t = c["13"]; whip(t, -23); a("a shadow", swell(1.5, r_(), 0.5, 60, 900, 0.5), t, -20, 0, 0.2); a("rigging", G.creak(0.9, r_(), 40, 70), t + 0.3, -25, 0.2, 0.4); gasp(t + 0.62, -25); t = c["14"]; pour = bp(r_().standard_normal(ns(1.5)), 500, 2600, 1) * (0.7 + 0.3 * smooth_noise(ns(1.5), r_(), 18)); a("he pours", pour, t + 0.02, -27, 0, 0.1); a("the cup fills", reson(r_().standard_normal(ns(0.44)), 520, 12) * np.linspace(0.3, 1, ns(0.44)), t + 0.02, -28, 0, 0.1); bub(1.1, -25, t + 0.46, 0, 30, 400, 1500); a("it runs over", splat(r_()), t + 0.95, -26, 0, 0.1)
    # ---------------------------------------------------------- 15-17 gone
    t = c["15"]; [step(t + 0.05 + 0.25 * k, -24, 0.3, 0.9) for k in range(4)]; a("blink", ding(r_(), 1760, 0.35), W(6, 3) + 0.02, -25, 0, 0.3); a("blink", ding(r_(), 1760, 0.35), W(6, 3) + 0.32, -28, 0, 0.3); t = c["16"]; a("whoa", hmm(r_(), 200, [(0, "o"), (0.3, "a")], [(0, 1.0), (0.15, 1.5), (0.35, 1.0)], 0.36, 1.03, 0.3), t + 0.34, -25, 0, 0.2); [a("gravel", G.clink(r_(), 1500 + 300 * k, 0.05), t + 0.06 + 0.05 * k, -29, -0.2, 0.1) for k in range(5)]; [a("plop", G.bubbles(0.08, r_(), 40, 500, 1300), t + 0.36 + 0.10 * k, -27, -0.3, 0.3) for k in range(2)]
    t = c["16b"]; [a("his hand finds air", G.whoosh(0.16, r_(), 0.07, 500, 2200, 0.8, 0.05), t + 0.05 + 0.208 * k, -23, -0.2, 0.05) for k in range(4)]; bub(0.30, -23, c["17"] + 0.03, 0, 24, 220, 500); a("one bubble", pop(r_(), 520, 0.11), BUB, -14.5, 0, 0.35)
    # ---------------------------------------------------------- 18-19b the boss is thrilled
    t = c["18"]; a("telescope", ratchet(r_(), 5, 0.22), t + 0.04, -23, -0.2, 0.15); a("the grin", squeak(r_(), 420, 1250, 0.36), t + 0.46, -25, 0, 0.15); t = c["18b"]; [step(t + 0.72 + 0.20 * k, -25, 0, 1.2) for k in range(3)]; a("snap", metal(r_(), 900, 0.15, 0.03, 1.2), t + 0.12, -25, 0.2, 0.2)
    t = c["19"]; a("gust of the yell", G.whoosh(0.8, r_(), 0.2, 180, 900, 1.0, 0.4), t, -28)
    t = W(11, 5) + 0.42; [a("the whole terrace laughs", ha(r_(), f, k, rt, s, v), t + q, l, p, 0.25) for f, k, rt, s, v, q, l, p in ((230, 4, 6.4, 1.06, "a", 0.0, -24, 0.3), (120, 3, 5.4, 0.96, "o", 0.05, -24, -0.4), (300, 4, 6.8, 1.14, "e", 0.10, -26, 0.5), (165, 3, 5.6, 1.0, "a", 0.12, -25, -0.1))]
    # ---------------------------------------------------------- 20-21 under water: ducking
    t = c["20"]; a("under we go", G.splash_big(r_()) * 0.9, t - 0.06, -18, 0, 0.2); a("under we go", lp(G.whoosh(0.9, r_(), 0.25, 120, 700, 1.0, 0.5), 700, 2), t, -18, 0, 0.3); bub(1.3, -21, t + 0.05, 0, 30, 200, 1100); t = c["21"]; a("the keel passes", lp(flat(swell(1.1, r_(), 0.45, 40, 420, 0.0)), 420, 2), t, -17, 0, 0.3); [a("the fish duck", slide(r_(), 900 + 120 * k, 380 + 50 * k, 0.16, 1.0, 0), W(13, 1) + 0.02 + 0.07 * k, -24, -0.3 + 0.3 * k, 0.3) for k in range(3)]; bub(0.5, -23, W(13, 1) + 0.15, 0.1, 36, 240, 900)
    # ---------------------------------------------------------- 22-24 the doorway
    t = c["22"]; [a("a yellow line", marker(r_(), 0.15), t + 0.30 + 0.11 * k, -22, -0.3 + 0.3 * k, 0.1) for k in range(3)]; t = c["22b"]; whip(t, -25); [step(t + 0.05 + 0.285 * k, -24, 0, 0.6) for k in range(6)]; shine(t + 1.10, 2637, -27, 0.1)
    t = c["23"]; [step(t + 0.02 + 0.31 * k, -23, 0, 1.1) for k in range(3)]; a("his hat", hit(r_(), 300, 0.12, 0.5, 1.6), HATK, -18, 0, 0.2); a("his hat", G.whoosh(0.3, r_(), 0.1, 500, 2400, 0.8, 0.1), HATK + 0.03, -24, 0.2, 0.1)
    t = c["24"]; [step(t + 0.02 + 0.25 * k, -21 + k, 0, 1.6) for k in range(3)]; a("BONK", hit(r_(), 128, 0.4, 1.3, 1.6), BONK, -12, 0, 0.3); a("BONK", reson(r_().standard_normal(ns(0.5)), 290, 30) * np.exp(-tt(0.5) / 0.10), BONK, -15, 0, 0.35); a("BONK", boing(r_(), 260, 150, 0.5), BONK + 0.04, -21, 0, 0.3); a("plaster", G.rattle(0.30, r_(), 30), BONK + 0.12, -26, 0.1, 0.1); [a("little stars", ding(r_(), 2093 + 260 * (k % 3), 0.3), BONK + 0.14 + 0.11 * k, -27, 0.3 * (-1) ** k, 0.4) for k in range(5)]
    # ---------------------------------------------------------- 26-27b to the bottom, nothing but sky
    t = c["26"]; a("it sinks", lp(flat(winch(0.84 * 1.5, r_(), 60, 38)), 800, 1), t, -22, 0, 0.2); bub(1.2, -22, t + 0.05, 0, 34, 220, 1300); a("it touches down", hit(r_(), 46, 0.5, 1.2, 0.4), t + 1.24, -16, 0, 0.3)
    t = c["27"]; a("up the mast", G.whoosh(1.35, r_(), 1.0, 300, 2600, 0.9, 0.3), t, -21, 0, 0.2); a("sails", G.flag_flutter(1.1, r_()), t + 0.1, -27, 0.3, 0.2); a("rigging", G.creak(0.8, r_(), 44, 80), t + 0.2, -28, -0.3, 0.3); t = c["27b"]; a("the pennant", G.flag_flutter(0.7, r_()), t, -25, 0.1, 0.1); a("chirp", G.bird_chirps(0.3, r_(), 8), t + 0.16, -22, 0, 0.3)
    # ---------------------------------------------------------- 28-28b right over his
    t = c["28"]; whip(t, -23); hey(t + 0.10, 1.10, -23.5, 5); a("the town cheers", G.hurrah(r_(), 170, 1.03), t + 0.10, -23, -0.3, 0.35); a("the town cheers", G.hurrah(r_(), 230, 1.10), t + 0.25, -24, 0.3, 0.35); a("they clap", G.applause(1.5, r_(), 22), t + 0.1, -27, 0, 0.3); a("confetti", pop(r_(), 480, 0.1), t + 0.05, -22, 0.2, 0.2); t = c["28b"]; a("she slides over it", swell(1.7, r_(), 0.5, 90, 2200, 0.9), t, -18.5, 0, 0.15); bub(0.9, -26, t + 0.4, 0, 22, 240, 900)
    # ---------------------------------------------------------- 29-30 CRUNCH, stuck
    t = c["29"]; whip(t, -24); a("CRUNCH", crunch(r_(), 1.0), HIT, -12, 0, 0.3); a("CRUNCH", G.timber_tear(r_(), 0.7), HIT, -14, 0, 0.3); a("CRUNCH", hit(r_(), 44, 0.8, 1.4, 1.2), HIT, -13, 0, 0.3); a("CRUNCH", metal(r_(), 210, 0.9, 0.22, 1.2), HIT + 0.01, -18, 0.1, 0.4); a("whoa", scream(0.34, 300, [(0, 0.9), (0.14, 1.5), (0.34, 1.35)]), HIT + 0.10, -20, -0.2, 0.3)
    t = c["30"]; a("iron groans", G.creak(1.1, r_(), 30, 52), t, -19, 0.1, 0.4); a("ropes", G.chain_groan(1.0, r_())[0] if np.ndim(G.chain_groan(0.3, r_())) == 2 else G.chain_groan(1.0, r_()), t + 0.05, -25, -0.2, 0.3); [a("legs in the air", G.whoosh(0.12, r_(), 0.05, 600, 2400, 0.8, 0.04), t + 0.10 + 0.21 * k, -26, 0.3, 0.05) for k in range(5)]; [a("splinters", G.clink(r_(), 1200 + 250 * k, 0.07), t + 0.3 + 0.17 * k, -27, 0.3 * (-1) ** k, 0.3) for k in range(4)]
    # ---------------------------------------------------------- 31-32 his new car
    t = c["31"]; a("his new car", engine(1.55, r_(), 70, 36, 1.4, 0.8, 4), t, -22, 0.2, 0.1); a("brakes", squeak(r_(), 1500, 1250, 0.24), t + 1.40, -25, 0, 0.2); a("honk", honk(r_(), 0.11, 392), t + 0.52, -23, 0.2, 0.3); a("honk", honk(r_(), 0.16, 392), t + 0.68, -23, 0.2, 0.3); shine(t + 1.62, 3136, -23, -0.1); [a("drips", G.bubbles(0.08, r_(), 30, 700, 1800), t + 0.3 + 0.31 * k, -29, 0.3 * (-1) ** k, 0.4) for k in range(5)]
    t = c["32"]; a("tape measure", zip_(r_(), 0.72, 50, 130), t + 0.16, -21, 0.1, 0.1); a("plip", pop(r_(), 380, 0.09), t + 0.78, -20, 0.1, 0.35); a("hm", hmm(r_(), 120, [(0, "u"), (0.25, "u")], [(0, 1.1), (0.25, 0.85)], 0.28, 0.97, 0.2), t + 1.06, -24, 0, 0.1); [a("scribble", marker(r_(), 0.12), t + 1.34 + 0.13 * k, -27, 0, 0.1) for k in range(2)]
    # ---------------------------------------------------------- 33-36 TOOOT, the gate, the lever
    a("TOOOT", shiphorn(r_(), 1.05, 98), TOOT, -15, -0.3, 0.55); a("TOOOT", shiphorn(r_(), 1.05, 147), TOOT, -19, -0.3, 0.55); a("gulp", hmm(r_(), 130, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.8), (0.18, 1.5)], 0.2), TOOT + 0.52, -21, 0.1, 0.15)
    t = c["34"]; [a("warning bell", ding(r_(), (1319, 1047)[k % 2], 0.34), t + 0.02 + 0.155 * k, -22, 0.2, 0.25) for k in range(9) if t + 0.02 + 0.155 * k < c["37"]]; a("the gate falls", G.creak(0.34, r_(), 90, 60), t + 0.06, -24, -0.1, 0.2); a("the gate falls", hit(r_(), 170, 0.2, 0.7, 1.4), t + 0.44, -19, -0.1, 0.25)
    t = c["35"]; a("car door", hit(r_(), 120, 0.2, 0.9, 1.3), t + 0.06, -17.5, 0, 0.15); [a("rattle rattle", hit(r_(), 260, 0.06, 0.4, 1.4), t + 0.34 + 0.085 * k, -23, 0, 0.1) for k in range(4)]; a("nooo", scream(0.34, 250, [(0, 1.0), (0.34, 1.4)], 1.0, "o"), t + 0.38, -24, 0, 0.1)
    t = c["36"]; a("LEVER", ratchet(r_(), 9, 0.42), t + 0.12, -15, 0.1, 0.2); a("LEVER", hit(r_(), 110, 0.3, 1.0, 1.8), t + 0.52, -14, 0.1, 0.25); a("LEVER", metal(r_(), 430, 0.4, 0.08, 1.3), t + 0.52, -19, 0.1, 0.3)
    # ---------------------------------------------------------- 37 the road drops, he goes out through the roof, into picture one
    t = c["37"]; a("the road drops", hit(r_(), 40, 0.8, 1.4, 1.0), t + 0.04, -13.5, 0, 0.3); a("the road drops", gush(1.45, r_(), 0.25), t + 0.10, -17, 0, 0.15); a("winch", winch(1.45, r_(), 90, 62), t, -28, 0.2, 0.2); a("THROUGH THE ROOF", crash_(r_()), BURST, -12.5, 0, 0.25); a("THROUGH THE ROOF", pop(r_(), 210, 0.14), BURST, -15, 0, 0.25)
    a("up he goes", slide(r_(), 420, 1500, 0.46, 0.9), BURST + 0.02, -22, 0, 0.3); a("up he goes", scream(END - BURST - 0.04, 300, [(0, 1.0), (0.18, 1.55), (END - BURST - 0.04, 1.5)]), BURST + 0.06, -19, 0, 0.35); [a("bits of roof", G.clink(r_(), f, 0.09), BURST + q, -25, p, 0.3) for q, f, p in ((0.30, 900, -0.3), (0.46, 1300, 0.3), (0.62, 1050, 0.0))]; [a("legs in the air", G.whoosh(0.12, r_(), 0.05, 600, 2400, 0.8, 0.04), BURST + 0.40 + 0.17 * k, -27, 0, 0.05) for k in range(4)]
    out = b.x + 0.55 * convolve_st(b.w, make_ir(0.55, 8, pre=0.008))[:, : b.x.shape[1]]; n0 = ns(END); tail = out[:, n0:n0 + ns(0.6)].copy(); out[:, : tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out[:, :n0], b.log          # what still falls at the end falls on at the start


if __name__ == "__main__":
    import json, time
    q = time.time(); x, log = build(); write_wav("/home/claude/jet/bridge/audio/sfx.wav", x * 0.5, 24); json.dump(log, open("/home/claude/jet/bridge/audio/sfx_log.json", "w")); print("sounds", len(log), "%.1f s" % (time.time() - q), "peak %.2f" % np.abs(x).max())
