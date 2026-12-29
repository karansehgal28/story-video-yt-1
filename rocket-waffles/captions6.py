"""Word-timed captions: plain Inter, white with a black outline, one to three words at a time."""
import json
import re
import sys

import numpy as np
import skia

sys.path.insert(0, "/home/claude/jet/rkt")
import plan

END = plan.SPEECH + plan.REAL          # the words leave when the bang comes

W, H = 1080, 1920
FPS = 30
Y = 0.762                                                  # below the middle of the action, above the buttons of the Shorts player
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
# the cards, split by hand so that no joke is read before it is heard
CARDS = """He bolted | four giant | metal waffles | onto a | brand-new | rocket. | And when his | boss sees it, | he bites | his pen in half. |
\u201cIs that | a rocket | or | breakfast?\u201d | You see, | his company | is building | the first | rocket that | can land | on a ship. |
And if it works, | they can stop | dumping | every rocket | in the sea. | He's the | youngest engineer | on the job, | and if it misses, | he's paying | for it. |
But he won't | take off | a single waffle. | The other | engineers keep | theirs smooth, | the way it's | always been done. |
Theirs make | the front page, | while his makes | the breakfast | menu. | Soon the | whole country | calls it | Breakfast, | and it gets | one customer. | A syrup | company. |
Then comes | the big day, | and something | weird happens. | His rocket | comes back. | Nothing's | broken. | Nobody hit | the wrong button. | And his boss | is thrilled. |
\u201cSee? | It's so ugly, | even space | sent it back!\u201d | You see, | a falling | rocket has | no steering | wheel. | His | has four. |
He tilts them, | and the wind | pushes | the rocket | sideways, | like your hand | out a car | window. | A solid plate | would catch | the wind | like a door. | His lets it | through. |
So his | lands right | on the ship, | and he doesn't | pay a cent. | But a smooth | rocket lands | wherever it | feels like. |
And the next one | joins his boss | for breakfast, | right as | he cuts into | his waffles."""


def cards(path="/home/claude/jet/rkt/voice/lines.json"):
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
