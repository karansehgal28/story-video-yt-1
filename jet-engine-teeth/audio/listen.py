"""Transcribe the finished soundtrack, to prove every word can be heard over the effects."""
import glob, sys, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
d = glob.glob("/home/claude/jet/voice/models/sherpa-onnx-nemo-parakeet*")[0]
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f"{d}/encoder.int8.onnx", decoder=f"{d}/decoder.int8.onnx", joiner=f"{d}/joiner.int8.onnx", tokens=f"{d}/tokens.txt", model_type="nemo_transducer", num_threads=2)
a, sr = sf.read(sys.argv[1], dtype="float32")
b = resample_poly(a.mean(1) if a.ndim == 2 else a, 1, 3).astype(np.float32)
for t0, t1 in ((0, 17.2), (17.1, 34.4), (34.3, 46.3), (46.2, 64)):
    s = rec.create_stream(); s.accept_waveform(16000, np.concatenate([np.zeros(3200, np.float32), b[int(t0 * 16000):int(t1 * 16000)], np.zeros(6400, np.float32)])); rec.decode_stream(s)
    print(f"[{t0:.0f}-{t1:.0f}]", s.result.text)
