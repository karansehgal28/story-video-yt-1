"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V, END = "/home/claude/jet/sub/voice/", 69.74
TEXT = """He took the wheels / off his boss's truck | and bolted them onto / a brand-new submarine. |
And when his boss sees it, / he swallows his whistle. |
"Is that a submarine / or a shopping cart?" |
You see, his company is building / the deepest submarine in the world, | to fix a cable that snapped. |
And if it works, the whole island / gets its internet back. |
He's the youngest engineer on the job, | and if he's wrong, he's fired. |
But he won't take off / a single wheel. |
The other engineers keep theirs / smooth like a whale, | the way it's always been done. |
Theirs is twice as fast, | while his gets a parking ticket. |
Soon the whole island / calls it the shopping cart, | and it gets one sailor. |
He lost a bet. |
Then comes the big dive, / and something weird happens. |
His submarine sinks to the bottom / and stays there. |
No alarm. | No call for help. |
And his boss is thrilled. |
"See? It's so bad / it can't even swim!" |
You see, it's all mud down there, | and his wheels roll right over it / to the cable. |
But the smooth one lies down / to grab it, | and gets stuck like a boot. |
So he fixes the cable, | and every phone on the island / goes ping. |
And when the mud lets go, | the smooth one flies up like soap, | right as his boss goes live / to take the credit."""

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
