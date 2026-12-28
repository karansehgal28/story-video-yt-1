"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V, END = "/home/claude/jet/car/voice/", 69.74
TEXT = """He sawed a hole in a / brand-new supercar | and stuck a giant fan in it. |
And when his boss sees it, / he spits out his coffee. |
The fan spits it back. |
"Is that a supercar / or a hair dryer?" |
You see, his company is building / the lightest supercar in the world. |
Even the screws are on a diet. |
He's the youngest engineer on the job, | and he just made it heavier. |
But he won't take out / a single blade. |
The other engineers put / a giant wing on theirs, | the way it's always been done. |
Theirs turn every head, | while his blows the mayor's hair / into the sea. |
Soon the whole town / calls it the hair dryer, | and it gets one customer. |
A wet poodle. |
Then comes race day, / and something weird happens. |
His car starts to sink. |
The tires aren't flat. |
The poodle only had a salad. |
And his boss is thrilled. |
"See? It's so heavy / it can't even stand up!" |
You see, his fan sucks the air / from under the car, | so it grips the road / like a vacuum cleaner. |
But a wing only works / when you're fast. |
Brake for a corner, / and it lets go. |
So his car takes the first corner / like it's on rails, | and the other one just keeps going, | right as his boss waves goodbye / with both hands."""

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
