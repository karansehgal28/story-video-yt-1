"""One recorded narration file -> word times, cleaned-up voice tracks, and the time map that moves the film to it.
take.py <audio file> [settings.json]      The voice is never sped up or slowed down.
settings: {"most": longest pause kept (s), "pauses": [[moment in the recording, pause to keep there (s)], ...], "special": {"line number": dB louder or quieter}, "words": {"word number": start (s) in the trimmed take}, "lift": [[from, to, dB], ...], "cuts": {"written time of a scene change": word number it should land on}}"""
import difflib
import glob
import json
import re
import subprocess
import sys

import numpy as np
import sherpa_onnx
import soundfile as sf

V = "/home/claude/jet/voice/"
sys.path.insert(0, V)
import fit
import tone

SR = 48000
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def decode(p, sr, af="anull"):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", af, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


def level(x, sr, ms=20):
    n = int(sr * ms / 1000)
    return np.sqrt(np.convolve(x * x, np.ones(n) / n, "same") + 1e-12)


def quiet(x, sr, th=None):
    """Silent stretches as (start, end) in seconds."""
    e = level(x, sr)[:: sr // 200]
    th = th or 0.018 * np.percentile(e, 95) / 0.25
    q = np.concatenate([[0], (e < th).astype(int), [0]]); d = np.diff(q)
    return [(a / 200, b / 200) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if b - a >= 12]


def shorten(x, sr, most, pauses=()):
    """Cuts dead air at both ends, and the quietest part out of pauses that are longer than wanted; words are left alone."""
    Q = quiet(x, sr); n = len(x) / sr; e = level(x, sr, 10)[:: sr // 200]
    a0 = Q[0][1] - 0.02 if Q and Q[0][0] < 0.02 else 0.0
    a1 = Q[-1][0] + 0.12 if Q and Q[-1][1] > n - 0.02 else n
    keep, at, off, moved = [], max(0.0, a0), max(0.0, a0), []
    for a, b in Q:
        want = next((w for t, w in pauses if a - 0.02 <= t <= b + 0.02), most)
        m = b - a - want
        if a > a0 + 0.05 and b < min(a1, n - 0.02) and m > 0.02:
            i0, i1, k = int((a + 0.03) * 200), int((b - 0.03) * 200), max(1, int(m * 200))
            c = [e[i:i + k].max() for i in range(i0, max(i0 + 1, i1 - k + 1))]; i = i0 + int(np.argmin(c))
            keep.append((at, i / 200)); at = (i + k) / 200; off += k / 200; moved.append("%.2f:-%.2f(%d dB)" % (a, k / 200, 20 * np.log10(min(c) + 1e-9)))
    keep.append((at, min(a1, n))); f = int(0.006 * sr); out = np.zeros(0, np.float32)
    for a, b in keep:
        y = x[int(round(a * sr)):int(round(b * sr))].copy(); u = np.linspace(0, 1, f, dtype=np.float32); y[:f] *= u; y[-f:] *= u[::-1]; out = np.concatenate([out, y])
    print("pauses trimmed:", len(keep) - 1, " length %.2f s -> %.2f s\n " % (n, len(out) / sr), " ".join(moved))
    return out


def hear(x):
    """Words with start times. x at 16 kHz."""
    d = glob.glob(V + "models/sherpa-onnx-nemo-parakeet*")[0]
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{d}/encoder.int8.onnx", decoder=f"{d}/decoder.int8.onnx", joiner=f"{d}/joiner.int8.onnx", tokens=f"{d}/tokens.txt", model_type="nemo_transducer", num_threads=4)
    cut, last = [0.0], 0.0
    for a, b in quiet(x, 16000):
        m = (a + b) / 2
        if m - last > 6 and b - a > 0.12:
            cut.append(m); last = m
    cut.append(len(x) / 16000); W = []
    for a, b in zip(cut[:-1], cut[1:]):
        s = rec.create_stream(); s.accept_waveform(16000, np.concatenate([np.zeros(3200, np.float32), x[int(a * 16000):int(b * 16000)], np.zeros(4800, np.float32)])); rec.decode_stream(s)
        new = True
        for tok, ts in zip(s.result.tokens, s.result.timestamps):
            if new or tok.startswith((" ", "\u2581")):
                W.append([tok.strip(" \u2581"), a + float(ts) - 0.2]); new = False
            else:
                W[-1][0] += tok
    return [w for w in W if norm(w[0])]


def main(path, cfg={}):
    y = shorten(decode(path, SR), SR, cfg.get("most", 0.5), cfg.get("pauses", ()))
    sf.write(V + "take_48k.wav", y, SR, subtype="PCM_24")
    H = hear(decode(V + "take_48k.wav", 16000)); J = json.load(open(V + "lines_v7.json"))
    S = [(i, w["w"]) for i, L in enumerate(J["lines"]) for w in L["words"]]
    sm = difflib.SequenceMatcher(a=[norm(w) for _, w in S], b=[norm(h[0]) for h in H], autojunk=False); st = [None] * len(S)
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag == "equal":
            for k in range(a1 - a0):
                st[a0 + k] = H[b0 + k][1]
        else:
            print("script:", " ".join(w for _, w in S[a0:a1]) or "-", " | heard:", " ".join(h[0] for h in H[b0:b1]) or "-", "at %.2f" % (H[min(b0, len(H) - 1)][1]))
            if a1 > a0 and b1 > b0:
                st[a0] = H[b0][1]
    ok = [k for k, q in enumerate(st) if q is not None]; print("words placed: %d of %d" % (len(ok), len(S)))
    n = len(y) / SR; st = np.interp(range(len(S)), ok + [len(S)], [st[k] for k in ok] + [n])
    st = np.maximum.accumulate(np.maximum(0, np.array(st) - 0.03)); st[0] = 0.0
    deep = level(y, SR, 10)
    for a, b in quiet(y, SR):                                      # a word after a pause starts where the sound starts
        if deep[int(a * SR):int(b * SR)].min() > 0.0013:             # a soft consonant or a whisper, not a pause
            continue
        k = int(np.searchsorted(st, a - 0.05))
        if 0 < k < len(st) and st[k] < b:
            st[k] = b - 0.02
            while k + 1 < len(st) and st[k + 1] < st[k] + 0.08:
                st[k + 1] = st[k] + 0.08; k += 1
    for i, t in cfg.get("words", {}).items():                      # starts set by hand (whispers)
        st[int(i)] = t
    e = level(y, SR); th = np.percentile(e, 95) * 0.06; k = 0
    for L in J["lines"]:
        for w in L["words"]:
            a, b = st[k], (st[k + 1] if k + 1 < len(S) else n); z = np.flatnonzero(e[int(a * SR):int(b * SR)] > th)
            w["s"], w["e"] = round(float(a), 3), round(float(min(b, a + (z[-1] / SR + 0.02 if len(z) else b - a))), 3); k += 1
        L["s"], L["e"] = L["words"][0]["s"], L["words"][-1]["e"]
    J["tag"], J["total"] = "take", round(n, 3); json.dump(J, open(V + "lines.json", "w"), indent=1)
    fit.build(cuts=cfg.get("cuts", {}))
    import importlib, timemap; importlib.reload(timemap)
    for a, b, db in cfg.get("lift", ()):                           # a swallowed syllable gets some help
        t = np.arange(len(y)) / SR; y = y * 10 ** (db / 20 * np.clip(np.minimum((t - a) / 0.03 + 1, (b - t) / 0.03 + 1), 0, 1))
    N = int((timemap.END + 0.4) * SR); x, pk = tone.power(y, J["lines"], {int(k): v for k, v in cfg.get("special", {}).items()}); x = np.pad(x[:N], (0, max(0, N - len(x))))
    print("voice peak before the soft ceiling %.2f" % pk)
    m = np.zeros(N)                                                # 1 while the boss is being quoted
    for i, L in enumerate(J["lines"]):
        if L["who"].startswith("b"):
            m[int((L["s"] - 0.01) * SR):int((J["lines"][i + 1]["s"] - 0.01) * SR)] = 1
    m = np.convolve(m, np.ones(480) / 480, "same")
    sf.write(V + "vo_n.wav", x * (1 - m), SR, subtype="PCM_16"); sf.write(V + "vo_b.wav", x * m, SR, subtype="PCM_16"); sf.write(V + "mix.wav", np.clip(x, -1, 1), SR, subtype="PCM_16")
    W = [w for L in J["lines"] for w in L["words"]]; g = [b["s"] - a["e"] for a, b in zip(W[:-1], W[1:])]
    print("pace %.0f words a minute, pauses over 0.25 s: %d, longest %.2f s" % (len(W) / W[-1]["e"] * 60, sum(q > 0.25 for q in g), max(g)))


if __name__ == "__main__":
    main(sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {})
