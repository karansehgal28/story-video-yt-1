# Sound for "The Flight That Disappeared" parts 1 and 2: original mystery score + synthesized SFX + mix.
# Usage: python3 flight_audio.py <1|2> [--no-voice]   (reads shorts/flight-partN/voice/{voice.wav,words.json}, writes shorts/flight-partN/audio/)
# Same standard mix as the pig war short: music ~-7 LU and SFX ~-18 LU under the voice, mix -15 LUFS, true peak <= -1.2 dBTP.
import os, sys, json
PART = int(sys.argv[1]) if len(sys.argv) > 1 else 1
TOTALS = {1: 2387, 2: 2423}               # = TOTAL1 / TOTAL2 in video/src/videos/flight/story.ts
os.environ["PW_TOTAL"] = str(TOTALS[PART])
import numpy as np
from dsp import (SR, ns, rng, lp, hp, bp, pan, st, place, dbg, integrated, read_wav, write_wav, true_peak, colored, smooth_noise, phase)
import instruments as I
import music as Mu
import sfx_gen as G
from pw_audio import limiter, duck

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SH = os.path.join(REPO, "shorts", f"flight-part{PART}")
DUR = TOTALS[PART] / 30
N = ns(DUR)
F = I.m2f
R = rng(412 + PART)
r_ = lambda: rng(int(R.integers(1 << 30)))
TAU = 2 * np.pi
WORDS = json.load(open(os.path.join(SH, "voice", "words.json")))
w = lambda i: WORDS[i]["s"]
fr = lambda f: f / 30
# shot starts as word indices (mirrors story.ts); the last shot runs to the end
CUTS = {1: [0, 14, 22, 31, 49, 64, 77, 87, 95, 109, 120, 131, 142, 154, 165, 180, 200, 211],
        2: [0, 8, 18, 34, 55, 70, 80, 107, 118, 134, 147, 167, 182, 200, 216, 235]}[PART]
def shot(i):  # 1-based
    a = 0.0 if i == 1 else round(w(CUTS[i - 1]) * 30) / 30
    b = DUR if i == len(CUTS) else round(w(CUTS[i]) * 30) / 30
    return a, b

# ================================================================ synth helpers
def engine(dur, r, level=1.0, rpm=None, inside=False, sputter=None):
    """twin piston-prop drone: firing-rate buzz + blade-pass hum + lp roar; rpm(t)->multiplier; sputter(t)->0..1 gaps"""
    n = ns(dur); t = np.arange(n) / SR
    m = np.ones(n) if rpm is None else rpm(t)
    out = np.zeros((2, n))
    for ch, det in enumerate([1.0, 1.013]):
        f0 = 38 * det * m * (1 + 0.004 * smooth_noise(n, r, 3))
        ph = phase(f0)
        y = sum((1 / k ** 1.1) * np.sin(k * ph + r.uniform(0, TAU)) for k in range(1, 14))
        y *= 0.75 + 0.25 * np.sin(phase(f0 * 0.5))
        y += 0.5 * np.sin(phase(f0 * 2.37)) * (0.6 + 0.4 * np.sin(phase(np.full(n, 1.3 * det))))
        roar = lp(colored(n, r, 1.0), 900 if not inside else 350, 2) * 1.6
        y = y * 0.35 + roar
        y = lp(y, 420 if inside else 2600, 2)
        out[ch] = y
    if sputter is not None: out *= sputter(t)[None, :]
    return out * level / (np.abs(out).max() + 1e-9)

def static(dur, r, level=1.0, crackle=1.0):
    n = ns(dur)
    y = bp(colored(n, r, 0.0), 500, 4200, 2) * (0.5 + 0.5 * smooth_noise(n, r, 9))
    k = r.random(n) < 0.0009 * crackle
    y += lp(k * r.standard_normal(n) * 8, 3000, 1)
    return y * level / (np.abs(y).max() + 1e-9)

def ping(r, f=1240, dur=1.2):
    n = ns(dur); t = np.arange(n) / SR
    y = (np.sin(TAU * f * t) + 0.3 * np.sin(TAU * 2.01 * f * t)) * np.exp(-t * 4.5)
    y[: ns(0.004)] *= np.linspace(0, 1, ns(0.004))
    return y * 0.7

def fire(dur, r, level=1.0):
    n = ns(dur)
    y = lp(colored(n, r, 1.0), 500, 2) * (0.6 + 0.4 * smooth_noise(n, r, 2)) * 0.6
    pops = (r.random(n) < 12 / SR).astype(float) * r.uniform(0.3, 1.0, n)
    y += hp(lp(pops, 5000, 1) * 30, 900, 2) * 0.5
    return y * level / (np.abs(y).max() + 1e-9)

def thud(r, f=90, dur=0.4, g=1.0):
    n = ns(dur); t = np.arange(n) / SR
    y = np.sin(TAU * f * t * (1 + 0.6 * np.exp(-t * 30))) * np.exp(-t * 11) + lp(r.standard_normal(n), 400, 2) * np.exp(-t * 25) * 0.6
    return y * g

def screech(r, dur=0.35):
    n = ns(dur); t = np.arange(n) / SR
    y = bp(r.standard_normal(n), 1800, 3400, 2) * np.exp(-t * 6) + 0.3 * np.sin(phase(2300 + 300 * np.sin(TAU * 9 * t))) * np.exp(-t * 7)
    return y

def rustle(r, dur=0.8):
    n = ns(dur); t = np.arange(n) / SR
    e = (smooth_noise(n, r, 14) > 0.2) * np.sin(np.pi * t / dur)
    return bp(r.standard_normal(n), 1500, 7000, 1) * lp(e.astype(float), 60, 1)

def heartbeat(b, t0, t1, every=1.0, vel=0.5):
    for t in np.arange(t0, t1, every):
        b.add("timpani", I.timpani(F(38), vel, r_(), dur=1.2), t, 0.0)
        b.add("timpani", I.timpani(F(38), vel * 0.6, r_(), dur=1.0), t + 0.28, 0.0)

def pad(b, t0, t1, notes, vel=0.4, att=0.8, rel=1.2):
    if t1 > t0 + 0.2: b.add("pad", I.pad([F(m) for m in notes], t1 - t0, vel, r_(), att=att, rel=rel), t0, 0.0)

MOTIF = [(0, 74), (0.5, 77), (1.0, 81), (1.5, 79), (2.5, 77), (3.0, 76), (3.5, 77)]  # D F A G . F E F  (the "missing" motif)
def motif(b, t0, inst="musicbox", tr=0, vel=0.5, p=-0.2, step=0.5):
    fn = {"musicbox": I.musicbox, "vibes": I.vibes, "glock": I.glock}[inst]
    for dt, m in MOTIF: b.add(inst, fn(F(m + tr), vel, r_()), t0 + dt * step / 0.5, p)

def sting(b, t, vel=0.9, resolve=False):
    """the 'thirty-two' hit: low cluster stab + cymbal swell in front + timpani"""
    b.add("cymbal", I.cymbal(0.5, r_(), dur=2.2), t - 1.2, 0.0)          # a swell (reversed-ish: placed early, quiet)
    b.add("timpani", I.timpani(F(38), vel, r_(), dur=3.0), t, 0.0)
    for m in ([38, 45, 50, 51, 56] if not resolve else [38, 45, 50, 54, 57]):
        b.add("stab", I.brass(F(m), 1.6, vel * 0.8, r_(), "tuba", scoop=-10, rel=0.6), t, (m - 48) / 30)
    b.add("glock", I.glock(F(87), 0.5, r_()), t, 0.3)

# ================================================================ score
def score():
    b = Mu.Band()
    for name, send in [("pad", 0.3), ("musicbox", 0.35), ("vibes", 0.3), ("glock", 0.3), ("timpani", 0.2), ("stab", 0.2),
                       ("cymbal", 0.2), ("pluck", 0.2), ("triangle", 0.3)]:
        b.track(name, send)
    sh = shot
    if PART == 1:
        pad(b, 0.0, w(13) + 0.6, [38, 45, 53, 57], 0.35)
        motif(b, 0.6, "musicbox", 0, 0.45)
        b.cues.append((0.0, "hook: D minor pad + music-box 'missing' motif over the takeoff"))
        sting(b, w(13), 0.6); b.cues.append((w(13), "stab + timpani on 'vanished' (white flash)"))
        pad(b, sh(2)[0], sh(4)[0], [41, 48, 53, 57], 0.3)
        for k, m in enumerate([69, 72, 76, 74]): b.add("pluck", I.pluck(F(m), 0.5, r_()), sh(2)[0] + 0.4 + k * 0.5, 0.2)
        b.cues.append((sh(2)[0], "route / captain: warm F pad + plucks"))
        pad(b, sh(4)[0], sh(9)[0], [38, 44, 50, 53], 0.35, att=1.5)
        motif(b, w(49) - 0.2, "vibes", -12, 0.35)
        heartbeat(b, w(77), sh(9)[0], 1.1, 0.35)
        b.cues.append((sh(4)[0], "fog / compass / suitcase: dark pad (D dim), vibes motif low, slow heartbeat from 'At that exact moment'"))
        pad(b, sh(9)[0], sh(11)[0], [37, 44, 49, 52], 0.4, att=0.4)
        heartbeat(b, sh(9)[0], sh(11)[0] - 0.5, 0.8, 0.45)
        b.add("glock", I.glock(F(86), 0.5, r_()), w(119), 0.0)
        b.cues.append((sh(9)[0], "black water / radar: tension pad, faster heartbeat, glock on 'gone'"))
        pad(b, sh(11)[0], sh(15)[0], [38, 45, 50, 53, 57], 0.3, att=1.2)
        motif(b, sh(11)[0] + 0.3, "musicbox", 0, 0.35); motif(b, w(147), "musicbox", -2, 0.3)
        b.cues.append((sh(11)[0], "search / fog never lifts: slow open D minor, music box"))
        pad(b, sh(15)[0], sh(16)[0], [34, 41, 50, 53, 58], 0.35, att=1.0)
        motif(b, w(166), "vibes", 0, 0.35)
        b.cues.append((sh(15)[0], "candles: warmer Bb pad + vibes motif"))
        pad(b, sh(16)[0], w(216) - 0.05, [38, 44, 50, 53], 0.38, att=0.6, rel=0.05)
        heartbeat(b, w(193), w(216) - 0.3, 0.7, 0.5)
        Mu.roll(b, w(211), w(216) - 0.02, 0.1, 0.5)
        b.cues.append((sh(16)[0], "2 a.m. radio -> touchdown: tension pad, heartbeat, snare roll up to 'Thirty-two'"))
        sting(b, w(216), 1.0); b.cues.append((w(216), "the cliffhanger sting on 'Thirty-two', ringing out to black"))
    else:
        sting(b, w(5), 0.9); b.cues.append((w(5), "cold open: the cliffhanger sting again on 'Thirty-two'"))
        pad(b, w(8) - 0.2, sh(3)[0], [38, 44, 50, 53], 0.35)
        motif(b, w(13), "musicbox", 0, 0.4)
        pad(b, sh(3)[0], sh(5)[0], [38, 45, 50, 53], 0.35, att=1.0)
        heartbeat(b, w(34), w(51), 0.75, 0.4)
        b.add("cymbal", I.cymbal(0.4, r_(), dur=1.6), w(51), 0.0)
        b.cues.append((sh(3)[0], "flashback: D minor pad, heartbeat under 'fifteen minutes of fuel', cymbal on the landing"))
        pad(b, sh(5)[0], sh(6)[0], [41, 48, 53, 57, 60], 0.3)
        for k, m in enumerate([72, 76, 79]): b.add("pluck", I.pluck(F(m), 0.5, r_()), w(55) + k * 0.25, 0.2)
        for k, m in enumerate([67, 63, 60]): b.add("pluck", I.pluck(F(m), 0.5, r_()), w(62) + k * 0.25, 0.2)
        b.cues.append((sh(5)[0], "luckily (rising plucks) / unluckily (falling plucks)"))
        pad(b, sh(6)[0], sh(9)[0], [38, 45, 53, 57], 0.3, att=1.2)
        motif(b, w(80), "musicbox", 0, 0.35)
        b.add("glock", I.glock(F(81), 0.45, r_()), w(117), 0.0)
        b.cues.append((sh(6)[0], "campfire / the fisherman: soft pad + music box; glock on 'lying'"))
        pad(b, sh(9)[0], sh(12)[0], [43, 50, 55, 59, 62], 0.3, att=0.8)
        for k, m in enumerate([79, 83, 86, 91]): b.add("vibes", I.vibes(F(m), 0.4, r_()), w(118) + k * 0.6, 0.2 - 0.1 * k)
        b.add("glock", I.glock(F(86), 0.55, r_()), w(133), 0.0)
        b.add("glock", I.glock(F(91), 0.5, r_()), w(142), 0.2)
        b.cues.append((sh(9)[0], "explanation: G major vibes wonder, glock on 'the Earth' and 'magnets'"))
        pad(b, sh(12)[0], sh(15)[0], [38, 45, 50, 54, 57], 0.32, att=1.0)
        b.add("triangle", I.triangle(0.5, r_()), w(180), 0.3); b.add("glock", I.glock(F(93), 0.5, r_()), w(181), 0.3)
        motif(b, w(200), "vibes", 0, 0.4)
        b.cues.append((sh(12)[0], "clear night: D major pad, triangle + glock on 'North Star', vibes motif on the takeoff"))
        pad(b, sh(15)[0], DUR, [38, 45, 50, 54, 57], 0.35, att=1.0, rel=2.0)
        motif(b, w(216), "musicbox", 0, 0.45)
        for k, m in enumerate([74, 78, 81, 86]): b.add("musicbox", I.musicbox(F(m), 0.45, r_()), w(240) + k * 0.35, 0.0)
        b.add("triangle", I.triangle(0.4, r_()), w(248) + 0.3, 0.0)
        b.cues.append((sh(15)[0], "reunion: D major, music box motif resolved upward on 'sister'; triangle on 'ago'"))
    return b

# ================================================================ sfx
def sfx():
    out = np.zeros((2, N))
    def put(x, t, p=0.0, g=1.0):
        y = pan(x, p) if np.ndim(x) == 1 else st(x)
        place(out, y, t, g)
    def env(n, fin=0.4, fout=0.4):
        e = np.ones(n); a = min(n // 2, ns(fin)); z = min(n // 2, ns(fout))
        e[:a] = np.linspace(0, 1, a); e[n - z:] = np.linspace(1, 0, z); return e
    def bed(x, t, g=1.0, fin=0.3, fout=0.3):
        x = x if x.ndim == 2 else st(x); x = x * env(x.shape[1], fin, fout)[None, :]; put(x, t, 0, g)
    sh = shot
    if PART == 1:
        a, z = sh(1)
        rise = lambda t: 0.75 + 0.35 * np.clip(t / 3.0, 0, 1)
        e = engine(z - a + 0.2, r_(), 1.0, rise); e *= np.linspace(1, 0.25, e.shape[1])[None, :]; bed(e, 0.0, 0.9, 0.05, 0.2)
        bed(G.breeze(z - a, r_(), 0.6), 0.0, 0.5)
        put(G.whoosh(0.9, r_(), 0.5), w(13) - 0.5, 0.0, 0.7)
        a, z = sh(2); bed(G.water_bed(z - a, r_(), 0.4), a, 0.3); bed(G.breeze(z - a, r_(), 0.6), a, 0.4)
        bed(engine(z - a, r_(), 1.0), a, 0.25)
        for i in (3, 5, 6, 7, 8, 10):
            a, z = sh(i); bed(engine(z - a + 0.2, r_(), 1.0, inside=True), a, 0.7, 0.15, 0.15)
        a, z = sh(4); bed(engine(z - a, r_(), 1.0), a, 0.55); bed(G.breeze(z - a, r_(), 1.0, 0.3), a, 0.6)
        a, z = sh(9); bed(engine(z - a, r_(), 1.0), a, 0.5); bed(G.water_bed(z - a, r_(), 0.5), a, 0.35)
        put(G.clink(r_(), 1800, 0.2, 0.6), w(68) + 0.2, -0.2, 0.4)          # suitcase under the seat
        put(thud(r_(), 110, 0.3, 0.6), w(68) + 0.3, -0.2, 0.6)
        for k in range(6): put(G.clink(r_(), 5200, 0.05, 1.2), w(83) + k * 0.45, 0.1, 0.15)   # needle ticks
        a, z = sh(8); put(static(z - a, r_(), 1.0), w(92), 0.1, 0.35)
        for k in range(3): put(ping(r_()), w(113) + k * 0.7 - 0.3, 0.0, 0.35 if k < 2 else 0.15)
        a, z = sh(11); bed(G.water_bed(z - a, r_(), 0.7), a, 0.45); bed(G.bird_chirps(z - a, r_(), 0.2), a, 0.15)
        bed(engine(z - a, r_(), 1.0, lambda t: 1.2 + 0 * t), a, 0.18)     # a distant search plane
        for i in (12, 13): a, z = sh(i); bed(G.water_bed(z - a, r_(), 0.4), a, 0.4); bed(G.breeze(z - a, r_(), 0.5), a, 0.35)
        a, z = sh(14); bed(G.breeze(z - a, r_(), 0.4), a, 0.3); put(rustle(r_(), 0.9), w(158) - 0.1, 0.1, 0.6)
        for i in (15, 16, 17, 18): a, z = sh(i); bed(G.crickets(z - a, r_(), 3), a, 0.12); bed(G.breeze(z - a, r_(), 0.4), a, 0.3)
        a, z = sh(15); bed(G.babble(z - a, r_(), 125, 1.0, active=0.4), a, 0.12)
        put(static(2.0, r_(), 1.0, 3.0), w(193) - 0.1, -0.2, 0.4)
        put(static(1.0, r_(), 1.0, 4.0), w(197), -0.2, 0.25)
        a = w(197); e = engine(w(201) - a + 0.4, r_(), 1.0, lambda t: 0.9 + 0 * t)
        e *= np.linspace(0, 1, e.shape[1])[None, :] ** 1.5; put(e, a, 0.0, 0.6)
        put(screech(r_()), w(202) - 0.05, 0.1, 0.5); put(thud(r_(), 70, 0.5, 0.8), w(202) - 0.05, 0.0, 0.6)
        e = engine(2.4, r_(), 1.0, lambda t: 0.9 - 0.4 * np.clip(t / 2.4, 0, 1)); e *= np.linspace(1, 0, e.shape[1])[None, :]; put(e, w(202), 0, 0.55)
        put(G.creak(0.6, r_()), w(209), 0.15, 0.6)
        for k in range(6): put(G.stroll_step(r_(), 0.3), w(211) + 0.2 + k * 0.42, 0.1, 0.35)
    else:
        for i in (1, 2): a, z = sh(i); bed(G.crickets(z - a, r_(), 3), a, 0.12); bed(G.breeze(z - a, r_(), 0.4), a, 0.3)
        put(G.creak(0.5, r_()), 0.1, 0.15, 0.4)
        for k in range(3): put(G.stroll_step(r_(), 0.3), 0.3 + k * 0.5, 0.1, 0.4)
        a, z = sh(2); bed(G.babble(z - a, r_(), 125, 1.0, active=0.5), a, 0.15)
        put(G.whoosh(1.0, r_(), 0.5), w(18) - 0.5, 0.0, 0.6)       # into the flashback
        a, z = sh(3); bed(engine(z - a, r_(), 1.0), a, 0.55); bed(G.breeze(z - a, r_(), 0.8), a, 0.4)
        a, z = sh(4)
        sp = lambda t: np.where((np.sin(TAU * 1.7 * t) > 0.85) & (t > 1.0), 0.25, 1.0)
        e = engine(w(51) - a, r_(), 1.0, lambda t: 1.0 - 0.15 * (t > 1.5), sputter=sp); bed(e, a, 0.5, 0.1, 0.1)
        bed(G.water_bed(z - a, r_(), 0.8), a, 0.4)
        put(thud(r_(), 60, 0.6, 1.0), w(51), 0.0, 0.8); put(G.rattle(1.0, r_(), 30, heavy=True), w(51), 0.0, 0.3)
        put(G.whoosh(1.6, r_(), 0.4, 300, 1200), w(51), 0.0, 0.5)    # skid in the sand
        a, z = sh(5); bed(G.water_bed(z - a, r_(), 0.8), a, 0.45); bed(G.bird_chirps(z - a, r_(), 0.3), a, 0.2)
        put(G.wood_crack(r_()), w(65), 0.1, 0.4); put(static(0.6, r_(), 1.0, 5.0), w(65) + 0.1, 0.1, 0.3)
        for k in range(4): put(G.clink(r_(), 2500 + 600 * k, 0.1, 0.8), w(68) + 0.1 * k, 0.2, 0.3)
        for i in (6, 7, 8, 10):
            a, z = sh(i); bed(G.water_bed(z - a, r_(), 0.5), a, 0.3); bed(G.crickets(z - a, r_(), 3), a, 0.1)
            bed(fire(z - a, r_()), a, 0.35 if i != 6 else 0.15)
        put(G.clink(r_(), 1400, 0.3, 0.5), w(102), 0.2, 0.35)     # coconut knock
        a, z = sh(9); bed(G.breeze(z - a, r_(), 0.3), a, 0.25)
        for k in range(8): put(G.clink(r_(), 3000, 0.08, 1.0), w(142) + 0.1 + k * 0.08, R.uniform(-0.4, 0.4), 0.25)  # magnets clack
        a, z = sh(11); bed(G.bird_chirps(z - a, r_(), 0.5), a, 0.25); bed(G.breeze(z - a, r_(), 0.6), a, 0.3)
        put(G.oof(r_(), "oof", 210, 1.2), w(154), -0.5, 0.15)                    # mum calling, far
        put(G.whoa(r_(), 160, 0.8), w(160), 0.6, 0.45)                           # the yeller, right in your ear
        for i in (12, 13): a, z = sh(i); bed(G.water_bed(z - a, r_(), 0.4), a, 0.3); bed(G.crickets(z - a, r_(), 3), a, 0.1)
        put(static(1.4, r_(), 1.0, 2.0), w(186), 0.1, 0.3); put(G.clink(r_(), 1600, 0.2, 0.6), w(184), 0.1, 0.4)
        put(thud(r_(), 120, 0.3, 0.6), w(196), -0.2, 0.5)
        a, z = sh(14)
        e = engine(z - a + 0.5, r_(), 1.0, lambda t: 0.7 + 0.5 * np.clip(t / 2.5, 0, 1)); bed(e, a, 0.6, 0.6, 0.6)
        bed(G.water_bed(z - a, r_(), 0.6), a, 0.3)
        for i in (15, 16): a, z = sh(i); bed(G.crickets(z - a, r_(), 3), a, 0.12); bed(G.breeze(z - a, r_(), 0.4), a, 0.3)
        a, z = sh(15); e = engine(z - a, r_(), 1.0, lambda t: 0.85 + 0 * t); e *= np.linspace(1, 0, e.shape[1])[None, :] ** 2; bed(e, a, 0.35)
        put(G.babble(3.0, r_(), 130, 1.1, active=0.5), w(235), 0.0, 0.12)
    return out

def main(voice=True):
    # FLIGHT_VOICE_DIR: another narration fitted to the picture (e.g. shorts/flight-partN/voice_el from fit_narration.py);
    # its words.json drives the ducking, while SFX stay on the picture's reference timing (WORDS). Outputs get "_el".
    vdir = os.environ.get("FLIGHT_VOICE_DIR")
    vx, sr = read_wav(os.path.join(vdir or os.path.join(SH, "voice"), "voice.wav")); assert sr == SR, sr
    dwords = json.load(open(os.path.join(vdir, "words.json"))) if vdir else WORDS
    v = np.zeros(N); vm = vx.mean(0) if vx.ndim == 2 else vx; v[: min(N, len(vm))] = vm[:N]; v = st(v)
    b = score()
    m, _ = Mu.render(b, ref=-20.0); m = m[:, :N]
    s = sfx()
    Lv = integrated(v)
    m = m * dbg(Lv - 10.0 + 3.0 - integrated(m)) * (duck(dwords)[None, :] if voice else 1.0)
    s = s * dbg(Lv - 12.0 - 6.0 + (0 if voice else 4.0) - integrated(s))   # no voice: SFX a little forward
    y = (v if voice else 0) + m + s   # no voice: captions carry the story, music + SFX only
    y = y * dbg(-15.0 - integrated(y))
    y = limiter(y, -1.2)
    fade = np.ones(N); k = ns(0.25); fade[-k:] = np.linspace(1, 0, k); y *= fade[None, :]
    od = os.path.join(SH, "audio"); os.makedirs(od, exist_ok=True)
    tag = ("_el" if vdir else "") if voice else "_novoice"
    write_wav(os.path.join(od, f"mix{tag}.wav"), y)
    with open(os.path.join(od, f"cues{tag}.md"), "w") as f:
        f.write(f"# The Flight That Disappeared, part {PART}: sound cues\n\n")
        for t, c in sorted(b.cues): f.write(f"- {t:6.2f} s  {c}\n")
        f.write(f"\nLevels: voice {Lv:.1f} LUFS{'' if voice else ' (not in mix)'}, music {integrated(m):.1f}, sfx {integrated(s):.1f}, mix {integrated(y):.1f} LUFS, "
                f"true peak {true_peak(y):.2f} dBTP, length {y.shape[1]/SR:.3f} s\n")
    print(open(os.path.join(od, f"cues{tag}.md")).read().splitlines()[-1])

if __name__ == "__main__":
    main(voice="--no-voice" not in sys.argv)
