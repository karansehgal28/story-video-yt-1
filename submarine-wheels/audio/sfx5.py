"""Every sound on screen in the submarine film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/sub"]
import plan                                                               # this film's pictures first; the older sounds read them from here too
sys.path[:0] = ["/home/claude/jet/train/audio"]
from sfx3 import *
import sfx3 as S3

END = plan.END; N = ns(END + 1.5); R = rng(5099); r_ = lambda: rng(int(R.integers(1 << 30))); S3.r_ = r_
c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
two = lambda f: np.stack([f(), f()])


def engine(d, r, f0, f1, a=1.6, load=1.0, cyl=6):
    """A racing engine running up (or down): firing pulses with a rasp."""
    n_ = ns(d); u = np.arange(n_) / n_; f = f0 * (f1 / f0) ** (u ** (1 / a)) * (1 + 0.012 * smooth_noise(n_, r, 18)); p = phase(f); y = sum(np.sin(k * p + 0.7 * k * k) / k ** 0.75 * (1.35 if k % 3 == 0 else 1.0) for k in range(1, 15)); y = np.tanh(y * 0.55 * load); y = y * (0.86 + 0.14 * np.sin(p / 2)) + bp(r.standard_normal(n_), 700, 4200, 1) * 0.20 * (0.5 + 0.5 * np.sin(p)) * load
    return fades(peq(lp(y, 5200, 1), 900, 4, 1.0), 0.015, 0.05)


def passby(d, r, peak, f, big=1.0, fan=0.0):
    """A car going by at `peak` seconds: louder and a little sharp before, lower after."""
    n_ = ns(d); t = np.arange(n_) / SR; k = 1 / (1 + ((t - peak) / 0.16) ** 2); pit = 1.13 - 0.26 / (1 + np.exp(-(t - peak) * 16)); p = phase(f * pit); y = np.tanh(sum(np.sin(j * p + 0.6 * j * j) / j ** 0.8 for j in range(1, 13)) * 0.5); o = []
    for ch in range(2):
        q = shape(colored(n_, r, 0.9), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (300 + 2300 * np.interp(T, t, k))) / 1.1) ** 2), 1024, 256); g = np.clip((t - peak) * (1 if ch else -1) * 3 + 0.5, 0.25, 1) if big else 1; o.append((lp(y, 4200, 1) * 0.42 + q * 1.1 + fan * bp(colored(n_, r, 0.6), 250, 2600, 1) * (0.6 + 0.4 * np.sin(TAU * 105 * pit * t))) * (0.06 + 0.94 * k) * g)
    return fades(np.stack(o), 0.03, 0.10)


def skid(d, r, f=820, fall=0.94):
    """Locked tyres."""
    n_ = ns(d); t = np.arange(n_) / SR; u = t / d; w = smooth_noise(n_, r, 24); y = 0
    for m, a in ((1.0, 1.0), (1.52, 0.7), (2.05, 0.5), (2.9, 0.3)): y = y + a * np.sin(phase(f * m * (1 + 0.030 * w + 0.010 * np.sin(TAU * 31 * t)) * fall ** u))
    return fades(np.tanh(y * (0.7 + 0.3 * w)) * 0.5 + bp(r.standard_normal(n_), 900, 5000, 1) * 0.30, 0.02, 0.07)


def suck(d, r, f0=320, f1=1900):
    """Vacuum: noise that gets narrower and higher until something plugs it."""
    n_ = ns(d); u = np.arange(n_) / n_; x = shape(r.standard_normal(n_), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (f0 * (f1 / f0) ** (np.interp(T, u * d, u) ** 1.5))[None, :]) / 0.42) ** 2), 512, 128); return fades(x * (0.25 + 0.75 * u ** 1.6), 0.01, 0.012)


def splat(r, a=1.0):
    y = np.zeros(ns(0.24)); place_(y, bp(r.standard_normal(ns(0.10)), 300, 3600, 1) * np.exp(-tt(0.10) / 0.022), 0.0); place_(y, G.bubbles(0.2, r, 90, 260, 1500)[: ns(0.2)] * 0.8 if np.ndim(G.bubbles(0.2, r, 90, 260, 1500)) == 1 else G.bubbles(0.2, r, 90, 260, 1500)[0][: ns(0.2)] * 0.8, 0.02); return y * a


def honk(r, d=0.2, f=392): t = tt(d); p = phase(f * np.ones(len(t))); return fades(np.tanh(sum(np.sin(k * p) / k ** 0.7 for k in range(1, 10)) * 0.5), 0.006, 0.03)


def tweet(d, r, f=2780, k=36.0, bend=0.0, soft=False):
    """A referee's whistle: a high tone chopped up by the pea that rolls around in it."""
    n_ = ns(d); t = np.arange(n_) / SR; u = t / d; q = f * (1 + bend * u) * (1 + 0.010 * smooth_noise(n_, r, 25)) * (1 - 0.10 * np.exp(-t / 0.012)); p = phase(q); a = 0.62 + 0.38 * np.sin(TAU * k * t + r.uniform(0, 6)); y = (np.sin(p) + 0.35 * np.sin(1.035 * p) + 0.12 * np.sin(2 * p)) * (a if not soft else 1)
    return fades(y + reson(r.standard_normal(n_), f, 6) * 0.25 + bp(r.standard_normal(n_), 3000, 9000, 1) * 0.10, 0.008, 0.035)


def mudpop(r, a=1.0, f=95):
    """Something large leaves the mud: suction, a wet kiss, a deep hollow note."""
    y = np.zeros(ns(0.95)); place_(y, suck(0.22, r, 180, 900) * 0.6, 0.0); t = tt(0.5); place_(y, np.sin(phase(f * (1 + 2.6 * (t / 0.5) ** 0.5))) * np.exp(-t / 0.09) * 1.4, 0.20); place_(y, splat(r)[: ns(0.22)] * 1.2, 0.21); place_(y, G.bubbles(0.6, r, 80, 120, 700)[0][: ns(0.55)] * 0.9 if np.ndim(G.bubbles(0.1, r, 80)) == 2 else G.bubbles(0.6, r, 80, 120, 700)[: ns(0.55)] * 0.9, 0.24); return fades(y * a, 0.002, 0.08)


def squelch(r, d=0.30, f=240):
    """A step in wet mud."""
    n_ = ns(d); u = np.arange(n_) / n_; x = shape(r.standard_normal(n_), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (f * (1 + 2.4 * np.sin(np.pi * np.interp(T, u * d, u)) ** 2))[None, :]) / 0.55) ** 2), 512, 128); return fades(x * np.sin(np.pi * u) ** 0.7 * (0.6 + 0.4 * np.sin(TAU * 38 * u * d)), 0.006, 0.03)


def whale(d, r):
    """A long song that slides down and up again."""
    n_ = ns(d); t = np.arange(n_) / SR; u = t / d; f = 300 * (1 - 0.42 * np.sin(np.pi * u) + 0.55 * np.clip(u - 0.6, 0, 1) ** 1.3 * 2) * (1 + 0.012 * np.sin(TAU * 5.2 * t)); p = phase(f); return fades((np.sin(p) + 0.5 * np.sin(2 * p) + 0.25 * np.sin(3 * p) + 0.12 * np.sin(5 * p)) * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.5, 0.05, 0.15)


def ping_(r, f=1318.5, d=0.9, two_=True):
    """The message sound of a phone."""
    t = tt(d); y = (np.sin(TAU * f * t) + 0.3 * np.sin(TAU * 2 * f * t) + 0.12 * np.sin(TAU * 3.01 * f * t)) * np.exp(-t / 0.16)
    if two_: m = ns(0.085); y[m:] += ((np.sin(TAU * f * 1.4983 * t) + 0.3 * np.sin(TAU * 2.9966 * f * t)) * np.exp(-t / 0.20))[: len(t) - m] * 0.9
    return fades(y, 0.002, 0.1)


def pinger(d=1.3, f=1080): t = tt(d); return fades((np.sin(TAU * f * t) + 0.12 * np.sin(TAU * 2 * f * t)) * np.exp(-t / 0.30), 0.004, 0.2)


def zap_(r, d=0.5):
    """A cable that parts: crack, then the current dies."""
    n_ = ns(d); t = np.arange(n_) / SR; x = bp(r.standard_normal(n_), 900, 9500, 1) * (r.random(n_ // 160 + 1).repeat(160)[:n_] > 0.55) * np.exp(-t / 0.10) * 1.4 + np.tanh(np.sin(phase(120 * np.exp(-t / 0.35))) * 4) * 0.45 * np.exp(-t / 0.16); x[: ns(0.02)] += hp(r.standard_normal(ns(0.02)), 1200) * 2.2 * np.exp(-tt(0.02) / 0.004)[: ns(0.02)]; return fades(x, 0.0004, 0.05)


def motor(d, r, f0=52, f1=60, mud=0.6):
    """An electric motor turning slowly, with mud on the wheels."""
    n_ = ns(d); t = np.arange(n_) / SR; f = f0 + (f1 - f0) * t / d; p = phase(f); y = sum(np.sin(k * p + k) / k for k in (1, 2, 3, 4, 6, 8, 12)) * 0.5 + 0.18 * np.sin(phase(f * 11.03)); w = lp(colored(n_, r, 0.9), 900, 2) * (0.5 + 0.5 * np.sin(TAU * 3.1 * t)) * mud * 2; return fades(lp(y, 1500, 1) + w, 0.06, 0.08)


def marker(r, d=0.16):
    """A felt pen on a whiteboard."""
    n_ = ns(d); u = np.arange(n_) / n_; f = 1650 + 500 * np.sin(np.pi * u) + r.uniform(-150, 150); return fades((np.sin(phase(f * np.ones(n_) + 60 * smooth_noise(n_, r, 60))) * 0.5 + bp(r.standard_normal(n_), 2200, 6500, 1) * 0.8) * np.sin(np.pi * u) ** 0.5, 0.004, 0.012)


def build():
    b = S3.Bus(); a = b.a
    def room(t0, t1, x, lv, fi=0.10, fo=0.10): a("room", fades(x(t1 - t0 + 0.08), fi, fo), t0, lv, 0, 0)
    def env(x, pts): return np.stack([gate(q, pts) for q in x]) if np.ndim(x) == 2 else gate(x, pts)
    flat = lambda x: x[0] if np.ndim(x) == 2 else x
    whip = lambda t, l=-20.5: a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), t - 0.20, l)
    hum = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.10 * np.sin(TAU * 100 * tt(d)))
    sea = lambda d: two(lambda: bp(colored(ns(d), r_(), 1.1), 110, 1500, 1) * (0.60 + 0.40 * smooth_noise(ns(d), r_(), 0.7)))
    deep_ = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.7), 240, 2) + 0.25 * reson(colored(ns(d), r_(), 1.0), 96, 7) * (0.7 + 0.3 * smooth_noise(ns(d), r_(), 1.2)))
    crowd = lambda d: sum((np.stack([lp(G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8), 2600, 1)] * 2) if np.ndim(G.babble(0.3, r_(), f, s)) == 1 else G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8)) for k, (f, s) in enumerate(((120, 1.0), (205, 1.12), (150, 1.04), (235, 1.18))))
    gulls = lambda t, l=-28, p=0.3: [a("gull", squeak(r_(), 1500, 1050, 0.17) + 0.4 * squeak(r_(), 3000, 2100, 0.17), t + q, l - k, p, 0.4) for k, q in enumerate((0, 0.24, 0.45))]
    bub = lambda d, l, t, p=0.0, rate=26, lo=260, hi=1300: a("bubbles", G.bubbles(d, r_(), rate, lo, hi), t, l, p, 0.3)
    # ---------------------------------------------------------- rooms
    for k0, k1 in (("01", "08b"), ("13", "16")): room(c[k0], e[k1], hum, -42, 0.02 if k0 == "01" else 0.1)
    for k0, k1, l in (("11", "12", -39), ("17", "18", -38), ("20", "27", -37.5), ("31", "34b", -38.5), ("43", "43", -39), ("46", "49b", -37)): room(c[k0], e[k1], sea, l)
    for k0, k1, l in (("09", "10", -33), ("19", "19", -32), ("28", "30", -32), ("35", "42", -33), ("44", "44b", -32)): room(c[k0], e[k1], deep_, l)
    room(c["45"], e["45"], hum, -40); room(c["50"], END, hum, -41)
    gulls(c["17"] + 0.25, -31, -0.4); gulls(c["20"] + 0.9, -29, 0.4); gulls(c["23a"] + 0.6, -32, -0.4); gulls(c["27"] + 0.8, -31, 0.4); gulls(c["46"] + 0.2, -32, 0.4)
    # ---------------------------------------------------------- 01-03b wheels off, wheels on
    st = [0.17 + k / 1.55 for k in range(2)]                                                                              # his arm goes up and down 1.55 times a second
    for t in (0.02, *st): a("wrench", metal(r_(), 880, 0.35, 0.07, 1.2), t, -21.5, -0.15, 0.22); a("ratchet", ratchet(r_(), 5, 0.20), t + 0.10, -26, -0.15, 0.15)
    a("nut falls", G.clink(r_(), 2600, 0.12), 0.72, -25, 0.2, 0.3); t = 1.12; a("truck drops", hit(r_(), 54, 0.8, 1.3, 1.4), t, -14, 0.05, 0.25); a("truck drops", G.rattle(0.55, r_(), 34, None, heavy=True), t + 0.02, -21, 0.1, 0.25); a("springs", G.creak(0.45, r_(), 90, 150), t + 0.10, -25, 0.1, 0.2); a("chirp", G.bird_chirps(0.3, r_(), 6), 0.55, -29, 0.2, 0.2)
    a("wheels roll", lp(colored(ns(0.95), r_(), 1.0), 700, 2) * (0.6 + 0.4 * np.sin(TAU * 7 * tt(0.95))), t, -25, 0.3, 0.15)
    for k in range(4): a("steps", tread(r_(), 0.9), c["02"] + 0.05 + 0.24 * k, -25, -0.2 + 0.2 * k, 0.2)
    for k in range(3): t = c["03"] + 0.13 + k / 1.9; a("wrench", metal(r_(), 1020, 0.35, 0.07, 1.2), t, -21, -0.1, 0.22); a("ratchet", ratchet(r_(), 6, 0.20), t + 0.10, -25.5, -0.1, 0.15)
    t = c["03b"]; a("over the submarine", G.whoosh(0.8, r_(), 0.25, 250, 1900, 0.9, 0.3), t - 0.12, -23); [a("shine", ding(r_(), f, 0.8), t + q, -25, p, 0.5) for q, f, p in ((0.55, 2093, 0.3), (0.82, 2637, -0.3), (1.05, 3136, 0))]; a("chirp", G.bird_chirps(0.35, r_(), 6), t + 0.30, -28, -0.3, 0.2)
    # ---------------------------------------------------------- 04-07 the boss and his whistle
    whip(c["04"]); t = c["04"]; a("whistle", tweet(0.22, r_()), t + 0.03, -19.5, 0.35, 0.3); a("whistle", tweet(0.33, r_()), t + 0.30, -18.5, 0.15, 0.3)
    for k in range(3): a("boss steps", tread(r_(), 1.5), t + 0.02 + 0.21 * k, -21, 0.5 - 0.15 * k, 0.3)
    a("skid", squeak(r_(), 1500, 2100, 0.16), t + 0.62, -22, 0.1, 0.3); a("whistle dies", tweet(0.16, r_(), 2780, 26, -0.45, True), t + 0.62, -24, 0, 0.3); t = c["05"]
    a("gasp", env(two(lambda: bp(r_().standard_normal(ns(0.34)), 900, 5200, 1)), [(0, 0.1), (0.24, 1), (0.34, 0)]), t + 0.12, -23, 0, 0.1); a("whistle goes in", suck(0.26, r_(), 500, 2600), t + 0.20, -22, 0, 0.15); a("whistle goes in", pop(r_(), 300, 0.12), t + 0.44, -19, 0, 0.2)
    a("gulp", hmm(r_(), 118, [(0, "u"), (0.12, "o"), (0.26, "u")], [(0, 1.0), (0.10, 1.6), (0.26, 0.7)], 0.28, 0.95, 0.15), t + 0.66, -19, 0, 0.12); a("gulp", G.bubbles(0.28, r_(), 50, 220, 800), t + 0.72, -23, 0, 0.1); a("lands in his belly", G.clink(r_(), 1700, 0.14), t + 1.04, -23, 0, 0.35)
    a("hiccup", hmm(r_(), 260, [(0, "i"), (0.07, "a")], [(0, 1.0), (0.07, 1.7)], 0.08, 1.0, 0.2), t + 1.18, -23, 0, 0.1); a("whistle hiccup", tweet(0.11, r_(), 3000, 40, 0.10), t + 1.20, -18.5, 0, 0.3); a("whistle hiccup", tweet(0.07, r_(), 3200, 40, 0.12), t + 1.45, -21.5, 0, 0.3)
    whip(c["06"], -22); a("gust of the yell", G.whoosh(0.8, r_(), 0.2, 180, 900, 1.0, 0.4), c["06"], -27)
    toot = lambda t, d=0.09, l=-22.5, p=0.05, f=2850: a("whistle in his belly", tweet(d, r_(), f, 40, 0.06), t, l, p, 0.3)
    toot(W(2, 0) - 0.06, 0.07); toot(W(2, 3) + 0.30, 0.10, -23.5); toot(W(2, 4) - 0.05, 0.08, -23); toot(W(2, 7) + 0.42, 0.20, -20)
    t = c["07"]; a("kick", hit(r_(), 95, 0.35, 0.8, 1.3), t + 0.10, -17, -0.1, 0.2); a("kick", metal(r_(), 420, 0.5, 0.10, 1.2), t + 0.11, -20, -0.1, 0.25)
    for k in range(6): a("squeaky wheel", squeak(r_(), 1050 + 380 * (k % 2), 1500 + 260 * (k % 2), 0.12), t + 0.24 + 0.165 * k, -21.5 - 0.5 * k, 0.2 * (-1) ** k, 0.25)
    # ---------------------------------------------------------- 08-12 the deepest submarine, a cable, a dark island
    whip(c["08"]); t = c["08"]; a("banner", G.flag_flutter(0.6, r_()), t + 0.05, -27, 0.1, 0.2); a("clapping", G.applause(1.5, r_(), 9), t + 0.15, -30, 0.2, 0.3); a("tap tap", metal(r_(), 520, 0.4, 0.09, 0.9), t + 0.62, -24, 0.2, 0.35); toot(t + 0.90, 0.10, -23.5, -0.3); [a("shine", ding(r_(), f, 0.8), t + q, -27, 0.2, 0.5) for q, f in ((0.35, 2093), (1.2, 2637))]
    t = c["08b"]; a("stick on the map", G.clink(r_(), 1500, 0.07), t + 0.24, -21, 0.2, 0.2); a("stick runs along", bp(r_().standard_normal(ns(0.8)), 900, 4200, 1) * 0.6 * np.sin(np.pi * tt(0.8) / 0.8), t + 0.45, -31, 0.2, 0.15); a("stick on the map", G.clink(r_(), 1700, 0.07), t + 1.36, -22, 0.35, 0.2); toot(t + 1.69, 0.10, -23, -0.3)
    t = c["09"]; sn_ = c["10"] + 0.12; a("light in the cable", two(lambda: np.sin(TAU * 220 * tt(0.95)) * 0.5 + np.sin(TAU * 440.7 * tt(0.95)) * 0.3 + 0.2 * bp(r_().standard_normal(ns(0.95)), 3000, 8000, 1) * (0.5 + 0.5 * np.sin(TAU * 9 * tt(0.95)))), t, -30, 0, 0.3); a("anchor drags", G.chain_groan(0.90, r_())[0] if np.ndim(G.chain_groan(0.3, r_())) == 2 else G.chain_groan(0.90, r_()), t, -23, -0.2, 0.3); a("cable stretches", G.creak(0.34, r_(), 120, 330), sn_ - 0.34, -23, 0, 0.25)
    a("SNAP", zap_(r_()), sn_, -15, 0, 0.3); a("SNAP", metal(r_(), 340, 0.6, 0.12, 1.5), sn_, -18, 0, 0.4); bub(0.5, -23, sn_ + 0.05, 0, 60, 300, 1700); a("light dies", slide(r_(), 620, 90, 0.42, 0.7, 0), sn_ + 0.05, -25, 0, 0.3)
    t = c["11"]; a("crickets", G.crickets(e["12"] - t, r_()), t, -36, 0.2, 0.2); a("owl", hmm(r_(), 330, [(0, "u"), (0.35, "u")], [(0, 1.0), (0.10, 1.12), (0.35, 0.9)], 0.38, 1.1, 0.2), t + 0.95, -30, -0.4, 0.5)
    k = 0
    while t + 0.10 + 0.31 * k < e["12"] - 0.12: a("still loading", ding(r_(), (1760, 1975)[k % 2], 0.18), t + 0.10 + 0.31 * k, -29 - (k % 2), 0.35 * (-1) ** k, 0.3); k += 1
    t = c["12"]; [a("sigh", hmm(r_(), f, [(0, "a"), (0.4, "o")], [(0, 1.15), (0.45, 0.75)], 0.46, s, 0.5), t + q, -26, p, 0.25) for q, f, s, p in ((0.12, 180, 1.05, -0.3), (0.55, 240, 1.15, 0.3))]; [a("shakes the phone", G.rattle(0.12, r_(), 40), t + 0.18 + 0.2 * j, -29, 0.4, 0.1) for j in range(4)]
    # ---------------------------------------------------------- 13-16 the youngest engineer
    whip(c["13"]); g = c["13"]; pop_ = 19.97; a("gum grows", squeak(r_(), 240, 640, pop_ - g - 0.18) * np.linspace(0.3, 1, ns(pop_ - g - 0.18)), g + 0.10, -30, 0.3); a("gum pops", pop(r_(), 520, 0.10), pop_, -22.5, 0.1, 0.25); a("gum pops", bp(r_().standard_normal(ns(0.06)), 700, 6000, 1) * np.exp(-tt(0.06) / 0.01), pop_, -25, 0.1, 0.2); a("grumbling", G.babble(0.45, r_(), 120, 1.0, 5.5, 0.9), pop_ + 0.10, -31, 0, 0.2)
    t = c["14"] + 0.52; a("box comes down", G.whoosh(0.34, r_(), 0.22, 300, 1500, 0.9, 0.08), t - 0.24, -24, 0.2); a("BOX", hit(r_(), 78, 0.5, 1.1, 1.3), t, -15, 0.1, 0.25); a("BOX", paper_(r_(), 0.30), t, -20, 0.1, 0.2); a("things jump", G.rattle(0.38, r_(), 32), t + 0.02, -24, 0.3, 0.2); a("mean chuckle", ha(r_(), 150, 4, 5.0, 1.0, "a"), t + 0.72, -26, -0.3, 0.2)
    t = c["15"]; whip(t, -23); a("wagging", G.whoosh(0.2, r_(), 0.1, 600, 2200, 0.7, 0.05), t + 0.12, -27, 0.3); a("wagging", G.whoosh(0.2, r_(), 0.1, 600, 2200, 0.7, 0.05), t + 0.45, -27, 0.3); toot(W(6, 1) + 0.12, 0.10, -23, 0.2); toot(W(6, 2) + 0.16, 0.10, -23.5, 0.2)
    for k in range(3): t = c["16"] + 0.10 + 0.40 * k; a("wrench", metal(r_(), 1080 + 60 * k, 0.32, 0.07, 1.2), t, -21.5, -0.1, 0.22); a("ratchet", ratchet(r_(), 6, 0.18), t + 0.09, -25.5, -0.1, 0.15)
    a("shine", ding(r_(), 3136, 0.8), c["16"] + 0.96, -25, 0, 0.5)
    # ---------------------------------------------------------- 17-19 smooth like a whale
    whip(c["17"], -22); t = c["17"]
    for k in range(6): a("polish", squeak(r_(), 1500 + 260 * (k % 2), 2100 + 300 * (k % 2), 0.13), t + 0.05 + 0.20 * k, -26, -0.3 + 0.12 * k, 0.3)
    [a("shine", ding(r_(), f, 0.8), t + q, -25, 0.3, 0.5) for q, f in ((0.40, 2093), (0.70, 2637), (1.00, 3136))]
    t = c["18"]; a("slides in", G.whoosh(0.7, r_(), 0.3, 160, 900, 1.0, 0.3), t - 0.18, -21); a("SPLASH", G.splash_big(r_()), t + 0.02, -15.5, 0, 0.25); a("SPLASH", env(two(lambda: bp(r_().standard_normal(ns(0.85)), 500, 6000, 1)), [(0, 0.8), (0.15, 1), (0.85, 0)]), t + 0.04, -21, 0, 0.2)
    t = c["19"]; a("whale", whale(1.35, r_()), t + 0.10, -18.5, 0.2, 0.7); a("whale answers", whale(0.7, r_()) * 1.0, t + 1.28, -24, -0.4, 0.7); bub(1.7, -25, t, 0.0, 20, 300, 1300)
    # ---------------------------------------------------------- 20-22 twice as fast, and a parking ticket
    t = c["20"]; x = passby(1.7, r_(), 0.62, 96, 1.4); a("the fast one goes by", x, t - 0.02, -16, 0.1, 0.15); a("spray", env(two(lambda: bp(r_().standard_normal(ns(1.5)), 600, 6500, 1) * (0.7 + 0.3 * smooth_noise(ns(1.5), r_(), 20))), [(0, 0.2), (0.6, 1), (1.5, 0.12)]), t, -18, 0.2, 0.15); a("cheering", G.hurrah(r_(), 190, 1.08), t + 0.55, -26, -0.3, 0.35)
    a("wave hits the quay", G.splash_big(r_()) * 0.8, c["20"] + 0.86, -19.5, 0, 0.2); a("wave hits the quay", env(two(lambda: bp(r_().standard_normal(ns(0.6)), 600, 6000, 1)), [(0, 0.6), (0.1, 1), (0.6, 0)]), c["20"] + 0.86, -23)
    t = c["21"]; a("motor", motor(1.7, r_(), 46, 40, 0.9), t, -24, 0, 0.1); [a("drip", G.bubbles(0.10, r_(), 34, 700, 1900), t + 0.05 + 0.13 * k, -25, 0.4 * (-1) ** k, 0.25) for k in range(6)]; a("squeaky wheel", squeak(r_(), 1100, 1500, 0.14), t + 0.28, -24, -0.1, 0.25); a("squeaky wheel", squeak(r_(), 1100, 1500, 0.14), t + 0.64, -24, -0.1, 0.25); a("water runs off", env(two(lambda: bp(r_().standard_normal(ns(0.8)), 700, 5000, 1)), [(0, 1), (0.8, 0.2)]), t, -28)
    t = c["22"]; [a("writing", marker(r_(), 0.07), t + 0.03 + 0.09 * k, -28, 0.1, 0.1) for k in range(4)]; a("SLAP", hit(r_(), 210, 0.18, 0.5, 1.8), t + 0.48, -17, -0.1, 0.2); a("SLAP", paper_(r_(), 0.16), t + 0.47, -19, -0.1, 0.2); a("done", ding(r_(), 1568, 0.5), t + 0.62, -25, 0, 0.4)
    # ---------------------------------------------------------- 23a-26 the island laughs
    room(c["23a"], e["25"], crowd, -36); t = c["23a"]
    for f, k, p, s, v, q in ((215, 6, -0.6, 1.12, "a", 0.03), (265, 6, -0.1, 1.16, "A", 0.16), (125, 5, 0.5, 0.98, "o", 0.28), (180, 5, 0.2, 1.05, "a", 0.60)): a("laughing", ha(r_(), f, k, 5.6, s, v), t + q, -24, p, 0.25)
    a("photo", G.clink(r_(), 2300, 0.05), t + 0.40, -23, 0.4, 0.2); a("photo", G.clink(r_(), 2100, 0.05), t + 0.82, -24, -0.4, 0.2); t = c["23"]
    for k in range(5): a("paint brush", bp(r_().standard_normal(ns(0.16)), 700, 3600, 1) * np.sin(np.pi * tt(0.16) / 0.16), t + 0.05 + 0.22 * k, -25, 0.15 * (-1) ** k, 0.15)
    a("child giggles", ha(r_(), 380, 5, 6.5, 1.4, "i"), t + 0.72, -25, 0.2, 0.25); t = c["24"]
    for k in range(5): a("running feet", tread(r_(), 0.7), t + 0.04 + 0.17 * k, -26, 0.3 - 0.1 * k, 0.2)
    a("everybody wants the other one", G.hurrah(r_(), 210, 1.1), t + 0.15, -26, 0.4, 0.3); t = c["25"]; a("one step", tread(r_(), 1.4), t + 0.10, -21, 0, 0.25); a("one step", tread(r_(), 1.4), t + 0.34, -21, 0, 0.25); a("gulp", hmm(r_(), 150, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.7), (0.18, 1.5)], 0.2), t + 0.62, -25, 0)
    t = c["26"]; [a("coins", G.clink(r_(), 2700 + 260 * (k % 3), 0.09), t + 0.08 + 0.11 * k, -23 - (k % 2), -0.3 + 0.1 * k, 0.25) for k in range(7)]; [a("money", paper_(r_(), 0.10), t + 0.12 + 0.16 * k, -27, 0.2, 0.15) for k in range(5)]; a("friends laugh", ha(r_(), 160, 5, 5.4, 1.0, "a"), t + 0.30, -26, 0.4, 0.25); a("friends laugh", ha(r_(), 195, 4, 5.8, 1.06, "o"), t + 0.52, -27, -0.4, 0.25)
    # ---------------------------------------------------------- 27-30 the big dive
    whip(c["27"], -22); t = c["27"]; room(t, e["27"], crowd, -34); a("cheering", G.hurrah(r_(), 200, 1.1), t + 0.05, -24, 0.3, 0.35); a("horn", honk(r_(), 0.55, 147), t + 0.08, -20, -0.3, 0.45); a("they go under", G.splash_big(r_()) * 0.8, t + 0.55, -20, 0.2, 0.25); a("they go under", G.bubbles(1.1, r_(), 70, 200, 1200), t + 0.55, -21, 0, 0.3)
    t = c["28"]; bub(e["29"] - t, -22.5, t, 0, 34, 240, 1300); a("water closes", lp(G.whoosh(0.9, r_(), 0.15, 160, 900, 1.1, 0.5), 900, 2), t - 0.05, -22); a("motors", motor(1.9, r_(), 62, 56, 0.3), t, -30); [a("sonar", pinger(), t + q, -24, p, 0.8) for q, p in ((0.10, -0.3), (1.05, 0.3))]
    t = c["29"]; a("motor gives up", slide(r_(), 190, 48, 0.85, 1.2, 0.02), t + 0.12, -23, 0, 0.3); a("sinks", lp(G.whoosh(1.3, r_(), 0.6, 120, 500, 1.1, 0.4), 700, 2), t + 0.15, -23); a("hull creaks", G.creak(0.6, r_(), 60, 95), t + 0.62, -25, 0.1, 0.5); th = c["30"] + 0.36 * (e["30"] - c["30"])
    a("THUD", hit(r_(), 42, 0.9, 1.5, 0.5), th, -15, 0, 0.35); a("THUD", lp(G.rattle(0.5, r_(), 26, None, heavy=True), 1500, 2), th + 0.03, -23, 0, 0.35); a("mud", squelch(r_(), 0.36, 160), th + 0.02, -21, 0, 0.3); a("creak", G.creak(0.45, r_(), 50, 80), th + 0.46, -26, 0.1, 0.5); bub(0.9, -25, th + 0.1, 0, 22, 260, 900)
    # ---------------------------------------------------------- 31-34b silence; the boss is thrilled
    t = c["31"]; a("flag rope", metal(r_(), 1500, 0.25, 0.05, 0.6), t + 0.30, -29, 0.4, 0.3); a("little waves", G.water_bed(e["33"] - t, r_()), t, -33); a("someone coughs", hmm(r_(), 140, [(0, "a"), (0.08, "o")], [(0, 1.2), (0.09, 0.7)], 0.10, 1.0, 0.8), t + 0.62, -28, -0.4, 0.4); a("someone coughs", hmm(r_(), 135, [(0, "a"), (0.08, "o")], [(0, 1.1), (0.09, 0.7)], 0.10, 1.0, 0.8), t + 0.76, -29, -0.4, 0.4)
    t = c["32"]; a("the radio says nothing", bp(colored(ns(1.1), r_(), 0.2), 600, 3200, 1) * (0.5 + 0.5 * smooth_noise(ns(1.1), r_(), 9)), t + 0.02, -31, 0.2, 0.1); t = c["33"]; [a("radar", ding(r_(), 1175, 0.5), t + 0.06 + 0.46 * k, -23.5, 0.1, 0.4) for k in range(3)]; a("chuckle", ha(r_(), 175, 4, 5.6, 1.03, "a"), t + 0.72, -26, -0.2, 0.2)
    whip(c["34"], -22); t = c["34"]; [a("he dances", tread(r_(), 1.6), t + 0.10 + 0.235 * k, -22, 0.3 * (-1) ** k, 0.2) for k in range(7)]; a("belly laugh", ha(r_(), 170, 6, 5.6, 1.02, "a"), t + 0.12, -24.5, -0.2, 0.25); toot(W(16, 0) - 0.05, 0.07, -23); toot(W(16, 2) + 0.24, 0.08, -23.5)
    t = c["34b"]; [a("marker", marker(r_(), 0.13), t + 0.05 + 0.15 * k, -24, 0.3, 0.15) for k in range(7)]; bl_ = W(16, 7) + 0.40
    [a("he laughs and whistles", tweet(0.11, r_(), 2750 + 70 * k, 38, 0.10), bl_ + 0.13 * k, -20.5 - 0.7 * k, 0.05, 0.3) for k in range(4)]
    # ---------------------------------------------------------- 35-40 mud: his wheels roll, the smooth one is stuck
    t = c["35"]; a("switch", G.clink(r_(), 1300, 0.06), t + 0.72, -21, 0, 0.2); go = 52.5; a("motor starts", motor(e["37"] - go, r_(), 40, 74, 1.0), go, -20.5, 0, 0.12); [a("mud flies", splat(r_()), go + 0.05 + 0.09 * k, -24, 0.4 * (-1) ** k, 0.2) for k in range(5)]; a("lamps on", ding(r_(), 1568, 0.4), t + 0.35, -27, 0.1, 0.5)
    k = 0
    while c["36"] + 0.11 * k < e["37"] - 0.1: a("wheels in the mud", squelch(r_(), 0.16, 200 + 60 * (k % 3)), c["36"] + 0.11 * k, -24 - (k % 3), 0.35 * (-1) ** k, 0.15); k += 1
    a("rolls by", G.whoosh(1.0, r_(), 0.55, 120, 800, 1.0, 0.3), c["36"] + 0.10, -21); a("there it is", ding(r_(), 2093, 0.7), c["37"] + 0.45, -25, 0.2, 0.5); a("there it is", ding(r_(), 2637, 0.7), c["37"] + 0.55, -25, 0.2, 0.5); a("dead cable sparks", sizzle(r_(), 0.20), c["37"] + 0.30, -28, 0.3, 0.3)
    t = c["38"]; ld = t + 0.62 * (e["38"] - t); a("comes down", lp(G.whoosh(1.2, r_(), 1.0, 120, 700, 1.0, 0.1), 900, 2), t, -21); a("lies down", hit(r_(), 38, 1.0, 1.6, 0.4), ld, -15.5, 0, 0.35); a("lies down", squelch(r_(), 0.60, 130), ld + 0.02, -18, 0, 0.3); bub(0.7, -24, ld + 0.08, 0, 30, 160, 700)
    t = c["39"]; a("mud climbs", squelch(r_(), 0.95, 170), t + 0.02, -20, 0, 0.25); a("mud climbs", G.bubbles(0.95, r_(), 26, 120, 480), t + 0.05, -21, 0, 0.25); a("uh oh", hmm(r_(), 170, [(0, "a"), (0.16, "o")], [(0, 1.3), (0.18, 0.85)], 0.20, 1.0, 0.3), t + 0.62, -26, 0.1, 0.3)
    t = c["40"]; a("full power", spool_(0.90, r_()), t, -21, 0.1, 0.15); [a("mud flies", splat(r_()), t + 0.04 + 0.10 * k, -22 - 0.4 * k, 0.4 * (-1) ** k, 0.2) for k in range(8)]; a("deeper", squelch(r_(), 0.5, 120), t + 0.42, -19, 0, 0.3)
    # ---------------------------------------------------------- 41-43 click, light, ping
    t = c["41"]; sp = 60.28; a("arm", squeak(r_(), 300, 420, 0.34), t + 0.10, -28, 0, 0.3); a("CLICK", metal(r_(), 900, 0.4, 0.07, 1.6), sp, -17, 0, 0.3); a("CLICK", hit(r_(), 120, 0.25, 0.7, 1.4), sp, -18, 0, 0.2); a("spark", sizzle(r_(), 0.42), sp + 0.01, -20, 0, 0.25); a("light is back", shimmer_(r_(), 0.7, 2300), sp + 0.06, -23, 0, 0.5); a("light is back", slide(r_(), 180, 880, 0.45, 0.8, 0), sp + 0.05, -25, 0, 0.3)
    t = c["42"]; a("light runs home", G.whoosh(0.95, r_(), 0.6, 500, 5200, 0.8, 0.15), t - 0.03, -19, -0.2, 0.2); a("light runs home", slide(r_(), 700, 2600, 0.80, 0.9, 0), t, -26, 0, 0.3); a("light runs home", shimmer_(r_(), 0.8, 2800), t + 0.02, -25, 0, 0.5)
    w = W(19, 12); a("PING", ping_(r_(), 1318.5), w - 0.01, -15.5, 0, 0.35); f_ = (1174.7, 1568, 1318.5, 1760, 1046.5, 1975.5)
    for k in range(4): a("ping", ping_(r_(), f_[k % 6]), w - 0.34 + 0.09 * k, -24 + k, -0.5 + 0.33 * k, 0.4)
    for k in range(6): a("ping", ping_(r_(), f_[(k + 2) % 6]), w + 0.14 + 0.085 * k, -20.5 - 0.5 * k, 0.6 * (-1) ** k, 0.45)
    a("cheering", G.hurrah(r_(), 230, 1.12), w + 0.16, -21, 0.2, 0.35); a("cheering", G.hurrah(r_(), 170, 1.02), w + 0.22, -22, -0.3, 0.35)
    # ---------------------------------------------------------- 44-47 the mud lets go; the soap; the boss goes live
    t = c["44"]; pp = t + 1.05; a("it pulls", G.creak(0.95, r_(), 60, 210), t + 0.08, -22, 0, 0.35); a("it pulls", squelch(r_(), 0.95, 150), t + 0.08, -21, 0, 0.3); a("POP", mudpop(r_()), pp - 0.20, -13.5, 0, 0.35); a("POP", hit(r_(), 48, 0.8, 1.3, 0.6), pp, -16, 0, 0.3); [a("mud falls", splat(r_()), pp + 0.20 + 0.10 * k, -24, 0.5 * (-1) ** k, 0.25) for k in range(4)]
    d = c["45"] - pp; a("up it goes", slide(r_(), 220, 1500, d, 1.1), pp + 0.05, -21, 0, 0.25); a("up it goes", G.whoosh(d + 0.1, r_(), d - 0.15, 200, 2400, 0.9, 0.12), pp + 0.05, -20); a("bubbles", G.bubbles(d, r_(), 90, 300, 1900), pp + 0.05, -20, 0, 0.3)
    t = c["45"]; a("scrubbing", squeak(r_(), 700, 1000, 0.10), t + 0.03, -26, -0.1, 0.25); a("squeeze", squeak(r_(), 420, 1300, 0.13), t + 0.11, -22, 0, 0.25); a("soap!", pop(r_(), 420, 0.12), t + 0.24, -16.5, 0, 0.3); a("soap!", slide(r_(), 700, 2300, 0.42, 0.8), t + 0.26, -21.5, 0.1, 0.3); a("bath", G.bubbles(0.8, r_(), 30, 500, 1700), t + 0.02, -28, 0.1, 0.3)
    t = c["46"]; a("ping", ping_(r_(), 1318.5), t + 0.10, -21, 0.2, 0.3); [a("comb", bp(r_().standard_normal(ns(0.12)), 2500, 8000, 1) * np.sin(np.pi * tt(0.12) / 0.12), t + 0.30 + 0.17 * k, -27, -0.1, 0.1) for k in range(3)]; a("tie", squeak(r_(), 600, 760, 0.10), t + 0.82, -29, 0, 0.1)
    t = c["47"]; a("LIVE", ding(r_(), 1568, 0.5), t + 0.03, -21, 0, 0.35); a("LIVE", ding(r_(), 2093, 0.7), t + 0.13, -20.5, 0, 0.35); [a("hearts", pop(r_(), 700 + 110 * k, 0.07), t + 0.36 + 0.13 * k, -26, 0.4 * (-1) ** k, 0.25) for k in range(8)]; a("teeth", ding(r_(), 3136, 0.8), t + 0.62, -25, 0, 0.5); a("sea bubbles", G.bubbles(c["48"] - t - 0.65, r_(), 22, 130, 520), t + 0.65, -25, 0, 0.2)
    # ---------------------------------------------------------- 48-50 he realises; burst; home, live; through the roof
    t = c["48"]; bu = c["49"] + 0.30; d = bu - t; a("sea boils", env(two(lambda: G.bubbles(d + 0.1, r_(), 90, 110, 760)[0][: ns(d + 0.05)] if np.ndim(G.bubbles(0.1, r_(), 60)) == 2 else G.bubbles(d + 0.1, r_(), 90, 110, 760)[: ns(d + 0.05)]), [(0, 0.35), (d, 1)]), t, -18, 0, 0.2); a("rumble", env(two(lambda: lp(colored(ns(d), r_(), 1.5), 130, 2)), [(0, 0.1), (d, 1)]), t, -18, 0, 0.1); a("deck rattles", G.rattle(d, r_(), 24) * np.linspace(0.2, 1, len(flat(G.rattle(d, r_(), 24)))), t, -26, 0, 0.1)
    a("grin drops", slide(r_(), 760, 300, 0.28, 1.0), t + 0.22, -21, 0, 0.15); a("one very small whistle", tweet(0.10, r_(), 3000, 34, 0.05), 69.72, -21, 0, 0.25); a("one very small whistle", tweet(0.13, r_(), 3000, 34, -0.12), 69.96, -20.5, 0, 0.25)
    a("BURST", hit(r_(), 46, 1.0, 1.5, 1.2), bu, -12, 0, 0.3); a("BURST", G.splash_big(r_()), bu, -14, 0, 0.3); a("BURST", env(two(lambda: bp(r_().standard_normal(ns(1.1)), 350, 6000, 1)), [(0, 1), (0.25, 0.7), (1.1, 0)]), bu, -18, 0, 0.2); a("whale laughs", whale(0.6, r_()), bu + 0.18, -25, 0.3, 0.5)
    scream = lambda d, b_, f: hmm(r_(), b_, [(0, "a"), (d * 0.5, "A"), (d, "a")], f, d, 1.04, 0.2)
    a("boss flies off", scream(0.56, 330, [(0, 0.9), (0.12, 1.55), (0.56, 1.35)]), bu + 0.06, -18, 0.1, 0.35); a("whistle all the way", tweet(0.55, r_(), 2600, 30, 0.22), bu + 0.08, -21.5, 0.1, 0.4); t = c["49b"]; d = c["50"] - t; a("flies home", G.whoosh(d + 0.2, r_(), 0.42, 350, 2600, 0.8, 0.3), t - 0.05, -19, 0, 0.2); a("still filming", scream(d - 0.05, 350, [(0, 1.45), (0.3, 1.2), (d, 1.0)]), t + 0.02, -19.5, 0.1, 0.45); a("whistle all the way", tweet(d - 0.1, r_(), 3150, 30, -0.20), t + 0.04, -22, 0.1, 0.45); a("hearts", pop(r_(), 800, 0.07), t + 0.22, -25, 0.3, 0.3); a("hearts", pop(r_(), 950, 0.07), t + 0.41, -25, -0.3, 0.3); gulls(t + 0.35, -27, 0.4)
    t = c["50"]; h = t + 0.24; a("falling", slide(r_(), 1500, 480, 0.28, 1.4), t - 0.03, -20.5, 0.1, 0.4); a("through the roof", hit(r_(), 62, 0.6, 1.3, 1.5), h, -13, 0.1, 0.25); a("through the roof", G.timber_tear(r_(), 0.40), h, -17, 0.1, 0.25); a("tiles", G.rattle(0.40, r_(), 30, None, heavy=True), h + 0.08, -22, 0.2, 0.3); a("phone lands", G.clink(r_(), 1900, 0.10), h + 0.30, -24, 0.2, 0.3); a("ratchet", ratchet(r_(), 5, 0.16), h + 0.34, -25, -0.15, 0.15)
    ir = make_ir(0.55, 9, pre=0.008, hf=1.3); x = b.x[:, :N] + 0.8 * convolve_st(b.w[:, :N], ir)[:, :N]; n_ = ns(END); tail = x[:, n_:n_ + ns(0.5)].copy(); x[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5 * 0.7                       # the echo of the crash runs on under the first words: no seam when it loops
    return x, b.log


def spool_(d, r):
    """A propeller that turns as fast as it can and gets nowhere."""
    n_ = ns(d); t = np.arange(n_) / SR; f = 70 + 120 * (1 - np.exp(-t / 0.25)); p = phase(f); return fades((np.tanh(sum(np.sin(k * p + k) / k ** 0.9 for k in range(1, 9))) * 0.5 + bp(r.standard_normal(n_), 150, 1400, 1) * 0.6) * (0.55 + 0.45 * np.sin(phase(f / 6))), 0.03, 0.05)


if __name__ == "__main__":
    import json, time
    t0 = time.time(); x, log = build(); write_wav("/home/claude/jet/sub/audio/sfx.wav", x[:, :ns(END + 0.3)] * 0.5, 24)          # stored 6 dB down so nothing clips
    json.dump(sorted(log), open("/home/claude/jet/sub/audio/sfx_log.json", "w")); print("sfx", len([q for q in log if q[1] != "room"]), "sounds", round(time.time() - t0, 1), "s, peak", np.abs(x).max())
