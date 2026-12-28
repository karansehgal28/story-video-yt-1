"""A Norwegian harbor tune for the submarine film: hardanger fiddle, accordion, plucked bass, tuba, and bells for everything under water.
Every section lands on its cut, so a new recording only stretches the beats. The last run leads into the first note, so the short can loop."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/sub"]
import plan                                                               # this film's pictures first; the older scores read them from here too
sys.path[:0] = ["/home/claude/jet/car/audio"]
from score4 import *
from instruments import _env

END = plan.END; c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]


def bow(f, dur, vel=0.5, r=None, rel=0.05, slide=0.0, vib=1.0):
    """Fiddle: a bowed string (every harmonic), the box of the violin around it, and a little rosin."""
    r = r or rng(0); m = ns(dur + rel); t = np.arange(m) / SR; env = _env(m, 0.028, ns(dur), rel, 1.1) * (0.88 + 0.12 * np.sin(np.pi * np.clip(t / max(dur, 1e-3), 0, 1)))
    cents = slide * np.exp(-t / 0.035) + vib * 13 * np.clip((t - 0.12) / 0.18, 0, 1) * np.sin(TAU * 5.9 * t + r.uniform(0, 6)) + 3 * smooth_noise(m, r, 12); p = phase(f * 2 ** (cents / 1200)); y = np.zeros(m)
    for k in range(1, int(min(22, 8200 / f)) + 1):
        q = k * f; g = 1 + 1.6 * math.exp(-((q - 460) / 130) ** 2) + 1.2 * math.exp(-((q - 1050) / 260) ** 2) + 1.5 * math.exp(-((q - 2700) / 800) ** 2); y += np.sin(k * p + 0.9 * k * k) / k ** 1.12 * g * (0.30 if q < 260 else 1)
    y += bp(r.standard_normal(m), 1800, 7000, 1) * 0.05 * (1 + 2.5 * np.exp(-t / 0.02)); return y * env * vel * 0.34


class Sea(Orch):
    def fid(self, t, s, d, v=0.5, p=-0.24, wet=0.38, drone=None, slide=-45.0):
        """Two strings at once, as on a hardanger fiddle: the tune and an open string that hums along."""
        self.put(bow(hz(s), d, v, self.r, slide=slide), t, 0.46, p, wet)
        if drone: self.put(bow(hz(drone), d, v * 0.42, self.r, slide=0, vib=0.2), t, 0.40, p - 0.08, wet)

    def polka(self, t0, q, ch, v=0.8, st_=0.40, sn=0.16, tb=True, acc=0.0):
        """Oom-pah: bass on the beat, a chord on the off-beat."""
        for i, (s, n_) in enumerate(ch):
            t = t0 + i * q; self.bass(t, s, v)
            if tb: self.tuba(t, s, q * 0.42, 0.50 * v)
            self.stab(t + q / 2, n_, st_, 0.2)
            if acc: self.acc(t + q / 2, n_, q * 0.26, acc)
            if sn: self.sn(t + q / 2, sn); self.sn(t + 0.77 * q, sn * 0.5)

    def reel(self, t0, q, notes, v=0.55, drone="A4", low=True, gl=(), acc=0.0, swing=0.54):
        """notes: [(beat, sixteenth, name, sixteenths long)]"""
        w = lambda j: (0, swing / 2, 0.5, 0.5 + swing / 2)[j] if j < 4 else j / 4
        for b_, j, s, k in notes:
            t = t0 + (b_ + w(j)) * q; d = k * q / 4; self.fid(t, s, d * 0.90, v * (1.0 if j == 0 else 0.82), drone=drone if j == 0 or k > 1 else None, slide=-45 if k > 1 else -15)
            if low and k >= 1: self.clar(t, m2(s, -12), d * 0.80, v * 0.50)
            if acc: self.acc(t, s, d * 0.85, acc)
            if (b_, j) in gl: self.gl(t, m2(s, 12), 0.36)

    def sonar(self, t, s="A5", v=0.5, p=0.0): self.put(sonar_(hz(s), v), t, 0.30, p, 0.9)


def sonar_(f, v=0.5, d=1.5):
    t = tt(d); return fades((np.sin(TAU * f * t) + 0.25 * np.sin(TAU * 2.003 * f * t)) * np.exp(-t / 0.34) * v, 0.004, 0.2)


Dm_, D_, F__, C__, Bb, A7, Gm, G_ = ("D2", ("A3", "D4", "F4")), ("D2", ("A3", "D4", "F#4")), ("F2", ("A3", "C4", "F4")), ("C2", ("G3", "C4", "E4")), ("Bb1", ("Bb3", "D4", "F4")), ("A1", ("A3", "C#4", "G4")), ("G2", ("Bb3", "D4", "G4")), ("G2", ("B3", "D4", "G4"))
alt = lambda ch, s: (s, ch[1])
TUNE = [(0, 0, "A5", 1), (0, 1, "G5", 1), (0, 2, "F5", 1), (0, 3, "G5", 1), (1, 0, "A5", 2), (1, 2, "D5", 1), (1, 3, "E5", 1), (2, 0, "F5", 1), (2, 1, "G5", 1), (2, 2, "E5", 1), (2, 3, "F5", 1), (3, 0, "D5", 2), (3, 2, "A4", 2),
        (4, 0, "C5", 1), (4, 1, "D5", 1), (4, 2, "E5", 1), (4, 3, "C5", 1), (5, 0, "G5", 2), (5, 2, "E5", 1), (5, 3, "C5", 1), (6, 0, "A5", 1), (6, 1, "G5", 1), (6, 2, "F5", 1), (6, 3, "E5", 1), (7, 0, "F5", 2), (7, 2, "D6", 2),
        (8, 0, "C#6", 1), (8, 1, "A5", 1), (8, 2, "G5", 1), (8, 3, "E5", 1), (9, 0, "D5", 2), (9, 2, "E5", 1), (9, 3, "C#5", 1)]
CH = [Dm_, alt(Dm_, "A1"), F__, alt(F__, "C2"), C__, alt(C__, "G1"), Dm_, Bb, A7, alt(A7, "E2")]
SUN = [(0, 0, "D5", 1), (0, 1, "F#5", 1), (0, 2, "A5", 2), (1, 0, "B5", 1), (1, 1, "A5", 1), (1, 2, "F#5", 2), (2, 0, "G5", 1), (2, 1, "B5", 1), (2, 2, "D6", 2), (3, 0, "C#6", 1), (3, 1, "B5", 1), (3, 2, "A5", 2),
       (4, 0, "F#5", 1), (4, 1, "A5", 1), (4, 2, "D6", 2), (5, 0, "E6", 1), (5, 1, "D6", 1), (5, 2, "B5", 2), (6, 0, "A5", 1), (6, 1, "F#5", 1), (6, 2, "E5", 1), (6, 3, "C#5", 1), (7, 0, "D5", 3)]       # the same tune when it all works out


def score():
    b = Sea(); r = b.r
    # ------------------------------------------------------------ A  the truck loses its wheels, the submarine gets them (01-03b)
    t1 = c["04"]; q = t1 / 10; b.polka(0, q, CH, 0.85, 0.42, 0.15); b.reel(0, q, TUNE, 0.60, gl=((0, 0), (5, 0))); b.tk(0.0, 0.6)
    t = 1.12; b.tuba(t, "D1", 0.30, 0.95); b.tk(t, 0.9, 52); b.cy(t, 0.35, 0.6, 0.10); t = c["03b"]; b.tk(t, 0.7, 60); b.tim(t, "D2", 0.5, 0.8)
    # ------------------------------------------------------------ B  the boss sees it and swallows his whistle (04-05)
    t0 = c["04"]
    for k, s in enumerate(("D3", "C#3", "C3", "B2")): b.tuba(t0 + 0.24 * k, s, 0.18, 0.75); b.bass(t0 + 0.24 * k, m2(s, -12), 0.8, 0.35); b.tk(t0 + 0.24 * k, 0.4)
    t0 = c["05"]; b.horn(t0, ("A3", "D#4", "F#4"), 0.18, 0.62); b.bl(t0, 1150, 0.6); n_ = ("E6", "D6", "C6", "A5", "F#5", "D#5", "C5"); [b.vb(t0 + 0.42 + 0.075 * i, s, 0.42, 0.25, 0.2 - 0.05 * i) for i, s in enumerate(n_)]; b.bsn(t0 + 1.00, "D2", 0.22, 0.7, bend=-80); b.bl(t0 + 1.02, 420, 0.55)
    # ------------------------------------------------------------ C  "Is that a submarine or a shopping cart?" (06-07)
    for i, t in enumerate((W(2, 0), W(2, 1), W(2, 3), W(2, 3) + 0.28)): b.bl(t + 0.02, (820, 1040)[i % 2], 0.38); b.bass(t + 0.02, ("D2", "A1")[i % 2], 0.42, 0.25)
    t0 = c["07"]; b.gliss(t0, ("D5", "F5", "G#5", "B5", "D6", "F6", "G#6", "B6"), 0.032, 0.36)
    for i in range(6): b.put(pluck(hz(("D5", "G#5")[i % 2]), 0.42, r, 0.10, 0.9), W(2, 6) + 0.06 + 0.13 * i, 0.60, 0.25 * (-1) ** i, 0.2)                 # a wheel that squeaks round
    t = e["07"] - 0.20; b.horn(t, ("A3", "C4", "F#4"), 0.14, 0.60, "horn", fall=-3.0); b.tuba(t, "D2", 0.14, 0.8)
    # ------------------------------------------------------------ D  the deepest submarine in the world (08-08b); the cable (09-10)
    t0, t1 = c["08"], c["09"]; q = (t1 - t0) / 6; b.put(pad([hz(s) for s in ("D3", "A3", "F#4", "A4")], 3 * q + 0.1, 0.5, r, 0.15, 0.5, 1700), t0, 0.26, 0, 0.6); b.put(pad([hz(s) for s in ("G2", "D4", "G4", "B4")], 3 * q, 0.5, r, 0.15, 0.5, 1700), t0 + 3 * q, 0.26, 0, 0.6)
    for x, s, d in ((0, "D4", .9), (1, "F#4", .45), (1.5, "A4", .45), (2, "D5", .9), (3, "B4", 1.4), (4.5, "A4", .45), (5, "G4", .9)): b.horn(t0 + x * q, (s, m2(s, -12)), d * q, 0.50, "horn"); b.fid(t0 + x * q, m2(s, 12), d * q, 0.40)
    for i in range(6): b.bass(t0 + i * q, ("D2", "A1", "D2", "G2", "D2", "E2")[i], 0.7, 0.8); b.tim(t0 + i * q, ("D2", "A2")[i % 2], 0.35, 0.8); b.sn(t0 + (i + 0.5) * q, 0.12)
    for i, s in enumerate(("D6", "F#6", "A6", "D7")): b.gl(W(3, 6) + 0.10 * i, s, 0.36, -0.3 + 0.2 * i)
    t0 = c["09"]; sn_ = W(3, 16) + 0.12
    for i, s in enumerate(("D3", "F3", "E3", "G#3")): b.bsn(t0 + i * (sn_ - t0) / 4, s, 0.13, 0.55); b.mb(t0 + (i + 0.5) * (sn_ - t0) / 4, m2(s, 24), 0.34, 0.3)
    b.put(pluck(hz("D6"), 0.8, r, 0.35, 0.98), sn_, 0.75, 0, 0.5); b.horn(sn_, ("D#3", "A3", "D4"), 0.12, 0.72); b.tk(sn_, 0.7); [b.vb(sn_ + 0.09 + 0.07 * i, s, 0.34, 0.25) for i, s in enumerate(("C#6", "Bb5", "G5", "E5"))]
    # ------------------------------------------------------------ E  a whole island without internet (11-12)
    t0, t1 = c["11"], c["13"]; q = (t1 - t0) / 6; b.put(pad([hz(s) for s in ("Bb2", "F3", "A3", "D4")], 3 * q + 0.1, 0.5, r, 0.2, 0.5, 1100), t0, 0.26, 0, 0.7); b.put(pad([hz(s) for s in ("A2", "E3", "G3", "C#4")], 3 * q, 0.5, r, 0.2, 0.4, 1100), t0 + 3 * q, 0.26, 0, 0.7)
    for x, s, d in ((0, "D5", 1.4), (1.5, "E5", .4), (2, "F5", .9), (3, "E5", .9), (4, "C#5", .45), (4.5, "D5", .4), (5, "E5", .9)): b.fid(t0 + x * q, s, d * q, 0.44, drone="A4" if d > 1 else None)
    for i in range(12): b.put(pluck(hz(("D4", "A4", "F4", "A4", "D4", "A4", "C#4", "G4", "E4", "G4", "C#4", "G4")[i]), 0.32, r, 0.35, 0.6), t0 + i * q / 2, 0.55, 0.3 * (-1) ** i, 0.35)
    for i in range(3): b.bass(t0 + 2 * i * q, ("Bb1", "F2", "A1")[i], 0.5, 1.0)
    # ------------------------------------------------------------ F  the youngest engineer (13-16)
    t0, bx = c["13"], c["14"] + 0.52; q = (bx - t0) / 6; b.polka(t0, q, CH[:6], 0.80, 0.40, 0.12, tb=False); b.reel(t0, q, [x for x in TUNE if x[0] < 6], 0.55, gl=((1, 0),))
    b.horn(bx, ("D3", "G#3", "D4"), 0.16, 0.8); b.tk(bx, 0.85, 54); b.tuba(bx, "D1", 0.24, 0.9); q = (c["15"] - bx - 0.30) / 4; [b.bsn(bx + 0.32 + i * q, s, q * 0.7, 0.55) for i, s in enumerate(("F3", "E3", "D#3", "D3"))]; b.bl(c["15"] - 0.16, 520, 0.4)
    t0, t1 = c["15"], c["17"]; q = (t1 - t0) / 4; b.polka(t0, q, [Gm, Dm_, A7, Dm_], 0.80, 0.42, 0.12, tb=False); b.reel(t0, q, [(0, 0, "G5", 1), (0, 1, "A5", 1), (0, 2, "Bb5", 1), (0, 3, "G5", 1), (1, 0, "A5", 2), (1, 2, "F5", 2), (2, 0, "E5", 1), (2, 1, "G5", 1), (2, 2, "C#5", 1), (2, 3, "E5", 1), (3, 0, "D5", 2)], 0.55); b.gl(t0 + 3.33 * q, "A6", 0.42); b.gl(t0 + 3.55 * q, "D7", 0.36)
    # ------------------------------------------------------------ G  smooth like a whale, the way it's always been done (17-19): a slow waltz
    t0, t1 = c["17"], c["20"]; q = (t1 - t0) / 9
    for i in range(9):
        t = t0 + i * q; s, ch = (("F2", ("A3", "C4", "F4")), ("Bb1", ("Bb3", "D4", "F4")), ("C2", ("Bb3", "C4", "E4")))[i // 3]
        if i % 3 == 0: b.bass(t, s, 0.75, 1.0); b.tuba(t, s, q * 0.8, 0.50); b.cy(t, 0.25, 0.7, 0.07)
        else: b.acc(t, ch, q * 0.45, 0.36); b.stab(t, ch, 0.30, 0.25)
    for x, s, d in ((0, "C5", 1.9), (2, "D5", .9), (3, "F5", 1.4), (4.5, "G5", .45), (5, "A5", .9), (6, "G5", 1.4), (7.5, "E5", .45), (8, "F5", .9)): b.fid(t0 + x * q, s, d * q, 0.52, slide=-70); b.flute(t0 + x * q, m2(s, 12), d * q, 0.28); b.horn(t0 + x * q, (m2(s, -12),), d * q, 0.36, "horn")
    b.tk(c["18"] + 0.02, 0.6, 58); b.put(bow(hz("F3"), 0.75, 0.5, r, slide=-500), c["19"] + 0.05, 0.4, 0.3, 0.9)
    # ------------------------------------------------------------ H  twice as fast (20); his crawls out and gets a ticket (21-22)
    t0, t1 = c["20"], c["21"]; q = (t1 - t0) / 4; b.sw(t0 - 0.3, t0 + 0.1, 0.6); b.polka(t0, q, [Dm_, alt(Dm_, "F2"), Gm, A7], 0.95, 0.46, 0.22)
    for i in range(16): s = ("D5", "F5", "A5", "D6", "A5", "F5", "D5", "F5", "G5", "Bb5", "D6", "G6", "E6", "C#6", "A5", "G5")[i]; b.fid(t0 + i * q / 4, s, q * 0.22, 0.56, slide=0); b.put(tick(0.35, r, 0.04), t0 + i * q / 4, 0.4, 0.3, 0.05)
    t0, st_ = c["21"], c["22"] + 0.48; h = (st_ - t0) / 6
    for i in range(6): s = ("D2", "A2", "C#2", "A2", "C2", "A2")[i]; b.bsn(t0 + i * h, s, h * 0.6, 0.62); b.bl(t0 + (i + 0.5) * h, (640, 720)[i % 2], 0.26)
    b.horn(st_, ("A3", "D#4"), 0.10, 0.62); b.bl(st_, 1400, 0.6); b.sn(st_, 0.3); b.gl(st_ + 0.14, "A6", 0.40)
    # ------------------------------------------------------------ I  the whole island laughs; one sailor who lost a bet (23a-26)
    t0, t1 = c["23a"], c["25"]; q = (t1 - t0) / 8; FU = [("F2", ("A4", "C5", "F5")), ("C2", ("A4", "C5", "F5")), ("Bb1", ("Bb4", "D5", "F5")), ("F2", ("A4", "C5", "F5")), ("C2", ("Bb4", "C5", "E5")), ("G1", ("Bb4", "C5", "E5")), ("F2", ("A4", "C5", "F5")), ("C2", ("G4", "C5", "E5"))]
    b.polka(t0, q, [(s, tuple(m2(x, -12) for x in ch)) for s, ch in FU], 0.85, 0.36, 0.18)
    for b_, j, s, k in ((0, 0, "C6", 1), (0, 1, "A5", 1), (0, 2, "F5", 2), (1, 0, "A5", 1), (1, 1, "C6", 1), (1, 2, "F6", 2), (2, 0, "D6", 1), (2, 1, "Bb5", 1), (2, 2, "D6", 2), (3, 0, "C6", 2), (3, 2, "A5", 2), (4, 0, "G5", 1), (4, 1, "Bb5", 1), (4, 2, "E5", 2), (5, 0, "G5", 1), (5, 1, "C6", 1), (5, 2, "Bb5", 2), (6, 0, "A5", 1), (6, 1, "G5", 1), (6, 2, "F5", 2), (7, 0, "E5", 1), (7, 1, "G5", 1), (7, 2, "C6", 2)): t = t0 + (b_ + j / 4) * q; b.acc(t, (s, m2(s, -12)), k * q / 4 * 0.85, 0.50); b.put(pluck(hz(s), 0.40, r, 0.12, 0.95), t, 0.45, -0.3, 0.3)
    t0, t1 = c["25"], c["26"]; q = (t1 - t0) / 4; [b.sn(t0 + i * q / 2, 0.16 + 0.03 * i) for i in range(5)]; b.horn(t0, ("C4", "F4"), 0.12, 0.45, "horn"); b.horn(t0 + q, ("F4", "A4"), 0.40, 0.50, "horn")                                  # a small salute ...
    t0 = c["26"]; [b.horn(t0 + 0.26 * i, (s,), 0.22 if i < 2 else 0.42, 0.55, "horn", fall=-0.6 if i < 2 else -2.5) for i, s in enumerate(("A3", "G#3", "G3"))]; [b.tuba(t0 + 0.26 * i, s, 0.2, 0.55) for i, s in enumerate(("F2", "E2", "Eb2"))]                         # ... and why he is here
    # ------------------------------------------------------------ J  the big dive; something weird happens (27-28)
    t0, t1 = c["27"], c["28"]; q = (t1 - t0) / 4; b.tk(t0, 0.9, 56); b.cy(t0, 0.6, 1.2, 0.15)
    for x, ch, d in ((0, ("D4", "F#4", "A4"), .5), (.67, ("D4", "F#4", "A4"), .25), (1, ("F#4", "A4", "D5"), .9), (2, ("G4", "B4", "D5"), .3), (2.33, ("A4", "C#5", "E5"), .3), (2.67, ("B4", "D5", "F#5"), .3), (3, ("A4", "D5", "F#5"), .9)): b.horn(t0 + x * q, ch, d * q, 0.66, "horn")
    [b.tim(t0 + i * q, ("D2", "A2")[i % 2], 0.6, 0.7) for i in range(4)]; b.roll(t0 + 2 * q, t1, 0.08, 0.34)
    t0, t1 = c["28"], c["29"]; d = t1 - t0; b.put(pad([hz(s) for s in ("D3", "A3", "E4", "G#4")], d, 0.55, r, 0.25, 0.4, 1500, trem=lambda t: 0.8 + 0.2 * np.sin(TAU * 5 * t)), t0, 0.28, 0, 0.9)
    for i in range(10): b.mb(t0 + i * d / 10, ("D6", "C6", "Bb5", "G#5", "F#5", "E5", "D5", "C5", "Bb4", "G#4")[i], 0.36, 0.5 - 0.1 * i)                      # down, down, down
    b.sonar(t0 + 0.06, "D6", 0.55, -0.3); b.sonar(t0 + d / 2, "D6", 0.42, 0.3); b.bass(t0, "D2", 0.6, 1.2)
    # ------------------------------------------------------------ K  it sinks and stays there (29-30); no alarm, no call for help (31-32)
    t0, th = c["29"], 43.15; n_ = ("D4", "C#4", "C4", "B3", "Bb3", "A3", "G#3", "G3", "F#3", "F3", "E3"); h = (th - 0.10 - t0) / len(n_)
    for i, s in enumerate(n_): b.bsn(t0 + i * h, s, h * 0.84, 0.52); b.vb(t0 + i * h, m2(s, 12), 0.30, 0.6); b.put(pluck(hz(m2(s, -12)), 0.45, r, 0.3, 0.55), t0 + i * h, 0.7, 0, 0.35)
    b.sonar(t0 + 0.4, "A5", 0.45, 0.2); b.tuba(th, "D1", 0.35, 0.85); b.tim(th, "D2", 0.75, 1.5); b.tk(th, 0.7, 46); b.sonar(th + 0.42, "A5", 0.40, -0.2)
    t0, t1 = c["31"], c["33"]; b.put(pad([hz(s) for s in ("D3", "A3", "D4")], t1 - t0, 0.4, r, 0.15, 0.3, 500), t0, 0.20, 0, 0.6); [b.bl(t0 + x * (t1 - t0) / 4 + 0.02, f, 0.30) for x, f in ((0.5, 700), (1.5, 560), (2.5, 700), (3.5, 560))]; b.sonar(c["32"] + 0.35, "A5", 0.42)
    # ------------------------------------------------------------ L  the boss is thrilled (33-34b)
    t0, t1 = c["33"], c["35"]; q = (t1 - t0) / 10
    for i in range(10):
        s, ch = (("F2", ("A3", "C4", "F4")), ("C2", ("Bb3", "C4", "E4")))[(i // 2) % 2]; t = t0 + i * q; g = 1.0 if i < 4 else 0.72; b.tuba(t, s if i % 2 == 0 else m2(s, 7 if s == "C2" else -5), 0.2, 0.62 * g); b.stab(t + 0.5 * q, ch, 0.42 * g); b.br(t + 0.5 * q, 0.6 * g); b.sn(t + 0.5 * q, 0.14 * g)
    for x, s, d in ((0, "A5", .4), (.5, "C6", .4), (1, "F6", .4), (1.5, "C6", .4), (2, "G6", .8), (3, "E6", .4), (3.5, "C6", .4)): b.acc(t0 + x * q, (m2(s, -12),), d * q, 0.50); b.fid(t0 + x * q, m2(s, -12), d * q, 0.44)
    for t in (W(16, 0), W(16, 4)): b.horn(t, ("F3", "C4", "A4"), 0.14, 0.5); b.tk(t, 0.45)
    # ------------------------------------------------------------ M  the reason: his wheels roll right over the mud (35-37)
    t0, t1 = c["35"], c["38"]; q = (t1 - t0) / 8; b.put(pad([hz(s) for s in ("D3", "A3", "F#4", "A4", "E5")], 4 * q + 0.1, 0.55, r, 0.3, 0.4, 2000), t0, 0.28, 0, 0.8); b.put(pad([hz(s) for s in ("G2", "D4", "G4", "B4", "D5")], 4 * q, 0.55, r, 0.2, 0.4, 2000), t0 + 4 * q, 0.28, 0, 0.8)
    b.polka(t0, q, [D_, alt(D_, "A1"), G_, ("A1", ("A3", "C#4", "E4")), D_, alt(G_, "B1"), ("A1", ("A3", "C#4", "G4")), D_], 0.80, 0.38, 0.12, tb=False); b.reel(t0, q, SUN, 0.56, drone="D5", gl=((2, 2), (4, 2), (5, 0)))
    for i in range(16): b.vb(t0 + i * q / 2, ("D5", "A5", "F#5", "A5", "G5", "B5", "A5", "E5", "F#5", "D6", "B5", "G5", "E5", "A5", "F#5", "A5")[i], 0.26, 0.6, 0.35 * (-1) ** i)
    t = c["36"]; b.tk(t, 0.7, 56); b.tim(t, "D2", 0.5, 0.8)
    # ------------------------------------------------------------ N  the smooth one lies down, and is stuck like a boot (38-40)
    t0, ld = c["38"], 56.9; b.put(pad([hz(s) for s in ("F3", "C4", "E4", "A4")], ld - t0, 0.45, r, 0.15, 0.3, 1500), t0, 0.26, 0, 0.7); h = (ld - t0) / 6; [b.fid(t0 + i * h, s, h * 0.95, 0.46, slide=-60) for i, s in enumerate(("C6", "A5", "G5", "F5", "D5", "C5"))]
    b.bsn(ld, "F2", 0.30, 0.7, bend=-120); b.tk(ld, 0.6, 50); b.stab(ld + 0.36, ("F3", "A3", "C4"), 0.32)
    t0 = W(18, 8)
    for i in range(4): t = t0 + i * (c["40"] - t0) / 4; b.put(pluck(hz(("D3", "D#3")[i % 2]), 0.7, r, 0.22, 0.5), t, 0.8, 0, 0.2); b.bsn(t + 0.05, ("D3", "D#3")[i % 2], 0.12, 0.6, bend=90)                                            # it pulls, and pulls
    t = W(18, 12) + 0.02; b.horn(t, ("D3", "F3", "G#3"), 0.40, 0.75, "horn", fall=-4.0); b.tuba(t, "D2", 0.38, 0.85, fall=-4.0); b.bl(t + 0.62, 480, 0.55); b.put(pluck(hz("D6"), 0.4, r, 0.3, 0.9), t + 0.70, 0.45, 0.1, 0.4)
    # ------------------------------------------------------------ O  he fixes it, the light runs home, every phone goes ping (41-43)
    t0, sp, t1, t2 = c["41"], 60.28, c["42"], c["43"]; [b.put(pluck(hz(s), 0.42, r, 0.10, 0.9), t0 + i * (sp - t0) / 5, 0.6, 0.2 * (-1) ** i, 0.2) for i, s in enumerate(("A4", "Bb4", "B4", "C5", "C#5"))]
    b.horn(sp, ("D3", "A3", "D4", "F#4"), 0.35, 0.72); b.cy(sp, 0.5, 1.0, 0.13); b.tk(sp, 0.7); b.gl(sp + 0.05, "D7", 0.5); b.sw(t1 - 0.3, t2 + 0.05, 0.7)
    run = ("D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6", "A6", "B6"); h = (t2 - t1) / len(run); [(b.fid(t1 + i * h, s, h * 0.9, 0.46 + 0.02 * i, slide=0), b.gl(t1 + i * h, s, 0.34, -0.5 + 0.1 * i)) for i, s in enumerate(run)]; [b.bass(t1 + i * (t2 - t1) / 4, s, 0.7, 0.3) for i, s in enumerate(("D2", "E2", "F#2", "A2"))]
    q = (c["44"] - t2) / 3; b.tk(t2, 0.8); b.cy(t2, 0.5, 1.0, 0.12); [(b.bass(t2 + i * q, s, 0.8), b.acc(t2 + i * q, ch, q * 0.6, 0.44), b.stab(t2 + (i + .5) * q, ch, 0.40)) for i, (s, ch) in enumerate((("D2", ("A4", "D5", "F#5")), ("G1", ("B4", "D5", "G5")), ("D2", ("A4", "D5", "F#5"))))]
    # ------------------------------------------------------------ P  the mud lets go (44-44b); like soap (45); the boss goes live (46-47): faster and faster
    t0, pp, t1 = c["44"], 63.83, c["45"]; k = 7; h = (pp - t0) / k
    for i in range(k): b.put(pluck(hz(m2("D3", i)), 0.55 + 0.04 * i, r, 0.14, 0.7), t0 + i * h, 0.8, -0.3 + 0.07 * i, 0.2); b.bsn(t0 + i * h, m2("D2", i), h * 0.7, 0.5); b.sn(t0 + i * h, 0.10 + 0.03 * i)
    b.horn(pp, ("D3", "A3", "C4", "F#4"), 0.2, 0.85); b.tk(pp, 1.0, 50); b.cy(pp, 0.6, 1.0, 0.16); k = int(round((t1 - pp) / 0.085)); h = (t1 - pp) / k
    for i in range(k): s = m2("D4", i); b.fid(pp + i * h, s, h * 0.95, 0.44 + 0.006 * i, slide=0); b.vb(pp + i * h, m2(s, 12), 0.26, 0.3, -0.4 + 0.8 * i / k); b.bass(pp + i * h, m2("D2", i // 2), 0.6, 0.2) if i % 2 == 0 else None
    t0 = c["45"]; q = (c["46"] - t0) / 4; [b.put(pluck(hz(s), 0.5, r, 0.12, 0.95), t0 + i * q / 2, 0.6, 0.25 * (-1) ** i, 0.25) for i, s in enumerate(("F5", "A5", "C6", "A5"))]; b.gliss(66.08, ("C5", "E5", "G5", "Bb5", "C6", "E6", "G6", "Bb6", "C7"), 0.034, 0.44); b.bl(66.08, 1300, 0.55)
    t0, t1 = c["46"], c["48"] - 0.02; k = 9; w_ = np.linspace(1.25, 0.78, k); T = t0 + np.concatenate([[0], np.cumsum(w_ / w_.sum() * (t1 - t0))]); b.sw(t1 - 1.4, t1, 0.8)
    for i in range(k):
        t, h = T[i], T[i + 1] - T[i]; s = i // 2; b.bass(t, m2("D2", s) if i % 2 == 0 else m2("A1", s), 0.85, 0.3); b.tuba(t, m2("D2", s) if i % 2 == 0 else m2("A1", s), 0.14, 0.55); b.stab(t + h / 2, [m2(x, s) for x in ("A3", "D4", "F4")], 0.42, 0.14); b.tk(t, 0.45 + 0.05 * i, 60 + 2 * i); b.sn(t + h / 2, 0.14 + 0.03 * i); b.sn(t + 0.75 * h, 0.08 + 0.02 * i)
        for j, x in enumerate((("A5", "G5", "F5", "G5"), ("A5", "D5", "F5", "A5"))[i % 2]): b.fid(t + j * h / 4, m2(x, s), h * 0.22, 0.54, drone="A4" if j == 0 and s == 0 else None, slide=0)
    b.roll(t1 - 1.2, t1, 0.06, 0.5)
    # ------------------------------------------------------------ Q  he sees it on his phone (48), it shoots out (49), he flies home filming (49b), through the roof (50)
    t = c["48"]; b.bl(t + 0.06, 620, 0.45); b.put(pluck(hz("D6"), 0.5, r, 0.3, 0.9), t + 0.06, 0.5, 0.1, 0.4); bu = 70.44; b.sw(t + 0.30, bu, 0.9); b.roll(t + 0.35, bu, 0.03, 0.55); b.put(pad([hz(s) for s in ("D2", "G#2", "D3")], bu - t - 0.3, 0.6, r, 0.5, 0.05, 700, trem=lambda t: 0.75 + 0.25 * np.sin(TAU * 11 * t)), t + 0.3, 0.30, 0, 0.4)
    b.tk(bu, 1.0, 44); b.tk(bu + 0.02, 1.0, 58, 0.2); b.horn(bu, ("D2", "D3", "A3", "D4", "G#4"), 0.45, 1.0); b.tim(bu, "D2", 1.0, 1.2); b.cy(bu, 0.95, 1.5, 0.26)
    [b.vb(bu + 0.12 + 0.05 * i, s, 0.4, 0.3, -0.4 + 0.1 * i) for i, s in enumerate(("D5", "F5", "G#5", "B5", "D6", "F6", "G#6", "B6", "D7"))]
    t0, t1 = c["49b"], c["50"] - 0.02; k = 16; h = (t1 - t0) / k; [b.fid(t0 + i * h, m2("D6", (i if i < 7 else 13 - i)), h * 1.0, 0.44, slide=0) for i in range(k)]; [(b.bass(t0 + i * (t1 - t0) / 4, s, 0.85, 0.25), b.stab(t0 + (i + .5) * (t1 - t0) / 4, ("A3", "D4", "F4"), 0.4, 0.12)) for i, s in enumerate(("D2", "C2", "Bb1", "A1"))]
    hit_ = c["50"] + 0.24; [b.flute(c["50"] - 0.10 + 0.03 * i, m2("B6", -i), 0.036, 0.36) for i in range(11)]; b.tk(hit_, 1.0, 52); b.cy(hit_, 0.8, 0.9, 0.2); b.horn(hit_, ("A2", "E3", "Bb3"), 0.10, 0.85); E_ = END - hit_
    for x, s in ((0.52, "E5"), (0.68, "G5"), (0.84, "C#6")): b.fid(hit_ + x * E_, s, 0.14 * E_, 0.55, slide=0); b.clar(hit_ + x * E_, m2(s, -12), 0.05, 0.4)              # runs into the first note again
    ir = make_ir(0.80, 5, pre=0.010, hf=1.1); out = b.dry + 0.9 * convolve_st(b.wet, ir)[:, :N]; out = hp(out, 38); n0 = ns(END); tail = out[:, n0:n0 + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out                      # what still rings at the end rings on at the start


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/sub/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
