"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V, END = "/home/claude/jet/rkt/voice/", 72.03 + .85
TEXT = """He bolted four giant metal waffles / onto a brand-new rocket. |
And when his boss sees it, / he bites his pen in half. |
"Is that a rocket / or breakfast?" |
You see, his company is building / the first rocket | that can land on a ship. |
And if it works, they can stop / dumping every rocket in the sea. |
He's the youngest engineer on the job, | and if it misses, / he's paying for it. |
But he won't take off / a single waffle. |
The other engineers keep theirs smooth, | the way it's always been done. |
Theirs make the front page, | while his makes the breakfast menu. |
Soon the whole country / calls it Breakfast, | and it gets one customer. |
A syrup company. |
Then comes the big day, | and something weird happens. |
His rocket comes back. |
Nothing's broken. | Nobody hit the wrong button. |
And his boss is thrilled. |
"See? It's so ugly, | even space sent it back!" |
You see, a falling rocket / has no steering wheel. |
His has four. |
He tilts them, and the wind / pushes the rocket sideways, | like your hand / out a car window. |
A solid plate would catch / the wind like a door. |
His lets it through. |
So his lands right on the ship, | and he doesn't pay a cent. |
But a smooth rocket lands / wherever it feels like. |
And the next one joins his boss / for breakfast, | right as he cuts / into his waffles."""

n = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
words = [w for q in json.load(open(V + "lines.json"))["lines"] for w in q["words"]]
cues, k = [], 0
for c in TEXT.split("|"):
    rows = [" ".join(r.split()) for r in c.split("/")]
    for w in " ".join(rows).split():
        assert n(w) == n(words[k]["w"]), (w, words[k]["w"])
        k += 1
    cues.append([words[k - len(" ".join(rows).split())]["s"], words[k - 1]["e"], rows])
assert k == len(words)


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


out = []
for i, (s, e, rows) in enumerate(cues):
    nxt = cues[i + 1][0] if i + 1 < len(cues) else END + 0.034
    e = nxt - 0.034 if nxt - e < 0.6 else e + 0.4        # hold until one frame before the next one, unless there is a real pause
    out.append(f"{i + 1}\n{stamp(s)} --> {stamp(e)}\n" + "\n".join(rows) + "\n")
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(out))
print(len(cues), "subtitles,", k, "words")
