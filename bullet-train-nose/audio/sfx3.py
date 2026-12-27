"""Every sound on screen in the train film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/audio", "/home/claude/jet/shots", "/home/claude/jet/train"]
import sfx_gen as G
from dsp import *
from fx import air, ding, gate, glass_buzz, ha, hit, hmm, kettle, metal, paper_, place_, ratchet, roar, shimmer_, sizzle, snip, squeak, tread
import moves, plan

END = plan.END
N = ns(END + 1.5)
R = rng(2027)
r_ = lambda: rng(int(R.integers(1 << 30)))
c = {s.id: s.t0 for s in plan.ORDER}
e = {s.id: s.t1 for s in plan.ORDER}
W = lambda l, w: plan.WT[l][w][1]
two = lambda f: np.stack([f(), f()])


def pop(r, f=700, d=0.09):
    """Bubble, bow, ear muff."""
    t = tt(d); return fades(np.sin(phase(f * (1 + 2.2 * (t / d) ** 0.6))) * np.exp(-t / 0.018) + bp(r.standard_normal(len(t)), 900, 7000, 1) * np.exp(-t / 0.004) * 0.8, 0.0005, 0.02)


def boing(r, f0=180, f1=520, d=0.55):
    """A nose that shoots out: spring with a wobble."""
    t = tt(d); u = t / d; f = f0 * (f1 / f0) ** np.clip(u * 2.4, 0, 1) * (1 + 0.16 * np.sin(TAU * 17 * t) * np.exp(-u * 2.2) * (u > 0.15)); p = phase(f); return fades((np.sin(p) + 0.45 * np.sin(2 * p) + 0.3 * np.sin(3.01 * p) + 0.15 * np.sin(5.02 * p)) * np.exp(-u * 2.6), 0.003, 0.08)


def slide(r, f0, f1, d, a=1.6, vib=0.012):
    """Slide whistle."""
    n_ = ns(d); t = np.arange(n_) / SR; u = t / d; f = f0 * (f1 / f0) ** (u ** a) * (1 + vib * np.sin(TAU * 7 * t)); p = phase(f); return fades(np.sin(p) + 0.12 * np.sin(2 * p) + 0.10 * reson(r.standard_normal(n_), (f0 * f1) ** 0.5, 2), 0.012, 0.04)


def zip_(r, d, f0=55, f1=150):
    """Tape measure running out: a buzz of little teeth that speeds up."""
    n_ = ns(d); t = np.arange(n_) / SR; u = t / d; rate = f0 + (f1 - f0) * u; saw = (np.cumsum(rate) / SR) % 1.0; x = bp(r.standard_normal(n_), 1800, 9000, 1) * np.exp(-saw * 5) + 0.5 * np.sin(phase(rate * 9)) * np.exp(-saw * 3); return fades(x * (0.5 + 0.5 * u), 0.01, 0.03)


def rush(d, r, peak=0.5, low=90, wheels=9.0, sharp=5.0):
    """A train going by: air, steel and wheels over the joints."""
    n_ = ns(d); t = np.arange(n_) / SR; k = np.exp(-np.abs(t - peak * d) * sharp / d); pit = 1.12 - 0.24 / (1 + np.exp(-(t - peak * d) * 14 / d)); o = []
    for ch in range(2):
        q = shape(colored(n_, r, 0.9), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (260 + 1900 * np.interp(T, t, k))) / 1.15) ** 2), 1024, 256); w = 0.10 * np.sin(phase(640 * pit)) + 0.06 * np.sin(phase(1290 * pit)); b = lp(colored(n_, r, 1.4), low * 2.2, 2) * 1.1; g = np.zeros(n_)
        for x in np.arange(0.02, d, 1 / wheels):
            for dx in (0, 0.045): place_(g, metal(r, 300, 0.12, 0.02, 0.5) * 0.35 + tread(r, 1.6)[:ns(0.12)] * 0.6, min(x + dx, d - 0.01)) if x + dx < d - 0.13 else None
        o.append((q + w + b + g) * (0.10 + 0.90 * k))
    return fades(np.stack(o), 0.03, 0.08)


def train_horn(r, d, f=(370, 466, 554)):
    """Two-tone horn of an express."""
    n_ = ns(d); t = np.arange(n_) / SR; y = 0
    for q in f: p = phase(q * (1 + 0.004 * np.sin(TAU * 5 * t)) * (1 - 0.03 * np.exp(-t / 0.03))); y = y + sum(np.sin(k * p) / k ** 0.9 for k in range(1, 9))
    return fades(np.tanh(y * 0.35) * (1 - np.exp(-t / 0.02)), 0.004, 0.09)


def boom(r, d=1.6, big=1.0):
    """The tunnel goes off: a punch in the chest, then rolling thunder that comes back from the mountains."""
    n_ = ns(d); t = np.arange(n_) / SR; o = []
    for ch in range(2):
        y = np.zeros(n_); place_(y, hit(r, 44, 1.0, 1.6 * big, 1.6), 0.0); place_(y, hit(r, 58, 0.8, 1.0, 1.0) * 0.6, 0.035); q = lp(colored(n_, r, 1.2), 420, 2) * np.exp(-t / (0.42 * d)) * 1.5 + bp(colored(n_, r, 0.7), 200, 3600, 1) * np.exp(-t / 0.16) * 1.3; cr = bp(np.maximum(0, colored(n_, r, 0.6) - 1.7), 300, 6000, 1) * 2.0 * np.exp(-t / 0.35); y = np.tanh(y * 1.1 + q + cr)
        for dt, a in ((0.30, 0.35), (0.52, 0.22), (0.81, 0.13)): m = ns(dt); y[m:] += lp(y[:-m], 1300, 1)[: n_ - m] * a if m < n_ else 0
        o.append(y)
    return fades(np.stack(o), 0.0005, 0.2)


def snore(r, d=1.1):
    """A small cat: breathing in with a rattle, out with a whistle."""
    n_ = ns(d); t = np.arange(n_) / SR; u = t / d; a = np.where(u < 0.5, np.sin(np.pi * u / 0.5), 0); b = np.where(u > 0.56, np.sin(np.pi * (u - 0.56) / 0.44), 0); x = bp(colored(n_, r, 0.5), 260, 1100, 1) * (0.5 + 0.5 * np.sign(np.sin(phase(34 + 8 * u)))) * a; y = np.sin(phase(1150 - 260 * u)) * b * 0.16 + bp(r.standard_normal(n_), 900, 3000, 1) * b * 0.10; return fades(x + y, 0.02, 0.05)


def rasp(r, d=0.13, up=True):
    """One stroke of the saw through bread."""
    n_ = ns(d); u = np.arange(n_) / n_; x = shape(r.standard_normal(n_), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (1500 + 2300 * (T / d if up else 1 - T / d))[None, :]) / 0.6) ** 2), 512, 128); return fades(x * np.sin(np.pi * u) * (0.6 + 0.4 * np.sign(np.sin(TAU * 95 * np.arange(n_) / SR))), 0.004, 0.01)


def wobble(r, d=0.7):
    """Saw blade: wow-wow-wow."""
    t = tt(d); u = t / d; f = 330 * (1 + 0.20 * np.sin(TAU * 8.5 * t) * np.exp(-u * 1.2)); p = phase(f); return fades((np.sin(p) + 0.5 * np.sin(2.76 * p) + 0.2 * np.sin(5.4 * p)) * np.exp(-u * 2.4) + 0.3 * metal(r, 900, d, 0.06, 0.8), 0.002, 0.06)


def crunch(r, a=1.0):
    """Teeth on wood and cloth."""
    y = np.zeros(ns(0.22)); place_(y, G.wood_crack(r)[: ns(0.2)] * 0.5 if np.ndim(G.wood_crack(r)) == 1 else G.wood_crack(r)[0][: ns(0.2)] * 0.5, 0.0); place_(y, paper_(r, 0.16) * 1.4, 0.0); place_(y, tread(r, 1.4), 0.0); return y * a


class Bus:
    def __init__(self): self.x = np.zeros((2, N)); self.w = np.zeros((2, N)); self.log = []

    def a(self, name, x, t, lufs, p=0.0, wet=0.12, mode="momentary"):
        """name, sound, start time, how loud (loudness units), left/right."""
        x = np.asarray(x, float); x = norm_to(st(x), lufs, mode) if np.any(x) else st(x)
        if p: th = (p + 1) * np.pi / 4; x = np.stack([x[0] * np.cos(th), x[1] * np.sin(th)]) * np.sqrt(2)
        t = max(0.0, t); place(self.x, x, t); place(self.w, x, t, wet); self.log.append((round(t, 2), name))


def build():
    b = Bus(); a = b.a
    def room(t0, t1, x, lv, fi=0.12, fo=0.12): a("room", fades(x(t1 - t0 + 0.1), fi, fo), t0, lv, 0, 0)
    def env(x, pts): return np.stack([gate(q, pts) for q in x]) if np.ndim(x) == 2 else gate(x, pts)
    whip = lambda t, l=-20.5: a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), t - 0.20, l)
    hum = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.12 * np.sin(TAU * 100 * tt(d)))
    wind = lambda d: two(lambda: bp(colored(ns(d), r_(), 1.0), 120, 1100, 1) * (0.7 + 0.3 * smooth_noise(ns(d), r_(), 0.8)))
    tube = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.5), 260, 2) * 1.2 + reson(colored(ns(d), r_(), 1.0), 118, 6) * 0.3)
    crowd = lambda d: sum((np.stack([lp(G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8), 2600, 1)] * 2) if np.ndim(G.babble(0.3, r_(), f, s)) == 1 else G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8)) for k, (f, s) in enumerate(((120, 1.0), (205, 1.12), (150, 1.04), (240, 1.16))))
    # ---------------------------------------------------------- rooms
    for t0, t1 in ((0, c["09"]), (c["13"], c["19"]), (c["47"], END)): room(t0, t1, hum, -41, 0.02 if t0 == 0 else 0.12)
    for t0, t1, l in ((c["09"], c["13"], -37), (c["19"], c["23b"], -39), (c["25"], c["26"], -38), (c["27"], c["28"], -42), (c["29"], c["30"], -43), (c["30"], c["33"], -39), (c["35"], c["36"], -38), (c["38"], c["45"], -39), (c["46"], c["47"], -36)): room(t0, t1, wind, l)
    room(c["26"], c["27"], tube, -36); room(c["23b"], c["25"], hum, -37); room(c["28"], c["29"], hum, -46); room(c["33"], c["35"], wind, -40); room(c["36"], c["38"], tube, -36)
    for t0, d, l in ((c["10"], 1.7, -31), (c["25"], 1.5, -31), (c["27"], 1.9, -34), (c["29"], 1.4, -37), (c["30"], 2.2, -33)): a("birds", G.bird_chirps(d, r_(), 1.5), t0, l, 0.3, 0.3)
    # ---------------------------------------------------------- 01-03 the nose
    for t in (0.02, 0.52, 0.86): a("wrench", metal(r_(), 940, 0.35, 0.07, 1.2), t, -22.5, -0.15, 0.2); a("sparks", sizzle(r_(), 0.42), t, -24, -0.2)
    for t in (0.24, 0.36, 0.70, 0.78): a("ratchet", G.clink(r_(), 2100, 0.05), t, -27, -0.1)
    a("over the train", G.whoosh(0.7, r_(), 0.25, 250, 1900, 0.9, 0.3), c["02"] - 0.10, -22); a("tape measure", zip_(r_(), 0.86), c["02"] + 0.04, -24.5, 0.15); a("tape locks", metal(r_(), 1500, 0.2, 0.03, 1.4), c["02"] + 0.92, -23, 0.2)
    a("bow pops", pop(r_(), 420, 0.12), c["03"] + 0.06, -20, 0.1, 0.25); a("confetti", paper_(r_(), 0.7), c["03"] + 0.08, -26, 0.1, 0.2); a("shine", shimmer_(r_(), 0.6, 2300), c["03"] + 0.30, -26, 0.25, 0.5); a("clapping", G.applause(1.2, r_(), 10), c["03"] + 0.15, -30, -0.3, 0.3)
    # ---------------------------------------------------------- 04-08 the boss
    whip(c["04"])
    for k in range(2): a("boss steps", tread(r_(), 1.6), c["04"] + 0.02 + 0.25 * k, -20.5, 0.3 - 0.2 * k, 0.3)
    a("skid", squeak(r_(), 1500, 2100, 0.16), c["04"] + 0.46, -22, 0.1, 0.3); a("coffee slops", G.bubbles(0.3, r_(), 60, 500, 1800), c["04"] + 0.62, -26, 0.1, 0.2); a("gulp", hmm(r_(), 150, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.7), (0.18, 1.5)], 0.2), c["04"] + 0.95, -27, 0.1)
    a("push in", G.whoosh(0.4, r_(), 0.16, 500, 3500, 0.8, 0.12), c["05"] - 0.18, -22); a("boiling", kettle(1.42, r_()), c["05"] + 0.08, -20, 0, 0.2); a("steam", air(0.80, r_(), 1800, 9000), c["05"] + 0.74, -21, 0, 0.2); a("hat rattles", G.rattle(0.7, r_(), 24), c["05"] + 0.80, -29, 0.1)
    a("gust of the yell", G.whoosh(0.8, r_(), 0.2, 180, 900, 1.0, 0.4), c["06"], -26); a("paper blows off", paper_(r_(), 0.6), c["06"] + 0.08, -28, 0.4)
    a("puppet drops in", G.whoosh(0.22, r_(), 0.1, 700, 2600, 0.8, 0.06), c["07"] - 0.03, -24); a("strings snap tight", G.rattle(0.25, r_(), 30), c["07"] + 0.08, -28)
    t = W(2, 5) + 0.08; a("nose shoots out", boing(r_()), t, -19.5, 0, 0.2); a("nose shoots out", slide(r_(), 420, 1500, 0.42, 0.7), t, -26, 0, 0.2); a("bonk", metal(r_(), 1200, 0.2, 0.03), t + 0.44, -27)
    whip(c["08"])
    for k in range(5): a("tantrum", tread(r_(), 1.5), c["08"] + 0.10 + 0.2856 * k, -25, -0.6, 0.25)
    a("grumbling", G.babble(1.4, r_(), 165, 1.0, 5.5, 0.9), c["08"] + 0.08, -33, -0.6, 0.2); a("thumbs up", ding(r_(), 2093, 0.6), c["08"] + 0.30, -29, 0.3, 0.4)
    # ---------------------------------------------------------- 09-12 the fastest train
    h9 = c["09"] + 0.565 * (e["09"] - c["09"]); a("train comes", rush(2.0, r_(), 0.80, 95, 11, 4.0), c["09"] - 0.05, -17.5, 0, 0.15); a("banner rips", paper_(r_(), 0.30) * 1.5, h9, -18.5, 0, 0.25); a("banner rips", snip(r_()), h9 - 0.24, -24); a("cheer", G.hurrah(r_(), 210, 1.1), h9 + 0.05, -27, 0.4, 0.4)
    a("into the open", G.whoosh(1.0, r_(), 0.25, 200, 1500, 1.0, 0.45), c["10"] - 0.22, -20, 0, 0.3); a("far train", rush(1.8, r_(), 0.4, 80, 8, 2.0), c["10"], -30, 0.1, 0.5); a("eagle", squeak(r_(), 2700, 1900, 0.42), c["10"] + 0.55, -31, -0.5, 0.7); a("eagle", squeak(r_(), 2500, 1700, 0.30), c["10"] + 1.0, -33, -0.5, 0.7)
    d = c["13"] - c["11"] + 0.1; a("air rushing", env(two(lambda: bp(colored(ns(d), r_(), 0.6), 300, 4200, 1) * (0.7 + 0.3 * smooth_noise(ns(d), r_(), 9))), [(0, 0.2), (0.12, 1), (d - 0.15, 0.9), (d, 0)]), c["11"], -23.5, 0, 0.1); a("wheels", rush(d, r_(), 0.5, 90, 10, 0.6), c["11"], -26); a("cap flutters", G.flag_flutter(0.9, r_()), c["11"], -29, 0.2)
    p = c["12"]; k = e["12"] - p; a("airliner", env(lp(roar(k + 0.1, r_(), 0.1, 1250, 0.9), 3000, 1), [(0, 0.5), (0.2, 1), (k * 0.6, 0.8), (k + 0.1, 0)]), p, -22, -0.2, 0.15); a("jaw drops", slide(r_(), 900, 260, 0.30, 1.2), p + 0.40 * k, -25, -0.2, 0.2); a("jaw lands", tread(r_(), 1.2), p + 0.58 * k, -24, -0.2, 0.2); a("overtaking", G.whoosh(0.8, r_(), 0.5, 220, 2100, 0.9, 0.2), p + 0.45 * k, -20.5, 0.2)
    # ---------------------------------------------------------- 13-16 workshop
    whip(c["13"]); g = c["13"]; a("gum grows", squeak(r_(), 240, 620, 1.35) * np.linspace(0.3, 1, ns(1.35)), g + 0.15, -30, 0.1); a("gum pops", pop(r_(), 520, 0.10), g + 1.52, -18, 0.1, 0.25); a("gum pops", bp(r_().standard_normal(ns(0.06)), 700, 6000, 1), g + 1.52, -24, 0.1)
    a("plan unrolls", paper_(r_(), 0.75) * np.linspace(1, 0.5, ns(0.75)), c["14a"] - 0.02, -21.5, 0, 0.15); a("plan flops", tread(r_(), 0.8), c["14a"] + 0.60, -25)
    k = 0
    while (k + 0.5) / 3.55 < 1.45: a("chomp", crunch(r_()), c["14b"] + (k + 0.5) / 3.55 - 0.01, -18.5, 0.3 - 0.12 * k, 0.12); k += 1
    a("burp", hmm(r_(), 92, [(0, "o"), (0.28, "a")], [(0, 0.8), (0.1, 1.05), (0.28, 0.7)], 0.30, 0.9, 0.35), c["14b"] + 1.44, -24, 0, 0.2)
    whip(c["15"]); a("saw", wobble(r_(), 0.80), c["15"] + 0.04, -20, -0.2, 0.25); a("grumbling", G.babble(0.8, r_(), 165, 1.0, 5.5, 0.9), c["15"] + 0.10, -31, -0.5, 0.2)
    for k in range(5): a("sawing", rasp(r_(), 0.120, k % 2 == 0), c["16"] + 0.04 + 0.125 * k, -23, 0.1 * (-1) ** k, 0.12)
    a("cut through", tread(r_(), 1.2), c["16"] + 0.66, -20, 0, 0.15); a("cut through", G.clink(r_(), 1700, 0.10), c["16"] + 0.68, -23, 0.1, 0.3); a("chirp", G.bird_chirps(0.35, r_(), 6), c["16"] + 0.84, -27, 0.2, 0.2)
    # ---------------------------------------------------------- 17-18 short and round
    whip(c["17a"])
    for k, d in enumerate((0.02, 0.12, 0.22)): a("heads pop up", pop(r_(), 480 + 130 * k, 0.08), c["17a"] + d, -22, -0.4 + 0.4 * k, 0.2)
    for k, t in enumerate(np.arange(c["17b"] + 0.05, c["19"] - 0.2, 0.226)): a("polish", squeak(r_(), 1500 + 260 * (k % 2), 2100 + 300 * (k % 2), 0.13), t, -29, 0.3, 0.3)
    for k, t in enumerate((c["17b"] + 0.30, c["17b"] + 0.75, c["17b"] + 1.18, c["18"] + 0.74, c["18"] + 0.98)): a("shine", ding(r_(), 2637 * 2 ** (k % 3 * 4 / 12), 0.8), t, -26, -0.3 + 0.2 * (k % 4), 0.5)
    a("happy sigh", hmm(r_(), 118, [(0, "a"), (0.5, "A")], [(0, 1.25), (0.5, 0.8)], 0.55, breath=0.5), c["18"] + 0.40, -28, 0.15, 0.25)
    # ---------------------------------------------------------- 19-21 the platform
    a("station", crowd(e["22b"] - c["19"]), c["19"], -33.5, 0, 0.35); a("station chime", sum(np.pad(ding(r_(), f, 0.7), (ns(0.16 * k), ns(0.48 - 0.16 * k))) for k, f in enumerate((1047, 1319, 1568, 2093))), c["19"] + 0.02, -28, 0.3, 0.5)
    for k in range(4): a("squeezed in", squeak(r_(), 420 + 60 * k, 700 + 90 * k, 0.13), c["19"] + 0.25 + 0.31 * k, -28, -0.4 + 0.27 * k, 0.2)
    a("everybody cheers", G.hurrah(r_(), 190, 1.08), c["19"] + 0.85, -26.5, -0.2, 0.3); a("door slides", G.whoosh(0.34, r_(), 0.26, 300, 2200, 0.8, 0.05) + 0.4 * G.rattle(0.34, r_(), 36)[: ns(0.34)], c["20"] + 0.10, -22, 0.1, 0.2); a("door shuts", hit(r_(), 105, 0.4, 0.9, 1.0), c["20"] + 0.42, -18.5, 0.1, 0.25); a("grandma: oh", hmm(r_(), 300, [(0, "o"), (0.3, "u")], [(0, 1.15), (0.30, 0.8)], 0.36, 1.12, 0.3), c["20"] + 0.92, -26, 0.2, 0.25)
    a("train leaves", rush(1.25, r_(), 0.28, 95, 12, 3.2), c["21"] - 0.06, -17.5, -0.1, 0.2)
    for k in range(6): a("suitcase", tread(r_(), 1.3 - 0.1 * k) + 0.4 * metal(r_(), 520 + 70 * k, 0.22, 0.03, 0.4), c["21"] + 0.24 + 0.125 * k, -23 - 0.6 * k, 0.4 - 0.15 * k, 0.25)
    # ---------------------------------------------------------- 22-24 Pinocchio, one passenger
    whip(c["22a"]); a("newspapers", paper_(r_(), 0.5), c["22a"] + 0.02, -22.5, 0.1, 0.2)
    for k, d in enumerate((0.05, 0.17, 0.29)): a("paper noses", pop(r_(), 380 + 110 * k, 0.09), c["22b"] + d, -21.5, -0.4 + 0.4 * k, 0.2)
    for t, f, k, p, s, v in ((c["22a"] + 0.35, 215, 6, -0.5, 1.12, "a"), (c["22b"] + 0.10, 118, 6, 0.05, 0.98, "o"), (c["22b"] + 0.22, 260, 7, 0.45, 1.16, "A"), (c["22b"] + 0.45, 225, 6, -0.55, 1.12, "a")): a("laughing", ha(r_(), f, k, 5.6 if f > 150 else 4.6, s, v), t, -24.5, p, 0.35)
    a("train leaves", rush(1.0, r_(), 0.35, 90, 9, 2.4), c["23a"] - 0.05, -21, -0.2, 0.25); a("empty car", rush(e["24"] - c["23b"], r_(), 0.5, 85, 3.2, 0.3), c["23b"], -31, 0, 0.3)
    a("paper drops", paper_(r_(), 0.22), c["24"], -25, 0.2, 0.2); a("chirp", G.bird_chirps(0.40, r_(), 7), c["24"] + 0.20, -20.5, 0.2, 0.25)
    # ---------------------------------------------------------- 25-29 the first tunnel, and nothing
    whip(c["25"], -21.5); a("train nears", rush(e["26"] - c["25"], r_(), 0.80, 85, 7, 2.4), c["25"], -25.5, 0.1, 0.25)
    d = e["26"] - c["26"]; a("soft air", env(two(lambda: bp(colored(ns(d + 0.3), r_(), 0.7), 350, 2400, 1)), [(0, 0), (0.5, 1), (d * 0.8, 0.8), (d + 0.3, 0)]), c["26"], -28, 0, 0.3); a("shimmer", shimmer_(r_(), 1.1, 1500), c["26"] + 0.55, -29, 0.1, 0.6)
    a("a breath of air", G.whoosh(1.4, r_(), 0.6, 300, 1300, 1.0, 0.5), c["27"] + 0.1, -36, 0.1, 0.3); a("tea", G.bubbles(0.35, r_(), 40, 700, 1900), c["28"] + 0.30, -35, 0, 0.3)
    for k in range(3): a("clock", G.clink(r_(), 1500 - 250 * (k % 2), 0.05), c["28"] + 0.10 + 0.5 * k, -36, -0.4, 0.4)
    a("cat snores", snore(r_(), 1.15), c["29"] + 0.12, -25.5, 0.1, 0.15)
    # ---------------------------------------------------------- 30-32 party
    for k in range(4): a("boss dances", tread(r_(), 1.6), c["30"] + 0.10 + 0.238 * 2 * k, -23, -0.2 + 0.1 * (-1) ** k, 0.2)
    a("confetti", paper_(r_(), 0.7), c["30"] + 0.05, -26, 0, 0.2); a("party horn", slide(r_(), 480, 620, 0.35, 0.5, 0.05) * (0.6 + 0.4 * np.sign(np.sin(TAU * 62 * tt(0.35)))), c["30"] + 0.10, -26, -0.3, 0.2); a("far train", rush(1.8, r_(), 0.45, 80, 8, 1.6), c["30"], -31, 0.2, 0.3)
    a("chuckle", ha(r_(), 185, 5, 6.0, 1.05, "a"), c["30"] + 1.0, -26, -0.1, 0.2); a("board flips", ratchet(r_(), 10, 0.5), c["32"] + 0.04, -28, 0.3, 0.2)
    # ---------------------------------------------------------- 33-34 the air slips past
    d = e["34"] - c["33"]; a("soft air", env(two(lambda: bp(colored(ns(d + 0.2), r_(), 0.8), 400, 2600, 1) * (0.72 + 0.28 * np.sin(TAU * 0.7 * tt(d + 0.2) + R.uniform(0, 6)))), [(0, 0), (0.4, 1), (d - 0.2, 0.9), (d + 0.2, 0)]), c["33"], -27, 0, 0.3)
    for k, t in enumerate(np.arange(c["33"] + 0.25, e["34"] - 0.3, 0.42)): a("swish", G.whoosh(0.5, r_(), 0.25, 900, 3200, 0.7, 0.2), t, -31, (-0.6, 0.5, -0.2, 0.7)[k % 4], 0.5)
    # ---------------------------------------------------------- 35-38 like a cork
    whip(c["35"], -18.5); a("round train", rush(1.75, r_(), 0.92, 100, 10, 3.4), c["35"] - 0.02, -16.5, 0, 0.15); k = c["36"] + 0.38
    a("cork", hit(r_(), 60, 0.7, 1.2, 1.2), k, -15, 0, 0.3); a("cork", pop(r_(), 260, 0.16), k, -17, 0, 0.3); a("squeezed", squeak(r_(), 300, 520, 0.36), k + 0.06, -22, 0.1, 0.25)
    d = e["38"] - c["37"]; x = two(lambda: bp(colored(ns(d + 0.1), r_(), 0.9), 90, 1500, 1) * (0.7 + 0.3 * smooth_noise(ns(d + 0.1), r_(), 13)) + 0.5 * lp(colored(ns(d + 0.1), r_(), 1.4), 160, 2)); a("air is trapped", env(x, [(0, 0.35), (0.4, 0.7), (d, 1), (d + 0.1, 0.6)]), c["37"], -22.5, 0, 0.3); a("pressure", kettle(d, r_()), c["37"], -29, 0, 0.3)
    for k in range(5): a("creaking", G.creak(0.30, r_(), 90 + 20 * k, 150 + 30 * k), c["37"] + 0.15 + 0.42 * k, -27, 0.4 * (-1) ** k, 0.3)
    for k in range(4): a("boss steps", tread(r_(), 1.6), c["38"] + 0.04 + 0.38 * k, -21.5, -0.4 + 0.2 * k, 0.3)
    a("pebbles", G.rattle(1.3, r_(), 14, None, heavy=False), c["38"] + 0.15, -30, 0.1, 0.3)
    # ---------------------------------------------------------- 39-44 the next round train
    a("horn", train_horn(r_(), 0.62), c["39"] + 0.02, -19, 0.1, 0.45); a("train comes", rush(e["39"] - c["39"] + 0.25, r_(), 0.95, 105, 13, 3.4), c["39"], -16.5, 0, 0.15); a("popcorn", G.rattle(0.8, r_(), 18), c["39"] + 0.3, -30, -0.3, 0.2)
    t = c["40"] + 0.17; a("SLAM", hit(r_(), 50, 1.0, 1.4, 1.4), t, -13.5, 0, 0.3); a("SLAM", G.splash_big(r_()), t, -19, 0, 0.3); a("ground shakes", env(two(lambda: lp(colored(ns(1.3), r_(), 1.3), 200, 2)), [(0, 1), (0.5, 0.7), (1.3, 0.3)]), t, -21)
    for k, d in enumerate((0.10, 0.17, 0.24)): a("ear muffs", pop(r_(), 330 + 60 * k, 0.09), c["41"] + d, -19.5, -0.4 + 0.4 * k, 0.15)
    d = e["42"] - c["42"]; x = roar(d + 0.15, r_(), 1.2, 700, 1.7); a("wave in the tunnel", env(lp(x, 2600, 1), [(0, 0.35), (d * 0.5, 0.7), (d, 1), (d + 0.15, 0)]), c["42"], -16.5, 0, 0.35); a("wave in the tunnel", G.whoosh(d, r_(), d * 0.9, 150, 1600, 1.0, 0.1), c["42"], -19, 0, 0.35)
    d = c["45"] - c["43"]; a("rumble", env(two(lambda: lp(colored(ns(d), r_(), 1.5), 130, 2) * (0.75 + 0.25 * smooth_noise(ns(d), r_(), 11))), [(0, 0.35), (d * 0.5, 0.55), (d - 0.76, 1.0), (d - 0.68, 0.10), (d - 0.16, 0.12), (d, 0.5)]), c["43"], -22.5, 0, 0.2)
    for k in range(2): a("tiptoe", tread(r_(), 0.7), c["43"] + 0.15 + 0.42 * k, -27, 0.1, 0.2)
    a("listening", squeak(r_(), 520, 640, 0.22), c["44"] + 0.05, -31, 0, 0.2); a("grin drops", slide(r_(), 760, 380, 0.26, 1.0), c["44"] + 0.72, -25, 0, 0.15); a("gulp", hmm(r_(), 150, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.7), (0.18, 1.5)], 0.2), c["44"] + 1.02, -24, 0, 0.1)
    # ---------------------------------------------------------- 45-47 BOOM
    t = c["45"]; a("BOOM", boom(r_(), 1.7), t, -10.0, 0, 0.35); x = roar(0.95, r_(), 1.8, 500, 1.6); a("blast", env(x, [(0, 1), (0.3, 0.8), (0.8, 0.45), (0.95, 0)]), t, -14.5, 0, 0.2); a("leaves", paper_(r_(), 0.8), t + 0.1, -23, 0.3, 0.2)
    scream = lambda d, b_, f: hmm(r_(), b_, [(0, "a"), (d * 0.5, "A"), (d, "a")], f, d, 1.04, 0.2)
    a("boss screams", scream(0.75, 330, [(0, 0.9), (0.12, 1.55), (0.75, 1.35)]), t + 0.12, -19.5, 0, 0.3); a("boss screams", scream(1.05, 350, [(0, 1.45), (0.4, 1.25), (1.05, 0.70)]), c["46"], -18, -0.3, 0.45); a("flying", slide(r_(), 1500, 420, 1.0, 1.3), c["46"] + 0.05, -23, -0.2, 0.3); a("flying", G.whoosh(1.0, r_(), 0.35, 300, 2600, 0.8, 0.4), c["46"] - 0.05, -20, -0.2)
    t = c["47"] + 0.26; a("through the wall", hit(r_(), 72, 0.6, 1.3, 1.5), t, -14, 0.1, 0.25); a("planks", G.timber_tear(r_(), 0.45), t, -19, 0.1, 0.25); a("planks land", G.rattle(0.42, r_(), 26, None, heavy=True), t + 0.10, -24, 0.2, 0.3); a("hat spins down", metal(r_(), 1250, 0.22, 0.04), t + 0.26, -27, 0.3)
    # added last, so that every sound before stays the same: the newspaper slides past him, the goggles come down
    t = c["34"]; a("paper slides past", paper_(r_(), 0.55), t + 0.42, -25, 0.35, 0.2); a("paper slides past", paper_(r_(), 0.50), t + 0.82, -26, -0.4, 0.2); a("goggles", G.clink(r_(), 1500, 0.08), t + 1.13, -25, 0.0, 0.15); a("shine", ding(r_(), 3136, 0.8), t + 1.28, -25, 0.1, 0.5)
    ir = make_ir(0.55, 9, pre=0.008, hf=1.3); x = b.x + 0.8 * convolve_st(b.w, ir)[:, :N]
    n_ = ns(END); tail = x[:, n_:n_ + ns(0.5)].copy(); x[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5 * 0.7                       # the echo of the crash runs on under the first words: no seam when it loops
    return x, b.log


if __name__ == "__main__":
    import json, time
    t0 = time.time(); x, log = build(); write_wav("/home/claude/jet/train/audio/sfx.wav", x[:, :ns(END + 0.3)] * 0.5, 24)          # stored 6 dB down so nothing clips
    json.dump(sorted(log), open("/home/claude/jet/train/audio/sfx_log.json", "w")); print("sfx", len([q for q in log if q[1] != "room"]), "sounds", round(time.time() - t0, 1), "s, peak", np.abs(x).max())
