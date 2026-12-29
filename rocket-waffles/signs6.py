"""Signs of the rocket film (Florida, English only).   python signs6.py  -> tex/*.png"""
import math, os, sys
sys.path.insert(0, "/home/claude/jet/car")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from signs4 import fit, f, OSW, SLAB, RUSSO, BEB
T = "/home/claude/jet/rkt/tex/"
HAND = "permanent-marker-latin-400-normal.ttf"


def plain(name, s, W, H, bg, fg, edge=None, font=RUSSO, rim=16, r=50, wk=.86, hk=.62, sub=None, fg2="#ffd76a", split=.64):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, W - 1, H - 1), r, fill=bg)
    if edge: d.rounded_rectangle((rim * 1.3, rim * 1.3, W - rim * 1.3, H - rim * 1.3), max(4, r - rim), outline=edge, width=rim)
    if sub: fit(d, (W / 2, H * (split / 2 + .06)), s, font, W * wk, H * split * .74, fg); fit(d, (W / 2, H * (split + (1 - split) * .40)), sub, OSW, W * .74, H * (1 - split) * .56, fg2)
    else: fit(d, (W / 2, H / 2), s, font, W * wk, H * hk, fg)
    im.save(T + name + ".png"); return im


def circle():
    """The painted landing mark: rings and a cross in the middle, a bit burnt."""
    N = 2048; im = Image.new("RGBA", (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = N / 2
    for R, w, col in ((1000, 74, "#ffffff"), (700, 60, "#ffc41f"), (330, 46, "#ffffff")): d.ellipse((c - R, c - R, c + R, c + R), outline=col, width=w)
    for a in (45, 135): q = math.radians(a); x, y = math.cos(q), math.sin(q); d.line((c - 230 * x, c - 230 * y, c + 230 * x, c + 230 * y), fill="#ffffff", width=60)
    a = np.array(im).astype(np.float32); g = np.random.default_rng(3); n = np.array(Image.fromarray((g.random((96, 96)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)) / 255.; a[..., 3] *= np.clip(1.25 - .75 * n, 0, 1); Image.fromarray(a.astype(np.uint8)).save(T + "circle.png")


def rmap():
    """Map on the wall: the coast and, far out, one tiny ship."""
    W, H = 1700, 1200; im = Image.new("RGB", (W, H), "#a9dcea"); d = ImageDraw.Draw(im)
    for k in range(1, 6): d.line([(0, 200 * k), (W, 200 * k)], fill="#92cbdc", width=4); d.line([(290 * k, 0), (290 * k, H)], fill="#92cbdc", width=4)
    y = np.linspace(-20, H + 20, 80); x = 430 + 70 * np.sin(y / 170) + 46 * np.sin(y / 71 + 1) + 120 * np.exp(-((y - 560) / 150) ** 2)
    for g, c in ((70, "#c4e9ef"), (0, "#f0dca4"), (-46, "#bcd287")): d.polygon([(-10, -20)] + [(float(a + g), float(b)) for a, b in zip(x, y)] + [(-10, H + 20)], fill=c)
    d.line([(float(a), float(b)) for a, b in zip(x, y)], fill="#6a5a3c", width=9); fit(d, (215, 250), "FLORIDA", SLAB, 330, 110, "#3a2c1c")
    d.polygon([(520, 560), (500, 620), (540, 620)], fill="#d8261c"); d.ellipse((492, 540, 548, 596), fill="#d8261c", outline="#7a120c", width=6); fit(d, (330, 580), "WE", OSW, 90, 60, "#7a120c"); fit(d, (330, 640), "ARE HERE", OSW, 220, 50, "#7a120c")
    fit(d, (1150, 300), "THE SEA", SLAB, 560, 130, "#2a7f98")
    P = [(560, 575), (760, 470), (980, 520), (1190, 700)]; t = np.linspace(0, 3, 40); L = [(float(np.interp(a, range(4), [p[0] for p in P])), float(np.interp(a, range(4), [p[1] for p in P]))) for a in t]
    for i in range(0, 39, 2): d.line([L[i], L[i + 1]], fill="#d8261c", width=10)
    d.rectangle((1208, 722, 1224, 728), fill="#1c1c22"); d.rectangle((1212, 717, 1218, 722), fill="#1c1c22")        # the ship, actual size
    d.line([(1290, 860), (1232, 748)], fill="#1c1c22", width=9); d.polygon([(1220, 730), (1262, 762), (1230, 780)], fill="#1c1c22")
    fit(d, (1330, 930), "SHIP", SLAB, 420, 150, "#b01a12"); fit(d, (1330, 1050), "(ACTUAL SIZE)", OSW, 470, 86, "#1c1c22"); d.rectangle((14, 14, W - 15, H - 15), outline="#7a5230", width=28); im.save(T + "r_map.png")


def label():
    """The sticker of the one customer."""
    W, H = 1500, 1100; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((10, 10, W - 11, H - 11), fill="#b0301c"); d.ellipse((52, 52, W - 53, H - 53), fill="#fff3d6"); d.ellipse((84, 84, W - 85, H - 85), outline="#b0301c", width=14)
    fit(d, (W / 2, 420), "MAPLE", SLAB, 900, 230, "#8a3a10"); fit(d, (W / 2, 680), "SYRUP", SLAB, 940, 250, "#b0301c"); fit(d, (W / 2, 860), "SINCE 1952", OSW, 420, 90, "#5a3a1c")
    P = [(0, -1), (.18, -.62), (.42, -.74), (.36, -.32), (.72, -.44), (.66, -.22), (.98, -.10), (.70, .14), (.78, .34), (.36, .32), (.08, .36), (.06, .74), (-.06, .74), (-.08, .36), (-.36, .32), (-.78, .34), (-.70, .14), (-.98, -.10), (-.66, -.22), (-.72, -.44), (-.36, -.32), (-.42, -.74), (-.18, -.62)]; d.polygon([(W / 2 + 125 * a, 215 + 125 * b) for a, b in P], fill="#d8541c"); im.save(T + "r_label.png")


def photo(k):
    """Old photographs of the same three men (they get their faces from the film)."""


def poster():
    W, H = 900, 1260; im = Image.new("RGB", (W, H), "#14365c"); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(np.random.default_rng(2).uniform(40, 860, (46, 2))): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#fff4d0")
    d.ellipse((90, 820, 810, 1540), fill="#2f86b8"); d.polygon([(450, 180), (520, 330), (520, 720), (380, 720), (380, 330)], fill="#f7f5ee"); d.polygon([(450, 180), (520, 330), (380, 330)], fill="#f0651c"); d.polygon([(380, 620), (310, 740), (380, 720)], fill="#f0651c"); d.polygon([(520, 620), (590, 740), (520, 720)], fill="#f0651c"); d.polygon([(400, 725), (500, 725), (450, 860)], fill="#ffd23f"); d.ellipse((415, 400, 485, 470), fill="#2f86b8", outline="#22252b", width=8)
    fit(d, (W / 2, 96), "BRING IT BACK", SLAB, 780, 110, "#ffd76a"); d.rectangle((14, 14, W - 15, H - 15), outline="#fff4dc", width=16); im.save(T + "r_poster.png")


def paper():
    """Front pages for the newsstand: theirs, again and again, and his on the menu board."""
    for i, (h, bg) in enumerate((("SO SMOOTH", "#f7f0dc"), ("WHAT A ROCKET", "#f3ead2"), ("SMOOTH!", "#fbf5e6"))):
        W, H = 900, 1200; im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); fit(d, (W / 2, 90), "THE COAST NEWS", SLAB, 780, 90, "#1c1c22"); d.line((50, 160, W - 50, 160), fill="#1c1c22", width=8); fit(d, (W / 2, 260), h, SLAB, 800, 150, "#b01a12"); d.rectangle((50, 360, W - 50, 960), fill=("#7fc4e4", "#f2b04a", "#9ad0c0")[i])
        x = W / 2; d.polygon([(x, 390), (x + 60, 520), (x + 60, 900), (x - 60, 900), (x - 60, 520)], fill="#dfe6ec", outline="#1c1c22"); d.polygon([(x - 30, 440), (x - 6, 440), (x - 6, 900), (x - 36, 900)], fill="#ffffff"); d.polygon([(x, 390), (x + 36, 470), (x - 36, 470)], fill="#d8261c"); [d.polygon([(x + s * 60, 800), (x + s * 130, 930), (x + s * 60, 900)], fill="#d8261c") for s in (-1, 1)]
        for k in range(5): d.line((60, 1000 + 38 * k, W / 2 - 20, 1000 + 38 * k), fill="#8a8478", width=9); d.line((W / 2 + 20, 1000 + 38 * k, W - 60 - 50 * (k == 4), 1000 + 38 * k), fill="#8a8478", width=9)
        d.rectangle((6, 6, W - 7, H - 7), outline="#1c1c22", width=10); im.save(T + "r_paper%d.png" % i)


def screens():
    """Pictures for the control room's screens."""
    W, H = 1600, 900
    for k in range(4):
        im = Image.new("RGB", (W, H), "#07202c"); d = ImageDraw.Draw(im); g = np.random.default_rng(k + 5)
        for i in range(1, 16): d.line((100 * i, 0, 100 * i, H), fill="#0d3444", width=3)
        for i in range(1, 9): d.line((0, 100 * i, W, 100 * i), fill="#0d3444", width=3)
        if k == 0:
            t = np.linspace(0, 1, 90); P = [(140 + 1320 * a, 780 - 640 * math.sin(math.pi * a) ** .8) for a in t]; d.line(P, fill="#5fe08a", width=16); d.line((60, 800, 1540, 800), fill="#2f8fb0", width=10); d.polygon([(1400, 800), (1520, 800), (1500, 840), (1420, 840)], fill="#ffd23f"); fit(d, (460, 110), "ROCKET 01", RUSSO, 560, 90, "#d8f6ff")
        if k == 1:
            for r in range(6):
                for c in range(9): d.rounded_rectangle((110 + 158 * c, 90 + 125 * r, 230 + 158 * c, 180 + 125 * r), 16, fill="#37d06a")
        if k == 2:
            for j, col in enumerate(("#5fe08a", "#ffd23f", "#4aa8ff")): d.line([(x, 200 + 230 * j + 60 * math.sin(x / (60 + 30 * j)) * math.sin(x / 310 + j)) for x in range(60, 1540, 8)], fill=col, width=10)
        if k == 3: d.ellipse((450, 100, 1150, 800), outline="#2f8fb0", width=12); d.ellipse((620, 270, 980, 630), outline="#2f8fb0", width=8); d.line((800, 60, 800, 840), fill="#2f8fb0", width=6); d.line((410, 450, 1190, 450), fill="#2f8fb0", width=6); d.ellipse((770, 420, 830, 480), fill="#5fe08a")
        im.save(T + "r_scr%d.png" % k)


def flag_small(): plain("r_no", "NO PARKING", 1200, 420, "#fffaf0", "#b01a12", "#b01a12", SLAB)


if __name__ == "__main__":
    circle(); rmap(); label(); poster(); paper(); screens()
    plain("landhere", "LAND HERE", 2600, 440, "#fffaf0", "#b01a12", None, SLAB, r=20, hk=.66)
    plain("r_first", "FIRST ROCKET TO COME BACK", 2600, 420, "#14365c", "#ffffff", "#ffffff", SLAB)
    plain("r_work", "ROCKET HANGAR", 1800, 420, "#d8541c", "#fff4dc", "#fff4dc", SLAB); plain("r_diner", "DINER", 1500, 520, "#c0261c", "#fff4dc", "#fff4dc", SLAB, sub="BREAKFAST ALL DAY", split=.66)
    plain("r_ctrl", "MISSION CONTROL", 2600, 500, "#14365c", "#ffffff", "#ffc41f", SLAB); plain("r_news", "NEWS", 1100, 380, "#1c5a7a", "#fff4dc", "#fff4dc", SLAB); plain("r_bait", "BAIT", 800, 380, "#1f6b4a", "#fff4dc", "#fff4dc", SLAB)
    plain("r_num", "01", 700, 700, "#00000000", "#14365c", None, SLAB, wk=.95, hk=.9); plain("r_motel", "SEA MOTEL", 1500, 420, "#2f7f86", "#fff4dc", "#fff4dc", SLAB); flag_small()
    I = [Image.open(T + n + ".png").convert("RGBA") for n in ("circle", "r_map", "r_label", "r_poster", "r_paper0", "r_scr0", "r_diner", "landhere", "r_first")]; S = Image.new("RGB", (1500, 1140), "#7f96a8")
    for i, a in enumerate(I): a.thumbnail((480, 360)); S.paste(a, (10 + i % 3 * 500, 10 + i // 3 * 380), a)
    S.save("/home/claude/jet/rkt/pv/signs.jpg")
