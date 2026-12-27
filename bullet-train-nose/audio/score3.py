"""Sneaky plucked cartoon score with a koto and taiko drums, written to the train film's pictures. Every section lands on its cut,
so a new recording only stretches the beats. The last run leads into the first note, so the short can loop."""
import math, sys

import numpy as np

sys.path[:0] = ["/home/claude/jet/audio", "/home/claude/jet/train"]
from dsp import *
from instruments import *
from instruments import _env
import plan

END = plan.END
N = ns(END + 1.5)
P = {"C": 0, "C#": 1, "Db": 1, "D": 2, "Eb": 3, "D#": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
c = {s.id: s.t0 for s in plan.ORDER}                      # start of every picture
W = lambda l, w: plan.WT[l][w][1]                         # start of a spoken word


def n(s): return P[s[:-1]] + 12 * (int(s[-1]) + 1) if isinstance(s, str) else s
def m2(s, k): return n(s) + k
def hz(s): return m2f(n(s))


def reed(f, dur, vel=0.6, r=None, low=False, rel=0.05, bend=0.0):
    """Clarinet / bassoon: odd partials, soft tongue, a little breath."""
    r = r or rng(0); m = ns(dur + rel); t = np.arange(m) / SR; env = _env(m, 0.016, ns(dur), rel, 1.2) * (0.85 + 0.15 * np.exp(-t / 0.10))
    cents = -30 * np.exp(-t / 0.018) + 6 * np.clip((t - 0.16) / 0.2, 0, 1) * np.sin(TAU * 5.3 * t) + bend * np.clip(t / max(dur, 1e-3), 0, 1) ** 1.5; ph = phase(f * 2 ** (cents / 1200)); y = np.zeros(m)
    for k in range(1, int(min(17, 6500 / f)) + 1):
        a = (1.0 if k % 2 else (0.42 if low else 0.10)) / k ** (1.05 if low else 1.25); fk = k * f; a *= 1 + (1.4 if low else 0.5) * math.exp(-((fk - (480 if low else 1500)) / (170 if low else 700)) ** 2); y += a * np.sin(k * ph + 0.3 * k)
    y += bp(r.standard_normal(m), 1200, 6000, 1) * 0.020; return y * env * vel


def block(f=900, vel=0.6, r=None):
    """Temple block."""
    t = tt(0.16); y = modal(0.16, [(f, 1, 0.022), (f * 1.83, 0.45, 0.012), (f * 2.9, 0.15, 0.006)], r) + hp((r or rng(0)).standard_normal(len(t)), 2500) * np.exp(-t / 0.001) * 0.2; return fades(y * vel, 0.0004, 0.02)


def snap(vel=0.5, r=None):
    """Finger snap."""
    r = r or rng(0); t = tt(0.14); y = bp(r.standard_normal(len(t)), 1500, 5200, 2) * (np.exp(-t / 0.010) + 0.6 * np.exp(-((t - 0.011) / 0.004) ** 2)) + 0.25 * bp(r.standard_normal(len(t)), 700, 1500, 1) * np.exp(-t / 0.03); return fades(y * vel, 0.0005, 0.03)


def tick(vel=0.4, r=None, dur=0.05):
    r = r or rng(0); t = tt(dur); return fades(hp(r.standard_normal(len(t)), 7500) * np.exp(-t / (dur * 0.28)) * vel * 0.6, 0.0005, 0.01)


def taiko(vel=0.8, r=None, f=64.0, dur=0.9):
    """Big Japanese drum: a falling boom, the skin's slap and a wooden click."""
    r = r or rng(0); t = tt(dur); y = np.sin(phase(f * (1 + 0.9 * np.exp(-t / 0.030)))) * np.exp(-t / 0.26) + 0.45 * np.sin(phase(f * 1.59 * (1 + 0.5 * np.exp(-t / 0.02)))) * np.exp(-t / 0.13)
    y += lp(r.standard_normal(len(t)), 700, 2) * np.exp(-t / 0.045) * 1.2 + bp(r.standard_normal(len(t)), 900, 3800, 1) * np.exp(-t / 0.010) * 0.35; return fades(np.tanh(y * (0.7 + 0.9 * vel)) * vel, 0.0005, 0.08)


class Band:
    def __init__(self): self.dry = np.zeros((2, N)); self.wet = np.zeros((2, N)); self.r = rng(77)

    def put(self, x, t, g=1.0, p=0.0, w=0.25, off=0.0):
        x = pan(x, p) if np.ndim(x) == 1 else x; t = max(0.0, t + off + (self.r.normal(0, 0.0025) if t > 0.01 else 0)); place(self.dry, x, t, g); place(self.wet, x, t, g * w)

    # ---- players
    def bass(self, t, s, v=0.8, d=0.7): f = hz(s); self.put(pluck(f, v, self.r, d, 0.42, 0.22), t, 0.95, -0.05, 0.14); self.put(pluck(f * 2, v * 0.4, self.r, 0.25, 0.7), t, 0.35, -0.05, 0.1)

    def stab(self, t, notes, v=0.42, d=0.35):
        for i, s in enumerate(notes): self.put(pluck(hz(s), v, self.r, d, 0.62, 0.13), t, 0.55, 0.32 - 0.12 * i, 0.32, 0.004 * i)

    def koto(self, t, s, v=0.5, d=0.9, p=-0.25, wet=0.4):
        f = hz(s); self.put(pluck(f, v, self.r, d, 0.88, 0.08), t, 0.62, p, wet); self.put(pluck(f * 2.001, v * 0.3, self.r, d * 0.5, 0.9, 0.1), t, 0.30, p, wet)

    def clar(self, t, s, d, v=0.5, bend=0.0, p=0.22): self.put(reed(hz(s), d, v, self.r, bend=bend), t, 0.42, p, 0.30)
    def bsn(self, t, s, d, v=0.6, bend=0.0): self.put(reed(hz(s), d, v, self.r, low=True, bend=bend), t, 0.50, -0.22, 0.25)
    def flute(self, t, s, d, v=0.5, p=0.15): self.put(fife(hz(s), d, v, self.r, 0.09), t, 0.26, p, 0.55)
    def gl(self, t, s, v=0.45, p=0.35): self.put(glock(hz(s), v, self.r, 1.1), t, 0.26, p, 0.45)
    def vb(self, t, s, v=0.5, d=1.2, p=0.15): self.put(vibes(hz(s), v, self.r, d), t, 0.42, p, 0.40)
    def mb(self, t, s, v=0.5, p=-0.2): self.put(musicbox(hz(s), v, self.r, 1.5), t, 0.40, p, 0.55)
    def tuba(self, t, s, d=0.28, v=0.6, fall=0.0): self.put(brass(hz(s), d, v, self.r, "tuba", fall=fall), t, 0.24, -0.1, 0.2)

    def horn(self, t, notes, d=0.3, v=0.6, kind="stab", fall=0.0):
        for i, s in enumerate(notes): self.put(brass(hz(s), d, v, self.r, kind, fall=fall), t, 0.13, -0.25 + 0.2 * i, 0.4)

    def sn(self, t, v): self.put(snare(v, self.r), t, 0.22, 0.05, 0.25)
    def tim(self, t, s, v=0.8, d=1.8): self.put(timpani(hz(s), v, self.r, d), t, 0.42, -0.12, 0.35)
    def tk(self, t, v=0.8, f=64.0, p=0.0): self.put(taiko(v, self.r, f), t, 0.55, p, 0.30)
    def cy(self, t, v=0.7, d=1.6, g=0.18): self.put(cymbal(v, self.r, d), t, g, 0.1, 0.35)
    def bl(self, t, f=900, v=0.5, p=0.2): self.put(block(f, v, self.r), t, 0.45, p, 0.25)
    def br(self, t, v=0.6): self.put(brush(v, self.r), t, 0.38, 0.2, 0.2)
    def sp(self, t, v=0.55): self.put(snap(v, self.r), t, 0.42, 0.3, 0.3)

    def sw(self, a, e, v=0.4):
        """Cymbal swell that peaks at e."""
        m = ns(e - a); x = hp(colored(m, self.r, 0.3), 3500) * (np.arange(m) / m) ** 2.6 * v * 0.12; x = widen(x, self.r); place(self.dry, x, a, 1.0); place(self.wet, x, a, 0.3)

    def gliss(self, t, notes, step, v=0.4, p0=-0.5, p1=0.5):
        for i, s in enumerate(notes): self.koto(t + i * step, s, v * (0.75 + 0.25 * i / max(1, len(notes) - 1)), 1.1, p0 + (p1 - p0) * i / max(1, len(notes) - 1), 0.5)

    def groove(self, t0, q, k, v=0.30):
        for i in range(int(k * 2)): self.put(tick(v * (1.0 if i % 2 else 0.55), self.r), t0 + i * q / 2, 0.30, 0.4, 0.05)


def score():
    b = Band(); r = b.r; up = lambda s, k=12: m2(s, k)
    # ------------------------------------------------------------ A  the nose goes on (01-03)
    T0, T1 = 0.0, c["04"]; q = (T1 - T0) / 8
    for i, s in enumerate(("D2", "A1", "D2", "C2", "Bb1", "A1", "G1", "A1")):
        b.bass(i * q, s, 0.88); b.stab((i + 0.5) * q, (("F4", "A4"), ("F4", "A4", "D5"), ("Eb4", "G4", "Bb4"), ("E4", "G4", "C#5"))[(0, 1, 0, 1, 2, 1, 2, 3)[i]], 0.44)
        if i % 2: b.sp(i * q)
    for x, s, d in ((0, "D5", .45), (.5, "Eb5", .4), (1, "D5", .4), (1.5, "A4", .45), (2, "Bb4", .4), (2.5, "D5", .4), (3, "G5", .45), (3.5, "A5", .8), (4.5, "G5", .4), (5, "Eb5", .4), (5.5, "D5", .4), (6, "Bb4", .4), (6.5, "C5", .4), (7, "C#5", .45), (7.5, "E5", .4)):
        b.koto(x * q, s, 0.62, 0.8); b.clar(x * q, m2(s, -12), d * q, 0.50)
        if x in (0, 3.5, 7.5): b.gl(x * q, up(s), 0.40)
    b.groove(0, q, 8); b.tk(0.0, 0.70)
    # ------------------------------------------------------------ B  the boss sees it (04-05)
    t0 = c["04"]; stop = t0 + 0.50
    for k, s in enumerate(("D2", "C#2")): b.tuba(t0 + 0.25 * k, s, 0.20, 0.8); b.bass(t0 + 0.25 * k, s, 0.8, 0.4); b.tk(t0 + 0.25 * k, 0.42)
    b.horn(stop, ("D4", "G#4"), 0.18, 0.62); b.bl(stop, 1150, 0.7); b.gl(stop + 0.42, "A6", 0.42); b.bl(stop + 0.62, 840, 0.35); b.bl(stop + 0.78, 840, 0.35)
    t0, t1 = c["05"], c["06"]; run = ("D4", "Eb4", "E4", "F4", "F#4", "G4", "G#4", "A4", "Bb4", "B4", "C5", "C#5"); h = (t1 - 0.06 - t0) / len(run)      # he heats up
    for i, s in enumerate(run):
        t = t0 + i * h; b.clar(t, s, h * 0.8, 0.30 + 0.03 * i); b.put(pluck(hz(s) / 2, 0.35 + 0.03 * i, r, 0.12, 0.7), t, 0.6, -0.2, 0.2); b.tim(t, "A2", 0.10 + 0.035 * i, 0.4); b.put(pluck(hz(s), 0.2 + 0.03 * i, r, 0.1, 0.8), t + h / 2, 0.45, 0.2, 0.2)
    b.horn(t1 - 0.05, ("D3", "A3", "D4"), 0.12, 0.85); b.tk(t1 - 0.05, 0.75)
    # ------------------------------------------------------------ C  "Is that a TRAIN or PINOCCHIO?" (06-07)
    for i, t in enumerate((W(2, 0), W(2, 2), W(2, 3), W(2, 4))): b.bl(t + 0.02, (820, 1040)[i % 2], 0.40); b.bass(t + 0.02, ("D2", "A1")[i % 2], 0.40, 0.25)
    b.gliss(W(2, 5) + 0.09, ("D4", "Eb4", "G4", "A4", "Bb4", "D5", "Eb5", "G5", "A5"), 0.040, 0.34)                                          # the puppet's nose shoots out
    t = c["08"] - 0.40; b.horn(t, ("C#4", "G4", "Bb4"), 0.12, 0.55, "horn"); b.horn(t + 0.20, ("C4", "F#4", "A4"), 0.18, 0.55, "horn", fall=-2.0); b.bsn(t, "D2", 0.12, 0.8)
    # ------------------------------------------------------------ D  the fastest train in the world (08-10)
    t0, t1 = c["08"], c["10"]; q = (t1 - t0) / 7
    for i, (a, ch) in enumerate((("F2", ("A4", "C5", "F5")), ("C2", ("A4", "C5", "F5")), ("Bb1", ("Bb4", "D5", "F5")), ("F2", ("Bb4", "D5", "F5")), ("G2", ("Bb4", "D5", "G5")), ("D2", ("Bb4", "D5", "G5")), ("C2", ("Bb4", "C5", "E5")))):
        t = t0 + i * q; b.bass(t, a, 0.85); b.stab(t + 0.5 * q, ch, 0.40); b.br(t + 0.5 * q, 0.6)
        for j in range(4): b.put(pluck(hz(ch[(0, 1, 2, 1)[j]]) * (2 if i >= 3 else 1), 0.30, r, 0.22, 0.8, 0.1), t + j * q / 4, 0.40, -0.35 + 0.12 * j, 0.3)
        if i >= 3: b.tk(t, 0.45 + 0.08 * (i - 3), 70); b.sn(t + 0.5 * q, 0.20)
    b.groove(t0, q, 7, 0.26)
    for x, s, d in ((0, "C5", .9), (1, "F5", .9), (2, "A5", .9), (3, "G5", .45), (3.5, "A5", .45), (4, "Bb5", .9), (5, "A5", .45), (5.5, "G5", .45), (6, "C6", .9)): b.vb(t0 + x * q, s, 0.5); b.clar(t0 + x * q, m2(s, -12), d * q * 0.9, 0.45)
    t0, t1 = c["10"], c["11"]; b.sw(t0 - 0.9, t0, 0.7)                                                # the mountains of Japan
    b.tk(t0, 0.95, 58); b.cy(t0, 0.7); b.put(pad([hz(s) for s in ("F2", "C3", "A3", "C4", "F4")], t1 - t0 + 0.1, 0.6, r, 0.12, 0.5, 1700), t0, 0.26, 0, 0.6); b.bass(t0, "F2", 0.8, 1.2)
    b.gliss(t0, ("F4", "G4", "A4", "C5", "D5", "F5", "G5", "A5", "C6", "D6", "F6"), 0.045, 0.44)
    for x, s, d in ((0.10, "C5", .30), (0.42, "D5", .14), (0.58, "F5", .52), (1.12, "D5", .14), (1.28, "C5", .40)): b.flute(t0 + x * (t1 - t0) / 1.72, s, d, 0.62); b.gl(t0 + x * (t1 - t0) / 1.72, up(s), 0.22)
    b.tk(t0 + 0.86, 0.5, 70, -0.3); b.tk(t0 + 1.08, 0.4, 82, 0.3); b.tk(t0 + 1.29, 0.6, 70)
    # ------------------------------------------------------------ D2  beating the plane (11-12)
    t0, t1 = c["11"], c["13"]; q = (t1 - t0) / 6; hit = c["12"] + 0.41 * (c["13"] - c["12"])
    for i, s in enumerate(("D2", "D2", "E2", "F2", "G2", "A2")):
        t = t0 + i * q; b.bass(t, s, 0.85, 0.35)
        for j in (0, 0.5, 0.75): b.sn(t + j * q, (0.30, 0.18, 0.22)[int(j * 2 + (j > 0.6))]); b.put(pluck(hz(m2(s, 24)), 0.34, r, 0.15, 0.75), t + j * q, 0.5, 0.25, 0.25)
        b.tk(t, 0.50 + 0.05 * i, 72)
    for x, s in ((0, "A4"), (.5, "D5"), (1, "E5"), (1.5, "F5"), (2, "G5"), (2.5, "A5"), (3, "Bb5")): b.clar(t0 + x * q, m2(s, -12), q * 0.42, 0.52); b.koto(t0 + x * q, s, 0.5, 0.5)
    b.horn(hit, ("F4", "A4", "D5"), 0.30, 0.55, "horn"); b.cy(hit, 0.5, 1.0, 0.12)
    for i, s in enumerate(("A5", "D6", "F6", "A6")): b.gl(t0 + (4.6 + 0.25 * i) * q, s, 0.42, -0.3 + 0.2 * i)
    # ------------------------------------------------------------ E  the nose ate the front seats (13-16)
    t0, t1 = c["13"], c["14b"]; q = (t1 - t0) / 6; pop = t0 + 1.52
    for i, (s, ch) in enumerate((("D2", ("F4", "A4", "D5")), ("A1", ("E4", "G4", "C#5")), ("D2", ("F4", "A4", "D5")), ("F2", ("A4", "C5", "F5")), ("G2", ("Bb4", "D5", "G5")), ("A2", ("A4", "C#5", "E5")))):
        t = t0 + i * q
        if abs(t - pop) > 0.2: b.bass(t, s, 0.7); b.stab(t + 0.5 * q, ch, 0.36); b.br(t + 0.5 * q, 0.45)
    for x, s, d in ((0, "A5", .4), (.5, "Bb5", .4), (1, "A5", .4), (1.5, "F5", .4), (2, "D5", .4), (2.5, "E5", .4), (3, "F5", .5), (4, "G5", .4), (4.5, "F5", .4), (5, "E5", .4), (5.5, "C#5", .4)):
        t = t0 + x * q
        if not pop - 0.15 < t < pop + 0.22: b.clar(t, m2(s, -12), d * q, 0.5); b.vb(t, s, 0.32, 0.5)
    b.gl(pop + 0.12, "D7", 0.4)
    t0, t1 = c["14b"], c["15"]; k = 0                                                               # om, nom, nom
    while t0 + (k + 0.5) / 3.55 < t0 + 1.45:
        t = t0 + (k + 0.5) / 3.55; b.tuba(t, ("D2", "D2", "Eb2", "E2", "F2")[k % 5], 0.13, 0.85); b.stab(t, (("F4", "G#4"), ("F4", "A4"), ("G4", "Bb4"), ("G4", "B4"), ("A4", "C5"))[k % 5], 0.45); b.bl(t, 620 + 60 * k, 0.5); b.sn(t, 0.22); k += 1
    b.bsn(t1 - 0.22, "D2", 0.16, 0.8)
    t0, t1 = c["15"], c["17a"]; q = (t1 - t0) / 5                                                     # not a single inch
    for i, s in enumerate(("D2", "F2", "A1", "C2", "D2")):
        if i < 4: b.bass(t0 + i * q, s, 0.85); b.stab(t0 + (i + 0.5) * q, ("F4", "A4", "D5") if i != 2 else ("E4", "G4", "C#5"), 0.42); b.sp(t0 + (i + 0.5) * q)
    for x, s, d in ((0, "D4", .4), (.5, "F4", .4), (1, "A4", .4), (1.5, "G#4", .3), (2, "A4", .8), (3, "D5", .4), (3.5, "C5", .4)): b.clar(t0 + x * q, s, d * q, 0.5); b.koto(t0 + x * q, up(s), 0.38, 0.5)
    t = c["16"] + 0.92; b.horn(t, ("D3", "G#3"), 0.10, 0.6); b.bl(t, 520, 0.8); b.gl(t + 0.12, "D6", 0.45)
    # ------------------------------------------------------------ F  everyone else's: short, round, proper (17-18)
    t0, t1 = c["17a"], c["19"]; q = (t1 - t0) / 8
    for i in range(8): ch = (("F2", ("A4", "C5", "F5")), ("C2", ("G4", "C5", "E5")), ("D2", ("F4", "A4", "D5")), ("C2", ("E4", "G4", "Bb4")))[(i // 2) % 4]; b.bass(t0 + i * q, ch[0], 0.7); b.stab(t0 + (i + 0.5) * q, ch[1], 0.36); b.br(t0 + (i + 0.5) * q, 0.55)
    for x, s in ((0, "A5"), (.5, "C6"), (1, "F6"), (1.5, "C6"), (2, "E6"), (2.5, "C6"), (3, "G5"), (4, "F5"), (4.5, "A5"), (5, "D6"), (5.5, "A5"), (6, "Bb5"), (6.5, "G5"), (7, "E5"), (7.5, "C6")): b.vb(t0 + x * q, m2(s, -12), 0.42, 0.8); b.gl(t0 + x * q, s, 0.30)
    for a, s in ((c["17b"] + 0.30, "C7"), (c["17b"] + 0.75, "E7"), (c["17b"] + 1.18, "G7"), (c["18"] + 0.74, "E7"), (c["18"] + 0.98, "G7")): b.gl(a, s, 0.42)
    # ------------------------------------------------------------ G  the platform (19-21)
    t0, t1 = c["19"], c["20"]; q = (t1 - t0) / 4                                                     # theirs: proud brass
    for i, (s, ch) in enumerate((("Bb1", ("D4", "F4", "Bb4")), ("Bb1", ("D4", "F4", "Bb4")), ("C2", ("E4", "G4", "C5")), ("F2", ("F4", "A4", "C5", "F5")))): t = t0 + i * q; b.tuba(t, s, 0.28, 0.6); b.bass(t, s, 0.7); b.horn(t, ch, 0.20 if i < 3 else 0.36, 0.55, "horn"); b.sn(t + 0.5 * q, 0.25); b.sn(t + 0.75 * q, 0.30)
    t0 = c["20"]
    for i, s in enumerate(("A4", "G4", "F4")): b.clar(t0 + 0.12 * i, s, 0.10, 0.5); b.bass(t0 + 0.12 * i, ("F2", "E2", "D2")[i], 0.5, 0.25)
    b.tuba(t0 + 0.42, "D2", 0.14, 0.9); b.tk(t0 + 0.42, 0.6, 70)                                      # the door shuts
    t = W(8, 7); g = (c["21"] - t) / 3
    for i, s in enumerate(("Bb3", "A3", "Ab3")): b.put(brass(hz(s), g * (0.75 if i < 2 else 1.05), 0.55, r, "horn", fall=0 if i < 2 else -2.5), t + i * g, 0.24, 0.0, 0.4)
    t0, t1 = c["21"], c["22a"]                                                                       # gone, and the suitcases tumble
    for i, s in enumerate(("D6", "Bb5", "A5", "G5", "Eb5", "D5", "Bb4", "A4", "G4", "Eb4", "D4")): b.vb(t0 + 0.20 + 0.068 * i, s, 0.50, 0.4, 0.5 - 0.09 * i); b.bl(t0 + 0.20 + 0.068 * i, 1300 - 70 * i, 0.30, 0.5 - 0.09 * i)
    b.tk(t0 + 0.06, 0.5, 60); b.tuba(t1 - 0.12, "D2", 0.12, 0.8)
    # ------------------------------------------------------------ H  the whole country laughs (22-23)
    t0, t1 = c["22a"], c["23a"]; q = (t1 - t0) / 6
    for i in range(6): b.tuba(t0 + i * q, ("F2", "C2")[i % 2], 0.2, 0.65); b.stab(t0 + (i + 0.5) * q, ("A4", "C5", "F5") if i < 4 else ("Bb4", "C5", "E5"), 0.45); b.sn(t0 + (i + 0.5) * q, 0.22)
    for x, s, d in ((0, "G5", .4), (.5, "G5", .4), (1, "E5", .8), (2, "A5", .4), (2.5, "G5", .4), (3, "E5", .8), (4, "F5", .35), (4.5, "G5", .35), (5, "E5", .35), (5.5, "C5", .3)): b.clar(t0 + x * q, m2(s, -12), d * q, 0.6); b.koto(t0 + x * q, s, 0.40, 0.4)
    for k, d in enumerate((0.05, 0.17, 0.29)): b.gl(c["22b"] + d, ("C6", "E6", "G6")[k], 0.45, -0.4 + 0.4 * k)
    t0 = c["23a"]; b.sw(t0 - 0.5, t0 + 0.05, 0.4)
    for t, s, d in ((t0 + 0.10, "D5", .34), (t0 + 0.50, "C5", .30), (c["23b"] + 0.02, "Bb4", .36), (c["23b"] + 0.46, "A4", .60)): b.clar(t, m2(s, -12), d, 0.45); b.bass(t, m2(s, -36), 0.55, 0.7); b.koto(t, s, 0.32, 1.0)
    b.gl(c["24"] + 0.20, "A6", 0.50); b.gl(c["24"] + 0.31, "D7", 0.42); b.stab(c["24"] + 0.62, ("F4", "A4", "D5"), 0.42); b.bass(c["24"] + 0.62, "D2", 0.6, 0.3)
    # ------------------------------------------------------------ I  the first tunnel (25-26)
    t0, t1 = c["25"], c["27"]; q = (t1 - t0) / 8
    b.put(pad([hz(s) for s in ("D2", "A2", "D3", "Eb3")], t1 - t0 - 0.05, 0.62, r, 0.5, 0.25, 760, trem=lambda t: 0.8 + 0.2 * np.sin(TAU * 8 * t)), t0, 0.26, 0, 0.5)
    for i in range(8):
        t = t0 + i * q; s = ("D2", "D2", "Eb2", "D2", "D2", "D2", "Eb2", "E2")[i]
        for j in range(2): b.bass(t + j * q / 2, s, 0.62 if j == 0 else 0.42, 0.25)
        for j in range(4): b.put(tick(0.30 + 0.12 * (j == 2), r), t + j * q / 4, 0.26, 0.35, 0.05)
        if i % 2: b.bl(t, 900 + 60 * (i // 2), 0.38, -0.3)
        b.tk(t, 0.28 + 0.05 * i, 60)
    for x, s, d in ((0.3, "A4", .35), (1, "Bb4", .3), (1.5, "A4", .8), (3.5, "D5", .3), (4, "Eb5", .9), (5.5, "D5", .3), (6, "G#4", 1.2)): b.clar(t0 + x * q, s, d * q, 0.40); b.koto(t0 + x * q, s, 0.38, 0.9)
    b.sw(c["26"] + 0.2, t1 - 0.03, 0.6); b.horn(W(11, 6), ("D3", "Ab3"), 0.30, 0.42, "horn")
    # ------------------------------------------------------------ J  not a sound (27-29)
    t0, t1 = c["27"], c["30"]; b.put(pad([hz(s) for s in ("D3", "A3", "E4")], t1 - t0 - 0.1, 0.42, r, 0.35, 0.5, 1300), t0, 0.14, 0, 0.7)
    for x, s in ((0.10, "A5"), (0.62, "D6"), (1.14, "E6"), (2.06, "A5"), (2.58, "D6"), (3.32, "E5"), (3.84, "A5")): b.mb(t0 + x * (t1 - t0) / 4.65, s, 0.36, -0.3 + 0.12 * (x * 2 % 5))
    # ------------------------------------------------------------ K  the boss has a party (30-32)
    t0, t1 = c["30"], c["33"]; q = (t1 - t0) / 11
    for i in range(11):
        s, ch = (("F2", ("A4", "C5", "F5")), ("C2", ("Bb4", "C5", "E5")))[(i // 2) % 2]; t = t0 + i * q
        if i < 10: b.tuba(t, s if i % 2 == 0 else m2(s, 7 if s == "C2" else -5), 0.2, 0.62); b.stab(t + 0.5 * q, ch, 0.42); b.br(t + 0.5 * q, 0.6); b.sn(t + 0.5 * q, 0.14)
    for x, s, d in ((0, "C5", .4), (.5, "F5", .4), (1, "A5", .4), (1.5, "F5", .4), (2, "C6", .8), (3, "A5", .4), (3.5, "Bb5", .4), (4, "C6", .4), (4.5, "Bb5", .4), (5, "G5", .4), (5.5, "E5", .4), (6, "F5", .4), (6.5, "G5", .4), (7, "A5", .4), (7.5, "F5", .4), (8, "G5", .4), (8.5, "E5", .4), (9, "F5", .8)): b.clar(t0 + x * q, m2(s, -12), d * q, 0.52); b.gl(t0 + x * q, s, 0.30)
    b.horn(t0 + 10 * q, ("F4", "A4", "C5"), 0.14, 0.5, "horn"); b.bass(t0 + 10 * q, "F2", 0.8, 0.3)
    # ------------------------------------------------------------ L  the air slips past (33-34)
    t0, t1 = c["33"], c["35"]; b.put(pad([hz(s) for s in ("D3", "A3", "F#4", "A4", "E5")], t1 - t0 - 0.1, 0.62, r, 0.35, 0.5, 2200), t0, 0.32, 0, 0.8); q = (t1 - t0) / 16
    for i in range(16):
        ch = ("D5", "F#5", "A5", "D6", "E6", "D6", "A5", "F#5") if i < 8 else ("D5", "G5", "B5", "D6", "F#6", "D6", "B5", "G5"); t = t0 + i * q
        b.koto(t, ch[i % 8], 0.42, 1.1, -0.4 + 0.1 * (i % 8), 0.6); b.mb(t + q / 2, up(ch[(i + 2) % 8], 0), 0.24, 0.4 - 0.1 * (i % 8))
        if i % 4 == 0: b.vb(t, ("D4", "A4", "G4", "B4")[i // 4], 0.6, 1.4); b.bass(t, ("D2", "D2", "G1", "G2")[i // 4], 0.6, 1.0)
    for x, s, d in ((1, "A5", .5), (4, "F#5", .3), (6, "E5", .3), (8, "D5", .5), (12, "B4", .6)): b.flute(t0 + x * q, s, d, 0.42)
    # ------------------------------------------------------------ M  like a cork (35-38)
    t0, cork = c["35"], c["36"] + 0.38; q = (cork - t0) / 5; b.sw(t0 + 0.2, cork, 0.7)
    for i in range(5):
        t = t0 + i * q; b.bass(t, ("D2", "D2", "Eb2", "E2", "F2")[i], 0.85); b.tk(t, 0.60 + 0.07 * i, 60); b.sn(t + q / 2, 0.22 + 0.04 * i); b.tk(t + q / 2, 0.34 + 0.06 * i, 84, 0.3); b.tk(t + 0.75 * q, 0.30 + 0.06 * i, 84, -0.3); b.stab(t + q / 2, (("D4", "F4", "A4"), ("D4", "F4", "A4"), ("Eb4", "G4", "Bb4"), ("E4", "G4", "Bb4"), ("F4", "G#4", "B4"))[i], 0.46)
        b.horn(t, (("D3", "A3"), ("D3", "A3"), ("Eb3", "Bb3"), ("E3", "Bb3"), ("F3", "B3"))[i], 0.14, 0.50 + 0.06 * i)
    b.horn(cork, ("D2", "D3", "G#3", "D4"), 0.30, 0.95); b.tk(cork, 1.0, 54); b.cy(cork, 0.6, 1.0); b.bl(cork + 0.22, 1400, 0.5); b.bl(cork + 0.34, 1250, 0.4)
    t0, t1 = c["37"], c["39"]; b.put(pad([hz(s) for s in ("D2", "A2", "Eb3", "A3")], t1 - t0, 0.62, r, 0.6, 0.2, 950, trem=lambda t: 0.72 + 0.28 * np.sin(TAU * (7 + 2.2 * t) * t)), t0, 0.28, 0, 0.4)
    k = 14; h = (t1 - t0) / k
    for i in range(k): s = m2("D3", i // 2 * 1 + (3 if i % 2 else 0)); b.put(pluck(hz(s), 0.36 + 0.02 * i, r, 0.16, 0.75), t0 + i * h, 0.6, -0.3 + 0.6 * (i % 2), 0.25); b.tk(t0 + i * h, 0.18 + 0.022 * i, 66)
    for i, d in enumerate((0.04, 0.42, 0.80, 1.18)): b.bsn(c["38"] + d, ("D2", "Eb2", "E2", "F2")[i], 0.16, 0.75); b.tuba(c["38"] + d, ("D2", "Eb2", "E2", "F2")[i], 0.14, 0.5)
    # ------------------------------------------------------------ N  the next round train (39-44)
    t0, slam = c["39"], c["40"] + 0.17; q = (slam - t0) / 4.5; b.sw(t0 + 0.3, slam, 0.9)
    for i in range(5):
        t = t0 + i * q
        if t < slam - 0.05:
            b.tk(t, 0.75 + 0.05 * i, 58); b.bass(t, ("D2", "D2", "F2", "G2", "A2")[i], 0.9)
            for j in (0.25, 0.5, 0.75):
                if t + j * q < slam - 0.05: b.tk(t + j * q, 0.40 + 0.06 * i, 84, 0.4 * (j - 0.5) * 2); b.sn(t + j * q, 0.16 + 0.05 * i)
            b.horn(t, (("D3", "A3", "D4"), ("D3", "A3", "D4"), ("F3", "C4", "F4"), ("G3", "D4", "G4"), ("A3", "C#4", "G4"))[i], 0.16, 0.7 + 0.05 * i); b.stab(t + q / 2, ("D4", "F4", "A4"), 0.5)
    b.horn(slam, ("D2", "D3", "G#3", "D4"), 0.35, 1.0); b.tk(slam, 1.0, 50); b.cy(slam, 0.8, 1.2)
    for k, (d, s) in enumerate(((0.10, "D6"), (0.17, "F6"), (0.24, "A6"))): b.gl(c["41"] + d, s, 0.5, -0.4 + 0.4 * k); b.bl(c["41"] + d, 900 + 220 * k, 0.6, -0.4 + 0.4 * k)
    b.bass(c["41"] + 0.42, "A1", 0.9, 0.3); b.sn(c["41"] + 0.42, 0.3); b.sn(c["41"] + 0.53, 0.4)
    t0, t1 = c["42"], c["43"]; q = (t1 - t0) / 4                                                     # goes off like a cannon
    for i in range(4):
        t = t0 + i * q; b.tk(t, 1.0, 52); b.tk(t + q / 2, 0.7, 70, 0.3); b.tk(t + 0.75 * q, 0.6, 84, -0.3); b.bass(t, ("D2", "Eb2", "D2", "A1")[i], 0.9); b.sn(t + q / 2, 0.4); b.horn(t, (("D3", "A3", "D4", "F4"), ("Eb3", "Bb3", "Eb4", "G4"), ("D3", "A3", "D4", "F4"), ("C#3", "A3", "C#4", "G4"))[i], 0.26, 0.95)
    b.cy(t0, 0.8, 1.4, 0.20)
    t0, t1 = c["43"], c["44"] + 0.62                                                                 # on tiptoe, leaning in
    for i in range(7):
        t = t0 + (i + 0.25) * (t1 - t0) / 7; s = ("D3", "F3", "E3", "G3", "F3", "A3", "G#3")[i]; b.put(pluck(hz(s), 0.50, r, 0.22, 0.6, 0.15), t, 0.75, -0.25 + 0.5 * (i % 2), 0.25); b.bl(t, (760, 900)[i % 2], 0.30, -0.25 + 0.5 * (i % 2)); b.clar(t, m2(s, 12), 0.09, 0.30)
    # ------------------------------------------------------------ O  he realises (nothing), BOOM, past Mount Fuji, through the wall
    t0 = c["45"]; b.tk(t0, 1.0, 44); b.tk(t0 + 0.02, 1.0, 58, 0.2); b.horn(t0, ("D2", "D3", "A3", "D4", "F4"), 0.70, 1.0); b.tim(t0, "D2", 1.0, 1.4); b.cy(t0, 0.95, 1.8, 0.26)
    t0, hit = c["46"], c["47"] + 0.26; q = (hit - t0) / 9
    for i in range(9): b.bass(t0 + i * q, ("D2", "D3", "C3", "Bb2", "A2", "G2", "F2", "E2", "D2")[i], 0.75, 0.2); b.stab(t0 + (i + 0.5) * q, (("F4", "A4"), ("E4", "G4"), ("D4", "F4"))[i % 3], 0.45); b.sn(t0 + i * q, 0.18 + 0.03 * i); b.koto(t0 + i * q, ("D6", "C6", "Bb5", "A5", "G5", "F5", "Eb5", "D5", "C5")[i], 0.5, 0.4)
    b.tk(hit, 0.95, 60); b.cy(hit, 0.8, 0.9, 0.2); b.horn(hit, ("D3", "G#3"), 0.10, 0.8)
    e = END - hit
    for x, s in ((0.62, "A4"), (0.76, "Bb4"), (0.90, "C#5")): b.koto(hit + x * e, s, 0.55, 0.3); b.clar(hit + x * e, m2(s, -12), 0.05, 0.4)      # runs into the first note again
    ir = make_ir(0.75, 5, pre=0.010, hf=1.1); out = b.dry + 0.9 * convolve_st(b.wet, ir)[:, :N]; out = hp(out, 38); e = ns(END); tail = out[:, e:e + ns(0.9)].copy(); out[:, :tail.shape[1]] += tail * np.linspace(1, 0, tail.shape[1]) ** 1.5; return out          # what still rings at the end rings on at the start


if __name__ == "__main__":
    import time
    a = time.time(); x = score(); x = norm_to(x[:, :ns(END + 0.3)], -20.0, "integrated"); write_wav("/home/claude/jet/train/audio/music.wav", x, 24); print("music", round(time.time() - a, 1), "s", integrated(x))
