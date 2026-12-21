# Fit a new narration recording to the picture's timing.
# 1. Align the new recording to the reference narration (production/voice: voice.wav + words.json, same script) with
#    DTW on MFCC features, so every script word gets a time in the new recording.
# 2. Snap sentence edges to the recording's pauses.
# 3. Place each sentence at the reference sentence start (the picture's cuts and reactions are timed to those),
#    time-compressing it with rubberband (pitch and formants kept) only when it is longer than its slot.
# Writes: <out>/voice.wav (48 kHz, picture length), <out>/words.json (new word times), <out>/fit.md (per-sentence report).
# Usage: python3 fit_narration.py <new.wav> <ref voice.wav> <ref words.json> <SCRIPT.md> <outdir> [total_s]
import json, os, re, subprocess, sys, wave
import numpy as np
from scipy import signal
from scipy.fft import dct

new_p, ref_p, refw_p, script_p, out = sys.argv[1:6]
TOTAL = float(sys.argv[6]) if len(sys.argv) > 6 else 1982 / 30
SR, HOP = 48000, 960  # 50 feature frames per second
os.makedirs(out, exist_ok=True)

def read(p):
    w = wave.open(p); n = w.getnframes(); sw = w.getsampwidth(); ch = w.getnchannels(); sr = w.getframerate()
    raw = w.readframes(n)
    x = np.frombuffer(raw, "<i2").astype(np.float64) / 32768 if sw == 2 else None
    if x is None:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32); v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = np.where(v >= 1 << 23, v - (1 << 24), v) / float(1 << 23)
    x = x.reshape(-1, ch).mean(1)
    assert sr == SR, (p, sr)
    return x

def mfcc(x):
    win = 1200
    f, t, Z = signal.stft(x, SR, nperseg=win, noverlap=win - HOP, nfft=2048, boundary=None)
    P = np.abs(Z) ** 2
    mel = lambda h: 2595 * np.log10(1 + h / 700)
    imel = lambda m: 700 * (10 ** (m / 2595) - 1)
    edges = imel(np.linspace(mel(80), mel(7600), 42))
    fb = np.zeros((40, len(f)))
    for k in range(40):
        lo, c, hi = edges[k], edges[k + 1], edges[k + 2]
        fb[k] = np.clip(np.minimum((f - lo) / (c - lo), (hi - f) / (hi - c)), 0, None)
    M = np.log(fb @ P + 1e-9)
    C = dct(M, axis=0, norm="ortho")[1:14]
    C = (C - C.mean(1, keepdims=True)) / (C.std(1, keepdims=True) + 1e-9)
    e = M.max(0)
    return C.T, e

xn, xr = read(new_p), read(ref_p)
A, en = mfcc(xn)   # new recording (rows)
B, er = mfcc(xr)   # reference (columns)
# DTW: every new frame advances one row; the reference index advances 0, 1 or 2 per row
cost = np.sqrt(np.maximum(0, (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None, :] - 2 * A @ B.T))
n, m = cost.shape
D = np.full((n, m), np.inf); D[0, :40] = cost[0, :40]
bp = np.zeros((n, m), np.int8)
for i in range(1, n):
    prev = D[i - 1]
    c0 = prev
    c1 = np.concatenate([[np.inf], prev[:-1]])
    c2 = np.concatenate([[np.inf, np.inf], prev[:-2]])
    st = np.stack([c0 * 1.0 + 0.0, c1, c2])
    k = st.argmin(0)
    D[i] = cost[i] + st[k, np.arange(m)]
    bp[i] = k
j = int(np.argmin(D[-1, max(0, m - 60):])) + max(0, m - 60)
path_j = np.zeros(n, int)
for i in range(n - 1, -1, -1):
    path_j[i] = j
    j -= int(bp[i, j])
    j = max(j, 0)
fps = SR / HOP
def ref_to_new(t):  # first new-recording time whose aligned reference time reaches t
    idx = np.searchsorted(path_j, t * fps)
    return min(idx, n - 1) / fps

text = open(script_p, encoding="utf-8").read().split("## Script", 1)[1]
toks = text.split()
refw = json.load(open(refw_p, encoding="utf-8"))
assert len(toks) == len(refw)
sent_of, s = [], 0
for tk in toks:
    sent_of.append(s)
    if re.search(r"[.!?]$", tk): s += 1
NS = s
# pauses in the new recording (frames whose loudest band is far below speech)
fr_rms = np.array([np.sqrt(np.mean(xn[i * HOP:(i + 1) * HOP] ** 2) + 1e-12) for i in range(n)])
quiet = 20 * np.log10(fr_rms) < float(os.environ.get("FIT_QUIET_DB", -40.0))   # whispered takes: about -58
def snap(t, side):  # move a sentence edge to the nearest pause edge within 0.45 s
    i0 = int(t * fps); best = None
    for d in range(0, int(0.45 * fps)):
        for i in (i0 - d, i0 + d):
            if 1 <= i < n - 1:
                if side == "start" and quiet[i - 1] and not quiet[i]: best = i; break
                if side == "end" and not quiet[i - 1] and quiet[i]: best = i; break
        if best is not None: break
    return (best if best is not None else i0) / fps

new_w = [ref_to_new(w["s"]) for w in refw]
new_e = [ref_to_new(w["e"]) for w in refw]
S = []
for k in range(NS):
    ids = [i for i in range(len(toks)) if sent_of[i] == k]
    a = snap(new_w[ids[0]], "start") - 0.04
    b = snap(new_e[ids[-1]], "end") + 0.06
    S.append({"ids": ids, "a": max(0.0, a), "b": b, "ta": refw[ids[0]]["s"]})
# FIT_SPANS="1:0.12-2.62,2:3.58-4.86": hand-set source spans (seconds in the new recording) for sentences the DTW
# misplaces (e.g. a long pause the reference doesn't have); words inside are spread evenly by the DTW's relative timing
for item in filter(None, os.environ.get("FIT_SPANS", "").split(",")):
    k, ab = item.split(":"); a, b = map(float, ab.split("-")); sd = S[int(k) - 1]
    ws, we = new_w[sd["ids"][0]], new_e[sd["ids"][-1]]
    for i in sd["ids"]:
        f = lambda t: a + (t - ws) / max(1e-6, we - ws) * (b - a)
        new_w[i], new_e[i] = f(new_w[i]), f(new_e[i])
    sd["a"], sd["b"] = a, b
for k in range(NS - 1):  # sentences must not overlap in the source
    if S[k]["b"] > S[k + 1]["a"]: S[k]["b"] = S[k + 1]["a"]

if os.environ.get("FIT_NATURAL"):
    # natural pace: keep the recording exactly as spoken (no squeezing, no tempo change); the picture is re-timed to it.
    # voice.wav runs from 0.05 s before the first sentence to the end of the last; words.json gives the new times.
    lead = 0.05; off = S[0]["a"] - lead; end = S[-1]["b"] + float(os.environ.get("FIT_TAIL", 0.25))
    y = xn[int(max(0.0, off) * SR): int(end * SR)].copy()
    y *= min(1.0, 0.89 / max(1e-9, np.abs(y).max()))
    with wave.open(os.path.join(out, "voice.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    words = [{"w": refw[i]["w"], "s": round(new_w[i] - off, 3), "e": round(new_e[i] - off, 3)} for i in range(len(refw))]
    json.dump(words, open(os.path.join(out, "words.json"), "w"), indent=0)
    rep = ["Natural pace (no tempo change)", "", "| # | source s | new start s | text |", "|---|---|---|---|"]
    rep += [f"| {k + 1} | {sd['a']:.2f}-{sd['b']:.2f} | {sd['a'] - off:.2f} | {' '.join(toks[i] for i in sd['ids'])[:48]} |" for k, sd in enumerate(S)]
    open(os.path.join(out, "fit.md"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep)); print(f"length {len(y) / SR:.2f} s"); sys.exit(0)

GAP, EARLY, LATE, INNER = 0.10, 0.30, 0.30, 0.10
# time-stretch: "atempo" (WSOLA, built for speech: keeps a voice dry) or "rubberband" (phase vocoder: can sound phasey / echoey on speech)
STRETCH = os.environ.get("FIT_STRETCH", "atempo")
TAIL = float(os.environ.get("FIT_TAIL", 0.25))  # silence left after the last word (0.06: the video ends on it)
def squeeze(sd):
    """the sentence's audio with its inner pauses cut to INNER s; returns (audio, map source-time -> squeezed-time)"""
    a, b = sd["a"], sd["b"]
    fa, fb = int(a * fps), int(b * fps)
    runs, r0 = [], None
    for i in range(fa + 1, fb - 1):
        if quiet[i] and r0 is None: r0 = i
        if not quiet[i] and r0 is not None:
            if (i - r0) / fps > INNER + 0.04: runs.append((r0 / fps, i / fps))
            r0 = None
    keep, t = [], a
    for ra, rb in runs:
        mid = (ra + rb) / 2
        keep.append((t, mid - INNER / 2 + 0.0)); t = mid + INNER / 2
    keep.append((t, b))
    xf = int(0.012 * SR)
    out_a = np.zeros(0); src, dst, acc = [], [], 0.0
    for ka, kb in keep:
        piece = xn[int(ka * SR): int(kb * SR)].copy()
        if len(out_a) >= xf and len(piece) >= xf:
            ramp = np.linspace(0, 1, xf)
            out_a[-xf:] = out_a[-xf:] * (1 - ramp) + piece[:xf] * ramp
            piece = piece[xf:]; acc -= xf / SR
        src += [ka, kb]; dst += [acc, acc + (kb - ka)]
        acc += kb - ka
        out_a = np.concatenate([out_a, piece])
    return out_a, (lambda t, src=src, dst=dst: float(np.interp(t, src, dst)))

segs = [squeeze(sd) for sd in S]
durs = [len(a) / SR for a, _ in segs]
cues = [sd["ta"] - 0.02 for sd in S]
def schedule(T):
    """uniform tempo T; each sentence starts on its cue, or as soon as the previous one is done (up to EARLY before
    its cue); returns starts, per-sentence tempos (bumped locally where a sentence would run past LATE), worst lateness"""
    starts, tempos, prev_end, late = [], [], 0.0, 0.0
    for k in range(NS):
        st = max(prev_end + GAP, cues[k] - EARLY) if prev_end + GAP > cues[k] - EARLY else cues[k]
        st = min(max(st, cues[k] - EARLY), max(st, cues[k]))
        st = cues[k] if prev_end + GAP <= cues[k] else st
        if k == NS - 1: st = max(prev_end + GAP, cues[k] - EARLY)  # the last line takes any room before its cue (the video ends on it)
        lim = (cues[k + 1] + LATE - GAP) if k + 1 < NS else TOTAL - TAIL
        tk = max(T, durs[k] / max(0.3, lim - st))
        starts.append(st); tempos.append(tk); late = max(late, st - cues[k])
        prev_end = st + durs[k] / tk
    return starts, tempos, late
best = None
for T in np.arange(1.0, 1.36, 0.005):
    st, tp, late = schedule(T)
    score = T + 3 * (max(tp) - T) + 10 * max(0, late - LATE)  # gentlest tempo that stays even and on cue
    if best is None or score < best[0]: best = (score, T, st, tp)
_, T, starts, tempos = best
if os.environ.get("FIT_T"):  # force a base tempo; sentences that still do not fit get their own (local) speed-up
    T = float(os.environ["FIT_T"]); starts, tempos, _ = schedule(T)
y = np.zeros(int(TOTAL * SR) + SR)
words, rep = [], [f"Uniform tempo {T:.3f}", "", "| # | raw s | squeezed s | tempo | start vs cue s | text |", "|---|---|---|---|---|---|"]
for k, sd in enumerate(S):
    seg, tmap = segs[k]; start, tempo = starts[k], tempos[k]
    if tempo > 1.0005:
        tmp_in, tmp_out = os.path.join(out, "_seg.wav"), os.path.join(out, "_seg_fit.wav")
        with wave.open(tmp_in, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(seg, -1, 1) * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_in, "-af", (f"atempo={tempo:.4f}" if STRETCH == "atempo" else f"rubberband=tempo={tempo:.4f}:pitch=1:formant=preserved:pitchq=quality:window=standard:smoothing=on"),
                        tmp_out], check=True)
        seg = read(tmp_out)
    fade = int(0.008 * SR)
    seg = seg.copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    i0 = int(start * SR)
    y[i0: i0 + len(seg)] += seg[: len(y) - i0]
    for i in sd["ids"]:
        words.append({"w": refw[i]["w"], "s": round(start + tmap(new_w[i]) / tempo, 3), "e": round(start + tmap(new_e[i]) / tempo, 3)})
    rep.append(f"| {k + 1} | {sd['a']:.2f}-{sd['b']:.2f} | {sd['b'] - sd['a']:.2f} | {durs[k]:.2f} | {tempo:.3f} | {start - cues[k]:+.2f} | {' '.join(toks[i] for i in sd['ids'])[:48]} |")
y = y[: int(round(TOTAL * SR))]
y *= min(1.0, 0.89 / max(1e-9, np.abs(y).max()))  # time-stretching can raise peaks: scale to -1 dBFS, never clip
with wave.open(os.path.join(out, "voice.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
json.dump(words, open(os.path.join(out, "words.json"), "w"), indent=0)
open(os.path.join(out, "fit.md"), "w").write("\n".join(rep) + "\n")
for f in ("_seg.wav", "_seg_fit.wav"):
    if os.path.exists(os.path.join(out, f)): os.remove(os.path.join(out, f))
print("\n".join(rep))
