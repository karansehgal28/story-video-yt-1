"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V, END = "/home/claude/jet/train/voice/", 63.75
TEXT = """He bolted a nose longer than a bus / onto a brand-new train. |
And when his boss sees it, / he goes bright red. |
"Is that a train / or Pinocchio?" |
You see, his company is building / the fastest train in the world, | straight through / the mountains of Japan. |
And if it works, / it'll even beat the plane. |
He's the youngest engineer on the job, | and the nose just ate / the front seats. |
But he won't cut off / a single inch. |
The other engineers keep theirs / short and round, | the way it's always been done. |
Theirs have room for everybody, | while his leaves grandma / on the platform. |
Soon the whole country / calls it Pinocchio, | and it leaves with one passenger. |
A bird. |
Then comes the first tunnel, / and something weird happens. |
His train doesn't make a sound. |
No windows rattle. |
The cat doesn't even wake up. |
And his boss is thrilled. |
"See? It's so slow / you can't even hear it!" |
You see, his long nose / lets the air slip right past. |
But a round one goes into the tunnel / like a cork, | and all that air / has only one way out. |
So when the next round train slams in, | the other end goes off like a cannon, | right as his boss leans in to listen."""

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
