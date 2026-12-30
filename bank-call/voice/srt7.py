"""Subtitles file with timing (for YouTube's own subtitles), timed from voice/lines.json. srt.py <out.srt>
In TEXT, | starts a new subtitle and / starts its second line. The words must be the script's words, so a new take only needs a new run."""
import json, re, sys

V, END = "/home/claude/jet/bnk/voice/", 72.88
TEXT = """He's about to steal ten million dollars / with a phone call. |
You see, this bank has a secret room | that sends money all over the world, | and all you need is a secret code. |
They change it every single day, / so nobody can ever guess it. |
But nobody can ever / remember it either, | so they stick it on the wall. |
And he's just the computer guy, | so when he walks in, / everybody says hi. |
He reads the wall, says bye, / and walks right back out. |
Then he calls that same room, | says he's Mike / from another department, | and reads them their own code. |
And they send ten million dollars / to New York. |
No gun, no mask, | and he never even / touches the money. |
But ten million dollars / in a bank account | is really easy to find. |
So he turns it into diamonds, | and now eight million dollars / weighs about as much as a car tire. |
He puts them in his suitcase / and flies home. |
And a whole week goes by, | and the bank still has no idea. |
All he has to do now / is keep his mouth shut. |
Except he goes to his old lawyer / for help, | and his old lawyer / calls the FBI. |
Then the FBI has to call the bank | and tell them / they've been robbed. |
So they arrest him, | and he's looking at / ten years in prison. |
But until the judge decides, / they let him go home. |
So he picks another bank, | and tries the exact same thing."""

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
