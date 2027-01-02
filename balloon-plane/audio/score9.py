"""A snow polka for the balloon plane film: accordion, tuba, clarinet, mandolin, glockenspiel, sleigh bells, cowbell, a yodel on the clarinet.  (own tune)
Every section lands on its cut, so a new recording only stretches the beats. The last run leads into the first note, so the short can loop."""
import importlib.util, math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/wing"]
import plan                                                               # this film's pictures first; the older scores read them from here too
sys.path.append("/home/claude/jet/car/audio"); sys.path.append("/home/claude/jet/sub/audio")
from score5 import *

END = plan.END; c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]
SNAP = W(12, 3) + .03; CAN = W(12, 6); CRACK = c["30"]; FRI = W(11, 16); WAKE = c["36"] + .72; HITF = c["40"] + .24; CLINK = W(18, 4) - .02; BLOOM = W(3, 19)


class Snow(Sea):
    def box(self, t, s, d, v=0.5, p=0.22, wet=0.28): self.acc(t, s, d, v, p, wet)
    def clap(self, t, v=0.4): [self.put(snap(v * (1 - .2 * i), self.r), t + .007 * i, .40, -.3 + .3 * i, .35) for i in range(3)]
    def cow(self, t, v=0.4, f=620, p=0.4): x = resbank(np.r_[1.0, np.zeros(ns(.30))], [(f, .05, 1.0), (f * 1.52, .035, .7), (f * 2.63, .018, .35)]) if False else reson(np.r_[np.ones(40), np.zeros(ns(.28))], f, 26) + .7 * reson(np.r_[np.ones(30), np.zeros(ns(.28)) , np.zeros(10)], f * 1.52, 24); self.put(x / (np.abs(x).max() + 1e-9) * v, t, .30, p, .35)

    def polka9(self, t0, q, notes, ch, v=0.60, mand=0.4, clar=0.0, tuba=0.5, st_=0.42, bells=0.34, drum=0.3, clap=0.0, gl=(), fid=0.0):
        """notes: [(beat, sixteenth, name, sixteenths long)]; tuba on the beat, accordion and mandolin after it: oom-pah."""
        for b_, j, s, k in notes:
            t, d = t0 + (b_ + j / 4) * q, k * q / 4; a = v * (1.0 if j == 0 else 0.84); self.box(t, s, d * 0.86, a)
            if mand: self.man(t, s, d * 0.9, mand * (1 if j == 0 else .8), -.2, .3, 14.0)
            if clar: self.clar(t, s, d * 0.86, clar, p=0.28)
            if fid: self.fid(t, s, d * 0.9, fid, slide=-20)
            if (b_, j) in gl: self.gl(t, m2(s, 12), 0.40)
        for i, (s, n_) in enumerate(ch or ()):
            t = t0 + i * q; self.bass(t, s, 0.7)
            if tuba: self.tuba(t, s, q * 0.42, tuba)
            self.stab(t + q / 2, n_, st_, 0.18)
            if bells: [self.tam(t + x * q, bells * y) for x, y in ((0, 1), (.25, .45), (.5, .8), (.75, .45))]
            if drum: self.tk(t, drum, 62); self.sn(t + q / 2, drum * 0.55)
            if clap and i % 2: self.clap(t, clap)


F_, Fc, Bb, C7, Dm, Gm, Db, A7 = ("F2", ("A3", "C4", "F4")), ("C2", ("A3", "C4", "F4")), ("Bb1", ("Bb3", "D4", "F4")), ("C2", ("G3", "Bb3", "E4")), ("D2", ("A3", "D4", "F4")), ("G2", ("G3", "Bb3", "D4")), ("Db2", ("Ab3", "Db4", "F4")), ("A1", ("G3", "C#4", "E4"))
S4 = lambda b_, *n_: [(b_, i, s, 1) for i, s in enumerate(n_)]; S2 = lambda b_, x, y: [(b_, 0, x, 2), (b_, 2, y, 2)]
# the tune: it climbs, and every second bar it yodels
TUNE = S4(0, "C5", "F5", "A5", "F5") + [(1, 0, "C6", 2), (1, 2, "A5", 1), (1, 3, "C6", 1)] + S4(2, "Bb5", "G5", "Bb5", "D6") + [(3, 0, "C6", 2), (3, 2, "A5", 2)] + S4(4, "G5", "Bb5", "E5", "G5") + [(5, 0, "C6", 1), (5, 1, "E5", 1), (5, 2, "C6", 1), (5, 3, "E5", 1)] + S4(6, "D6", "C6", "Bb5", "G5") + [(7, 0, "F5", 3)]
TC = [F_, Fc, Bb, F_, C7, ("G1", C7[1]), C7, F_]
cut_ = lambda notes, a, b: [(i - a, j, s, k) for i, j, s, k in notes if a <= i < b]
P9 = lambda b, notes, t, v=.45, d=.3, g=.6, w=.25, st=.095: [b.put(pluck(hz(s), v, b.r, d, .9), t + st * i, g, .3 * (-1) ** i, w) for i, s in enumerate(notes)]


def score():
    b = Snow(); r = b.r
    # ------------------------------------------------------------ A  balloons on a brand-new plane (01-02)
    t1, t2 = c["02"], c["03"]; q = t1 / 3; b.polka9(0, q, cut_(TUNE, 0, 3), TC[:3], gl=((0, 0), (1, 0)), clar=.25); q = (t2 - t1) / 3; b.polka9(t1, q, cut_(TUNE, 4, 6) + [(2, 0, "D6", 1), (2, 1, "C6", 1), (2, 2, "Bb5", 2)], TC[4:7], clar=.25, gl=((1, 0),))
    # ------------------------------------------------------------ B  "Whose BIRTHDAY is it?" (03)
    t0, t1 = c["03"], c["04"]; q = (t1 - t0) / 4
    for k, s in enumerate(("E2", "F2", "F#2", "G2")): b.tuba(t0 + q * k, s, 0.16, 0.8); b.bass(t0 + q * k, s, 0.85, 0.3); b.stab(t0 + q * (k + .5), ("Bb3", "C#4", "E4"), 0.36, 0.14); b.tk(t0 + q * k, 0.5)
    [b.gl(t1 - .42 + .09 * i, s, .40) for i, s in enumerate(("C7", "E7", "C7"))]; b.cow(t1 - .14, .6)
    # ------------------------------------------------------------ C  a mountain town is snowed in (04-05), no coffee (06-07)
    t0, tm, t1, t2, t3 = c["04"], c["05"], c["06"], c["07"], c["08"]; b.put(pad([hz(s) for s in ("F3", "C4", "F4", "A4")], t1 - t0 + .1, 0.6, r, 0.15, 0.3, 2000), t0, 0.34, 0, 0.8); [b.mb(t0 + .05 + .172 * i, s, .42) for i, s in enumerate(("F5", "C6", "A5", "C6", "F5", "C6", "A5", "C6", "E5", "Bb5", "G5", "Bb5", "E5", "C6"))]; [b.tam(t0 + .345 * i, .30) for i in range(7)]; b.clar(t0 + .10, "C5", .30, .42); b.clar(t0 + .44, "A5", .70, .46); b.clar(tm + .02, "G5", .32, .44); b.clar(tm + .38, "E5", .60, .44, bend=-60); b.bass(t0, "F2", .6); b.bass(tm, "C2", .6)
    q = (t2 - t1) / 3; [(b.put(pluck(hz(s), .46, r, .18, .9), t1 + i * q, .6, 0, .3), b.bl(t1 + i * q, 700 - 120 * i, .4)) for i, s in enumerate(("E5", "C5", "G4"))]; b.tuba(t2, "C2", .3, .7, fall=-3); [b.clar(t2 + .10 * i, s, .10, .44) for i, s in enumerate(("G4", "F#4", "F4", "E4"))]; b.clar(t2 + .42, "Eb4", .34, .48, bend=-180); b.tk(t2 + .50, .8, 52)
    # ------------------------------------------------------------ D  the youngest engineer (08), the cloud (09), nobody wakes up (10) till SPRING (11)
    t0, t1, t2, t3, t4 = c["08"], c["09"], c["10"], c["11"], c["12"]; q = (t1 - t0) / 4; b.polka9(t0, q, S2(0, "F5", "A5") + S4(1, "C6", "A5", "G5", "A5") + S2(2, "Bb5", "G5") + S4(3, "E5", "G5", "F5", "E5"), [F_, Fc, Bb, C7], v=.48, mand=.45, tuba=.35, bells=.26, drum=.22)
    b.tim(t1, "D2", .9, 1.3); b.put(pad([hz(s) for s in ("D2", "A2", "D3", "F3")], t2 - t1, .6, r, .1, .1, 1000), t1, .42, 0, .7); k = 8; h = (t2 - t1) / k; [b.fid(t1 + i * h, ("D4", "Eb4")[i % 2], h, .24 + .02 * i, slide=0) for i in range(k)]; b.tk(t1 + .48, 1.0, 42); b.cy(t1 + .48, .7, .9, .16)
    [b.mb(t2 + .02 + .21 * i, s, .46) for i, s in enumerate(("A5", "F5", "C5", "G5", "E5", "C5"))]; b.put(pad([hz(s) for s in ("F3", "A3", "C4")], t3 - t2, .5, r, .15, .15, 1200), t2, .30, 0, .7); [b.bsn(t2 + .59 * i, s, .40, .42, bend=-60) for i, s in enumerate(("F2", "C2"))]
    [b.flute(t3 + .05 + .055 * i, s, .055, .34) for i, s in enumerate(("C6", "D6", "E6", "F6", "G6"))]; b.cy(BLOOM, .5, 1.0, .12); [b.gl(BLOOM + .07 * i, s, .5) for i, s in enumerate(("F6", "A6", "C7", "F7"))]; b.stab(BLOOM, ("A4", "C5", "F5"), .5, .3)
    # ------------------------------------------------------------ E  the boss and his nice smooth wings (12-13), off they go (13b)
    t0, t1, t2, t3 = c["12"], c["13"], c["13b"], c["14"]; h = (t2 - t0) / 8
    for i in range(8): s, n_ = (F_, Fc, Bb, F_, Dm, Gm, C7, C7)[i]; b.tuba(t0 + i * h, s, h * .5, .72); b.stab(t0 + (i + .5) * h, n_, .34, .12); b.sn(t0 + (i + .5) * h, .2); b.bass(t0 + i * h, s, .7); b.sn(t0 + (i + .75) * h, .10)
    for x, s, d in ((0, "C4", .7), (.75, "C4", .25), (1, "F4", .9), (2, "D4", .7), (2.75, "D4", .25), (3, "A4", .9), (4, "A4", .7), (4.75, "G4", .25), (5, "Bb4", .9), (6, "G4", .5), (6.5, "E4", .5), (7, "C5", .9)): b.horn(t0 + x * h, (s, m2(s, -12)), d * h, .62)
    b.gl(t1 + .62, "C7", .45); b.gl(t1 + .70, "F7", .4); b.roll(t2, t3 - .05, .06, .42); b.sw(t2, t3, .7); b.gliss(t2 + .05, ("C5", "E5", "G5", "Bb5", "C6", "E6", "G6", "Bb6"), (t3 - t2 - .1) / 8, .40)
    # ------------------------------------------------------------ F  then comes the snow cloud (14), something weird (15), CHUNKS (16-17)
    t0, t1, t2, t3, t4 = c["14"], c["15"], c["16"], c["17"], c["18"]; b.tim(t0, "D2", 1.0, 1.5); b.cy(t0, .6, 1.4, .16); b.horn(t0, ("D2", "A2", "D3", "F3"), 1.0, .74); b.horn(t0 + .78, ("Db2", "Ab2", "Db3", "F3"), .60, .74); b.tim(t0 + .78, "Db2", .8, 1.2); b.put(pad([hz(s) for s in ("D2", "A2", "D3", "Ab3")], t2 - t0, .6, r, .2, .1, 1100), t0, .34, 0, .7)
    k = 12; h = (t2 - .05 - t1) / k; [(b.put(pluck(hz(m2("D4", i)), .34 + .02 * i, r, .14, .85), t1 + i * h, .65, .3 * (-1) ** i, .2), b.fid(t1 + i * h, m2("D4", i), h, .22 + .018 * i, slide=0), b.vb(t1 + i * h, m2("D6", i), .14, .2, .5) if i % 2 == 0 else None) for i in range(k)]
    for t, n_, lo in ((t2 + .02, ("D4", "Ab4", "C5"), "D2"), (W(6, 2), ("C#4", "G4", "B4"), "C#2"), (W(6, 2) + .28, ("C4", "F#4", "Bb4"), "C2")): b.stab(t, n_, .62, .18); b.bass(t, lo, .95); b.tk(t, .8, 58); b.horn(t, n_, .12, .52)
    n_ = ("D6", "C6", "A5", "Ab5", "F5", "D5", "C5", "A4", "Ab4", "F4", "D4"); h = (t4 - t3) / len(n_); [(b.put(pluck(hz(s), .46, r, .16, .9), t3 + i * h, .62, .35 * (-1) ** i, .2), b.bl(t3 + (i + .5) * h, 900 - 50 * i, .28)) for i, s in enumerate(n_)]; [b.tuba(t3 + i * (t4 - t3) / 4, s, .2, .55) for i, s in enumerate(("D2", "C2", "B1", "Bb1"))]
    # ------------------------------------------------------------ G  his boss is thrilled (18), falling APART (19-20): our tune, slightly wrong
    t0, t1, t2, t3 = c["18"], c["19"], c["20"], c["21"]; q = (t1 - t0) / 4
    for i, (s, n_) in enumerate((F_, Fc, Bb, C7)): b.tuba(t0 + i * q, s, q * .45, .7); b.bass(t0 + i * q, s, .8); b.stab(t0 + (i + .5) * q, n_, .36, .15); b.tk(t0 + i * q, .4); b.tam(t0 + (i + .5) * q, .3)
    for i, j, s, k in cut_(TUNE, 0, 4): b.horn(t0 + (i + j / 4) * q, (m2(s, -12) + (1 if (i, j) in ((1, 0), (3, 0)) else 0),), k * q / 4 * .8, .50); b.box(t0 + (i + j / 4) * q, m2(s, -12), k * q / 4 * .8, .26)
    b.gl(t0 + .72, "C7", .45); q = (t2 - t1) / 4
    for k, s in enumerate(("G1", "A1", "B1", "C2")): b.tuba(t1 + q * k, s, .18, .7); b.bass(t1 + q * k, s, .85, .3); b.stab(t1 + q * (k + .5), ("B3", "D4", "F4"), .34, .14); b.sn(t1 + q * (k + .5), .2)
    b.horn(t2, ("F3", "A3", "Eb4", "F4"), .34, .80); b.tk(t2, .9); b.cy(t2, .6, 1.0, .16); [(b.bsn(t2 + .40 + .08 * i, m2("Bb3", -i // 2), .06, .5), b.bl(t2 + .40 + .08 * i, 900 - 40 * i, .25)) for i in range(5)]
    # ------------------------------------------------------------ H  but that's not his plane (21). It's ICE. (22)
    t0, t1, t2 = c["21"], c["22"], c["23"]; n_ = ("F4", "A4", "C5", "E5", "F5", "A5", "C6", "E6", "F6", "A6"); T_ = W(10, 1); h = (T_ - t0) / len(n_); b.put(pad([hz(s) for s in ("F3", "C4", "E4", "A4")], T_ - t0, .55, r, .2, .15, 1800), t0, .30, 0, .7); [b.put(pluck(hz(s), .36 + .03 * i, r, .4, .92), t0 + i * h, .6, .35 * (-1) ** i, .35) for i, s in enumerate(n_)]; b.sw(T_ - .7, T_, .7)
    b.cy(T_, .9, 1.5, .20); b.tk(T_, 1.0, 46); b.horn(T_, ("F3", "C4", "A4", "E5"), .60, .66); [b.gl(T_ + .06 * i, s, .55) for i, s in enumerate(("F7", "E7", "C7", "A6", "E6", "C7", "E7"))]; b.put(pad([hz(s) for s in ("F2", "C3", "E4", "A4", "C5")], t2 - T_, .65, r, .05, .2, 2600), T_, .36, 0, .9)
    # ------------------------------------------------------------ I  ice grows (23-24), heavier (25), like a FRIDGE (26)
    t0, t1, t2, t3, t4 = c["23"], c["24"], c["25"], c["26"], c["27"]; [b.mb(t0 + .133 * i, s, .36 + .01 * i) for i, s in enumerate(("F5", "Ab5", "C6", "F5", "Ab5", "Db6", "F5", "Ab5", "D6", "F5", "Ab5", "Eb6"))]; b.put(pad([hz(s) for s in ("F3", "Ab3", "C4")], t1 - t0, .55, r, .2, .1, 1400), t0, .30, 0, .8); b.bass(t0, "F2", .6); b.bass(t0 + .8, "Db2", .6)
    q = (t2 - t1) / 6; [b.flute(t1 + x * q, s, d * q * .9, .46) for x, s, d in ((0, "C6", 1), (1, "F6", 1.5), (2.5, "E6", .5), (3, "C6", 1), (4, "D6", .5), (4.5, "E6", .5), (5, "F6", .9))]; [(b.bass(t1 + i * q, s, .7), b.stab(t1 + (i + .5) * q, n_, .26, .14)) for i, (s, n_) in enumerate((F_, Fc, Db, Db, C7, F_))]
    k = 5; h = (t3 - t2) / k; [(b.tuba(t2 + i * h, m2("F2", -i), h * .8, .62 + .05 * i), b.bass(t2 + i * h, m2("F2", -i), .9), b.fid(t2 + i * h, m2("F4", -i), h, .30, slide=-60), b.tk(t2 + i * h, .5 + .08 * i, 54)) for i in range(k)]; b.tuba(t3, "C1", .28, .8); b.horn(FRI, ("C2", "Gb2", "C3", "E3"), .40, .9, fall=-6.0); b.tk(FRI, 1.0, 40); [b.flute(FRI + .06 + .05 * i, m2("C7", -2 * i), .05, .36) for i in range(11)]
    # ------------------------------------------------------------ J  ice can't STRETCH (27), balloons CAN (28)
    t0, t1, t2 = c["27"], c["28"], c["29"]; k = 9; h = (SNAP - t0) / k; [(b.fid(t0 + i * h, m2("F4", i), h, .26 + .03 * i, slide=0), b.put(pluck(hz(m2("F3", i)), .4, r, .14, .8), t0 + i * h, .6, .2 * (-1) ** i, .2)) for i in range(k)]; b.stab(SNAP, ("B4", "F5", "Bb5"), .6, .10); b.tk(SNAP, .9, 90); [b.bsn(SNAP + .24 + .15 * i, s, .12, .5) for i, s in enumerate(("F3", "E3", "Eb3"))]
    q = (CAN - t1) / 3; [(b.clar(t1 + i * q, s, q * .8, .5, bend=40), b.bass(t1 + i * q, lo, .8), b.stab(t1 + (i + .5) * q, ("Bb3", "E4", "G4"), .36, .12)) for i, (s, lo) in enumerate((("C5", "C2"), ("E5", "E2"), ("G5", "G2")))]; b.stab(CAN, ("A4", "C5", "F5"), .6, .25); b.gl(CAN, "F7", .6); b.gl(CAN + .08, "C7", .5); b.tk(CAN, .7, 70); b.bass(CAN, "F2", .9); b.tuba(CAN + .30, "C2", .2, .6)
    # ------------------------------------------------------------ K  so his puff up (29), and CRACK (30), it all falls off (31)
    t0, t1, t2, t3 = c["29"], c["30"], c["31"], c["32"]; k = 11; h = (t1 - .06 - t0) / k; [(b.tuba(t0 + i * h, m2("C2", i), h * .7, .5 + .035 * i), b.fid(t0 + i * h, m2("C5", i), h, .24 + .025 * i, slide=0), b.sn(t0 + i * h, .10 + .035 * i), b.box(t0 + i * h, m2("C4", i), h * .9, .25 + .03 * i)) for i in range(k)]; b.sw(t1 - .8, t1, .9)
    b.tk(t1, 1.0, 38); b.tk(t1 + .01, 1.0, 62); b.horn(t1, ("F2", "C3", "F3", "A3", "F4"), .62, 1.0); b.cy(t1, 1.0, 1.8, .24); b.tim(t1, "F2", 1.0, 1.4); [b.gl(t1 + .05 + .05 * i, s, .45) for i, s in enumerate(("F7", "C7", "A6", "F6", "C7", "A6", "F6", "C6"))]; b.gliss(t1 + .30, ("C5", "D5", "E5", "F5", "G5", "A5", "Bb5", "B5"), .05, .46)
    q = (t3 - t2) / 3; b.cy(t2, .8, 1.4, .18); b.polka9(t2, q, S4(0, "C6", "F6", "C6", "A5") + [(1, 0, "D6", 2), (1, 2, "Bb5", 2)] + S4(2, "C6", "A5", "G5", "A5"), [F_, Bb, F_], v=.72, mand=.6, clar=.4, tuba=.65, drum=.6, bells=.5, clap=.5, gl=((0, 0), (0, 1), (1, 0))); [b.horn(t2 + i * q, n_[1], q * .5, .5) for i, n_ in enumerate((F_, Bb, F_))]
    # ------------------------------------------------------------ L  his own wings (32-33). FATTER. (34)
    t0, t1, t2, t3 = c["32"], c["33"], c["34"], c["35"]; b.horn(t0, ("F3", "A3", "C4"), .22, .5); [b.horn(t0 + .50 + .18 * i, (s,), .16, .56, fall=-1.0) for i, s in enumerate(("Ab3", "G3", "F#3"))]; b.put(pad([hz(s) for s in ("F2", "B2", "F3", "Ab3")], t3 - t1, .6, r, .2, .05, 1000), t1, .36, 0, .7); [b.mb(t1 + .19 * i, s, .44) for i, s in enumerate(("F5", "B5", "F5", "B5", "F5", "B5"))]; b.bsn(t1 + .45, "B1", .5, .5)
    k = 7; h = (t3 - .05 - t2) / k; [(b.tuba(t2 + i * h, m2("F2", -i), h * .85, .62 + .05 * i), b.bass(t2 + i * h, m2("F2", -i), .9), b.stab(t2 + (i + .5) * h, [m2(x, -i) for x in ("F4", "B4", "D5")], .40, .1), b.tk(t2 + i * h, .5 + .07 * i, 56), b.fid(t2 + i * h, m2("B4", -i), h, .34, slide=-50)) for i in range(k)]
    # ------------------------------------------------------------ M  the coffee lands (35), the whole town wakes up (36-37), he comes down (38)
    t0, t1, t2, t3, t4 = c["35"], c["36"], c["37"], c["38"], c["39"]; n_ = ("C7", "A6", "G6", "F6", "E6", "D6", "C6", "Bb5", "A5", "G5", "F5"); h = (W(16, 3) - t0) / len(n_); b.put(pad([hz(s) for s in ("Bb2", "F3", "D4", "A4")], t1 - t0, .6, r, .1, .2, 2200), t0, .34, 0, .8); [(b.gl(t0 + i * h, s, .38), b.put(pluck(hz(m2(s, -12)), .36, r, .3, .9), t0 + i * h, .5, 0, .3)) for i, s in enumerate(n_)]; b.tk(W(16, 3), .9, 50); b.tuba(W(16, 3), "F1", .3, .7)
    k = 8; h = (WAKE - t1) / k; [(b.put(pluck(hz(m2("C4", i)), .36 + .03 * i, r, .12, .85), t1 + i * h, .62, .3 * (-1) ** i, .2), b.sn(t1 + i * h, .08 + .04 * i)) for i in range(k)]; b.cy(WAKE, .9, 1.5, .2); b.tk(WAKE, 1.0, 46); m = t2 + .55; q = (m - WAKE) / 4; b.polka9(WAKE, q, cut_(TUNE, 0, 4), TC[:4], v=.66, mand=.5, clar=.35, tuba=.6, drum=.5, bells=.48, gl=((0, 0), (1, 0), (3, 0)))
    b.sw(m - .1, t3, .5); [b.fid(m + .09 * i, m2("A5", i), .09, .3 + .03 * i, slide=0) for i in range(int((t3 - m) / .09))]; n_ = 15; h = (t4 - .10 - t3) / n_; [(b.flute(t3 + i * h, m2("E7", -2 * i), h * 1.05, .42), b.fid(t3 + i * h, m2("E6", -2 * i), h, .26, slide=-60) if i > 2 else None, b.tk(t3 + i * h, .25 + .04 * i, 70) if i % 2 == 0 else None) for i in range(n_)]; b.put(pad([hz(s) for s in ("C2", "G2", "E3", "Bb3")], t4 - t3, .6, r, .2, .05, 1300), t3, .34, 0, .7)
    # ------------------------------------------------------------ N  they get theirs HOT (39)
    t0, t1 = c["39"], c["40"]; q = (t1 - t0) / 4; b.cy(t0, .8, 1.5, .19); b.tk(t0, 1.0, 46); b.polka9(t0, q, cut_(TUNE, 4, 8), TC[4:], v=.70, mand=.6, clar=.4, tuba=.65, drum=.6, bells=.5, clap=.5, gl=((0, 0), (1, 0), (2, 0), (3, 0))); [b.horn(t0 + i * q, n_[1], q * .45, .42) for i, n_ in enumerate(TC[4:])]; t = W(17, 4); b.gl(t, "C7", .5); b.cow(t, .7)
    # ------------------------------------------------------------ O  through the roof (40), ICED (41), and the tune starts again (42)
    t0, t1, t2 = c["40"], c["41"], c["42"]; [b.flute(t0 + .04 * i, m2("C7", -3 * i), .04, .4) for i in range(6)]; b.tk(HITF, 1.0, 36); b.tk(HITF + .01, 1.0, 60); b.horn(HITF, ("F2", "Gb2", "C3", "E3", "B3"), .30, .95); b.cy(HITF, .9, 1.1, .22); b.tim(HITF, "F2", 1.0, 1.0); [b.bl(HITF + .30 + .10 * i, 900 - 70 * i, .3) for i in range(4)]
    [b.put(pluck(hz(s), .44, r, .14, .88), t1 + .02 + .125 * i, .6, .2 * (-1) ** i, .25) for i, s in enumerate(("F4", "A4", "C5", "E5"))]; b.bass(t1, "F2", .7); b.gl(CLINK, "F7", .7); b.gl(CLINK + .07, "C7", .55); b.stab(CLINK, ("A4", "Eb5", "G5"), .5, .2); b.cow(CLINK + .30, .5, 540); b.cow(CLINK + .42, .5, 500)
    d = END - t2; b.tuba(t2 + .04, "C2", .24, .7); b.stab(t2 + .04 + .14 * d, ("Bb3", "E4", "G4"), .36, .12); b.tuba(t2 + .04 + .28 * d, "G1", .2, .6); b.stab(t2 + .04 + .42 * d, ("Bb3", "E4", "G4"), .36, .12); [(b.box(t2 + x * d, s, .10 * d, .5), b.man(t2 + x * d, s, .1 * d, .45), b.tam(t2 + x * d, .3)) for x, s in ((.52, "G4"), (.64, "A4"), (.76, "Bb4"), (.88, "B4"))]               # runs into the first note again
    ir = make_ir(0.95, 5, pre=0.010, hf=1.1); out = b.dry + 0.9 * convolve_st(b.wet, ir)[:, :N]; out = hp(out, 38); n0 = ns(END); tail = out[:, n0:n0 + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out                # the last notes ring over into the start


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/wing/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
