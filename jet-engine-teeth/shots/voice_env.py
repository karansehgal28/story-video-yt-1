"""How far open a talking mouth should be, read off the narration itself."""
import json
import os

import numpy as np

import timemap

_e = None
P = "/home/claude/jet/voice/mix.wav"


def at(t):
    global _e
    t = timemap.new(t)
    if _e is None:
        import wave
        f = P if os.path.exists(P) else None
        if f is None:
            return 0.5
        w = wave.open(f); sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, w.getnchannels()).mean(1) / 32768
        h = sr // 100
        r = np.sqrt(np.convolve(x * x, np.ones(h * 3) / (h * 3), "same"))[::h]
        ref = np.percentile(r[r > 0.005], 92)
        _e = np.clip(r / ref, 0, 1) ** 0.75
    i = min(len(_e) - 1, max(0, int(round(t * 100))))
    return float(_e[i])
