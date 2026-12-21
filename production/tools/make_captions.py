# Captions for "The War Over One Pig": words.json timing + the script's own spelling and punctuation -> ASS file.
# Style: Inter SemiBold, white, thin dark outline + soft shadow, 1-3 words per caption, centred in the lower third.
# Usage: python3 make_captions.py <SCRIPT.md> <words.json> <out.ass> [voice.wav]
#   voice.wav (optional): a caption that would start in a pause moves to the voice onset (within 0.4 s)
import json, re, sys

script, words_path, out = sys.argv[1:4]
text = open(script, encoding="utf-8").read().split("## Script", 1)[1]
toks = text.split()
words = json.load(open(words_path, encoding="utf-8"))
assert len(toks) == len(words), (len(toks), len(words))

MAXW, MAXC, HARD = 3, 18, 24  # aim for <= 3 words / 18 characters; never more than 24 characters
# words a caption should not end on (they lean on the next word)
WEAK = {"a", "an", "the", "to", "of", "on", "in", "at", "into", "with", "and", "but", "so", "one", "his", "your", "their",
        "is", "are", "was", "were", "it's", "that", "said", "for", "over", "about", "until", "each", "who", "he", "both", "two", "won't"}
merged, cur = [], []
for i, (tok, w) in enumerate(zip(toks, words)):
    cur.append((tok, w))
    txt = " ".join(t for t, _ in cur)
    nxt = toks[i + 1] if i + 1 < len(toks) else ""
    end_sent = bool(re.search(r"[.!?]$", tok)); soft = bool(re.search(r"[,;:]$", tok))
    weak = re.sub(r"[^\w']", "", tok).lower() in WEAK
    full = len(cur) >= MAXW or len(txt) >= MAXC
    fits_next = len(txt + " " + nxt) <= HARD
    if end_sent or soft or (full and not weak) or (full and weak and not fits_next):
        ends_next = bool(nxt) and bool(re.search(r"[.,!?;:]$", nxt))
        if not end_sent and not soft and ends_next:
            if fits_next and len(cur) < 4:
                continue  # the phrase's last word joins this caption instead of standing alone
            if len(cur) >= 2:  # too long to join: carry this caption's last word over to the next one
                merged.append(cur[:-1]); cur = cur[-1:]
                continue
        merged.append(cur); cur = []
if cur: merged.append(cur)

def ts(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def clean(s):  # keep the script's words, drop sentence-final full stops and commas for a calm look
    return re.sub(r"[.,;:]+$", "", s)

onset = None
if len(sys.argv) > 4:
    import wave
    import numpy as np
    w = wave.open(sys.argv[4]); SR = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(1) / 32768
    voiced = lambda t: 20 * np.log10(np.sqrt(np.mean(x[int(t * SR): int((t + 0.05) * SR)] ** 2)) + 1e-9) > -40
    def onset(t):
        """if a pause starts within 0.2 s of t (the previous word fading out), move t to where the voice resumes"""
        steps = [t + 0.05 * k for k in range(0, 10)]
        quiet = next((k for k in range(0, 5) if not voiced(steps[k])), None)
        if quiet is None: return t
        back = next((k for k in range(quiet + 1, 10) if voiced(steps[k])), None)
        return steps[back] - 0.03 if back is not None else t
starts = [c[0][1]["s"] - 0.03 for c in merged]
if onset:
    starts = [onset(t) for t in starts]
lines = []
for i, c in enumerate(merged):
    a = starts[i]
    b = starts[i + 1] if i + 1 < len(merged) else c[-1][1]["e"] + 0.4
    b = min(b, c[-1][1]["e"] + 0.6)  # do not linger through pauses
    txt = " ".join(t for t, _ in c[:-1]) + (" " if len(c) > 1 else "") + clean(c[-1][0])
    lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{txt}")

head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1440
PlayResY: 2560
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter SemiBold,120,&H00FFFFFF,&H00FFFFFF,&H00241726,&H80000000,0,0,0,0,100,100,0,0,1,6,4,2,110,110,700,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(out, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")
print(f"{len(lines)} captions")
