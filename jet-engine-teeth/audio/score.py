"""Sneaky plucked-string cartoon score, written to the picture. Every section lands on its cut."""
import math
import sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/audio", "/home/claude/jet/shots"]
from dsp import *
from instruments import *
from instruments import _env
import timemap as TM
from timemap import END, span as L

N = ns(END + 1.5)
P = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "D#": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}


def n(s):
    """'D4' -> midi"""
    return P[s[:-1]] + 12 * (int(s[-1]) + 1)


def hz(s):
    return m2f(n(s) if isinstance(s, str) else s)


def reed(f, dur, vel=0.6, r=None, low=False, rel=0.05, bend=0.0):
    """Clarinet / bassoon: odd partials, soft tongue, a little breath."""
    r = r or rng(0)
    m = ns(dur + rel)
    t = np.arange(m) / SR
    env = _env(m, 0.016, ns(dur), rel, 1.2) * (0.85 + 0.15 * np.exp(-t / 0.10))
    cents = -30 * np.exp(-t / 0.018) + 6 * np.clip((t - 0.16) / 0.2, 0, 1) * np.sin(TAU * 5.3 * t) + bend * np.clip(t / max(dur, 1e-3), 0, 1) ** 1.5
    ph = phase(f * 2 ** (cents / 1200))
    y = np.zeros(m)
    for k in range(1, int(min(17, 6500 / f)) + 1):
        a = (1.0 if k % 2 else (0.42 if low else 0.10)) / k ** (1.05 if low else 1.25)
        fk = k * f
        a *= 1 + (1.4 if low else 0.5) * math.exp(-((fk - (480 if low else 1500)) / (170 if low else 700)) ** 2)
        y += a * np.sin(k * ph + 0.3 * k)
    y += bp(r.standard_normal(m), 1200, 6000, 1) * 0.020
    return y * env * vel


def block(f=900, vel=0.6, r=None):
    """Temple block."""
    t = tt(0.16)
    y = modal(0.16, [(f, 1, 0.022), (f * 1.83, 0.45, 0.012), (f * 2.9, 0.15, 0.006)], r) + hp((r or rng(0)).standard_normal(len(t)), 2500) * np.exp(-t / 0.001) * 0.2
    return fades(y * vel, 0.0004, 0.02)


def snap(vel=0.5, r=None):
    """Finger snap."""
    r = r or rng(0)
    t = tt(0.14)
    y = bp(r.standard_normal(len(t)), 1500, 5200, 2) * (np.exp(-t / 0.010) + 0.6 * np.exp(-((t - 0.011) / 0.004) ** 2)) + 0.25 * bp(r.standard_normal(len(t)), 700, 1500, 1) * np.exp(-t / 0.03)
    return fades(y * vel, 0.0005, 0.03)


def tick(vel=0.4, r=None, dur=0.05):
    r = r or rng(0)
    t = tt(dur)
    return fades(hp(r.standard_normal(len(t)), 7500) * np.exp(-t / (dur * 0.28)) * vel * 0.6, 0.0005, 0.01)


# written times of notes that belong to something on screen; every other note keeps a steady pulse inside its section
HITS = np.array(sorted([3.36, 3.48, 14.13, 14.70, 15.47, 17.20, 17.55, 17.80, 18.05, 18.30, 19.18, 24.35, 24.75, 25.20, 27.24, 29.10, 29.36, 32.42, 32.88, 33.34, 33.80, 34.5, 34.9, 36.05, 36.35, 36.65, 37.97, 39.60, 41.05, 41.1,
                        49.16, 50.86, 51.74, 52.42, 52.80, 55.20, 57.28, 58.98, 62.78] + [9.0 + 0.13 * i for i in range(6)] + [16.02 + 0.098 * i for i in range(12)] + [28.10 + 0.24 * i for i in range(4)]))


def when(t):
    """Written time -> film time."""
    return TM.new(t) if np.abs(HITS - t).min() < 0.002 else TM.bar(t)


class Band:
    def __init__(self):
        self.dry = np.zeros((2, N)); self.wet = np.zeros((2, N)); self.r = rng(77)

    def put(self, x, t, g=1.0, p=0.0, w=0.25, off=0.0):
        x = pan(x, p) if np.ndim(x) == 1 else x
        t = when(t) + off
        place(self.dry, x, t + self.r.normal(0, 0.0025), g); place(self.wet, x, t, g * w)

    # ---- players
    def bass(self, t, s, v=0.8, d=0.7):
        f = hz(s); self.put(pluck(f, v, self.r, d, 0.42, 0.22), t, 0.95, -0.05, 0.14); self.put(pluck(f * 2, v * 0.4, self.r, 0.25, 0.7), t, 0.35, -0.05, 0.1)

    def stab(self, t, notes, v=0.42, d=0.35):
        for i, s in enumerate(notes):
            self.put(pluck(hz(s), v, self.r, d, 0.62, 0.13), t, 0.55, 0.32 - 0.12 * i, 0.32, 0.004 * i)

    def clar(self, t, s, d, v=0.5, bend=0.0, p=0.22):
        self.put(reed(hz(s), d * TM.pace(t), v, self.r, bend=bend), t, 0.42, p, 0.30)

    def bsn(self, t, s, d, v=0.6, bend=0.0):
        self.put(reed(hz(s), d * TM.pace(t), v, self.r, low=True, bend=bend), t, 0.50, -0.22, 0.25)

    def gl(self, t, s, v=0.45, p=0.35):
        self.put(glock(hz(s), v, self.r, 1.1), t, 0.26, p, 0.45)

    def vb(self, t, s, v=0.5, d=1.2, p=0.15):
        self.put(vibes(hz(s), v, self.r, d), t, 0.42, p, 0.40)

    def mb(self, t, s, v=0.5, p=-0.2):
        self.put(musicbox(hz(s), v, self.r, 1.5), t, 0.40, p, 0.55)

    def tuba(self, t, s, d=0.28, v=0.6):
        self.put(brass(hz(s), d * TM.pace(t), v, self.r, "tuba"), t, 0.24, -0.1, 0.2)

    def horn(self, t, notes, d=0.3, v=0.6, kind="stab"):
        for i, s in enumerate(notes):
            self.put(brass(hz(s), d, v, self.r, kind), t, 0.13, -0.25 + 0.2 * i, 0.4)

    def sn(self, t, v):
        self.put(snare(v, self.r), t, 0.22, 0.05, 0.25)

    def tim(self, t, s, v=0.8, d=1.8):
        self.put(timpani(hz(s), v, self.r, d), t, 0.42, -0.12, 0.35)

    def sw(self, t0, t1, v=0.4):
        """Cymbal swell that peaks at t1."""
        a, e = TM.new(t0), TM.new(t1)
        m = ns(e - a); x = hp(colored(m, self.r, 0.3), 3500) * (np.arange(m) / m) ** 2.6 * v * 0.12
        x = widen(x, self.r); place(self.dry, x, a + self.r.normal(0, 0.0025), 1.0); place(self.wet, x, a, 0.3)


def score():
    b = Band()
    r = b.r
    groove = lambda t0, q, k, v=0.30: [b.put(tick(v * (1.0 if i % 2 else 0.55), r), t0 + i * q / 2, 0.30, 0.4, 0.05) for i in range(int(k * 2))]
    # ------------------------------------------------------------ A  the cut (0 - 3.90)
    q = 3.90 / 8
    for i, s in enumerate(("D2", "C#2", "D2", "A1", "F2", "E2", "D2", "A1")):
        b.bass(i * q, s, 0.85)
        b.stab((i + 0.5) * q, ("F4", "A4") if i not in (3, 7) else ("E4", "G4", "C#5"), 0.44)
        b.put(snap(0.55 if i % 2 else 0.0, r), i * q, 0.42, 0.3, 0.3)
    for x, s, d in ((0, "D5", 0.4), (0.5, "F5", 0.4), (1, "A5", 0.45), (1.5, "G#5", 0.4), (2, "A5", 0.9), (3, "F5", 0.4), (3.5, "D5", 0.4), (4, "E5", 0.4), (4.5, "G5", 0.4), (5, "Bb5", 0.45), (5.5, "A5", 0.35), (6, "G#5", 0.35)):
        b.clar(x * q, m2(s, -12), d * q, 0.55); b.gl(x * q, s, 0.40)
    groove(0, q, 8)
    # little stop on "You see,"
    b.gl(3.36, "A6", 0.5); b.gl(3.48, "D7", 0.45)
    # ------------------------------------------------------------ B  the powerful engines (3.90 - 13.12)
    q = (13.12 - 3.90) / 18
    t0 = 3.90
    prog = [("F2", "C2", ("A4", "C5", "F5")), ("F2", "C2", ("A4", "C5", "F5")), ("Bb1", "F2", ("Bb4", "D5", "F5")), ("G2", "D2", ("Bb4", "D5", "G5")), ("C2", "G2", ("G4", "C5", "E5")), ("F2", "A2", ("A4", "C5", "F5")), ("Bb1", "D2", ("Bb4", "D5", "F5")), ("C2", "E2", ("G4", "Bb4", "E5")), ("D2", "A1", ("F4", "A4", "D5"))]
    for k, (a, c, ch) in enumerate(prog):
        t = t0 + 2 * k * q
        b.bass(t, a, 0.85); b.bass(t + q, c, 0.7)
        b.stab(t + 0.5 * q, ch, 0.40); b.stab(t + 1.5 * q, ch, 0.36)
        b.put(brush(0.7, r), t + q, 0.40, 0.2, 0.2)
        for j in range(8):                                       # running plucks: machines at work
            s = ch[(0, 1, 2, 1)[j % 4]]
            b.put(pluck(hz(s) * (2 if k >= 5 else 1), 0.26, r, 0.22, 0.8, 0.1), t + j * q / 4, 0.36, -0.35 + 0.1 * (j % 4), 0.3)
    groove(t0, q, 18, 0.26)
    for x, s, d in ((0, "C5", 0.9), (1, "F5", 0.9), (2, "A5", 1.4), (3.5, "G5", 0.45), (4, "F5", 0.9), (5, "D5", 0.9), (6, "G5", 1.4), (7.5, "F5", 0.45), (8, "E5", 1.5)):
        b.vb(t0 + x * q, s, 0.55); b.clar(t0 + x * q, m2(s, -12), d * q * 0.9, 0.42)
    b.sw(8.2, 9.02, 0.6)
    pd = pad([hz(s) for s in ("F3", "C4", "A4", "F5")], L(9.0, 2.0), 0.5, r, 0.35, 0.6, 1600)     # over the map and the clouds
    b.put(pd, 9.0, 0.20, 0, 0.6)
    for i, s in enumerate(("F5", "A5", "C6", "F6", "A6", "C7")):
        b.gl(9.00 + i * 0.13, s, 0.5, -0.4 + 0.15 * i)
    for x, s in ((12, "F5"), (12.5, "E5"), (13, "D5"), (13.5, "A5"), (15, "F5"), (15.5, "E5"), (16, "D5"), (17, "C#5")):
        b.clar(t0 + x * q, m2(s, -12), q * 0.42, 0.5); b.gl(t0 + x * q, s, 0.28)
    # ------------------------------------------------------------ C  the boss (13.12 - 21.35)
    q = (21.35 - 13.12) / 17
    t0 = 13.12
    for i in range(6):                                           # heavy steps with his walk
        b.tuba(t0 + i * q, ("D2", "A1", "D2", "A1", "Bb1", "A1")[i], 0.24, 0.75); b.bass(t0 + i * q, ("D2", "A1", "D2", "A1", "Bb1", "A1")[i], 0.8)
        b.stab(t0 + (i + 0.5) * q, ("F4", "A4", "D5") if i < 4 else ("E4", "G4", "C#5"), 0.40)
    for x, s, d in ((0, "D3", 0.4), (0.5, "D3", 0.3), (1, "F3", 0.8), (2, "D3", 0.4), (2.5, "C#3", 0.35), (3, "D3", 0.9), (4, "Bb3", 0.4), (4.5, "A3", 0.35), (5, "G#3", 0.7)):
        b.bsn(t0 + x * q, s, d * q, 0.7)
    b.horn(14.13, ("D4", "G#4"), 0.16, 0.6); b.put(block(1100, 0.7, r), 14.13, 0.5, 0.2, 0.3)
    b.gl(14.70, "A6", 0.45); b.gl(15.47, "D6", 0.40)
    up = ["D4", "Eb4", "E4", "F4", "F#4", "G4", "G#4", "A4", "Bb4", "B4", "C5", "C#5"]                       # he heats up
    for i, s in enumerate(up):
        t = 16.02 + i * 0.098
        b.clar(t, s, 0.075, 0.30 + 0.03 * i); b.put(pluck(hz(s) / 2, 0.35 + 0.03 * i, r, 0.12, 0.7), t, 0.6, -0.2, 0.2)
        b.tim(t, "A2", 0.10 + 0.035 * i, 0.4)
    b.horn(17.20, ("D3", "A3", "D4"), 0.10, 0.8)
    for i, t in enumerate((17.55, 17.80, 18.05, 18.30)):                  # tip-toe under his line
        b.put(block((820, 1040)[i % 2], 0.45, r), t, 0.40, 0.25, 0.2); b.bass(t, ("D2", "A1")[i % 2], 0.40, 0.25)
    b.horn(19.18, ("C#4", "G4", "Bb4"), 0.20, 0.55, "horn"); b.bsn(19.18, "D2", 0.14, 0.8)
    q2 = (21.35 - 19.35) / 4
    for i, s in enumerate(("D2", "F2", "A1", "D2")):                      # cool walk to the bin
        b.bass(19.35 + i * q2, s, 0.85); b.stab(19.35 + (i + 0.5) * q2, ("F4", "A4", "D5"), 0.42); b.put(snap(0.55, r), 19.35 + (i + 0.5) * q2, 0.42, 0.3, 0.3)
    for x, s, d in ((0, "D4", 0.4), (0.5, "F4", 0.4), (1, "A4", 0.4), (1.5, "G#4", 0.3), (2, "A4", 0.7)):
        b.clar(19.35 + x * q2, s, d * q2, 0.5)
    # ------------------------------------------------------------ D  everyone else (21.35 - 34.35)
    q = (25.70 - 21.35) / 9
    t0 = 21.35
    for i in range(9):                                            # prim and proper
        ch = (("F2", ("A4", "C5", "F5")), ("C2", ("G4", "C5", "E5")), ("D2", ("F4", "A4", "D5")), ("C2", ("E4", "G4", "Bb4")))[(i // 2) % 4]
        b.bass(t0 + i * q, ch[0], 0.7); b.stab(t0 + (i + 0.5) * q, ch[1], 0.36); b.put(brush(0.55, r), t0 + (i + 0.5) * q, 0.36, 0.2, 0.2)
    for x, s in ((0, "A5"), (0.5, "C6"), (1, "F6"), (1.5, "C6"), (2, "E6"), (2.5, "C6"), (3, "G5"), (4, "F5"), (4.5, "A5"), (5, "D6"), (5.5, "A5"), (6, "Bb5"), (6.5, "G5"), (7, "E5"), (8, "C6")):
        b.vb(t0 + x * q, m2(s, -12), 0.42, 0.8); b.gl(t0 + x * q, s, 0.30)
    for a, s in ((24.35, "C7"), (24.75, "E7"), (25.20, "G7")):
        b.gl(a, s, 0.42)
    q = (28.00 - 25.70) / 4                                       # theirs: proud brass
    for i, (s, ch) in enumerate((("Bb1", ("D4", "F4", "Bb4")), ("Bb1", ("D4", "F4", "Bb4")), ("C2", ("E4", "G4", "C5")), ("F2", ("F4", "A4", "C5", "F5")))):
        b.tuba(25.70 + i * q, s, 0.30, 0.6); b.bass(25.70 + i * q, s, 0.7); b.horn(25.70 + i * q, ch, 0.22 if i < 3 else 0.42, 0.55, "horn"); b.sn(25.70 + (i + 0.5) * q, 0.25); b.sn(25.70 + (i + 0.75) * q, 0.30)
    b.gl(27.24, "F6", 0.55); b.gl(27.24, "C7", 0.45)
    for i, (s, d) in enumerate((("A4", 0.20), ("G4", 0.20), ("F4", 0.20), ("E4", 0.20))):      # his: climbs down the stairs
        b.clar(28.10 + i * 0.24, s, d, 0.5); b.bass(28.10 + i * 0.24, ("F2", "E2", "D2", "C2")[i], 0.55, 0.3)
    b.put(brass(hz("Bb3"), 0.22, 0.55, r, "horn"), 29.10, 0.22, 0.0, 0.4); b.put(brass(hz("A3"), 0.42, 0.55, r, "horn", fall=-2.2), 29.36, 0.24, 0.0, 0.4)
    q = (32.35 - 29.75) / 6                                       # nyah nyah
    for i in range(6):
        b.tuba(29.75 + i * q, ("F2", "C2")[i % 2], 0.2, 0.65); b.stab(29.75 + (i + 0.5) * q, ("A4", "C5", "F5") if i < 4 else ("Bb4", "C5", "E5"), 0.45); b.sn(29.75 + (i + 0.5) * q, 0.22)
    for x, s, d in ((0, "G5", 0.4), (0.5, "G5", 0.4), (1, "E5", 0.8), (2, "A5", 0.4), (2.5, "G5", 0.4), (3, "E5", 0.8), (4, "F5", 0.35), (4.5, "G5", 0.35), (5, "E5", 0.35), (5.5, "C5", 0.3)):
        b.clar(29.75 + x * q, m2(s, -12), d * q, 0.6); b.vb(29.75 + x * q, m2(s, -12), 0.35, 0.5)
    for t, s, d in ((32.42, "D4", 0.40), (32.88, "C4", 0.40), (33.34, "Bb3", 0.40), (33.80, "A3", 0.50)):   # left alone
        b.clar(t, s, d, 0.42); b.bass(t, m2(s, -24), 0.5, 0.6)
    # ------------------------------------------------------------ E  takeoff day (34.35 - 46.25)
    b.put(pad([hz(s) for s in ("D2", "A2", "D3", "F3")], L(34.35, 3.4), 0.6, r, 0.5, 0.5, 700, trem=lambda t: 0.8 + 0.2 * np.sin(TAU * 8 * t)), 34.35, 0.24, 0, 0.5)
    b.sw(34.2, 34.62, 0.4)
    q = (42.25 - 34.35) / 16
    for i in range(16):
        t = 34.35 + i * q
        base = "D2" if t < 38.75 else "Eb2" if t < 40.3 else "E2"
        for j in range(2):
            b.bass(t + j * q / 2, base if (i * 2 + j) % 8 not in (3, 7) else m2(base, 3 if (i * 2 + j) % 8 == 3 else -1), 0.62 if j == 0 else 0.42, 0.25)
        for j in range(4):
            b.put(tick(0.30 + 0.12 * (j == 2), r), t + j * q / 4, 0.26, 0.35, 0.05)
        if i % 2:
            b.put(block(900 + 60 * (i // 4), 0.38, r), t, 0.4, -0.3, 0.2)
    for t, s, d in ((34.5, "A4", 0.35), (34.9, "D5", 0.6), (36.05, "F4", 0.3), (36.35, "E4", 0.3), (36.65, "D4", 0.45)):
        b.clar(t, s, d, 0.42)
    b.sw(37.0, 37.92, 0.6)
    b.horn(37.97, ("D3", "Ab3"), 0.35, 0.5, "horn"); b.bsn(37.97, "D2", 0.30, 0.8)            # uh-oh
    b.horn(39.60, ("Eb3", "A3"), 0.25, 0.42, "horn"); b.horn(41.05, ("E3", "Bb3"), 0.45, 0.5, "horn")
    b.put(pad([hz(s) for s in ("E3", "Bb3", "D4")], L(41.1, 1.1), 0.5, r, 0.5, 0.2, 1100, trem=lambda t: 0.7 + 0.3 * np.sin(TAU * 11 * t)), 41.1, 0.22, 0, 0.4)
    q = (46.25 - 42.25) / 8                                       # the boss is delighted
    for i in range(8):
        s, ch = (("F2", ("A4", "C5", "F5")), ("C2", ("Bb4", "C5", "E5")))[(i // 2) % 2]
        b.tuba(42.25 + i * q, s if i % 2 == 0 else m2(s, 7 if s == "C2" else -5), 0.2, 0.6); b.stab(42.25 + (i + 0.5) * q, ch, 0.42); b.put(brush(0.6, r), 42.25 + (i + 0.5) * q, 0.4, 0.2, 0.2)
    for x, s, d in ((0, "C5", 0.4), (0.5, "F5", 0.4), (1, "A5", 0.4), (1.5, "F5", 0.4), (2, "C6", 0.8)):
        b.clar(42.25 + x * q, m2(s, -12), d * q, 0.55); b.gl(42.25 + x * q, s, 0.35)
    # ------------------------------------------------------------ F  the wave (46.25 - 52.15)
    q = (52.15 - 46.25) / 12
    b.put(pad([hz(s) for s in ("D2", "A2", "F3", "G#3")], L(46.25, 5.4), 0.7, r, 0.8, 0.4, 900, trem=lambda t: 0.75 + 0.25 * np.sin(TAU * 9 * t)), 46.25, 0.28, 0, 0.4)
    for i in range(12):
        t = 46.25 + i * q
        b.tim(t, ("D2", "D2", "A2", "D2")[i % 4], 0.50 + 0.03 * i, 0.9); b.bass(t, ("D2", "D2", "Eb2", "D2")[i % 4], 0.8); b.bass(t + q / 2, ("A1", "D2", "D2", "C#2")[i % 4], 0.6)
        b.sn(t + q / 2, 0.28 + 0.02 * i); b.sn(t + 0.75 * q, 0.18 + 0.015 * i)
    for t, ch, v in ((49.16, ("D3", "G#3", "D4"), 0.8), (50.86, ("Eb3", "A3", "Eb4"), 0.85), (51.74, ("E3", "Bb3", "E4"), 0.95)):
        b.horn(t, ch, 0.42, v); b.tim(t, "D2", 1.0); b.put(cymbal(0.7, r, 1.6), t, 0.16, 0.2, 0.3)
    b.sw(48.4, 49.14, 0.7); b.sw(50.3, 50.84, 0.7)
    # ------------------------------------------------------------ G  gentle swirls (52.15 - 57.25)
    b.horn(52.42, ("A2", "E3", "A3"), 0.18, 0.8); b.tim(52.42, "A2", 0.9, 0.9); b.put(snap(0.6, r), 52.80, 0.5, 0, 0.4)
    b.put(pad([hz(s) for s in ("D3", "A3", "F#4", "A4", "E5")], L(53.10, 3.7), 0.6, r, 0.5, 0.6, 2200), 53.10, 0.30, 0, 0.8)
    q = 0.51 / 2
    for i in range(16):
        ch = ("D5", "F#5", "A5", "D6", "E6", "D6", "A5", "F#5") if i < 8 else ("D5", "G5", "B5", "D6", "G6", "D6", "B5", "G5")
        t = 53.15 + i * q
        b.mb(t, ch[i % 8], 0.55, -0.4 + 0.1 * (i % 8)); b.mb(t + q / 2, m2(ch[(i + 2) % 8], 12), 0.22, 0.4 - 0.1 * (i % 8))
        if i % 4 == 0:
            b.vb(t, ("D4", "A4", "G4", "B4")[i // 4], 0.6, 1.6); b.bass(t, ("D2", "D2", "G1", "G2")[i // 4], 0.6, 1.2)
    b.put(triangle(0.5, r), 53.15, 0.5, 0.4, 0.5); b.put(triangle(0.4, r), 55.20, 0.5, -0.4, 0.5)
    # ------------------------------------------------------------ H  the smooth one lets go (57.25 - end)
    q = (62.62 - 57.25) / 11
    for i in range(11):
        t = 57.25 + i * q
        b.tim(t, ("D2", "D2", "F2", "D2", "G2", "A2")[i % 6], 0.62 + 0.03 * i, 0.9); b.bass(t, ("D2", "D2", "F2", "D2", "G2", "A2")[i % 6], 0.85); b.bass(t + q / 2, ("D2", "A1")[i % 2], 0.6)
        b.sn(t + q / 2, 0.32 + 0.02 * i); b.sn(t + 0.75 * q, 0.2 + 0.02 * i); b.sn(t + 0.25 * q, 0.10 + 0.02 * i)
        if i < 8:
            b.stab(t + q / 2, (("D4", "F4", "A4"), ("D4", "F4", "G#4"))[i % 2], 0.5)
    b.horn(57.28, ("D3", "A3", "D4"), 0.40, 0.85); b.horn(58.98, ("Eb3", "A3", "Eb4"), 0.40, 0.95); b.put(cymbal(0.7, r, 1.4), 58.98, 0.16, 0.2, 0.3)
    for t, v in snare_roll(61.45, 62.62, 0.06, 0.34, r, 24):
        b.sn(t, v)
    b.sw(61.6, 62.74, 0.8)
    b.horn(62.78, ("D2", "D3", "A3", "D4", "F4"), 1.0, 1.0); b.tim(62.78, "D2", 1.0, 1.4); b.put(cymbal(0.9, r, 1.6), 62.78, 0.22, 0, 0.4)
    ir = make_ir(0.75, 5, pre=0.010, hf=1.1)
    out = b.dry + 0.9 * convolve_st(b.wet, ir)[:, :N]
    return hp(out, 38)


def m2(s, k):
    """note name (or midi) shifted by k semitones, as midi"""
    return (n(s) if isinstance(s, str) else s) + k


if __name__ == "__main__":
    import time
    a = time.time()
    x = score()
    x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated")
    write_wav("/home/claude/jet/audio/music.wav", x, 24)
    print("music", round(time.time() - a, 1), "s", integrated(x))
