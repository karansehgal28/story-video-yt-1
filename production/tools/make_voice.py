# Synthesize the approved script with Piper (offline) and estimate word timings.
# Words: phoneme-weighted within each sentence's speech span; sentence gaps fixed. Output 48 kHz 16-bit mono.
import json, re, sys, wave, subprocess, warnings
warnings.filterwarnings("ignore")
import numpy as np
from piper import PiperVoice, SynthesisConfig
ROOT = sys.argv[1]; MODEL = sys.argv[2]; LS = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
txt = open(f"{ROOT}/SCRIPT.md", encoding="utf-8").read().split("## Script", 1)[1].strip()
sents = [s.strip() for line in txt.splitlines() if line.strip() for s in re.split(r"(?<=[.?!])\s+", line.strip()) if s.strip()]
v = PiperVoice.load(MODEL); sr = v.config.sample_rate
cfg = SynthesisConfig(length_scale=LS, noise_scale=0.5, noise_w_scale=0.6)
GAP_SENT, GAP_LINE, LEAD = 0.16, 0.22, 0.05
out = [np.zeros(int(LEAD * sr), np.float32)]; t = LEAD; words = []
def vowel_weight(w):
    ph = "".join(sum(v.phonemize(w), []))
    ph = re.sub(r"[ˈˌ\s]", "", ph)
    return max(1, len(ph))
for i, s in enumerate(sents):
    a = np.concatenate([c.audio_float_array for c in v.synthesize(s, syn_config=cfg)])
    env = np.convolve(np.abs(a), np.ones(int(.01 * sr)) / int(.01 * sr), "same"); thr = env.max() * 0.04
    idx = np.where(env > thr)[0]; s0, s1 = idx[0], idx[-1]
    a = a[max(0, s0 - int(.01 * sr)): s1 + int(.03 * sr)]
    # word spans: phoneme weights; punctuation adds a small pause weight
    toks = s.split(); wts = [vowel_weight(re.sub(r"[^\w'-]", "", w) or w) for w in toks]
    pause = [1.5 if re.search(r"[,;:]$", w) else 0 for w in toks]
    tot = sum(wts) + sum(pause); dur = len(a) / sr; c = t
    for w, k, p in zip(toks, wts, pause):
        d = dur * k / tot; words.append({"w": re.sub(r"[^\w'-]", "", w), "s": round(c, 3), "e": round(c + d * .96, 3)}); c += d + dur * p / tot
    out.append(a); t += dur
    gap = GAP_SENT if i + 1 < len(sents) else 0.35
    out.append(np.zeros(int(gap * sr), np.float32)); t += gap
y = np.concatenate(out); y = y / np.abs(y).max() * 0.89
tmp = f"{ROOT}/voice/voice_{sr}.wav"
with wave.open(tmp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-ar", "48000", "-af", "aresample=resampler=soxr", f"{ROOT}/voice/voice.wav"], check=True)
json.dump(words, open(f"{ROOT}/voice/words.json", "w"), indent=0)
print(f"{len(sents)} sentences, {len(words)} words, {t:.2f} s, {len(words)/t:.2f} w/s")
