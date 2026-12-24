"""Stand-in narration (Kokoro). One file per line so pauses and shots can be timed freely."""
import json, sys, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = "/home/claude/jet/voice/"
LINES = [
 ("n", "He cut zigzag teeth into a brand-new jet engine."),
 ("n", "You see, his company is building the most powerful engines it's ever made, for a giant new passenger jet."),
 ("n", "And if they work, they'll fly all over the world."),
 ("n", "He's the youngest engineer on the job."),
 ("n", "And when his boss sees teeth where a smooth ring should be, he goes bright red."),
 ("b", "Is that an engine, or a bread knife?!"),
 ("n", "But he won't file down a single tooth."),
 ("n", "The other engineers keep theirs perfectly smooth, the way it's always been done."),
 ("n", "On the test stand, theirs push at full strength, while his comes out a bit weaker."),
 ("n", "The whole factory starts calling it the bread knife, and nobody wants it on their plane."),
 ("n", "Then takeoff day comes, and something weird happens."),
 ("n", "His engine starts hissing."),
 ("n", "At low power, a soft hiss."),
 ("n", "At half power, like air out of a tire, and his boss is thrilled."),
 ("b", "Great! Now your engine whistles too!"),
 ("n", "Meanwhile, behind the smooth engines, the blast is slamming into the still air like a wave hitting a wall."),
 ("n", "At full power, his teeth twist the blast into tiny, gentle swirls."),
 ("n", "Swirl after swirl."),
 ("n", "And next to him, the smooth engine roars so hard every window shakes, right as his boss pulls off his earmuffs."),
]
if __name__ == "__main__":
    nv, bv, sp, tag = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    k = Kokoro(D + "models/kokoro-v1.0.onnx", D + "models/voices-v1.0.bin")
    print(sorted(v for v in k.get_voices() if v[:2] in ("am", "bm")))
    os.makedirs(D + tag, exist_ok=True)
    tot = 0
    for i, (w, t) in enumerate(LINES):
        a, sr = k.create(t, voice=nv if w == "n" else bv, speed=sp if w == "n" else sp * 1.0, lang="en-us")
        e = np.convolve(np.abs(a), np.ones(240) / 240, "same")
        idx = np.nonzero(e > e.max() * 0.02)[0]
        a = a[max(0, idx[0] - 200): idx[-1] + 900]
        sf.write(D + f"{tag}/{i:02d}.wav", a, sr)
        tot += len(a) / sr
        print(i, w, round(len(a) / sr, 2), t[:50], flush=True)
    print("speech total", round(tot, 2))
