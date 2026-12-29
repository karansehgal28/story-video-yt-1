"""Voice + score + effects -> finished soundtrack at -14 LUFS."""
import json
import subprocess
import sys

import numpy as np
from scipy import signal

sys.path[:0] = ["/home/claude/jet/audio", "/home/claude/jet/rkt"]
from dsp import *
import plan  # noqa

END = plan.END
_n = np.cumsum([0] + [len(L) for L in plan.WT]); QUIET = [(_n[13], _n[15]), (_n[10], _n[11])]          # the short lines in the silence: "Nothing's broken. Nobody hit the wrong button.", "A syrup company."
c = {s.id: s.t0 for s in plan.ORDER}

NN = ns(END)
A = "/home/claude/jet/rkt/audio/"
V = "/home/claude/jet/rkt/voice/"


def load(p, g=1.0):
    r = read_wav(p)
    x = r[0] if isinstance(r, tuple) else r
    x = np.asarray(x, float)
    if x.ndim == 1:
        x = np.stack([x, x])
    if x.shape[0] > 2:
        x = x.T
    if x.shape[0] == 1:
        x = np.concatenate([x, x])
    x = x[:, :NN]
    return np.pad(x, ((0, 0), (0, NN - x.shape[1]))) * g


def follow(x, att, rel):
    """Level follower in dB, sampled every ms then spread back out."""
    h = SR // 1000
    m = np.abs(x).max(0) if x.ndim == 2 else np.abs(x)
    m = m[: len(m) // h * h].reshape(-1, h).max(1)
    a, b = np.exp(-1 / (att * 1000)), np.exp(-1 / (rel * 1000))
    e = 0.0
    o = np.empty(len(m))
    for i, v in enumerate(m):
        c = a if v > e else b
        e = c * e + (1 - c) * v
        o[i] = e
    return np.interp(np.arange(NN) / h, np.arange(len(o)) + 0.5, 20 * np.log10(o + 1e-6))


def limiter(x, ceil_db=-1.3, look=0.004, rel=0.09):
    up = signal.resample_poly(x, 4, 1, axis=1)
    pk = np.abs(up).max(0)
    pk = pk[: x.shape[1] * 4].reshape(-1, 4).max(1)
    need = np.minimum(1.0, dbg(ceil_db) / (pk + 1e-9))
    L = ns(look)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(need, 2 * L + 1)
    # slow recovery
    h = 48
    c = g[: len(g) // h * h].reshape(-1, h).min(1)
    k = np.exp(-1 / (rel * SR / h))
    e = 1.0
    o = np.empty(len(c))
    for i, v in enumerate(c):
        e = v if v < e else k * e + (1 - k) * v
        o[i] = e
    s = np.minimum(np.interp(np.arange(len(g)), (np.arange(len(o)) + 0.5) * h, o), g)
    s = uniform_filter1d(s, L)
    return x * np.minimum(s, 1.0)


def main(voice=True, tag=""):
    n, b = load(V + "vo_n.wav"), load(V + "vo_b.wav")
    # the boss's shouting gets a little room
    ir = make_ir(0.28, 21, pre=0.004)
    b = b + 0.10 * convolve_st(b, ir)[:, :NN]
    v = n + b
    v = v * dbg(-14.6 - integrated(v))
    m, s = load(A + "music.wav"), load(A + "sfx.wav", 2.0)
    ev = follow(v, 0.010, 0.16)
    k = np.clip((ev + 34) / 16, 0, 1)                       # 0 in the gaps, 1 while someone is talking
    lift = [(0, 1.5), (1.2, 0), (c["07"] - .1, 0), (c["07"], 1.0), (c["10"], 0.5), (c["13"], 0), (c["18"] - .1, 0), (c["18"], 1.5), (c["20"], 1.0), (c["22"], 0.5), (c["23"] - .1, 0.5), (c["23"], -1.0), (c["24"], 0), (c["25"] - .1, 0), (c["25"], 1.5), (c["26"], 1.5), (c["28"] - .1, 0.5), (c["28"], -1.5), (c["30"] - .1, -1.5), (c["30"], 0.5), (c["32"], 0.5), (c["34"], 1.0), (c["37"], 2.0), (c["38"], 0.5), (c["39"], 1.0), (c["41"], 1.5), (c["43"], 0.5), (c["46"], 0.5), (c["47"] - .05, 0.5), (c["47"], 3.0), (c["48"], 1.0), (c["49"], 1.5), (END, 1.5)]
    m = m * dbg(-30.0 - integrated(m)) * dbg(-3.0 * k)[None, :] * dbg(curve(NN, lift))[None, :]
    # make a small dip in music and effects where speech needs to be understood
    def carve(x, d):
        y = peq(x[0], 2600, -d, 0.7), peq(x[1], 2600, -d, 0.7)
        y = np.stack(y)
        return x * (1 - k) + y * k
    s = carve(s, 5.0) * dbg(-5.0 * k)[None, :]
    m = carve(m, 3.0)
    J = json.load(open(V + "lines.json"))
    W = [q for L in J["lines"] for q in L["words"]]
    room = lambda: [(q, 10 * np.log10((np.mean(vb[ns(q["s"]):ns(max(q["e"], q["s"] + 0.08))] ** 2) + 1e-12) / (np.mean(ob[ns(q["s"]):ns(max(q["e"], q["s"] + 0.08))] ** 2) + 1e-12))) for q in W]
    # a word that would sit too close to a loud effect gets a little more space
    vb, ob = bp(v.mean(0), 300, 5000, 2), bp((m + s).mean(0), 300, 5000, 2)
    g = np.zeros(NN // 48 + 1)
    pw = lambda x: np.convolve(x ** 2, np.ones(3840) / 3840, "same")[::1920] + 1e-12          # 80 ms windows, every 40 ms
    pv, po = 10 * np.log10(pw(vb)), 10 * np.log10(pw(ob))
    for n_, q in enumerate(W):
        want, most = (14.0, 12.0) if n_ >= len(W) - 7 or any(a <= n_ < b for a, b in QUIET) else (10.5, 10.0)        # the last words are the joke, the whisper is soft
        for k in range(int(q["s"] * 25), int(np.ceil(max(q["e"], q["s"] + 0.08) * 25)) + 1):
            if k < len(pv) and pv[k] > -46:
                g[max(0, k * 40 - 40):k * 40 + 40] = np.maximum(g[max(0, k * 40 - 40):k * 40 + 40], np.clip(want - pv[k] + po[k], 0, most))
    w = np.hanning(121); g = np.interp(np.arange(NN) / 48, np.arange(len(g)), np.convolve(g, w / w.sum(), "same"))
    s = s * dbg(-g)[None, :]; m = m * dbg(-0.5 * g)[None, :]
    if not voice:
        v = v * 0
    x = v + m + s
    x = hp(x, 30)
    # gentle glue, then level
    e = follow(x, 0.004, 0.12)
    x = x * dbg(-np.maximum(0, e + 8.0) * 0.25)[None, :]
    for _ in range(4):
        x = limiter(x * dbg(-14.0 - integrated(x)), -1.4)
    x = fades(x, 0.0, 0.006)
    write_wav(A + f"master{tag}.wav", x, 24)
    print("LUFS %.2f  TP %.2f  LRA %.2f" % (integrated(x), true_peak(x), lra(x)))
    # can every word be heard?
    ob = bp((m + s).mean(0), 300, 5000, 2)
    bad = [(round(q["s"], 2), q["w"], round(float(r), 1)) for q, r in room() if r < 8]
    print("words closer than 8 dB to the background:", bad)
    vi = integrated(v) if voice else 0
    print("voice %.1f  music bed %.1f  effects %.1f LUFS" % (vi, integrated(m), integrated(s)))
    q = np.sqrt(np.convolve((x ** 2).mean(0), np.ones(ns(0.15)) / ns(0.15), "same"))
    print("quietest 150 ms: %.1f dB at %.2f s" % (20 * np.log10(q[ns(0.1):-ns(0.1)].min()), (q[ns(0.1):-ns(0.1)].argmin()) / SR + 0.1))


if __name__ == "__main__":
    main()
