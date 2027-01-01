"""Painted signs of the Greek harbour: Greek first, English underneath.   python signsb.py -> tex/g_*.png"""
import os, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
T = "/home/claude/jet/bridge/tex/"
def _f(style):
    for l in subprocess.run(["fc-list", ":lang=el", "file", "family", "style"], capture_output=True, text=True).stdout.splitlines():
        if "Inter" in l and "Display" not in l and style in l and "Italic" not in l: return l.split(":")[0]
BLK, BLD = _f("Black") or _f("ExtraBold"), _f("Bold")
def fit(d, c, s, font, w, h, col, stroke=0, sc=None):
    z = h
    while z > 8:
        try: f = ImageFont.truetype(font, z)
        except Exception: f = ImageFont.load_default(z)
        try: f.set_variation_by_name("Black" if font == BLK else "Bold")
        except Exception: pass
        b = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
        if b[2] - b[0] <= w and b[3] - b[1] <= h: break
        z -= 2
    d.text((c[0] - (b[0] + b[2]) / 2, c[1] - (b[1] + b[3]) / 2), s, font=f, fill=col, stroke_width=stroke, stroke_fill=sc)
def board(name, gr, en, W=1200, H=480, bg="#1f5fb4", fg="#ffffff", fg2="#ffe08a", edge="#ffffff", r=46, split=.60):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((4, 4, W - 5, H - 5), r, fill=bg); d.rounded_rectangle((20, 20, W - 21, H - 21), r - 12, outline=edge, width=10)
    fit(d, (W / 2, H * split * .5 + 26), gr, BLK, W - 120, int(H * .42), fg); fit(d, (W / 2, H * .77), en, BLD, W - 180, int(H * .24), fg2); im.save(T + "g_%s.png" % name)
def round_(name, gr, en):
    im = Image.new("RGBA", (700, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im); import math
    P = [(350 + 340 * math.cos(math.radians(22.5 + 45 * i)), 350 + 340 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]; d.polygon(P, fill="#ffffff"); P = [(350 + 312 * math.cos(math.radians(22.5 + 45 * i)), 350 + 312 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]; d.polygon(P, fill="#d5201a"); fit(d, (350, 300), gr, BLK, 520, 190, "#ffffff"); fit(d, (350, 455), en, BLD, 300, 100, "#ffffff"); im.save(T + "g_%s.png" % name)
def plan_():
    W, H = 1400, 1000; im = Image.new("RGB", (W, H), "#1c4f86"); d = ImageDraw.Draw(im)
    for k in range(0, W, 50): d.line([(k, 0), (k, H)], fill="#2a609a" if k % 250 else "#3f78b4", width=2)
    for k in range(0, H, 50): d.line([(0, k), (W, k)], fill="#2a609a" if k % 250 else "#3f78b4", width=2)
    d.line([(80, 420), (400, 420), (400, 850), (1000, 850), (1000, 420), (1320, 420)], fill="#ffffff", width=12); d.rectangle((410, 760, 990, 830), outline="#ffffff", width=9); d.line([(400, 480), (1000, 480)], fill="#9fd0ff", width=7)
    for x in (520, 700, 880): d.line([(x, 540), (x, 720)], fill="#ffd35a", width=12); d.polygon([(x - 28, 700), (x + 28, 700), (x, 750)], fill="#ffd35a")
    fit(d, (700, 130), "ΓΕΦΥΡΑ ΠΟΥ ΒΟΥΛΙΑΖΕΙ", BLK, 1150, 110, "#ffffff"); fit(d, (700, 260), "A BRIDGE THAT SINKS", BLD, 800, 90, "#ffd35a"); d.rectangle((14, 14, W - 15, H - 15), outline="#ffffff", width=8); im.save(T + "g_plan.png")
if __name__ == "__main__":
    os.makedirs(T, exist_ok=True); print(BLK, BLD)
    board("tav", "ΤΑΒΕΡΝΑ", "TAVERNA", 1500, 420); board("bridge", "ΓΕΦΥΡΑ", "BRIDGE", 1200, 480); board("bboss", "Η ΓΕΦΥΡΑ ΤΟΥ ΑΦΕΝΤΙΚΟΥ", "THE BOSS'S BRIDGE", 2600, 420, bg="#b3261a"); board("harb", "ΛΙΜΑΝΙ", "HARBOUR", 1200, 480); round_("stop", "ΣΤΟΠ", "STOP"); board("plate", "ΑΦΕΝΤΙΚΟ 1", "BOSS 1", 1300, 330, bg="#fbfbf6", fg="#15161c", fg2="#c0281c", edge="#15161c", r=40, split=.66); board("bak", "ΦΟΥΡΝΟΣ", "BAKERY", 1300, 440, bg="#1f5fb4"); board("fish", "ΨΑΡΙΑ", "FISH", 1100, 440, bg="#fbfbf6", fg="#1f5fb4", fg2="#1f5fb4", edge="#1f5fb4"); board("name", "Η ΨΗΛΗ", "THE TALL ONE", 1500, 420, bg="#14284a", fg="#ffd35a", fg2="#ffffff", edge="#ffd35a"); plan_()
    N = sorted(glob.glob(T + "g_*.png")); S = Image.new("RGB", (1560, 1000), "#7f96a8")
    for i, n in enumerate(N): a = Image.open(n).convert("RGBA"); a.thumbnail((500, 230)); S.paste(a, (10 + i % 3 * 515, 10 + i // 3 * 245), a)
    os.makedirs("/home/claude/jet/bridge/pv", exist_ok=True); S.save("/home/claude/jet/bridge/pv/signs.jpg")
