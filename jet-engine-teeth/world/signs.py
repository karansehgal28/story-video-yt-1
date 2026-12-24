"""Painted signs, labels, dials and posters used inside the 3D sets."""
import math
import os
import random
import sys

import numpy as np
import skia
from PIL import Image

sys.path.insert(0, "/home/claude/jet/art")
from ink import FONTS, INK, Art, col, mix, oval, poly, rrect, smooth, xf

OUT = "/home/claude/jet/tex/gen/"
os.makedirs(OUT, exist_ok=True)
F = dict(alfa="alfa-slab-one-latin-400-normal.ttf", bebas="bebas-neue-latin-400-normal.ttf", russo="russo-one-latin-400-normal.ttf",
         stat="staatliches-latin-400-normal.ttf", hand="patrick-hand-latin-400-normal.ttf", mark="permanent-marker-latin-400-normal.ttf",
         o5="oswald-latin-500-normal.ttf", o6="oswald-latin-600-normal.ttf", o7="oswald-latin-700-normal.ttf", o4="oswald-latin-400-normal.ttf")


class Sheet:
    """Pixel canvas (y down)."""

    def __init__(self, w, h, bg=None):
        self.w, self.h = w, h
        self.s = skia.Surface(w, h)
        self.c = self.s.getCanvas()
        self.c.clear(col(bg) if bg else 0)
        self.fc = {}

    def p(self, color, a=1.0, w=None, blur=0, cap=True):
        q = skia.Paint(Color=col(color, a), AntiAlias=True)
        if w:
            q.setStyle(skia.Paint.kStroke_Style)
            q.setStrokeWidth(w)
            if cap:
                q.setStrokeCap(skia.Paint.kRound_Cap)
                q.setStrokeJoin(skia.Paint.kRound_Join)
        if blur:
            q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return q

    def rect(self, x, y, w, h, color, a=1.0, r=0, stroke=None, blur=0):
        rr = skia.Rect.MakeXYWH(x, y, w, h)
        self.c.drawRoundRect(rr, r, r, self.p(color, a, stroke, blur))

    def circ(self, x, y, r, color, a=1.0, stroke=None, blur=0):
        self.c.drawCircle(x, y, r, self.p(color, a, stroke, blur))

    def line(self, pts, color, w, a=1.0, blur=0):
        pa = skia.Path()
        pa.moveTo(*pts[0])
        for q in pts[1:]:
            pa.lineTo(*q)
        self.c.drawPath(pa, self.p(color, a, w, blur))

    def path(self, pa, color, a=1.0, w=None, blur=0):
        self.c.drawPath(pa, self.p(color, a, w, blur))

    def font(self, f, size):
        if f not in self.fc:
            self.fc[f] = skia.Typeface.MakeFromFile(FONTS + F.get(f, f))
        ft = skia.Font(self.fc[f], size)
        ft.setEdging(skia.Font.Edging.kAntiAlias)
        ft.setSubpixel(True)
        return ft

    def width(self, s, f, size, track=0):
        return self.font(f, size).measureText(s) + track * (len(s) - 1)

    def text(self, s, x, y, size, color, f="bebas", center=True, a=1.0, track=0, fit=None, rot=0, blur=0):
        if fit:
            w = self.width(s, f, size, track)
            if w > fit:
                size *= fit / w
                track *= fit / w
        ft = self.font(f, size)
        w = self.width(s, f, size, track)
        self.c.save()
        self.c.translate(x, y)
        self.c.rotate(rot)
        xx = -w / 2 if center else 0
        q = self.p(color, a, None, blur)
        if track:
            for ch in s:
                self.c.drawString(ch, xx, 0, ft, q)
                xx += ft.measureText(ch) + track
        else:
            self.c.drawString(s, xx, 0, ft, q)
        self.c.restore()
        return size

    def grain(self, amt=6, seed=0, cloud=8):
        a = self.arr()
        r = np.random.default_rng(seed)
        n = r.normal(0, amt, a.shape[:2])
        big = np.asarray(Image.fromarray((r.random((max(2, self.h // 160), max(2, self.w // 160))) * 255).astype(np.uint8)).resize((self.w, self.h), Image.BICUBIC), float)
        n = n + (big - 128) / 128 * cloud
        a = a.astype(float)
        a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255)
        self.a = a.astype(np.uint8)
        return self

    def arr(self):
        if hasattr(self, "a"):
            return self.a
        im = self.s.makeImageSnapshot()
        return im.toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)

    def save(self, name, alpha=False):
        a = self.arr()
        im = Image.fromarray(a, "RGBA")
        (im if alpha else im.convert("RGB")).save(OUT + name)
        print(name, im.size)


def wing(S, cx, cy, s, color, a=1.0):
    """Company mark: a wing sweeping out of a turbine ring."""
    S.c.save()
    S.c.translate(cx, cy)
    S.c.scale(s, s)
    S.circ(-0.55, 0, 0.42, color, a, stroke=0.13)
    for k in range(8):
        t = k * math.pi / 4 + 0.2
        S.line([(-0.55 + 0.09 * math.cos(t), 0.09 * math.sin(t)), (-0.55 + 0.33 * math.cos(t + 0.5), 0.33 * math.sin(t + 0.5))], color, 0.06, a)
    for i, (y, L) in enumerate(((-0.36, 1.55), (-0.12, 1.30), (0.12, 1.02), (0.36, 0.72))):
        pa = skia.Path()
        pa.moveTo(0.02 - 0.02 * i, y - 0.09)
        pa.lineTo(L, y - 0.09 - 0.05)
        pa.quadTo(L - 0.12, y + 0.10, L - 0.42, y + 0.09)
        pa.lineTo(0.02 - 0.02 * i, y + 0.09)
        pa.close()
        S.path(pa, color, a)
    S.c.restore()


def hazard():
    S = Sheet(1600, 200, "#f2b21c")
    for i in range(-2, 14):
        x = i * 140
        S.path(poly([(x, 200), (x + 70, 200), (x + 270, 0), (x + 200, 0)]), "#16161a")
    S.grain(5, 1).save("hazard.png")


def banner():
    S = Sheet(3000, 760, "#c8302c")
    S.rect(0, 0, 3000, 60, "#f4e9d2"); S.rect(0, 700, 3000, 60, "#f4e9d2")
    S.rect(0, 74, 3000, 12, "#f4e9d2"); S.rect(0, 674, 3000, 12, "#f4e9d2")
    S.text("OUR MOST POWERFUL", 1500, 340, 250, "#fff6e2", "alfa", track=10, fit=2700)
    S.text("ENGINE EVER", 1500, 610, 290, "#ffd24a", "alfa", track=14, fit=2700)
    S.grain(5, 2, 10).save("banner.png")


def poster():
    """The company's idea of a perfect engine: a smooth ring."""
    S = Sheet(1100, 1500, "#efe3c8")
    S.rect(40, 40, 1020, 1420, "#0f5f6b")
    S.rect(62, 62, 976, 1376, "#efe3c8", stroke=6)
    for k in range(28):
        t = 2 * math.pi * k / 28
        S.path(poly([(550, 660), (550 + 900 * math.cos(t), 660 + 900 * math.sin(t)), (550 + 900 * math.cos(t + 0.11), 660 + 900 * math.sin(t + 0.11))]), "#17808d", 0.55)
    S.rect(0, 0, 40, 1500, "#efe3c8"); S.rect(1060, 0, 40, 1500, "#efe3c8"); S.rect(0, 0, 1100, 40, "#efe3c8"); S.rect(0, 1460, 1100, 40, "#efe3c8")
    S.circ(550, 660, 372, "#0a3b44")
    S.circ(550, 660, 352, "#f7f3ea")
    S.circ(550, 660, 352, "#9fb0b8", stroke=10)
    S.circ(550, 660, 292, "#16262c")
    for k in range(18):
        t = 2 * math.pi * k / 18
        S.line([(550 + 95 * math.cos(t), 660 + 95 * math.sin(t)), (550 + 280 * math.cos(t + 0.35), 660 + 280 * math.sin(t + 0.35))], "#50707c", 24)
    S.circ(550, 660, 100, "#c58c4f"); S.circ(550, 660, 60, "#e8b679")
    pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(550 - 322, 660 - 322, 550 + 322, 660 + 322), 200, 70)
    S.path(pa, "#ffffff", 0.9, w=20)
    S.text("SMOOTH", 550, 262, 220, "#ffd24a", "alfa", fit=880)
    S.text("IS THE ONLY WAY", 550, 1210, 130, "#fff6e2", "stat", fit=880, track=6)
    S.text("CHECK EVERY RING", 550, 1340, 84, "#ffd24a", "o6", track=8, fit=880)
    S.grain(5, 3, 9).save("poster.png")


def safety():
    S = Sheet(900, 1200, "#ffcf33")
    S.rect(30, 30, 840, 1140, "#17131f", stroke=14, r=30)
    S.rect(60, 60, 780, 220, "#17131f", r=16)
    S.text("SAFETY FIRST", 450, 225, 160, "#ffcf33", "alfa", fit=700)
    S.circ(450, 620, 180, "#17131f"); S.circ(450, 620, 152, "#ffffff")
    hat = skia.Path(); hat.addArc(skia.Rect.MakeLTRB(268, 380, 632, 740), 180, 180); hat.close()
    S.path(hat, "#17131f"); S.path(xf(hat, 0, 0.86, 0.84, 63, 86), "#f08a24")
    S.rect(230, 545, 440, 50, "#17131f", r=25); S.rect(246, 558, 408, 24, "#f08a24", r=12)
    S.circ(395, 660, 20, "#17131f"); S.circ(505, 660, 20, "#17131f")
    pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(385, 640, 515, 730), 20, 140); S.path(pa, "#17131f", w=14)
    S.text("HARD HATS ON", 450, 950, 150, "#17131f", "bebas", fit=760, track=4)
    S.text("NO RUNNING", 450, 1090, 120, "#17131f", "bebas", fit=760, track=6)
    S.grain(5, 5, 9).save("safety.png")


def bays():
    for i, t in enumerate(("BAY 1", "BAY 2", "BAY 3", "BAY 4")):
        S = Sheet(700, 300, "#0f3a44")
        S.rect(16, 16, 668, 268, "#fff1d6", stroke=10, r=20)
        S.text(t, 350, 220, 210, "#fff1d6", "bebas", track=10)
        S.grain(4, 7 + i, 8).save(f"bay{i + 1}.png")


def bignum():
    S = Sheet(1400, 500)
    wing(S, 235, 250, 180, "#fff1d6", 0.92)
    S.text("HUFF & PUFF", 975, 245, 190, "#fff1d6", "alfa", fit=740, a=0.92)
    S.text("JET ENGINES", 975, 400, 150, "#fff1d6", "stat", fit=740, a=0.92, track=10)
    S.save("wallmark.png", alpha=True)


def cowl_logo():
    for nm, c in (("logo_teal.png", "#0f7f8c"), ("logo_org.png", "#d9531a")):
        S = Sheet(1200, 420)
        wing(S, 215, 210, 160, c)
        S.text("HUFF & PUFF", 850, 225, 150, c, "alfa", fit=640)
        S.text("JET ENGINES", 850, 335, 100, c, "stat", fit=640, track=12)
        S.save(nm, alpha=True)


def dial(name, title, zones, lo="", hi="", ticks=11, dark=False, a0=140, a1=400, marks=None):
    """Round dial face; needle is a separate 3D part. Angles: degrees clockwise from +x (y down)."""
    n = 1000
    bg, fg = ("#14181d", "#f3ead6") if dark else ("#f7f0df", "#17131f")
    S = Sheet(n, n, bg)
    c = n / 2
    for f0, f1, colr in zones:
        pa = skia.Path()
        pa.addArc(skia.Rect.MakeLTRB(c - 372, c - 372, c + 372, c + 372), a0 + (a1 - a0) * f0, (a1 - a0) * (f1 - f0))
        q = S.p(colr, 1, 78, cap=False)
        q.setStrokeCap(skia.Paint.kButt_Cap)
        S.c.drawPath(pa, q)
    for i in range(ticks * 2 - 1):
        t = math.radians(a0 + (a1 - a0) * i / (ticks * 2 - 2))
        r0, w = (300, 16) if i % 2 == 0 else (322, 8)
        S.line([(c + r0 * math.cos(t), c + r0 * math.sin(t)), (c + 336 * math.cos(t), c + 336 * math.sin(t))], fg, w)
    S.circ(c, c, 430, fg, stroke=12)
    S.text(title, c, c + 235, 150, fg, "alfa", fit=430)
    for f, t in (marks or []):
        an = math.radians(a0 + (a1 - a0) * f)
        S.text(t, c + 225 * math.cos(an), c + 225 * math.sin(an) + 26, 76, fg, "o6")
    if lo:
        S.text(lo, c - 265, c + 330, 70, fg, "o6")
        S.text(hi, c + 265, c + 330, 70, fg, "o6")
    S.grain(3, 11, 5).save(name)


def floor_sign():
    S = Sheet(1400, 400)
    S.text("KEEP CLEAR", 700, 300, 320, "#f2b21c", "bebas", track=16, a=0.9)
    S.save("keepclear.png", alpha=True)


if __name__ == "__main__":
    hazard(); banner(); poster(); safety(); bays(); bignum(); cowl_logo(); floor_sign()
    dial("dial_thrust.png", "THRUST", [(0, 0.30, "#d83a2e"), (0.30, 0.68, "#f2b21c"), (0.68, 1.0, "#2fa84f")])
    dial("dial_noise.png", "NOISE", [(0, 0.35, "#2fa84f"), (0.35, 0.70, "#f2b21c"), (0.70, 1.0, "#d83a2e")])


def livery(name, base="#f4f2ec", stripe="#d23a1e", stripe2="#f2b21c", text="HUFF & PUFF", primer=False):
    """Fuselage wrap: u runs nose (0) to tail (1), v runs round the hull from belly through the right side, crown and left side."""
    W, H = 8192, 2048
    S = Sheet(W, H, base if not primer else "#7fae6a")
    side = {0: H * 0.25, 1: H * 0.75}           # v centre of right and left sides
    r = random.Random(4)
    if primer:
        for i in range(26):
            x = i * W / 26
            c = r.choice(["#7fae6a", "#86b672", "#769f60", "#9fbf7c", "#8aa87a"])
            S.rect(x, 0, W / 26 + 1, H, c)
        for i in range(9):
            S.rect(r.uniform(0, W), r.uniform(0, H * 0.9), r.uniform(120, 420), r.uniform(90, 260), r.choice(["#c9ced4", "#b9c0c8", "#d6c27a"]), 0.9)
    else:
        S.rect(0, 0, W, H * 0.10, "#cfd3d6"); S.rect(0, H * 0.90, W, H * 0.10, "#cfd3d6")
        for s in (0, 1):
            y = side[s]
            sg = 1 if s == 0 else -1            # up is +v on the right side, -v on the left
            pa = skia.Path()
            pa.moveTo(0, y - sg * 95); pa.cubicTo(W * 0.35, y - sg * 105, W * 0.66, y - sg * 90, W * 0.80, y + sg * 190)
            pa.lineTo(W, y + sg * 520); pa.lineTo(W, y - sg * 330); pa.cubicTo(W * 0.8, y - sg * 200, W * 0.4, y - sg * 165, 0, y - sg * 128); pa.close()
            S.path(pa, stripe)
            pb = skia.Path()
            pb.moveTo(0, y - sg * 135); pb.cubicTo(W * 0.4, y - sg * 172, W * 0.8, y - sg * 215, W, y - sg * 350)
            pb.lineTo(W, y - sg * 405); pb.cubicTo(W * 0.8, y - sg * 252, W * 0.4, y - sg * 196, 0, y - sg * 152); pb.close()
            S.path(pb, stripe2)
    pl = "#9aa0a4" if not primer else "#5f8a4c"
    for i in range(1, 30):
        S.line([(i * W / 30, 0), (i * W / 30, H)], pl, 3, 0.75)
    for v in (0.06, 0.16, 0.36, 0.44, 0.56, 0.64, 0.84, 0.94):
        S.line([(0, v * H), (W, v * H)], pl, 3, 0.65)
    for i in range(1, 30):                       # rivet dots along the seams
        for j in range(0, H, 22):
            S.circ(i * W / 30 - 9, j, 2.2, pl, 0.7)
    for s in (0, 1):
        y = side[s]; sg = 1 if s == 0 else -1
        # cabin windows and doors
        x = W * 0.125
        while x < W * 0.815:
            q = x / W
            if any(abs(q - d) < 0.013 for d in (0.140, 0.31, 0.585, 0.80)):
                x += 74; continue
            S.rect(x - 17, y + sg * 28 - 26, 34, 52, "#6f7a82", r=15)
            S.rect(x - 13, y + sg * 28 - 22, 26, 44, "#101a26" if not primer else "#26331f", r=12)
            S.rect(x - 10, y + sg * 28 - (18 if sg < 0 else -6), 9, 14, "#6fa6c9", 0.55, r=4)
            x += 74
        for d in (0.140, 0.31, 0.585, 0.80):
            S.rect(d * W - 48, y - 105, 96, 200, "#7a8288", stroke=7, r=22)
            S.rect(d * W - 12, y + sg * 30 - 18, 24, 34, "#101a26", r=9)
        # name, mirrored correctly for each side
        if not primer:
            S.c.save()
            S.c.translate(W * 0.225, y + sg * 175)
            # on the right side of the hull the nose points right in the viewer's eyes
            S.c.scale(-1 if s == 0 else 1, 1 if s == 1 else -1)
            S.c.scale(1, 1)
            S.text(text, 0, 50, 190, stripe, "alfa")
            S.c.restore()
    # cockpit glass: two panes a side wrapping round the nose
    for s in (0, 1):
        y = H * 0.5; sg = -1 if s == 0 else 1
        for i, (x0, x1, a0, a1) in enumerate(((0.0335, 0.0520, 8, 128), (0.0385, 0.0590, 140, 232), (0.0500, 0.0690, 244, 318))):
            pa = skia.Path()
            pa.moveTo(x0 * W, y + sg * a0); pa.lineTo(x1 * W, y + sg * (a0 + 6)); pa.lineTo((x1 + 0.003) * W, y + sg * (a1 - 14)); pa.lineTo((x0 + 0.004) * W, y + sg * a1); pa.close()
            S.path(pa, "#5b646b", w=20); S.path(pa, "#0d1520")
    S.grain(2.5, 21, 4).save(name)


def wingskin(name="wingskin.png", base="#cfd4d8", primer=False):
    """u root to tip, v leading edge (0) to trailing edge (1)."""
    S = Sheet(4096, 1024, base if not primer else "#86b672")
    if primer:
        r = random.Random(8)
        for i in range(12):
            S.rect(i * 342, 0, 342, 1024, r.choice(["#7fae6a", "#8dbb78", "#c9ced4", "#769f60"]))
    pl = "#8e969c"
    S.rect(0, 0, 4096, 95, "#e8ebee")
    for x in range(0, 4096, 290):
        S.line([(x, 95), (x, 760)], pl, 4, 0.8)
        for y in range(100, 760, 20):
            S.circ(x + 9, y, 2.4, pl, 0.8)
    for y in (95, 330, 560, 760):
        S.line([(0, y), (4096, y)], pl, 5, 0.9)
    for x0, x1 in ((60, 1180), (1230, 2350), (2420, 3700)):
        S.rect(x0, 770, x1 - x0, 250, "#c2c8cd", r=6); S.rect(x0, 770, x1 - x0, 250, "#6d757b", stroke=7, r=6)
    for x in (600, 1500, 2500):
        S.rect(x, 380, 120, 80, "#6d757b", stroke=5, r=30)
    S.rect(0, 0, 60, 1024, "#b8bec3")
    S.grain(3, 31, 7).save(name)


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "jet":
    livery("livery_red.png")
    livery("livery_teal.png", stripe="#0f7f8c", stripe2="#f2b21c")
    livery("livery_primer.png", primer=True)
    wingskin(); wingskin("wingskin_primer.png", primer=True)
