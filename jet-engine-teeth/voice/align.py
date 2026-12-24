"""Line up the script with the takes: word starts/ends per line, then place the lines on the timeline."""
import json, re, sys, difflib, glob
import numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
from tts import LINES, D
tag = sys.argv[1]
GAPS = [.30, .16, .14, .16, .22, .30, .24, .16, .22, .24, .30, .36, .22, .22, .30, .20, .22, .30, .0]
SHOW = [t.replace("engine, or", "engine or").replace("?!", "?") for _, t in LINES]
SHOW[14] = "Great. Now your engine whistles too."
d = glob.glob(D + "models/sherpa-onnx-nemo-parakeet*")[0]
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{d}/encoder.int8.onnx", decoder=f"{d}/decoder.int8.onnx", joiner=f"{d}/joiner.int8.onnx",
                                                    tokens=f"{d}/tokens.txt", model_type="nemo_transducer", num_threads=4)
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
out, t0 = [], 0.0
for i, ((who, _), txt) in enumerate(zip(LINES, SHOW)):
    a, sr = sf.read(f"{D}{tag}/{i:02d}.wav", dtype="float32")
    b = resample_poly(a, 2, 3).astype(np.float32) if sr == 24000 else a
    s = rec.create_stream(); s.accept_waveform(16000, np.concatenate([np.zeros(3200, np.float32), b, np.zeros(4800, np.float32)])); rec.decode_stream(s)
    heard = []
    for tok, ts in zip(s.result.tokens, s.result.timestamps):
        if tok.startswith((" ", "▁")) or not heard:
            heard.append([tok.strip(" ▁"), float(ts) - 0.2])
        else:
            heard[-1][0] += tok
    heard = [h for h in heard if norm(h[0])]
    sw = txt.split()
    sm = difflib.SequenceMatcher(a=[norm(w) for w in sw], b=[norm(h[0]) for h in heard], autojunk=False)
    st = [None] * len(sw)
    for m in sm.get_matching_blocks():
        for k in range(m.size):
            st[m.a + k] = heard[m.b + k][1]
    dur = len(a) / sr
    if st[0] is None:
        st[0] = 0.0
    miss = [w for w, q in zip(sw, st) if q is None]
    idx = [k for k, q in enumerate(st) if q is not None]
    st = list(np.interp(range(len(sw)), idx + ([len(sw)] if idx[-1] < len(sw) - 1 else []), [st[k] for k in idx] + ([dur] if idx[-1] < len(sw) - 1 else [])))
    st = [max(0.0, q - 0.03) for q in st]
    # energy gives real word ends before pauses
    e = np.sqrt(np.convolve(a ** 2, np.ones(480) / 480, "same")); thr = e.max() * 0.05
    W = []
    for k, w in enumerate(sw):
        e0, e1 = st[k], (st[k + 1] if k + 1 < len(sw) else dur)
        q = e[int(e0 * sr): int(e1 * sr)]
        z = np.nonzero(q > thr)[0]
        end = e0 + (z[-1] / sr + 0.02 if len(z) else e1 - e0)
        W.append(dict(w=w, s=round(t0 + e0, 3), e=round(t0 + min(end, e1), 3)))
    out.append(dict(i=i, who=who, text=txt, s=round(t0, 3), e=round(t0 + dur, 3), words=W))
    print(i, round(t0, 2), round(t0 + dur, 2), "MISS" if miss else "", miss, " ".join(f"{q['w']}@{q['s']:.2f}" for q in W), flush=True)
    t0 += dur + GAPS[i]
json.dump(dict(tag=tag, total=round(t0, 3), lines=out), open(D + "lines.json", "w"), indent=1)
print("TOTAL", round(t0, 2))
