"""Every sound on screen in the ship film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/ship"]
import plan                                                               # this film's pictures first; the older sounds read them from here too
sys.path.append("/home/claude/jet/sub/audio")
from sfx5 import *
import sfx3 as S3

END = plan.END; N = ns(END + 1.5); R = rng(7203); r_ = lambda: rng(int(R.integers(1 << 30))); S3.r_ = r_
c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
HIT = lambda id, u: c[id] + u * (e[id] - c[id]); H23, H33, POOL = HIT("23", .32), HIT("33", .33), c["23b"] + .20; ROOF = c["34"] + .26; LAND = ROOF + .56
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
    # ---------------------------------------------------------- rooms
    for k0, k1 in (("01", "03b"), ("08", "10")): room(c[k0], e[k1], hum, -41, 0.02 if k0 == "01" else 0.1)
    for k0, k1, l in (("04", "06", -36), ("07", "07", -36), ("11", "13", -37), ("21", "21", -34), ("28", "28b", -36)): room(c[k0], e[k1], sea, l)
    for k0, k1, l in (("14", "14", -24), ("17", "17b", -27), ("20", "20", -28), ("22", "23", -24.5), ("24", "25b", -28), ("27", "27", -29), ("32", "33", -24)): room(c[k0], e[k1], storm, l, 0.05, 0.05)
    for k0, k1, l in (("15", "16", -31), ("18", "19b", -32), ("29", "31b", -33)): room(c[k0], e[k1], cabin, l)
    room(c["34"], END, hum, -41); gulls(c["04"] + 0.3, -31, 0.4); gulls(c["07"] + 0.4, -30, -0.4); gulls(c["12"] + 0.35, -31, 0.4); gulls(c["21"] + 0.3, -31, 0.4)
    # ---------------------------------------------------------- 01-02 he cuts the strip, the nose lands backwards
    a("crane", G.chain_groan(1.5, r_())[0] if np.ndim(G.chain_groan(0.3, r_())) == 2 else G.chain_groan(1.5, r_()), 0.02, -28, 0.3, 0.35); a("SNIP", snip(r_()), 0.50 - 0.18, -17, -0.1, 0.2); [a("the strip lands", paper_(r_(), 0.16), 0.62 + q, l, -0.1, 0.1) for q, l in ((0.10, -29), (0.46, -26))]; shine(0.66, 3136, -30, -0.1)
    a("the nose comes down", G.whoosh(0.75, r_(), 0.62, 160, 1100, 0.9, 0.05), c["02"] - 0.72, -24, 0.2); a("beep", np.sin(TAU * 880 * tt(0.11)) * np.hanning(ns(0.11)), 0.98, -33, 0.4, 0.4); a("beep", np.sin(TAU * 880 * tt(0.11)) * np.hanning(ns(0.11)), 1.32, -33, 0.4, 0.4)
    t = c["02"]; a("CLANG", hit(r_(), 48, 0.9, 1.4, 1.3), t + 0.01, -14, 0, 0.35); a("CLANG", metal(r_(), 172, 1.3, 0.34, 1.0), t + 0.01, -16.5, 0.1, 0.5); a("CLANG", metal(r_(), 391, 1.0, 0.22, 1.3), t + 0.02, -21, -0.1, 0.5); [a("sparks", G.clink(r_(), 3200 + 400 * i, 0.05), t + 0.08 + 0.06 * i, -30, 0.3, 0.3) for i in range(5)]
    a("gum grows", squeak(r_(), 260, 620, 0.80) * np.linspace(0.3, 1, ns(0.80)), t + 0.20, -31, -0.2); a("POP", pop(r_(), 380, 0.10), t + 1.05, -21, -0.2, 0.2)
    # ---------------------------------------------------------- 03-03b your PANTS
    t = c["03"]; whip(t); a("gust of the yell", G.whoosh(0.9, r_(), 0.2, 180, 900, 1.0, 0.4), t, -27); a("steam", kettle(0.7, r_()), t + 0.28, -30, 0.3, 0.2); [step(t + 0.03 + 0.19 * k, -25, 0.4, 1.3) for k in range(2)]
    t = c["03b"]; a("he looks down", slide(r_(), 760, 420, 0.20, 1.0, 0), t + 0.12, -27, -0.1, 0.2); a("pants", G.flag_flutter(0.22, r_()), t + 0.34, -29, -0.1, 0.1); a("shrug", pop(r_(), 520, 0.09), t + 0.97, -22, -0.1, 0.2)
    # ---------------------------------------------------------- 04-06 the rig
    t = c["04"]; whip(t, -23); hey(t + 0.10, 0.95, -24, 5); a("everybody at once", crowd(1.3), t + 0.10, -27, 0, 0.35)
    t = c["04b"]; [step(t + 0.02 + 0.095 * k, -26 - (k % 3), -0.4 + 0.1 * k, 0.8) for k in range(8)]; [a("legs crossed", squeak(r_(), 520 + 60 * k, 700 + 60 * k, 0.09), t + 0.12 + 0.21 * k, -29, 0.3 * (-1) ** k, 0.2) for k in range(3)]; a("knock knock", hit(r_(), 210, 0.12, 0.5, 1.2), t + 0.40, -25, -0.3, 0.2); a("knock knock", hit(r_(), 210, 0.12, 0.5, 1.2), t + 0.54, -25, -0.3, 0.2)
    t = c["05"]; a("he grabs it", hit(r_(), 190, 0.14, 0.6, 1.2), t + 0.24, -24, 0, 0.15); a("the roll rattles", G.rattle(0.22, r_(), 40), t + 0.36, -25, 0, 0.15); a("empty", reson(r_().standard_normal(ns(0.28)), 410, 14) * np.exp(-tt(0.28) / 0.07), t + 0.62, -23, 0, 0.35); a("the last scrap", paper_(r_(), 0.20), t + 0.70, -30, 0, 0.1)
    t = c["06"]; gasp(t + 0.02, -23); a("cricket", G.crickets(e["06"] - t, r_()), t, -31, 0.3, 0.3)
    # ---------------------------------------------------------- 07 the race
    t = c["07"]; whip(t); a("ship's horn", shiphorn(r_(), 0.55, 98), t + 0.05, -23, -0.3, 0.5); a("the other horn", shiphorn(r_(), 0.45, 131), t + 0.62, -25, 0.3, 0.5); [a("rolls land", pop(r_(), 210 + 25 * (k % 4), 0.07), t + 0.12 + 0.11 * k, -28, 0.3 * (-1) ** k, 0.15) for k in range(14)]
    # ---------------------------------------------------------- 08-10 the engineer, the poster, the pan
    t = c["08"]; whip(t, -24); a("gum grows", squeak(r_(), 240, 640, 1.15) * np.linspace(0.3, 1, ns(1.15)), t + 0.14, -31, 0, 0.1); [a("pat pat", hit(r_(), 240, 0.08, 0.5, 0.8), t + 0.13 + 0.263 * k, -27, -0.3, 0.1) for k in range(5)]; a("POP", pop(r_(), 330, 0.12), t + 1.35, -18.5, 0, 0.25)
    t = c["09"]; whip(t, -24); a("poster", paper_(r_(), 0.34), t + 0.05, -22, -0.1, 0.15); a("poster", zip_(r_(), 0.34, 60, 140), t + 0.06, -25, 0, 0.1); a("snaps open", hit(r_(), 260, 0.10, 0.4, 1.2), t + 0.40, -24, 0, 0.2); a("mean chuckle", ha(r_(), 150, 4, 5.0, 1.0, "a"), t + 0.62, -27, -0.4, 0.2)
    t = c["10"]; a("sizzle", sizzle(r_(), e["10"] - t), t, -26, 0.1, 0.15); a("he tosses it", metal(r_(), 520, 0.3, 0.06, 1.0), t + 0.55, -23, 0.1, 0.25); a("the egg turns", slide(r_(), 500, 1100, 0.34, 1.0, 0), t + 0.60, -29, 0.1, 0.3); a("the egg lands", splat(r_()), t + 1.36, -21, 0.1, 0.1); a("sizzle", sizzle(r_(), 0.4), t + 1.38, -22, 0.1, 0.1); a("happy hum", hmm(r_(), 150, [(0, "u"), (0.3, "o")], [(0, 1.0), (0.15, 1.3), (0.32, 1.1)], 0.34, 1.0, 0.2), t + 0.95, -28, 0.4, 0.2)
    # ---------------------------------------------------------- 11-13 the boss's ship, the best captain, the flag
    t = c["11"]; whip(t, -23); step(t + 0.08, -24, 0, 1.4); step(t + 0.30, -24, 0, 1.4); a("proud", ha(r_(), 165, 3, 5.4, 1.0, "a"), t + 0.40, -27, 0, 0.3); shine(t + 0.90, 2637, -24, 0.2); shine(t + 1.00, 3136, -26, 0.3)
    t = c["11b"]; [a("salute", G.whoosh(0.18, r_(), 0.08, 500, 2400, 0.8, 0.05), t + 0.10 + 0.05 * i, -25 - i, (0, -0.4, 0.4)[i]) for i in range(3)]; [a("heels", hit(r_(), 230, 0.10, 0.6, 1.8), t + 0.24 + 0.05 * i, -21 - i, (0, -0.4, 0.4)[i], 0.25) for i in range(3)]; shine(t + 0.50, 3520, -25)
    t = c["12"]; whip(t, -23); a("start flag", G.flag_flutter(0.45, r_()), t + 0.20, -22, 0.1, 0.2); a("start flag", G.whoosh(0.3, r_(), 0.12, 500, 2400, 0.8, 0.08), t + 0.18, -23, 0.1); a("ship's horn", shiphorn(r_(), 0.5, 98), t + 0.34, -23.5, 0, 0.5); a("the bow cuts", swell(1.0, r_(), 0.5, 120, 2000), t, -26)
    t = c["13"]; [a("rope", G.creak(0.17, r_(), 80 + 20 * k, 150 + 25 * k), t + 0.05 + 0.20 * k, -23.5, 0.1, 0.15) for k in range(3)]; a("chirp", G.bird_chirps(0.28, r_(), 7), t + 0.36, -26, 0.4, 0.3)
    # ---------------------------------------------------------- 14-16 the storm, the cup, the window
    t = c["14"]; a("THUNDER", thunder(r_(), 1.6), t + 0.06, -15, 0.1, 0.3); a("a wall of water", swell(1.45, r_(), 0.55, 60, 1300, 0.8), t - 0.05, -16.5, 0, 0.15); a("the hull groans", G.creak(0.8, r_(), 40, 75), t + 0.30, -25, 0, 0.4); a("wind howls", reson(r_().standard_normal(ns(1.25)), 620, 26) * np.sin(np.pi * tt(1.25) / 1.25), t, -29, -0.3, 0.4)
    t = c["15"]; whip(t, -24); a("the ship leans", G.creak(0.9, r_(), 55, 100), t + 0.02, -25, -0.2, 0.3); a("the cup slides", bp(r_().standard_normal(ns(0.54)), 1500, 6500, 1) * np.linspace(0.2, 1, ns(0.54)) ** 1.5, t + 0.09, -24.5, 0, 0.15); a("the cup slides", squeak(r_(), 900, 1700, 0.50) * np.linspace(0.2, 1, ns(0.50)), t + 0.11, -29, 0.1, 0.15); a("clink", G.clink(r_(), 1900, 0.16), t + 0.62, -19, 0.4, 0.25); a("coffee", splat(r_()), t + 0.66, -24, 0.4, 0.1); a("and back again", bp(r_().standard_normal(ns(0.48)), 1500, 6000, 1) * np.sin(np.pi * tt(0.48) / 0.48), t + 0.76, -28, 0.1, 0.15); gasp(t + 0.14, -27)
    t = c["16"]; [a("sleeve on glass", squeak(r_(), 900 + 260 * (k % 2), 1350 + 300 * (k % 2), 0.13), t + 0.07 + 0.165 * k, -22, -0.1 + 0.2 * (k % 2), 0.15) for k in range(4)]; a("rain on the glass", hp(r_().standard_normal(ns(1.2)), 3000) * (0.6 + 0.4 * smooth_noise(ns(1.2), r_(), 14)), t, -36); gasp(t + 0.80, -23); a("hm?", hmm(r_(), 140, [(0, "u"), (0.2, "u")], [(0, 0.9), (0.2, 1.5)], 0.22, 0.97, 0.2), t + 0.90, -25, -0.2, 0.15)
    # ---------------------------------------------------------- 17-17b the other way
    t = c["17"]; a("lightning", thunder(r_(), 1.7, 0.8), t + 0.02, -17.5, 0, 0.35); foil(t, 1.0, -21); t = c["17b"]; a("he slides past", swell(1.5, r_(), 0.45, 130, 2400, 0.9), t, -20, 0, 0.15); a("his engine", engine(1.4, r_(), 46, 42, 1.2, 0.6, 6), t, -28, 0, 0.1); a("friendly horn", shiphorn(r_(), 0.16, 196), t + 0.86, -23.5, 0.1, 0.4); a("friendly horn", shiphorn(r_(), 0.24, 196), t + 1.08, -23.5, 0.1, 0.4)
    # ---------------------------------------------------------- 18-19b the boss is thrilled
    t = c["18"]; a("the grin", squeak(r_(), 420, 1250, 0.42), t + 0.26, -25, 0, 0.15); shine(t + 0.86, 3136, -22, 0.1); a("he is so happy", ha(r_(), 175, 5, 5.4, 1.02, "a"), t + 0.98, -24, 0, 0.2); [step(t + 1.00 + 0.385 * k, -25, 0, 1.4) for k in range(3)]; a("far thunder", thunder(r_(), 1.3, 0.2), t + 1.25, -29, 0.3, 0.4)
    t = c["19"]; whip(t, -23); a("gust of the yell", G.whoosh(0.8, r_(), 0.2, 180, 900, 1.0, 0.4), t, -28); a("the captain giggles", ha(r_(), 230, 6, 6.2, 1.06, "e"), t + 0.30, -29, 0.5, 0.2)
    t = c["19b"]; [a("the whole crew laughs", ha(r_(), f, k, rt, s, v), t + q, l, p, 0.2) for f, k, rt, s, v, q, l, p in ((230, 6, 6.0, 1.06, "a", 0.05, -26, 0.3), (120, 5, 5.0, 0.96, "o", 0.14, -26, 0.5), (300, 6, 6.6, 1.14, "e", 0.22, -28, -0.4), (165, 5, 5.5, 1.0, "a", 0.60, -26, -0.2))]; a("they slap the table", hit(r_(), 150, 0.16, 0.7, 1.2), t + 0.42, -24, 0.4, 0.2)
    # ---------------------------------------------------------- 20-21 not lost. HOME.
    t = c["20"]; foil(t, 1.35, -22); [a("one roll left", bp(r_().standard_normal(ns(0.34)), 350, 1500, 1) * np.sin(np.pi * tt(0.34) / 0.34), t + 0.08 + 0.44 * k, -28, 0.4 * (-1) ** k, 0.1) for k in range(3)]; a("gum grows", squeak(r_(), 260, 600, 0.5) * np.linspace(0.3, 1, ns(0.5)), t + 0.78, -30, 0)
    t = c["21"]; whip(t, -23); hey(t + 0.10, 1.10, -23, 5); a("a hundred men cheer", G.hurrah(r_(), 150, 1.0), t + 0.10, -23, -0.3, 0.35); a("a hundred men cheer", G.hurrah(r_(), 190, 1.05), t + 0.25, -24, 0.3, 0.35); a("streamers", G.flag_flutter(1.0, r_()), t + 0.30, -28, 0.2, 0.2); [a("paper flies", G.whoosh(0.4, r_(), 0.15, 700, 3200, 0.7, 0.2), t + q, -27, p, 0.2) for q, p in ((0.2, -0.4), (0.6, 0.4), (1.0, 0))]
    # ---------------------------------------------------------- 22-23b climbs, belly-flops
    t = c["22"]; a("it climbs", swell(1.35, r_(), 0.6, 60, 1500, 0.8), t - 0.05, -18.5, 0, 0.15); a("engine works", engine(H23 - t - 0.2, r_(), 34, 46, 1.4, 1.0, 6), t, -25.5, 0, 0.1); a("the hull groans", G.creak(1.0, r_(), 42, 82), t + 0.15, -24, 0.1, 0.4); t = c["22b"]; a("higher", swell(1.3, r_(), 0.45, 80, 1800, 0.9), t, -19.5, 0, 0.15); a("lightning", thunder(r_(), 1.2, 0.7), t + 0.22, -20, 0.3, 0.35); a("the hull groans", G.creak(0.8, r_(), 60, 120), t + 0.30, -23.5, 0, 0.35)
    a("it falls", slide(r_(), 900, 260, H23 - c["23"] + 0.16, 0.8), c["23"] - 0.18, -22.5, 0, 0.3); a("BELLY FLOP", slam(r_(), 1.4), H23, -11.5, 0, 0.25); a("rivets", G.rattle(0.5, r_(), 34, None, heavy=True), H23 + 0.04, -20, 0.1, 0.25)
    t = c["23b"]; a("like this man", slide(r_(), 1500, 700, 0.19, 0.8), t, -24, 0, 0.3); a("SMACK", hit(r_(), 210, 0.24, 0.6, 2.4), POOL, -14, 0, 0.3); a("SMACK", G.splash_big(r_()) * 0.8, POOL, -18, 0, 0.25); a("ow", hmm(r_(), 210, [(0, "a"), (0.16, "u")], [(0, 1.4), (0.18, 0.8)], 0.20, 1.0, 0.2), POOL + 0.20, -23, 0, 0.3)
    t = c["24"]; a("it crawls", engine(1.1, r_(), 30, 27, 1.6, 1.0, 6), t, -23.5, 0, 0.1); a("water all over it", swell(1.2, r_(), 0.35, 70, 1300, 0.7), t, -22.5); gulls(t + 0.40, -24, 0.2)
    # ---------------------------------------------------------- 25-27 he glides, scissors, paper
    t = c["25"]; whip(t, -24); foil(t, 1.8, -21.5); t = c["25b"]; a("right through the wave", swell(1.35, r_(), 0.38, 150, 3200, 1.1), t - 0.05, -19, 0, 0.12); [a("clean", bp(r_().standard_normal(ns(1.0)), 2400, 7800, 1) * np.sin(np.pi * tt(1.0) / 1.0) ** 1.5, t + 0.12, -29, p, 0.1) for p in (-0.6, 0.6)]
    t = c["26"]; a("scissors glide", tear(r_(), 0.86), t + 0.01, -15.5, 0, 0.1); a("blades", squeak(r_(), 3400, 4300, 0.6) * np.sin(np.pi * tt(0.6) / 0.6), t + 0.10, -33, 0, 0.2); t = c["27"]; a("the sea is paper", tear(r_(), 1.0, 1100, 2600), t, -23, 0, 0.15); foil(t, 1.2, -21); a("SNIP", snip(r_()), e["27"] - 0.42, -21, 0.1, 0.2)
    # ---------------------------------------------------------- 28-28b finally
    t = c["28"]; whip(t, -23); hey(t + 0.06, 0.9, -23.5, 5); a("they cheer", G.hurrah(r_(), 160, 1.0), t + 0.10, -23, 0.3, 0.3); a("they clap", G.applause(1.3, r_(), 12), t + 0.02, -27, 0, 0.25); [step(t + 0.05 + 0.26 * k, -26, -0.2 - 0.05 * k, 1.0) for k in range(5)]
    sl = c["28b"] + 0.62; a("the door", squeak(r_(), 620, 980, 0.26), sl - 0.27, -24, -0.1, 0.2); a("SLAM", hit(r_(), 82, 0.45, 1.0, 1.6), sl, -14.5, 0, 0.3); a("SLAM", metal(r_(), 300, 0.4, 0.09, 1.2), sl, -20, 0, 0.3); a("taken", latch(r_()), sl + 0.10, -21, 0, 0.2); a("ahhh", hmm(r_(), 135, [(0, "a"), (0.45, "a")], [(0, 1.35), (0.5, 0.75)], 0.52, 1.0, 0.6), sl + 0.20, -24.5, -0.1, 0.5)
    # ---------------------------------------------------------- 29-31b the smallest door on board
    t = c["29"]; [step(t + 0.06 + 0.227 * k, -24, -0.2 + 0.05 * k, 1.4) for k in range(6)]; a("the ship leans", G.creak(0.8, r_(), 55, 95), t + 0.2, -29, 0.2, 0.3); a("newspaper", paper_(r_(), 0.16), t + 0.30, -29, 0, 0.1); a("door", squeak(r_(), 540, 760, 0.20), e["29"] - 0.24, -25, 0.1, 0.2)
    t = c["30"]; a("he sits down", hit(r_(), 105, 0.22, 0.8, 1.0), t + 0.42, -20, 0, 0.25); a("the seat", G.creak(0.26, r_(), 90, 140), t + 0.44, -24, 0, 0.2); a("newspaper", paper_(r_(), 0.34), t + 0.66, -23, 0, 0.1); a("ahhh", hmm(r_(), 120, [(0, "a"), (0.4, "o")], [(0, 1.3), (0.45, 0.8)], 0.46, 0.97, 0.5), t + 0.80, -26, 0, 0.3)
    t = c["31"]; a("newspaper", paper_(r_(), 0.12), t + 0.12, -28, 0, 0.1); a("something out there", ding(r_(), 1568, 0.9), t + 0.42, -26, 0.3, 0.5); a("hm?", hmm(r_(), 150, [(0, "u"), (0.2, "o")], [(0, 0.9), (0.22, 1.6)], 0.24, 0.97, 0.2), t + 0.50, -25, -0.2, 0.25); a("water outside", swell(1.2, r_(), 0.5, 90, 900, 0.4), t, -29, 0.4, 0.1)
    t = c["31b"]; a("drip", G.bubbles(0.10, r_(), 34, 700, 1900), t + 0.06, -25, 0.2, 0.5); a("the light goes", slide(r_(), 420, 160, 0.5, 1.0, 0), t + 0.06, -26, 0, 0.3); a("gulp", hmm(r_(), 130, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.8), (0.18, 1.5)], 0.2), t + 0.36, -20.5, 0, 0.15); a("the ship leans back", G.creak(0.7, r_(), 40, 120), t + 0.10, -21.5, 0, 0.35)
    # ---------------------------------------------------------- 32-33 the biggest belly flop
    t = c["32"]; a("the biggest wave", swell(1.15, r_(), 0.62, 45, 1500, 0.9), t - 0.05, -15.5, 0, 0.15); a("lightning", thunder(r_(), 1.1, 0.8), t + 0.10, -19, 0.2, 0.3); a("up", slide(r_(), 240, 760, 0.76, 1.2), t, -24, 0, 0.3); t = c["33"]; a("down", slide(r_(), 1500, 240, H33 - t + 0.02, 0.7), t - 0.02, -20, 0, 0.3)
    a("THE BIGGEST BELLY FLOP", slam(r_(), 1.9, 1.3), H33, -9.8, 0, 0.3); a("rivets", G.rattle(0.7, r_(), 40, None, heavy=True), H33 + 0.04, -18.5, 0.1, 0.25); a("through the deck", G.wood_crack(r_()), H33 + 0.04, -17.5, 0, 0.3); a("up he goes", scream(c["34"] - H33 + 0.10, 320, [(0, 0.9), (0.14, 1.5), (0.7, 1.35)]), H33 + 0.10, -17.5, 0.1, 0.35); a("up he goes", G.whoosh(0.6, r_(), 0.12, 300, 3000, 0.9, 0.4), H33 + 0.04, -20)
    # ---------------------------------------------------------- 34 through the roof, into picture one
    a("still flying", scream(0.25, 345, [(0, 1.45), (0.25, 1.6)]), c["34"] + 0.01, -22, 0.2, 0.4); a("THROUGH THE ROOF", crash_(r_()), ROOF, -12.5, 0.1, 0.25); a("aaah", scream(LAND - ROOF, 340, [(0, 1.55), (LAND - ROOF, 0.95)]), ROOF + 0.04, -19.5, 0.1, 0.3); [a("tin rains down", G.clink(r_(), f, 0.10), ROOF + q, -23, p, 0.3) for q, f, p in ((0.22, 900, -0.4), (0.33, 1400, 0.3), (0.46, 1100, 0.1), (0.62, 1800, -0.2))]
    a("he lands", hit(r_(), 74, 0.4, 1.0, 1.2), LAND, -16.5, 0.2, 0.25); a("the paper follows", G.flag_flutter(0.35, r_()), ROOF + 0.20, -25, 0, 0.2); a("the paper follows", paper_(r_(), 0.22), LAND + 0.02, -25, 0, 0.15)
    out = b.x + 0.55 * convolve_st(b.w, make_ir(0.55, 8, pre=0.008))[:, : b.x.shape[1]]; n0 = ns(END); tail = out[:, n0:n0 + ns(0.6)].copy(); out[:, : tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out[:, :n0], b.log          # what still falls at the end falls on at the start


if __name__ == "__main__":
    import json, time
    q = time.time(); x, log = build(); write_wav("/home/claude/jet/ship/audio/sfx.wav", x * 0.5, 24); json.dump(log, open("/home/claude/jet/ship/audio/sfx_log.json", "w")); print("sounds", len(log), "%.1f s" % (time.time() - q), "peak %.2f" % np.abs(x).max())
