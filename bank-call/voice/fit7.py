"""Karan's recording -> trimmed take (only silence is cut, the voice keeps its speed), word times, clean loud voice track."""
import json, sys
import numpy as np, soundfile as sf
sys.path[:0] = ["/home/claude/jet/bnk/voice", "/home/claude/jet/voice"]
import subprocess, tone
from hand import LINES
V = "/home/claude/jet/bnk/voice/"; SR = 48000
raw = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", V + "take.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
W0 = json.load(open(V + "raw2.json")); n = len(raw) / SR
def level(x, ms=20): k = int(SR * ms / 1000); return np.sqrt(np.convolve(x * x, np.ones(k) / k, "same") + 1e-12)
def quiet(x):
    e = level(x)[:: SR // 200]; th = .018 * np.percentile(e, 95) / .25; q = np.concatenate([[0], (e < th).astype(int), [0]]); d = np.diff(q); return [(a / 200, b / 200) for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if b - a >= 12]
Q = quiet(raw); e = level(raw, 10)[:: SR // 200]
WANT = {0: .20, 1: .16, 2: .16, 3: .18, 4: .18, 5: .16, 6: .16, 7: .20, 8: .20, 9: .16, 10: .20, 11: .20, 12: .28, 13: .34, 14: .24, 15: .20, 16: .16, 17: .20}      # pause after line i
cuts = []; 
for i, w in WANT.items():
    a0 = [x for x in W0 if x[0] == i][-1][3]; b0 = [x for x in W0 if x[0] == i + 1][0][2]; a, b = min(Q, key=lambda q: abs(q[1] - b0) + abs(q[0] - a0)); m = b - a - w
    if m > .02: i0, i1, k = int((a + .03) * 200), int((b - .03) * 200), int(m * 200); c = [e[j:j + k].max() for j in range(i0, max(i0 + 1, i1 - k + 1))]; j = i0 + int(np.argmin(c)); cuts.append((j / 200, (j + k) / 200))
start = max(0, Q[0][1] - .02) if Q and Q[0][0] < .02 else 0.0; end = min(n, (Q[-1][0] if Q[-1][1] > n - .03 else n) + .10)
keep = []; at = start
for a, b in cuts: keep.append((at, a)); at = b
keep.append((at, end)); f = int(.006 * SR); y = np.zeros(0, np.float32)
for a, b in keep: s = raw[int(round(a * SR)):int(round(b * SR))].copy(); u = np.linspace(0, 1, f, dtype=np.float32); s[:f] *= u; s[-f:] *= u[::-1]; y = np.concatenate([y, s])
def mp(t): o = 0.0; [None for _ in ()]; return sum(max(0.0, min(t, b) - a) for a, b in keep)
L = []; nn = len(y) / SR
for i, t in enumerate(LINES): ws = [dict(w=w, s=round(mp(a), 3), e=round(mp(b), 3)) for q, w, a, b in W0 if q == i]; L.append(dict(i=i, who="n", text=t, words=ws, s=ws[0]["s"], e=ws[-1]["e"]))
json.dump(dict(total=round(nn, 3), lines=L), open(V + "lines.json", "w"), indent=1); json.dump([[[w["w"], w["s"], w["e"]] for w in l["words"]] for l in L], open(V + "words.json", "w"))
sf.write(V + "take_48k.wav", y, SR, subtype="PCM_24"); x, pk = tone.power(y, L, {}); N = int((nn + 1.5) * SR); x = np.pad(x[:N], (0, max(0, N - len(x)))); sf.write(V + "vo.wav", np.clip(x, -1, 1), SR, subtype="PCM_16"); sf.write(V + "vo_n.wav", np.clip(x, -1, 1), SR, subtype="PCM_16")
print("recording %.2f s -> %.2f s, %d pauses trimmed, last word ends %.2f, %.0f words a minute, peak %.2f" % (n, nn, len(cuts), L[-1]["e"], 251 / L[-1]["e"] * 60, pk))
