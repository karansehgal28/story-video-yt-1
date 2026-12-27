"""Stand-in narration of the bullet train script (Kokoro), one file per line, to time the pictures before the real voice arrives."""
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M = "/home/claude/jet/voice/models/"
LINES = [
 ("n", "He bolted a nose longer than a bus onto a brand-new train."),
 ("n", "His boss goes bright red."),
 ("b", "Is that a train, or Pinocchio?!"),
 ("n", "You see, it's supposed to be the fastest train in the world, and the nose just ate the front seats."),
 ("n", "But he won't cut off a single inch."),
 ("n", "So everybody takes the old trains with the short, round noses, and his leaves with one passenger."),
 ("n", "A bird."),
 ("n", "Then comes the first tunnel, and something weird happens."),
 ("n", "His train doesn't make a sound."),
 ("n", "His boss is thrilled."),
 ("b", "See? It's so slow you can't even hear it!"),
 ("n", "So he leans into the tunnel to listen for the next one."),
 ("n", "But the next one has a round nose."),
 ("n", "The long nose slips in like a bird diving without a splash."),
 ("n", "The round one goes in like a cork, and all that air has only one way out."),
 ("n", "And that's why"),
]
if __name__ == "__main__":
    k = Kokoro(M + "kokoro-v1.0.onnx", M + "voices-v1.0.bin"); os.makedirs("s1", exist_ok=True); tot = 0
    for i, (w, t) in enumerate(LINES):
        a, sr = k.create(t, voice="am_fenrir", speed=1.28, lang="en-us")
        e = np.convolve(np.abs(a), np.ones(240) / 240, "same"); idx = np.nonzero(e > e.max() * 0.02)[0]; a = a[max(0, idx[0] - 200): idx[-1] + 900]
        sf.write(f"s1/{i:02d}.wav", a, sr); tot += len(a) / sr; print(i, w, round(len(a) / sr, 2), t, flush=True)
    print("speech total", round(tot, 2), "words", sum(len(t.split()) for _, t in LINES))
