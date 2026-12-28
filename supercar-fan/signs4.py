"""Painted signs of the little Italian town: Italian first, English underneath.   python signs4.py  -> tex/s_*.png"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = "/home/claude/jet/car/tex/"; F = "/home/claude/jet/fonts/"
f = lambda n, s: ImageFont.truetype(F + n, s)
OSW, SLAB, RUSSO, BEB = "oswald-latin-700-normal.ttf", "alfa-slab-one-latin-400-normal.ttf", "russo-one-latin-400-normal.ttf", "bebas-neue-latin-400-normal.ttf"


def fit(d, xy, s, font, w, h, fill, stroke=None, sw=0):
    z = 20
    while True:
        q = f(font, z + 4); b = d.textbbox((0, 0), s, font=q, stroke_width=sw)
        if b[2] - b[0] > w or b[3] - b[1] > h: break
        z += 4
    q = f(font, z); b = d.textbbox((0, 0), s, font=q, stroke_width=sw); d.text((xy[0] - (b[0] + b[2]) / 2, xy[1] - (b[1] + b[3]) / 2), s, font=q, fill=fill, stroke_width=sw, stroke_fill=stroke)


def sign(name, it, en, W=1400, H=560, bg="#1f5f4a", fg="#fff4dc", fg2="#ffd76a", edge="#fff4dc", font=SLAB, r=60, split=.60, rim=16):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, W - 1, H - 1), r, fill=bg); d.rounded_rectangle((rim * 1.3, rim * 1.3, W - rim * 1.3, H - rim * 1.3), max(4, r - rim), outline=edge, width=rim)
    m = rim * 4; h = H - 2 * m; fit(d, (W / 2, m + h * split / 2), it, font, W - 2 * m - 20, h * split * .86, fg); fit(d, (W / 2, m + h * (split + (1 - split) / 2) + 4), en, OSW, W - 2 * m - 60, h * (1 - split) * .74, fg2); im.save(T + "s_%s.png" % name)


def banner(name, it, en, W=2310, H=850):
    im = Image.new("RGBA", (W, H), "#d8201a"); d = ImageDraw.Draw(im); s = 77
    for i in range(W // s + 1):
        for j in range(2):
            for y0 in (0, H - 2 * s // 2 - s // 2): 
                if (i + j) % 2: d.rectangle((i * s, y0 + j * s // 2, i * s + s, y0 + j * s // 2 + s // 2), fill="#15161a")
                else: d.rectangle((i * s, y0 + j * s // 2, i * s + s, y0 + j * s // 2 + s // 2), fill="#ffffff")
    fit(d, (W / 2, H * .385), it, SLAB, W * .86, H * .36, "#ffffff"); fit(d, (W / 2, H * .71), en, OSW, W * .6, H * .20, "#ffd76a"); im.save(T + "s_%s.png" % name)


def corner():
    W, H = 1500, 1180; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, W - 1, H - 1), 70, fill="#ffce1f"); d.rounded_rectangle((24, 24, W - 25, H - 25), 52, outline="#15161a", width=26)
    fit(d, (W * .60, H * .24), "CURVA", SLAB, W * .66, H * .24, "#15161a"); fit(d, (W * .60, H * .50), "PERICOLOSA", SLAB, W * .70, H * .24, "#15161a"); d.rounded_rectangle((70, H * .69, W - 70, H - 70), 30, fill="#15161a"); fit(d, (W / 2, H * .815), "DANGEROUS CORNER", OSW, W * .82, H * .155, "#ffce1f")
    P = [(150, 700), (150, 420), (170, 330), (240, 270), (330, 250)]; d.line([(130, 730), (130, 420)], fill="#d8201a", width=64); d.arc((98, 210, 418, 530), 180, 285, fill="#d8201a", width=64); d.polygon([(286, 130), (286, 330), (420, 236)], fill="#d8201a"); im.save(T + "s_corner.png")


def dryer():
    """The sign the barber hangs on the car."""
    W, H = 1500, 900; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((6, 6, W - 7, H - 7), 80, fill="#17131c"); d.rounded_rectangle((34, 34, W - 35, H - 35), 56, fill="#fff8e6"); d.rounded_rectangle((56, 56, W - 57, H - 57), 40, outline="#d8201a", width=22)
    fit(d, (W / 2, H * .22), "ASCIUGACAPELLI", SLAB, W * .86, H * .22, "#1d4fa0"); fit(d, (W / 2, H * .455), "HAIR DRYER", OSW, W * .60, H * .19, "#d8201a"); d.rounded_rectangle((W * .16, H * .60, W * .84, H * .88), 40, fill="#d8201a"); fit(d, (W / 2, H * .74), "1 EURO", SLAB, W * .52, H * .21, "#fff8e6"); im.save(T + "s_dryer.png")


def safety():
    W, H = 1500, 700; im = Image.new("RGBA", (W, H), "#f6f1e2"); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 250), fill="#1f7a4d"); fit(d, (W / 2, 125), "PRIMA LA SICUREZZA", OSW, W * .86, 150, "#ffffff"); fit(d, (W / 2, 340), "SAFETY FIRST", OSW, W * .5, 100, "#1f7a4d"); fit(d, (W / 2, 520), "GIORNI SENZA INCIDENTI: 0", OSW, W * .84, 100, "#d8201a"); fit(d, (W / 2, 632), "DAYS WITHOUT AN ACCIDENT: 0", OSW, W * .62, 66, "#7a746a"); im.save(T + "s_safety.png")


def scale():
    """Dial of the car scale; the needle is drawn by the film."""
    S = 1200; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((4, 4, S - 4, S - 4), fill="#fdf8ea"); d.ellipse((30, 30, S - 30, S - 30), outline="#15161a", width=16); c = S / 2
    d.arc((90, 90, S - 90, S - 90), 135, 285, fill="#2e9a5a", width=60); d.arc((90, 90, S - 90, S - 90), 285, 345, fill="#f0a21c", width=60); d.arc((90, 90, S - 90, S - 90), 345, 405, fill="#d8201a", width=60)
    for k in range(28):
        a = math.radians(135 + 10 * k); r0, r1 = (420, 500) if k % 3 == 0 else (455, 500); d.line([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + r1 * math.cos(a), c + r1 * math.sin(a))], fill="#15161a", width=14 if k % 3 == 0 else 8)
    fit(d, (c, c + 190), "BILANCIA", SLAB, 420, 90, "#15161a"); fit(d, (c, c + 290), "SCALE", OSW, 240, 70, "#7a746a"); fit(d, (c + 330, c + 350), "KG", OSW, 90, 60, "#15161a"); im.save(T + "s_scale.png")


def poster():
    W, H = 900, 1260; im = Image.new("RGBA", (W, H), "#f4e6c4"); d = ImageDraw.Draw(im); d.rectangle((40, 40, W - 40, 860), fill="#4aa7c9"); d.ellipse((560, 110, 760, 310), fill="#ffd76a"); d.polygon([(40, 640), (260, 380), (480, 640)], fill="#3c7f6a"); d.polygon([(300, 640), (620, 330), (860, 640)], fill="#2f6b5a"); d.rectangle((40, 640, W - 40, 860), fill="#1d6f96")
    d.polygon([(40, 860), (W - 40, 700), (W - 40, 860)], fill="#5a5f68"); d.rounded_rectangle((250, 690, 640, 780), 40, fill="#d8201a"); d.polygon([(340, 700), (400, 640), (520, 640), (570, 700)], fill="#d8201a"); [d.ellipse((x, 740, x + 80, 820), fill="#15161a", outline="#cfd3d9", width=12) for x in (290, 530)]
    fit(d, (W / 2, 960), "GRAN PREMIO", SLAB, W * .84, 130, "#d8201a"); fit(d, (W / 2, 1075), "DELLA COSTA", SLAB, W * .70, 90, "#1d4f6a"); fit(d, (W / 2, 1180), "THE BIG COAST RACE", OSW, W * .72, 70, "#7a746a"); im.save(T + "s_poster.png")


def flags():
    im = Image.new("RGB", (512, 512), "#ffffff"); d = ImageDraw.Draw(im); [d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), fill="#15161a") for i in range(8) for j in range(8) if (i + j) % 2]; im.save(T + "check.png")


def main():
    sign("caffe", "CAFFÈ BELLAVISTA", "COFFEE WITH A VIEW", 2200, 420, "#8c2a1c"); sign("barber", "BARBIERE", "BARBER", 1100, 460, "#1d4fa0"); sign("gelato", "GELATO", "ICE CREAM", 1000, 460, "#e86a8a", fg="#ffffff", fg2="#fff4c4"); sign("officina", "OFFICINA", "WORKSHOP", 1500, 520, "#23272f", fg="#ffce1f", fg2="#ffffff", edge="#ffce1f")
    sign("pane", "PANETTERIA", "BAKERY", 1200, 440, "#a05a1c"); sign("diet", "PALESTRA", "GYM", 900, 420, "#1f7a4d"); banner("start", "PARTENZA", "START"); corner(); dryer(); safety(); scale(); poster(); flags()


main()
