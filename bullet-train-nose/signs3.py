"""Every sign of the short: Japanese on top, English underneath. Run once: writes PNGs to tex/."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = "/home/claude/jet/train/tex/"
JP = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
F = "/home/claude/jet/fonts/"
OSW, OSS, BEB, RUS, SLAB, HAND = F + "oswald-latin-700-normal.ttf", F + "oswald-latin-500-normal.ttf", F + "bebas-neue-latin-400-normal.ttf", F + "russo-one-latin-400-normal.ttf", F + "alfa-slab-one-latin-400-normal.ttf", F + "patrick-hand-latin-400-normal.ttf"


def txt(d, xy, s, font, size, fill, w=0, anchor="mm", track=0, stroke=None):
    f = ImageFont.truetype(font, size)
    if not track:
        d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=w, stroke_fill=stroke or fill); return d.textlength(s, font=f)
    L = sum(d.textlength(c, font=f) + track for c in s) - track; x = xy[0] - (L / 2 if anchor[0] == "m" else 0)
    for c in s:
        d.text((x, xy[1]), c, font=f, fill=fill, anchor="l" + anchor[1], stroke_width=w, stroke_fill=stroke or fill); x += d.textlength(c, font=f) + track
    return L


def plate():
    im = Image.new("RGB", (1500, 590), "#3a3f3c"); d = ImageDraw.Draw(im); d.rectangle((16, 16, 1483, 573), outline="#d9c78f", width=9)
    txt(d, (750, 150), "山びこトンネル", JP, 180, "#f1e3b4", 5); txt(d, (750, 332), "ECHO TUNNEL", OSW, 142, "#f1e3b4", 0, track=16)          # high on the board: the keystone hides its lower edge
    im.save(OUT + "plate.png")


def banner():
    W, H = 3000, 900
    im = Image.new("RGB", (W, H), "#d3231c"); d = ImageDraw.Draw(im)
    for y in range(H):
        k = 1 - 0.16 * (y / H); d.line((0, y, W, y), fill=(int(214 * k), int(36 * k), int(28 * k)))
    d.rectangle((34, 34, W - 35, H - 35), outline="#ffe6a8", width=12); d.rectangle((58, 58, W - 59, H - 59), outline="#ffe6a8", width=4)
    txt(d, (W / 2, 300), "世界最速の列車", JP, 350, "#ffffff", 8)
    txt(d, (W / 2, 662), "WORLD'S FASTEST TRAIN", OSW, 262, "#ffe27a", 0, track=6)
    im.save(OUT + "banner.png")


def safety():
    W, H = 2200, 760
    im = Image.new("RGB", (W, H), "#f7f5ee"); d = ImageDraw.Draw(im); d.rectangle((22, 22, W - 23, H - 23), outline="#1d8a4a", width=16)
    G = "#1d8a4a"; cx, cy, a, b = W // 2, 268, 62, 172
    d.rectangle((cx - a, cy - b, cx + a, cy + b), fill=G); d.rectangle((cx - b, cy - a, cx + b, cy + a), fill=G)
    txt(d, (505, 268), "安全", JP, 330, "#1b2430", 8); txt(d, (W - 505, 268), "第一", JP, 330, "#1b2430", 8)
    txt(d, (W / 2, 590), "SAFETY FIRST", OSW, 205, G, 0, track=26)
    im.save(OUT + "safety.png")


def station():
    W, H = 2400, 900
    im = Image.new("RGB", (W, H), "#fbfbf8"); d = ImageDraw.Draw(im)
    txt(d, (W / 2, 235), "みどりやま", JP, 310, "#16202c", 9); txt(d, (W / 2, 500), "MIDORIYAMA", OSW, 170, "#16202c", 0, track=22)
    d.rectangle((0, 640, W, 730), fill="#2ba84a"); d.rectangle((W // 2 - 50, 640, W // 2 + 50, 730), fill="#ff7a1c")
    txt(d, (60, 812), "きつねざか", JP, 92, "#16202c", 3, "lm"); txt(d, (590, 812), "KITSUNEZAKA", OSS, 74, "#16202c", 0, "lm")
    txt(d, (W - 60, 812), "YAMABIKO", OSS, 74, "#16202c", 0, "rm"); txt(d, (W - 410, 812), "やまびこ", JP, 92, "#16202c", 3, "rm")
    im.save(OUT + "station.png")


def dots(im, step=8, glow=1.0):
    """Turn a picture into an LED matrix."""
    a = np.asarray(im.convert("RGB")).astype(np.float32); h, w = a.shape[:2]; h, w = h // step * step, w // step * step
    s = a[:h, :w].reshape(h // step, step, w // step, step, 3).mean((1, 3)); o = np.zeros((h, w, 3), np.float32) + np.array([14, 12, 14])
    yy, xx = np.mgrid[0:step, 0:step] + 0.5; m = np.clip(step * 0.44 - np.hypot(yy - step / 2, xx - step / 2) + 0.5, 0, 1)
    o += (s * glow)[:, None, :, None, :].repeat(step, 1).repeat(step, 3).reshape(h, w, 3) * np.tile(m, (h // step, w // step))[..., None]
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))


def led():
    im = Image.new("RGB", (1600, 560), "#000000"); d = ImageDraw.Draw(im)
    txt(d, (800, 160), "次は トンネル", JP, 224, "#ff9a1f", 6); txt(d, (800, 420), "NEXT: TUNNEL", OSW, 200, "#ffd23f", 0, track=8)
    dots(im, 8, 1.15).save(OUT + "led.png")


def speed():
    for v in (298, 312, 320):
        im = Image.new("RGB", (1200, 1240), "#000000"); d = ImageDraw.Draw(im)
        txt(d, (600, 150), "速度", JP, 230, "#ffffff", 2); txt(d, (600, 345), "SPEED", OSW, 150, "#ffffff", 0, track=14)
        txt(d, (600, 735), str(v), RUS, 520, "#ff3b22", 0); txt(d, (600, 1105), "km/h", OSW, 180, "#ff3b22", 0, track=6)
        dots(im, 10, 1.15).save(OUT + "speed%d.png" % v)


def boom():
    """Warning sign beside the tunnel: a little man flying out of a tunnel. Nobody tells the boss."""
    W, H = 1100, 1420
    im = Image.new("RGB", (W * 2, H * 2), "#f6b51e"); d = ImageDraw.Draw(im); K = "#17161a"
    d.rounded_rectangle((30, 30, W * 2 - 30, H * 2 - 30), 70, outline=K, width=34)
    txt(d, (W, 330), "ドカンに注意", JP, 300, K, 8); txt(d, (W, 640), "BEWARE OF THE BOOM", OSW, 205, K, 0)
    y0 = 2500
    d.rectangle((150, y0, W * 2 - 150, y0 + 34), fill=K)
    # hill with a tunnel on the left
    d.polygon([(150, y0), (150, 1180), (330, 960), (560, 1010), (780, 1330), (860, y0)], fill=K)
    d.pieslice((330, 1560, 790, 2020), 180, 360, fill="#f6b51e"); d.rectangle((330, 1790, 790, y0), fill="#f6b51e")
    for a, L in ((-34, 430), (-14, 560), (6, 470)):
        r = math.radians(a); x, y = 800, 2010
        d.line((x + 90 * math.cos(r), y + 90 * math.sin(r), x + L * math.cos(r), y + L * math.sin(r)), fill=K, width=46)
    # the flying man with a hard hat
    cx, cy = 1660, 1560
    d.ellipse((cx + 60, cy - 330, cx + 300, cy - 90), fill=K); d.pieslice((cx + 20, cy - 400, cx + 340, cy - 80), 195, 375, fill=K)
    d.line((cx + 110, cy - 90, cx - 150, cy + 190), fill=K, width=150)
    for p in (((cx + 90, cy - 40), (cx + 330, cy + 60), (cx + 430, cy - 90)), ((cx + 40, cy - 20), (cx - 190, cy - 170), (cx - 330, cy - 90)), ((cx - 140, cy + 190), (cx - 70, cy + 420), (cx - 260, cy + 560)), ((cx - 170, cy + 160), (cx - 420, cy + 170), (cx - 500, cy + 330))):
        d.line(p, fill=K, width=74, joint="curve")
        for q in (p[0], p[-1]):
            d.ellipse((q[0] - 37, q[1] - 37, q[0] + 37, q[1] + 37), fill=K)
    im.resize((W, H), Image.LANCZOS).save(OUT + "boom.png")


def bus():
    """Side and front of a Japanese city bus, 11 m long."""
    W, H = 4400, 1200; px = 400
    im = Image.new("RGB", (W, H), "#f4efe0"); d = ImageDraw.Draw(im)
    d.rectangle((0, 700, W, 860), fill="#2e8f52"); d.rectangle((0, 872, W, 892), fill="#2e8f52"); d.rectangle((0, 1090, W, H), fill="#39424c")
    d.rounded_rectangle((60, 190, W - 60, 640), 40, fill="#141a24")
    x = 90
    for k, w in enumerate((330, 420, 420, 420, 420, 420, 420, 420, 420, 330)):
        if k in (1, 5):                                                     # doors
            d.rectangle((x, 180, x + w - 16, 1080), fill="#39424c"); d.rectangle((x + 14, 200, x + w / 2 - 14, 1066), fill="#1d2836"); d.rectangle((x + w / 2, 200, x + w - 30, 1066), fill="#1d2836")
        else:
            d.rounded_rectangle((x, 205, x + w - 26, 625), 26, fill="#22405a"); d.polygon([(x + 60, 625), (x + 190, 205), (x + 260, 205), (x + 130, 625)], fill="#35607f")
        x += w
    txt(d, (1160, 780), "市バス", JP, 150, "#ffffff", 8); txt(d, (1720, 782), "CITY BUS", OSW, 140, "#ffffff", 0, track=8)
    im.save(OUT + "bus_side.png")
    W, H = 1000, 1200
    im = Image.new("RGB", (W, H), "#f4efe0"); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 210, W - 60, 760), 60, fill="#152231"); d.polygon([(250, 760), (470, 210), (600, 210), (380, 760)], fill="#29435a")
    d.rounded_rectangle((150, 50, W - 150, 196), 16, fill="#0b0b0d")
    txt(d, (330, 124), "市バス", JP, 92, "#ffb02e", 3); txt(d, (650, 124), "CITY BUS", OSW, 84, "#ffb02e", 0)
    d.rectangle((0, 800, W, 930), fill="#2e8f52"); d.rectangle((0, 1090, W, H), fill="#39424c")
    for x in (130, W - 130):
        d.ellipse((x - 74, 950, x + 74, 1080), fill="#39424c"); d.ellipse((x - 56, 966, x + 56, 1066), fill="#fff6d8")
    d.rectangle((W / 2 - 110, 985, W / 2 + 110, 1066), fill="#ffffff", outline="#2e8f52", width=6); txt(d, (W / 2, 1026), "25-08", OSW, 56, "#2e8f52")
    im.save(OUT + "bus_front.png")


def vending():
    W, H = 900, 1600
    im = Image.new("RGB", (W, H), "#e63127"); d = ImageDraw.Draw(im); r = np.random.default_rng(4)
    d.rounded_rectangle((60, 60, W - 60, 1000), 24, fill="#f3f8ff")
    C = ["#e8462e", "#2e7fd6", "#38a857", "#f2b21c", "#7a3fb0", "#ff8a2a", "#12304a", "#e8e2d0"]
    for j in range(3):
        for i in range(6):
            x, y = 130 + i * 110, 120 + j * 290; c = C[r.integers(8)]
            d.rounded_rectangle((x, y + 20, x + 78, y + 180), 18, fill=c); d.rectangle((x + 8, y + 70, x + 70, y + 118), fill="#ffffff"); d.rectangle((x + 22, y, x + 56, y + 24), fill="#c9ced6")
            d.rounded_rectangle((x + 4, y + 200, x + 74, y + 232), 8, fill="#2a6fd0" if j < 2 else "#d8321c")
        d.rectangle((90, 80 + j * 290 + 268, W - 90, 80 + j * 290 + 278), fill="#b8c4d2")
    txt(d, (W / 2, 1085), "つめた〜い", JP, 118, "#ffffff", 5); txt(d, (W / 2, 1200), "ICE COLD", OSW, 104, "#ffffff", 0, track=8)
    d.rounded_rectangle((120, 1310, W - 330, 1500), 18, fill="#1c1f26"); d.rounded_rectangle((W - 270, 1290, W - 110, 1410), 12, fill="#c9ced6"); d.rectangle((W - 220, 1325, W - 160, 1337), fill="#1c1f26")
    im.save(OUT + "vending.png")


def paper():
    """Blank blueprint sheet with its title; the drawing itself is animated on top later."""
    W, H = 1500, 2000
    r = np.random.default_rng(2); n = np.asarray(Image.fromarray((r.random((50, 38)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    a = np.zeros((H, W, 3), np.float32) + np.array([24, 78, 150], np.float32) * (0.90 + 0.2 * n[..., None])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for k in range(0, W, 60):
        d.line((k, 0, k, H), fill=(255, 255, 255, 34 if k % 300 else 70), width=2)
    for k in range(0, H, 60):
        d.line((0, k, W, k), fill=(255, 255, 255, 34 if k % 300 else 70), width=2)
    d.rectangle((44, 44, W - 45, H - 45), outline="#e9f2ff", width=8)
    txt(d, (W / 2, 190), "設計図", JP, 180, "#ffffff", 3, track=30); txt(d, (W / 2, 350), "THE PLAN", OSW, 120, "#ffffff", 0, track=20)
    im.save(OUT + "blueprint.png")


if __name__ == "__main__":
    for f in (plate, banner, safety, station, led, speed, boom, bus, vending, paper):
        f()
    N = ["plate", "banner", "safety", "station", "led", "speed320", "boom", "bus_side", "bus_front", "vending", "blueprint"]
    S = Image.new("RGB", (1500, 1400), "#777"); x = y = h = 0
    for n in N:
        i = Image.open(OUT + n + ".png").convert("RGB"); i.thumbnail((480, 420)); 
        if x + i.width > 1500:
            x = 0; y += h + 8; h = 0
        S.paste(i, (x, y)); x += i.width + 8; h = max(h, i.height)
    S.save("/tmp/signs.jpg")
