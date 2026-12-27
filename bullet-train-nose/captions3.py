"""Word-timed captions: plain Inter, white with a black outline, one to three words at a time."""
import json
import re
import sys

import numpy as np
import skia

sys.path.insert(0, "/home/claude/jet/train")
import plan

END = plan.SPEECH + plan.REAL          # the words leave when the bang comes

W, H = 1080, 1920
FPS = 30
Y = 0.705
F = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
LINK = {"a", "an", "the", "to", "of", "his", "into", "at", "on", "and", "for", "as", "so", "it's", "is", "in", "or", "but", "he", "if", "their", "your", "like", "are", "out", "by", "every", "they'll", "it'll", "keep", "doesn't"}


def cards(path="/home/claude/jet/train/voice/lines.json"):
    J = json.load(open(path))
    out = []
    for L in J["lines"]:
        ws = [dict(q) for q in L["words"]]
        if L["who"].startswith("b"):
            ws[0]["w"] = "\u201c" + ws[0]["w"].lstrip('"\u201c'); ws[-1]["w"] = ws[-1]["w"].rstrip('"\u201d') + "\u201d"
        g, cur = [], []
        for i, q in enumerate(ws):
            t = " ".join([c["w"] for c in cur] + [q["w"]])
            stop = cur and (re.search(r"[.,?!\u201d]$", cur[-1]["w"]) or len(cur) >= 3 or len(t) > 15 or q["s"] - cur[-1]["s"] > 0.75)
            if stop:
                g.append(cur); cur = []
            cur.append(q)
        g.append(cur)
        # never leave a small linking word hanging at the end of a card
        for i in range(len(g) - 1):
            while len(g[i]) > 1 and g[i][-1]["w"].lower().strip("\u201c") in LINK and len(g[i + 1]) < 3 and len(" ".join(c["w"] for c in [g[i][-1]] + g[i + 1])) <= 17:
                g[i + 1].insert(0, g[i].pop())
        out += [dict(text=" ".join(c["w"] for c in k), s=k[0]["s"]) for k in g]
    for i, c in enumerate(out):
        c["f0"] = int(round(c["s"] * FPS))
    for i, c in enumerate(out):
        c["f1"] = out[i + 1]["f0"] if i + 1 < len(out) else int(round(END * FPS))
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
