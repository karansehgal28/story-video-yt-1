"""Painted signs for the balloon plane film."""
import sys; sys.path[:0] = ["/home/claude/jet/wing", "/home/claude/jet/art"]
import numpy as np, skia, cv2
from ink import *
T = "/home/claude/jet/wing/tex/"
def font(sz): return skia.Font(skia.Typeface.MakeFromFile("/home/claude/jet/fonts/Poppins-ExtraBold.ttf"), sz)
def canvas(w, h): s = skia.Surface(w, h); return s, s.getCanvas()
def save(s, n): s.makeImageSnapshot().save(T + n, skia.kPNG)
def paint(c, st=0): p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(c[i:i + 2], 16) for i in (1, 3, 5)])); (p.setStyle(skia.Paint.kStroke_Style), p.setStrokeWidth(st), p.setStrokeJoin(skia.Paint.kRound_Join)) if st else None; return p
def text(c, s, x, y, sz, col, out=None, ow=0):
    f = font(sz); w = f.measureText(s)
    if out: c.drawString(s, x - w / 2, y, f, paint(out, ow))
    c.drawString(s, x - w / 2, y, f, paint(col))
# tails
s, c = canvas(512, 512); c.clear(0); c.drawCircle(256, 256, 236, paint("#fff3da")); c.drawCircle(256, 256, 236, paint("#ff8a1e", 22)); b = skia.Path(); b.moveTo(140, 200); b.lineTo(330, 200); b.quadTo(326, 380, 235, 384); b.quadTo(146, 380, 140, 200); b.close(); c.drawPath(b, paint("#0e93a6")); c.drawArc(skia.Rect.MakeXYWH(300, 220, 90, 100), -100, 200, False, paint("#0e93a6", 24)); c.drawOval(skia.Rect.MakeXYWH(140, 184, 190, 34), paint("#4a2412"))
for x in (185, 235, 285): p = skia.Path(); p.moveTo(x, 165); p.cubicTo(x - 30, 135, x + 30, 115, x, 82); c.drawPath(p, paint("#0e93a6", 14))
save(s, "w_his.png")
s, c = canvas(512, 512); c.clear(0); c.drawCircle(256, 256, 236, paint("#fff1d2")); c.drawCircle(256, 256, 236, paint("#ffc81e", 22)); text(c, "No.1", 250, 330, 200, "#c9101c"); save(s, "w_boss.png")
# signs of the town and the hangar
def board(n, t, w, h, bg, fg, sz, rim="#fff3da", sub=None, ssz=60):
    s, c = canvas(w, h); c.clear(0); c.drawRoundRect(skia.Rect.MakeXYWH(4, 4, w - 8, h - 8), 40, 40, paint(rim)); c.drawRoundRect(skia.Rect.MakeXYWH(20, 20, w - 40, h - 40), 30, 30, paint(bg)); text(c, t, w / 2, h * (.5 if sub else .5) + sz * (.36 if not sub else .16), sz, fg)
    if sub: text(c, sub, w / 2, h * .5 + sz * .16 + ssz * 1.15, ssz, fg)
    save(s, n + ".png")
board("w_cafe", "CAFÉ", 1024, 320, "#7a2a18", "#ffe9b8", 220); board("w_hotel", "HOTEL", 1024, 300, "#1f5a4a", "#ffe9b8", 200); board("w_bak", "BAKERY", 1024, 280, "#b8641e", "#fff3da", 170); board("w_hang", "SNOW AIR", 1400, 300, "#0e6a7a", "#fff3da", 200)
board("w_empty", "EMPTY", 700, 260, "#c9101c", "#ffffff", 170)
s, c = canvas(700, 700); c.clear(skia.Color(247, 240, 222)); text(c, "NO SNOW", 350, 250, 130, "#1c1c22"); text(c, "ON WINGS", 350, 400, 120, "#1c1c22"); c.drawCircle(350, 540, 70, paint("#c9101c", 22)); save(s, "w_note.png")
# sack
s, c = canvas(512, 512); c.clear(0); b = skia.Path(); text(c, "COFFEE", 256, 300, 118, "#4a2412"); save(s, "w_sack.png")
print("ok")
