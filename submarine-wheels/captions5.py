"""Word-timed captions: plain Inter, white with a black outline, one to three words at a time."""
import json
import re
import sys

import numpy as np
import skia

sys.path.insert(0, "/home/claude/jet/sub")
import plan

END = plan.SPEECH + plan.REAL          # the words leave when the bang comes

W, H = 1080, 1920
FPS = 30
Y = 0.762                                                  # below the middle of the action, above the buttons of the Shorts player
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
# the cards, split by hand so that no joke is read before it is heard
CARDS = """He took | the wheels | off his | boss's truck | and bolted | them onto | a brand-new | submarine. | And when his | boss sees it, | he swallows | his whistle. |
\u201cIs that | a submarine | or a | shopping cart?\u201d | You see, | his company | is building | the deepest | submarine | in the world, | to fix | a cable | that snapped. |
And if it works, | the whole island | gets its | internet back. | He's the | youngest engineer | on the job, | and if he's wrong, | he's fired. | But he won't | take off | a single wheel. |
The other | engineers keep | theirs smooth | like a whale, | the way it's | always been done. | Theirs is | twice as fast, | while his gets | a parking ticket. |
Soon the | whole island | calls it | the shopping cart, | and it gets | one sailor. | He lost a bet. | Then comes | the big dive, | and something | weird happens. |
His submarine | sinks | to the bottom | and stays there. | No alarm. | No call | for help. | And his boss | is thrilled. | \u201cSee? | It's so bad | it can't even | swim!\u201d |
You see, | it's all mud | down there, | and his wheels | roll right | over it | to the cable. | But the smooth one | lies down | to grab it, | and gets stuck | like a boot. |
So he fixes | the cable, | and every phone | on the island | goes ping. | And when | the mud lets go, | the smooth one | flies up | like soap, | right as | his boss goes live | to take | the credit."""


def cards(path="/home/claude/jet/sub/voice/lines.json"):
    n = lambda w: re.sub(r"[^a-z0-9]", "", w.lower()); W_ = [q for L in json.load(open(path))["lines"] for q in L["words"]]; out, k = [], 0
    for c in CARDS.split("|"):
        t = c.split()
        for a, q in zip(t, W_[k:k + len(t)]): assert n(a) == n(q["w"]), (a, q["w"])
        out.append(dict(text=" ".join(t), s=W_[k]["s"])); k += len(t)
    assert k == len(W_)
    for c in out: c["f0"] = int(round(c["s"] * FPS))
    for i, c in enumerate(out): c["f1"] = out[i + 1]["f0"] if i + 1 < len(out) else int(round(END * FPS))
    return [c for c in out if c["f1"] > c["f0"]]


_tf = None


def picture(text, size=94):
    """RGBA (premultiplied, float) strip and its top y."""
    global _tf
    if _tf is None:
        _tf = skia.Typeface.MakeFromFile(F)
    f = skia.Font(_tf, size); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True)
    w = f.measureText(text)
    if w > 960:
        f.setSize(size * 960 / w); w = 960
    h = 260
    s = skia.Surface.MakeRasterN32Premul(W, h); c = s.getCanvas(); c.clear(0)
    b = skia.TextBlob.MakeFromString(text, f)
    x, y = (W - w) / 2, 160
    p = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(130, 0, 0, 0)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))
    p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(16); c.drawTextBlob(b, x, y + 7, p)
    p = skia.Paint(AntiAlias=True, Color=skia.ColorBLACK, Style=skia.Paint.kStroke_Style, StrokeWidth=17, StrokeJoin=skia.Paint.kRound_Join); c.drawTextBlob(b, x, y, p)
    c.drawTextBlob(b, x, y, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    a = np.frombuffer(s.makeImageSnapshot().tobytes(), np.uint8).reshape(h, W, 4).astype(np.float32)
    return a[..., [2, 1, 0]], a[..., 3:4] / 255.0, int(H * Y) + 34 - 160


class Captions:
    def __init__(self):
        self.c = cards(); self.k = {}

    def put(self, img, i):
        """img: uint8 RGB full frame, changed in place."""
        for c in self.c:
            if c["f0"] <= i < c["f1"]:
                if c["text"] not in self.k:
                    self.k[c["text"]] = picture(c["text"])
                rgb, a, y = self.k[c["text"]]
                h = rgb.shape[0]
                img[y:y + h] = np.clip(img[y:y + h] * (1 - a) + rgb + 0.5, 0, 255).astype(np.uint8)
                return img
        return img


if __name__ == "__main__":
    for c in cards():
        print("%.2f %2d fr  %s" % (c["s"], c["f1"] - c["f0"], c["text"]))
