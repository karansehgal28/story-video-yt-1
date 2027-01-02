"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V = "/home/claude/jet/wing/voice/"; sys.path.insert(0, "/home/claude/jet/wing"); import plan; END = plan.SPEECH + .30
TEXT = """He glued balloons to the wings / of a brand-new plane. |
"Whose birthday is it?" |
You see, a mountain town / is snowed in, | and it just ran out of coffee. |
He's the youngest engineer / on the job, | and if he doesn't get through, | nobody up there wakes up / till spring. |
His boss takes a normal plane, | with nice smooth wings. |
Then comes the snow cloud, | and something weird happens. |
Big white chunks / start falling off his plane. |
And his boss is thrilled. |
"See? It's falling apart!" |
But that's not his plane. | It's ice. |
You see, in a cold cloud, | ice grows all over the wings, | until the plane / flies like a fridge. |
But ice can't stretch, | and balloons can. |
So his puff up, | and crack, | it all falls off. |
His boss looks out / at his own wings. | They're getting fatter. |
So the coffee lands, | and the whole town wakes up, | just in time to watch / his boss come down. |
They get their coffee hot. | His boss gets his iced."""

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
