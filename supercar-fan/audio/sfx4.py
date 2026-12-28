"""Every sound on screen in the supercar film, made from scratch and placed on the frame where it happens."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/car"]
import plan                                                               # this film's pictures first; the older sounds read them from here too
import motion
sys.path[:0] = ["/home/claude/jet/train/audio"]
from sfx3 import *
import sfx3 as S3

END = plan.END; N = ns(END + 1.5); R = rng(4099); r_ = lambda: rng(int(R.integers(1 << 30))); S3.r_ = r_
c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
two = lambda f: np.stack([f(), f()])


def fan_(d, r, v0, v1=None, a=0.0, blades=13):
    """The fan: air chopped by blades, a whine above it.  v = turns per second at the start and at the end (a = seconds it takes)."""
    n_ = ns(d); t = np.arange(n_) / SR; v1 = v0 if v1 is None else v1; v = v0 + (v1 - v0) * np.clip(t / max(a, 1e-3), 0, 1) ** 1.4; p = np.cumsum(v) / SR * TAU; k = v / 45.0; o = []
    for ch in range(2):
        q = bp(colored(n_, r, 0.7), 180, 1500, 1) * (0.62 + 0.38 * np.sin(blades * p + 0.5 * ch)) + bp(r.standard_normal(n_), 1500, 6500, 1) * 0.30 * k; o.append((q + 0.16 * np.sin(blades * p) + 0.09 * np.sin(2 * blades * p) + 0.05 * np.sin(29 * p)) * np.clip(k, 0.05, 1.3) ** 0.8)
    return fades(np.stack(o), 0.02, 0.06)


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


def rasp_(r, d=0.085, up=True):
    """One stroke of the saw through metal."""
    n_ = ns(d); u = np.arange(n_) / n_; x = bp(r.standard_normal(n_), 1500, 8200, 1) * (0.55 + 0.45 * np.sign(np.sin(TAU * 170 * u * d * (1.25 if up else 1)))); y = sum(np.sin(TAU * f * u * d + f) * a for f, a in ((1870, .5), (2740, .4), (4130, .3))); return fades((x + 0.5 * y * np.abs(x)) * np.sin(np.pi * u) ** 0.6, 0.003, 0.008)


def honk(r, d=0.2, f=392): t = tt(d); p = phase(f * np.ones(len(t))); return fades(np.tanh(sum(np.sin(k * p) / k ** 0.7 for k in range(1, 10)) * 0.5), 0.006, 0.03)


def build():
    b = S3.Bus(); a = b.a
    def room(t0, t1, x, lv, fi=0.12, fo=0.12): a("room", fades(x(t1 - t0 + 0.1), fi, fo), t0, lv, 0, 0)
    def env(x, pts): return np.stack([gate(q, pts) for q in x]) if np.ndim(x) == 2 else gate(x, pts)
    whip = lambda t, l=-20.5: a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), t - 0.20, l)
    hum = lambda d: two(lambda: lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.10 * np.sin(TAU * 100 * tt(d)))
    sea = lambda d: two(lambda: bp(colored(ns(d), r_(), 1.1), 110, 1500, 1) * (0.65 + 0.35 * smooth_noise(ns(d), r_(), 0.7)))
    crowd = lambda d: sum((np.stack([lp(G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8), 2600, 1)] * 2) if np.ndim(G.babble(0.3, r_(), f, s)) == 1 else G.babble(d, r_(), f, s, 4.0 + k * 0.3, 0.8)) for k, (f, s) in enumerate(((120, 1.0), (205, 1.12), (150, 1.04), (235, 1.18))))
    def drive(k0, k1, v0=46, v1=None, l=-27, eng=None, le=-31):
        d = e[k1] - c[k0]; a("fan", fan_(d + 0.05, r_(), v0, v1, d), c[k0], l, 0, 0.05); a("engine", engine(d + 0.05, r_(), *(eng or (150, 170)), load=0.7), c[k0], le, 0, 0.05); a("wind", two(lambda: bp(colored(ns(d + 0.05), r_(), 0.7), 250, 3000, 1) * (0.75 + 0.25 * smooth_noise(ns(d + 0.05), r_(), 9))), c[k0], -31, 0, 0)
    # ---------------------------------------------------------- rooms
    room(0, c["20"], hum, -42, 0.02); room(c["20"], c["27"], sea, -39); room(c["27"], c["29"], sea, -38); room(c["35"], c["36"], sea, -40); room(c["38"], c["39"], hum, -40); room(c["49"], c["50"], sea, -38); room(c["50"], END, hum, -41)
    for t0, d, l in ((c["20"], 1.4, -34), (c["22"], 2.6, -32), (c["24"], 1.6, -32), (c["27"], 1.1, -34)): a("birds", G.bird_chirps(d, r_(), 1.5), t0, l, 0.3, 0.3)
    # ---------------------------------------------------------- 01-03 the hole, the fan
    k = 0
    while k / 10.4 < c["02"] - 0.05: a("sawing", rasp_(r_(), 0.085, k % 2 == 0), 0.005 + k / 10.4, -22.5, -0.15, 0.12); k += 1
    a("last tiles come down", G.rattle(0.60, r_(), 24, None, heavy=True) * np.linspace(1, 0.15, ns(0.60)), 0.0, -29, 0.1, 0.3)
    for t in (0.0, 0.45, 0.92): a("sparks", sizzle(r_(), 0.46), t, -25, -0.2)
    t = c["02"] + 0.20; a("piece drops", metal(r_(), 420, 0.8, 0.22, 1.4), t, -18, -0.1, 0.3); a("piece drops", tread(r_(), 1.2), t, -22, -0.1, 0.2); a("piece rolls", G.rattle(0.9, r_(), 26) * np.linspace(1, 0.25, ns(0.9))[: ns(0.9)], t + 0.10, -26, -0.35, 0.25); a("chirp", G.bird_chirps(0.3, r_(), 6), c["02"] + 0.55, -28, -0.4, 0.2)
    t = c["03"]; a("fan slides in", G.whoosh(0.6, r_(), 0.45, 200, 1500, 0.9, 0.1), t + 0.04, -24); a("fan slides in", squeak(r_(), 260, 420, 0.45), t + 0.12, -30); a("click", hit(r_(), 78, 0.35, 0.8, 1.6), t + 0.63, -16.5, 0, 0.2); a("click", metal(r_(), 760, 0.5, 0.10, 1.5), t + 0.64, -19, 0, 0.25); a("fan starts", fan_(1.10, r_(), 1, 34, 1.0), t + 0.85, -23, 0, 0.1); a("shine", shimmer_(r_(), 0.5, 2600), t + 0.72, -28, 0.1, 0.4)
    # ---------------------------------------------------------- 04-08 the boss and his coffee
    whip(c["04"])
    for k in range(3): a("boss steps", tread(r_(), 1.5), c["04"] + 0.02 + 0.22 * k, -21, -0.5 + 0.12 * k, 0.3)
    a("skid", squeak(r_(), 1500, 2100, 0.16), c["04"] + 0.66, -22, -0.1, 0.3); a("cup rattles", G.rattle(0.5, r_(), 26), c["04"] + 0.72, -26, 0, 0.2); a("coffee slops", G.bubbles(0.3, r_(), 60, 500, 1800), c["04"] + 0.74, -27, 0.1, 0.2)
    t = c["05"]; a("cheeks full", hmm(r_(), 190, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.18, 1.4)], 0.20, breath=0.2), t + 0.04, -24, 0, 0.1); x = two(lambda: bp(r_().standard_normal(ns(0.72)), 900, 7500, 1) * (0.7 + 0.3 * smooth_noise(ns(0.72), r_(), 40))); a("PFFFT", env(x, [(0, 1), (0.10, 0.9), (0.45, 0.55), (0.72, 0)]), t + 0.24, -16.5, 0, 0.12); a("PFFFT", G.bubbles(0.6, r_(), 110, 350, 1900), t + 0.28, -21, 0, 0.12)
    for k, q in enumerate((0.44, 0.49, 0.56, 0.62, 0.68, 0.75)): a("splat", splat(r_()), t + q, -20 - 0.4 * k, (-0.5, 0.5, -0.2, 0.6, -0.7, 0.3)[k], 0.05)
    t = c["06"]; a("coffee sucked in", suck(0.40, r_(), 400, 2400), t + 0.0, -21, 0.3, 0.1); a("fan", fan_(e["06"] - t, r_(), 30, 60, 0.6), t, -23, 0.4, 0.1); h = t + 0.62
    a("spat back", hit(r_(), 66, 0.6, 1.0, 1.2), h, -15, 0, 0.2); a("spat back", G.splash_big(r_()), h, -16, -0.1, 0.2); a("spat back", env(two(lambda: bp(r_().standard_normal(ns(0.8)), 700, 6500, 1)), [(0, 1), (0.2, 0.7), (0.8, 0)]), h, -20, 0, 0.1); a("hat flies", slide(r_(), 520, 1300, 0.36, 0.8), h + 0.04, -26, -0.3, 0.2)
    for k, q in enumerate((0.60, 0.80, 0.98, 1.14)): a("drip", G.bubbles(0.10, r_(), 30, 700, 1700), h + q, -27 - k, -0.1, 0.2)
    whip(c["07"], -22); a("fan", fan_(e["08"] - c["07"] + 0.05, r_(), 44), c["07"], -28, 0, 0.1); a("gust of the yell", G.whoosh(0.8, r_(), 0.2, 180, 900, 1.0, 0.4), c["07"], -27); a("boiling", kettle(0.9, r_()) * 0.6, c["07"] + 0.3, -31, -0.3, 0.2)
    t = c["08"]; a("hair dryer", air(1.05, r_(), 700, 5200), t + 0.02, -24, 0, 0.1); a("hair pops", pop(r_(), 380, 0.13), t + 0.42, -17, 0, 0.25); a("hair pops", paper_(r_(), 0.35), t + 0.42, -23, 0, 0.2); a("hair pops", boing(r_(), 200, 430, 0.40), t + 0.46, -25, 0, 0.2)
    # ---------------------------------------------------------- 09-12 the lightest supercar
    whip(c["09"]); a("fan hums", fan_(e["09"] - c["09"], r_(), 12), c["09"], -34, 0.1, 0.1)
    for q in (0.55, 1.05): a("shine", ding(r_(), 2637, 0.8), c["09"] + q, -27, (0.3, -0.4)[q > 0.6], 0.5)
    a("chirp", G.bird_chirps(0.35, r_(), 6), c["09"] + 0.30, -28, 0.1, 0.2); t = c["10"]; a("up she goes", slide(r_(), 420, 760, 0.40, 0.8), t + 0.02, -27, -0.2, 0.2); a("feather", G.whoosh(1.2, r_(), 0.5, 1200, 4200, 0.6, 0.4), t + 0.2, -35, 0.2, 0.3)
    for k in range(6): a("stirring", G.clink(r_(), 2900 + 180 * (k % 2), 0.05), t + 0.30 + 0.24 * k, -31, -0.3, 0.25)
    t = c["11"]; k = 0
    while k / 6.8 < 0.88: a("tiny steps", G.clink(r_(), 3300 + 320 * (k % 3), 0.04), t + 0.02 + k / 6.8, -25.5, 0.2 * (-1) ** k, 0.15); a("tiny steps", G.clink(r_(), 2500, 0.04), t + 0.09 + k / 6.8, -29, -0.3, 0.15); k += 1
    a("panting", G.babble(0.85, r_(), 520, 1.7, 7.0, 0.9), t, -32, 0, 0.1); t = c["12"]; a("wobble", boing(r_(), 240, 170, 0.45), t + 0.02, -26, 0.1, 0.1); a("tiny sigh", hmm(r_(), 420, [(0, "a"), (0.4, "o")], [(0, 1.2), (0.45, 0.75)], 0.45, 1.7, 0.4), t + 0.42, -26, 0.1, 0.15)
    # ---------------------------------------------------------- 13-16 the youngest engineer
    whip(c["13"]); g = c["13"]; a("gum grows", squeak(r_(), 240, 640, 1.16) * np.linspace(0.3, 1, ns(1.16)), g + 0.10, -30, 0.3); a("gum pops", pop(r_(), 520, 0.10), g + 1.28, -17.5, 0.1, 0.25); a("gum pops", bp(r_().standard_normal(ns(0.06)), 700, 6000, 1) * np.exp(-tt(0.06) / 0.01), g + 1.28, -19, 0.1, 0.2); a("grumbling", G.babble(0.5, r_(), 120, 1.0, 5.5, 0.9), g + 1.42, -31, 0, 0.2)
    t = c["14"]; a("scale jumps", boing(r_(), 130, 420, 0.70), t + 0.20, -20.5, -0.3, 0.2); a("scale jumps", hit(r_(), 70, 0.4, 0.8, 0.8), t + 0.22, -19, -0.2, 0.2); a("scale creaks", G.creak(0.5, r_(), 80, 120), t + 0.40, -28, -0.2, 0.2)
    for k in range(3): a("screw faints", G.clink(r_(), 2100 - 260 * k, 0.16), t + 0.86 + 0.16 * k, -21.5, -0.4 + 0.3 * k, 0.3); a("screw faints", hmm(r_(), 460 - 40 * k, [(0, "a"), (0.2, "u")], [(0, 1.3), (0.2, 0.7)], 0.20, 1.8, 0.3), t + 0.64 + 0.16 * k, -29, -0.4 + 0.3 * k, 0.15)
    t = c["15"]
    for k in range(5): a("pulling", squeak(r_(), 260 + 30 * (k % 2), 420 + 50 * (k % 2), 0.15), t + 0.04 + 0.19 * k, -24, -0.2, 0.2); a("grunt", hmm(r_(), 130 + 8 * k, [(0, "u"), (0.12, "a")], [(0, 0.9), (0.12, 1.25)], 0.13, 0.98, 0.4), t + 0.05 + 0.19 * k, -28, -0.3, 0.15)
    whip(c["16"], -23)
    for k in range(5): a("polish", squeak(r_(), 1500 + 260 * (k % 2), 2100 + 300 * (k % 2), 0.13), c["16"] + 0.06 + 0.19 * k, -27.5, 0.1, 0.3)
    for k, q in enumerate((0.31, 0.61, 0.86)): a("shine", ding(r_(), 2637 * 2 ** (k * 4 / 12), 0.8), c["16"] + q, -25, -0.3 + 0.3 * k, 0.5)
    # ---------------------------------------------------------- 17-19 the giant wing
    whip(c["17"]); t = c["17"]
    for k, q in enumerate((0.36, 0.80)): a("wing hits the door", hit(r_(), 92 - 10 * k, 0.4 - 0.18 * k, 1.0, 1.4), t + q, -18 - 1.5 * k, 0.1, 0.2 - 0.1 * k); a("wing hits the door", G.wood_crack(r_()), t + q, -20.5, 0.1, 0.25); a("ouch", hmm(r_(), 150, [(0, "o"), (0.12, "u")], [(0, 1.3), (0.14, 0.8)], 0.15, 1.0, 0.3), t + q + 0.05, -27, 0.2, 0.2)
    a("wing tips", G.creak(0.35, r_(), 90, 150), t + 0.93, -26, 0.1, 0.2); a("wing slides in", G.whoosh(0.5, r_(), 0.25, 250, 1800, 0.9, 0.2), t + 1.14, -23, 0.0, 0.2)
    t = c["18"]; a("wing sits", hit(r_(), 84, 0.35, 0.8, 1.2), t + 0.02, -18, 0, 0.25)
    for k in range(4): a("wrench", ratchet(r_(), 5, 0.16), t + 0.12 + 0.21 * k, -26, 0.4, 0.2); a("wipe", squeak(r_(), 1400, 1900, 0.12), t + 0.06 + 0.23 * k, -30, -0.4, 0.3)
    for q in (0.35, 0.72): a("shine", ding(r_(), 2093, 0.7), t + q, -26, 0.1, 0.5)
    t = c["19"] + 0.50; a("photo", G.clink(r_(), 1900, 0.06), t - 0.02, -20, 0, 0.2); a("photo", hit(r_(), 110, 0.3, 0.5, 1.5), t, -17.5, 0, 0.35); a("photo", sizzle(r_(), 0.40), t, -22, 0, 0.3); a("photo", tread(r_(), 0.8), t + 0.12, -24, 0, 0.1)
    # ---------------------------------------------------------- 20-22 the town
    room(c["20"], e["26"], crowd, -36.5); t = c["20"]; a("red car goes by", passby(1.75, r_(), 0.46, 168), t - 0.02, -16.5, 0.2, 0.15)
    for k, q in enumerate((0.50, 0.62, 0.78, 0.95, 1.05)): a("hearts", pop(r_(), 620 + 90 * k, 0.08), t + q, -23, -0.5 + 0.2 * k, 0.25)
    a("aaah", sum(hmm(r_(), f, [(0, "a"), (0.6, "A")], [(0, 0.9), (0.25, 1.2), (0.7, 0.95)], 0.72, s, 0.3)[: ns(0.70)] for f, s in ((210, 1.12), (160, 1.02), (250, 1.18))), t + 0.62, -24, -0.2, 0.35)
    t = c["21"]; a("fan car goes by", passby(1.25, r_(), 0.60, 150, fan=1.4), t - 0.03, -14.5, 0.1, 0.15); a("menus fly", paper_(r_(), 0.8), t + 0.52, -21, -0.3, 0.2); a("tables rattle", G.rattle(0.55, r_(), 30), t + 0.50, -25, -0.3, 0.2); a("hands up", G.whoa(r_()), t + 0.62, -24, -0.2, 0.3)
    t = c["22"]; a("hair flies", slide(r_(), 900, 1700, 0.42, 0.7), t + 0.02, -24, -0.3, 0.3); a("hair flies", slide(r_(), 1700, 520, 0.50, 1.3), t + 0.45, -24, 0.2, 0.3); a("mayor", hmm(r_(), 190, [(0, "o"), (0.25, "a"), (0.5, "o")], [(0, 1.0), (0.2, 1.5), (0.5, 0.9)], 0.52, 1.02, 0.25), t + 0.04, -22, -0.2, 0.3); a("plop", pop(r_(), 300, 0.12), t + 0.98, -21, 0.2, 0.25)
    a("gull", squeak(r_(), 1500, 1050, 0.16) + 0.4 * squeak(r_(), 3000, 2100, 0.16), t + 1.12, -22, 0.2, 0.35); a("shine", ding(r_(), 3136, 0.9), t + 1.36, -24, 0.25, 0.5)
    # ---------------------------------------------------------- 23-26 one customer
    whip(c["23"]); t = c["23"]; a("sign goes up", G.whoosh(0.34, r_(), 0.2, 500, 2200, 0.8, 0.08), t + 0.14, -24); a("sign sits", tread(r_(), 1.2), t + 0.48, -19, 0.1, 0.2); a("sign sits", ding(r_(), 1568, 0.5), t + 0.52, -24, 0.1, 0.4); a("ta-da", hmm(r_(), 175, [(0, "a"), (0.3, "A")], [(0, 1.1), (0.15, 1.5), (0.32, 1.2)], 0.34, 1.0, 0.25), t + 0.66, -27, -0.3, 0.2)
    t = c["23b"]
    for k in range(3): a("mayor walks", tread(r_(), 0.9), t + 0.08 + 0.29 * k, -25, -0.4 + 0.1 * k, 0.2)
    for f, k, p, s, v, q in ((215, 6, -0.6, 1.12, "a", 0.05), (260, 6, -0.3, 1.16, "A", 0.22), (120, 5, 0.5, 0.98, "o", 0.30)): a("laughing", ha(r_(), f, k, 5.6, s, v), t + q, -27, p, 0.25)
    t = c["24"]; a("tumbleweed", G.whoosh(1.7, r_(), 0.8, 250, 1300, 1.0, 0.5), t + 0.05, -30, 0, 0.3)
    for k in range(6): a("tumbleweed", paper_(r_(), 0.12), t + 0.12 + 0.27 * k, -32, 0.6 - 0.24 * k, 0.2)
    for k in range(4): a("wipe the stool", squeak(r_(), 900, 1300, 0.12), t + 0.05 + 0.20 * k, -30, 0, 0.2)
    t = c["25"]
    for k, q in enumerate((0.03, 0.17, 0.31)): a("drip", G.bubbles(0.10, r_(), 34, 650, 1700), t + q, -22, 0.1 * (-1) ** k, 0.25)
    a("shivers", G.rattle(0.4, r_(), 24) * 0.8, t + 0.02, -31, 0, 0.1); a("whimper", squeak(r_(), 900, 640, 0.24), t + 0.12, -27, 0, 0.2)
    t = c["26"]; a("whoosh", fan_(0.58, r_(), 50), t + 0.08, -25, 0, 0.1); a("whoosh", G.whoosh(0.5, r_(), 0.12, 400, 4200, 0.9, 0.2), t + 0.05, -22, 0, 0.1); a("fluff", pop(r_(), 330, 0.15), t + 0.13, -21, 0, 0.2); a("fluff", paper_(r_(), 0.3), t + 0.14, -22, 0, 0.2); a("bark", hmm(r_(), 420, [(0, "a"), (0.10, "o")], [(0, 1.5), (0.10, 0.8)], 0.11, 1.5, 0.3), t + 0.40, -24, 0, 0.2)
    # ---------------------------------------------------------- 27-28 race day
    whip(c["27"], -21.5); t = c["27"]; room(t, e["28"], crowd, -34); a("cheering", G.hurrah(r_(), 190, 1.08), t + 0.05, -25, 0.3, 0.35)
    for k, q in enumerate((0.05, 0.36, 0.68)): a("revving", engine(0.32, r_(), 90, 260, 1.0), t + q, -22, -0.35 if k % 2 else 0.25, 0.15)
    a("fan", fan_(1.25, r_(), 14), t, -31, 0.4, 0.1); t = c["28"]; go = t + 0.34; a("flag", G.whoosh(0.3, r_(), 0.16, 500, 2600, 0.8, 0.08), go - 0.16, -20.5, -0.3, 0.1)
    a("GO", engine(1.40, r_(), 105, 330, 2.2, 1.3), go, -18.5, 0.3, 0.15); a("GO", fan_(1.40, r_(), 6, 62, 0.25), go, -18.5, -0.3, 0.12); a("tyres spin", skid(0.95, r_(), 900, 1.12), go + 0.28, -25, 0.2, 0.15); a("trousers fly", paper_(r_(), 0.35), t + 0.46, -20, -0.2, 0.2); a("trousers fly", slide(r_(), 480, 1500, 0.40, 0.8), t + 0.46, -23.5, -0.2, 0.2)
    # ---------------------------------------------------------- 29-34 it sinks
    drive("29", "31", 46, 50, -27.5); t = c["29"]; a("sinks", slide(r_(), 420, 150, 1.05, 1.0, 0.02), t + 0.30, -24, 0, 0.15); a("sinks", G.creak(0.8, r_(), 70, 110), t + 0.45, -27, 0, 0.15); a("scrapes the road", rasp_(r_(), 0.80, True), t + 1.16, -29, 0, 0.12)
    t = c["30"]; a("bird flies", G.flag_flutter(0.45, r_()), t, -27, -0.4, 0.1); a("beak meets tyre", boing(r_(), 520, 210, 0.45), t + 0.40, -18.5, -0.2, 0.2); a("beak meets tyre", hit(r_(), 130, 0.25, 0.5, 1.0), t + 0.40, -19, -0.2, 0.2)
    for k in range(3): a("stars", G.bird_chirps(0.16, r_(), 9), t + 0.60 + 0.17 * k, -28, -0.4 + 0.3 * k, 0.3)
    t = c["31"]; a("fork", G.clink(r_(), 2500, 0.08), t + 0.28, -26, -0.1, 0.2)
    for k in range(6): a("munch", crunch(r_(), 1.0), t + 0.64 + 0.155 * k, -23.5, -0.1, 0.1)
    drive("32", "34", 48, None, -30); t = c["32"]; a("red car", passby(2.6, r_(), 1.05, 160), t, -21, -0.3, 0.12); a("chuckle", ha(r_(), 185, 7, 6.0, 1.05, "a"), t + 0.72, -25, -0.4, 0.2); a("horn", honk(r_(), 0.12), t + 0.42, -25, -0.4, 0.25); a("horn", honk(r_(), 0.22), t + 0.58, -25, -0.4, 0.25)
    t = c["34"]; a("red car pulls away", engine(1.3, r_(), 150, 290, 1.6, 1.2), t + 0.05, -20.5, -0.3, 0.15); a("laugh", ha(r_(), 190, 6, 6.0, 1.05, "a"), t + 0.92, -23, -0.2, 0.25)
    # ---------------------------------------------------------- 35-38 why
    d = e["36"] - c["35"]; a("air flows", env(two(lambda: bp(colored(ns(d + 0.2), r_(), 0.8), 350, 2800, 1) * (0.72 + 0.28 * np.sin(TAU * 0.9 * tt(d + 0.2) + R.uniform(0, 6)))), [(0, 0), (0.3, 0.8), (d - 0.1, 1.0), (d + 0.2, 0)]), c["35"], -25.5, 0, 0.25); a("fan", fan_(d, r_(), 40), c["35"], -30, 0, 0.1)
    t = c["36"]; a("under the car", rush(0.95, r_(), 0.5, 80, 9, 1.4), t, -26); [a("sucked in", suck(0.24, r_(), 420, 1900), t + q, -21, p, 0.15) for q, p in ((0.24, -0.3), (0.42, 0.3))]; a("sign hits the fan", G.rattle(0.24, r_(), 60, None, heavy=True), t + 0.88, -21, 0, 0.2); a("sign hits the fan", hit(r_(), 120, 0.3, 0.6, 1.5), t + 0.87, -20, 0, 0.2)
    drive("37", "37", 58, None, -25); a("pressed down", hit(r_(), 52, 0.6, 1.3, 0.2), c["37"] + 0.20, -22, 0, 0.1); a("pressed down", squeak(r_(), 420, 260, 0.22), c["37"] + 0.12, -28, 0, 0.1); a("ears", G.whoosh(0.3, r_(), 0.1, 500, 1800, 0.8, 0.1), c["37"] + 0.12, -25, 0.2)
    t = c["38"]; x = W(18, 18); d = e["38"] - t; a("vacuum cleaner", env(two(lambda: bp(colored(ns(d), r_(), 0.8), 200, 4200, 1) * 0.8 + 0.30 * np.sin(TAU * 118 * tt(d)) + 0.16 * np.sin(TAU * 354 * tt(d))), [(0, 0.8), (x - t - 0.02, 1.0), (x - t + 0.10, 0.45), (d, 0.5)]), t, -22.5, 0.3, 0.1); a("hair goes", suck(0.34, r_(), 300, 2600), x - 0.20, -17.5, 0.2, 0.15); a("hair goes", pop(r_(), 240, 0.14), x + 0.20, -18, 0.4, 0.2); a("mayor", hmm(r_(), 200, [(0, "a"), (0.3, "o")], [(0, 1.5), (0.32, 0.9)], 0.36, 1.02, 0.25), x + 0.14, -23, -0.1, 0.25)
    # ---------------------------------------------------------- 39-41 the wing and the hand
    d = e["39b"] - c["39"]; a("engine", engine(d + 0.05, r_(), 190, 250, 1.0, 1.1), c["39"], -21.5, 0, 0.1); a("wind", two(lambda: bp(colored(ns(d), r_(), 0.6), 300, 4200, 1) * (0.7 + 0.3 * smooth_noise(ns(d), r_(), 9))), c["39"], -25, 0, 0.1); a("hand lands", hit(r_(), 60, 0.5, 1.1, 0.7), c["39"] + 0.24, -17, 0, 0.2); a("hand lands", G.whoosh(0.4, r_(), 0.26, 200, 1500, 1.0, 0.1), c["39"], -21)
    t = c["40"]; a("engine off", engine(0.6, r_(), 240, 130, 1.0, 0.9), t, -24, 0, 0.1); a("brakes", skid(0.50, r_(), 760), t + 0.48, -20, 0, 0.15); t = c["41"]; a("brakes", skid(1.15, r_(), 840, 0.86), t, -19, 0, 0.15); a("hand lets go", pop(r_(), 210, 0.18), t + 0.26, -20, 0, 0.25); a("hand lets go", G.whoosh(0.6, r_(), 0.2, 400, 1800, 0.9, 0.4), t + 0.30, -22, 0, 0.2)
    for k in range(3): a("bye", G.whoosh(0.26, r_(), 0.13, 700, 2400, 0.7, 0.05), t + 0.50 + 0.19 * k, -25, 0.3 * (-1) ** k, 0.2)
    # ---------------------------------------------------------- 42-47 the corner
    t = c["42"]; a("fan car", passby(1.85, r_(), 1.45, 172, fan=1.6), t - 0.02, -15.5, 0.1, 0.15); a("fan", fan_(e["43"] - t, r_(), 58), t, -25, 0, 0.1)
    for k in range(9): a("rails", metal(r_(), 1250 + 90 * (k % 2), 0.14, 0.03, 0.9), t + 0.20 + 0.14 * k, -27 + 0.5 * k, -0.3 + 0.07 * k, 0.2)
    drive("43", "43", 56, None, -30, le=-33); a("sip", squeak(r_(), 700, 980, 0.28) * 0.5 + G.bubbles(0.28, r_(), 60, 700, 1900)[: ns(0.28)] * 0.8 if np.ndim(G.bubbles(0.28, r_(), 60, 700, 1900)) == 1 else squeak(r_(), 700, 980, 0.28), c["43"] + 0.45, -24, 0.1, 0.1)
    d = c["48"] - c["44"]; a("tyres", env(two(lambda: skid(d, r_(), 800, 0.80)), [(0, 1), (c["45"] - c["44"], 0.8), (c["46"] - c["44"], 0.65), (c["47"] - c["44"], 0.7), (c["47"] - c["44"] + 0.22, 0.10), (d - 0.05, 0.12), (d, 0.3)]), c["44"], -21, 0, 0.15); a("fan car leaves", passby(1.3, r_(), 0.05, 160, fan=1.2), c["44"], -21, -0.5, 0.15)
    for t, k in ((c["44"] + 0.55, 6), (c["45"] + 0.10, 5), (c["46"] + 0.25, 7)): a("laugh", ha(r_(), 190, k, 6.0, 1.05, "a"), t, -25, 0.1, 0.25)
    for k in range(8): a("waving", G.whoosh(0.18, r_(), 0.09, 700, 2400, 0.7, 0.05), c["46"] + 0.08 + 0.19 * k, -28, 0.3 * (-1) ** k, 0.15)
    t = c["47"]; a("grin drops", slide(r_(), 760, 300, 0.28, 1.0), t + 0.27, -20, 0, 0.15); a("gulp", hmm(r_(), 150, [(0, "u"), (0.14, "o")], [(0, 0.8), (0.07, 1.7), (0.14, 1.5)], 0.15, 1.0, 0.15), t + 0.52, -21, 0, 0.1)
    # ---------------------------------------------------------- 48-50 through the fence, off the awning, through the roof
    t = c["48"] - 0.02; a("CRASH", hit(r_(), 50, 0.9, 1.4, 1.4), t, -12, 0, 0.3); a("CRASH", G.timber_tear(r_(), 0.6), t, -14.5, 0, 0.3); a("CRASH", metal(r_(), 300, 0.7, 0.16, 1.6), t + 0.02, -18, 0.1, 0.3); a("boards", G.rattle(0.70, r_(), 30, None, heavy=True), t + 0.12, -20, -0.2, 0.3)
    scream = lambda d, b_, f: hmm(r_(), b_, [(0, "a"), (d * 0.5, "A"), (d, "a")], f, d, 1.04, 0.2)
    a("boss screams", scream(0.68, 330, [(0, 0.9), (0.12, 1.55), (0.68, 1.35)]), t + 0.10, -18, 0.2, 0.35); t = c["49"]; h = t + 0.30; a("boss screams", scream(0.34, 360, [(0, 1.5), (0.34, 1.0)]), t, -18.5, 0.2, 0.4); a("awning", boing(r_(), 110, 380, 0.60), h, -15.5, -0.2, 0.25); a("awning", hit(r_(), 74, 0.4, 0.9, 0.6), h, -17, -0.2, 0.25); a("up again", slide(r_(), 380, 1700, 0.55, 0.8), h + 0.04, -21.5, -0.2, 0.3); a("gull", squeak(r_(), 1500, 1050, 0.14) + 0.4 * squeak(r_(), 3000, 2100, 0.14), t + 0.52, -23, 0.2, 0.35); a("boss screams", scream(0.52, 340, [(0, 1.1), (0.2, 1.5), (0.52, 1.3)]), h + 0.10, -20, -0.2, 0.4)
    t = c["50"]; h = t + 0.27; a("falling", slide(r_(), 1500, 480, 0.30, 1.4), t - 0.03, -20.5, -0.1, 0.4); a("sawing", rasp_(r_(), 0.085), t + 0.04, -25, 0.1, 0.12); a("sawing", rasp_(r_(), 0.085, False), t + 0.14, -25, 0.1, 0.12); a("through the roof", hit(r_(), 66, 0.6, 1.3, 1.5), h, -13, -0.1, 0.25); a("through the roof", G.timber_tear(r_(), 0.40), h, -17, -0.1, 0.25); a("tiles", G.rattle(0.42, r_(), 30, None, heavy=True), h + 0.08, -22, -0.2, 0.3); a("sawing", rasp_(r_(), 0.085), h + 0.34, -24, 0.1, 0.12); a("sawing", rasp_(r_(), 0.085, False), h + 0.42, -23.5, 0.1, 0.12)
    ir = make_ir(0.55, 9, pre=0.008, hf=1.3); x = b.x[:, :N] + 0.8 * convolve_st(b.w[:, :N], ir)[:, :N]; n_ = ns(END); tail = x[:, n_:n_ + ns(0.5)].copy(); x[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5 * 0.7                       # the echo of the crash runs on under the first words: no seam when it loops
    return x, b.log


if __name__ == "__main__":
    import json, time
    t0 = time.time(); x, log = build(); write_wav("/home/claude/jet/car/audio/sfx.wav", x[:, :ns(END + 0.3)] * 0.5, 24)          # stored 6 dB down so nothing clips
    json.dump(sorted(log), open("/home/claude/jet/car/audio/sfx_log.json", "w")); print("sfx", len([q for q in log if q[1] != "room"]), "sounds", round(time.time() - t0, 1), "s, peak", np.abs(x).max())
