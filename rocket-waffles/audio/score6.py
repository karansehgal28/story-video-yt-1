"""A surf tune for the rocket film: twangy guitar with a spring reverb, a combo organ, bass and a beach drum kit; a theremin for space, a steel guitar
for everything that ends up in the sea. Every section lands on its cut, so a new recording only stretches the beats.
The last run leads into the first note, so the short can loop."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/rkt"]
import plan                                                               # this film's pictures first; the older scores read them from here too
sys.path[:0] = ["/home/claude/jet/car/audio"]
from score4 import *
from instruments import _env

P.update({"A#": 10, "E#": 5})
END = plan.END; c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]


def spring(seed=9, d=1.5):
    """Spring reverb of an old guitar amp: every echo is smeared into a little 'tchew'."""
    r = rng(seed); o = []
    for ch in range(2):
        y = np.zeros(ns(d))
        for T0, g0 in ((0.033 + .003 * ch, 1.0), (0.041 + .002 * ch, 0.8)):
            for k in range(1, int(d / T0)):
                m = ns(0.028 + 0.006 * min(k, 9)); t = np.arange(m) / SR; u = t / (m / SR); f = 350 + 3600 * u ** 1.7; w = np.sin(phase(f) + r.uniform(0, 6)) * np.sin(np.pi * u) ** 0.5; i = ns(k * T0 * r.uniform(0.985, 1.015)); q = min(m, len(y) - i)
                if q > 0: y[i:i + q] += w[:q] * g0 * 0.80 ** k * (1 if r.random() < .5 else -1)
        o.append(y)
    x = np.stack(o); return x / np.sqrt((x ** 2).sum(1).mean())


def twang(f, dur, vel=0.5, r=None, bend=0.0, trem=0.0, mute=False):
    """Electric guitar, bridge pickup, a little drive."""
    r = r or rng(0); d = 0.16 if mute else min(1.6, dur + 0.35); y = pluck(f, 1.0, r, d, 0.92, 0.07) + 0.55 * pluck(f * 1.0015, 1.0, r, d, 0.80, 0.22); m = len(y); t = np.arange(m) / SR
    y = np.tanh(peq(y, 2300, 6, 0.9) * 1.5) * _env(m, 0.0015, ns(dur), max(0.03, d - dur), 1.6)[:m]
    if trem: y = y * (1 - trem * (0.5 + 0.5 * np.sin(TAU * 7.2 * t)))
    if bend: n_ = np.arange(m) + bend * 14 * np.sin(np.pi * np.clip(t / max(dur, .05), 0, 1)); y = np.interp(n_, np.arange(m), y)
    return y * vel * 0.62


def combo(f, dur, vel=0.5, r=None, rel=0.03):
    """Combo organ of the sixties: reedy, with a fast vibrato."""
    m = ns(dur + rel); t = np.arange(m) / SR; p = phase(f * (1 + 0.0065 * np.sin(TAU * 6.3 * t))); y = sum(a * np.sin(k * p + .4 * k) for k, a in ((1, 1.0), (2, .75), (3, .5), (4, .55), (5, .22), (6, .28), (8, .30), (12, .10)) if k * f < 9000); return y * _env(m, 0.006, ns(dur), rel, 1.0) * vel * 0.20


def steel(f0, f1, dur, vel=0.5, r=None, slide=0.45):
    """Lap steel: a bar sliding over the strings."""
    m = ns(dur + 0.25); t = np.arange(m) / SR; u = np.clip((t - 0.10 * dur) / (slide * dur), 0, 1); u = u * u * (3 - 2 * u); f = f0 * (f1 / f0) ** u * (1 + 0.007 * np.sin(TAU * 5.4 * t) * np.clip(t / (0.5 * dur), 0, 1)); p = phase(f); y = sum(np.sin(k * p) / k ** 1.25 * np.exp(-t * (0.5 + 0.5 * k)) for k in range(1, 9)); return fades(y * _env(m, 0.012, ns(dur), 0.25, 1.2) * vel * 0.42, 0.004, 0.05)


def theremin(pts, dur, vel=0.5, vib=1.0):
    """pts: [(second, name)]; it glides from one to the next."""
    m = ns(dur); t = np.arange(m) / SR; T, F = [p[0] for p in pts], [math.log2(hz(p[1])) for p in pts]; x = np.interp(t, T, F); k = ns(0.09); x = np.convolve(np.pad(x, k, mode="edge"), np.hanning(2 * k + 1) / np.hanning(2 * k + 1).sum(), "valid")[:m]; p = phase(2 ** x * (1 + 0.013 * vib * np.sin(TAU * 6.1 * t) * np.clip(t / 0.25, 0, 1))); return fades((np.sin(p) + 0.22 * np.sin(2 * p) + 0.10 * np.sin(3 * p)) * vel * 0.30, 0.06, 0.10)


class Surf(Orch):
    def __init__(self): super().__init__(); self.spr = np.zeros((2, N))

    def gt(self, t, s, d=0.2, v=0.5, p=-0.20, w=0.5, trem=0.0, pick=0.0, mute=False, bend=0.0, low=False):
        """pick > 0: the note is picked again and again, that many times a second."""
        k = max(1, int(round(d * pick))) if pick else 1; h = d / k
        for i in range(k):
            x = twang(hz(s), h * (0.95 if k == 1 else 1.0), v * (1.0 if i == 0 else 0.62 + 0.16 * (i % 2)), self.r, bend if k == 1 else 0, trem, mute); T = t + i * h; self.put(x, T, 0.62, p, 0.12); place(self.spr, pan(x, -p * .5), max(0, T), w)
        if low: self.gt(t, m2(s, -12), d, v * 0.5, p + .1, w, trem, pick, mute)

    def org(self, t, s, d, v=0.45, p=0.28, wet=0.25):
        for q in (s if isinstance(s, (tuple, list)) else (s,)): self.put(combo(hz(q), d, v, self.r), t, 0.42, p, wet)

    def st_(self, t, a, z, d, v=0.5, p=0.15, slide=0.45): x = steel(hz(a), hz(z), d, v, self.r, slide); self.put(x, t, 0.55, p, 0.5); place(self.spr, pan(x, -p), t, 0.25)
    def th(self, t, pts, d, v=0.45, p=0.1): self.put(theremin(pts, d, v), t, 0.42, p, 0.9)
    def ki(self, t, v=0.7): self.tk(t, v * 0.75, 60)

    def surf(self, t0, q, ch, v=0.8, dr=1.0, chop=0.36, org=0.0, fill=False):
        """The beach beat: kick, snare-snare, driving eighths in the bass, a chop on every off-beat."""
        for i, (s, n_) in enumerate(ch):
            t = t0 + i * q; self.bass(t, s, v, 0.45); self.bass(t + q / 2, m2(s, 7 if i % 2 else 0), v * 0.72, 0.35)
            if chop:
                for j, x in enumerate(n_): self.gt(t + q / 2 + .006 * j, x, 0.07, chop * 0.8, 0.30, 0.30, mute=True)
            if org: self.org(t + q / 2, n_, q * 0.30, org, -0.3)
            if dr:
                self.ki(t, 0.75 * dr) if i % 2 == 0 else self.sn(t, 0.26 * dr)
                if i % 2: self.sn(t + q / 2, 0.17 * dr); self.sn(t + .75 * q, 0.08 * dr)
                else: self.ki(t + q / 2, 0.35 * dr)
                for j in range(2): self.put(tick(0.5 * dr * (1, .6)[j], self.r, 0.05), t + j * q / 2, 0.42, 0.35, 0.05)
        if fill: k = len(ch); t = t0 + (k - 1) * q; [self.tk(t + j * q / 6, 0.45 + 0.05 * j, (120, 120, 96, 96, 74, 74)[j], .4 - .16 * j) for j in range(6)]

    def tune(self, t0, q, notes, v=0.6, o=0.22, oct=-12, w=0.5, gl=(), p=-0.20):
        """notes: [(beat, sixteenth, name, sixteenths long)]; long notes are picked fast, as surfers do."""
        for b_, j, s, k in notes:
            t = t0 + (b_ + j / 4) * q; d = k * q / 4; self.gt(t, m2(s, oct), d * 0.95, v * (1.0 if j == 0 else 0.85), p, w, pick=0 if k < 3 else 4 / q)
            if o: self.org(t, s, d * 0.85, o)
            if (b_, j) in gl: self.gl(t, m2(s, 12), 0.36)


Em, B7, Am, Cj, Dj, G_, Ej, A_, Bj, Fs = ("E2", ("G3", "B3", "E4")), ("B1", ("A3", "B3", "D#4")), ("A1", ("A3", "C4", "E4")), ("C2", ("G3", "C4", "E4")), ("D2", ("A3", "D4", "F#4")), ("G1", ("G3", "B3", "D4")), ("E2", ("G#3", "B3", "E4")), ("A1", ("A3", "C#4", "E4")), ("B1", ("F#3", "B3", "D#4")), ("F#1", ("A#3", "C#4", "E4"))
TUNE = [(0, 0, "E5", 1), (0, 1, "E5", 1), (0, 2, "F#5", 1), (0, 3, "G5", 1), (1, 0, "B5", 2), (1, 2, "A5", 1), (1, 3, "G5", 1), (2, 0, "A5", 1), (2, 1, "G5", 1), (2, 2, "F#5", 1), (2, 3, "D#5", 1), (3, 0, "E5", 2), (3, 2, "B4", 2),
        (4, 0, "C5", 1), (4, 1, "E5", 1), (4, 2, "A5", 2), (5, 0, "G5", 1), (5, 1, "F#5", 1), (5, 2, "E5", 2), (6, 0, "D#5", 1), (6, 1, "F#5", 1), (6, 2, "A5", 1), (6, 3, "F#5", 1), (7, 0, "B5", 3), (7, 3, "A5", 1), (8, 0, "G5", 1), (8, 1, "F#5", 1), (8, 2, "E5", 2), (9, 0, "D#5", 2), (9, 2, "B4", 2)]
CH = [Em, Em, B7, Em, Am, Cj, B7, B7, Em, B7]
SUN = [(0, 0, "E5", 1), (0, 1, "G#5", 1), (0, 2, "B5", 2), (1, 0, "C#6", 1), (1, 1, "B5", 1), (1, 2, "G#5", 2), (2, 0, "A5", 1), (2, 1, "C#6", 1), (2, 2, "E6", 2), (3, 0, "D#6", 1), (3, 1, "C#6", 1), (3, 2, "B5", 2),
       (4, 0, "G#5", 1), (4, 1, "B5", 1), (4, 2, "E6", 2), (5, 0, "F#6", 1), (5, 1, "E6", 1), (5, 2, "C#6", 2), (6, 0, "B5", 1), (6, 1, "G#5", 1), (6, 2, "F#5", 1), (6, 3, "D#5", 1), (7, 0, "E5", 3)]        # the same tune when it all works out
SCH = [Ej, Ej, A_, Bj, Ej, A_, Bj, Ej]
P_ = lambda b, t, s, d, v=.5, w=1500, g=.26, trem=None: b.put(pad([hz(x) for x in s], d, v, b.r, min(.2, d / 4), .35, w, trem=trem), t, g, 0, .6)


def score():
    b = Surf(); r = b.r
    # ------------------------------------------------------------ A  four waffles onto a brand-new rocket (01-02b)
    q = c["03"] / 10; b.surf(0, q, CH, 0.85, 1.0); b.tune(0, q, TUNE, 0.66, gl=((1, 0), (7, 0))); b.tk(0.0, 0.7); b.cy(0, .4, 1.0, .10); b.cy(c["02"], .35, .9, .09)
    # ------------------------------------------------------------ B  the boss sees it, and bites (03-04)
    t0 = c["03"]; q = (c["04"] - t0) / 5
    for k, s in enumerate(("E3", "D#3", "D3", "C#3", "C3")): b.gt(t0 + k * q, s, q * .7, .55, trem=.3); b.bass(t0 + k * q, m2(s, -12), .8, .35); b.bl(t0 + (k + .5) * q, (700, 620)[k % 2], .26)
    sn_ = W(1, 9); t0 = c["04"]; k = 9; h = (sn_ - t0 - .04) / k; [b.gt(t0 + i * h, m2("B3", i), h * .9, .34 + .03 * i, pick=0) for i in range(k)]; b.roll(t0 + .2, sn_ - .02, .04, .26)
    b.horn(sn_, ("E3", "A#3", "E4"), .16, .85); b.tk(sn_, 1.0, 54); b.cy(sn_, .5, .8, .14); [b.vb(sn_ + .12 + .07 * i, s, .34, .25) for i, s in enumerate(("A#5", "G5", "E5", "C#5"))]
    # ------------------------------------------------------------ C  "Is that a rocket or ... breakfast?" (05-06)
    for i, t in enumerate((W(2, 0), W(2, 3), W(2, 4))): b.bass(t + .02, ("E2", "B1", "E2")[i], .5, .25); b.bl(t + .02, (820, 1040, 820)[i], .34)
    b.gliss(W(2, 4) + .16, ("E5", "G5", "A#5", "C#6"), .04, .28); t = c["06"]; b.org(t, ("E4", "G#4", "B4", "D5"), .10, .42); t = W(2, 5) + .62; b.horn(t, ("D3", "G#3", "C4"), .13, .62, fall=-3.0); b.tuba(t, "E2", .16, .8)
    # ------------------------------------------------------------ D  the first rocket that can land on a ship (07-09)
    t0, t1 = c["07"], c["10"]; q = (t1 - t0) / 8; b.surf(t0, q, [G_, G_, Cj, Cj, Am, Dj, G_, Dj], .72, .75, .28); P_(b, t0, ("G3", "B3", "D4", "G4"), 4 * q); P_(b, t0 + 4 * q, ("A3", "C4", "E4", "F#4"), 4 * q)
    for x, s, d in ((0, "D4", .9), (1, "G4", .45), (1.5, "B4", .45), (2, "E5", .9), (3, "D5", .9), (4, "C5", .45), (4.5, "B4", .45), (5, "A4", .9)): b.horn(t0 + x * q, (s, m2(s, -12)), d * q, .46, "horn"); b.org(t0 + x * q, m2(s, 12), d * q, .26)
    t = c["08"] + .85; b.gl(t, "D7", .5); b.gl(t + .08, "G7", .4); t = c["09"] + .46; b.horn(t, ("G3", "B3", "D4", "G4"), .30, .66); b.mb(t + .30, "G6", .5); b.mb(t + .42, "D6", .4)
    # ------------------------------------------------------------ E  dumping every rocket in the sea (10-12): a lazy steel guitar, everything slides down
    t0, t1 = c["10"], c["13"]; q = (t1 - t0) / 6; P_(b, t0, ("C3", "G3", "B3", "E4"), 3 * q + .1, .5, 1200); P_(b, t0 + 3 * q, ("A2", "E3", "G3", "C4"), 3 * q, .5, 1200)
    for i, (a, z) in enumerate((("E5", "C5"), ("D5", "B4"), ("C5", "G4"), ("B4", "F#4"), ("A4", "E4"), ("G4", "D#4"))): b.st_(t0 + i * q, a, z, q * .95, .50); b.bass(t0 + i * q, ("C2", "G2", "A1", "E2", "F#1", "B1")[i], .55, .8); b.br(t0 + (i + .5) * q, .30)
    b.tim(c["10"] + .65, "C2", .5, .9); b.tim(c["12"] + .10, "A1", .45, .8)
    # ------------------------------------------------------------ F  the youngest engineer; it costs him (13-17)
    t0, t1 = c["13"], c["14"]; q = (t1 - t0) / 5; b.surf(t0, q, CH[:5], .76, .7, .26); b.tune(t0, q, [x for x in TUNE if x[0] < 4] + [(4, 0, "C5", 1), (4, 1, "E5", 1), (4, 2, "A5", 2)], .55, .16); t = W(5, 1) + .02; b.gl(t, "B6", .4); b.gl(t + .10, "E7", .34)
    t0, t1 = c["14"], c["15"]; k = 9; h = (t1 - t0) / k; [(b.bsn(t0 + i * h, m2("E3", -i), h * .8, .56), b.put(pluck(hz(m2("E4", -i)), .5, r, .15, .8), t0 + i * h, .6, .2, .2), b.bl(t0 + (i + .5) * h, 900 - 40 * i, .22)) for i in range(k)]
    t0, t1 = c["15"], c["16"]; b.horn(t0 + .10, ("B2", "D#3", "A3"), .35, .62, "horn", fall=-1.0); [b.mb(t0 + .10 + .13 * i, ("B5", "D#6", "A6", "F#6")[i % 4], .34, .3 * (-1) ** i) for i in range(5)]; b.bass(t0 + .10, "B1", .7, .6); b.tuba(t0 + .78, "A1", .22, .55, fall=-2)
    t0, pp, t1 = c["16"], c["17"] + .46, c["18"]; k = 7; h = (pp - t0) / k
    for i in range(k): s = ("E2", "F2")[i % 2]; b.bass(t0 + i * h, s, .85, .3); b.bsn(t0 + i * h, m2(s, 12), h * .6, .55, bend=60); b.gt(t0 + (i + .5) * h, m2("B3", i // 2), h * .35, .36 + .02 * i, mute=True); b.sn(t0 + (i + .5) * h, .08 + .02 * i)
    b.put(pluck(hz("E6"), .7, r, .3, .95), pp, .7, 0, .5); b.tk(pp, .8, 58); b.gliss(pp + .03, ("E5", "G5", "B5", "D6", "F#6", "A6", "C7"), .045, .36); b.st_(pp + .10, "E5", "B5", .5, .4, slide=.9)
    # ------------------------------------------------------------ G  smooth, the way it's always been done (18-19): a slow lounge waltz
    t0, t1 = c["18"], c["20"]; q = (t1 - t0) / 9
    for i in range(9):
        t = t0 + i * q; s, ch = (("F2", ("A3", "C4", "E4", "G4")), ("D2", ("A3", "C4", "F4", "A4")), ("C2", ("Bb3", "D4", "E4", "A4")))[i // 3]
        if i % 3 == 0: b.bass(t, s, .72, 1.0); [b.vb(t + .02 * j, x, .24, 1.2, .3 * (-1) ** j) for j, x in enumerate(ch)]
        else: b.stab(t, ch[:3], .24, .25); b.br(t, .42)
    for x, s, d in ((0, "C5", 1.9), (2, "E5", .9), (3, "A5", 1.4), (4.5, "G5", .45), (5, "F5", .9), (6, "E5", 1.4), (7.5, "D5", .45), (8, "C5", .9)): b.clar(t0 + x * q, s, d * q, .44); b.flute(t0 + x * q, m2(s, 12), d * q, .26); b.horn(t0 + x * q, (m2(s, -12),), d * q, .34, "horn")
    t = c["18"] + 1.05; [b.put(pluck(hz(m2("C7", -2 * i)), .4, r, .1, .95), t + .05 * i, .45, -.3, .3) for i in range(8)]
    # ------------------------------------------------------------ H  the front page (20); the breakfast menu (21-21b)
    t0, t1 = c["20"], c["21"]; q = (t1 - t0) / 4
    for x, ch, d in ((0, ("C4", "E4", "G4"), .3), (.33, ("C4", "E4", "G4"), .3), (.67, ("C4", "E4", "G4"), .3), (1, ("E4", "G4", "C5"), .9), (2, ("F4", "A4", "C5"), .4), (2.5, ("G4", "B4", "D5"), .4), (3, ("G4", "C5", "E5"), .9)): b.horn(t0 + x * q, ch, d * q, .62, "horn"); b.sn(t0 + x * q, .2)
    [b.tim(t0 + i * q, ("C2", "G2")[i % 2], .5, .7) for i in range(4)]; b.cy(t0, .5, 1.0, .12); b.cy(t0 + 3 * q, .5, 1.0, .12)
    t0, t1 = c["21"], c["22"]; q = (t1 - t0) / 6
    for i in range(6): b.tuba(t0 + i * q, ("G1", "D2")[i % 2], q * .5, .42); b.put(pluck(hz(("G3", "B3", "D4")[i % 3]), .4, r, .15, .6), t0 + (i + .5) * q, .6, .2, .2); b.sp(t0 + (i + .5) * q, .30)
    for x, s in ((0, "D5"), (.5, "G5"), (1, "B5"), (1.5, "A5"), (2, "G5"), (3, "E5"), (3.5, "A5"), (4, "F#5"), (4.5, "D5"), (5, "G5")): b.mb(t0 + x * q, m2(s, 12), .40); b.clar(t0 + x * q, s, q * .42, .42)
    # ------------------------------------------------------------ I  the whole country calls it Breakfast (22); one customer (23); a syrup company (24)
    t0, t1 = c["22"], c["23"]; q = (t1 - t0) / 5; b.surf(t0, q, [G_, G_, Cj, Dj, G_], .9, 1.0, .34, .24); b.tune(t0, q, [(0, 0, "D6", 1), (0, 1, "B5", 1), (0, 2, "G5", 2), (1, 0, "B5", 1), (1, 1, "D6", 1), (1, 2, "G6", 2), (2, 0, "E6", 1), (2, 1, "C6", 1), (2, 2, "E6", 2), (3, 0, "F#6", 1), (3, 1, "D6", 1), (3, 2, "A5", 2), (4, 0, "G5", 4)], .58, .30); b.horn(t0, ("G3", "B3", "D4"), .12, .6); b.horn(t0 + .15, ("G3", "B3", "D4"), .12, .5)
    t0, t1 = c["23"], c["24"]; b.th(t0 + .05, [(0, "E5"), (.5, "D#5"), (1.0, "B4"), (1.6, "B4")], 1.5, .22, .3); [b.bass(t0 + x * (t1 - t0), s, .5, .5) for x, s in ((.05, "E2"), (.35, "B1"), (.65, "G1"))]; b.mb(W(9, 8) + .02, "E6", .42); b.bl(t0 + .5 * (t1 - t0), 560, .26)
    t0, t1 = c["24"], c["25"]; sl = t0 + .34; b.tk(sl, .7, 60); b.horn(sl, ("E3", "G3", "C#4"), .12, .55); b.st_(t0 + .02, "G4", "E4", .32, .5); [b.st_(sl + .16 + .38 * i, a, z, .40, .52 - .06 * i, slide=.8) for i, (a, z) in enumerate((("E4", "C4"), ("D4", "B3")))]; b.bsn(sl + .16, "C3", .30, .5, bend=-200); b.bsn(sl + .54, "B2", .36, .5, bend=-200)
    # ------------------------------------------------------------ J  the big day (25); something weird happens (26)
    t0, t1 = c["25"], c["26"]; b.roll(t0 - .30, t0 + .08, .08, .4); on = t0 + .10; b.tk(on, 1.0, 50); b.cy(on, .8, 1.5, .20); b.tim(on, "E2", .9, 1.4); b.horn(on, ("E3", "B3", "E4", "G#4"), t1 - on - .05, .72, "horn"); P_(b, on, ("E2", "B2", "E3", "G#3", "B3"), t1 - on, .6, 1800, .30)
    for i, s in enumerate(("E4", "F#4", "G#4", "B4", "C#5", "E5", "F#5", "G#5")): b.gt(on + .10 + i * (t1 - on - .1) / 8, s, (t1 - on) / 8, .5, low=True); b.sn(on + .10 + i * (t1 - on - .1) / 8, .14 + .02 * i)
    t0, t1 = c["26"], c["27"]; d = t1 - t0; P_(b, t0, ("E3", "A#3", "D#4", "F#4"), d, .55, 1500, .28, lambda t: .8 + .2 * np.sin(TAU * 5 * t)); b.th(t0 + .10, [(0, "B4"), (.35, "E5"), (.7, "A#5"), (1.1, "F5"), (1.5, "F#5"), (1.9, "D#5")], d - .12, .50); [b.mb(t0 + .1 + i * d / 9, ("D#6", "A5", "F#6", "C6", "A#5", "E6", "C6", "F#5", "D#5")[i], .32, .4 * (-1) ** i) for i in range(9)]; b.bass(t0, "E2", .7, 1.4); b.tk(t0 + .02, .6, 48)
    # ------------------------------------------------------------ K  his rocket comes back (27); nothing's broken, nobody hit the button (28-29)
    t0, t1 = c["27"], c["28"]; d = t1 - t0; P_(b, t0, ("E2", "B2", "F#3", "G3"), d, .5, 900, .28); b.th(t0, [(0, "G6"), (d * .8, "G4"), (d, "F#4")], d, .42); [b.bass(t0 + i * d / 6, ("E2", "E2", "F2", "E2", "D#2", "E2")[i], .6 + .03 * i, .3) for i in range(6)]; t = W(12, 2); b.horn(t, ("E3", "G3", "B3", "F#4"), .5, .6, "horn"); b.tim(t, "E2", .7, 1.0)
    t0, t1 = c["28"], c["30"]; k = 8; h = (t1 - t0) / k
    for i in range(k): b.bl(t0 + (i + .5) * h, (700, 560)[i % 2], .28); b.put(pluck(hz(("E3", "B2")[i % 2]), .40, r, .15, .5), t0 + i * h, .7, 0, .15)
    b.gl(c["28"] + .25, "E7", .26); b.gt(c["29"] + .20, "E4", .5, .30, trem=.6); b.gt(c["29"] + .80, "D#4", .6, .30, trem=.6); b.gt(c["29"] + 1.12, "B3", .4, .26, trem=.6)
    # ------------------------------------------------------------ L  and his boss is thrilled (30-31b): a march with too much tuba
    t0, t1 = c["30"], c["32"]; q = (t1 - t0) / 11
    for i in range(11): s, ch = (("C2", ("G3", "C4", "E4")), ("G1", ("G3", "B3", "F4")))[(i // 2) % 2]; t = t0 + i * q; g = 1.0 if i < 4 else .70; b.tuba(t, s if i % 2 == 0 else m2(s, 7 if s == "C2" else 5), .22, .68 * g); b.stab(t + .5 * q, ch, .42 * g); b.sn(t + .5 * q, .16 * g); b.ki(t, .5 * g); b.br(t + .5 * q, .5 * g)
    for x, s, d in ((0, "E5", .4), (.5, "G5", .4), (1, "C6", .4), (1.5, "G5", .4), (2, "D6", .4), (2.5, "C6", .4), (3, "B5", .4), (3.5, "G5", .4)): b.org(t0 + x * q, (s, m2(s, -5)), d * q, .40); b.horn(t0 + x * q, (m2(s, -12),), d * q, .5)
    for t in (W(16, 0), W(16, 3) + .02, W(16, 4)): b.horn(t, ("G3", "C4", "E4"), .13, .48); b.tk(t, .42)
    b.th(W(16, 5), [(0, "C5"), (.55, "C6"), (1.1, "E5")], 1.05, .28, .4)
    # ------------------------------------------------------------ M  the reason (32-37)
    t0, t1 = c["32"], c["33"]; d = t1 - t0; P_(b, t0, ("E3", "B3", "F#4", "G#4"), d, .5, 1900, .26); b.th(t0, [(0, "B5"), (d, "E5")], d, .24); [b.gt(t0 + i * d / 8, ("B4", "G#4", "E4", "B3")[i % 4], d / 8, .36, trem=.2) for i in range(8)]; b.bass(t0, "E2", .7, 1.0)
    t0, t1 = c["33"], c["34"]; [b.bsn(t0 + i * .20, ("E3", "D#3")[i % 2], .13, .5) for i in range(3)]; [b.put(squeaky(r, 640 + 90 * i), t0 + .66 + .19 * i, .30, .2, .3) for i in range(3)]; b.bass(t0, "A1", .5, .6)
    t0 = c["34"]; import motion6 as MO; ups = (("E3", "B3", "E4"), ("A3", "C#4", "E4"), ("B3", "E4", "G#4"), ("B3", "F#4", "B4"))
    for i, k in enumerate(MO.FOLD): t = t0 + k + .10; b.horn(t, ups[i], .15, .62 + .05 * i); b.tk(t, .7, 60 + 6 * i); b.gl(t, ("E6", "A6", "B6", "E7")[i], .42); b.bass(t, ("E2", "A1", "B1", "E2")[i], .8, .3)
    b.sw(c["35"] - .35, c["35"] + .02, .5); t0, t1 = c["35"], c["37"]; q = (t1 - t0) / 7; b.surf(t0, q, [Ej, A_, Bj, Ej, A_, Fs, Bj], .85, .85, .30); P_(b, t0, ("E3", "B3", "E4", "G#4"), 3 * q, .55, 2000, .28); P_(b, t0 + 3 * q, ("A2", "E3", "C#4", "F#4"), 4 * q, .55, 2200, .28)
    b.tune(t0, q, [x for x in SUN if x[0] < 7], .58, .18); b.sw(c["36"] - .3, c["36"] + .5, .5)
    t0, t1 = c["37"], c["38"]; q = (t1 - t0) / 4; b.cy(t0, .5, 1.0, .14); b.surf(t0, q, [Ej, A_, Bj, Ej], .95, 1.1, .38, .28); b.tune(t0, q, [(0, 0, "E6", 2), (0, 2, "C#6", 1), (0, 3, "B5", 1), (1, 0, "C#6", 1), (1, 1, "E6", 1), (1, 2, "A5", 2), (2, 0, "F#6", 1), (2, 1, "E6", 1), (2, 2, "D#6", 1), (2, 3, "B5", 1), (3, 0, "E6", 4)], .70, .30)
    # ------------------------------------------------------------ N  a solid plate (38-38b); his lets it through (39)
    t0, t1 = c["38"], c["38b"]; k = 8; h = (t1 - t0) / k; [(b.gt(t0 + i * h, m2("E3", i), h * .9, .44 + .02 * i, low=True), b.sn(t0 + (i + .5) * h, .08 + .02 * i), b.bass(t0 + i * h, m2("E1", i), .55, .2)) for i in range(k)]
    t0, t1 = c["38b"], c["39"]; b.horn(t0, ("C3", "E3", "A#3", "D4"), .18, .8); b.tk(t0, .8, 52); b.cy(t0, .5, .9, .14); b.st_(t0 + .02, "C4", "C6", (t1 - t0) * .95, .62, slide=.95); b.gliss(t0 + .06, ("C5", "D5", "E5", "F#5", "G#5", "A#5", "C6", "D6", "E6", "F#6", "G#6", "A#6"), .085, .32)
    t0, t1 = c["39"], c["41"]; q = (t1 - t0) / 4; [(b.bass(t0 + i * q, ("E2", "B1", "A1", "B1")[i], .7, .5), b.sp(t0 + (i + .5) * q, .5)) for i in range(4)]; b.put(whistle_([("E6", 0, .7), ("G#6", 1, .45), ("F#6", 1.5, .45), ("E6", 2, .7), ("C#6", 3, .4), ("E6", 3.5, .5)], q, r), t0, .34, -.15, .4)
    # ------------------------------------------------------------ O  his lands right on the ship (41-42); not a cent (43)
    t0, td = c["41"], c["41"] + .93 * (e["41"] - c["41"]); k = 8; h = (td - t0) / k; b.roll(t0, td, .05, .42); P_(b, t0, ("B2", "F#3", "A3", "D#4"), td - t0, .55, 1500, .28)
    for i in range(k): s = ("B4", "C#5", "D#5", "E5", "F#5", "G#5", "A5", "A#5")[i]; b.gt(t0 + i * h, m2(s, -12), h, .46 + .03 * i, pick=2 / h * .5, low=True); b.org(t0 + i * h, s, h * .8, .22); b.bass(t0 + i * h, "B1", .6 + .03 * i, .2)
    b.tk(td, 1.0, 46); b.tim(td, "E2", 1.0, 1.4); b.cy(td, .9, 1.6, .22); b.horn(td, ("E3", "B3", "E4", "G#4", "B4"), .60, .85, "horn"); b.gl(td + .22, "B6", .45); b.gl(td + .32, "E7", .45); b.gt(td, "E4", .7, .7, pick=11, low=True)
    t0, t1 = c["43"], c["44"]; q = (t1 - t0) / 4; b.surf(t0, q, [Ej, A_, Bj, Ej], .78, .75, .30); b.tune(t0, q, [(0, 0, "G#5", 1), (0, 1, "B5", 1), (0, 2, "E6", 2), (1, 0, "C#6", 1), (1, 1, "E6", 1), (1, 2, "C#6", 2), (2, 0, "B5", 1), (2, 1, "G#5", 1), (2, 2, "F#5", 2), (3, 0, "E5", 3)], .56, .20)
    # ------------------------------------------------------------ P  a smooth rocket lands wherever it feels like (44-45): the waltz again, and it loses its feet
    t0, sp, t1 = c["44"], c["44"] + .58 * (e["44"] - c["44"]), c["46"]; q = (sp - t0) / 3; [(b.vb(t0 + i * q, ("C5", "E5", "A5")[i], .4, .8), b.clar(t0 + i * q, ("C5", "E5", "A5")[i], q * .9, .42), b.br(t0 + i * q, .4)) for i in range(3)]; b.bass(t0, "F2", .7, .9); b.th(t0, [(0, "C6"), (sp - t0, "A4")], sp - t0, .22)
    b.tim(sp, "D2", .8, 1.0); b.tk(sp, .7, 48); b.horn(sp, ("D3", "G#3", "C4"), .5, .6, "horn", fall=-5.0); t0 = c["45"]; h = (t1 - t0) / 7
    for i, s in enumerate(("A4", "C5", "Eb5", "F#5", "Eb5", "C5", "A4")): b.st_(t0 + i * h, m2(s, -1), s, h * .95, .36, .5 - .16 * i); b.bsn(t0 + i * h, ("D2", "Ab2")[i % 2], h * .5, .46)
    b.sw(t1 - .5, t1 + .02, .4)
    # ------------------------------------------------------------ Q  breakfast (46-46c): the diner's own little waltz; far below something starts to hum
    t0, t1 = c["46"], c["47"]; q = (t1 - t0) / 15; WZ = (("C2", ("G3", "C4", "E4")), ("A1", ("A3", "C4", "E4")), ("F2", ("A3", "C4", "F4")), ("G1", ("G3", "B3", "F4")), ("C2", ("G3", "C4", "E4")))
    for i in range(15):
        s, ch = WZ[i // 3]; t = t0 + i * q
        if i % 3 == 0: b.bass(t, s, .72, .6); b.tuba(t, s, q * .7, .36)
        else: b.acc(t, ch, q * .40, .32); b.stab(t, ch, .26, .2)
    for x, s, d in ((0, "E5", 1), (1, "G5", 1), (2, "C6", 1), (3, "B5", 1.5), (4.5, "A5", .5), (5, "E5", 1), (6, "F5", 1), (7, "A5", 1), (8, "C6", 1), (9, "D6", 1.5), (10.5, "B5", .5), (11, "G5", 1), (12, "C6", 1.2), (13.5, "E6", 1.3)): b.acc(t0 + x * q, s, d * q * .92, .48); b.gl(t0 + x * q, m2(s, 12), .20)
    hum = c["46c"] + .3; b.put(pad([hz(s) for s in ("E1", "B1", "F2")], t1 - hum + .1, .6, r, 1.2, .1, 420, trem=lambda t: .75 + .25 * np.sin(TAU * 9 * t)), hum, .30, 0, .3)
    # ------------------------------------------------------------ R  he looks through his waffle (47): there it stands. Oh. (48)  Bang (49), home (49-50)
    t0, t1 = c["47"], c["48"]; [b.mb(t0 + .02 + .11 * i, s, .42, .3 * (-1) ** i) for i, s in enumerate(("E6", "F#6", "G6", "B6"))]; b.vb(t0 + .46, "E6", .4, .5); b.vb(t0 + .46, "B6", .3, .5); P_(b, t0 + .44, ("E3", "B3", "E4", "G#4"), .5, .4, 1600, .24)
    t0, bu = c["48"], c["49"] + .16; b.bl(t0 + .16, 620, .5); b.st_(t0 + .16, "B4", "E4", .40, .5, slide=.9); b.sw(t0 + .10, bu, 1.0); b.roll(t0 + .20, bu, .03, .55); b.put(pad([hz(s) for s in ("E2", "A#2", "E3")], bu - t0 - .1, .6, r, .5, .05, 750, trem=lambda t: .75 + .25 * np.sin(TAU * 11 * t)), t0 + .1, .32, 0, .4); [b.gt(t0 + .3 + i * (bu - t0 - .3) / 9, m2("E3", i), .07, .30 + .03 * i, mute=True) for i in range(9)]
    b.tk(bu, 1.0, 44); b.tk(bu + .02, 1.0, 58, .2); b.horn(bu, ("E2", "E3", "B3", "E4", "A#4"), .42, 1.0); b.tim(bu, "E2", 1.0, 1.2); b.cy(bu, .95, 1.4, .26)
    t0, hit_ = bu + .12, c["50"] + .29; k = 14; h = (hit_ - t0) / k; [(b.gt(t0 + i * h, m2("E5", i), h, .46), b.flute(t0 + i * h, m2("E6", i), h, .26)) for i in range(k)]; [(b.bass(t0 + i * (hit_ - t0) / 4, s, .85, .25), b.sn(t0 + (i + .5) * (hit_ - t0) / 4, .22)) for i, s in enumerate(("E2", "D2", "C2", "B1"))]
    b.tk(hit_, 1.0, 52); b.cy(hit_, .8, .9, .2); b.horn(hit_, ("B2", "F#3", "C4"), .10, .85); E_ = END - hit_
    for x, s in ((.36, "B3"), (.52, "B3"), (.68, "C#4"), (.84, "D#4")): b.gt(hit_ + x * E_, s, .15 * E_, .62, low=True); b.sn(hit_ + x * E_, .16)              # picks up into the first note again
    ir = make_ir(0.65, 5, pre=0.010, hf=1.1); out = b.dry + .85 * convolve_st(b.wet, ir)[:, :N] + .42 * convolve_st(b.spr, spring())[:, :N]; out = hp(out, 38); n0 = ns(END); tail = out[:, n0:n0 + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out                      # what still rings at the end rings on at the start


def squeaky(r, f): t = tt(.13); u = t / .13; p = phase(f * (1 + .5 * np.sin(np.pi * u))); return fades((np.sin(p) + .4 * np.sin(2 * p)) * np.sin(np.pi * u), .01, .02)


def whistle_(notes, q, r):
    """Somebody who has nothing to worry about."""
    m = ns(max(x + d for _, x, d in notes) * q + .1); y = np.zeros(m)
    for s, x, d in notes: t = tt(d * q); y_ = np.sin(phase(hz(s) * (1 + .010 * np.sin(TAU * 5.6 * t) * np.clip(t / .15, 0, 1) - .04 * np.exp(-t / .025)))) + .06 * bp(r.standard_normal(len(t)), 1200, 5000, 1); i = ns(x * q); y[i:i + len(t)] += fades(y_, .02, .04)[: m - i]
    return y * .5


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/rkt/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
