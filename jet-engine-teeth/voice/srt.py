"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V, END = "/home/claude/jet/voice/", 68.12
TEXT = """He cut zigzag teeth / into a brand-new jet engine. |
You see, his company is building / the most powerful engines it's ever made, | for a giant new passenger jet. |
And if they work, / they'll fly all over the world. |
He's the youngest engineer on the job. |
And when his boss sees teeth / where a smooth ring should be, | he goes bright red. |
"Is that an engine / or a bread knife?" |
But he won't file down / a single tooth. |
The other engineers keep theirs / perfectly smooth, | the way it's always been done. |
On the test stand, / theirs push at full strength, | while his comes out a bit weaker. |
The whole factory starts calling it / the bread knife, | and nobody wants it on their plane. |
Then takeoff day comes, / and something weird happens. |
His engine starts hissing. |
At low power, a soft hiss. |
At half power, / like air out of a tire, | and his boss is thrilled. |
"Great. Now your engine / whistles too." |
Meanwhile, behind the smooth engines, / the blast is slamming into the still air | like a wave hitting a wall. |
At full power, / his teeth twist the blast | into tiny, gentle swirls. |
Swirl after swirl. |
And next to him, / the smooth engine roars so hard | every window shakes, | right as his boss pulls off / his earmuffs."""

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
