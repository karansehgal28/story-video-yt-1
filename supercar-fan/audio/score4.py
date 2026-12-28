"""A sneaky tarantella for the supercar film: mandolin, accordion, tambourine, tuba.  Every section lands on its cut, so a new
recording only stretches the beats. The last run leads into the first note, so the short can loop."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/car"]
import plan                                                               # this film's pictures first; the older score reads them from here too
sys.path[:0] = ["/home/claude/jet/train/audio"]
from score3 import *
from instruments import _env

c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}


def reeds(f, dur, vel=0.5, r=None, rel=0.06, wet=9.0, swell=0.0):
    """Accordion: three metal reeds, two of them a little out of tune, so the note shimmers."""
    r = r or rng(0); m = ns(dur + rel); t = np.arange(m) / SR; env = _env(m, 0.022, ns(dur), rel, 1.3) * (1 + swell * np.clip(t / max(dur, 1e-3), 0, 1)); y = np.zeros(m)
    for ct, a in ((0, 1.0), (wet, 0.8), (-wet * 0.9, 0.7)):
        ph = TAU * f * 2 ** (ct / 1200) * t + r.uniform(0, TAU)
        for k in range(1, int(min(15, 7000 / f)) + 1): y += a * np.sin(k * ph) / k ** (0.85 if k % 2 else 1.15) * (1 + 0.8 * math.exp(-((k * f - 1700) / 900) ** 2))
    return y * env * vel * 0.30


def jingles(vel=0.5, r=None, d=0.16):
    """Tambourine."""
    r = r or rng(0); t = tt(d); y = sum(np.sin(TAU * f * t + r.uniform(0, 6)) * np.exp(-t / r.uniform(0.02, 0.06)) for f in r.uniform(5200, 12500, 14)) * 0.10 + hp(r.standard_normal(len(t)), 7000) * np.exp(-t / 0.028) * 0.45 + bp(r.standard_normal(len(t)), 300, 900, 1) * np.exp(-t / 0.018) * 0.5
    return fades(y * vel, 0.0005, 0.02)


class Orch(Band):
    def man(self, t, s, d=0.2, v=0.5, p=-0.22, wet=0.35, rate=13.0):
        """Mandolin: a double string; held notes tremble."""
        f = hz(s); k = max(1, int(round(d * rate))) if d > 0.24 else 1
        for i in range(k):
            a = v * (1.0 if i == 0 else 0.55 + 0.2 * (i % 2)) * (1 - 0.25 * i / max(1, k)); T = t + i / rate; L = 0.55 if k == 1 else 0.30
            for x in (f, f * 1.0035): self.put(pluck(x, a, self.r, L, 0.96, 0.09), T, 0.40, p, wet)

    def acc(self, t, s, d, v=0.5, p=0.25, wet=0.3, swell=0.0):
        for q in (s if isinstance(s, (tuple, list)) else (s,)): self.put(reeds(hz(q), d, v, self.r, swell=swell), t, 0.30, p, wet)

    def tam(self, t, v=0.5, p=0.35): self.put(jingles(v, self.r), t, 0.40, p, 0.2)

    def roll(self, t0, t1, v0, v1):
        for t, v in snare_roll(t0, t1, v0, v1, self.r): self.sn(t, v)

    def oom(self, t0, q, ch, v=0.75, st_=0.40, tam=0.35, last=True):
        """Tarantella: bass on the beat, two light chords after it. ch: [(bass, chord), ...] one per beat."""
        for i, (s, n_) in enumerate(ch):
            t = t0 + i * q; self.bass(t, s, v)
            for j in (1, 2):
                if last or i < len(ch) - 1 or j == 1: self.stab(t + j * q / 3, n_, st_ * (1.0 if j == 1 else 0.8), 0.22)
            if tam:
                for j in range(3): self.tam(t + j * q / 3, tam * (1.0, 0.35, 0.6)[j])

    def tune(self, t0, q, notes, v=0.55, low=True, gl=(), acc=False):
        """notes: [(beat, third, name, thirds long)]"""
        for b_, j, s, k in notes:
            t, d = t0 + (b_ + j / 3) * q, k * q / 3; self.man(t, s, d * 0.92, v)
            if low: self.clar(t, m2(s, -12), d * 0.82, v * 0.80)
            if acc: self.acc(t, s, d * 0.9, v * 0.8)
            if (b_, j) in gl: self.gl(t, m2(s, 12), 0.36)


Am, E7, Dm, C_, G7, F_ = ("A2", ("A3", "C4", "E4")), ("E2", ("G#3", "B3", "D4")), ("D2", ("A3", "D4", "F4")), ("C2", ("G3", "C4", "E4")), ("G2", ("G3", "B3", "F4")), ("F2", ("A3", "C4", "F4"))
UP = lambda ch, k=12: (ch[0], tuple(m2(x, k) for x in ch[1]))
THEME = [(0, 0, "A5", 1), (0, 1, "G#5", 1), (0, 2, "A5", 1), (1, 0, "B5", 2), (1, 2, "E5", 1), (2, 0, "D6", 1), (2, 1, "C6", 1), (2, 2, "B5", 1), (3, 0, "G#5", 2), (3, 2, "E5", 1), (4, 0, "A5", 1), (4, 1, "B5", 1), (4, 2, "C6", 1), (5, 0, "E6", 2), (5, 2, "C6", 1),
         (6, 0, "D6", 1), (6, 1, "C6", 1), (6, 2, "D6", 1), (7, 0, "F6", 2), (7, 2, "D6", 1), (8, 0, "E6", 1), (8, 1, "D6", 1), (8, 2, "C6", 1), (9, 0, "B5", 1), (9, 1, "G#5", 1), (9, 2, "E5", 1)]


def score():
    b = Orch(); r = b.r; up = lambda s, k=12: m2(s, k)
    # ------------------------------------------------------------ A  a hole, and a giant fan (01-03)
    t1 = c["04"]; q = t1 / 10; b.oom(0, q, [Am, ("E2", Am[1]), E7, ("G#2", E7[1]), Am, ("E2", Am[1]), Dm, ("F2", Dm[1]), E7, ("G#2", E7[1])], 0.85, 0.44, 0.34); b.tune(0, q, THEME, 0.60, gl=((0, 0), (5, 0))); b.tk(0.0, 0.6); t = c["03"] + 0.62; b.tuba(t, "A1", 0.22, 0.8); b.tk(t, 0.7, 60)
    # ------------------------------------------------------------ B  the boss sees it; coffee out, coffee back (04-06)
    t0 = c["04"]
    for k, s in enumerate(("A2", "G#2")): b.tuba(t0 + 0.25 * k, s, 0.20, 0.8); b.bass(t0 + 0.25 * k, s, 0.8, 0.4); b.tk(t0 + 0.25 * k, 0.4)
    b.horn(t0 + 0.50, ("A3", "D#4"), 0.16, 0.62); b.bl(t0 + 0.50, 1150, 0.7); b.gl(t0 + 0.86, "A6", 0.40); b.bl(t0 + 1.02, 840, 0.35)
    t = W(1, 7) + 0.02; b.horn(t, ("A3", "C4", "D#4", "F#4"), 0.35, 0.80, fall=-4.0); b.cy(t, 0.6, 0.9, 0.16); b.tk(t, 0.75); b.gliss(t + 0.05, ("E6", "D6", "C6", "B5", "A5", "G#5", "F5", "E5", "D5", "C5", "B4", "A4"), 0.052, 0.36, 0.5, -0.5)
    t0, hit_ = c["06"], W(2, 2); k = 12; h = (hit_ - t0) / k                                              # the fan runs up ...
    for i in range(k): b.put(pluck(hz(m2("A3", i)), 0.34 + 0.03 * i, r, 0.13, 0.8), t0 + i * h, 0.65, -0.3 + 0.05 * i, 0.25); b.sn(t0 + i * h, 0.08 + 0.022 * i); b.clar(t0 + i * h, m2("A4", i), h * 0.8, 0.24 + 0.025 * i)
    b.horn(hit_, ("E3", "A3", "D#4", "A4"), 0.30, 0.9); b.cy(hit_, 0.7, 1.0, 0.18); b.tk(hit_, 0.9)                      # ... and spits
    for i, (d, s) in enumerate(((0.44, "E4"), (0.62, "D#4"), (0.80, "D4"))): b.bsn(hit_ + d, s, 0.12, 0.6); b.bl(hit_ + d, 900 - 120 * i, 0.4)
    # ------------------------------------------------------------ C  "Is that a supercar or a hair dryer?" (07-08)
    for i, t in enumerate((W(3, 0), W(3, 1), W(3, 3), W(3, 4))): b.bl(t + 0.02, (820, 1040)[i % 2], 0.38); b.bass(t + 0.02, ("A2", "E2")[i % 2], 0.40, 0.25)
    b.gliss(W(3, 6), ("A4", "B4", "C5", "D#5", "E5", "F5", "G#5", "A5", "B5", "C6", "D#6", "E6"), 0.040, 0.34); t = W(3, 7) + 0.10; b.horn(t, ("A3", "C4", "F#4"), 0.16, 0.55, "horn"); b.tuba(t + 0.20, "A1", 0.14, 0.8); b.bl(t + 0.20, 620, 0.5)
    # ------------------------------------------------------------ D  the lightest supercar in the world (09-10)
    t0, t1 = c["09"], c["11"]; q = (t1 - t0) / 6; b.put(pad([hz(s) for s in ("C3", "G3", "E4", "B4")], (t1 - t0) / 2 + 0.1, 0.5, r, 0.15, 0.5, 1900), t0, 0.26, 0, 0.6); b.put(pad([hz(s) for s in ("F3", "C4", "E4", "A4")], (t1 - t0) / 2, 0.5, r, 0.15, 0.5, 1900), t0 + 3 * q, 0.26, 0, 0.6)
    for i in range(6):
        s, ch = (("C2", ("C5", "E5", "G5", "B5")), ("F2", ("C5", "F5", "A5", "E6")))[i // 3]
        if i % 3 == 0: b.bass(t0 + i * q, s, 0.75, 1.0)
        else: b.stab(t0 + i * q, [m2(x, -12) for x in ch[1:]], 0.32)
        for j in range(4): b.man(t0 + (i + j / 4) * q, ch[j if i % 2 == 0 else 3 - j], 0.1, 0.30, -0.4 + 0.1 * j)
        b.br(t0 + (i + 0.5) * q, 0.35)
    for x, s, d in ((0, "E5", .9), (1, "G5", .9), (2, "B5", .45), (2.5, "A5", .45), (3, "C6", 1.4), (4.5, "B5", .45), (5, "A5", .9)): b.vb(t0 + x * q, s, 0.50); b.flute(t0 + x * q, m2(s, 12), d * q, 0.34)
    for i, s in enumerate(("G6", "C7", "E7")): b.gl(W(4, 7) + 0.09 * i, s, 0.38, -0.3 + 0.3 * i)
    # ------------------------------------------------------------ E  the screws are on a diet (11-12)
    t0, t1 = c["11"], c["13"]; k = 14; h = (t1 - 0.10 - t0) / k
    for i in range(k - 2): s = ("E5", "D#5", "E5", "G5", "F#5", "E5", "D5", "C#5", "D5", "F5", "E5", "D5")[i]; b.put(pluck(hz(s), 0.44, r, 0.10, 0.85), t0 + i * h, 0.62, -0.3 + 0.6 * (i % 2), 0.2); b.bl(t0 + i * h, (1500, 1750)[i % 2], 0.22, -0.3 + 0.6 * (i % 2)); b.bass(t0 + i * h, ("A2", "E2")[(i // 2) % 2], 0.4, 0.2) if i % 2 == 0 else None
    b.horn(t0 + (k - 2) * h, ("E3",), 0.26, 0.6, "horn", fall=-5.0); b.bl(t1 - 0.12, 520, 0.6)
    # ------------------------------------------------------------ F  the youngest engineer (13-16)
    t0, hv = c["13"], W(6, 11); q = (hv - t0) / 6; b.oom(t0, q, [Am, ("E2", Am[1]), E7, ("G#2", E7[1]), Am, ("C2", Am[1])], 0.80, 0.42, 0.32); b.tune(t0, q, [x for x in THEME if x[0] < 6], 0.55, gl=((1, 0),))
    for i, s in enumerate(("A2", "G2", "F2", "E2")): b.tuba(hv + 0.155 * i, m2(s, -12) if i > 2 else s, 0.15, 0.9); b.tk(hv + 0.155 * i, 0.55 + 0.1 * i, 66 - 4 * i); b.bsn(hv + 0.155 * i, s, 0.14, 0.7)
    t0, t1 = c["15"], c["17"]; q = (t1 - t0) / 4; b.oom(t0, q, [Dm, Am, E7], 0.78, 0.40, 0.30); b.tune(t0, q, [(0, 0, "F5", 1), (0, 1, "E5", 1), (0, 2, "F5", 1), (1, 0, "E5", 2), (1, 2, "C5", 1), (2, 0, "B4", 1), (2, 1, "D5", 1), (2, 2, "G#5", 1), (3, 0, "A5", 1)], 0.55); b.stab(t0 + 3 * q, ("A3", "C4", "E4", "A4"), 0.5); b.bass(t0 + 3 * q, "A2", 0.85); b.gl(t0 + 3.33 * q, "A6", 0.42); b.gl(t0 + 3.55 * q, "E7", 0.36)
    # ------------------------------------------------------------ G  the giant wing, the way it's always been done (17-19)
    t0, t1 = c["17"], c["20"]; q = (t1 - t0) / 8
    for i, (s, ch) in enumerate((("F2", ("A4", "C5", "F5")), ("C2", ("A4", "C5", "F5")), ("F2", ("A4", "C5", "F5")), ("C2", ("Bb4", "C5", "E5")), ("Bb1", ("Bb4", "D5", "F5")), ("F2", ("A4", "C5", "F5")), ("C2", ("Bb4", "C5", "E5")), ("F2", ("A4", "C5", "F5")))):
        t = t0 + i * q; b.tuba(t, s, 0.24, 0.65); b.bass(t, s, 0.6); b.horn(t + q / 2, [m2(x, -12) for x in ch], 0.10, 0.45); b.sn(t + q / 2, 0.24); b.sn(t + 0.75 * q, 0.14)
        if i % 4 == 3: [b.sn(t + (0.5 + 0.125 * j) * q, 0.16 + 0.04 * j) for j in range(4)]
    for x, s, d in ((0, "F4", .7), (.75, "A4", .2), (1, "C5", .9), (2, "F5", .7), (2.75, "E5", .2), (3, "C5", .9), (4, "D5", .45), (4.5, "F5", .45), (5, "C5", .9), (6, "Bb4", .45), (6.5, "G4", .45), (7, "F4", .8)): b.horn(t0 + x * q, (s,), d * q, 0.60, "horn"); b.clar(t0 + x * q, up(s), d * q, 0.34)
    b.tk(c["18"], 0.7, 62); b.cy(c["18"], 0.4, 0.8, 0.10)
    # ------------------------------------------------------------ H  every head turns; then his blows the mayor's hair away (20-22)
    t0, t1 = c["20"], c["21"]; q = (t1 - t0) / 3
    for i, (s, ch) in enumerate((("F2", ("C4", "F4", "A4")), ("D2", ("C4", "F4", "A4")), ("Bb1", ("Bb3", "D4", "G4")))): b.bass(t0 + i * q, s, 0.65, 0.9); b.acc(t0 + (i + 1 / 3) * q, ch, q * 0.24, 0.42); b.acc(t0 + (i + 2 / 3) * q, ch, q * 0.24, 0.36)
    for x, s, d in ((0, "C6", 1.0), (1, "A5", .66), (1.67, "Bb5", .33), (2, "D6", .9)): b.man(t0 + x * q, s, d * q, 0.58, 0.0, 0.5); b.vb(t0 + x * q, m2(s, -12), 0.36)
    for i, s in enumerate(("F6", "A6", "C7", "F7")): b.gl(t0 + 0.30 + 0.33 * i, s, 0.32, -0.4 + 0.27 * i)
    t0, t1 = c["21"], c["22"]; k = 9; h = (t1 - t0) / k; b.sw(t0, t1 + 0.12, 0.8)                         # here it comes
    for i in range(k): b.put(pluck(hz(m2("A2", i)), 0.5 + 0.04 * i, r, 0.14, 0.75), t0 + i * h, 0.8, -0.3 + 0.07 * i, 0.2); b.sn(t0 + i * h, 0.12 + 0.03 * i)
    b.acc(t0, ("A3", "C4", "D#4", "F#4"), t1 - t0, 0.34, 0, 0.3, 1.6); land = c["22"] + 0.62 * 1.0
    b.horn(t1, ("D#3", "A3", "C4", "F#4"), 0.16, 0.7); b.tk(t1, 0.8); n_ = ("E6", "D#6", "D6", "C#6", "C6", "B5", "Bb5", "A5", "G#5", "G5"); h = (land - t1 - 0.12) / len(n_)
    for i, s in enumerate(n_): b.flute(t1 + 0.10 + i * h, s, h * 1.1, 0.42); b.vb(t1 + 0.10 + i * h, m2(s, -12), 0.26, 0.3)
    b.bl(land, 700, 0.6); b.gl(land + 0.10, "C7", 0.45); b.gl(land + 0.20, "E7", 0.40); q = (e["22"] - land - 0.32) / 3
    for i, (s, ch) in enumerate((("C2", ("E4", "G4", "C5")), ("G2", ("F4", "G4", "B4")), ("C2", ("E4", "G4", "C5")))): t = land + 0.34 + i * q; b.bass(t, s, 0.6); b.stab(t + q / 2, ch, 0.34); b.clar(t, ("E5", "D5", "C5")[i], q * 0.55, 0.5); b.br(t + q / 2, 0.4)                     # a gull with good hair
    # ------------------------------------------------------------ I  the whole town laughs; one customer (23-26)
    t0, t1 = c["23"], c["24"]; q = (t1 - t0) / 5; b.oom(t0, q, [UP(C_), ("G2", UP(C_)[1]), UP(G7), ("D2", UP(G7)[1]), UP(C_)], 0.80, 0.36, 0.42)
    for b_, j, s, k in ((0, 0, "G5", 1), (0, 1, "E5", 1), (0, 2, "G5", 1), (1, 0, "C6", 2), (1, 2, "G5", 1), (2, 0, "B5", 1), (2, 1, "A5", 1), (2, 2, "B5", 1), (3, 0, "D6", 2), (3, 2, "G5", 1), (4, 0, "C6", 2)): t = t0 + (b_ + j / 3) * q; b.acc(t, (s, m2(s, -12)), k * q / 3 * 0.85, 0.52); b.man(t, s, 0.1, 0.42)
    t0 = c["24"]; b.sw(t0 - 0.35, t0 + 0.02, 0.35)
    for d, s in ((0.06, "A3"), (0.34, "E3")): b.bass(t0 + d, s, 0.5, 0.6); b.clar(t0 + d, m2(s, 12), 0.20, 0.36)
    b.gl(W(10, 10) + 0.05, "E6", 0.55); b.put(triangle(0.6, r, 1.4), W(10, 10) + 0.05, 0.30, 0.3, 0.5); b.bl(c["24"] + 1.20, 700, 0.35); b.bl(c["24"] + 1.42, 620, 0.35)
    t0 = c["25"]; [b.clar(t0 + 0.02 + 0.25 * i, s, 0.22, 0.5, bend=-40) for i, s in enumerate(("C5", "B4", "Bb4"))]; [b.bass(t0 + 0.02 + 0.25 * i, s, 0.55, 0.3) for i, s in enumerate(("A2", "G#2", "G2"))]; t = c["26"]; b.gliss(t, ("C5", "E5", "G5", "C6", "E6", "G6", "C7"), 0.036, 0.40); b.gl(t + 0.26, "C7", 0.5); b.gl(t + 0.34, "G7", 0.4)
    # ------------------------------------------------------------ J  race day: ready, go (27-28)
    t0, t1 = c["27"], c["28"]; q = (t1 - t0) / 4; b.tk(t0, 0.9, 58); b.cy(t0, 0.6, 1.2, 0.16)
    for x, ch, d in ((0, ("E4", "A4", "C#5"), .5), (.67, ("E4", "A4", "C#5"), .25), (1, ("A4", "C#5", "E5"), .9), (2, ("A4", "C#5", "E5"), .3), (2.33, ("B4", "D5", "F#5"), .3), (2.67, ("C#5", "E5", "G#5"), .3), (3, ("C#5", "E5", "A5"), .9)): b.horn(t0 + x * q, ch, d * q, 0.72, "horn")
    b.roll(t0, t1 + 0.30, 0.10, 0.5); [b.tim(t0 + i * q, ("A2", "E2")[i % 2], 0.6, 0.7) for i in range(4)]
    t0 = c["28"]; go = t0 + 0.34; q = (e["28"] - go) / 4; b.tk(go, 1.0, 54); b.cy(go, 0.8, 1.0, 0.18); b.oom(go, q, [Am, ("E2", Am[1]), E7, ("G#2", E7[1])], 0.95, 0.48, 0.55); b.tune(go, q, [x for x in THEME if x[0] < 4], 0.60, acc=True)
    b.put(brass(hz("E4"), 0.35, 0.5, r, "horn", fall=6.0), t0 + 0.50, 0.20, 0, 0.3)
    # ------------------------------------------------------------ K  it sinks; flat? salad? (29-31)
    t0, t1 = c["29"], c["30"]; b.put(pad([hz(s) for s in ("A1", "E2", "A2", "D#3")], t1 - t0, 0.55, r, 0.3, 0.2, 800, trem=lambda t: 0.75 + 0.25 * np.sin(TAU * 9 * t)), t0, 0.26, 0, 0.5); n_ = ("A3", "G#3", "G3", "F#3", "F3", "E3", "D#3"); h = (t1 - 0.20 - W(13, 2)) / len(n_)
    b.man(t0 + 0.04, "E5", 0.5, 0.34)
    for i, s in enumerate(n_): t = W(13, 2) + i * h; b.bsn(t, s, h * 0.86, 0.55); b.put(pluck(hz(m2(s, -12)), 0.6, r, 0.3, 0.6), t, 0.8, -0.1, 0.2); b.tk(t, 0.25 + 0.03 * i, 58)
    t0, t1 = c["30"], c["31"]; q = (t1 - t0) / 4; x = t0 + 0.40
    for i in range(4):
        t = t0 + i * q
        if not x - 0.12 < t < x + 0.16: b.bass(t, ("A2", "E2")[i % 2], 0.5, 0.25); b.stab(t + q / 2, ("A3", "C4", "E4"), 0.30, 0.12)
    b.bl(x, 1300, 0.6); [b.gl(x + 0.16 + 0.09 * i, s, 0.34, -0.4 + 0.25 * i) for i, s in enumerate(("E7", "D#7", "E7", "D#7"))]
    t0, t1 = c["31"], c["32"]; q = (t1 - t0) / 6
    for i in range(6): b.bsn(t0 + i * q, ("A2", "C3", "E2", "G#2", "A2", "E3")[i], q * 0.5, 0.6); b.stab(t0 + (i + 0.5) * q, (("A3", "C4", "E4"), ("G#3", "B3", "E4"))[(i // 2) % 2], 0.30, 0.12); b.bl(t0 + (i + 0.5) * q, (1000, 1200)[i % 2], 0.22)
    # ------------------------------------------------------------ L  the boss is thrilled (32-34)
    t0, t1 = c["32"], c["35"]; q = (t1 - t0) / 10
    for i in range(10):
        s, ch = (("C2", ("E4", "G4", "C5")), ("G2", ("F4", "G4", "B4")))[(i // 2) % 2]; t = t0 + i * q; g = 1.0 if i < 4 else 0.72; b.tuba(t, s if i % 2 == 0 else m2(s, 7 if s == "C2" else -5), 0.2, 0.62 * g); b.stab(t + 0.5 * q, ch, 0.42 * g); b.br(t + 0.5 * q, 0.6 * g); b.sn(t + 0.5 * q, 0.14 * g)
    for x, s, d in ((0, "E5", .4), (.5, "G5", .4), (1, "C6", .4), (1.5, "G5", .4), (2, "D6", .8), (3, "B5", .4), (3.5, "G5", .4)): b.acc(t0 + x * q, (s, m2(s, -12)), d * q, 0.50); b.man(t0 + x * q, s, 0.1, 0.36)
    for t in (W(17, 3), W(17, 8)): b.horn(t, ("C3", "G3", "E4"), 0.14, 0.5); b.tk(t, 0.45)
    # ------------------------------------------------------------ M  the reason: a sucking fan (35-38)
    t0, t1 = c["35"], c["37"]; q = (t1 - t0) / 12; b.put(pad([hz(s) for s in ("A2", "E3", "C#4", "E4", "B4")], t1 - t0, 0.62, r, 0.35, 0.4, 2200), t0, 0.32, 0, 0.8)
    for i in range(12):
        ch = ("A4", "C#5", "E5", "A5", "B5", "E6") if i < 6 else ("A4", "D#5", "F#5", "B5", "C#6", "F#6"); t = t0 + i * q; b.man(t, ch[i % 6], 0.1, 0.42, -0.45 + 0.08 * i, 0.6); b.mb(t + q / 2, up(ch[(i + 2) % 6], 0), 0.24, 0.4 - 0.07 * i)
        if i % 3 == 0: b.vb(t, ("C#5", "E5", "D#5", "F#5")[i // 3], 0.55, 1.2); b.bass(t, ("A1", "A2", "B1", "B2")[i // 3], 0.6, 0.8)
    for x, s, d in ((1, "E6", .5), (4, "C#6", .34), (6, "B5", .5), (9, "F#6", .5)): b.flute(t0 + x * q, s, d, 0.42)
    b.sw(c["36"], c["37"] + 0.12, 0.6); t = c["37"] + 0.14; b.tk(t, 1.0, 50); b.tuba(t, "A1", 0.30, 0.9); b.horn(t, ("A2", "E3", "A3", "C#4"), 0.40, 0.75); b.cy(t, 0.5, 0.9, 0.12); q = (c["38"] - t) / 3
    for i in (1, 2): b.bass(t + i * q, ("E2", "A2")[i - 1], 0.8); b.stab(t + i * q, ("C#4", "E4", "A4"), 0.45); b.tam(t + i * q, 0.5)
    t0, x = c["38"], W(18, 18); q = (x - t0) / 4
    for i in range(4): b.bass(t0 + i * q, ("D2", "A2", "D2", "E2")[i], 0.55, 0.3); b.stab(t0 + (i + 0.5) * q, (("F#4", "A4"), ("F#4", "A4"), ("E4", "G#4"), ("E4", "G#4"))[i], 0.32); b.clar(t0 + i * q, ("A4", "F#4", "E4", "G#4")[i], q * 0.6, 0.42)
    b.put(brass(hz("A3"), 0.30, 0.6, r, "horn", fall=9.0), x - 0.06, 0.22, 0, 0.3); b.bl(x + 0.26, 1500, 0.6); b.gl(x + 0.40, "A6", 0.36)
    # ------------------------------------------------------------ N  the wing works when you're fast; brake, and bye-bye (39-41)
    t0, t1 = c["39"], c["40"]; q = (t1 - t0) / 5
    for i in range(5):
        t = t0 + i * q; b.tk(t, 0.75 + 0.05 * i, 58); b.bass(t, ("A2", "A2", "C2", "D2", "E2")[i], 0.9); b.horn(t, (("A3", "E4"), ("A3", "E4"), ("C4", "G4"), ("D4", "A4"), ("E4", "B4"))[i], 0.16, 0.66)
        for j in range(3): b.man(t + j * q / 3, ("A5", "E5", "C5", "A5", "E5", "C5", "G5", "E5", "C5", "A5", "F5", "D5", "B5", "G#5", "E5")[3 * i + j], 0.1, 0.46); b.tam(t + j * q / 3, 0.45 if j == 0 else 0.25); b.sn(t + j * q / 3, 0.10 + 0.03 * i) if j else None
    t0 = c["40"]; b.horn(t0, ("E3", "G#3", "D4", "F4"), 0.22, 0.8); b.tk(t0, 0.8); b.sw(t0 + 0.1, c["41"], 0.6)
    for i in range(6): b.put(pluck(hz(m2("E3", -i)), 0.5, r, 0.15, 0.7), t0 + 0.18 + i * 0.125, 0.7, 0.2, 0.2); b.sn(t0 + 0.18 + i * 0.125, 0.14 + 0.04 * i)
    t = W(20, 6) - 0.04; b.gliss(t, ("E6", "C#6", "B5", "A5", "F#5", "E5", "C#5"), 0.05, 0.34, -0.4, 0.4); [b.mb(t + 0.10 + 0.24 * i, s, 0.45, 0.2) for i, s in enumerate(("C#6", "A5", "C#6", "A5"))]; b.horn(c["41"] + 0.30, ("A3", "C#4"), 0.4, 0.4, "horn", fall=-3.0)
    # ------------------------------------------------------------ O  round the corner on rails (42-43)
    t0, t1 = c["42"], c["44"]; q = (t1 - t0) / 6; b.tk(t0, 0.95, 56); b.cy(t0, 0.7, 1.2, 0.18); b.oom(t0, q, [UP(C_), ("G2", UP(C_)[1]), UP(F_), ("G2", UP(G7)[1]), UP(C_), ("C2", UP(C_)[1])], 0.92, 0.42, 0.55)
    b.tune(t0, q, [(0, 0, "C6", 1), (0, 1, "B5", 1), (0, 2, "C6", 1), (1, 0, "E6", 2), (1, 2, "G5", 1), (2, 0, "F6", 1), (2, 1, "E6", 1), (2, 2, "D6", 1), (3, 0, "B5", 2), (3, 2, "G5", 1), (4, 0, "C6", 2)], 0.62, acc=True, gl=((1, 0),))
    for i in range(24): b.put(tick(0.42 if i % 2 == 0 else 0.22, r, 0.04), t0 + i * q / 4, 0.40, 0.1, 0.08)
    for d, L in ((0.0, 0.12), (0.18, 0.30)): b.horn(W(21, 11) + 0.06 + d, ("G4", "B4", "D5", "F5"), L, 0.55, "horn")                     # toot toot
    # ------------------------------------------------------------ P  the other one keeps going (44-46b): faster and faster
    t0, t1 = c["44"], c["47"] - 0.02; k = 15; w_ = np.linspace(1.35, 0.72, k); T = t0 + np.concatenate([[0], np.cumsum(w_ / w_.sum() * (t1 - t0))]); b.sw(t1 - 1.6, t1, 0.9)
    for i in range(k):
        t, h = T[i], T[i + 1] - T[i]; s = i // 2; b.bass(t, m2("A2", s) if i % 2 == 0 else m2("E2", s), 0.85, 0.3); b.stab(t + h / 3, [m2(x, s) for x in ("A3", "C4", "E4")], 0.40, 0.14); b.stab(t + 2 * h / 3, [m2(x, s) for x in ("A3", "C4", "E4")], 0.34, 0.14); b.tk(t, 0.45 + 0.035 * i, 60 + 2 * i); b.tam(t, 0.4); b.sn(t + h / 2, 0.12 + 0.02 * i)
        for j, x in enumerate((("A5", "G#5", "A5"), ("C6", "B5", "E5"))[i % 2]): b.man(t + j * h / 3, m2(x, s), 0.1, 0.52); b.clar(t + j * h / 3, m2(x, s - 12), h * 0.26, 0.42)
    b.roll(t1 - 1.5, t1, 0.06, 0.6); [b.tim(t1 - 1.2 + 0.1 * i, "E2", 0.12 + 0.05 * i, 0.4) for i in range(12)]
    # ------------------------------------------------------------ Q  he turns round (47), the fence (48), the awning (49), the roof (50)
    t = c["47"] + 0.30; b.bl(t, 620, 0.45); b.put(pluck(hz("E6"), 0.5, r, 0.3, 0.9), t, 0.5, 0.1, 0.4)
    t = c["48"]; b.tk(t, 1.0, 44); b.tk(t + 0.02, 1.0, 58, 0.2); b.horn(t, ("A1", "A2", "E3", "A3", "D#4"), 0.45, 1.0); b.tim(t, "A2", 1.0, 1.2); b.cy(t, 0.95, 1.5, 0.26)
    n_ = ("A4", "C5", "D#5", "F#5", "A5", "C6", "D#6", "F#6", "A6"); [b.vb(t + 0.16 + 0.055 * i, s, 0.4, 0.3, -0.4 + 0.1 * i) for i, s in enumerate(n_)]
    t0 = c["49"]; x = t0 + 0.30; [b.flute(t0 + 0.028 * i, m2("A6", -i), 0.034, 0.34) for i in range(10)]; b.tuba(x, "E2", 0.14, 0.8); b.bl(x, 480, 0.6); [b.man(x + 0.05 + 0.05 * i, s, 0.1, 0.5) for i, s in enumerate(("E5", "G#5", "B5", "D6", "E6", "G#6", "B6"))]
    t0 = c["50"]; hit_ = t0 + 0.27; [b.flute(t0 - 0.10 + 0.03 * i, m2("B6", -i), 0.036, 0.36) for i in range(12)]; b.tk(hit_, 1.0, 52); b.cy(hit_, 0.8, 0.9, 0.2); b.horn(hit_, ("E3", "Bb3"), 0.10, 0.85); E_ = END - hit_
    for x, s in ((0.55, "E5"), (0.70, "G#5"), (0.85, "B5")): b.man(hit_ + x * E_, s, 0.1, 0.55); b.clar(hit_ + x * E_, m2(s, -12), 0.05, 0.4)                       # runs into the first note again
    ir = make_ir(0.75, 5, pre=0.010, hf=1.1); out = b.dry + 0.9 * convolve_st(b.wet, ir)[:, :N]; out = hp(out, 38); n0 = ns(END); tail = out[:, n0:n0 + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out                      # what still rings at the end rings on at the start


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/car/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
