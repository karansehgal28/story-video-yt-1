"""Heist funk of 1978 for the bank film: wah guitar, clavinet, electric piano, congas, cowbell, brass stabs, a gliding synth, and vibes for everything secret.
Every section lands on its cut, so a new recording only stretches the beats. The last bar leads into the first note, so the short can loop."""
import math, sys

import numpy as np
from scipy import signal

sys.path[:0] = ["/home/claude/jet/bnk"]
import plan                                                               # this film's pictures first; the older scores read them from here too
sys.path[:0] = ["/home/claude/jet/car/audio"]
from score4 import *
from instruments import _env

P.update({"A#": 10, "E#": 5})
END = plan.END; c = {s.id: s.t0 for s in plan.ORDER}; e = {s.id: s.t1 for s in plan.ORDER}; W = lambda l, w: plan.WT[l][w][1]


def clavi(f, dur, vel=0.5, r=None):
    """Clavinet: a struck string with a sharp bite."""
    r = r or rng(0); d = min(.9, dur + .10); y = pluck(f, 1.0, r, d, .97, .08); y2 = pluck(f * 2.002, .8, r, d * .6, .95, .10); y[:len(y2)] += .5 * y2; m = len(y); y = np.tanh(peq(hp(y, 160), 1900, 7, .8) * 1.4) * _env(m, .001, ns(dur), max(.02, d - dur), 1.5)[:m]; return y * vel * .52


def wah(vel=0.5, r=None, d=0.09, up=True, f=196.0):
    """Muted strings through a wah pedal: wacka."""
    r = r or rng(0); m = ns(d); t = np.arange(m) / SR; x = bp(r.standard_normal(m), 200, 5000, 1) * .5 * np.exp(-t / .03) + sum(np.sign(np.sin(TAU * f * k * t)) * np.exp(-t / .035) for k in (1, 1.5, 2)) * .25; o = np.zeros(m); u = t / d; u = u if up else 1 - u; n = 8
    for i in range(n):
        g = np.clip(1 - np.abs(u * (n - 1) - i), 0, 1); o += reson(x, 480 * (2300 / 480) ** (i / (n - 1)), 3.2) * g
    return fades(np.tanh(o * 1.6), .002, .02) * vel * .60


def rhodes(f, dur, vel=0.5, r=None, rel=0.25):
    """Electric piano."""
    m = ns(dur + rel); t = np.arange(m) / SR; y = np.sin(TAU * f * t + (1.0 * vel + .25) * np.exp(-t * 3.2) * np.sin(TAU * f * t)) + .20 * np.sin(TAU * f * 14 * t) * np.exp(-t * 24) * (f * 14 < 15000) + .16 * np.sin(TAU * 2 * f * t) * np.exp(-t * 2); return y * np.exp(-t * 1.2) * _env(m, .003, ns(dur), rel, 1.3) * vel * .34


def moog(pts, dur, vel=0.5, fc=1500.0, glide=0.05, vib=0.6):
    """Synth lead that glides from note to note. pts: [(second, name)]"""
    m = ns(dur); t = np.arange(m) / SR; x = np.zeros(m); T = [p[0] for p in pts] + [dur + 1]; F = [math.log2(hz(p[1])) for p in pts]
    for i, q in enumerate(F): x[(t >= T[i]) & (t < T[i + 1])] = q
    k = math.exp(-1 / max(2, ns(glide))); x = signal.lfilter([1 - k], [1, -k], x, zi=[x[0] * k])[0]; f = 2 ** x * (1 + .006 * vib * np.sin(TAU * 5.8 * t)); p = phase(f); y = np.zeros(m); w = np.zeros(m)
    for a in T[:-1]: w = np.maximum(w, np.where(t >= a, np.exp(-(t - a) / .16), 0))
    cut = fc * (.6 + 1.3 * w)
    for n in range(1, 15): y += np.sin(n * p) / n / np.sqrt(1 + (n * f / cut) ** 6) * (n * f < 14000)
    return fades(y, .006, .05) * vel * .30


def bongo(f, vel=0.5, r=None, d=0.18):
    r = r or rng(0); t = tt(d); return fades(np.sin(phase(f * (1 + .22 * np.exp(-t / .010)))) * np.exp(-t / .055) + bp(r.standard_normal(len(t)), 900, 4500, 1) * np.exp(-t / .006) * .35, .0005, .03) * vel * .7


def cowbell(vel=0.5): t = tt(.28); return fades(bp(np.sign(np.sin(TAU * 562 * t)) + np.sign(np.sin(TAU * 845 * t)), 500, 3800, 1) * (np.exp(-t / .018) * .7 + np.exp(-t / .09) * .3), .0005, .04) * vel * .34


class Funk(Orch):
    def cl(self, t, s, d=.09, v=.5, p=.28, w=.15):
        for i, q in enumerate(s if isinstance(s, (tuple, list)) else (s,)): self.put(clavi(hz(q), d, v, self.r), t + .003 * i, .52, p, w)
    def wa(self, t, v=.4, up=True, d=.09, p=-.42, f=196.): self.put(wah(v, self.r, d, up, f), t, .62, p, .18)
    def ep(self, t, s, d=.4, v=.45, p=.12, w=.35):
        for i, q in enumerate(s if isinstance(s, (tuple, list)) else (s,)): self.put(rhodes(hz(q), d, v, self.r), t + .004 * i, .50, p * (1 if i % 2 else -1), w)
    def mo(self, t, pts, d, v=.5, fc=1500., p=.05, glide=.05): self.put(moog(pts, d, v, fc, glide), t, .50, p, .30)
    def bo(self, t, hi=True, v=.4, p=.45): self.put(bongo(410 if hi else 262, v, self.r), t, .50, p if hi else p - .22, .22)
    def cb(self, t, v=.4): self.put(cowbell(v), t, .50, .34, .18)
    def ki(self, t, v=.8): self.tk(t, v * .75, 58)
    def hat(self, t, v=.3, o=False): self.put(tick(v, self.r, .13 if o else .045), t, .42, .32, .05)
    def fb(self, t, s, v=.8, d=.22):
        """Finger bass with a bit of growl."""
        f = hz(s); self.put(np.tanh(pluck(f, v, self.r, d + .12, .55, .16) * 1.3), t, .92, -.04, .08); self.put(pluck(f * 2, v * .45, self.r, d * .7, .8, .12), t, .34, -.04, .08)

    def groove7(self, t0, q, ch, v=.8, dr=1., wa=.42, cla=.36, bo=.30, org=0., riff=0, fill=False, hats=1.):
        """One beat per chord. ch: [(bass, (notes))]. Sixteenth notes; the bass skips, the clavinet answers, the wah guitar chatters."""
        h = q / 4; BR = (((0, 0, 1.), (3, 0, .6)), ((0, 12, .55), (2, 0, .8), (3, 10, .55)), ((0, 0, 1.), (2, 7, .6)), ((1, 0, .6), (2, 10, .6), (3, 12, .7)))
        for i, (s, n_) in enumerate(ch):
            t = t0 + i * q
            for j, k, a in BR[(i + riff) % 4]: self.fb(t + j * h, m2(s, k), v * a, h * 1.1)
            if cla:
                for j, a in (((2, 1.), (3, .6)), ((1, .7), (3, 1.)))[i % 2]: self.cl(t + j * h, n_, h * .55, cla * a)
            if wa:
                for j, a in enumerate((.55, .30, 1., .45)): self.wa(t + j * h, wa * a, j % 2 == 0, h * .85)
            if dr:
                self.ki(t, .85 * dr) if i % 2 == 0 else self.sn(t, .34 * dr)
                if i % 2 == 0: self.ki(t + 3 * h, .45 * dr)
                else: self.ki(t + 2 * h, .55 * dr); self.sn(t + 3 * h, .08 * dr)
                for j in range(4): self.hat(t + j * h, .34 * hats * dr * (1., .45, .85, .45)[j], j == 2 and i % 4 == 3)
            if bo:
                for j, hi, a in (((0, 1, .8), (1, 1, .4), (2, 0, 1.), (3, 1, .5)), ((1, 1, .6), (2, 1, .5), (3, 0, .9)))[i % 2]: self.bo(t + j * h, hi, bo * a)
            if org: self.ep(t + 2 * h, n_, h * 1.4, org)
        if fill: t = t0 + (len(ch) - 1) * q; [self.tk(t + j * h, .45 + .07 * j, (130, 104, 82, 64)[j], .4 - .25 * j) for j in range(4)]

    def line(self, t0, q, notes, v=.5, inst="mo", oct=0, p=None, k=.9):
        """notes: [(beat, name, beats long)]"""
        for x, s, d in notes:
            t = t0 + x * q; s = m2(s, oct)
            if inst == "mo": self.mo(t, [(0, s)], d * q * k + .04, v)
            elif inst == "fl": self.flute(t, s, d * q * k, v)
            elif inst == "vb": self.vb(t, s, v, max(.5, d * q * 1.5))
            elif inst == "ep": self.ep(t, s, d * q * k, v)
            elif inst == "cl": self.clar(t, s, d * q * k, v)
            elif inst == "br": self.horn(t, (s, m2(s, -12)), d * q * k, v)
            elif inst == "bs": self.bsn(t, s, d * q * k, v)


E9, A9, C7, B7s, G13, D9, Ej, Am9, Fj, Bb9 = ("E1", ("G#3", "D4", "G4")), ("A1", ("C#3", "G3", "B3")), ("C2", ("E3", "A#3", "D4")), ("B1", ("D#3", "A3", "D4")), ("G1", ("B3", "F4", "E4")), ("D2", ("F#3", "C4", "E4")), ("E1", ("G#3", "B3", "F#4")), ("A1", ("G3", "C4", "B3")), ("F1", ("A3", "C4", "E4")), ("A#1", ("D4", "G#3", "C4"))
HOOK = [(0, "E5", .5), (.75, "G5", .25), (1, "A5", .5), (1.5, "A#5", .25), (1.75, "A5", .25), (2, "G5", .5), (2.5, "E5", .5), (3, "D5", .25), (3.25, "E5", .75), (4, "B4", .5), (4.5, "D5", .25), (4.75, "E5", .5), (5.5, "G5", .5), (6, "A#5", .25), (6.25, "A5", .25), (6.5, "G5", .25), (6.75, "D5", .25)]
P_ = lambda b, t, s, d, v=.5, w=1500, g=.26, trem=None: b.put(pad([hz(x) for x in s], d, v, b.r, min(.2, d / 4), .35, w, trem=trem), t, g, 0, .6)


def score():
    b = Funk(); r = b.r
    # ------------------------------------------------------------ A  he's about to steal ten million dollars (01-03)
    t1 = c["04"]; q = t1 / 7; b.groove7(0, q, [E9, E9, A9, E9, E9, C7, B7s], .92, 1.0, .5, .42, .34, fill=True); b.line(0, q, HOOK, .62); b.horn(0, ("E3", "D4", "G4", "B4"), .14, .75); b.cy(0, .6, 1.2, .13); b.horn(q * 4, ("E3", "D4", "G4"), .10, .5); t = c["03"] + .74; b.cy(t, .4, 1.0, .10); [b.gl(t + .055 * i, s, .30) for i, s in enumerate(("B6", "E7", "G7", "B7"))]
    # ------------------------------------------------------------ B  a secret room (04-05b): down the lift, on tiptoe
    t0, t1 = c["04"], c["05"]; k = 12; h = (t1 - t0) / k; [b.put(pluck(hz(m2("E4", -i)), .55, r, .22, .85), t0 + i * h, .7, .1, .3) for i in range(k)]; [b.vb(t0 + i * h, m2("B5", -i), .30, .5) for i in range(0, k, 2)]; P_(b, t0, ("E3", "A#3", "D4", "F#4"), t1 - t0 + .1, .5, 1200, .26, lambda t: .85 + .15 * np.sin(TAU * 4 * t)); b.sp(t0 + .5 * h, .4)
    t0, t1 = c["05"], c["06"]; q = (t1 - t0) / 4; b.groove7(t0, q, [Am9, D9, G13, C7], .72, .7, .30, .26, .40); b.line(t0, q, [(0, "E5", .5), (.5, "G5", .5), (1, "C6", .75), (1.75, "B5", .25), (2, "A5", .5), (2.5, "E6", 1.4)], .50, "vb"); b.line(t0, q, [(0, "E5", 1), (1, "F#5", 1), (2, "E6", 1.8)], .30, "fl"); P_(b, t0, ("A2", "E3", "G3", "C4"), 2 * q, .5, 1500, .2); P_(b, t0 + 2 * q, ("G2", "F3", "B3", "E4"), 2 * q, .5, 1500, .2)
    # ------------------------------------------------------------ C  the code (06); every single day (07); nobody can guess it (08)
    t0, t1 = c["06"], c["07"]; q = (t1 - t0) / 4
    for i, s in enumerate(("E2", "D#2", "D2", "C#2")): b.fb(t0 + i * q, s, .75, .2); b.sp(t0 + (i + .5) * q, .5); b.bsn(t0 + i * q, m2(s, 12), .14, .42); b.hat(t0 + (i + .5) * q, .3)
    for i, s in enumerate(("B5", "A#5", "A5", "G#5")): b.vb(t0 + (i + .5) * q, s, .34, .4)
    b.put(squeaky(r, 520), t0 + .60, .35, .2, .3)
    t0, t1 = c["07"], c["08"]; dt = .155; k = 0
    while t0 + dt * k < t1 - .03: b.cl(t0 + dt * k, (m2("E4", k), m2("G#4", k)), .07, .36 + .03 * k); b.put(pluck(hz(m2("E2", k)), .7, r, .2, .5), t0 + dt * k, .8, 0, .1); b.hat(t0 + dt * k, .4); b.sn(t0 + dt * k, .05 + .02 * k); k += 1
    t0, t1 = c["08"], c["09"]; k = 12; h = (t1 - t0) / k; [(b.cb(t0 + i * h, .34 if i % 2 else .5), b.bo(t0 + i * h, i % 3 == 0, .4), b.mb(t0 + i * h, ("E6", "G6", "A#6", "D6", "F#6", "C6")[i % 6], .34, .35 * (-1) ** i)) for i in range(k)]; [b.fb(t0 + i * 3 * h, ("A1", "A#1", "B1", "C2")[i], .75, .25) for i in range(4)]; b.th_ = None
    # ------------------------------------------------------------ D  nobody can remember it either (09): the funk forgets how it goes
    t0, t1 = c["09"], c["10"]; q = (t1 - t0) / 5
    for i, (s, x) in enumerate((("E2", 0), ("G2", 1), ("F#2", 2.08), ("F2", 3.18), ("E2", 4.0))): b.bsn(t0 + x * q, s, .20, .62, bend=-70); b.tuba(t0 + x * q, m2(s, -12), .16, .45); b.bl(t0 + (x + .5) * q, 700 - 60 * i, .28)
    b.mo(t0 + .05, [(0, "E5"), (.35, "G5"), (.62, "F#5"), (.95, "A#5"), (1.3, "F5"), (1.65, "D#5")], t1 - t0 - .1, .34, 900, .2, .12)
    t0, t1 = c["10"], c["11"]; h = 1 / 3.4; k = 0                                               # her hammer plays the beat
    while t0 + h * k < t1 - .05: s = ("E1", "G1", "A1", "A#1", "B1", "D2")[k % 6]; b.ki(t0 + h * k, .8); b.fb(t0 + h * k, s, .85, .16); b.cl(t0 + h * (k + .5), ("G#3", "D4", "G4"), .06, .4); b.wa(t0 + h * (k + .5), .45); b.sn(t0 + h * (k + .5), .14); k += 1
    # ------------------------------------------------------------ E  just the computer guy (11-12b): a strut
    t0, t1 = c["11"], c["13"]; q = (t1 - t0) / 8; b.groove7(t0, q, [G13, G13, C7, G13, Am9, D9, G13, D9], .9, .95, .44, .36, .30, .22); b.line(t0, q, [(0, "D5", .5), (.5, "G5", .5), (1, "B5", .75), (1.75, "A5", .25), (2, "A#5", .25), (2.25, "B5", .75), (3, "G5", .75), (4, "E5", .5), (4.5, "G5", .5), (5, "C6", .5), (5.5, "D6", .5), (6, "B5", .5), (6.5, "G5", .5), (7, "A5", .9)], .42, "fl"); b.line(t0, q, [(0, "D5", .5), (.5, "G5", .5), (1, "B5", .75), (3, "G5", .75), (4, "E5", .5), (4.5, "G5", .5), (5, "C6", .5), (6, "B5", .5)], .30, "ep"); b.gl(t0 + 1.0, "D7", .45)
    # ------------------------------------------------------------ F  he reads the wall (13); bye (14); right back out (15)
    t0, t1 = c["13"], c["14"]; P_(b, t0, ("E3", "A#3", "D4", "G#4"), t1 - t0, .6, 1800, .3, lambda t: .7 + .3 * np.sin(TAU * 11 * t)); [b.vb(t0 + .10 + .16 * i, s, .55, .5) for i, s in enumerate(("E5", "A#5", "G5", "D6"))]; b.roll(t0, t1, .02, .16); b.fb(t0, "E1", .8, .6)
    t0, t1 = c["14"], c["15"]; b.ep(t0 + .06, ("G4", "B4", "D5"), .16, .5); b.ep(t0 + .32, ("E4", "G4", "B4"), .3, .5); b.fb(t0 + .06, "G1", .7, .2); b.fb(t0 + .32, "C2", .7, .2); b.sp(t0 + .58, .5)
    t0, t1 = c["15"], c["16"]; q = (t1 - t0) / 3; b.groove7(t0, q, [E9, A9, B7s], .95, 1., .48, .4, .3); b.gliss(t0 + .34, ("E5", "G5", "A5", "B5", "D6", "E6", "G6"), .05, .34); b.gl(t0 + .60, "B7", .5); b.horn(t0 + 2 * q, ("D#4", "A4", "D5"), .10, .6); b.horn(t0 + 2.5 * q, ("E4", "G#4", "D5"), .12, .7)
    # ------------------------------------------------------------ G  the call (16-19b): bass, a cymbal and a gliding synth
    t0, t1 = c["16"], c["20"]; k = 11; q = (t1 - t0) / k; BL = ("E1", "E1", "G1", "A1", "E1", "E1", "A#1", "A1", "G1", "F#1", "F1")
    for i in range(k): t = t0 + i * q; b.fb(t, BL[i], .9, .24); b.fb(t + .75 * q, m2(BL[i], 12), .45, .10); b.hat(t + .5 * q, .34, True); b.hat(t + .75 * q, .2); b.sp(t, .40) if i % 2 else b.ki(t, .6); b.wa(t + .5 * q, .30, False)
    P_(b, t0, ("E3", "G3", "D4", "F#4"), t1 - t0, .45, 900, .2, lambda t: .8 + .2 * np.sin(TAU * 3 * t)); b.mo(c["18"] + .02, [(0, "B4"), (.25, "D5"), (.5, "E5"), (1.0, "G5"), (1.25, "E5")], c["19"] - c["18"], .30, 1100, -.2)
    [b.vb(c["19"] + .04 + .135 * i, s, .62, .6) for i, s in enumerate(("E5", "A#5", "G5", "D6"))]; [b.vb(c["19b"] + .10 + .10 * i, s, .40, .5, -.2) for i, s in enumerate(("E5", "A#5", "G5", "D6"))]; t = c["19b"] + .72; b.gl(t, "G6", .5); b.gl(t + .09, "C7", .6)
    # ------------------------------------------------------------ H  and they send (20): the key; ten million dollars to New York (21)
    t0 = c["20"]; pr = t0 + .46; b.roll(t0, pr - .02, .03, .34); b.sw(t0 - .2, pr, .7); [b.cl(t0 + i * .115, m2("E4", i), .06, .4) for i in range(4)]; b.tk(pr, 1., 50); b.horn(pr, ("E3", "B3", "G#4", "D5"), .22, .95); b.cy(pr, .8, 1.4, .18); b.gl(pr + .05, "E7", .5)
    t0, t1 = c["21"], c["22"]; q = (t1 - t0) / 4; b.groove7(t0, q, [Am9, D9, G13, C7], 1., 1.15, .5, .4, .36, .30); [b.fb(t0 + (i + .5) * q, m2(s, 12), .6, .1) for i, s in enumerate(("A1", "D2", "G1", "C2"))]; P_(b, t0, ("A3", "C4", "E4", "B4"), 2 * q, .7, 2600, .30); P_(b, t0 + 2 * q, ("G3", "B3", "E4", "A4"), 2 * q, .7, 2600, .30); b.line(t0, q, [(0, "E5", .5), (.5, "A5", .5), (1, "B5", .5), (1.5, "C6", .5), (2, "B5", .25), (2.25, "D6", .5), (2.75, "E6", .25), (3, "G6", .9)], .48, "fl"); b.line(t0, q, [(0, "E4", .5), (1, "F#4", .5), (2, "B4", .25), (2.25, "D5", .5), (3, "E5", .9)], .55, "br"); b.cy(t0, .6, 1.2, .14)
    # ------------------------------------------------------------ I  no gun (22), no mask (22b), never even touches the money (23)
    t = c["22"]; b.horn(t + .06, ("E3", "G#3", "D4", "G4"), .11, .8); b.fb(t + .06, "E1", .95, .3); b.tk(t + .06, .8, 58); b.bl(t + .44, 640, .4); b.flute(t + .50, "D6", .10, .3); b.flute(t + .62, "C#6", .12, .3)
    t = c["22b"]; b.horn(t + .06, ("G3", "B3", "F4", "A#4"), .11, .8); b.fb(t + .06, "G1", .95, .3); b.tk(t + .06, .8, 58); b.mo(t + .10, [(0, "E4"), (.40, "B4")], .46, .30, 900, .2, .2); b.bl(t + .62, 520, .5)
    t0, t1 = c["23"], c["24"]; q = (t1 - t0) / 4; b.groove7(t0, q, [E9, E9, A9, B7s], .8, .75, .4, .32, .26, riff=1); t = t0 + .55; [b.gl(t + .06 * i, s, .42) for i, s in enumerate(("E6", "B6", "E7"))]; b.line(t0 + .55, q, [(0, "B4", .5), (.5, "D5", .5), (1, "E5", 1.2)], .44)
    # ------------------------------------------------------------ J  easy to find (24-25): searchlights
    t0, t1, hit = c["24"], c["25"], c["25"] + .74; k = 7; h = (t1 - t0) / k
    for i in range(k): s = ("C2", "C#2")[i % 2]; b.fb(t0 + i * h, s, .8, .22); b.bsn(t0 + i * h, m2(s, 12), .16, .50); b.sn(t0 + (i + .5) * h, .09 + .01 * i); b.stab(t0 + (i + .5) * h, ("E4", "A#4", "C#5"), .26, .16); b.bl(t0 + (i + .5) * h, 760, .2)
    P_(b, t0, ("C3", "F#3", "A#3", "D#4"), hit - t0, .6, 1300, .28, lambda t: .6 + .4 * np.sin(TAU * 1.1 * t) ** 2); b.put(whistle_([("E6", 0, .5), ("G6", .5, .5), ("F#6", 1, .5), ("D#6", 1.5, .8)], .42, r), t0 + .10, .30, -.2, .4); k = 6; h = (hit - t1) / k; [b.put(pluck(hz(m2("C4", i)), .5, r, .10, .6), t1 + i * h, .7, .1, .2) for i in range(k)]
    b.horn(hit, ("C3", "F#3", "A#3", "E4", "A4"), .34, 1.); b.tk(hit, 1., 48); b.cy(hit, .7, 1.1, .16); b.tim(hit, "C2", .8, .9); b.bl(hit + .52, 480, .4)
    # ------------------------------------------------------------ K  diamonds (26-28b): vibes, electric piano and glitter
    t0, t1 = c["26"], c["28"]; q = (t1 - t0) / 5; CHD = (("A1", ("G3", "C4", "E4", "B4")), ("D2", ("F#3", "C4", "E4", "A4")), ("G1", ("F#3", "B3", "D4", "A4")), ("C2", ("E3", "B3", "D4", "G4")), ("F#1", ("E3", "A3", "C4", "G4")))
    for i, (s, ch) in enumerate(CHD): t = t0 + i * q; b.fb(t, s, .7, .4); b.fb(t + .75 * q, m2(s, 7), .4, .14); b.ep(t, ch, q * .9, .46); b.sp(t + q * .5, .3) if i % 2 else None; [b.hat(t + j * q / 4, .16 + .1 * (j == 2)) for j in range(4)]
    g = np.random.default_rng(5); sc = ("E6", "F#6", "G6", "B6", "D7", "E7", "A6", "C7"); [b.gl(t0 + .30 + i * .083, sc[int(g.integers(8))], .16 + .12 * g.random(), .7 * g.uniform(-1, 1)) for i in range(int((t1 - t0 - .35) / .083))]; b.line(t0, q, [(0, "B4", .75), (.75, "C5", .25), (1, "E5", .9), (2, "D5", .5), (2.5, "F#5", .5), (3, "B5", 1.), (4, "A5", .8)], .5, "vb"); P_(b, t0, ("E4", "G4", "B4"), t1 - t0, .35, 2600, .20)
    t0, t1 = c["28"], c["29"]; q = (t1 - t0) / 5
    for i, (s, ch) in enumerate((B7s, E9, Am9, D9, G13)): t = t0 + i * q; b.tuba(t, s if i > 1 else m2(s, 0), .2, .42); b.stab(t + .5 * q, ch[1] if False else ch, .34, .2); b.br(t + .5 * q, .4); b.fb(t, s, .6, .2)
    b.mb(t0 + .27, "E6", .5); b.mb(t0 + .35, "B6", .5); b.tuba(t0 + .92, "E1", .4, .7, fall=-1.); b.line(c["28b"], q, [(0, "E5", .5), (.5, "G5", .5), (1, "B5", 1.2)], .44, "cl")
    # ------------------------------------------------------------ L  flies home (29-30): a little bossa
    t0, t1 = c["29"], c["31"]; q = (t1 - t0) / 5
    for i, (s, ch) in enumerate((("C2", ("E3", "B3", "D4", "G4")), ("C2", ("E3", "A3", "D4", "G4")), ("A1", ("G3", "C4", "E4")), ("D2", ("F#3", "C4", "E4")), ("G1", ("F3", "B3", "E4")))): t = t0 + i * q; b.fb(t, s, .7, .3); b.fb(t + .75 * q, m2(s, 7), .55, .14); b.ep(t, ch, q * .3, .40); b.ep(t + .5 * q * (1.5 if i % 2 else 1), ch, q * .3, .36); [b.br(t + j * q / 4, (.4, .2, .3, .25)[j]) for j in range(4)]; b.bl(t + (.0 if i % 2 else .75) * q, 1050, .24)
    b.line(t0, q, [(0, "G5", .75), (.75, "E5", .25), (1, "B5", 1.), (2, "A5", .5), (2.5, "G5", .5), (3, "E5", .75), (3.75, "F#5", .25), (4, "D5", .9)], .50, "fl"); b.sp(c["29"] + .58, .7); b.bl(c["29"] + .58, 380, .5)
    # ------------------------------------------------------------ M  a whole week (31); no idea (32-32b)
    t0 = c["31"]; dt = .205
    for i in range(8): t = t0 + .06 + dt * i; b.cb(t, .5); b.cl(t, (m2("E4", i), m2("B4", i)), .07, .42); b.fb(t, m2("E1", i), .8, .14); b.ki(t, .5); b.hat(t + dt / 2, .3)
    t0, t1 = c["32"], c["33"]; q = (t1 - t0) / 5; b.cy(t0, .8, 1.4, .18); b.groove7(t0, q, [Ej, A9, Ej, C7, D9], 1., 1.2, .5, .4, .36, .34); b.line(t0, q, [(0, "B4", .25), (.25, "B4", .25), (.5, "E5", .5), (1, "C#5", .5), (1.5, "G5", .5), (2, "B4", .25), (2.25, "B4", .25), (2.5, "G#5", .5), (3, "G5", .5), (3.5, "E5", .5), (4, "F#5", .4), (4.5, "D5", .3)], .66, "br"); P_(b, t0, ("E3", "B3", "E4", "G#4"), t1 - t0, .6, 2600, .24); [b.sp(t0 + (i + .5) * q, .5) for i in range(5)]
    # ------------------------------------------------------------ N  keep his mouth shut (33-34): almost nothing, and the pressure rises
    t0, t1 = c["33"], c["35"]; d = t1 - t0; [b.put(pluck(hz(("E3", "F3")[i % 2]), .42, r, .12, .4), t0 + .05 + i * d / 12, .7, 0, .15) for i in range(12)]; m = t1 - c["34"]; b.mo(c["34"], [(i * m / 16, m2("E3", i)) for i in range(17)], m - .03, .46, 1000, 0, .08); b.roll(c["34"], t1 - .03, .03, .34); b.put(pad([hz(s) for s in ("E3", "F3", "A#3")], d, .5, r, d * .8, .05, 1600, trem=lambda t: .7 + .3 * np.sin(TAU * (4 + 5 * t / d) * t)), t0, .28, 0, .3)
    # ------------------------------------------------------------ O  the old lawyer (35-38): a slow detective tune
    t0, t1 = c["35"], c["39"]; q = (t1 - t0) / 8; NO = (("E2", ("G3", "B3", "F#4")), ("E2", ("G3", "B3", "E4")), ("C2", ("G3", "B3", "E4")), ("B1", ("F#3", "A3", "D#4")), ("E2", ("G3", "B3", "F#4")), ("D2", ("F3", "A3", "E4")), ("C#2", ("E3", "A3", "C#4")), ("C2", ("E3", "A#3", "D4")))
    for i, (s, ch) in enumerate(NO): t = t0 + i * q; b.bass(t, s, .8, .4); b.bass(t + .67 * q, m2(s, 7), .35, .2); b.ep(t + .5 * q, ch, q * .35, .34); b.br(t + .5 * q, .5); b.hat(t + .67 * q, .2)
    b.line(t0, q, [(0, "B4", .67), (.67, "E5", .33), (1, "G5", .67), (1.67, "F#5", .33), (2, "E5", 1.), (3, "D#5", .5)], .52, "cl"); g_ = c["36"] + .50; b.bl(g_, 520, .5); b.tuba(g_, "B1", .3, .5, fall=-1.5)
    t = c["37"]; [b.put(pluck(hz(m2("E4", (0, 3, 6, 7, 10, 12)[i])), .5, r, .15, .7), t + .06 + i * (e["37"] - t - .15) / 6, .7, .2 + .05 * i, .25) for i in range(6)]; t = W(14, 15); b.horn(t, ("E2", "B2", "E3", "A#3"), .5, .75, "horn"); b.tim(t, "E2", .7, 1.)
    # ------------------------------------------------------------ P  the FBI (39); they have been robbed (40-41)
    t0, t1 = c["39"], c["40"]; q = (t1 - t0) / 4; [(b.horn(t0 + x * q, (s, m2(s, 7)), d * q * .9, .62, "horn"), b.sn(t0 + x * q, .2)) for x, s, d in ((0, "E3", .75), (.75, "E3", .25), (1, "G3", 1), (2, "A3", .75), (2.75, "A3", .25), (3, "B3", 1))]; [b.tim(t0 + i * q, ("E2", "B1")[i % 2], .5, .5) for i in range(4)]; [b.sn(t0 + (i + .5) * q / 2, .06) for i in range(8)]
    t0 = c["40"]; dr = t0 + .62; q = .62 / 2; b.groove7(t0, q, [Ej, A9], .55, .6, .25, .2, .2); b.put(slide_(r, 900, 220, .42), dr, .42, 0, .3); b.bl(dr, 460, .6); P_(b, dr + .1, ("D#3", "A3", "C4", "F#4"), c["41"] + .35 - dr, .6, 1500, .30, lambda t: .7 + .3 * np.sin(TAU * 9 * t)); [b.fb(dr + .12 + i * .17, "E1", .5 + .05 * i, .1) for i in range(4)]
    sc_ = W(15, 13); b.sw(c["41"] - .1, sc_, .8); b.horn(sc_, ("D#3", "A3", "D4", "G#4", "C#5"), .42, 1.); b.tk(sc_, 1., 46); b.tim(sc_, "D#2", 1., 1.); b.cy(sc_, .8, 1., .2); [b.stab(sc_ + .06 * i, (m2("D#5", i % 2), m2("A5", i % 2)), .4, .1) for i in range(7)]
    # ------------------------------------------------------------ Q  arrested (42); ten years (43-43b)
    t = c["42"]; b.horn(t + .03, ("E3", "G#3", "D4", "G4"), .14, .85); b.fb(t + .03, "E1", .95, .3); b.tk(t + .03, .9, 54); b.horn(t + .34, ("D#3", "G3", "C#4", "F#4"), .14, .75); b.fb(t + .34, "D#1", .9, .25); b.horn(t + .62, ("D3", "F#3", "C4", "F4"), .22, .75, fall=-3.); b.fb(t + .62, "D1", .9, .25)
    t = c["43"]; b.gl(t + .34, "E7", .6); b.ep(t + .06, ("E4", "G#4", "B4", "D#5"), .6, .5); b.gliss(t + .40, ("G#5", "B5", "E6"), .06, .4)
    t0, t1 = c["43b"], c["44"]; d = t1 - t0; [b.bass(t0 + x * d, s, .7, .6) for x, s in ((0, "E2"), (.5, "B1"))]; b.mo(t0 + .02, [(0, "D5"), (.28 * d, "B4"), (.5 * d, "A#4"), (.62 * d, "A4"), (.8 * d, "E4")], d, .44, 800, -.1, .07); [b.put(tick(.5, r, .05), t0 + .12 + .085 * i, .5, .3, .3) for i in range(10)]
    # ------------------------------------------------------------ R  until the judge decides (44): a clock; they let him go home (45)
    t0, t1 = c["44"], c["45"]; k = 6; h = (t1 - t0) / k; [b.bl(t0 + i * h, (980, 740)[i % 2], .42) for i in range(k)]; [b.bsn(t0 + i * h * 2, ("E2", "D#2", "D2")[i], h * 1.3, .52) for i in range(3)]; t = t0 + .95; b.tim(t, "D2", .7, .8)
    t0, t1 = c["45"], c["46"]; st = t0 + .62; q = (t1 - t0) / 3; b.put(whistle_([("G5", 0, .5), ("B5", .5, .5), ("D6", 1, .9)], q * .85, r), t0, .32, -.15, .4); b.fb(t0, "G1", .7, .25); b.fb(t0 + .5 * q, "D2", .6, .2); b.fb(t0 + q, "G1", .7, .2); b.gl(st, "A#6", .5); b.gl(st + .09, "E7", .6); b.ep(st, ("E4", "A#4", "D5"), .4, .5)
    # ------------------------------------------------------------ S  another bank (46); a dime (47); the exact same thing (48), and round again
    t0, t1 = c["46"], c["48"]; k = 8; h = (t1 - t0) / k
    for i in range(k): s = ("E1", "G1", "A1", "A#1", "B1", "A#1", "A1", "B1")[i]; t = t0 + i * h; b.fb(t, s, .72 + .03 * i, .2); b.hat(t + h / 2, .34); b.wa(t + h / 2, .30 + .02 * i); b.sp(t, .4) if i % 2 else b.ki(t, .6); b.cl(t + h * .75, ("G#3", "D4", "G4"), .05, .26 + .02 * i)
    t = W(18, 3) + .30; b.mo(t, [(0, "E4"), (.45, "E5")], .5, .34, 1200, .1, .25); t = c["47"] + .38; b.gl(t, "E7", .6); b.gl(t + .07, "B7", .5)
    t0 = c["48"]; q = (END - t0) / 4; b.groove7(t0, q, [E9, E9, C7, B7s], .95, 1.05, .5, .42, .34, fill=True); b.line(t0, q, [(0, "E5", .5), (.75, "G5", .25), (1, "A5", .5), (1.5, "A#5", .25), (1.75, "A5", .25), (2, "G5", .5), (2.5, "E5", .5), (3, "B4", .25), (3.25, "D5", .25), (3.5, "D#5", .45)], .60); b.horn(t0 + .02, ("E3", "D4", "G4", "B4"), .13, .75); b.cy(t0, .5, 1., .12); b.horn(t0 + 3 * q, ("B2", "A3", "D4", "D#4"), .10, .65); b.horn(t0 + 3.5 * q, ("B2", "A3", "D4", "D#4"), .16, .8)
    ir = make_ir(0.55, 7, pre=0.010, hf=1.0); out = b.dry + .75 * convolve_st(b.wet, ir)[:, :N]; out = hp(out, 36); n0 = ns(END); tail = out[:, n0:n0 + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out                      # what still rings at the end rings on at the start


def squeaky(r, f): t = tt(.13); u = t / .13; p = phase(f * (1 + .5 * np.sin(np.pi * u))); return fades((np.sin(p) + .4 * np.sin(2 * p)) * np.sin(np.pi * u), .01, .02)
def slide_(r, f0, f1, d): t = tt(d); return fades(np.sin(phase(f0 * (f1 / f0) ** (t / d))) + .25 * np.sin(2 * phase(f0 * (f1 / f0) ** (t / d))), .005, .05) * .5


def whistle_(notes, q, r):
    """Somebody who has nothing to worry about."""
    m = ns(max(x + d for _, x, d in notes) * q + .1); y = np.zeros(m)
    for s, x, d in notes: t = tt(d * q); y_ = np.sin(phase(hz(s) * (1 + .010 * np.sin(TAU * 5.6 * t) * np.clip(t / .15, 0, 1) - .04 * np.exp(-t / .025)))) + .06 * bp(r.standard_normal(len(t)), 1200, 5000, 1); i = ns(x * q); y[i:i + len(t)] += fades(y_, .02, .04)[: m - i]
    return y * .5


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/bnk/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
