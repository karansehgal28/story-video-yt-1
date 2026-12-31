"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V = "/home/claude/jet/ship/voice/"; sys.path.insert(0, "/home/claude/jet/ship"); import plan; END = plan.SPEECH + .30
TEXT = """He put the nose on / a brand-new ship backwards. |
"Do you put your pants on / backwards too?" |
You see, a hundred men / on an oil rig | just ran out of toilet paper. |
And the first ship / to get there wins. |
He's the youngest engineer on the job, | and if he loses, | his ship gets melted / into frying pans. |
His boss takes the normal ship, | the best captain, / and a head start. |
Then comes the storm, | and something weird happens. |
Halfway there, his boss sees him / coming the other way. |
And his boss is thrilled. |
"See? He's going the wrong way!" |
But he's not lost. | He's on his way home. |
You see, a normal nose / climbs every wave, | then belly-flops, / so it has to crawl. |
His leans back, / so it glides right through, | like scissors / through wrapping paper. |
So a hundred men / can finally sit down. |
And the biggest belly flop | comes right as his boss / sits down on the toilet."""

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
