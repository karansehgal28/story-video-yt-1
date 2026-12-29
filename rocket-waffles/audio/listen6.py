"""Transcribe the finished soundtrack, to prove every word can be heard over the music and effects. listen.py <file 48 kHz>"""
import difflib, glob, json, re, sys, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
V = "/home/claude/jet/voice/"; T = "/home/claude/jet/rkt/voice/"
d = glob.glob(V + "models/sherpa-onnx-nemo-parakeet*")[0]
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{d}/encoder.int8.onnx", decoder=f"{d}/decoder.int8.onnx", joiner=f"{d}/joiner.int8.onnx", tokens=f"{d}/tokens.txt", model_type="nemo_transducer", num_threads=2)
a, sr = sf.read(sys.argv[1], dtype="float32")
b = resample_poly(a.mean(1) if a.ndim == 2 else a, 1, 3).astype(np.float32)
L = json.load(open(T + "lines.json"))["lines"]
heard = []
for i, j in ((0, 2), (2, 5), (5, 7), (7, 9), (9, 11), (11, 15), (15, 17), (17, 19), (19, 22), (22, 25)):                      # a few lines at a time, cut at the sentence breaks
    t0, t1 = max(0, L[i]["s"] - 0.12), (L[j]["s"] - 0.03 if j < len(L) else len(b) / 16000)
    s = rec.create_stream(); s.accept_waveform(16000, np.concatenate([np.zeros(3200, np.float32), b[int(t0 * 16000):int(t1 * 16000)], np.zeros(6400, np.float32)])); rec.decode_stream(s)
    print(f"[{t0:.0f}-{t1:.0f}]", s.result.text); heard += s.result.text.split()
n = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); S = [w["w"] for q in L for w in q["words"]]
for t, i, j, k, m in difflib.SequenceMatcher(a=[n(w) for w in S], b=[n(w) for w in heard], autojunk=False).get_opcodes():
    if t != "equal":
        print("  script:", " ".join(S[i:j]) or "-", "| heard:", " ".join(heard[k:m]) or "-")
