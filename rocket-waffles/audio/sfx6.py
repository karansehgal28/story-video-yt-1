"""Every sound on screen in the rocket film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/rkt"]
import plan                                                               # this film's pictures first; the older sounds read them from here too
import motion6 as MO
sys.path.append("/home/claude/jet/sub/audio")
from sfx5 import *
import sfx3 as S3

END = plan.END; N = ns(END + 1.5); R = rng(6101); r_ = lambda: rng(int(R.integers(1 << 30))); S3.r_ = r_
c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
flat = lambda x: x[0] if np.ndim(x) == 2 else x


def rocket(d, r, a=1.0, crackle=1.0):
    """A rocket engine: a deep torn roar with loud crackles."""
    o = []
    for ch in range(2):
        n_ = ns(d); b_ = lp(colored(n_, r, 1.4), 170, 2) * 1.9; m = bp(colored(n_, r, 0.8), 140, 2400, 1) * (0.70 + 0.30 * smooth_noise(n_, r, 27)); k = bp(np.maximum(0, colored(n_, r, 0.5) - 1.45), 200, 5200, 1) * 2.4 * crackle; o.append(np.tanh((b_ + m + k) * 0.9 * a))
    return np.stack(o)


def windy(d, r, lo=260, hi=1500, rate=2.4):
    """Air rushing past."""
    n_ = ns(d); o = []
    for ch in range(2): g = smooth_noise(n_, r, rate); o.append(shape(colored(n_, r, 0.8), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (lo * (hi / lo) ** (0.5 + 0.35 * np.interp(T, np.arange(n_) / SR, g)))[None, :]) / 0.85) ** 2), 1024, 256))
    return fades(np.stack(o), 0.04, 0.08)


def sheet_(r, d=0.9, f=70):
    """A steel plate that bends in the wind: stage thunder."""
    n_ = ns(d); t = np.arange(n_) / SR; w = np.sin(TAU * 7.5 * t + 1.5 * np.sin(TAU * 1.3 * t)); y = sum(np.sin(phase(f * k * (1 + 0.10 * w)) + k) / k ** 0.55 for k in (1, 1.52, 2.31, 3.4, 4.9, 6.7, 9.1)); return fades(np.tanh(y * 0.5) * (0.55 + 0.45 * w) + bp(r.standard_normal(n_), 400, 3000, 1) * 0.12, 0.02, 0.10)


def shutter(r):
    """Camera: two clicks and the flash bulb."""
    y = np.zeros(ns(0.30)); place_(y, G.clink(r, 2400, 0.04), 0.0); place_(y, G.clink(r, 1900, 0.04), 0.045); place_(y, hp(r.standard_normal(ns(0.16)), 2500) * np.exp(-tt(0.16) / 0.035) * 0.35, 0.01); return y


def chaching(r):
    y = np.zeros(ns(1.0)); place_(y, G.rattle(0.12, r, 60)[: ns(0.12)], 0.0); place_(y, metal(r, 380, 0.2, 0.04, 1.4) * 0.7, 0.10); place_(y, ding(r, 2637, 0.8), 0.14); place_(y, ding(r, 3322, 0.7) * 0.7, 0.16); return y


def toaster(r):
    """Clack, and the little bell: breakfast is ready."""
    y = np.zeros(ns(1.1)); place_(y, metal(r, 460, 0.25, 0.05, 1.6), 0.0); place_(y, G.rattle(0.10, r, 70)[: ns(0.10)] * 0.5, 0.02); place_(y, ding(r, 2217, 1.0) * 1.2, 0.03); return y


def smash(r):
    """A plate that breaks."""
    y = np.zeros(ns(0.8)); place_(y, hp(r.standard_normal(ns(0.10)), 1800) * np.exp(-tt(0.10) / 0.018), 0.0)
    for i in range(16): place_(y, G.clink(r, float(r.uniform(1800, 5200)), 0.10) * r.uniform(0.3, 1), float(r.uniform(0, 0.42)) ** 1.3)
    return y


def crash_(r):
    """Through a tin roof."""
    y = np.zeros(ns(1.3)); place_(y, hit(r, 58, 0.8, 1.2, 1.5), 0.0); place_(y, metal(r, 240, 0.9, 0.20, 1.5) * 0.9, 0.0); place_(y, metal(r, 410, 0.7, 0.14, 1.2) * 0.7, 0.03); place_(y, G.rattle(0.9, r, 36, None, heavy=True)[: ns(0.9)] * 0.7, 0.06); return y


def build():
    b = S3.Bus(); a = b.a
    def room(t0, t1, x, lv, fi=0.10, fo=0.10): a("room", fades(x(t1 - t0 + 0.08), fi, fo), t0, lv, 0, 0)
    def env(x, pts): return np.stack([gate(q, pts) for q in x]) if np.ndim(x) == 2 else gate(x, pts)
    whip = lambda t, l=-21.5: a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), t - 0.20, l)
    hum = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.10 * np.sin(TAU * 120 * tt(d)))
    sea = lambda d: two(lambda: bp(colored(ns(d), r_(), 1.1), 110, 1500, 1) * (0.60 + 0.40 * smooth_noise(ns(d), r_(), 0.7)))
    deep_ = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.7), 240, 2) + 0.25 * reson(colored(ns(d), r_(), 1.0), 96, 7) * (0.7 + 0.3 * smooth_noise(ns(d), r_(), 1.2)))
    crowd = lambda d: sum((np.stack([lp(G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8), 2600, 1)] * 2) if np.ndim(G.babble(0.3, r_(), f, s)) == 1 else G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8)) for k, (f, s) in enumerate(((120, 1.0), (205, 1.12), (150, 1.04), (235, 1.18))))
    gulls = lambda t, l=-30, p=0.3: [a("gull", squeak(r_(), 1500, 1050, 0.17) + 0.4 * squeak(r_(), 3000, 2100, 0.17), t + q, l - k, p, 0.4) for k, q in enumerate((0, 0.24, 0.45))]
    bub = lambda d, l, t, p=0.0, rate=26, lo=260, hi=1300: a("bubbles", G.bubbles(d, r_(), rate, lo, hi), t, l, p, 0.3)
    scream = lambda d, b_, f, s=1.04, v="a": hmm(r_(), b_, [(0, v), (d * 0.5, "A"), (d, v)], f, d, s, 0.2)
    shine = lambda t, f=2637, l=-26, p=0.0: a("shine", ding(r_(), f, 0.8), t, l, p, 0.5)
    wrench = lambda t, f=960, p=-0.1: (a("wrench", metal(r_(), f, 0.33, 0.07, 1.2), t, -21, p, 0.22), a("ratchet", ratchet(r_(), 5, 0.18), t + 0.09, -25.5, p, 0.15))
    step = lambda t, l=-24, p=0.0, h=1.0: a("steps", tread(r_(), h), t, l, p, 0.2)
    # ---------------------------------------------------------- rooms
    for k0, k1 in (("01", "06"), ("08", "09"), ("13", "19"), ("23", "24")): room(c[k0], e[k1], hum, -41, 0.02 if k0 == "01" else 0.1)
    for k0, k1, l in (("07", "07", -37), ("10", "10", -36), ("12", "12", -36), ("20", "21b", -40), ("25", "25", -38), ("27", "27", -37), ("38", "39", -37), ("41", "42", -35), ("43", "46", -37), ("46b", "49", -39)): room(c[k0], e[k1], sea, l)
    room(c["11"], e["11"], deep_, -31); room(c["28"], e["31b"], hum, -36); room(c["26"], e["26"], lambda d: two(lambda: lp(colored(ns(d), r_(), 1.8), 130, 2)), -33); room(c["50"], END, hum, -41)
    gulls(c["07"] + 0.35, -31, -0.4); gulls(c["12"] + 0.2, -32, 0.4); gulls(c["43"] + 0.25, -32, -0.4); gulls(c["21"] + 0.2, -34, 0.4)
    # ---------------------------------------------------------- 01-02b four waffles, one ribbon
    for t in (0.02, 0.24, 0.87): wrench(t, 900)
    a("nut falls", G.clink(r_(), 2600, 0.12), 0.62, -26, 0.2, 0.3); a("chirp", G.bird_chirps(0.35, r_(), 6), 0.42, -28, -0.3, 0.3); shine(0.20, 2093, -27, -0.3); shine(0.62, 2637, -27, 0.3)
    t = c["02"]; a("hop", G.whoosh(0.25, r_(), 0.1, 300, 1300, 0.8, 0.08), t, -27); [step(t + q, -22, 0, 1.2) for q in (0.50, 1.02)]; [shine(t + 0.10 + 0.20 * i, f, -25.5, p) for i, (f, p) in enumerate(((2093, -0.4), (2349, 0.4), (2637, 0.4), (3136, -0.4)))]
    t = c["02b"]; a("ribbon", squeak(r_(), 500, 1100, 0.14), t + 0.04, -25, 0.3, 0.2); a("ribbon", pop(r_(), 620, 0.09), t + 0.14, -23, 0.3, 0.25); a("tag", paper_(r_(), 0.14), t + 0.32, -28, 0.3, 0.1); [step(t + 0.20 + 0.26 * k, -30 + 0.8 * k, -0.5, 1.4) for k in range(5)]
    # ---------------------------------------------------------- 03-06 the boss and his pen
    t = c["03"]; [step(t + 0.04 + 0.208 * k, -21, -0.4 + 0.12 * k, 1.5) for k in range(4)]; a("brakes", squeak(r_(), 1500, 2100, 0.13), t + 0.72, -24, 0.1, 0.3); a("gasp", env(two(lambda: bp(r_().standard_normal(ns(0.24)), 900, 5200, 1)), [(0, 0.1), (0.16, 1), (0.24, 0)]), t + 0.76, -25, 0, 0.1); a("papers land", hit(r_(), 160, 0.2, 0.6, 1.6), t + 1.20, -22, -0.1, 0.2); a("papers land", paper_(r_(), 0.18), t + 1.20, -24, -0.1, 0.2)
    t = c["04"]; sn_ = W(1, 9); a("teeth", G.creak(sn_ - t, r_(), 70, 210), t + 0.02, -21.5, 0, 0.1); a("teeth", squeak(r_(), 900, 1600, max(0.1, sn_ - t - 0.2)) * np.linspace(0.2, 1, ns(max(0.1, sn_ - t - 0.2))), t + 0.2, -28, 0, 0.1); a("SNAP", flat(G.wood_crack(r_())), sn_ - 0.005, -14.5, 0, 0.2); a("SNAP", snip(r_())[ns(0.25):], sn_, -20, 0, 0.2); a("ink", splat(r_()), sn_ + 0.02, -18, 0, 0.15); a("ink", G.bubbles(0.35, r_(), 60, 400, 1800), sn_ + 0.05, -22, 0, 0.15)
    [a("half a pen", G.clink(r_(), f, 0.09), sn_ + q, -24, p, 0.3) for q, f, p in ((0.46, 1900, -0.4), (0.54, 2300, 0.4), (0.62, 2000, -0.3))]; [a("drip", G.bubbles(0.10, r_(), 34, 700, 1900), sn_ + 0.30 + 0.17 * k, -27, 0.2, 0.2) for k in range(3)]
    t = c["05"]; whip(t, -22); a("steam", kettle(0.95, r_()), t + 0.30, -26, 0, 0.2); a("gust of the yell", G.whoosh(0.9, r_(), 0.2, 180, 900, 1.0, 0.4), t, -27); t = c["06"]; a("both halves", G.whoosh(0.3, r_(), 0.12, 500, 2400, 0.8, 0.08), t - 0.02, -24); a("gust of the yell", G.whoosh(0.8, r_(), 0.2, 180, 900, 1.0, 0.4), t, -26); a("toaster", toaster(r_()), W(2, 5) + 0.60, -17, 0.15, 0.3); a("gum grows", squeak(r_(), 240, 420, 0.7), t + 0.1, -31, 0.4)
    # ---------------------------------------------------------- 07-09 the first rocket that can land on a ship
    t = c["07"]; whip(t); a("everybody smiles", ha(r_(), 200, 4, 5.4, 1.05, "a"), t + 0.45, -28, -0.2, 0.3); a("far horn", honk(r_(), 0.5, 98), t + 0.30, -31, 0.2, 0.6)
    t = c["08"]; a("he makes the noise himself", env(bp(r_().standard_normal(ns(0.75)), 300, 2200, 1) * (0.6 + 0.4 * np.sin(TAU * 27 * tt(0.75))), [(0, 0.3), (0.5, 1), (0.75, 0.2)]), t + 0.12, -23.5, -0.1, 0.1); a("toy lands", G.clink(r_(), 1200, 0.10), t + 0.86, -19, 0.1, 0.25); a("toy lands", G.clink(r_(), 1500, 0.08), t + 0.98, -24, 0.1, 0.25); shine(t + 0.90, 3136, -25); a("proud", ha(r_(), 160, 3, 5.6, 1.0, "a"), t + 1.0, -27, -0.2, 0.2)
    t = c["09"]; whip(t); a("lens", G.whoosh(0.4, r_(), 0.2, 500, 2400, 0.8, 0.1), t + 0.10, -24, 0.3); a("glass on paper", G.clink(r_(), 1900, 0.09), t + 0.48, -22, 0.2, 0.2); a("tiny ship", honk(r_(), 0.10, 780), t + 0.62, -25, 0.2, 0.3); a("tiny ship", honk(r_(), 0.22, 780), t + 0.76, -25, 0.2, 0.3); [a("tap tap", G.clink(r_(), 1500, 0.06), t + 1.02 + 0.14 * k, -25, 0, 0.2) for k in range(2)]
    # ---------------------------------------------------------- 10-12 dumping
    t = c["10"]; sp = t + 0.5 * (e["10"] - t); a("falls", slide(r_(), 1900, 420, sp - t, 0.8), t, -25, 0.3, 0.4); a("SPLASH", G.splash_big(r_()), sp, -15.5, 0.2, 0.35); a("SPLASH", env(two(lambda: bp(r_().standard_normal(ns(0.65)), 350, 5000, 1)), [(0, 1), (0.2, 0.8), (0.65, 0.1)]), sp, -20); a("boom under it", hit(r_(), 44, 0.8, 1.3, 0.4), sp, -19, 0.2, 0.3); a("tick", marker(r_(), 0.09), t + 0.64, -22, -0.2, 0.1); a("tick", marker(r_(), 0.10), t + 0.76, -21, -0.2, 0.1)
    t = c["11"]; bub(1.1, -21.5, t, 0, 46, 160, 1000); a("sinks past", lp(G.whoosh(1.0, r_(), 0.5, 100, 520, 1.1, 0.4), 800, 2), t, -21); a("hull groans", G.creak(0.8, r_(), 45, 80), t + 0.12, -24, 0.1, 0.5); a("others are down there", lp(metal(r_(), 180, 0.8, 0.22, 0.8), 1200, 2), t + 0.62, -25, 0.3, 0.6)
    t = c["12"]; a("SPLASH", G.splash_big(r_()) * 0.9, t + 0.08, -16.5, 0.2, 0.25); a("reel", ratchet(r_(), 9, 0.26), t + 0.18, -26, 0.1, 0.1); a("soaked", env(two(lambda: bp(r_().standard_normal(ns(0.4)), 500, 6000, 1)), [(0, 0.3), (0.06, 1), (0.4, 0)]), t + 0.58, -18.5); a("fish", splat(r_()), t + 0.63, -20, 0, 0.15); [a("flap", splat(r_()), t + 0.74 + 0.105 * k, -25, 0.1 * (-1) ** k, 0.15) for k in range(4)]
    # ---------------------------------------------------------- 13-17 the youngest engineer
    t = c["13"]; whip(t); a("he pops up", pop(r_(), 420, 0.10), t + 0.12, -21, 0.1, 0.2); a("he pops up", squeak(r_(), 420, 900, 0.12), t + 0.12, -27, 0.1, 0.2); shine(t + 0.42, 2637, -26, 0.1); [a("necks turn", squeak(r_(), 300 - 20 * i, 380 - 20 * i, 0.14), t + 0.56 + 0.13 * i, -30, (-0.4, -0.1, 0.4)[i], 0.2) for i in range(3)]; a("gum grows", squeak(r_(), 240, 640, 1.1) * np.linspace(0.3, 1, ns(1.1)), t + 0.78, -30, 0.1)
    t = c["14"]; whip(t, -23); a("the bill rolls out", zip_(r_(), 0.86, 40, 120), t + 0.10, -22, 0.1, 0.1); a("the bill rolls out", paper_(r_(), 0.86), t + 0.10, -23, 0.1, 0.15); a("mean chuckle", ha(r_(), 150, 4, 5.0, 1.0, "a"), t + 0.40, -27, -0.4, 0.2); a("it hits his boots", hit(r_(), 130, 0.2, 0.6, 1.0), t + 0.97, -23, 0.2, 0.2)
    t = c["15"]; [a("keys", G.clink(r_(), 1300 + 90 * (k % 3), 0.04), t + 0.03 + 0.055 * k, -26, 0.2, 0.1) for k in range(5)]; a("ka-ching", chaching(r_()), t + 0.28, -19.5, 0.2, 0.3); a("gulp", hmm(r_(), 150, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.7), (0.18, 1.5)], 0.2), t + 0.88, -25, -0.2)
    t = c["16"]; pp = c["17"] + 0.46; k = 0
    while t + 0.11 + 0.435 * k < pp - 0.05: q = t + 0.11 + 0.435 * k; a("he pulls", G.creak(0.26, r_(), 60 + 8 * k, 130 + 14 * k), q, -21.5, 0.1, 0.25); a("he pulls", hmm(r_(), 125 + 8 * k, [(0, "u"), (0.2, "e")], [(0, 0.8), (0.12, 1.3), (0.22, 0.9)], 0.24, 0.98, 0.4), q + 0.02, -25, -0.1, 0.15); k += 1
    a("gum", squeak(r_(), 260, 520, 0.9) * np.linspace(0.3, 1, ns(0.9)), t + 0.15, -31, 0.4); a("POP", pop(r_(), 300, 0.13), pp, -14.5, 0, 0.3); a("POP", hit(r_(), 110, 0.3, 0.8, 1.2), pp, -18, 0, 0.2); a("he flies", scream(0.42, 300, [(0, 1.0), (0.08, 1.6), (0.42, 0.8)]), pp + 0.05, -20.5, -0.2, 0.35); a("he lands", hit(r_(), 70, 0.5, 1.0, 1.2), pp + 0.56, -18, -0.3, 0.3); shine(pp + 0.20, 3136, -24, 0.2)
    # ---------------------------------------------------------- 18-19 smooth, the way it's always been done
    t = c["18"]; [a("polish", squeak(r_(), 1500 + 260 * (k % 2), 2100 + 300 * (k % 2), 0.13), t + 0.06 + 0.208 * k, -27, -0.3 + 0.07 * k, 0.3) for k in range(8)]; [shine(t + q, f, -25.5, p) for q, f, p in ((0.40, 2093, -0.2), (0.88, 2637, 0.2), (1.32, 3136, 0))]
    a("bird lands", G.bird_chirps(0.25, r_(), 5), t + 0.18, -28, 0.1, 0.3); a("bird slides off", squeak(r_(), 1700, 620, 0.55) * 1.0, t + 0.48, -23, 0.1, 0.35); a("bird slides off", slide(r_(), 1800, 500, 0.5, 1.0), t + 1.02, -26, 0.1, 0.4); a("bird on the floor", pop(r_(), 240, 0.08), t + 1.58, -22, 0, 0.3)
    t = c["19"]; [a("frame on the wall", hit(r_(), 190 + 30 * i, 0.16, 0.6, 1.4), t + 0.10 + 0.14 * i, -21, (-0.4, 0.3, 0.3)[i], 0.2) for i in range(3)]; [step(t + 0.60 + 0.06 * i, -27, -0.3 + 0.3 * i, 1.0) for i in range(3)]; a("photo", shutter(r_()), t + 0.84, -17.5, 0, 0.25); shine(t + 0.90, 3520, -28)
    # ---------------------------------------------------------- 20-24 fame
    t = c["20"]; whip(t); room(t, e["20"], crowd, -34); [a("photo", shutter(r_()), t + q - 0.02, -19.5, p, 0.25) for q, p in ((0.18, -0.6), (0.62, 0.6), (1.02, -0.1), (1.30, 0.4))]; a("cheering", G.hurrah(r_(), 200, 1.1), t + 0.10, -25, 0.3, 0.35); a("clapping", G.applause(1.5, r_(), 16), t + 0.02, -27, 0, 0.3); a("newspaper", paper_(r_(), 0.22), t + 0.10, -25, 0, 0.1)
    t = c["21"]; whip(t, -23); k = 0
    while t + 0.06 + 0.125 * k < e["21b"] - 0.25: a("chalk", marker(r_(), 0.08) * 0.6 + bp(r_().standard_normal(ns(0.08)), 1800, 5200, 1) * 0.5, t + 0.06 + 0.125 * k, -24.5 - (k % 3), 0.15 * (-1) ** k, 0.15); k += 1
    [a("full stop", G.clink(r_(), 1500, 0.05), e["21b"] - 0.20 + 0.09 * j, -22, 0, 0.2) for j in range(2)]
    t = c["22"]; a("TV on", G.clink(r_(), 1100, 0.06), t + 0.04, -21, 0.2, 0.1); a("TV on", slide(r_(), 9000, 13000, 0.2, 1.0, 0), t + 0.06, -36); [a("news", honk(r_(), 0.10, f), t + 0.02 + 0.09 * i, -26, 0, 0.2) for i, f in enumerate((784, 988, 1175))]
    [a("she can't stop laughing", peq(ha(r_(), f, k, 6.0, 1.14, "a"), 1500, 5, 1.0), t + q, l, 0, 0.12) for f, k, q, l in ((255, 7, 0.22, -22), (300, 4, 1.42, -23))]; a("neither can anybody else", ha(r_(), 140, 6, 5.2, 1.0, "o"), t + 0.45, -28, 0.5, 0.2); a("neither can anybody else", ha(r_(), 200, 6, 5.6, 1.08, "a"), t + 0.70, -28, -0.5, 0.2)
    t = c["23"]; a("crickets", G.crickets(e["23"] - t, r_()), t, -31, 0.2, 0.2); a("one cough", hmm(r_(), 125, [(0, "a"), (0.08, "o")], [(0, 1.2), (0.09, 0.7)], 0.10, 1.0, 0.8), t + 0.46, -24, 0.4, 0.5); a("one cough", hmm(r_(), 120, [(0, "a"), (0.08, "o")], [(0, 1.1), (0.09, 0.7)], 0.10, 1.0, 0.8), t + 0.62, -25, 0.4, 0.5); a("he puts his hand up", G.creak(0.30, r_(), 70, 120), t + 0.80, -26, 0.4, 0.3)
    t = c["24"]; sl = t + 0.34; a("arm", G.whoosh(0.3, r_(), 0.2, 400, 1700, 0.8, 0.05), t + 0.08, -24, 0.1); a("SLAP", hit(r_(), 170, 0.28, 0.9, 1.9), sl, -14.5, 0, 0.3); a("SLAP", metal(r_(), 210, 0.7, 0.16, 0.5), sl, -21, 0, 0.35); a("sticky", squelch(r_(), 0.24, 320), sl + 0.02, -21, 0, 0.1); [a("drip", G.bubbles(0.16, r_(), 26, 200, 600), sl + 0.30 + 0.26 * j, -31, 0.1, 0.25) for j in range(3)]
    # ---------------------------------------------------------- 25-27 the big day
    t = c["25"]; on = t + 0.10; d = e["25"] - on + 0.10; whip(t, -23); a("ignition", hit(r_(), 40, 1.0, 1.6, 1.0), on, -14, 0, 0.3); a("ROCKET", env(rocket(d, r_()), [(0, 0.35), (0.18, 1), (d - 0.1, 0.9), (d, 0.4)]), on, -13.5, 0, 0.12); a("cheering", G.hurrah(r_(), 210, 1.1), t + 0.40, -23.5, 0.4, 0.3); a("cheering", G.hurrah(r_(), 165, 1.0), t + 0.55, -24, -0.4, 0.3)
    t = c["26"]; a("lets go", hit(r_(), 62, 0.7, 1.2, 0.8), t + 0.03, -16.5, 0, 0.6); a("lets go", metal(r_(), 300, 0.7, 0.14, 1.0), t + 0.03, -21, 0, 0.6); [a("small jets", env(two(lambda: bp(r_().standard_normal(ns(0.34)), 700, 7000, 1)), [(0, 1), (0.28, 0.8), (0.34, 0)]), t + q, l, p, 0.3) for q, l, p in ((0.25, -21, 0.3), (0.74, -23, -0.3), (1.22, -24, 0.3))]; a("the nose flies on", env(rocket(1.0, r_(), 0.7, 0.4), [(0, 0), (0.15, 1), (1.0, 0)]), t + 0.36, -24, 0.3, 0.4); a("it turns round", lp(G.whoosh(1.3, r_(), 0.8, 120, 620, 1.0, 0.4), 1200, 2), t + 0.40, -21)
    t = c["27"]; a("something falls", slide(r_(), 1500, 520, 1.7, 0.9), t + 0.02, -28, 0.2, 0.5); a("something falls", windy(1.75, r_(), 120, 600, 3), t, -23, 0.2, 0.3); a("chair", G.clink(r_(), 700, 0.12), t + 0.58, -21, 0, 0.25); a("he jumps up", scream(0.34, 210, [(0, 1.0), (0.08, 1.7), (0.34, 1.3)], 1.0, "o"), t + 0.60, -23.5, 0, 0.3); a("everybody", crowd(0.9), t + 0.85, -29, 0, 0.3); [a("it breaks the sound", hit(r_(), 60, 0.5, 1.1, 0.8), t + q, -19, 0.2, 0.5) for q in (1.20, 1.34)]
    # ---------------------------------------------------------- 28-31b the control room
    for k in range(int((e["31b"] - c["28"]) / 0.47)): a("machines", np.sin(TAU * (1568, 1175, 1318)[k % 3] * tt(0.05)) * np.hanning(ns(0.05)), c["28"] + 0.10 + 0.47 * k, -33, 0.5 * (-1) ** k, 0.2)
    t = c["28"]; [a("tap the glass", G.clink(r_(), 1700, 0.06), t + 0.08 + 0.208 * k, -23.5, -0.3, 0.2) for k in range(4)]; a("all green", ding(r_(), 1568, 0.5), t + 0.62, -24, 0.2, 0.3); a("all green", ding(r_(), 2093, 0.6), t + 0.72, -24, 0.2, 0.3)
    t = c["29"]; [a("hands up", G.whoosh(0.22, r_(), 0.1, 500, 2200, 0.8, 0.05), t + 0.14 + 0.12 * i, -24, (-0.4, 0, 0.4)[i]) for i in range(3)]; [a("chair wheels", squeak(r_(), 620 + 60 * i, 800, 0.12), t + 0.24 + 0.12 * i, -27, (-0.4, 0, 0.4)[i], 0.2) for i in range(3)]; [a("not me", hmm(r_(), f, [(0, "e"), (0.11, "e")], [(0, 1.15), (0.13, 0.85)], 0.14, 1.0 + 0.05 * j, 0.3), t + 0.86 + 0.17 * j, -27, (-0.3, 0.3)[j], 0.2) for j, f in enumerate((220, 135))]
    t = c["30"]; [(a("he bounces", tread(r_(), 1.8), t + 0.294 * k + 0.02, -21, 0, 0.2), a("he bounces", squeak(r_(), 300, 460, 0.09), t + 0.294 * k + 0.05, -28, 0, 0.15)) for k in range(6)]; [(a("party popper", pop(r_(), 260, 0.12), t + q, -18.5, p, 0.3), a("party popper", paper_(r_(), 0.5), t + q + 0.05, -26, p, 0.2)) for q, p in ((0.10, -0.5), (0.55, 0.5))]; a("he is so happy", ha(r_(), 170, 7, 5.4, 1.02, "a"), t + 0.15, -23.5, -0.1, 0.25)
    t = c["31"]; a("fists on the desk", hit(r_(), 95, 0.3, 0.8, 1.2), t + 0.03, -20, 0, 0.25); a("things jump", G.rattle(0.3, r_(), 32), t + 0.05, -26, 0.2, 0.2); t = c["31b"]; a("arm", G.whoosh(0.25, r_(), 0.1, 500, 2200, 0.8, 0.05), t, -24, -0.2); [a("the line on the screen", np.sin(TAU * (500 + 700 * math.sin(math.pi * k / 11)) * tt(0.06)) * np.hanning(ns(0.06)), t + 0.27 + 0.115 * k, -28.5, 0.6 - 0.1 * k, 0.2) for k in range(12)]; a("wheeze", ha(r_(), 190, 4, 6.0, 1.04, "a"), t + 1.46, -25, 0.1, 0.2)
    # ---------------------------------------------------------- 32-37 falling, steering
    room(c["32"], e["36"], lambda d: windy(d, r_(), 200, 1300, 2.0), -26.5); t = c["32"]; a("falls past", G.whoosh(1.0, r_(), 0.35, 180, 1900, 1.0, 0.4), t - 0.08, -20); a("falls past", slide(r_(), 1200, 500, 1.25, 1.0), t + 0.05, -28, 0, 0.4)
    t = c["33"]; whip(t, -23); [a("he steers nothing", squeak(r_(), 700 + 120 * (k % 2), 900 + 120 * (k % 2), 0.12), t + 0.04 + 0.156 * k, -23.5, 0.2 * (-1) ** k, 0.2) for k in range(3)]; a("no wheel", pop(r_(), 520, 0.09), t + 0.52, -21, 0, 0.2); a("no wheel", hmm(r_(), 170, [(0, "a"), (0.2, "o")], [(0, 1.3), (0.25, 0.8)], 0.28, 1.0, 0.3), t + 0.66, -24, 0.1, 0.25)
    for i, k in enumerate(MO.FOLD): q = c["34"] + k + 0.10; a("CLACK", metal(r_(), 330 + 40 * i, 0.4, 0.09, 1.7), q, -16.5, (0.3, -0.3, 0.3, -0.3)[i], 0.3); a("CLACK", hit(r_(), 85 + 8 * i, 0.3, 1.0, 1.2), q, -18, (0.3, -0.3, 0.3, -0.3)[i], 0.2); a("motor", squeak(r_(), 260, 480, 0.09), q - 0.09, -26, 0, 0.1)
    t = c["35"]; a("waffle tilts", G.creak(0.24, r_(), 90, 200), t + 0.12, -22, 0, 0.2); a("waffle tilts", slide(r_(), 180, 330, 0.22, 1.0, 0), t + 0.13, -24, 0, 0.2); a("clunk", metal(r_(), 420, 0.2, 0.05, 1.2), t + 0.34, -22, 0, 0.2); a("air bends", G.whoosh(0.75, r_(), 0.35, 350, 2800, 0.8, 0.25), t + 0.16, -19.5, -0.2)
    t = c["36"]; a("wind pushes", G.whoosh(1.5, r_(), 0.55, 160, 1500, 1.0, 0.5), t + 0.02, -17.5, -0.1, 0.2); a("wind pushes", windy(1.7, r_(), 300, 2000, 5), t + 0.05, -21, 0.2, 0.2); a("it slides over", slide(r_(), 330, 620, 0.9, 1.0, 0.004), t + 0.20, -27, 0.2, 0.4)
    t = c["37"]; whip(t, -23); d = e["37"] - t; a("roadster", engine(d + 0.1, r_(), 92, 118, 1.2, 0.9, 6), t - 0.02, -20.5, 0.1, 0.08); a("wind on his hand", windy(d, r_(), 500, 3200, 8), t, -20, -0.3, 0.1); [a("hand goes up", G.whoosh(0.5, r_(), 0.25, 500, 2600, 0.7, 0.15), t + q, -21.5, -0.3) for q in (0.10, 0.88)]
    # ---------------------------------------------------------- 38-39 plate and waffle
    room(c["38"], e["39"], lambda d: windy(d, r_(), 260, 1700, 3.0), -27); t = c["38"]; a("gust", G.whoosh(1.1, r_(), 0.6, 200, 1900, 0.9, 0.3), t + 0.08, -19.5, -0.2, 0.15); a("steel plate", sheet_(r_(), 1.0, 66), t + 0.28, -18.5, 0, 0.25); [a("they hold on", hmm(r_(), f, [(0, "u"), (0.4, "e")], [(0, 0.9), (0.3, 1.4), (0.5, 1.5)], 0.5, s, 0.4), t + 0.62 + 0.05 * i, -26, p, 0.2) for i, (f, s, p) in enumerate(((130, 0.98, -0.3), (230, 1.14, 0.1), (110, 0.96, 0.4)))]; [a("boots slide", bp(r_().standard_normal(ns(0.14)), 500, 2800, 1) * np.sin(np.pi * tt(0.14) / 0.14), t + 0.55 + 0.17 * k, -25, 0.2, 0.1) for k in range(4)]
    t = c["38b"]; a("UP", G.whoosh(1.0, r_(), 0.22, 260, 2800, 0.9, 0.6), t - 0.06, -16.5, 0, 0.2); a("UP", sheet_(r_(), 0.7, 82), t, -20, 0, 0.3); [a("aaah", scream(0.95 - 0.1 * i, f, [(0, 1.1), (0.12, 1.55), (0.9, 0.95)], s), t + 0.03 + 0.07 * i, -21 - 0.6 * i, p, 0.45) for i, (f, s, p) in enumerate(((330, 1.16, -0.3), (190, 1.0, 0.1), (230, 1.05, 0.4)))]
    t = c["39"]; whip(t, -23); [step(t + 0.10 + 0.345 * k, -24, 0.3 - 0.15 * k, 1.0) for k in range(4)]; [a("wind through the holes", reson(r_().standard_normal(ns(1.2)), f, 24) * np.sin(np.pi * tt(1.2) / 1.2), t + 0.05, l, 0.2 * s, 0.3) for f, l, s in ((740, -29, -1), (988, -30, 1), (1245, -32, 0))]; a("far away", scream(0.7, 300, [(0, 1.3), (0.7, 0.9)], 1.1), t + 0.35, -33, 0.5, 0.7)
    # ---------------------------------------------------------- 41-43 the landing
    t = c["41"]; d = e["41"] - t; td = t + 0.93 * d; a("ROCKET", env(rocket(td - t + 0.12, r_()), [(0, 0.55), (0.6, 0.9), (td - t - 0.02, 1.0), (td - t + 0.12, 0)]), t - 0.05, -14.5, 0, 0.15); a("TOUCHDOWN", hit(r_(), 46, 0.9, 1.5, 0.8), td, -14.5, 0, 0.3); a("TOUCHDOWN", metal(r_(), 190, 0.9, 0.20, 1.0), td, -19, 0, 0.35); a("legs settle", G.creak(0.35, r_(), 60, 95), td + 0.10, -24, 0, 0.3)
    t = c["42"]; a("steam", env(two(lambda: bp(r_().standard_normal(ns(0.7)), 1200, 7000, 1)), [(0, 0.8), (0.7, 0.1)]), t, -26); a("bird", G.flag_flutter(0.34, r_()), t + 0.10, -26, 0.2, 0.2); a("bird", G.bird_chirps(0.25, r_(), 7), t + 0.46, -24, 0.2, 0.35); a("ship says thanks", honk(r_(), 0.55, 131), t + 0.12, -24, -0.2, 0.5)
    t = c["43"]; whip(t, -23); [a("folds the bill", paper_(r_(), 0.12), t + 0.04 + 0.13 * k, -23.5, 0.1, 0.1) for k in range(3)]; a("plane", G.whoosh(0.7, r_(), 0.12, 700, 3200, 0.7, 0.5), t + 0.58, -21, 0.2, 0.2); a("plane", slide(r_(), 900, 1500, 0.6, 0.7), t + 0.66, -28, 0.3, 0.4)
    # ---------------------------------------------------------- 44-45 wherever it feels like
    t = c["44"]; sp = t + 0.58 * (e["44"] - t); a("misses", G.whoosh(sp - t + 0.05, r_(), sp - t - 0.10, 160, 1500, 0.9, 0.1), t, -19); a("misses", slide(r_(), 1500, 380, sp - t, 0.8), t, -23.5, 0, 0.35); a("SPLASH", G.splash_big(r_()), sp, -14, 0.1, 0.3); a("SPLASH", hit(r_(), 42, 0.9, 1.5, 0.4), sp, -17, 0, 0.3); a("SPLASH", env(two(lambda: bp(r_().standard_normal(ns(0.9)), 350, 5500, 1)), [(0, 1), (0.25, 0.7), (0.9, 0.05)]), sp, -19)
    t = c["45"]; a("something flies over", env(rocket(1.45, r_(), 0.7, 0.5), [(0, 0.05), (0.75, 1), (1.45, 0.3)]), t + 0.05, -20, 0, 0.2); a("something flies over", slide(r_(), 760, 470, 1.35, 1.0, 0.006), t + 0.10, -27, 0, 0.4); [a("oooh", hmm(r_(), f, [(0, "o"), (0.7, "u")], [(0, 0.95), (0.35, 1.25), (0.8, 0.85)], 0.85, s, 0.3), t + 0.34 + 0.06 * i, -25.5, p, 0.3) for i, (f, s, p) in enumerate(((260, 1.15, -0.4), (120, 0.97, 0), (165, 1.02, 0.4)))]
    # ---------------------------------------------------------- 46-48 breakfast
    t = c["46"]; whip(t, -23); [a("fork and knife", G.clink(r_(), 2900 + 200 * (k % 2), 0.10), t + 0.10 + 0.227 * k, -25, 0.3 * (-1) ** k, 0.25) for k in range(6)]; a("served", hit(r_(), 190, 0.14, 0.5, 1.0), t + 0.70, -21, 0.1, 0.2); a("served", G.clink(r_(), 1500, 0.16), t + 0.70, -21, 0.1, 0.3); a("diner bell", ding(r_(), 2349, 1.0), t + 0.84, -21, 0.3, 0.4)
    t = c["46b"]; a("syrup", G.bubbles(0.6, r_(), 18, 160, 420), t + 0.06, -21.5, 0, 0.15); a("mmm", hmm(r_(), 118, [(0, "m" if False else "u"), (0.4, "o")], [(0, 0.95), (0.2, 1.3), (0.5, 0.9)], 0.5, 0.97, 0.15), t + 0.34, -24.5, 0, 0.15)
    t = c["46c"]; [a("cuts", squeak(r_(), 1250 + 150 * (k % 2), 1600 + 150 * (k % 2), 0.11) * 0.7 + bp(r_().standard_normal(ns(0.11)), 1500, 6000, 1) * 0.15, t + 0.03 + 0.147 * k, -25.5, 0.1, 0.15) for k in range(5)]; a("fork", G.clink(r_(), 2600, 0.12), t + 0.80, -22.5, -0.1, 0.2); a("bite", pop(r_(), 330, 0.08), t + 1.10, -22, 0, 0.1); [a("chews", splat(r_()), t + 1.24 + 0.167 * k, -26.5, 0, 0.05) for k in range(4)]
    hm0 = c["46c"] + 0.55; bu = c["49"] + 0.16; d = c["48"] - hm0; a("very far away", env(rocket(d, r_(), 0.6, 0.2), [(0, 0), (d, 1)]), hm0, -30, 0.2, 0.3); [a("the cups notice", G.rattle(0.09, r_(), 50), c["46c"] + q, -29 + 1.5 * i, 0.4, 0.1) for i, q in enumerate((1.18, 1.42, 1.62, 1.80))]
    t = c["47"]; a("waffle up", G.whoosh(0.28, r_(), 0.1, 400, 2000, 0.8, 0.08), t - 0.04, -23); a("waffle away", G.whoosh(0.30, r_(), 0.1, 600, 2600, 0.8, 0.08), t + 0.32, -23, -0.3); [shine(t + 0.46 + 0.07 * i, f, -21.5 - i, p) for i, (f, p) in enumerate(((2093, 0), (2637, 0.3), (3136, -0.3), (3951, 0)))]
    t = c["48"]; d = bu - t; a("grin drops", slide(r_(), 760, 300, 0.26, 1.0), t + 0.16, -21.5, 0, 0.15); a("plate rattles", G.rattle(d, r_(), 30) * np.linspace(0.15, 1, len(flat(G.rattle(d, r_(), 30)))), t, -22, 0.1, 0.15); a("it comes", env(rocket(d, r_(), 0.9, 0.7), [(0, 0.15), (d * 0.7, 0.7), (d, 1)]), t, -16, 0, 0.1); a("it comes", slide(r_(), 1700, 700, d, 1.0), t, -26, 0, 0.3); a("gulp", hmm(r_(), 130, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.8), (0.18, 1.5)], 0.2), t + 0.52, -21.5, 0)
    # ---------------------------------------------------------- 49-50 bang, home, through the roof
    a("BLAST", hit(r_(), 44, 1.0, 1.6, 1.2), bu, -11.5, 0, 0.3); d = c["50"] - bu + 0.02; a("BLAST", env(rocket(d, r_(), 1.1), [(0, 1), (d * 0.5, 0.85), (d, 0.25)]), bu, -14.5, 0, 0.15); a("tableware", smash(r_()), bu + 0.05, -18, 0.2, 0.3); a("tableware", smash(r_()), bu + 0.24, -21, -0.3, 0.3); [a("waffles", splat(r_()), bu + 0.18 + 0.11 * k, -22, 0.4 * (-1) ** k, 0.2) for k in range(5)]
    a("boss flies off", scream(0.66, 330, [(0, 0.9), (0.12, 1.55), (0.66, 1.25)]), bu + 0.05, -17.5, 0.1, 0.35); hit_ = c["50"] + 0.29; a("still flying", scream(0.27, 350, [(0, 1.5), (0.27, 1.6)]), c["50"] + 0.01, -21, 0, 0.3); a("THROUGH THE ROOF", crash_(r_()), hit_, -12.5, -0.1, 0.25); a("still flying", scream(END - hit_ - 0.02, 340, [(0, 1.55), (END - hit_, 0.95)]), hit_ + 0.05, -19.5, -0.1, 0.3)
    [a("tin rains down", G.clink(r_(), f, 0.10), hit_ + q, -23, p, 0.3) for q, f, p in ((0.22, 900, -0.4), (0.33, 1400, 0.3), (0.42, 1100, 0.1), (0.50, 1800, -0.2))]
    out = b.x + 0.55 * convolve_st(b.w, make_ir(0.55, 8, pre=0.008))[:, : b.x.shape[1]]; n0 = ns(END); tail = out[:, n0:n0 + ns(0.6)].copy(); out[:, : tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out[:, :n0], b.log          # what still falls at the end falls on at the start


if __name__ == "__main__":
    import json, time
    q = time.time(); x, log = build(); write_wav("/home/claude/jet/rkt/audio/sfx.wav", x * 0.5, 24); json.dump(log, open("/home/claude/jet/rkt/audio/sfx_log.json", "w")); print("sounds", len(log), "%.1f s" % (time.time() - q), "peak %.2f" % np.abs(x).max())
