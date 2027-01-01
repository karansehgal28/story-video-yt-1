"""A taverna dance for the sinking bridge film: bouzouki, guitar, accordion, clarinet, hand drum, hand claps; tuba for the boss.  (own tune)
Every section lands on its cut, so a new recording only stretches the beats. The last run leads into the first note, so the short can loop."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/bridge"]
import plan                                                               # this film's pictures first; the older scores read them from here too
sys.path.append("/home/claude/jet/car/audio"); sys.path.append("/home/claude/jet/sub/audio")
from score5 import *

END = plan.END; c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
LAND = c["01"] + .74; MODEL = c["08"] + .40; BUB = c["17"] + .40; HATK = c["23"] + .47; BONK = W(15, 4) + .02; HIT = c["29"] + .30; TOOT = W(19, 2) - .05; BURST = c["37"] + .30


class Taverna(Sea):
    def bz(self, t, s, d=0.2, v=0.55, p=-0.18, low=0.0):
        self.man(t, s, d, v, p, 0.30, 14.0)
        if low: self.man(t, m2(s, -12), d, v * low, p + 0.1, 0.25, 14.0)

    def box(self, t, s, d, v=0.5, p=0.22, wet=0.28): self.acc(t, s, d, v, p, wet)
    def clap(self, t, v=0.4): [self.put(snap(v * (1 - .2 * i), self.r), t + .007 * i, .40, -.3 + .3 * i, .35) for i in range(3)]

    def dance(self, t0, q, notes, ch=None, v=0.60, low=0.5, box=0.0, clar=0.0, bass=0.85, st_=0.42, drum=0.45, clap=0.0, gl=(), fid=0.0):
        """notes: [(beat, sixteenth, name, sixteenths long)]; bass on the beat, guitar after it: um-cha."""
        for b_, j, s, k in notes:
            t, d = t0 + (b_ + j / 4) * q, k * q / 4; a = v * (1.0 if j == 0 else 0.84); self.bz(t, s, d * 0.92, a, low=low)
            if box: self.box(t, s, d * 0.86, box * (1 if j == 0 else 0.8))
            if clar: self.clar(t, s, d * 0.86, clar, p=0.28)
            if fid: self.fid(t, s, d * 0.9, fid, slide=-20)
            if (b_, j) in gl: self.gl(t, m2(s, 12), 0.34)
        for i, (s, n_) in enumerate(ch or ()):
            t = t0 + i * q; self.bass(t, s, bass); self.stab(t + q / 2, n_, st_, 0.2); self.stab(t + 0.75 * q, n_, st_ * 0.45, 0.14)
            if drum: self.tk(t, drum, 62); self.tk(t + q / 2, drum * 0.6, 104, 0.2); self.tk(t + 0.75 * q, drum * 0.35, 130, 0.25)
            if clap and i % 2: self.clap(t, clap)


D_, Eb, Gm, Cm, A7, G_, Bm, Bb = ("D2", ("F#3", "A3", "D4")), ("Eb2", ("G3", "Bb3", "Eb4")), ("G2", ("G3", "Bb3", "D4")), ("C2", ("G3", "C4", "Eb4")), ("A1", ("G3", "A3", "C#4")), ("G2", ("G3", "B3", "D4")), ("B1", ("F#3", "B3", "D4")), ("Bb1", ("F3", "Bb3", "D4"))
alt = lambda ch, s: (s, ch[1])
S4 = lambda b_, *n_: [(b_, i, s, 1) for i, s in enumerate(n_)]; S2 = lambda b_, x, y: [(b_, 0, x, 2), (b_, 2, y, 2)]
# the tune in the spicy scale (D Eb F# G A Bb C) ...
LOW = S4(0, "D5", "Eb5", "F#5", "G5") + [(1, 0, "A5", 2), (1, 2, "Bb5", 1), (1, 3, "A5", 1)] + S4(2, "G5", "A5", "G5", "F#5") + [(3, 0, "G5", 2), (3, 2, "D5", 2)] + S4(4, "Eb5", "F#5", "G5", "Eb5") + [(5, 0, "F#5", 2), (5, 2, "Eb5", 1), (5, 3, "D5", 1)] + S4(6, "C5", "D5", "Eb5", "F#5") + [(7, 0, "D5", 3)]
LOWC = [D_, alt(D_, "A1"), Gm, alt(Gm, "D2"), Eb, D_, Cm, D_]
# ... and in bright D major, when it all works out
HOME = S4(0, "D5", "E5", "F#5", "A5") + [(1, 0, "B5", 2), (1, 2, "A5", 1), (1, 3, "F#5", 1)] + S4(2, "G5", "B5", "A5", "G5") + [(3, 0, "A5", 2), (3, 2, "D5", 2)] + S4(4, "G5", "A5", "B5", "G5") + [(5, 0, "D6", 2), (5, 2, "A5", 2)] + S4(6, "C#6", "B5", "A5", "E5") + [(7, 0, "D5", 3)]
HOMEC = [D_, alt(D_, "A1"), G_, D_, G_, alt(D_, "F#2"), A7, D_]
cut_ = lambda notes, a, b: [(i - a, j, s, k) for i, j, s, k in notes if a <= i < b]


def score():
    b = Taverna(); r = b.r
    # ------------------------------------------------------------ A  the bridge goes under (01-02)
    t1, t2 = c["02"], c["03"]; q = t1 / 3; b.dance(0, q, cut_(LOW, 0, 3), LOWC[:3], gl=((0, 0), (1, 0))); b.tim(LAND, "D2", 0.8, 0.9); b.cy(LAND, 0.45, 0.8, 0.12)
    q = (t2 - t1) / 4; b.dance(t1, q, cut_(LOW, 4, 8), LOWC[4:], clar=0.34); [b.tuba(t1 + i * q, s, q * 0.8, 0.55, fall=-2.0) for i, s in enumerate(("Eb2", "D2", "C2", "D1"))]; b.gliss(t2 - 0.30, ("D5", "C5", "Bb4", "A4", "G4"), 0.05, 0.36)
    # ------------------------------------------------------------ B  "With a SNORKEL?" (03-04)
    t0, t1, t2 = c["03"], c["04"], c["05"]; q = (t1 - t0) / 4
    for k, s in enumerate(("E3", "F3", "F#3", "G3")): b.tuba(t0 + q * k, m2(s, -12), 0.15, 0.8); b.bass(t0 + q * k, m2(s, -12), 0.85, 0.3); b.stab(t0 + q * (k + .5), ("Bb3", "C#4", "E4"), 0.36, 0.14); b.tk(t0 + q * k, 0.5)
    b.horn(t1, ("B3", "D#4", "A4"), 0.16, 0.62); b.tk(t1, 0.7); t = W(1, 8); b.bz(t, "F#5", 0.10, 0.5); b.bz(t + 0.12, "G5", 0.10, 0.5); b.bz(t + 0.24, "Eb5", 0.34, 0.55); b.gl(t + 0.58, "D7", 0.42); b.bass(t2 - 0.30, "A2", 0.8, 0.4); b.bass(t2 - 0.15, "C#3", 0.8, 0.4); b.bz(t2 - 0.30, "E5", 0.13, 0.5); b.bz(t2 - 0.15, "G5", 0.13, 0.5)
    # ------------------------------------------------------------ C  the tallest ship in the world (05-06)
    t0, tm, t1 = c["05"], c["05b"], c["06"]; t2 = c["07"]; b.sw(t0 - 0.5, t0 + 0.02, 0.6); b.put(pad([hz(s) for s in ("D3", "A3", "D4", "F#4")], tm - t0 + 0.15, 0.6, r, 0.15, 0.3, 1800), t0, 0.32, 0, 0.8); b.bz(t0 + 0.05, "D5", 0.40, 0.44); b.bz(t0 + 0.47, "F#5", 0.20, 0.46); b.bz(t0 + 0.68, "G5", 0.42, 0.48)
    b.tk(tm, 1.0, 46); b.cy(tm, 0.7, 1.4, 0.17); b.tim(tm, "Bb1", 0.9, 1.4); b.horn(tm, ("Bb2", "F3", "Bb3", "D4"), 0.70, 0.72); b.horn(tm + 0.76, ("C3", "G3", "C4", "E4"), 0.70, 0.74); b.tim(tm + 0.76, "C2", 0.7, 1.2); b.put(pad([hz(s) for s in ("Bb2", "F3", "D4", "A4")], t1 - tm, 0.6, r, 0.1, 0.3, 2200), tm, 0.30, 0, 0.8)
    [b.bz(tm + x, s, d, 0.58, low=0.6) for x, s, d in ((0, "A5", 0.60), (0.64, "G5", 0.10), (0.76, "G5", 0.45), (1.22, "A5", 0.26))]; b.tk(t1, 1.0, 44); b.cy(t1, 0.8, 1.5, 0.18); b.horn(t1, ("D3", "A3", "D4", "F#4"), 0.85, 0.75); q = (t2 - t1) / 4
    b.dance(t1, q, cut_(HOME, 0, 4), HOMEC[:4], v=0.58, box=0.34, drum=0.5); [(b.vb(x, s, 0.5, 0.6), b.tk(x, 0.6, 80)) for x, s in ((W(2, 11), "D5"), (W(2, 11) + 0.24, "A5"))]
    # ------------------------------------------------------------ D  the youngest engineer (07), the model (08), swimming to work (09-10)
    t0, t1 = c["07"], c["08"]; q = (t1 - t0) / 4; b.dance(t0, q, S2(0, "D5", "F#5") + S4(1, "A5", "G5", "F#5", "G5") + S2(2, "A5", "D5") + S4(3, "Eb5", "D5", "C5", "D5"), [D_, alt(D_, "A1"), Gm, A7], v=0.52, low=0.35, drum=0.3, gl=((2, 0),)); b.put(pluck(hz("D6"), 0.4, r, 0.3, 0.9), t0 + 1.36, 0.5, 0, 0.3)
    t0, t1 = c["08"], c["09"]; [b.bsn(t0 + 0.10 * i, s, 0.09, 0.5) for i, s in enumerate(("D3", "Eb3", "F3", "F#3"))]; b.stab(MODEL, ("E4", "Bb4", "C#5"), 0.6, 0.16); b.tk(MODEL, 0.8, 70); b.horn(MODEL, ("E3", "Bb3", "C#4"), 0.16, 0.6); [b.vb(MODEL + 0.16 + 0.07 * i, m2("A4", -i), 0.34, 0.25) for i in range(6)]; b.tuba(t1 - 0.14, "A1", 0.1, 0.5)
    t0, t1 = c["09"], c["11"]; q = (t1 - t0) / 6                                                             # a slow, wet waltz
    for i in range(6): s, n_ = (D_, D_, D_, Gm, Gm, A7)[i]; (b.bass(t0 + i * q, s, 0.8), b.tuba(t0 + i * q, s, q * 0.5, 0.5)) if i % 3 == 0 else (b.stab(t0 + i * q, n_, 0.34, 0.2), b.bl(t0 + i * q + 0.03, 420 - 30 * i, 0.28))
    [(b.clar(t0 + x * q, s, d * q * 0.9, 0.52, bend=-50), b.bsn(t0 + x * q, m2(s, -12), d * q * 0.8, 0.42)) for x, s, d in ((0, "F#4", 1), (1, "G4", 1), (2, "A4", 1), (3, "Bb4", 1.4), (4.5, "A4", .5), (5, "G4", 1))]; t = c["10"] + .42; b.gl(t, "A6", 0.4); b.gl(t + 0.12, "A6", 0.3)
    # ------------------------------------------------------------ E  the boss's bridge lifts up (11), higher than the church (12)
    t0, t1, t2 = c["11"], c["12"], c["13"]; k = 8; h = (t1 - t0) / k
    for i in range(k): s = ("D2", "E2", "F#2", "G2", "A2", "B2", "C#3", "D3")[i]; b.tuba(t0 + i * h, s, h * 0.55, 0.72); b.stab(t0 + (i + .5) * h, [m2(x, i) for x in ("F#3", "A3", "D4")], 0.34, 0.12); b.sn(t0 + (i + .5) * h, 0.14 + 0.02 * i); b.bass(t0 + i * h, s, 0.7)
    for x, s, d in ((0, "D4", 1.3), (1.5, "D4", .4), (2, "F#4", 1.7), (4, "A4", 1.3), (5.5, "A4", .4), (6, "D5", 1.9)): b.horn(t0 + x * h, (s, m2(s, -12)), d * h, 0.62)
    b.roll(t1 - 0.5, t1, 0.05, 0.4); b.tk(t1, 0.9, 52); b.cy(t1, 0.8, 1.3, 0.17); q = (t2 - t1) / 3; b.horn(t1, ("D3", "F#3", "A3", "D4"), q * 1.6, 0.78); b.horn(t1 + 2 * q, ("A2", "E3", "A3", "C#4"), q * 0.4, 0.66); b.tuba(t1, "D2", 0.5, 0.8); b.gl(t1 + 0.30, "D7", 0.5); b.gl(t1 + 0.38, "F#7", 0.4); [b.sn(t1 + q * x, 0.25) for x in (2, 2.33, 2.66)]
    # ------------------------------------------------------------ F  then comes the ship (13), and something weird happens (14)
    t0, t1, t2 = c["13"], c["14"], c["15"]; b.tim(t0, "D2", 0.9, 1.4); b.horn(t0, ("D2", "A2", "D3", "Eb3"), 1.1, 0.72); b.put(pad([hz(s) for s in ("D2", "A2", "Eb3", "G3")], t2 - t0, 0.6, r, 0.2, 0.1, 1100), t0, 0.34, 0, 0.7); k = 10; h = (t1 - t0) / k; [b.fid(t0 + i * h, ("D4", "Eb4")[i % 2], h, 0.24 + .02 * i, slide=0) for i in range(k)]
    k = 12; h = (t2 - 0.06 - t1) / k; [(b.put(pluck(hz(m2("D4", i)), 0.34 + 0.02 * i, r, 0.14, 0.85), t1 + i * h, 0.65, 0.3 * (-1) ** i, 0.2), b.fid(t1 + i * h, m2("D4", i), h, 0.22 + 0.018 * i, slide=0), b.vb(t1 + i * h, m2("D6", i), 0.14, 0.2, 0.5) if i % 2 == 0 else None) for i in range(k)]
    # ------------------------------------------------------------ G  GONE. No road. No railing. NOTHING. (15-17)
    t0 = c["15"]; b.put(pluck(hz("D6"), 0.5, r, 0.5, 0.9), t0 + 0.02, 0.5, 0.2, 0.5); b.put(pad([hz(s) for s in ("D3", "A3", "Eb4")], c["18"] - t0, 0.5, r, 0.3, 0.2, 800), t0, 0.26, 0, 0.7); [b.bsn(t0 + 0.10 + 0.17 * i, ("A3", "G3", "F#3")[i], 0.12, 0.42) for i in range(3)]
    for t, n_, lo in ((W(6, 3), ("D4", "Ab4", "C5"), "D2"), (W(7, 1), ("C#4", "G4", "B4"), "C#2"), (W(8, 1), ("C4", "F#4", "Bb4"), "C2")): b.stab(t, n_, 0.62, 0.18); b.bass(t, lo, 0.95); b.tk(t, 0.8, 58); b.horn(t, n_, 0.12, 0.52)
    t = W(9, 0); b.tuba(t, "B0", 0.5, 0.8, fall=-4.0); b.tk(t, 0.9, 48); b.put(pluck(hz("B5"), 0.6, r, 0.25, 0.95), BUB, 0.55, 0, 0.5)
    # ------------------------------------------------------------ H  the boss is thrilled (18-18b), so UGLY, it's HIDING (19-19b): our tune, slightly wrong
    t0, t1 = c["18"], c["19"]; q = (t1 - t0) / 6
    for i, (s, n_) in enumerate((D_, alt(D_, "A1"), G_, D_, A7, D_)): b.tuba(t0 + i * q, s, q * 0.45, 0.7); b.bass(t0 + i * q, s, 0.8); b.stab(t0 + (i + .5) * q, n_, 0.36, 0.15); b.tk(t0 + i * q, 0.4)
    for i, j, s, k in cut_(HOME, 0, 6): b.horn(t0 + (i + j / 4) * q, (m2(s, -12) + (1 if (i, j) in ((1, 0), (3, 0), (5, 0)) else 0),), k * q / 4 * 0.8, 0.50); b.box(t0 + (i + j / 4) * q, m2(s, -12), k * q / 4 * 0.8, 0.26)
    b.gl(c["18b"] + 0.18, "B6", 0.4); t0, t1 = c["19"], c["19b"]; q = (t1 - t0) / 4
    for k, s in enumerate(("G2", "A2", "B2", "C3")): b.tuba(t0 + q * k, m2(s, -12), 0.18, 0.7); b.bass(t0 + q * k, m2(s, -12), 0.85, 0.3); b.stab(t0 + q * (k + .5), ("B3", "D4", "F4"), 0.34, 0.14); b.sn(t0 + q * (k + .5), 0.2)
    t = W(11, 5); b.horn(t, ("D3", "F#3", "C4", "D4"), 0.34, 0.80); b.tk(t, 0.9); b.cy(t, 0.6, 1.0, 0.16); [(b.bsn(t + 0.44 + 0.09 * i, m2("G3", -i // 2), 0.06, 0.5), b.bl(t + 0.44 + 0.09 * i, 900 - 40 * i, 0.25)) for i in range(6)]
    # ------------------------------------------------------------ J  but it's not hiding (20). It's DUCKING. (21)
    t0, t1, t2 = c["20"], c["21"], c["22"]; n_ = 9; h = (t1 - t0) / n_; b.put(pad([hz(s) for s in ("D3", "A3", "C#4", "F#4")], t1 - t0, 0.55, r, 0.2, 0.15, 1800), t0, 0.28, 0, 0.7); [b.put(pluck(hz(s), 0.36 + 0.03 * i, r, 0.4, 0.92), t0 + i * h, 0.6, 0.35 * (-1) ** i, 0.35) for i, s in enumerate(("D4", "F#4", "A4", "C#5", "D5", "F#5", "A5", "C#6", "D6"))]; b.sw(t1 - 0.7, t1, 0.7)
    b.cy(t1, 0.9, 1.6, 0.20); b.tk(t1, 1.0, 46); q = (t2 - t1) / 3; b.dance(t1, q, S4(0, "D5", "F#5", "A5", "D6") + [(1, 0, "B5", 2), (1, 2, "A5", 2)] + S4(2, "G5", "F#5", "E5", "A5"), [D_, G_, A7], v=0.7, box=0.5, clar=0.3, drum=0.7, bass=0.95, clap=0.4, gl=((0, 0), (0, 3), (1, 0))); [b.horn(t1 + i * q, n_[1], q * 0.6, 0.5) for i, n_ in enumerate((D_, G_, A7))]
    # ------------------------------------------------------------ K  a bridge that lifts is like a doorway (22-22b); too tall (23), BONK (24)
    t0, t1, t2, t3, t4 = c["22"], c["22b"], c["23"], c["24"], c["26"]; q = (t1 - t0) / 2; [(b.bass(t0 + i * q, s, 0.8), b.stab(t0 + (i + .5) * q, n_, 0.4, 0.18)) for i, (s, n_) in enumerate((D_, G_))]; [b.bz(t0 + x, s, 0.13, 0.5) for x, s in ((0.32, "A4"), (0.45, "D5"), (0.58, "F#5"))]
    q = (t2 - t1) / 4; b.dance(t1, q, S2(0, "D5", "F#5") + S2(1, "E5", "G5") + S4(2, "F#5", "G5", "A5", "F#5") + S2(3, "D5", "A4"), [D_, A7, D_, alt(D_, "A1")], v=0.46, low=0.3, drum=0.22, st_=0.3, bass=0.65)               # she fits
    h = (HATK - t2) / 4; [(b.tuba(t2 + i * h, s, h * 0.5, 0.55), b.stab(t2 + (i + .5) * h, ("F#3", "C4"), 0.3, 0.12)) for i, s in enumerate(("D2", "F2", "Ab2", "B2"))]; b.bl(HATK, 760, 0.7); b.stab(HATK, ("Eb4", "A4", "C5"), 0.5, 0.14); [b.flute(HATK + 0.07 + 0.05 * i, m2("A5", -2 * i), 0.05, 0.34) for i in range(6)]
    k = 6; h = (BONK - t3) / k; [(b.tuba(t3 + i * h, m2("D2", i), h * 0.7, 0.55 + .04 * i), b.fid(t3 + i * h, m2("D5", i), h, 0.26 + .03 * i, slide=0), b.tk(t3 + i * h, 0.4 + .06 * i, 60)) for i in range(k)]
    b.tk(BONK, 1.0, 40); b.tk(BONK + .01, 0.9, 74); b.horn(BONK, ("D2", "Ab2", "D3", "G3", "C#4"), 0.26, 0.9); b.cy(BONK, 0.7, 1.0, 0.17); [b.vb(BONK + 0.10 + 0.085 * i, ("A5", "E6", "B5", "F#6", "C#6", "G6")[i], 0.34, 0.35, 0.5 * (-1) ** i) for i in range(6)]
    # ------------------------------------------------------------ L  his drops to the bottom (26), so there's nothing above it but sky (27-27b)
    t0, t1, t2, t3 = c["26"], c["27"], c["27b"], c["28"]; h = (t1 - t0) / 8; b.put(pad([hz(s) for s in ("G2", "D3", "B3", "F#4")], t1 - t0 + .1, 0.55, r, 0.15, 0.2, 1800), t0, 0.3, 0, 0.8)
    for i, s in enumerate(("F#5", "E5", "D5", "B4", "A4", "F#4", "E4", "D4")): b.bz(t0 + i * h, s, h * 0.9, 0.50); b.vb(t0 + i * h, m2(s, 12), 0.2, 0.3, 0.3)
    b.tuba(t1 - 0.24, "D1", 0.3, 0.7); b.tk(t1 - 0.24, 0.8, 46); n_ = ("D4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6", "A6", "B6", "D7"); h = (t2 - t1) / len(n_); b.gliss(t1, n_, h, 0.44); b.put(pad([hz(s) for s in ("D3", "A3", "D4", "F#4", "A4")], t3 - t1, 0.65, r, 0.5, 0.25, 2400), t1, 0.34, 0, 0.9); b.sw(t1, t2, 0.7)
    b.cy(t2, 0.5, 1.3, 0.13); b.gl(t2, "D7", 0.5); b.flute(t2, "A6", 0.30, 0.42); b.flute(t2 + 0.32, "F#6", 0.34, 0.40); [b.bass(t1 + i * (t2 - t1) / 3, s, 0.7) for i, s in enumerate(("D2", "F#2", "A2"))]
    # ------------------------------------------------------------ M  right over his (28-28b)
    t0, t1 = c["28"], c["29"]; q = (t1 - t0) / 8; b.cy(t0, 0.9, 1.5, 0.19); b.tk(t0, 1.0, 46); b.dance(t0, q, HOME, HOMEC, v=0.70, low=0.6, box=0.52, clar=0.30, drum=0.7, bass=0.95, st_=0.48, clap=0.5, gl=((0, 0), (1, 0), (3, 0), (5, 0))); [b.horn(t0 + i * q, n_[1], q * 0.45, 0.42) for i, n_ in enumerate(HOMEC)]
    # ------------------------------------------------------------ N  CRUNCH (29), stuck (30)
    t0, t1, t2 = c["29"], c["30"], c["31"]; k = 5; h = (HIT - t0) / k; [b.fid(t0 + i * h, m2("A4", i), h, 0.4, slide=0) for i in range(k)]; b.tk(HIT, 1.0, 38); b.tk(HIT + 0.02, 1.0, 60, 0.2); b.horn(HIT, ("D2", "D3", "Ab3", "C#4", "G4"), 0.40, 1.0); b.tim(HIT, "D2", 1.0, 1.1); b.cy(HIT, 0.9, 1.2, 0.22)
    q = (t2 - t1) / 4; [b.horn(t1 + i * q, (s,), q * (0.8 if i < 3 else 1.0), 0.66, fall=-1.0 if i < 3 else -3.0) for i, s in enumerate(("F#3", "F3", "E3", "Eb3"))]; [b.tuba(t1 + i * q, s, q * 0.6, 0.6) for i, s in enumerate(("D2", "C#2", "C2", "B1"))]; [b.bl(t1 + (i + .5) * q, 500, 0.3) for i in range(4)]
    # ------------------------------------------------------------ O  his new car (31), he measures (32): a small, very pleased stroll
    t0, t1, t2 = c["31"], c["32"], c["33"]; q = (t1 - t0) / 4; b.dance(t0, q, [], [D_, alt(D_, "A1"), G_, A7], drum=0.3, st_=0.34, bass=0.75); [(b.bsn(t0 + x * q, m2(s, -12), d * q * 0.8, 0.55), b.bz(t0 + x * q, s, 0.14, 0.34)) for x, s, d in ((0, "D5", .5), (.5, "F#5", .5), (1, "A5", .8), (1.75, "B5", .25), (2, "A5", .5), (2.5, "G5", .5), (3, "E5", .9))]; b.gl(t0 + 1.55, "D7", 0.5); b.gl(t0 + 1.62, "A7", 0.35)
    q = (t2 - t1) / 4; [(b.bass(t1 + i * q, s, 0.7), b.stab(t1 + (i + .5) * q, n_, 0.30, 0.14)) for i, (s, n_) in enumerate((D_, G_, A7, D_))]; [b.put(pluck(hz(s), 0.42, r, 0.14, 0.85), t1 + 0.15 + 0.095 * i, 0.6, 0.1, 0.2) for i, s in enumerate(("D5", "C#5", "B4", "A4", "G4", "F#4", "E4", "D4"))]; b.bsn(t1 + 1.10, "D3", 0.25, 0.5)
    # ------------------------------------------------------------ P  TOOOT (33), the gate (34), oh. (35)
    t0, t1, t2, t3 = c["33"], c["34"], c["35"], c["36"]; b.box(t0, ("D4", "F#4"), TOOT - t0 - 0.03, 0.28); b.put(pad([hz(s) for s in ("D2", "Ab2", "B2", "F3")], t3 - TOOT, 0.65, r, 0.2, 0.05, 1000), TOOT, 0.36, 0, 0.7); b.horn(TOOT + 0.20, ("B3", "F4"), 0.34, 0.5); k = int((t3 - TOOT - .2) / 0.13); h = (t3 - TOOT - .2) / k
    [(b.put(pluck(hz(m2("D4", i // 2)), 0.30 + 0.016 * i, r, 0.12, 0.8), TOOT + .2 + i * h, 0.62, 0.3 * (-1) ** i, 0.2), b.tk(TOOT + .2 + i * h, 0.18 + 0.02 * i, 74) if i % 2 == 0 else None, b.fid(TOOT + .2 + i * h, m2("D4", i // 2), h, 0.14 + 0.014 * i, slide=0)) for i in range(k)]; b.stab(t1 + 0.42, ("D4", "Ab4", "B4"), 0.5, 0.14); b.stab(t2 + 0.10, ("F4", "B4", "D5"), 0.6, 0.16); b.tk(t2 + 0.10, 0.8, 56)
    # ------------------------------------------------------------ Q  he pulls (36), through the roof (37), and the tune starts again
    t0, t1 = c["36"], c["37"]; [b.bl(t0 + 0.14 + 0.055 * i, 420 + 50 * i, 0.5) for i in range(8)]; b.sw(t0, t1, 0.9); b.tk(t1, 1.0, 42); b.tuba(t1, "D1", 0.3, 0.9, fall=-4.0); b.cy(t1, 0.7, 1.0, 0.16); b.tk(BURST, 1.0, 54); b.horn(BURST, ("D2", "A2", "Eb3", "G3"), 0.14, 0.9); b.cy(BURST, 0.8, 0.9, 0.2)
    k = 9; h = 0.045; [b.flute(BURST + 0.02 + i * h, ("A5", "Bb5", "C6", "D6", "Eb6", "F#6", "G6", "A6", "Bb6")[i], h, 0.32) for i in range(k)]; d = END - BURST - 0.46
    [(b.bz(BURST + 0.46 + x * d, s, 0.12 * d, 0.55, low=0.4), b.stab(BURST + 0.46 + x * d, n_, 0.25, 0.1)) for x, s, n_ in ((0.28, "A4", ("G3", "C#4")), (0.46, "Bb4", ("G3", "C#4")), (0.64, "C5", ("G3", "C#4")), (0.82, "C#5", ("G3", "C#4")))]                # runs into the first note again
    ir = make_ir(0.85, 5, pre=0.010, hf=1.1); out = b.dry + 0.9 * convolve_st(b.wet, ir)[:, :N]; out = hp(out, 38); n0 = ns(END); tail = out[:, n0:n0 + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out                # the last notes ring over into the start


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/bridge/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
