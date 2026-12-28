"""Painted signs of the Norwegian island: Norwegian first, English underneath.   python signs5.py  -> tex/n_*.png"""
import math, os, sys
sys.path.insert(0, "/home/claude/jet/car")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import signs4 as G
from signs4 import fit, f, OSW, SLAB, RUSSO, BEB
T = "/home/claude/jet/sub/tex/"
HAND = "permanent-marker-latin-400-normal.ttf"


def sign(name, no, en, **k): G.T = T; G.sign("x", no, en, **k); os.replace(T + "s_x.png", T + "n_%s.png" % name)


def words(name, no, en, W, H, fg, fg2, font=SLAB, split=.66, stroke=None, sw=0, w2=.7):
    """Letters only, for doors and hulls."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fit(d, (W / 2, H * split / 2), no, font, W * .96, H * split * .84, fg, stroke, sw); fit(d, (W / 2, H * (split + (1 - split) / 2)), en, OSW, W * w2, H * (1 - split) * .74, fg2, stroke, sw // 2); im.save(T + "n_%s.png" % name)


def sea_map():
    """The island, the coast and the one thin line between them."""
    W, H = 1700, 1200; im = Image.new("RGB", (W, H), "#bfe0ea"); d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    for k in range(5): d.line([(0, 200 + 210 * k), (W, 200 + 210 * k)], fill="#a5cfdc", width=4); d.line([(180 + 330 * k, 0), (180 + 330 * k, H)], fill="#a5cfdc", width=4)
    def land(cx, cy, rx, ry, seed, n=60, k=.16):
        g = np.random.default_rng(seed); a = np.linspace(0, 2 * math.pi, n, endpoint=False); q = 1 + sum(k / (i + 1) * np.sin((i + 2) * a + g.uniform(0, 6.3)) for i in range(5)); return [(cx + rx * q[i] * math.cos(a[i]), cy + ry * q[i] * math.sin(a[i])) for i in range(n)]
    for grow, c in ((46, "#a9d6e2"), (0, "#e9d9a6")):
        for P in (land(170, 640, 330 + grow, 760 + grow, 5), land(1330, 470, 170 + grow, 130 + grow, 9)): d.polygon(P, fill=c, outline="#6a5a3c" if not grow else None, width=9 if not grow else 0)
    d.polygon(land(110, 560, 170, 420, 6), fill="#cfd9a0"); d.polygon(land(1340, 455, 90, 60, 7), fill="#cfd9a0")
    P = [(500, 800), (640, 850), (800, 800), (950, 690), (1080, 640), (1190, 560)]; q = np.array(P, float); t = np.linspace(0, len(P) - 1, 90); L = [(float(np.interp(a, range(len(P)), q[:, 0])), float(np.interp(a, range(len(P)), q[:, 1]))) for a in t]; d.line(L, fill="#d8261c", width=22, joint="curve")
    for x, y in (P[0], P[-1]): d.ellipse((x - 30, y - 30, x + 30, y + 30), fill="#d8261c", outline="#7a120c", width=8)
    fit(d, (1330, 265), "ØYA", SLAB, 380, 110, "#3a2c1c"); fit(d, (1330, 352), "THE ISLAND", OSW, 330, 60, "#8a3a1c"); fit(d, (1010, 960), "ÉN KABEL", SLAB, 760, 150, "#b01a12"); fit(d, (1010, 1090), "ONE CABLE", OSW, 460, 92, "#3a2c1c")
    d.rectangle((14, 14, W - 15, H - 15), outline="#7a5230", width=28); im.save(T + "n_map.png")


def notice(name, no, en, W=900, H=1150, bg="#fff8e4", fg="#b01a12", mark=None):
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); d.rectangle((26, 26, W - 27, H - 27), outline=fg, width=14); fit(d, (W / 2, H * .66), no, SLAB, W * .82, H * .15, "#1c1c22"); fit(d, (W / 2, H * .82), en, OSW, W * .74, H * .10, fg)
    if mark == "wifi":
        c = (W / 2, H * .47)
        for q in (330, 235, 140): d.arc((c[0] - q, c[1] - q, c[0] + q, c[1] + q), 222, 318, fill="#1c1c22", width=46)
        d.ellipse((c[0] - 38, c[1] - 62, c[0] + 38, c[1] + 14), fill="#1c1c22"); d.line((c[0] - 250, c[1] - 330, c[0] + 250, c[1] + 40), fill=fg, width=54)
    if mark == "sub":
        x, y = W / 2, H * .30; d.ellipse((x - 300, y - 95, x + 300, y + 95), fill="#ffb70f", outline="#1c1c22", width=14); d.rounded_rectangle((x - 80, y - 190, x + 70, y - 80), 30, fill="#ffb70f", outline="#1c1c22", width=14); [d.ellipse((x + q - 34, y - 40, x + q + 34, y + 28), fill="#fff3c8", outline="#1c1c22", width=10) for q in (-130, 0, 130)]
    im.save(T + "n_%s.png" % name)


def nopark():
    im = Image.new("RGBA", (700, 1000), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((20, 20, 680, 680), fill="#d8261c"); d.ellipse((90, 90, 610, 610), fill="#1d57b8"); a = 235 * math.cos(math.pi / 4); d.line((350 - a, 350 - a, 350 + a, 350 + a), fill="#d8261c", width=74)
    d.rounded_rectangle((30, 710, 670, 990), 26, fill="#fffaf0", outline="#1c1c22", width=12); fit(d, (350, 795), "PARKERING FORBUDT", OSW, 580, 92, "#1c1c22"); fit(d, (350, 910), "NO PARKING", OSW, 480, 80, "#b01a12"); im.save(T + "n_nopark.png")


if __name__ == "__main__":
    words("boss", "SJEFEN", "THE BOSS", 900, 420, "#fff3d8", "#ffd35a"); words("cart", "HANDLEVOGN", "SHOPPING CART", 2300, 640, "#c81e14", "#1c2734", font=HAND, split=.68, w2=.52)
    sign("work", "VERKSTED", "WORKSHOP", W=1800, H=560, bg="#a62a1c"); sign("deep", "VERDENS DYPESTE UBÅT", "THE DEEPEST SUBMARINE IN THE WORLD", W=2600, H=560, bg="#1c4a7a"); sign("fish", "FISK", "FISH", W=1000, H=560, bg="#1c5a7a"); sign("cafe", "KAFÉ", "CAFÉ", W=1000, H=560, bg="#1f6b4a"); sign("bake", "BAKERI", "BAKERY", W=1300, H=560, bg="#9a4a14"); sign("hotel", "HOTELL", "HOTEL", W=1300, H=560, bg="#5a2468"); sign("harbor", "HAVN", "HARBOR", W=1100, H=560, bg="#1c4a7a")
    sea_map(); notice("noweb", "INTERNETT BORTE", "NO INTERNET", mark="wifi"); notice("dive", "I DAG: DYKK", "TODAY: THE DIVE", mark="sub", fg="#1c4a7a"); nopark()
    I = [Image.open(T + "n_%s.png" % n).convert("RGBA") for n in ("boss", "cart", "work", "deep", "fish", "map", "noweb", "dive", "nopark")]; S = Image.new("RGB", (1500, 1140), "#7f96a8")
    for i, a in enumerate(I): a.thumbnail((480, 360)); S.paste(a, (10 + i % 3 * 500, 10 + i // 3 * 380), a)
    S.save("/home/claude/jet/sub/pv/signs.jpg")
