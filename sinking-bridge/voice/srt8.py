"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V = "/home/claude/jet/bridge/voice/"; sys.path.insert(0, "/home/claude/jet/bridge"); import plan; END = plan.SPEECH + .30
TEXT = """He built a brand-new bridge / that sinks. |
"So how do I get to work? | With a snorkel?" |
You see, the tallest ship / in the world is coming, | and two bridges / are in its way. |
He's the youngest engineer / on the job, | and if it hits his, | the whole town / has to swim to work. |
His boss's bridge lifts up, / higher than the church. |
Then comes the ship, | and something weird happens. |
His bridge is gone. | No road. No railing. | Nothing. |
And his boss is thrilled. |
"See? It's so ugly, / it's hiding!" |
But it's not hiding. | It's ducking. |
You see, a bridge that lifts / is like a doorway. | Sooner or later, / somebody's too tall. |
His drops to the bottom, | so there's nothing above it / but sky. |
So the tallest ship in the world / sails right over his, | and gets stuck / under his boss's. |
Then his boss parks / his new car on it, | to see how it works. |
He hears another ship, | and suddenly remembers..."""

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
