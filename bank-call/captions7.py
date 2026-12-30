"""Word-timed captions: plain Inter, white with a black outline, one to three words at a time."""
import json
import re
import sys

import numpy as np
import skia

sys.path.insert(0, "/home/claude/jet/bnk")
import plan

END = plan.END          # the last words stay until the film starts again

W, H = 1080, 1920
FPS = 30
Y = 0.762                                                  # below the middle of the action, above the buttons of the Shorts player
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
# the cards, split by hand so that no joke is read before it is heard
CARDS = """He's about | to steal | ten million | dollars with | a phone call. | You see, | this bank has | a secret room | that sends | money | all over | the world, | and all you | need is a | secret code. |
They change it | every | single day, | so nobody can | ever guess it. | But nobody can | ever remember | it either, | so they | stick it | on the wall. | And he's just | the computer | guy, | so when he | walks in, | everybody | says hi. |
He reads | the wall, | says bye, | and walks | right back out. | Then he calls | that same room, | says he's Mike | from another | department, | and reads them | their own code. |
And they send | ten million | dollars | to New York. | No gun, | no mask, | and he never | even touches | the money. | But ten million | dollars in a | bank account | is really | easy to find. |
So he turns it | into diamonds, | and now | eight million | dollars | weighs about | as much as | a car tire. | He puts them | in his suitcase | and flies home. |
And a whole | week goes by, | and the bank | still has | no idea. | All he has | to do now | is keep his | mouth shut. |
Except he goes | to his old | lawyer for help, | and his old | lawyer calls | the FBI. | Then the FBI | has to call | the bank and | tell them | they've been | robbed. |
So they | arrest him, | and he's | looking at | ten years | in prison. | But until the | judge decides, | they let him | go home. |
So he picks | another bank, | and tries | the exact | same thing."""


def cards(path="/home/claude/jet/bnk/voice/lines.json"):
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
