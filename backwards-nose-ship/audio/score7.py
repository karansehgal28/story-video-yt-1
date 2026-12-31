"""A sea shanty for the backwards nose film: concertina, tin whistle, banjo, frame drum, stomping boots, tuba for the boss.
Every section lands on its cut, so a new recording only stretches the beats. The last run leads into the first note, so the short can loop."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/ship"]
import plan                                                               # this film's pictures first; the older scores read them from here too
sys.path.append("/home/claude/jet/sub/audio")
from score5 import *

END = plan.END; c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
HIT = lambda id, u: c[id] + u * (e[id] - c[id]); H23, H33, POOL = HIT("23", .32), HIT("33", .33), c["23b"] + .20; ROOF = c["34"] + .26; LAND = ROOF + .56


class Shanty(Sea):
    def box(self, t, s, d, v=0.5, p=0.22, wet=0.28): self.acc(t, s, d, v, p, wet)

    def drum(self, t0, q, n, v=0.5, k=None):
        """Frame drum in six-eight: DUM ta-ka."""
        for i in range(n):
            t = t0 + i * q; self.tk(t, v, 58 if i % 2 == 0 else 70); self.tk(t + 2 * q / 3, 0.42 * v, 96, 0.15); self.tk(t + q / 3, 0.22 * v, 120, 0.2)

    def boots(self, t, v=0.6):
        """A deck full of boots, all at once."""
        for i in range(3): self.tk(t + 0.006 * i, v * 0.6, 84 + 14 * i, -0.4 + 0.4 * i)
        self.br(t, 0.5 * v)

    def jig(self, t0, q, notes, ch=None, v=0.55, whistle=0.42, box=0.46, banjo=0.30, bass=0.80, chord=0.40, drum=0.45, boots=0.0, gl=()):
        for b_, j, s, k in notes:
            t, d = t0 + (b_ + j / 3) * q, k * q / 3
            if whistle: self.flute(t, m2(s, 12), d * 0.90, whistle * (1 if j == 0 else 0.82), 0.12)
            if box: self.box(t, s, d * 0.88, box * (1 if j == 0 else 0.80), -0.18)
            if banjo: self.put(pluck(hz(s), banjo * (1 if j == 0 else 0.75), self.r, 0.34, 0.92, 0.07), t, 0.62, 0.30, 0.18)
            if (b_, j) in gl: self.gl(t, m2(s, 12), 0.34)
        for i, (s, n_) in enumerate(ch or ()):
            t = t0 + i * q; self.bass(t, s, bass)
            for j in (1, 2): self.stab(t + j * q / 3, n_, chord * (0.65, 1.0)[j - 1], 0.18)
            if boots: self.boots(t, boots * (1.0 if i % 2 == 0 else 0.7))
        if drum and ch: self.drum(t0, q, len(ch), drum)


Em, G_, D_, C_, Am, B7, Bm = ("E2", ("G3", "B3", "E4")), ("G2", ("G3", "B3", "D4")), ("D2", ("F#3", "A3", "D4")), ("C2", ("G3", "C4", "E4")), ("A2", ("A3", "C4", "E4")), ("B1", ("F#3", "A3", "D#4")), ("B1", ("F#3", "B3", "D4"))
alt = lambda ch, s: (s, ch[1])
LOW = [(0, 0, "E5", 1), (0, 1, "G5", 1), (0, 2, "A5", 1), (1, 0, "B5", 2), (1, 2, "A5", 1), (2, 0, "G5", 1), (2, 1, "A5", 1), (2, 2, "G5", 1), (3, 0, "E5", 2), (3, 2, "D5", 1),
       (4, 0, "E5", 1), (4, 1, "G5", 1), (4, 2, "A5", 1), (5, 0, "B5", 1), (5, 1, "D6", 1), (5, 2, "B5", 1), (6, 0, "A5", 1), (6, 1, "G5", 1), (6, 2, "F#5", 1), (7, 0, "E5", 2), (7, 2, "B4", 1)]
LOWC = [Em, alt(Em, "B1"), C_, Em, alt(Em, "G2"), G_, B7, Em]
HOME = [(0, 0, "G5", 1), (0, 1, "B5", 1), (0, 2, "D6", 1), (1, 0, "E6", 2), (1, 2, "D6", 1), (2, 0, "B5", 1), (2, 1, "D6", 1), (2, 2, "B5", 1), (3, 0, "A5", 2), (3, 2, "D5", 1),
        (4, 0, "G5", 1), (4, 1, "B5", 1), (4, 2, "D6", 1), (5, 0, "E6", 1), (5, 1, "F#6", 1), (5, 2, "G6", 1), (6, 0, "D6", 1), (6, 1, "B5", 1), (6, 2, "A5", 1), (7, 0, "G5", 3)]       # the same tune when it all works out
HOMEC = [G_, C_, alt(G_, "B1"), D_, G_, C_, D_, G_]
cut_ = lambda notes, a, b: [(i - a, j, s, k) for i, j, s, k in notes if a <= i < b]


def score():
    b = Shanty(); r = b.r
    # ------------------------------------------------------------ A  the strip of paper, CLANG (01-02)
    t0, t1, t2 = 0.0, c["02"], c["03"]; b.jig(t0, (t1 - t0) / 4, cut_(LOW, 0, 4), LOWC[:4], drum=0.5, boots=0.5, gl=((0, 0),)); q = (t2 - t1) / 4
    b.tuba(t1, "E1", 0.34, 1.0); b.tk(t1, 1.0, 46); b.cy(t1, 0.5, 0.9, 0.13); b.jig(t1, q, cut_(LOW, 4, 8), LOWC[4:], drum=0.5, boots=0.5)
    # ------------------------------------------------------------ B  "Do you put your PANTS on backwards too?" (03-03b)
    t0, t1, t2 = c["03"], c["03b"], c["04"]; q = (t1 - t0) / 4
    for k, s in enumerate(("E3", "F3", "F#3", "G3")): b.tuba(t0 + q * k, m2(s, -12), 0.15, 0.8); b.bass(t0 + q * k, m2(s, -12), 0.85, 0.3); b.stab(t0 + q * (k + .5), ("Bb3", "C#4", "E4"), 0.36, 0.14); b.tk(t0 + q * k, 0.5)
    b.horn(t1, ("B3", "D#4", "A4"), 0.16, 0.62); b.tk(t1, 0.7); b.put(pluck(hz("B2"), 0.6, r, 0.5, 0.5), t1 + 0.02, 0.8, 0, 0.2)
    for i, (x, s) in enumerate(((0.26, "B4"), (0.44, "A4"), (0.62, "F#4"))): b.bsn(t1 + x, m2(s, -12), 0.10, 0.5); b.bl(t1 + x, 700 - 80 * i, 0.35)
    t = t1 + 0.95; b.clar(t, "E4", 0.10, 0.55); b.clar(t + 0.13, "B4", 0.18, 0.6, bend=60); b.gl(t + 0.13, "B6", 0.4)
    # ------------------------------------------------------------ C  a hundred men, one toilet, no paper (04-06)
    t0, t1 = c["04"], c["04b"]; q = (t1 - t0) / 3; b.boots(t0, 1.0); b.cy(t0, 0.55, 1.0, 0.13); b.box(t0, ("E3", "B3", "E4", "G4"), t1 - t0 - 0.05, 0.46, 0, 0.35)
    for i, (s, n_) in enumerate((Em, D_, C_)): b.bass(t0 + i * q, s, 0.9); b.tuba(t0 + i * q, m2(s, 0), q * 0.6, 0.55); b.boots(t0 + i * q, 0.8); b.stab(t0 + (i + 2 / 3) * q, n_, 0.45); b.horn(t0 + i * q, n_, q * 0.5, 0.42)
    t0, t1 = c["04b"], c["05"]; h = (t1 - t0) / 6; [(b.put(pluck(hz(s), 0.6, r, 0.12, 0.8), t0 + i * h, 0.7, 0.3 * (-1) ** i, 0.15), b.bsn(t0 + i * h, m2(s, -12), 0.06, 0.45)) for i, s in enumerate(("E4", "D#4", "E4", "D#4", "E4", "F4"))]             # they can't stand still
    t0, t1 = c["05"], c["06"]; b.bass(t0, "B1", 0.7); [b.put(pluck(hz(s), 0.42, r, 0.16, 0.9), t0 + 0.36 + 0.05 * i, 0.6, 0, 0.3) for i, s in enumerate(("B4", "D5", "F#5", "A5"))]; b.horn(t0 + 0.62, ("D#3", "A3"), 0.32, 0.6, "horn", fall=-3.0)
    t0 = c["06"]; b.bl(t0 + 0.02, 520, 0.5); b.box(t0 + 0.02, ("E3", "G3", "B3"), 0.42, 0.34, 0, 0.4); b.bsn(t0 + 0.02, "E2", 0.42, 0.5, bend=-80)
    # ------------------------------------------------------------ D  the race (07)
    t0 = W(3, 0); b.roll(t0, c["07"], 0.06, 0.42); b.sw(t0 - 0.1, c["07"], 0.6); t0, t1 = c["07"], c["08"]; q = (t1 - t0) / 4; b.cy(t0, 0.7, 1.2, 0.16); b.jig(t0, q, cut_(HOME, 0, 4), HOMEC[:4], v=0.6, whistle=0.5, box=0.52, drum=0.6, boots=0.8, gl=((0, 0), (1, 0), (2, 0)))
    # ------------------------------------------------------------ E  the youngest engineer (08), melted into frying pans (09-10)
    t0, t1 = c["08"], c["09"]; q = (t1 - t0) / 4; b.jig(t0, q, [(i, j, s, 1) for i, L in enumerate((("E5", "G5"), ("B4", "E5"), ("C5", "E5"), ("D#5", "F#5"))) for j, s in zip((0, 2), L)], [Em, alt(Em, "B1"), Am, B7], whistle=0, box=0, banjo=0.46, chord=0.26, drum=0.18, bass=0.7)
    [b.clar(t0 + i * q + 2 * q / 3, s, q * 0.5, 0.42) for i, s in enumerate(("B4", "G4", "A4"))]; b.put(pluck(hz("E6"), 0.4, r, 0.3, 0.9), t0 + 1.36, 0.5, 0, 0.3)
    t0, t1 = c["09"], c["10"]; q = (t1 - t0) / 4; b.horn(t0 + 0.30, ("E3", "Bb3", "C#4", "G4"), 0.24, 0.62); b.tk(t0 + 0.30, 0.7, 52)
    for i, s in enumerate(("E2", "D#2", "D2", "C#2")): b.bass(t0 + i * q, s, 0.85); b.tuba(t0 + i * q, s, 0.18, 0.6); (b.stab(t0 + (i + 2 / 3) * q, [m2(x, -i) for x in ("G3", "Bb3", "E4")], 0.36, 0.15) if i else None)
    t0, t1 = c["10"], c["11"]; q = (t1 - t0) / 6; egg = t0 + 0.55
    for i, (s, n_) in enumerate((C_, C_, C_, B7, B7, B7)): (b.bass(t0 + i * q, ("C2", None, None, "B1", None, None)[i], 0.8), b.tk(t0 + i * q, 0.4)) if i % 3 == 0 else b.stab(t0 + i * q, n_, 0.36, 0.2)              # a small waltz at the stove
    [b.box(t0 + x * q, s, d * q * 0.9, 0.44, -0.15) for x, s, d in ((0, "E5", 1), (1, "G5", 1), (2, "C6", 1), (3, "B5", 2), (5, "D#5", 1))]; b.gliss(egg, ("G5", "B5", "D6", "G6", "B6"), 0.035, 0.34); b.gl(egg + 0.80, "B6", 0.4)
    # ------------------------------------------------------------ F  the boss, the best captain, the head start (11-12): a pompous march
    t0, t1 = c["11"], c["11b"]; q = (t1 - t0) / 4
    for i, (s, n_) in enumerate((G_, alt(G_, "D2"), C_, D_)): b.tuba(t0 + i * q, s, q * 0.5, 0.75); b.bass(t0 + i * q, s, 0.85); b.stab(t0 + (i + .5) * q, n_, 0.40, 0.15); b.sn(t0 + (i + .5) * q, 0.26); b.sn(t0 + (i + .75) * q, 0.13); b.tk(t0 + i * q, 0.5)
    for x, s, d in ((0, "D4", .7), (.75, "D4", .2), (1, "G4", .9), (2, "B4", .7), (2.75, "A4", .2), (3, "D5", .95)): b.horn(t0 + x * q, (s, m2(s, -12)), d * q, 0.62)
    t0, t1 = c["11b"], c["12"]; b.horn(t0 + 0.20, ("G3", "B3", "D4", "G4"), 0.12, 0.72); b.sn(t0 + 0.20, 0.5); b.tk(t0 + 0.20, 0.7); b.gl(t0 + 0.42, "D7", 0.46); q = (t1 - t0 - .55) / 3; [b.bass(t0 + .55 + i * q, s, 0.8, 0.3) for i, s in enumerate(("D2", "E2", "F#2"))]; b.roll(t0 + 0.55, t1, 0.05, 0.40)
    t0, t1 = c["12"], c["13"]; q = (t1 - t0) / 4; b.jig(t0, q, [(0, 0, "G5", 1), (0, 1, "A5", 1), (0, 2, "B5", 1), (1, 0, "D6", 2), (1, 2, "D6", 1), (2, 0, "E6", 1), (2, 1, "D6", 1), (2, 2, "B5", 1), (3, 0, "D6", 3)], [G_, C_, alt(C_, "E2"), D_], box=0.5, whistle=0.45, drum=0.5, boots=0.6); b.cy(t0 + .28, 0.6, 0.9, 0.14)
    # ------------------------------------------------------------ G  he still unties his rope (13); the storm (14); the cup, the window (15-16)
    t0 = c["13"]; [(b.put(pluck(hz(s), 0.55, r, 0.16, 0.7), t0 + x, 0.7, -0.1, 0.25), b.bsn(t0 + x, m2(s, -12), 0.10, 0.5)) for x, s in ((0.02, "D4"), (0.22, "B3"), (0.42, "G3"))]; b.sw(t0 + 0.2, c["14"], 0.9); b.tim(t0 + 0.55, "E2", 0.3, 0.4)
    t0, t1 = c["14"], c["15"]; k = 9; h = (t1 - t0) / k; b.tk(t0, 1.0, 44); b.cy(t0, 0.9, 1.6, 0.22); b.tim(t0, "E2", 0.9, 1.4); b.horn(t0, ("E2", "B2", "E3", "G3", "Bb3"), 0.62, 0.85)
    for i in range(k): b.bass(t0 + i * h, ("E2", "E2", "F2")[i % 3], 0.8 if i % 3 == 0 else 0.5, 0.2); b.fid(t0 + i * h, ("E4", "F4", "E4", "G4", "F4", "E4", "Bb4", "A4", "G4")[i], h * 0.9, 0.44, slide=0); (b.tk(t0 + i * h, 0.6, 56) if i % 3 == 0 else None)
    t0, t1 = c["15"], c["16"]; [b.vb(t0 + 0.10 + 0.052 * i, m2("B4", i), 0.30 + 0.01 * i, 0.3, -0.4 + 0.08 * i) for i in range(10)]; b.put(pad([hz(s) for s in ("E2", "Bb2", "E3")], t1 - t0, 0.5, r, 0.1, 0.2, 700), t0, 0.3, 0, 0.6); b.put(pluck(hz("A5"), 0.6, r, 0.3, 0.9), t0 + 0.62, 0.5, 0.3, 0.3); [b.vb(t0 + 0.78 + 0.05 * i, m2("A5", -i), 0.24, 0.3, 0.4 - 0.1 * i) for i in range(8)]
    t0, t1 = c["16"], c["17"]; b.put(pad([hz(s) for s in ("E2", "B2", "F#3")], t1 - t0 + 0.4, 0.55, r, 0.2, 0.4, 900), t0, 0.3, 0, 0.7); [b.bsn(t0 + 0.08 + 0.16 * i, s, 0.10, 0.46, bend=40) for i, s in enumerate(("E3", "F#3", "E3", "F#3"))]; b.horn(t0 + 0.80, ("C4", "F#4"), 0.40, 0.55, "horn")
    # ------------------------------------------------------------ H  the other ship comes the other way (17-17b)
    t0, t1, t2 = c["17"], c["17b"], c["18"]; b.tk(t0, 0.9, 46); b.cy(t0, 0.6, 1.4, 0.15); b.put(pad([hz(s) for s in ("C3", "G3", "D4", "E4", "B4")], t2 - t0, 0.6, r, 0.15, 0.4, 2000), t0, 0.30, 0, 0.8); q = (t2 - t0) / 5
    [b.flute(t0 + x * q, m2(s, 12), d * q * 0.95, 0.52, 0.0) for x, s, d in ((0, "E5", 1 / 3), (1 / 3, "G5", 1 / 3), (2 / 3, "A5", 1 / 3), (1, "B5", 1.4), (2.67, "A5", 1 / 3), (3, "G5", 1), (4, "D5", .9))]; [b.vb(t0 + i * q / 3, ("C4", "E4", "G4", "B4", "D5", "G5")[i % 6], 0.26, 0.7, 0.4 * (-1) ** i) for i in range(15)]; [b.bass(t0 + i * q, s, 0.8) for i, s in enumerate(("C2", "C2", "A1", "A1", "D2"))]
    # ------------------------------------------------------------ I  the boss is thrilled: he sings the tune, slightly wrong (18-19b)
    t0, t1 = c["18"], c["19"]; b.put(pluck(hz("D6"), 0.5, r, 0.3, 0.9), t0 + 0.04, 0.5, 0, 0.3); q = (t1 - t0) / 4; g0 = t0 + q
    for i, (s, n_) in enumerate((G_, C_, G_, D_)):
        b.tuba(t0 + i * q, s, q * 0.5, 0.75 if i else 0.4); b.bass(t0 + i * q, s, 0.85); (b.stab(t0 + (i + 1 / 3) * q, n_, 0.32, 0.15), b.stab(t0 + (i + 2 / 3) * q, n_, 0.42, 0.15), b.tk(t0 + i * q, 0.5)) if i else None
    for i, j, s, k in cut_(HOME, 0, 3): b.horn(g0 + (i + j / 3) * q, (m2(s, -12) + (1 if (i, j) in ((1, 0), (2, 1)) else 0),), k * q / 3 * 0.85, 0.58); b.box(g0 + (i + j / 3) * q, m2(s, -12), k * q / 3 * 0.8, 0.30)
    b.gl(t0 + 0.80, "B6", 0.45); t0, t1, t2 = c["19"], c["19b"], W(10, 0); q = (t1 - t0) / 4
    for k, s in enumerate(("G2", "A2", "B2", "C3")): b.tuba(t0 + q * k, m2(s, -12), 0.18, 0.7); b.bass(t0 + q * k, m2(s, -12), 0.85, 0.3); b.stab(t0 + q * (k + .5), ("B3", "D4", "F4"), 0.34, 0.14); b.sn(t0 + q * (k + .5), 0.2)
    b.horn(t1, ("D3", "F#3", "C4", "D4"), 0.30, 0.80); b.tk(t1, 0.9); b.cy(t1, 0.6, 1.0, 0.16); b.horn(W(9, 5), ("G3", "B3", "D4", "G4"), 0.40, 0.80); b.tk(W(9, 5), 0.9); [(b.bsn(t1 + 0.5 + 0.1 * i, m2("G3", -i // 2), 0.06, 0.5), b.bl(t1 + 0.5 + 0.1 * i, 900 - 40 * i, 0.25)) for i in range(5)]
    # ------------------------------------------------------------ J  not lost (20): on his way HOME (21)
    t0, t1, t2 = t2, c["21"], c["22"]; n_ = 9; h = (t1 - t0) / n_; b.put(pad([hz(s) for s in ("D3", "A3", "C4", "F#4")], t1 - t0, 0.55, r, 0.2, 0.15, 1800), t0, 0.28, 0, 0.7); [b.put(pluck(hz(s), 0.36 + 0.03 * i, r, 0.4, 0.92), t0 + i * h, 0.6, 0.35 * (-1) ** i, 0.35) for i, s in enumerate(("D4", "F#4", "A4", "C5", "D5", "F#5", "A5", "C6", "D6"))]; b.sw(t1 - 0.6, t1, 0.9); b.roll(t1 - 0.45, t1, 0.05, 0.42)
    q = (t2 - t1) / 4; b.cy(t1, 0.9, 1.6, 0.20); b.tk(t1, 1.0, 46); b.jig(t1, q, cut_(HOME, 4, 8), HOMEC[4:], v=0.7, whistle=0.60, box=0.60, banjo=0.42, bass=0.95, chord=0.5, drum=0.7, boots=1.0, gl=((0, 0), (1, 0), (1, 2), (2, 0), (3, 0))); [b.horn(t1 + i * q, n_[1], q * 0.7, 0.50) for i, n_ in enumerate(HOMEC[4:])]; b.fid(t1, "D6", q * 1.9, 0.42); b.fid(t1 + 2 * q, "F#5", q * 0.9, 0.42); b.fid(t1 + 3 * q, "G5", q * 0.9, 0.42)
    # ------------------------------------------------------------ K  a normal nose climbs ... and belly-flops (22-23b); it crawls (24)
    t0, t1 = c["22"], H23; k = 14; h = (t1 - 0.30 - t0) / k
    for i in range(k): s = m2("E3", i); b.bsn(t0 + i * h, m2(s, -12), h * 0.8, 0.50 + .01 * i); b.put(pluck(hz(s), 0.45 + 0.02 * i, r, 0.16, 0.8), t0 + i * h, 0.7, -0.4 + 0.06 * i, 0.2); b.fid(t0 + i * h, m2(s, 12), h * 0.9, 0.30 + 0.012 * i, slide=0); (b.tk(t0 + i * h, 0.35 + .02 * i, 62) if i % 2 == 0 else None)
    b.gliss(t1 - 0.28, ("E6", "D6", "C6", "A5", "G5", "E5", "D5", "C5"), 0.034, 0.44, 0.4, -0.4); b.tk(H23, 1.0, 40); b.tk(H23 + 0.02, 0.9, 58, 0.2); b.horn(H23, ("E2", "E3", "Bb3", "D#4"), 0.30, 0.95); b.tim(H23, "E2", 1.0, 1.0); b.cy(H23, 0.9, 1.3, 0.22)
    b.flute(c["23b"], "B6", 0.17, 0.35); b.tk(POOL, 0.9, 74); b.stab(POOL, ("E4", "F4", "B4"), 0.60, 0.14); b.bl(POOL + 0.28, 480, 0.45)
    t0, t1 = c["24"], c["25"]; q = (t1 - t0) / 3; [(b.tuba(t0 + i * q, s, q * 0.55, 0.70), b.bass(t0 + i * q, s, 0.8), b.bsn(t0 + (i + .5) * q, m2(s, 7), q * 0.3, 0.5, bend=-60)) for i, s in enumerate(("E1", "D#1", "E1"))]; b.box(t0, ("E3", "G3"), q * 2.7, 0.28, 0, 0.3)
    # ------------------------------------------------------------ L  he glides right through (25-25b), scissors through wrapping paper (26-27)
    t0, t1, t2 = c["25"], c["26"], c["28"]; q = (t1 - t0) / 7; CH = [G_, G_, C_, C_, Em, D_, D_]
    b.put(pad([hz(s) for s in ("G3", "D4", "A4", "B4")], 2 * q + .1, 0.55, r, 0.3, 0.3, 2000), t0, 0.30, 0, 0.8); b.put(pad([hz(s) for s in ("C3", "G3", "D4", "E4", "B4")], 3 * q, 0.55, r, 0.2, 0.3, 2000), t0 + 2 * q, 0.30, 0, 0.8); b.put(pad([hz(s) for s in ("D3", "A3", "C4", "F#4")], 2 * q, 0.55, r, 0.2, 0.2, 2000), t0 + 5 * q, 0.30, 0, 0.8)
    for i, (s, n_) in enumerate(CH): b.bass(t0 + i * q, s, 0.8, 0.8); [b.put(pluck(hz(m2(x, 12)), 0.34, r, 0.6, 0.85), t0 + (i + j / 3) * q, 0.55, (-0.35, 0.0, 0.35)[j], 0.4) for j, x in enumerate(n_)]; b.drum(t0 + i * q, q, 1, 0.28)
    [b.flute(t0 + x * q, m2(s, 12), d * q * 0.97, 0.50, 0.05) for x, s, d in ((0, "G5", 1), (1, "B5", 1), (2, "E6", 1.6), (3.67, "D6", 1 / 3), (4, "B5", 1), (5, "A5", 1.3), (6.33, "B5", 1 / 3), (6.67, "D6", 1 / 3))]; [b.box(t0 + x * q, s, d * q * 0.9, 0.34, -0.2) for x, s, d in ((0, "G4", 1), (1, "B4", 1), (2, "E5", 1.6), (4, "B4", 1), (5, "A4", 1.3))]
    q = (t2 - t1) / 4; b.gliss(t1, ("D5", "E5", "G5", "A5", "B5", "D6", "E6", "G6", "A6", "B6", "D7"), 0.066, 0.40); b.cy(t1, 0.35, 1.0, 0.09)
    b.jig(t1, q, [(0, 0, "G5", 1), (0, 1, "B5", 1), (0, 2, "D6", 1), (1, 0, "G6", 2), (1, 2, "F#6", 1), (2, 0, "E6", 1), (2, 1, "D6", 1), (2, 2, "B5", 1), (3, 0, "D6", 3)], [G_, C_, Em, D_], whistle=0.5, box=0.42, banjo=0.34, drum=0.4, chord=0.34); b.roll(t2 - 0.3, t2, 0.04, 0.3)
    # ------------------------------------------------------------ M  a hundred men can finally sit down (28), the door shuts (28b)
    t0, t1 = c["28"], c["28b"]; q = (t1 - t0) / 3; b.cy(t0, 0.7, 1.2, 0.16); b.jig(t0, q, cut_(HOME, 0, 3), HOMEC[:3], v=0.65, whistle=0.55, box=0.56, banjo=0.40, bass=0.9, drum=0.65, boots=0.9, gl=((0, 0), (1, 0)))
    t0, sl = c["28b"], c["28b"] + 0.62; [b.put(pluck(hz(s), 0.5, r, 0.16, 0.85), t0 + i * 0.155, 0.6, -0.2 + 0.1 * i, 0.2) for i, s in enumerate(("D5", "C5", "B4", "A4"))]; b.tuba(sl, "G1", 0.2, 0.85); b.tk(sl, 0.9, 54); b.stab(sl, ("G3", "B3", "D4", "G4"), 0.5, 0.2); [b.flute(sl + 0.16 + x, m2(s, 12), d, 0.42, -0.3) for x, s, d in ((0, "G5", .09), (.11, "B5", .09), (.22, "D6", .20))]
    # ------------------------------------------------------------ N  the boss and his newspaper (29-31): a small, very pleased waltz
    t0, t1 = c["29"], c["30"]; q = (t1 - t0) / 6; ch = (G_, G_, G_, D_, D_, D_)
    for i in range(6): (b.tuba(t0 + i * q, ch[i][0], q * 0.6, 0.62), b.bass(t0 + i * q, ch[i][0], 0.8), b.tk(t0 + i * q, 0.35)) if i % 3 == 0 else b.stab(t0 + i * q, ch[i][1], 0.32, 0.15)
    [(b.bsn(t0 + x * q, m2(s, -12), d * q * 0.8, 0.55), b.put(pluck(hz(s), 0.34, r, 0.2, 0.8), t0 + x * q, 0.6, 0.2, 0.2)) for x, s, d in ((0, "D5", 1), (1, "B4", 1), (2, "D5", 1), (3, "C5", 1), (4, "A4", 1), (5, "F#4", 1))]
    t0, t1 = c["30"], c["31"]; si = t0 + 0.42; [b.vb(t0 + 0.10 + 0.05 * i, m2("D5", -i), 0.30, 0.3, 0.2) for i in range(6)]; b.tuba(si, "G1", 0.26, 0.8); b.tk(si, 0.7, 60); b.box(si, ("G3", "B3", "D4", "G4"), t1 - si - 0.05, 0.42, 0, 0.35); b.gl(si + 0.2, "D7", 0.4); [b.put(pluck(hz(s), 0.36, r, 0.3, 0.85), si + 0.30 + 0.16 * i, 0.55, 0.2, 0.3) for i, s in enumerate(("D5", "E5", "G5"))]
    t0, t1 = c["31"], c["31b"]; b.box(t0, ("G3", "C#4"), 0.42, 0.30, 0, 0.35); b.put(pad([hz(s) for s in ("E2", "Bb2", "C#3", "G3")], t1 - t0 + 0.3, 0.6, r, 0.35, 0.2, 900), t0 + 0.30, 0.34, 0, 0.7); b.horn(t0 + 0.42, ("C#4", "G4"), 0.30, 0.48, "horn"); [b.put(pluck(hz(s), 0.5, r, 0.2, 0.6), t0 + 0.55 + 0.21 * i, 0.7, 0, 0.3) for i, s in enumerate(("E3", "F3", "E3"))]
    # ------------------------------------------------------------ O  oh. (31b)  the biggest wave (32)  BOOM (33)
    t0, t1, t2 = c["31b"], c["32"], H33; b.tim(t0 + 0.32, "E2", 0.5, 0.5); b.bl(t0 + 0.02, 420, 0.5); b.roll(t0 + 0.30, t2 - 0.24, 0.03, 0.55); b.sw(t0 + 0.3, t2 - 0.22, 1.0); b.put(pad([hz(s) for s in ("E2", "Bb2", "E3", "G3")], t2 - 0.24 - t0 - 0.3, 0.7, r, 0.5, 0.02, 1400), t0 + 0.3, 0.42, 0, 0.6)
    k = 12; h = (t2 - 0.24 - t1) / k; [(b.fid(t1 + i * h, m2("E4", i), h, 0.32 + 0.018 * i, slide=0), b.bsn(t1 + i * h, m2("E2", i), h * 0.8, 0.5)) for i in range(k)]; b.flute(t2 - 0.22, "E7", 0.18, 0.26)
    b.tk(t2, 1.0, 38); b.tk(t2 + 0.02, 1.0, 56, 0.2); b.horn(t2, ("E2", "E3", "B3", "E4", "Bb4"), 0.45, 1.0); b.tim(t2, "E2", 1.0, 1.2); b.cy(t2, 1.0, 1.5, 0.27); [b.vb(t2 + 0.10 + 0.045 * i, s, 0.4, 0.3, -0.4 + 0.08 * i) for i, s in enumerate(("E5", "G5", "Bb5", "C#6", "E6", "G6", "Bb6", "C#7", "E7"))]
    # ------------------------------------------------------------ P  through the roof (34), and the tune starts again
    [b.flute(ROOF - 0.24 + 0.024 * i, m2("B6", -i), 0.03, 0.34) for i in range(10)]; b.tk(ROOF, 1.0, 50); b.cy(ROOF, 0.8, 0.9, 0.2); b.horn(ROOF, ("E2", "B2", "F3"), 0.12, 0.85); b.tuba(LAND, "E1", 0.14, 0.8); b.tk(LAND, 0.8, 60); d = END - LAND
    [(b.box(LAND + x * d, s, 0.18 * d, 0.44, -0.18), b.flute(LAND + x * d, m2(s, 12), 0.18 * d, 0.36, 0.12)) for x, s in ((0.40, "B4"), (0.60, "D5"), (0.80, "D#5"))]              # runs into the first note again
    ir = make_ir(0.85, 5, pre=0.010, hf=1.1); out = b.dry + 0.9 * convolve_st(b.wet, ir)[:, :N]; out = hp(out, 38); n0 = ns(END); tail = out[:, n0:n0 + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out                # the last notes ring over into the start


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/ship/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
