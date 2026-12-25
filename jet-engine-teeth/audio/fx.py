"""Every sound on screen, made from scratch and placed on the frame where it happens."""
import math
import sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/audio", "/home/claude/jet/shots"]
import sfx_gen as G
from dsp import *
import timemap as TM
from timemap import END, span as L

N = ns(END + 1.5)
R = rng(2024)
r_ = lambda: rng(int(R.integers(1 << 30)))


def metal(r, f0=700, dur=0.5, tau=0.12, hard=1.0):
    """Struck sheet metal."""
    m = [(f0 * k * r.uniform(0.98, 1.02), a, tau / (0.6 + 0.4 * k)) for k, a in ((1, 1), (1.52, 0.8), (2.31, 0.7), (3.17, 0.5), (4.4, 0.42), (5.9, 0.3), (7.7, 0.2))]
    t = tt(dur)
    return fades(modal(dur, m, r) + hard * hp(r.standard_normal(len(t)), 2000) * np.exp(-t / 0.0025) * 0.7, 0.0004, 0.05)


def snip(r):
    """Blades through metal: rising scrape, then the two blades meet."""
    d = 0.30
    t = tt(d)
    s = shape(r.standard_normal(len(t)), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (2200 + 9000 * T[None, :])) / 0.45) ** 2), 512, 128) * (t / d) ** 1.4
    s = s * (0.55 + 0.45 * np.sign(np.sin(TAU * 62 * t)))
    y = np.zeros(ns(0.75)); y[:len(s)] = s * 0.8
    place_(y, metal(r, 2100, 0.4, 0.06, 1.2), 0.265); place_(y, metal(r, 520, 0.4, 0.07, 0.4) * 0.6, 0.27)
    return y


def place_(buf, x, t):
    i = ns(t); n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i:i + n] += x[:n]


def sizzle(r, d):
    """Sparks: dense crackle with a hot hiss."""
    n = ns(d); t = np.arange(n) / SR
    c = (r.random(n) < 420 / SR) * r.uniform(0.2, 1, n)
    return fades((hp(lp(c * 14, 9000, 1), 2500, 2) + hp(r.standard_normal(n), 6500) * 0.10) * np.exp(-t / (d * 0.5)), 0.003, 0.05)


def hit(r, f=62, d=0.9, body=1.0, slap=1.0):
    """Deep impact."""
    t = tt(d)
    y = np.sin(phase(f * (1 + 1.4 * np.exp(-t / 0.028)))) * np.exp(-t / 0.22) * 1.6 * body
    y += lp(r.standard_normal(len(t)), 900) * np.exp(-t / 0.06) * 0.9 + bp(r.standard_normal(len(t)), 900, 6000, 1) * np.exp(-t / 0.02) * 0.6 * slap
    return fades(np.tanh(y * 1.2), 0.0005, 0.1)


def tread(r, heavy=1.0):
    t = tt(0.22)
    y = np.sin(phase(95 * heavy ** -0.5 * (1 + 0.8 * np.exp(-t / 0.015)))) * np.exp(-t / 0.035) + bp(r.standard_normal(len(t)), 300, 2600, 1) * np.exp(-t / 0.014) * 0.7
    return fades(y, 0.001, 0.04)


def squeak(r, f0=900, f1=1500, d=0.12, a=1.0):
    t = tt(d); u = t / d
    f = f0 + (f1 - f0) * np.sin(np.pi * u * 0.8)
    y = np.sin(phase(f)) + 0.4 * np.sin(2 * phase(f)) + 0.2 * np.sin(3 * phase(f))
    return fades(y * np.sin(np.pi * u) ** 0.6 * (0.8 + 0.2 * np.sin(TAU * 45 * t)) * a, 0.004, 0.02)


def ding(r, f=1760, d=1.1, a=1.0):
    return fades(modal(d, [(f, 1, 0.35), (f * 2.76, 0.4, 0.12), (f * 5.4, 0.2, 0.05)], r) * a, 0.0005, 0.1)


def shimmer_(r, d=0.7, lo=2500, up=True):
    """Little run of glassy pings."""
    y = np.zeros(ns(d + 0.6)); k = 9
    for i in range(k):
        u = i / (k - 1)
        place_(y, ding(r, lo * 2 ** ((u if up else 1 - u) * 1.3), 0.5, 0.5 + 0.3 * r.uniform()), u * d * 0.6)
    return y


def ratchet(r, n, d):
    """Lever clicking through its stops."""
    y = np.zeros(ns(d + 0.25))
    for i in range(n):
        place_(y, G.clink(r, 1500 + 220 * i, 0.08) * 0.7 + metal(r, 420, 0.08, 0.018, 0.5) * 0.6, d * i / max(1, n - 1))
    return y


def spool(d, f0, f1, r, curve_=2.0, air=1.0):
    """Jet engine winding up: whine climbing over a swelling rush."""
    n = ns(d); t = np.arange(n) / SR; u = t / d
    f = f0 + (f1 - f0) * u ** (1 / curve_)
    ph = phase(f * (1 + 0.002 * smooth_noise(n, r, 6)))
    w = np.sin(ph) + 0.5 * np.sin(2.01 * ph) + 0.25 * np.sin(3.98 * ph) + 0.35 * np.sin(0.5 * ph)
    rush = shape(colored(n, r, 0.8), lambda T, F: np.exp(-0.5 * (np.log2(np.maximum(F[:, None], 20) / (240 + 700 * np.interp(T, t, u))) / 1.3) ** 2), 1024, 256)
    return fades((0.16 * w * (0.3 + 0.7 * u) + air * rush * (0.15 + 0.85 * u ** 1.3)), 0.08, 0.12)


def roar(d, r, harsh=1.0, whine=1900, low=1.0):
    """Smooth-ringed engine: torn, crackling thunder."""
    n = ns(d); t = np.arange(n) / SR
    o = []
    for ch in range(2):
        b = lp(colored(n, r, 1.3), 260, 2) * 1.5 * low
        m = bp(colored(n, r, 0.7), 180, 3200, 1) * (0.72 + 0.28 * smooth_noise(n, r, 23))
        c = np.maximum(0, colored(n, r, 0.6) - 1.5) * 1.6                          # crackle: sharp one-sided bursts
        c = bp(c, 250, 6500, 1)
        w = 0.05 * np.sin(phase(whine * (1 + 0.003 * smooth_noise(n, r, 5)))) + 0.03 * np.sin(phase(whine * 2.63 * (1 + 0.003 * smooth_noise(n, r, 5))))
        o.append(np.tanh((b + m + harsh * c + w) * 0.8))
    return np.stack(o)


def air(d, r, lo=2600, hi=9500, flutter=0.12, body=0.0):
    """Leaking air."""
    n = ns(d)
    o = []
    for ch in range(2):
        y = bp(r.standard_normal(n), lo, hi, 2) * (1 - flutter + flutter * smooth_noise(n, r, 17))
        y += 0.5 * reson(r.standard_normal(n), (lo + hi) * 0.42, 5) * 0.5
        if body:
            y += body * bp(colored(n, r, 0.6), 300, 1800, 1)
        o.append(y)
    return np.stack(o)


def ha(r, base, k=5, rate=5.2, scale=1.0, v="a"):
    """Belly laugh."""
    d = k / rate + 0.15; n = ns(d); t = np.arange(n) / SR
    fp, ap, sg = [], [], [(0, v)]
    for i in range(k):
        a = i / rate
        fp += [(a, 1.28 - 0.07 * i), (a + 0.10, 1.05 - 0.06 * i)]; ap += [(a, 0.02), (a + 0.035, 1.0 - 0.07 * i), (a + 0.10, 0.55), (a + 0.135, 0.02)]
        sg += [(a + 0.02, "A"), (a + 0.08, v)]
    y = G.vox(base * G._track(n, fp, t), G.vowel_track(n, sg), G._track(n, ap + [(d, 0)], t), r, scale, tilt=1.05, breath=0.30)
    br = bp(r.standard_normal(n), 700, 4500, 1) * G._track(n, [(q[0] + 0.0, 0.0) for q in ap][:1] + [(i / rate + o, a) for i in range(k) for o, a in ((0.0, 0.7), (0.03, 0.0), (1 / rate - 0.02, 0.0))], t)
    return fades(y + 0.35 * br, 0.003, 0.03)


def hmm(r, base, segs, fpts, d, scale=1.0, breath=0.2):
    n = ns(d); t = np.arange(n) / SR
    return fades(G.vox(base * G._track(n, fpts, t), G.vowel_track(n, segs), np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.5, r, scale, tilt=1.2, breath=breath), 0.01, 0.03)


def paper_(r, d=0.35):
    n = ns(d); t = np.arange(n) / SR
    e = np.maximum(0, smooth_noise(n, r, 26)) ** 1.5 * np.sin(np.pi * t / d)
    return bp(r.standard_normal(n), 1400, 8000, 1) * e


def glass_buzz(d, r, dens=70):
    """Window panes chattering in their frames."""
    n = ns(d); y = np.zeros(n); t = 0.0
    while t < d - 0.05:
        place_(y, modal(0.05, [(r.uniform(900, 1500), 1, 0.010), (r.uniform(2600, 4200), 0.7, 0.007), (r.uniform(5200, 7600), 0.4, 0.004)], r) * r.uniform(0.4, 1), t)
        t += 1 / dens * r.uniform(0.8, 1.2)
    return y


def kettle(d, r):
    """Whistle climbing as he boils over."""
    n = ns(d); t = np.arange(n) / SR; u = t / d
    f = 900 + 1500 * u ** 1.6
    return fades((np.sin(phase(f * (1 + 0.012 * np.sin(TAU * 13 * t)))) * 0.6 + reson(r.standard_normal(n), 2100, 3) * 0.5 * u + hp(r.standard_normal(n), 4500) * 0.25 * u) * u ** 1.4, 0.02, 0.06)


class Bus:
    def __init__(self):
        self.x = np.zeros((2, N)); self.w = np.zeros((2, N)); self.log = []

    def a(self, name, x, t, lufs, p=0.0, wet=0.12, mode="momentary"):
        """name, sound, start time (as written), how loud (loudness units), left/right."""
        t = TM.new(t)
        x = np.asarray(x, float)
        x = norm_to(st(x), lufs, mode) if np.any(x) else st(x)
        if p:
            th = (p + 1) * np.pi / 4; x = np.stack([x[0] * np.cos(th), x[1] * np.sin(th)]) * np.sqrt(2)
        place(self.x, x, t); place(self.w, x, t, wet)
        self.log.append((round(t, 2), name))


def gate(x, pts):
    """Volume over time; stretches with the sound."""
    k = x.shape[-1] / SR / pts[-1][0]
    return x * curve(x.shape[-1], pts if abs(k - 1) < 0.002 else [(t * k, v) for t, v in pts])


def build():
    b = Bus(); a = b.a
    # ---------------------------------------------------------- rooms
    def room(t0, t1, x, lv, fi=0.15, fo=0.15):
        a("room", fades(x(L(t0, t1 - t0) + 0.1), fi, fo), t0, lv, 0, 0)
    hum = lambda d: np.stack([lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.12 * np.sin(TAU * 100 * tt(d)) + 0.05 * G.breeze(d, r_(), 1.0)[0] if np.ndim(G.breeze(0.2, r_(), 1.0)) == 2 else lp(colored(ns(d), r_(), 1.6), 420, 2) + 0.12 * np.sin(TAU * 100 * tt(d)) for _ in range(2)])
    wind = lambda d: np.stack([bp(colored(ns(d), r_(), 1.0), 120, 1100, 1) * (0.7 + 0.3 * smooth_noise(ns(d), r_(), 0.8)) for _ in range(2)])
    for t0, t1 in ((0, 9.0), (11.15, 25.7), (29.75, 34.35)):
        room(t0, t1, hum, -41)
    for t0, t1 in ((34.35, 38.8), (39.55, 40.35), (41.0, 42.25), (45.05, 52.15), (52.62, 59.75)):
        room(t0, t1, wind, -38)
    for t0, t1 in ((9.0, 9.95), (38.8, 39.55), (40.35, 41.0), (42.25, 45.05), (52.15, 52.62), (59.75, 63.85)):
        room(t0, t1, hum, -42)
    # ---------------------------------------------------------- 01 the cut
    for t in (0.36, 0.86, 1.30, 1.80, 2.30):
        a("snips", snip(r_()), max(0, t - 0.28), -20 if t < 1.4 else -24, 0.0 if t < 1.4 else 0.15, 0.2)
    for t, d, l in ((0.0, 0.42, -23), (0.50, 0.40, -24), (1.02, 0.34, -25), (1.55, 0.3, -29), (2.05, 0.3, -30)):
        a("sparks", sizzle(r_(), d + 0.15), t, l, -0.25)
    a("metal chip lands", metal(r_(), 1250, 0.5, 0.10), 1.08, -22, -0.3, 0.3); a("chip bounces", metal(r_(), 1480, 0.35, 0.06), 1.23, -27, -0.35, 0.3)
    a("pull back", G.whoosh(0.85, r_(), 0.30, 250, 1700, 0.9, 0.3), 1.18, -21)
    a("head turn", squeak(r_(), 620, 980, 0.11), 2.90, -27, 0.1); a("blink", G.clink(r_(), 2600, 0.06), 3.55, -31, 0.1)
    # ---------------------------------------------------------- 04 fly through
    a("whip", G.whoosh(0.5, r_(), 0.2, 400, 3200, 0.8, 0.14), 3.72, -19.5)
    a("fly by", G.whoosh(1.5, r_(), 0.6, 180, 900, 1.0, 0.5), 4.2, -23, 0.35); a("up and over", G.whoosh(1.3, r_(), 0.7, 220, 1500, 0.9, 0.35), 5.3, -22, -0.2)
    a("banner flap", G.flag_flutter(0.7, r_()), 6.0, -29)
    for t, p in ((4.35, 0.5), (4.95, 0.6), (5.5, -0.5)):
        a("far hammer", metal(r_(), 820, 0.5, 0.10), t, -31, p, 0.7)
    # ---------------------------------------------------------- 05 crane
    d = L(6.75, 2.05); t = tt(d); q = 1 - t / d * 0.65
    a("crane motor", fades((np.sign(np.sin(phase(118 * q))) * 0.3 + np.sin(phase(236 * q)) + 0.5 * np.sin(phase(472 * q))) * (0.8 + 0.2 * np.sin(TAU * 21 * t)) + 0.6 * bp(colored(len(t), r_(), 0.6), 300, 2400, 1), 0.08, 0.2), 6.75, -25, 0.2, 0.3)
    a("chains", G.rattle(L(6.8, 1.9), r_(), 13, None, heavy=True), 6.8, -28, 0.25, 0.4)
    a("engine docks", hit(r_(), 70, 0.8, 1, 0.8), 8.74, -21, 0.2, 0.35); a("clank", metal(r_(), 380, 0.7, 0.16), 8.75, -23, 0.2, 0.4)
    # ---------------------------------------------------------- 06/07 the world
    for i in range(6):
        a("route", squeak(r_(), 700 + 130 * i, 1500 + 200 * i, 0.10), 9.04 + 0.125 * i, -28, -0.5 + 0.2 * i, 0.3); a("pin", G.clink(r_(), 3000 + 200 * i, 0.09), 9.14 + 0.125 * i, -28, -0.5 + 0.2 * i, 0.3)
    a("up into the clouds", G.whoosh(0.8, r_(), 0.35, 300, 2400, 0.9, 0.3), 9.72, -20)
    a("airliner", np.stack([gate(roar(L(9.95, 1.4), r_(), 0.0, 1150, 0.8)[c], [(0, 0), (0.5, 1), (1.25, 0.6), (1.4, 0)]) for c in (0, 1)]), 9.95, -26, -0.1, 0.1)
    # ---------------------------------------------------------- 08-09
    a("greybeard hm", hmm(r_(), 98, [(0, "A"), (0.3, "o")], [(0, 1.0), (0.3, 0.85)], 0.32), 11.45, -28, -0.4, 0.3); a("greybeard hm", hmm(r_(), 120, [(0, "o"), (0.26, "u")], [(0, 1.1), (0.26, 0.8)], 0.28), 11.88, -29, 0.1, 0.3)
    for i in range(3):
        a("hop", squeak(r_(), 520, 1150, 0.10), 12.32 + 0.286 * i, -27, 0.15, 0.2)
    for i, t in enumerate(np.arange(13.14, 14.1, 0.1923)):
        a("boss steps", tread(r_(), 1.5), t, -21.5, -0.35 + 0.06 * i, 0.3)
    a("skid", squeak(r_(), 1500, 2100, 0.16), 14.10, -22, 0, 0.3); a("tea slops", G.bubbles(0.3, r_(), 60, 500, 1800), 14.17, -27, 0.1, 0.2); a("gulp", hmm(r_(), 150, [(0, "u"), (0.18, "o")], [(0, 0.8), (0.09, 1.7), (0.18, 1.5)], 0.2), 14.18, -22, 0, 0.2)
    # ---------------------------------------------------------- 10-13
    a("push in", G.whoosh(0.4, r_(), 0.16, 500, 3500, 0.8, 0.12), 14.36, -21); a("teeth glint", shimmer_(r_(), 0.25, 2600), 14.66, -24, -0.2, 0.5); a("smooth ring", ding(r_(), 2093, 0.9), 15.47, -25, 0.2, 0.5)
    a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), 15.80, -20)
    a("boiling", kettle(L(16.10, 1.15), r_()), 16.10, -19.5, 0, 0.2); a("steam", air(L(16.62, 0.75), r_(), 1800, 9000), 16.62, -21, 0, 0.2); a("mug rattle", G.rattle(L(16.25, 0.9), r_(), 26), 16.25, -30, 0.2)
    a("hat lid", metal(r_(), 1500, 0.25, 0.05), 16.82, -26); a("hat lid", metal(r_(), 1620, 0.25, 0.05), 17.02, -27)
    a("knife comes up", G.whoosh(0.3, r_(), 0.1, 900, 4200, 0.7, 0.08), 18.33, -25, 0.1); a("knife on metal", metal(r_(), 2300, 0.6, 0.16), 18.55, -23.5, 0.1, 0.4)
    a("file handed over", metal(r_(), 1900, 0.35, 0.07), 19.64, -24, 0.1, 0.2); a("carried to the bin", G.whoosh(0.5, r_(), 0.25, 400, 1600, 0.8, 0.12), 20.15, -28, 0.3)
    a("file in the bin", metal(r_(), 460, 0.9, 0.20, 1.2) + 0.7 * np.pad(metal(r_(), 1350, 0.6, 0.10), (0, ns(0.3))), 21.27, -17.5, 0.35, 0.45); a("file rattles", metal(r_(), 900, 0.5, 0.08), 21.40, -24, 0.35, 0.4)
    # ---------------------------------------------------------- 14-15 polishing
    a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), 21.14, -22)
    for i, t in enumerate(np.arange(21.55, 23.85, 0.2417)):
        a("polish", squeak(r_(), 1500 + 260 * (i % 2), 2100 + 300 * (i % 2), 0.13), t, -29, 0.35, 0.3)
    for i, t in enumerate((24.35, 24.75, 25.20)):
        a("shine", ding(r_(), 2637 * 2 ** (i * 4 / 12), 0.9), t, -25, -0.3 + 0.2 * i, 0.5)
    a("happy sigh", hmm(r_(), 118, [(0, "a"), (0.5, "A")], [(0, 1.25), (0.5, 0.8)], 0.55, breath=0.5), 24.95, -27, 0.15, 0.25)
    # ---------------------------------------------------------- 16-17 the test stand (nothing here says which is louder)
    for t0, d, pk in ((25.70, L(25.70, 2.40), 1.0), (28.00, L(28.00, 1.85), 0.92)):
        x = lp(roar(d, r_(), 0.15, 1500 if pk == 1 else 1420, 1.0), 2600, 1); a("test engine", np.stack([gate(x[c], [(0, 0.05), (0.15, 0.1), (0.65, 1), (d - 0.12, 1), (d, 0)]) for c in (0, 1)]), t0, -23, -0.1, 0.3)
    a("needle climbs", G.stick_slip(0.9, 34, r_()) if np.ndim(G.stick_slip(0.2, 30, r_())) == 1 else ratchet(r_(), 12, 0.9), 26.28, -30, 0.3); a("full strength", ding(r_(), 1568, 1.0), 27.18, -22, 0.3, 0.4); a("cheer", ha(r_(), 190, 2, 5.5, 1.0, "a"), 27.22, -26, -0.2, 0.3)
    a("whip", G.whoosh(0.45, r_(), 0.18, 400, 3000, 0.8, 0.12), 27.80, -21)
    a("needle stalls", ratchet(r_(), 8, 0.7), 28.05, -29, 0.3); a("not enough", hmm(r_(), 210, [(0, "o"), (0.3, "u")], [(0, 1.15), (0.35, 0.72)], 0.36), 29.02, -25, 0, 0.2)
    for i in range(3):
        a("taps the dial", G.clink(r_(), 1900, 0.07), 29.27 + 0.157 * i, -25, 0.3)
    # ---------------------------------------------------------- 18-19 laughing
    for t, f, k, p, s, v in ((29.85, 215, 7, -0.5, 1.12, "a"), (30.05, 260, 8, 0.45, 1.16, "A"), (30.95, 118, 6, 0.05, 0.98, "o"), (31.25, 225, 6, -0.55, 1.12, "a"), (31.65, 270, 4, 0.5, 1.16, "A")):
        a("laughing", ha(r_(), f, k, 5.6 if f > 150 else 4.6, s, v), t, -24.5, p, 0.35)
    for i, t in enumerate(np.arange(32.42, 34.3, 0.25)):
        a("pilot walks off", tread(r_(), 0.8), t, -25.5, 0.45 - 0.11 * i, 0.35)
    a("tut tut", G.clink(r_(), 1300, 0.05) + 0, 32.95, -28, 0.1); a("tut tut", G.clink(r_(), 1250, 0.05), 33.13, -28, 0.1); a("deflates", hmm(r_(), 230, [(0, "a"), (0.4, "u")], [(0, 1.0), (0.45, 0.6)], 0.48, breath=0.6), 33.72, -27, 0.1, 0.3)
    # ---------------------------------------------------------- 20-22 takeoff day
    a("dawn birds", G.bird_chirps(1.5, r_(), 1.6), 34.3, -31, 0.3, 0.3); a("sign creaks", squeak(r_(), 420, 560, 0.35), 34.75, -31, 0.2, 0.3)
    a("engine winds up", np.stack([spool(L(35.50, 1.75), 260, 1450, r_(), 1.6) for _ in range(2)]), 35.50, -22, 0, 0.15)
    a("engine idles", np.stack([gate(lp(roar(L(36.95, 9.6), r_(), 0, 1450, 0.7)[c], 1400, 1), [(0, 0), (0.3, 1), (1.4, 1), (1.7, 0.7), (9.3, 0.7), (9.6, 0)]) for c in (0, 1)]), 36.95, -31, -0.2, 0.1)
    a("gives him away", squeak(r_(), 900, 500, 0.14), 38.14, -25, 0.05, 0.2)
    a("first hiss", np.stack([gate(air(L(37.95, 0.98), r_())[c], [(0, 0), (0.05, 1), (0.85, 0.9), (0.98, 0)]) for c in (0, 1)]), 37.95, -20.5, -0.15, 0.1)
    # ---------------------------------------------------------- 23-24 low, half
    a("lever to low", ratchet(r_(), 3, 0.26), 38.93, -20, 0, 0.1); a("lever thunk", metal(r_(), 330, 0.3, 0.05), 39.22, -21, 0, 0.1)
    a("soft hiss", np.stack([gate(air(L(39.52, 0.85), r_(), 3200, 9000)[c], [(0, 0.5), (0.1, 1), (0.7, 1), (0.85, 0)]) for c in (0, 1)]), 39.52, -25, -0.15, 0.1)
    a("lever to half", ratchet(r_(), 5, 0.28), 40.42, -19.5, 0, 0.1); a("lever thunk", metal(r_(), 330, 0.3, 0.05), 40.72, -20.5, 0, 0.1)
    a("tire hiss", np.stack([gate(air(L(40.98, 1.3), r_(), 1900, 8500, 0.25, 0.25)[c], [(0, 0.6), (0.2, 1), (0.95, 1), (1.3, 0)]) for c in (0, 1)]), 40.98, -19.5, -0.15, 0.1)
    # ---------------------------------------------------------- 25-26 delighted
    for i, t in enumerate((42.98, 43.30, 43.61)):
        a("boss hops", tread(r_(), 1.6), t, -22.5, 0, 0.25)
    a("chuckle", ha(r_(), 185, 4, 6.0, 1.05, "a"), 42.72, -25, 0, 0.2); a("radio key", G.clink(r_(), 1700, 0.05), 43.74, -22); a("squelch", bp(r_().standard_normal(ns(0.09)), 900, 3600, 2), 45.02, -20, -0.1); a("squelch", bp(r_().standard_normal(ns(0.14)), 900, 3600, 2) * np.exp(-tt(0.14) / 0.06), 46.10, -21, -0.1)
    # ---------------------------------------------------------- 27-29 the wave
    x = roar(L(45.95, 6.3), r_(), 0.8, 1750); a("smooth engine", np.stack([gate(x[c], [(0, 0), (0.5, 0.35), (2.0, 0.55), (2.95, 0.9), (3.2, 1), (5.7, 1), (6.05, 1), (6.3, 0)]) for c in (0, 1)]), 45.95, -19, 0, 0.1)
    a("rush at the wall", G.whoosh(L(48.42, 0.95), r_(), L(48.42, 0.72), 200, 2600, 1.0, 0.12), 48.42, -18, 0.2, 0.2)
    for t, l, f in ((49.16, -15, 58), (50.86, -14.5, 54), (51.74, -13.5, 48)):
        a("SLAM", hit(r_(), f, 1.0, 1.1, 1.2), t, l, -0.1, 0.3); a("wave breaks", G.splash_big(r_()), t, l - 4.5, -0.15, 0.25); a("glass wall rings", modal(1.1, [(q, w, u) for q, w, u in ((740, 1, 0.30), (1180, 0.8, 0.24), (1910, 0.6, 0.16), (2870, 0.45, 0.10), (4300, 0.3, 0.06))], r_()), t + 0.01, l - 8, -0.2, 0.5)
    # ---------------------------------------------------------- 30 full power
    a("lever to full", ratchet(r_(), 4, 0.16), 52.18, -18, 0, 0.1); a("lever slams", hit(r_(), 105, 0.4, 0.8, 1), 52.40, -17, 0, 0.15); a("lever slams", metal(r_(), 300, 0.4, 0.07), 52.40, -20)
    a("goggles snap", metal(r_(), 980, 0.2, 0.03, 1.6), 52.79, -20, 0.05); a("goggles glint", shimmer_(r_(), 0.2, 3000), 52.88, -24, 0.05, 0.5)
    # ---------------------------------------------------------- 31-33 swirls
    a("breath of air", np.stack([gate(bp(colored(ns(L(53.02, 4.3)), r_(), 0.7), 350, 2600, 1), [(0, 0), (0.4, 1), (3.9, 0.9), (4.3, 0)]) * (0.72 + 0.28 * np.sin(TAU * 0.8 * tt(L(53.02, 4.3)) + c * 1.6)) for c in (0, 1)]), 53.02, -27, 0, 0.4)
    for i, t in enumerate(np.arange(53.24, 57.1, 0.29)):
        q = r_(); d = 0.42; u = tt(d) / d
        a("swirl", fades(bp(q.standard_normal(ns(d)), 1200, 5200, 1) * np.sin(np.pi * u) ** 2 * (0.5 + 0.5 * np.sin(TAU * (5 + 9 * u) * u)), 0.01, 0.05), t, -30, (-0.6, 0.5, -0.2, 0.7)[i % 4], 0.5); a("swirl chime", ding(q, (1175, 1480, 1760, 2349, 2637, 1976)[i % 6] * 2, 0.8), t + 0.08, -31, (0.5, -0.6, 0.3, -0.3)[i % 4], 0.7)
    # ---------------------------------------------------------- 34 the roar
    a("whip", G.whoosh(0.5, r_(), 0.22, 300, 3000, 0.9, 0.12), 57.02, -17)
    x = roar(L(57.18, 2.75), r_(), 1.5, 2100, 1.25); a("ROAR", np.stack([gate(x[c], [(0, 0), (0.12, 0.8), (0.4, 1), (2.55, 1), (2.75, 0)]) for c in (0, 1)]), 57.18, -15.5, 0, 0.1)
    a("gauge slams", metal(r_(), 640, 0.7, 0.16, 1.4), 59.13, -16, 0.35, 0.3); a("glass cracks", G.wood_crack(r_()) * 0.2 + np.pad(G.rattle(0.5, r_(), 60), (0, max(0, ns(1.2) - ns(0.5))))[:ns(1.2)], 59.16, -20, 0.35, 0.2); a("grit", hp(r_().standard_normal(ns(0.7)), 3500) * np.exp(-tt(0.7) / 0.3), 59.05, -25)
    # ---------------------------------------------------------- 35 windows shake (heard from inside)
    x = roar(L(59.72, 3.10), r_(), 0.8, 900, 1.6); a("roar outside", np.stack([gate(lp(x[c], 620, 2), [(0, 0), (0.05, 1), (1.6, 0.9), (1.75, 0.55), (3.0, 0.6), (3.1, 0.2)]) for c in (0, 1)]), 59.72, -19, 0, 0.15)
    a("windows rattle", gate(glass_buzz(L(59.76, 2.9), r_(), 42), [(0, 0.4), (0.25, 1), (1.6, 0.9), (1.8, 0.4), (2.9, 0.5)]), 59.76, -20.5, 0.15, 0.2); a("mugs hop", G.rattle(L(59.80, 1.55), r_(), 17), 59.80, -24, -0.35, 0.2)
    n = ns(L(59.85, 1.45)); t = np.arange(n) / SR; ff = np.interp(t, np.arange(8) * 0.18 * L(59.85, 1.45) / 1.45, [784, 880, 988, 784, 1047, 988, 880, 784])
    a("boss hums along", fades(np.sin(phase(ff * (1 + 0.012 * np.sin(TAU * 6 * t)))) * (0.6 + 0.4 * np.abs(np.sin(TAU * 2.78 * t))) + 0.05 * bp(r_().standard_normal(n), 900, 2600, 1), 0.02, 0.05), 59.85, -25, 0, 0.2)
    # ---------------------------------------------------------- 36 earmuffs off
    a("muffs lift", squeak(r_(), 260, 520, 0.42), 62.12, -26, 0, 0.1); a("muffs pop", hmm(r_(), 300, [(0, "o"), (0.06, "u")], [(0, 1), (0.06, 2.2)], 0.07), 62.72, -20)
    x = roar(L(62.76, 1.10), r_(), 2.0, 2300, 1.4); a("EVERYTHING", np.stack([gate(x[c], [(0, 1), (0.07, 1), (0.16, 0.42), (0.84, 0.42), (0.93, 1.2), (1.07, 1.3), (1.10, 1.3)]) for c in (0, 1)]), 62.76, -13.5, 0, 0.05)
    a("blast", hit(r_(), 46, 1.0, 1.3, 1.4), 62.76, -13.5); a("papers", paper_(r_(), 0.95), 62.85, -22, 0.2); a("window goes", G.rattle(0.8, r_(), 70), 62.82, -22, -0.2)
    a("boss yelps", hmm(r_(), 330, [(0, "a"), (0.3, "A")], [(0, 0.9), (0.1, 1.5), (0.3, 1.25)], 0.34, 1.1, 0.25), 62.80, -24, 0, 0.1)
    ir = make_ir(0.55, 9, pre=0.008, hf=1.3)
    return b.x + 0.8 * convolve_st(b.w, ir)[:, :N], b.log


if __name__ == "__main__":
    import json, time
    a = time.time()
    x, log = build()
    write_wav("/home/claude/jet/audio/sfx.wav", x[:, :ns(END + 0.3)] * 0.5, 24)          # stored 6 dB down so nothing clips
    json.dump(sorted(log), open("/home/claude/jet/audio/sfx_log.json", "w"))
    print("sfx", len([q for q in log if q[1] != "room"]), "sounds", round(time.time() - a, 1), "s, peak", np.abs(x).max())
