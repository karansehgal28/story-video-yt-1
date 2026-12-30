"""Painted things of the bank film (Los Angeles, 1978).   python signs7.py  -> tex/*.png"""
import math, os, sys
sys.path.insert(0, "/home/claude/jet/car")
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from signs4 import fit, f, OSW, SLAB, RUSSO, BEB
T = "/home/claude/jet/bnk/tex/"; HAND, PAT, STA = "permanent-marker-latin-400-normal.ttf", "patrick-hand-latin-400-normal.ttf", "staatliches-latin-400-normal.ttf"


def plain(name, s, W, H, bg, fg, edge=None, font=RUSSO, rim=16, r=50, wk=.86, hk=.62, sub=None, fg2="#ffd76a", split=.64, sfont=OSW):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, W - 1, H - 1), r, fill=bg)
    if edge: d.rounded_rectangle((rim * 1.3, rim * 1.3, W - rim * 1.3, H - rim * 1.3), max(4, r - rim), outline=edge, width=rim)
    if sub: fit(d, (W / 2, H * (split / 2 + .06)), s, font, W * wk, H * split * .74, fg); fit(d, (W / 2, H * (split + (1 - split) * .40)), sub, sfont, W * .78, H * (1 - split) * .56, fg2)
    else: fit(d, (W / 2, H / 2), s, font, W * wk, H * hk, fg)
    im.save(T + name + ".png"); return im


CITY = dict(LOS_ANGELES=(34.0, -118.2), NEW_YORK=(40.7, -74.0), LONDON=(51.5, -.1), PARIS=(48.8, 2.3), RIO=(-22.9, -43.2), CAIRO=(30.0, 31.2), TOKYO=(35.7, 139.7), SYDNEY=(-33.9, 151.2), DELHI=(28.6, 77.2), CAPE_TOWN=(-33.9, 18.4), HONG_KONG=(22.3, 114.2), MEXICO_CITY=(19.4, -99.1), ZURICH=(47.4, 8.5))
MW, MH = 2880, 1280
def mapxy(lat, lon): return (MW * ((lon + 180 - 12) % 360) / 360, MH * (74 - lat) / 128)          # -54 .. 74 degrees


def worldmap():
    from global_land_mask import globe
    im = np.zeros((MH, MW, 3), np.float32); bg = np.array([10, 40, 48], np.float32); yy, xx = np.mgrid[0:MH, 0:MW]; im[:] = bg * (1.15 - .5 * np.abs(yy / MH - .5))[..., None]; p = 15.0
    for gx in range(1, 24): cv2.line(im, (int(MW * gx / 24), 0), (int(MW * gx / 24), MH), (18, 70, 78), 2, cv2.LINE_AA)
    for gy in range(1, 11): cv2.line(im, (0, int(MH * gy / 11)), (MW, int(MH * gy / 11)), (18, 70, 78), 2, cv2.LINE_AA)
    lay = np.zeros_like(im); n = 0
    for j in range(int(MH / p * 1.16)):
        y = (j + .5) * p * .866
        for i in range(int(MW / p) + 1):
            x = (i + (.5 if j % 2 else 0)) * p; lat, lon = 74 - 128 * y / MH, ((360 * x / MW + 12) % 360) - 180
            if y < MH and x < MW and globe.is_land(max(-89, min(89, lat)), max(-179.9, min(179.9, lon))): cv2.circle(lay, (int(x * 16), int(y * 16)), int(5.6 * 16), (70, 235, 215), -1, cv2.LINE_AA, 4); n += 1
    im = np.maximum(im, lay) + .55 * cv2.GaussianBlur(lay, (0, 0), 9); I = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(I)
    for k, (la, lo) in CITY.items():
        x, y = mapxy(la, lo); big = k in ("LOS_ANGELES", "NEW_YORK"); r = 17 if big else 10
        for q, c in ((r * 2.1, "#7a3a10"), (r * 1.4, "#ff8a1e"), (r * .8, "#fff2c0")): d.ellipse((x - q, y - q, x + q, y + q), fill=c)
        if big: fit(d, (x - (196 if k[0] == "L" else -178), y + (4 if k[0] == "L" else 0)), k.replace("_", " "), OSW, 330, 56, "#ffe9a8", "#0a2830", 6)
        else: fit(d, (x, y + 36), k.replace("_", " "), OSW, 220, 26, "#a8fff0", "#0a2830", 4)
    I.save(T + "map.png"); print("map", n)


def note(name, code, pin=True):
    """TODAY'S CODE, big, on yellow paper, written with a fat marker."""
    W, H = 1500, 1100; im = Image.new("RGB", (W, H), "#ffe873"); d = ImageDraw.Draw(im)
    for i in range(9): d.line([(0, 210 + 104 * i), (W, 210 + 104 * i)], fill="#e6cc58", width=4)
    fit(d, (W / 2, 180), "TODAY'S CODE", HAND, 1220, 190, "#b01a12"); d.line([(170, 300), (1330, 286)], fill="#b01a12", width=16); fit(d, (W / 2, 640), code, HAND, 1300, 480, "#1c1a2a"); fit(d, (W / 2, 1000), "TOP SECRET!!", HAND, 760, 110, "#b01a12"); im.save(T + name + ".png")


def menu():
    W, H = 900, 1240; im = Image.new("RGB", (W, H), "#fdfaf0"); d = ImageDraw.Draw(im); d.rectangle((30, 30, W - 31, H - 31), outline="#2f7f6a", width=14); fit(d, (W / 2, 140), "LUNCH MENU", SLAB, 700, 110, "#2f7f6a"); L = [("MON", "MEAT LOAF"), ("TUE", "MEAT LOAF"), ("WED", "OLD MEAT LOAF"), ("THU", "SOUP (MEAT LOAF)"), ("FRI", "FISH?")]
    for i, (a, b) in enumerate(L): y = 330 + 175 * i; fit(d, (150, y), a, OSW, 150, 70, "#b01a12"); fit(d, (530, y), b, OSW, 540, 74, "#1c1a2a"); d.line([(80, y + 80), (W - 80, y + 80)], fill="#c9d8d0", width=4)
    im.save(T + "menu.png")


def paper(name, col, k, W=700, H=900):
    im = Image.new("RGB", (W, H), col); d = ImageDraw.Draw(im); r = np.random.default_rng(k); d.rectangle((60, 60, 60 + 380, 110), fill="#4a4a58")
    for i in range(16): y = 170 + 42 * i; d.rectangle((60, y, 60 + int(r.uniform(.45, .95) * (W - 120)), y + 12), fill="#8a8a98")
    if k % 2: d.ellipse((430, 620, 620, 810), outline="#c23a2a", width=14); fit(d, (525, 715), "OK", SLAB, 120, 80, "#c23a2a")
    im.save(T + name + ".png")


def book():
    """Two pages of the phone book: BANKS."""
    W, H = 1500, 2100; im = Image.new("RGB", (W, H), "#fff3b8"); d = ImageDraw.Draw(im); fit(d, (W / 2, 130), "BANKS", SLAB, 560, 170, "#1c1a2a"); d.line([(80, 250), (W - 80, 250)], fill="#1c1a2a", width=12); L = [("BIG BANK", "555-0110"), ("OTHER BANK", "555-0142"), ("BANK BANK", "555-0168"), ("SLOW BANK", "555-0173"), ("BANK, INC.", "555-0185"), ("YOUR BANK", "555-0191"), ("RIVERBANK", "555-0199")]
    for i, (a, b) in enumerate(L):
        y = 420 + 235 * i; fd = f(OSW, 128); d.text((110, y - 86), a, font=fd, fill="#1c1a2a"); w = d.textlength(b, font=fd); d.text((W - 110 - w, y - 86), b, font=fd, fill="#1c1a2a"); x0 = 110 + d.textlength(a, font=fd) + 30
        for x in np.arange(x0, W - 130 - w, 34): d.ellipse((x, y + 40, x + 9, y + 49), fill="#5a5448")
        d.line([(110, y + 122), (W - 110, y + 122)], fill="#d8c88a", width=4)
    q = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = ImageDraw.Draw(q)
    for k in range(3): e.line([(90, 405 + 26 * k), (560, 455 - 20 * k), (1000, 400 + 30 * k), (W - 80, 440 - 14 * k)], fill="#c81e14", width=22, joint="curve")
    im.paste(q, (0, 0), q); im.save(T + "book.png"); im2 = Image.new("RGB", (W, H), "#fff3b8"); d = ImageDraw.Draw(im2); r = np.random.default_rng(4); fit(d, (W / 2, 130), "BAKERS", SLAB, 640, 150, "#1c1a2a"); d.line([(80, 250), (W - 80, 250)], fill="#1c1a2a", width=12)
    for i in range(26): y = 320 + 68 * i; d.rectangle((110, y, 110 + int(r.uniform(.25, .5) * W), y + 22), fill="#6a6454"); d.rectangle((W - 420, y, W - 110, y + 22), fill="#6a6454")
    im2.save(T + "book2.png")


def news():
    W, H = 1500, 1900; im = Image.new("RGB", (W, H), "#f4efe0"); d = ImageDraw.Draw(im); fit(d, (W / 2, 140), "THE DAILY NEWS", SLAB, 1300, 170, "#1c1a2a"); d.line([(70, 260), (W - 70, 260)], fill="#1c1a2a", width=10); fit(d, (W / 2, 470), "BANK IS FINE,", OSW, 1340, 270, "#1c1a2a"); fit(d, (W / 2, 800), "SAYS BANK", OSW, 1200, 270, "#1c1a2a"); d.rectangle((80, 1010, 760, 1520), fill="#b8b2a2"); d.rectangle((150, 1180, 690, 1520), fill="#6a665c"); [d.rectangle((190 + 84 * i, 1210, 230 + 84 * i, 1520), fill="#d8d2c2") for i in range(6)]; d.polygon([(130, 1190), (420, 1060), (710, 1190)], fill="#4a463e")
    for i in range(19): y = 1015 + 44 * i; d.rectangle((810, y, W - 90 - (i * 37) % 160, y + 16), fill="#8a8678")
    for i in range(7): y = 1570 + 44 * i; d.rectangle((90, y, 750 - (i * 53) % 200, y + 16), fill="#8a8678")
    im.save(T + "news.png")


def mug():
    """Wall with height lines."""
    W, H = 1600, 2000; im = Image.new("RGB", (W, H), "#e9e4d6"); d = ImageDraw.Draw(im)
    for i in range(14): y = H - 60 - 140 * i; big = i % 2 == 0; d.line([(0, y), (W, y)], fill="#2a3a4a" if big else "#8a949c", width=12 if big else 6)
    for i in range(7): y = H - 60 - 280 * i; [fit(d, (x, y - 62), "%d ft" % i, OSW, 200, 84, "#2a3a4a") for x in (150, W - 150)]
    im.save(T + "mug.png")


def fbi():
    W = 1600; im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = W / 2
    for r, q in ((790, "#e0b04c"), (740, "#14264e"), (560, "#e0b04c"), (530, "#23428a")): d.ellipse((c - r, c - r, c + r, c + r), fill=q)
    for i in range(26): a = 2 * math.pi * i / 26; x, y = c + 650 * math.cos(a), c + 650 * math.sin(a); d.polygon([(x + 46 * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5), y - 46 * (1 if k % 2 == 0 else .42) * math.cos(k * math.pi / 5)) for k in range(10)], fill="#ffe08a")
    fit(d, (c, c), "FBI", SLAB, 860, 420, "#fff4dc"); im.save(T + "fbi.png")


def screen():
    W, H = 1200, 860; im = Image.new("RGB", (W, H), "#06180f"); d = ImageDraw.Draw(im); fit(d, (W / 2, 150), "SEND TO: NEW YORK", OSW, 1000, 120, "#57ff9a"); fit(d, (W / 2, 420), "$10,000,000", OSW, 1100, 270, "#b8ffd0"); fit(d, (W / 2, 700), "ARE YOU SURE?   Y / Y", OSW, 900, 100, "#57ff9a"); a = np.array(im).astype(np.float32); a += .7 * cv2.GaussianBlur(a, (0, 0), 12); a[::6] *= .72; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(T + "screen.png")


def bill():
    W, H = 900, 400; im = Image.new("RGB", (W, H), "#7fb06a"); d = ImageDraw.Draw(im); d.rectangle((20, 20, W - 21, H - 21), outline="#2f5a30", width=16); d.rectangle((60, 60, W - 61, H - 61), outline="#b9dca0", width=8); d.ellipse((W / 2 - 130, 60, W / 2 + 130, H - 60), fill="#cfe8b8", outline="#2f5a30", width=12); fit(d, (W / 2, H / 2), "$", SLAB, 150, 190, "#2f5a30"); [fit(d, (x, y), "100", SLAB, 130, 66, "#2f5a30") for x in (130, W - 130) for y in (96, H - 96)]; im.save(T + "bill.png")


def towerwin(name, seed, day=False, W=1024, H=2048, nx=16, ny=40, base="#2a2430", lit=("#ffd890", "#ffb860", "#fff0c8"), p=.34):
    """Windows of a tower."""
    r = np.random.default_rng(seed); im = Image.new("RGB", (W, H), base); d = ImageDraw.Draw(im); w, h = W / nx, H / ny
    for j in range(ny):
        for i in range(nx): c = lit[int(r.integers(0, len(lit)))] if r.random() < p else ("#3a3c52" if r.random() < .5 else "#30324a"); d.rectangle((i * w + w * .16, j * h + h * .20, i * w + w * .86, j * h + h * .84), fill=c)
    im.save(T + name + ".png")


def stripes():
    """1970s supergraphic: four bands that run along the wall and turn upwards."""
    import skia
    W, H = 2400, 900; S_ = skia.Surface(W, H); c = S_.getCanvas(); c.clear(skia.ColorSetRGB(239, 227, 200)); C = ["#7a2f1c", "#d8541c", "#f2a02c", "#ffd76a"]; b = 82
    for i, q in enumerate(C):
        y = 480 + b * i; R = 120 + b * i; p = skia.Path(); p.moveTo(-50, y); p.lineTo(1500, y); p.arcTo(skia.Rect.MakeLTRB(1500 - R, y - 2 * R, 1500 + R, y), 90, -90, False); p.lineTo(1500 + R, -50); r, g, b_ = (int(q[k:k + 2], 16) for k in (1, 3, 5)); c.drawPath(p, skia.Paint(Color=skia.ColorSetRGB(r, g, b_), Style=skia.Paint.kStroke_Style, StrokeWidth=b + 1, AntiAlias=True))
    S_.makeImageSnapshot().save(T + "stripes.png", skia.kPNG)


def phonecard():
    W, H = 700, 420; im = Image.new("RGB", (W, H), "#f4f0e2"); d = ImageDraw.Draw(im); fit(d, (W / 2, 110), "LOCAL CALL", OSW, 560, 110, "#1c1a2a"); fit(d, (W / 2, 285), "10\u00a2", SLAB, 420, 200, "#c8261c"); im.save(T + "pcard.png")


def dialplate():
    """Numbers under the holes of the dial: picture of the whole round plate."""
    W = 1200; im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = W / 2; d.ellipse((6, 6, W - 7, W - 7), fill="#f4f0e2")
    for i in range(10): a = math.radians(-62 + 0 + 30 * i); x, y = c + 432 * math.cos(-a), c + 432 * math.sin(-a); fit(d, (x, y), "1234567890"[i], RUSSO, 118, 118, "#1c1a2a")
    im.save(T + "dialplate.png")


def wood_label(name, s, W=1200, H=300, bg="#2a1a10", fg="#f2c86a", font=SLAB): plain(name, s, W, H, bg, fg, fg, font, 10, 20, .84, .5)


if __name__ == "__main__":
    worldmap(); note("note1", "4739"); note("note2", "8261"); menu(); [paper("pap%d" % k, c, k) for k, c in enumerate(("#ffffff", "#fdf3c8", "#ffe0e0", "#e4f2ff"))]; book(); news(); mug(); fbi(); screen(); bill(); [towerwin("win%d" % k, k + 3, p=(.30, .45, .22)[k]) for k in range(3)]; stripes(); phonecard(); dialplate()
    plain("s_bank", "BANK", 1800, 560, "#00000000", "#fff4dc", None, SLAB, 16, 10, .94, .86); plain("s_phone", "PHONE", 1100, 230, "#f6fbff", "#1f4fae", None, RUSSO, 8, 6, .72, .70); plain("s_wire", "WIRE ROOM", 1200, 620, "#c8261c", "#ffffff", "#ffffff", RUSSO, 18, 40, .84, .5, "KEEP OUT. PLEASE.", "#ffd76a", .60)
    plain("s_gate", "GATE 7", 1400, 420, "#ffc41f", "#1c1a2a", None, RUSSO, 10, 30, .80, .62, "LOS ANGELES", "#1c1a2a", .62); wood_label("s_law", "LAWYER"); wood_label("s_judge", "JUDGE"); plain("s_10", "NO. 4739", 1300, 520, "#1c1a22", "#f4f0e2", "#f4f0e2", OSW, 12, 20, .84, .52, "10 YEARS?", "#ffd76a", .60)
    print("signs done")
