"""Painted signs of the Norwegian harbour: Norwegian first, English underneath.   python signs7.py  -> tex/n_*.png"""
import math, os, sys
sys.path[:0] = ["/home/claude/jet/sub", "/home/claude/jet/car"]
import numpy as np
from PIL import Image, ImageDraw
import signs5 as S5
from signs5 import sign, words, notice, fit, f, OSW, SLAB, HAND
T = S5.T = "/home/claude/jet/ship/tex/"


def pans():
    """The drawing: the backwards ship cut up into frying pans."""
    import skia
    sys.path.insert(0, "/home/claude/jet/ship"); from sdim import stem, top
    W, H = 1500, 1100; im = Image.new("RGB", (W, H), "#1c4f86"); d = ImageDraw.Draw(im)
    for k in range(0, W, 50): d.line([(k, 0), (k, H)], fill="#2a609a" if k % 250 else "#3f78b4", width=2)
    for k in range(0, H, 50): d.line([(0, k), (W, k)], fill="#2a609a" if k % 250 else "#3f78b4", width=2)
    X = lambda y: 750 + y * 26; Y = lambda z: 560 - z * 26; zs = np.linspace(-4.2, 10.4, 40); ys = np.linspace(-23, 16.5, 60); P = [(X(-23), Y(-4.2))] + [(X(float(stem("x", z))), Y(z)) for z in zs] + [(X(y), Y(float(top("x", y)))) for y in ys[::-1]]
    d.polygon(P, fill="#2d6aa6"); d.line(P + [P[0]], fill="#ffffff", width=9, joint="curve")
    r = [( -17, -.6, 2.9), (-10, -.6, 2.9), (-3, -.6, 2.9), (4, -.4, 3.0), (11.2, 0, 3.0), (17.6, -.4, 2.6), (6.0, 6.2, 2.5), (12.2, 6.6, 2.4)]
    for y, z, q in r:
        c = (X(y), Y(z)); R = q * 26; a = -.7; h = (c[0] + (R + 78) * math.cos(a), c[1] + (R + 78) * math.sin(a)); d.line([(c[0] + R * .9 * math.cos(a), c[1] + R * .9 * math.sin(a)), h], fill="#ffffff", width=20); d.ellipse((c[0] - R, c[1] - R, c[0] + R, c[1] + R), fill="#16406e", outline="#ffffff", width=9); d.ellipse((c[0] - R * .78, c[1] - R * .78, c[0] + R * .78, c[1] + R * .78), outline="#8fc0ee", width=5)
    fit(d, (W / 2, 95), "STEKEPANNER", SLAB, 1050, 150, "#ffffff"); fit(d, (W / 2, 215), "FRYING PANS", OSW, 620, 96, "#ffd35a"); fit(d, (W / 2, 850), "8 STK.", OSW, 300, 90, "#ffffff"); fit(d, (W / 2, 960), "8 PCS.", OSW, 260, 70, "#ffd35a"); d.rectangle((14, 14, W - 15, H - 15), outline="#ffffff", width=8); im.save(T + "n_pans.png")


def small(name, no, en, bg, W=900, H=420): sign(name, no, en, W=W, H=H, bg=bg)


if __name__ == "__main__":
    words("sjef", "SJEFEN", "THE BOSS", 1500, 620, "#fff3d8", "#ffd35a", split=.68, w2=.5); words("bak", "BAKLENGS", "BACKWARDS", 1900, 620, "#ffffff", "#ffe08a", split=.68, w2=.45); words("rigg", "OLJERIGG", "OIL RIG", 1900, 620, "#1c1c22", "#b01a12", split=.68, w2=.42)
    sign("yard", "SKIPSVERFT", "SHIPYARD", W=1900, H=560, bg="#a62a1c"); small("wc", "TOALETT", "TOILET", "#1c4a7a"); small("full", "OPPTATT", "OCCUPIED", "#b01a12"); small("free", "LEDIG", "FREE", "#2f7a4a"); sign("start", "TIL RIGGEN", "TO THE RIG", W=1500, H=560, bg="#1c5a7a"); small("bro", "KAPTEINENS BRO", "CAPTAIN'S BRIDGE", "#1c4a7a", 1300, 420)
    notice("paper", "TOMT FOR PAPIR", "OUT OF PAPER"); pans()
    N = ("sjef", "bak", "rigg", "yard", "wc", "full", "free", "start", "bro", "paper", "pans"); S = Image.new("RGB", (1500, 1540), "#7f96a8")
    for i, n in enumerate(N): a = Image.open(T + "n_%s.png" % n).convert("RGBA"); a.thumbnail((480, 360)); S.paste(a, (10 + i % 3 * 500, 10 + i // 3 * 380), a)
    S.save("/home/claude/jet/ship/pv/signs.jpg")
