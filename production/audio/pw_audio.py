# Sound for "The War Over One Pig": original score (reusing the bridge band instruments) + synthesized SFX + mix.
# Standard mix: music +3 dB, SFX -6 dB (relative to the template's balance), voice unchanged; -15 LUFS, -1.2 dBTP.
import os, json, subprocess
import numpy as np
from scipy import ndimage, signal
from dsp import (SR, ns, rng, lp, hp, bp, pan, st, place, fades, dbg, make_ir, convolve_st, integrated, read_wav, write_wav, true_peak, colored)
import timeline as T
import instruments as I
import music as Mu
import sfx_gen as G

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
N = ns(T.DUR)
B = T.BEAT
F = I.m2f
R = rng(1859)
r_ = lambda: rng(int(R.integers(1 << 30)))
t_ = lambda n: np.arange(n) / SR

# ================================================================ score
def score():
    b = Mu.Band()
    for name, send in [("whistle", 0.0), ("fife", 0.16), ("glock", 0.22), ("tuba", 0.10), ("pah", 0.18), ("snare", 0.13),
                       ("cymbal", 0.16), ("stab", 0.16), ("timpani", 0.18), ("pad", 0.25), ("vibes", 0.26), ("musicbox", 0.26),
                       ("pluck", 0.18), ("brush", 0.12), ("triangle", 0.25)]:
        b.track(name, send)
    th = Mu.theme
    def stab(t, ms, v=0.8):
        for m in ms: b.add("stab", I.brass(F(m), 0.22, v, r_(), "stab", scoop=-15), t, (m - 56) / 20)
    # ---- hook: tense stand-off (timpani heartbeat + soft roll), cut by the shot; button on the flash
    for k, t in enumerate(np.arange(0.0, 3.0, 0.75)):
        b.add("timpani", I.timpani(F(34), 0.55 + 0.05 * k, r_()), t, 0.0)
    Mu.roll(b, 1.4, 3.0, 0.08, 0.35)
    b.add("pad", I.pad([F(46), F(53), F(58), F(61)], 3.0, 0.4, r_(), att=0.4, rel=0.05), 0.0, 0.0)
    cut = np.ones(N); a = ns(B["bang1"] - 0.01); cut[a:] = 0
    for k in b.tr: b.tr[k] *= cut[None, :]
    stab(T.FLASH, [46, 53, 58, 62, 65], 0.8); b.add("glock", I.glock(F(94), 0.6, r_()), T.FLASH, -0.3)
    b.add("cymbal", I.cymbal(0.35, r_(), dur=1.2), T.FLASH, 0.0)
    b.cues.append((0.0, "hook: timpani heartbeat + soft roll under the stand-off, dead stop on the shot (3.02); button on the flash"))
    # ---- story: theme light 4.0 - 14.0
    s0 = 4.0
    a15 = th(s0, bars=range(1, 6))
    Mu.melody(b, "glock", a15, 0.4, 12, "glock", -0.35); Mu.melody(b, "fife", a15, 0.45, 0, "fife", 0.25)
    for bar in range(1, 6):
        tb = s0 + (bar - 1) * 2
        Mu.oompah(b, tb, Mu.CHB[bar], 0.5, bar >= 3, 0.34); Mu.snare_bar(b, tb, "light", 0.35)
    b.cues.append((s0, "story: theme A1-A5 light (glock + fife, oompah, light snare); stops on 'so he shoots it' (14.0)"))
    stop = np.ones(N); stop[ns(13.98):ns(15.0)] = 0
    stop[ns(13.9):ns(13.98)] = np.linspace(1, 0, ns(13.98) - ns(13.9))
    for k in b.tr: b.tr[k] *= stop[None, :]
    # ---- ten dollars (pluck tiptoe) / a hundred (big tuba)
    for k, m in enumerate([70, 74, 77, 74]): b.add("pluck", I.pluck(F(m), 0.6, r_()), B["offers"] - 0.05 + k * 0.25, 0.2)
    b.add("tuba", I.brass(F(34), 0.9, 0.95, r_(), "tuba", scoop=-40), B["hundred"] - 0.03, -0.1)
    stab(B["hundred"] + 0.32, [46, 50, 53, 58], 0.75)
    # ---- arrest threat: low minor brass; landing: snare march + oompah
    for k, m in enumerate([43, 42, 41]): b.add("tuba", I.brass(F(m), 0.45, 0.7, r_(), "tuba"), 17.8 + k * 0.5, -0.1)
    b.add("pad", I.pad([F(43), F(50), F(55), F(58)], 1.8, 0.35, r_(), att=0.2, rel=0.3), 17.8, 0.0)
    for bar, tb in enumerate([19.4, 21.4]):
        Mu.oompah(b, tb, ["Bb"] * 4 if bar == 0 else ["F", "F", "F7", "F7"], 0.55, True, 0.38); Mu.snare_bar(b, tb, "march", 0.55)
    b.cues.append((19.4, "landing: snare march + oompah"))
    # ---- warships stab + escalation (full band theme A3-A5 from 23.5, timpani crescendo, cut at 29.1)
    stab(B["warships"], [41, 48, 53, 57, 60], 0.85); b.add("cymbal", I.cymbal(0.45, r_()), B["warships"], 0.0)
    e0 = 23.5
    ae = th(e0 - 4.0, bars=range(3, 6))
    Mu.melody(b, "glock", ae, 0.5, 12, "glock", -0.35); Mu.melody(b, "fife", ae, 0.6, 0, "fife", 0.25)
    for k, bar in enumerate(range(3, 6)):
        tb = e0 + k * 2
        Mu.oompah(b, tb, Mu.CHB[bar], 0.66, True, 0.46); Mu.snare_bar(b, tb, "drive" if k == 2 else "march", 0.6, cres=0.3 * k)
    Mu.roll(b, 28.2, 29.08, 0.2, 0.7, accent=0.7, at=29.1)
    b.add("cymbal", I.cymbal(0.5, r_()), 27.9, 0.0)
    b.cues.append((e0, "escalation: full band theme A3-A5, cymbal on 'cannons', roll into the governor"))
    # ---- governor / admiral: low pad + timpani pulses, stabs on 'refuses' and 'nations'; dead stop on 'pig'
    b.add("pad", I.pad([F(39), F(46), F(51), F(54)], 7.6, 0.45, r_(), att=0.5, rel=0.12), 29.1, 0.0)
    for t in np.arange(29.1, 36.7, 0.5):
        b.add("timpani", I.timpani(F(39 if int((t - 29.1) / 2) % 2 == 0 else 41), 0.35 + 0.2 * (t - 29.1) / 7.6, r_(), dur=1.0), t, 0.0)
    stab(B["refuses"] - 0.02, [39, 46, 51, 55], 0.7); stab(B["nations"] - 0.02, [41, 48, 53, 57], 0.7)
    stop2 = np.ones(N); stop2[ns(B["lastpig1"] + 0.1):ns(B["luckily"] + 0.05)] = 0
    stop2[ns(B["lastpig1"] + 0.02):ns(B["lastpig1"] + 0.1)] = np.linspace(1, 0, ns(B["lastpig1"] + 0.1) - ns(B["lastpig1"] + 0.02))
    for k in b.tr: b.tr[k] *= stop2[None, :]
    b.add("cymbal", I.cymbal(0.3, r_(), dur=1.0), B["lastpig1"], 0.0)
    # ---- luckily (one triangle), unluckily (sad trombone-ish tuba slides)
    b.add("triangle", I.triangle(0.4, r_()), B["luckily"] + 0.05, 0.3)
    for k, (m, d) in enumerate([(46, 0.35), (45, 0.35), (44, 0.35), (43, 1.1)]):
        b.add("tuba", I.brass(F(m), d, 0.7, r_(), "tuba", fall=-80.0 if k == 3 else 0.0), B["unluckily"] + 0.02 + k * 0.42, 0.0)
    # ---- explanation: music box theme at half speed + pad; dings on the map states; plucks for the hedges
    x0 = 41.1
    mb = [(x0 + (t - 0.0) * 1.0, d, m) for (t, d, m) in th(0.0, bars=range(1, 4))]
    Mu.melody(b, "musicbox", mb, 0.5, 12, "musicbox", 0.0)
    for k, ch in enumerate(["Bb", "Eb", "F", "Bb", "Gm", "Cm"]):
        c = Mu.CH[ch]; b.add("pad", I.pad([F(m) for m in c["pah"]], 2.0, 0.32, r_(), att=0.4, rel=0.4), x0 + 2 * k, 0.0)
    for t, m in [(B["channel1"], 89), (B["two"], 91), (B["two"] + 0.3, 94), (B["island"], 98)]: b.add("glock", I.glock(F(m), 0.6, r_()), t - 0.02, 0.2)
    for k, m in enumerate([70, 72, 74, 77, 74, 72, 70, 65, 70, 74, 77, 82]):
        b.add("pluck", I.pluck(F(m), 0.5, r_()), 47.2 + k * 0.42, -0.2 + 0.4 * (k % 2))
    b.cues.append((x0, "explanation: music box theme (slow) + pad, glock dings on each map change, plucks for the hedges"))
    # ---- camps: warm whistled theme (soldiers), brush; party tutti from 57.17
    c0 = 52.6
    wn = th(c0, bars=[1, 2])
    Mu.chorus(b, "whistle", wn, 5, 31, spread=0.7, vel=0.8)
    for bar in (1, 2):
        tb = c0 + (bar - 1) * 2; Mu.oompah(b, tb, Mu.CHB[bar], 0.4, False, 0.28)
        for s in range(4): b.add("brush", I.brush(0.4, r_()), tb + s * 0.5, 0.0)
    p0 = 56.6
    ap = th(p0, bars=[1, 2])
    Mu.melody(b, "glock", ap, 0.55, 12, "glock", -0.35); Mu.melody(b, "fife", ap, 0.65, 0, "fife", 0.25)
    Mu.chorus(b, "whistle", ap, 6, 33, spread=0.8, vel=0.85)
    for bar in (1, 2):
        tb = p0 + (bar - 1) * 2; Mu.oompah(b, tb, Mu.CHB[bar], 0.66, True, 0.46); Mu.snare_bar(b, tb, "march", 0.55)
    b.add("cymbal", I.cymbal(0.5, r_()), B["visiting"], 0.0)
    b.cues.append((p0, "party: tutti theme A1-A2 + whistlers, cymbal on 'visiting'"))
    # ---- Kaiser: roll crescendo, stab on 'gave', tuba button on 'America'
    Mu.roll(b, 59.1, B["gave"] - 0.03, 0.08, 0.6, accent=0.7, at=B["gave"])
    b.add("pad", I.pad([F(46), F(53), F(58)], 3.0, 0.3, r_(), att=0.8, rel=0.2), 59.1, 0.0)
    stab(B["gave"], [46, 53, 58, 62, 65], 0.85); b.add("cymbal", I.cymbal(0.5, r_()), B["gave"], 0.0)
    b.add("tuba", I.brass(F(34), 0.4, 0.8, r_(), "tuba"), B["america"], -0.1); b.add("glock", I.glock(F(94), 0.55, r_()), B["america"], 0.3)
    # ---- the end: music box lullaby, last ding on the last 'pig'
    lb = [(63.75 + t * 1.3, d * 1.3, m) for (t, d, m) in th(0.0, bars=[1])]
    Mu.melody(b, "musicbox", lb, 0.5, 12, "musicbox", 0.0)
    b.add("pad", I.pad([F(58), F(62), F(65)], 2.4, 0.3, r_(), att=0.5, rel=0.6), 63.7, 0.0)
    b.add("triangle", I.triangle(0.5, r_()), B["lastPig"] + 0.05, 0.0)
    b.add("glock", I.glock(F(94 + 3), 0.5, r_()), B["lastPig"] + 0.05, 0.2)
    b.cues.append((63.75, "ending: music box lullaby, triangle + glock on the last 'pig'"))
    return b

# ================================================================ sound effects
def musket(r):
    n = ns(1.4); t = t_(n); x = r.standard_normal(n)
    crack = hp(x, 1800) * np.exp(-t / 0.01) * 1.0
    body = lp(x, 900) * np.exp(-t / 0.09) * 2.2
    thump = np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t / 0.12) * 0.9
    tail = lp(r.standard_normal(n), 500) * np.exp(-t / 0.5) * 0.25
    return fades((crack + body + thump + tail) * 0.8)

def cannon(r, dist=1.0):
    n = ns(2.6); t = t_(n); x = r.standard_normal(n)
    body = lp(x, 320 / dist ** 0.3) * np.exp(-t / 0.35) * 2.6
    thump = np.sin(2 * np.pi * (48 - 14 * t) * t) * np.exp(-t / 0.4) * 1.3
    crack = hp(x, 1500) * np.exp(-t / 0.02) * (0.6 / dist)
    return fades(body + thump + crack)

def oink(r, happy=1.0):
    d = r.uniform(0.22, 0.34); n = ns(d); t = t_(n)
    f0 = (160 + 50 * happy) * (1.25 - 0.45 * t / d) * (1 + 0.03 * r.standard_normal())
    ph = 2 * np.pi * np.cumsum(f0) / SR
    src = signal.sawtooth(ph) + 0.4 * r.standard_normal(n) * np.exp(-t / 0.05)
    snort = bp(r.standard_normal(n), 250, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 34 * t) ** 2)
    v = bp(src, 350, 1400) * 1.2 + 0.5 * bp(src, 1600, 2600) + 0.9 * snort
    env = np.clip(t / 0.02, 0, 1) * np.clip((d - t) / 0.06, 0, 1)
    return fades(v * env * 0.5)

def thud(r, f=180, dur=0.25, g=1.0):
    n = ns(dur); t = t_(n)
    return fades((lp(r.standard_normal(n), f) * 3 + np.sin(2 * np.pi * f * 0.5 * t)) * np.exp(-t / (dur / 4)) * g)

def scrape(r, dur=0.3):
    n = ns(dur); t = t_(n)
    return fades(bp(r.standard_normal(n), 900, 3800) * np.sin(np.pi * t / dur) ** 1.5 * 0.5)

def hiss(r, dur=0.7):
    n = ns(dur); t = t_(n)
    return fades(hp(r.standard_normal(n), 3000) * np.clip(t / 0.05, 0, 1) * np.exp(-t / (dur / 2.2)) * 0.35)

def rustle(r, dur=0.6):
    n = ns(dur); t = t_(n)
    am = np.abs(lp(r.standard_normal(n), 25)) * 4
    return fades(bp(r.standard_normal(n), 1500, 7000) * am * np.sin(np.pi * t / dur) * 0.4)

def pop(r, g=1.0):
    n = ns(0.5); t = t_(n); x = r.standard_normal(n)
    p = hp(x, 600) * np.exp(-t / 0.015) + lp(x, 300) * np.exp(-t / 0.08) * 1.5
    cr = np.zeros(n)
    for k in range(40):
        i = ns(0.08 + r.uniform(0, 0.4))
        if i < n - 50: cr[i:i + 40] += hp(r.standard_normal(40), 2500) * r.uniform(0.1, 0.4)
    return fades((p + cr) * g * 0.6)

def chime(r):
    out = np.zeros(ns(1.6))
    for k, m in enumerate([86, 89, 93, 98, 101]):
        x = I.glock(F(m), 0.4, r); x = x[: len(out) - ns(k * 0.07)]
        out[ns(k * 0.07): ns(k * 0.07) + len(x)] += x
    return out

def sfx(words):
    out = np.zeros((2, N)); wet = np.zeros(N)
    def put(x, t, p=0.0, g=1.0, send=0.1):
        y = pan(x, p) if np.ndim(x) == 1 else st(x)
        place(out, y, t, g); 
        m = y.mean(0); i = ns(t); a, z = max(0, i), min(N, i + len(m))
        if z > a: wet[a:z] += send * g * m[a - i: z - i]
    shot = lambda i: T.shot_t(i)
    # ---- ambience beds per shot
    for i in range(1, 18):
        a, z = shot(i); d = z - a + 0.3
        if i in (2,): put(G.breeze(d, r_(), 1.2, 0.25), a, 0, 0.5)
        elif i in (7, 9, 10) or (i == 8):
            put(G.water_bed(d, r_(), 0.6, 0.5), a, 0, 0.35 if i != 8 else 0.15); put(G.breeze(d, r_(), 0.8), a, 0, 0.35)
        elif i == 13: put(G.breeze(d, r_(), 0.4), a, 0, 0.25)
        else: put(G.breeze(d, r_(), 0.7), a, 0, 0.35)
        if i in (1, 3, 4, 5, 6, 14, 16): put(G.bird_chirps(d, r_(), 0.35), a, 0.3, 0.25)
        if i in T.GOLDEN and i != 13: put(G.crickets(d, r_(), 3), a, -0.2, 0.25)
    put(G.flag_flutter(1.8, r_()), 9.27, 0.0, 0.6)
    put(G.flag_flutter(3.0, r_()), 52.4, 0.2, 0.3)
    # ---- the pig
    for t in [1.0, 2.0, B["catches"] + 0.1, 12.6, 13.2, 13.7, 49.7, 50.9, 51.6]: put(oink(r_()), t, -0.2, 0.9, 0.1)
    put(oink(r_(), 1.6), B["pig1"] - 0.05, -0.2, 0.0)
    put(musket(r_()), B["bang1"], 0.15, 1.2, 0.35); put(musket(r_()), B["bang2"], 0.1, 1.2, 0.35)
    put(oink(r_(), 2.2), 64.25, 0.0, 0.7, 0.3)   # happy angel oink
    put(chime(r_()), 63.4, 0.0, 0.5, 0.4)
    # ---- money
    put(G.clink(r_(), 3300), B["offers"] + 0.2, 0.25, 0.8); put(G.clink(r_(), 4100), B["offers"] + 0.32, 0.25, 0.5)
    put(thud(r_(), 140, 0.3, 1.0), B["hundred"] + 0.25, -0.2, 0.8)
    # ---- landing boots, warships, digging, cannon
    for k in range(int((T.shot_t(6)[1] - B["landing"]) * 2)):
        x, pre = G.column_stomp(r_(), 0.6, k % 2, boots=24, width=0.5, boom_gain=0.6)
        put(x, B["landing"] + 0.05 + k * 0.5 - pre, 0, 0.5, 0.15)
    put(G.whoosh(1.4, r_(), 0.6), 21.4, 0.0, 0.5)
    for k in range(3): put(cannon(r_(), 3.0), B["warships"] + k * 0.12, -0.3 + 0.3 * k, 0.9, 0.5)
    for k in range(26):
        t = B["more"] + 0.1 + k * 0.17 + R.uniform(0, 0.08)
        if t < B["cannons"] - 0.2: put(scrape(r_(), 0.25), t, R.uniform(-0.6, 0.6), 0.5, 0.05)
    put(G.babble(4.0, r_(), 115, 1.0), 24.0, 0.2, 0.25)
    put(G.clink(r_(), 900, 0.4, 0.5), B["cannons"] - 0.02, 0.1, 0.8); put(G.whoosh(0.8, r_(), 0.35), B["cannons"] - 0.4, 0.0, 0.5)
    # ---- governor fuming, admiral
    for t in [29.3, 30.2, 31.0]: put(hiss(r_()), t, -0.2, 0.5)
    put(G.oof(r_(), "oof", 110, 1.0), B["refuses"] + 0.6, 0.2, 0.2)
    # ---- luckily / unluckily
    put(G.whoosh(0.6, r_(), 0.2), B["unluckily"] - 0.15, 0.0, 0.3)
    put(G.whoa(r_(), 105, 0.9), 39.7, 0.25, 0.25)   # a long bored sigh
    # ---- map paper, hedges
    put(rustle(r_(), 0.9), 41.2, 0.0, 0.6)
    # ---- party: cheers, applause, fireworks
    for k in range(5): put(G.hurrah(r_(), 120 + 25 * k, 1.0), B["visiting"] + 0.1 + k * 0.28, R.uniform(-0.6, 0.6), 0.35, 0.2)
    put(G.applause(1.8, r_(), 16), B["visiting"] + 0.2, 0.0, 0.25, 0.2)
    for k in range(9): put(pop(r_(), 0.8), B["visiting"] - 0.3 + k * 0.32, R.uniform(-0.6, 0.6), 0.6, 0.35)
    # ---- the Kaiser's verdict
    put(pop(r_(), 0.5), B["gave"], 0.0, 0.5, 0.2)
    # ---- cut whooshes on the big place changes
    for f in [115, 328, 873, 1234, 1414, 1571, 1771]: put(G.whoosh(0.5, r_(), 0.25), f / 30 - 0.25, 0.0, 0.18)
    ir = make_ir(1.1, 9, pre=0.01, hf=1.6)
    return out + 0.6 * convolve_st(wet, ir)[:, :N]

# ================================================================ mix
def limiter(x, ceil_db=-1.2, look=0.003, rel=0.08):
    c = dbg(ceil_db); n = x.shape[1]
    up = np.abs(signal.resample_poly(x, 4, 1, axis=-1)).max(0)
    pk = np.pad(up, (0, max(0, 4 * n - len(up))))[: 4 * n].reshape(n, 4).max(1)
    gr = np.minimum(1.0, c / np.maximum(pk, 1e-12))
    La = max(1, ns(look))
    g1 = ndimage.minimum_filter1d(gr, 2 * La + 1, mode="nearest")
    a = 1 - np.exp(-1 / (rel * SR)); g = g1.copy()
    # release smoothing (vectorised approx: max filter then smooth)
    g = np.minimum(g1, ndimage.uniform_filter1d(ndimage.minimum_filter1d(g1, ns(rel), mode="nearest"), ns(rel / 2), mode="nearest"))
    g = np.minimum(1.0, ndimage.uniform_filter1d(g, 2 * La + 1, mode="nearest"))
    return x * g[None, :]

def duck(words, depth=-3.0, pre=0.08, post=0.12):
    env = np.zeros(N)
    for w in words: env[max(0, ns(w["s"] - pre)): ns(w["e"] + post)] = 1
    env = ndimage.uniform_filter1d(env, ns(0.25), mode="nearest")
    return dbg(depth * env)

def main(voice=True):
    # PW_VOICE / PW_WORDS: another narration (e.g. production/voice_el/voice_polished.wav + words.json); PW_TAG names the outputs
    words = T.words(os.environ.get("PW_WORDS", os.path.join(ROOT, "voice", "words.json")))
    vx, sr = read_wav(os.environ.get("PW_VOICE", os.path.join(ROOT, "voice", "voice.wav"))); assert sr == SR
    v = np.zeros(N); vm = vx.mean(0); v[: min(N, len(vm))] = vm[:N]; v = st(v)
    b = score()
    m, levels = Mu.render(b, ref=-20.0)
    m = m[:, :N]
    s = sfx(words)
    Lv = integrated(v)
    # template balance: music ~-10 LU and SFX ~-12 LU under the voice; user standard: music +3 dB, SFX -6 dB
    m = m * dbg(Lv - 10.0 + 3.0 - integrated(m)) * (duck(words)[None, :] if voice else 1.0)
    s = s * dbg(Lv - 12.0 - 6.0 - integrated(s))
    y = (v if voice else 0) + m + s
    y = y * dbg(-15.0 - integrated(y))
    y = limiter(y, -1.2)
    y = fades(y, 0.005, 0.05) if y.ndim == 1 else np.stack([fades(c, 0.005, 0.05) for c in y])
    tag = os.environ.get("PW_TAG", "")
    write_wav(os.path.join(HERE, ("mix" if voice else "mix_novoice") + tag + ".wav"), y)
    if voice and not tag: write_wav(os.path.join(HERE, "stem_voice.wav"), v); write_wav(os.path.join(HERE, "stem_music.wav"), m); write_wav(os.path.join(HERE, "stem_sfx.wav"), s)
    with open(os.path.join(HERE, ("cues" if voice else "cues_novoice") + tag + ".md"), "w") as f:
        f.write("# The War Over One Pig - sound cues\n\n")
        for t, c in sorted(b.cues): f.write(f"- {t:6.2f} s  {c}\n")
        f.write(f"\nLevels: voice {Lv:.1f} LUFS (unchanged), music {integrated(m):.1f}, sfx {integrated(s):.1f}, mix {integrated(y):.1f} LUFS, "
                f"true peak {true_peak(y):.2f} dBTP, length {y.shape[1]/SR:.3f} s\n")
    print(open(os.path.join(HERE, ("cues" if voice else "cues_novoice") + tag + ".md")).read().splitlines()[-1])

if __name__ == "__main__":
    import sys
    main(voice="--no-voice" not in sys.argv)  # --no-voice: music + SFX only, no speech ducking
