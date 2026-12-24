"""Signs for the second half: runway, notice board, order board, cockpit, office map."""
from signs import *


def takeoff():
    S = Sheet(1500, 810, "#fff4d8")
    S.rect(26, 26, 1448, 758, "#d23a1e", stroke=16, r=30)
    S.rect(26, 26, 1448, 250, "#d23a1e", r=30); S.rect(26, 150, 1448, 126, "#d23a1e")
    S.text("TAKEOFF TEST", 750, 218, 190, "#fff4d8", "alfa", fit=1280)
    S.text("TODAY", 750, 620, 390, "#17131f", "alfa", fit=1100)
    S.grain(4, 41, 8).save("takeoff.png")


def finlogo():
    S = Sheet(800, 800)
    wing(S, 330, 430, 270, "#fff6e2")
    S.save("wallmark_fin.png", alpha=True)


def bread_doodle(S, x, y, s=1.0):
    """Marker drawing: an engine wearing a bread knife's teeth."""
    k = "#17131f"
    S.c.save(); S.c.translate(x, y); S.c.scale(s, s)
    pts = [(-250, -120), (90, -135), (150, -100)]
    z = []
    for i in range(6):
        z += [(150 + (60 if i % 2 == 0 else 0), -100 + 40 * i)]
    S.line([(-250, -120), (90, -135), (150, -110)], k, 14)
    zz = [(150, -110)]
    for i in range(6):
        zz += [(235, -92 + 37 * i), (150, -73 + 37 * i)]
    S.line(zz, "#d8323a", 15)
    S.line([(-250, 120), (90, 135), (150, 112)], k, 14)
    S.line([(-250, -120), (-285, 0), (-250, 120)], k, 14)
    S.line([(-250, -120), (-215, 0), (-250, 120)], k, 10)
    S.line([(20, -133), (48, 0), (20, 133)], k, 9)
    # slice of toast being cut
    S.line([(250, 60), (420, 30), (440, 190), (285, 215), (250, 60)], "#b06a2a", 14)
    S.line([(250, 60), (240, 20), (300, -5), (400, -10), (430, 20), (420, 30)], "#b06a2a", 14)
    for i, a in enumerate((-0.6, -0.2, 0.2)):
        S.line([(300 + 40 * i, -60 - 8 * i), (310 + 48 * i, -105 - 6 * i)], k, 9)
    # face
    S.circ(-120, -25, 13, k); S.circ(-50, -28, 13, k)
    S.line([(-140, 38), (-110, 62), (-70, 62), (-35, 34)], k, 11)
    S.c.restore()


def notice():
    """Cork notice board full of pinned paper with the doodle in the middle."""
    W, H = 2400, 1600
    from PIL import Image as I
    cork = np.asarray(I.open("/home/claude/jet/tex/cork.png").convert("L").resize((H, H)), float) / 255
    cork = np.tile(cork, (1, 2))[:H, :W]
    base = np.array([196, 142, 84.0])[None, None] * (0.72 + 0.5 * cork[..., None])
    S = Sheet(W, H)
    r = random.Random(3)
    def sheet(x, y, w, h, rot, col="#fffdf4", lines=True, seed=0, pin="#d8323a", title=None, tc="#17131f"):
        S.c.save(); S.c.translate(x, y); S.c.rotate(rot)
        S.rect(-w / 2 + 12, -h / 2 + 16, w, h, "#2a1608", 0.45, blur=14)
        S.rect(-w / 2, -h / 2, w, h, col)
        if title:
            S.text(title, 0, -h / 2 + 78, 64, tc, "o6", fit=w * 0.84)
        if lines:
            q = random.Random(seed)
            for i in range(int((h - 150) / 34)):
                S.rect(-w / 2 + 34, -h / 2 + 116 + i * 34, (w - 68) * q.uniform(0.55, 1), 10, "#9a9484", 0.8, r=5)
        S.circ(0, -h / 2 + 22, 17, "#1a0d06", 0.4, blur=5); S.circ(-3, -h / 2 + 16, 16, pin); S.circ(-8, -h / 2 + 11, 5, "#ffffff", 0.8)
        S.c.restore()
    sheet(330, 380, 420, 540, -5, seed=1, title="SHIFT PLAN", pin="#2a62b8")
    sheet(330, 1130, 430, 560, 4, "#dff1f7", seed=2, title="LUNCH MENU", pin="#f2b21c")
    sheet(2060, 360, 440, 520, 5, "#fff0c2", seed=3, title="LOST: 1 GLOVE", pin="#2fa84f")
    sheet(2070, 1120, 420, 580, -4, seed=4, title="SMOOTH IS BEST", pin="#d8323a", tc="#0f7f8c")
    # the star of the board
    S.c.save(); S.c.translate(1200, 800); S.c.rotate(-2.2)
    S.rect(-590 + 18, -640 + 26, 1180, 1280, "#2a1608", 0.5, blur=22)
    S.rect(-590, -640, 1180, 1280, "#fffdf6")
    S.text("THE", 0, -440, 170, "#17131f", "mark")
    S.text("BREAD KNIFE", 0, -225, 230, "#d8323a", "mark", fit=1060)
    S.line([(-500, -180), (-150, -160), (200, -176), (510, -158)], "#17131f", 14)
    bread_doodle(S, -70, 170, 1.55)
    S.text("HA HA HA!", 250, 560, 120, "#17131f", "mark", rot=-6)
    for q in (-1, 1):
        S.rect(q * 480 - 70, -665, 140, 60, "#f7e08a", 0.92)
    S.c.restore()
    top = S.arr().astype(float)
    a = top[..., 3:4] / 255
    # skia surface is premultiplied; toarray returned straight alpha
    out = base * (1 - a) + top[..., :3] * a
    I.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT + "notice.png")
    print("notice.png")


def orders():
    """Flip-board of plane orders: nobody ticks the toothed one."""
    W, H = 1500, 2000
    S = Sheet(W, H, "#10222a")
    S.rect(24, 24, W - 48, H - 48, "#f2b21c", stroke=10, r=26)
    S.text("PLANE ORDERS", W / 2, 215, 190, "#ffd24a", "alfa", fit=1240)
    S.line([(90, 275), (W - 90, 275)], "#ffd24a", 8)
    y = 300
    for i in range(7):
        yy = y + i * 200
        S.rect(80, yy + 18, W - 160, 168, "#0a151b", r=18)
        x = 110
        for ch in "PLANE %d" % (i + 1):
            if ch != " ":
                S.rect(x, yy + 36, 72, 132, "#1d2f38", r=10)
                S.text(ch, x + 36, yy + 146, 128, "#f4ead2", "bebas")
                S.line([(x, yy + 102), (x + 72, yy + 102)], "#0a151b", 5)
            x += 80
        x = 770
        for ch in "SMOOTH":
            S.rect(x, yy + 36, 88, 132, "#1f4f3a", r=10)
            S.text(ch, x + 44, yy + 146, 128, "#a9ffcf", "bebas")
            S.line([(x, yy + 102), (x + 88, yy + 102)], "#0a151b", 5)
            x += 98
    yy = y + 7 * 200
    S.rect(80, yy + 18, W - 160, 200, "#2b0d0f", r=18); S.rect(80, yy + 18, W - 160, 200, "#d8323a", stroke=6, r=18)
    S.text("BREAD KNIFE", 425, yy + 168, 150, "#ffb3a6", "bebas", fit=600)
    S.text("0 ORDERS", 1080, yy + 168, 150, "#ff5a4a", "bebas", fit=560)
    S.grain(3, 13, 5).save("orders.png")


def testplate():
    for nm, t, c in (("plate_smooth.png", "SMOOTH ENGINE", "#d23a1e"), ("plate_teeth.png", "HIS ENGINE", "#0f7f8c")):
        S = Sheet(1500, 360, c)
        S.rect(18, 18, 1464, 324, "#fff1d6", stroke=10, r=20)
        S.text(t, 750, 268, 260, "#fff1d6", "bebas", fit=1300, track=8)
        S.grain(4, 17, 6).save(nm)


def throttle():
    """Quadrant label strip: LOW / HALF / FULL."""
    S = Sheet(400, 1600, "#14181d")
    S.rect(12, 12, 376, 1576, "#3a444e", stroke=8, r=26)
    for t, y, c in (("FULL", 210, "#ff5a3a"), ("HALF", 800, "#ffc13a"), ("LOW", 1400, "#4fd37a")):
        S.rect(40, y - 100, 320, 170, c, r=22)
        S.text(t, 200, y + 42, 160, "#14181d", "alfa", fit=280)
    for i in range(29):
        y = 160 + i * 46
        if all(abs(y - q + 15) > 110 for q in (210, 800, 1400)):
            S.line([(70, y), (170 if i % 2 else 120, y)], "#c9d3df", 6)
    S.grain(2, 19, 3).save("throttle.png")


def screens():
    """Cockpit displays."""
    S = Sheet(1000, 1000, "#05080c")
    S.path(poly([(0, 0), (1000, 0), (1000, 560), (0, 440)]), "#2f8fe0"); S.path(poly([(0, 440), (1000, 560), (1000, 1000), (0, 1000)]), "#a8672a")
    S.line([(0, 440), (1000, 560)], "#ffffff", 10)
    for i in range(-3, 4):
        if i:
            S.line([(430 - abs(i) * 8, 500 + i * 85), (570 + abs(i) * 8, 500 + i * 85)], "#ffffff", 7)
    S.line([(300, 500), (430, 500), (460, 540)], "#ffd24a", 16); S.line([(700, 500), (570, 500), (540, 540)], "#ffd24a", 16)
    S.rect(30, 120, 130, 760, "#0b0f14", 0.85, r=14); S.rect(840, 120, 130, 760, "#0b0f14", 0.85, r=14)
    for i in range(9):
        S.text(str(100 + i * 20), 95, 200 + i * 80, 52, "#ffffff", "o5"); S.text(str(i * 2), 905, 200 + i * 80, 52, "#ffffff", "o5")
    S.save("scr_att.png")
    S = Sheet(1000, 1000, "#05080c")
    for i, c in ((1, "#1f6f4a"), (2, "#1f6f4a"), (3, "#1f6f4a"), (4, "#1f6f4a")):
        S.circ(500, 760, i * 160, c, stroke=5)
    for k in range(24):
        t = math.pi + k * math.pi / 23
        S.line([(500 + 620 * math.cos(t), 760 + 620 * math.sin(t)), (500 + 660 * math.cos(t), 760 + 660 * math.sin(t))], "#ddffff", 6)
    S.line([(500, 760), (500, 420), (640, 220), (650, 60)], "#ff5ad0", 12)
    S.path(poly([(500, 690), (545, 800), (500, 775), (455, 800)]), "#ffd24a")
    S.save("scr_nav.png")
    S = Sheet(1000, 1000, "#05080c")
    for i, x in enumerate((290, 710)):
        for j, y in enumerate((250, 640)):
            pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(x - 150, y - 150, x + 150, y + 150), 150, 240)
            S.path(pa, "#5a6a78", w=26)
            pa = skia.Path(); pa.addArc(skia.Rect.MakeLTRB(x - 150, y - 150, x + 150, y + 150), 150, 80 + 20 * j)
            S.path(pa, "#4fe08a", w=26)
            S.text(("88", "54")[j], x, y + 40, 110, "#ffffff", "o6")
    S.text("ENGINES", 500, 90, 74, "#7fd6ff", "o6", track=10)
    for i in range(6):
        S.rect(110 + i * 135, 850, 110, 80, ("#1f6f4a", "#6f5a1f")[i == 4], r=12)
    S.save("scr_eng.png")


def worldmap():
    """Office wall map. Land comes from a small hand-made outline set; routes are drawn later as light."""
    W, H = 3200, 1700
    S = Sheet(W, H, "#12606c")
    def P(lon, lat):
        return (W * (lon + 180) / 360, H * (0.5 - lat / 165))
    for lon in range(-180, 181, 20):
        S.line([P(lon, 82), P(lon, -82)], "#2b8793", 3, 0.7)
    for lat in range(-80, 81, 20):
        S.line([P(-180, lat), P(180, lat)], "#2b8793", 3, 0.7)
    land = {
        "na": [(-166, 66), (-156, 71), (-128, 70), (-110, 68), (-95, 69), (-82, 68), (-80, 62), (-94, 59), (-92, 57), (-82, 55), (-79, 52), (-77, 58), (-73, 62), (-65, 59), (-57, 52), (-66, 50), (-64, 46), (-70, 43), (-74, 40), (-76, 35), (-81, 31), (-80, 25), (-83, 29), (-90, 30), (-97, 27), (-97, 21), (-91, 18), (-87, 21), (-88, 16), (-83, 14), (-82, 9), (-86, 12), (-95, 16), (-105, 20), (-109, 26), (-114, 31), (-117, 33), (-124, 40), (-124, 48), (-131, 55), (-140, 60), (-152, 59), (-163, 56), (-157, 60), (-165, 62)],
        "gl": [(-55, 60), (-43, 60), (-22, 70), (-20, 78), (-35, 83), (-60, 81), (-70, 77), (-55, 70)],
        "sa": [(-80, 8), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-36, -6), (-39, -15), (-48, -26), (-57, -36), (-65, -42), (-67, -50), (-73, -53), (-75, -46), (-72, -30), (-70, -18), (-80, -5)],
        "eu": [(-9, 37), (-9, 43), (-1, 44), (-4, 48), (2, 51), (8, 54), (9, 57), (12, 55), (20, 55), (24, 59), (29, 60), (22, 60), (21, 63), (25, 65), (18, 61), (17, 57), (12, 56), (8, 58), (6, 61), (14, 67), (25, 71), (40, 67), (44, 66), (55, 68), (68, 68), (73, 72), (90, 75), (105, 77), (115, 73), (140, 72), (160, 69), (178, 68), (178, 65), (163, 60), (160, 52), (156, 57), (142, 59), (136, 54), (140, 48), (131, 43), (127, 39), (128, 35), (125, 38), (121, 39), (120, 35), (121, 29), (113, 22), (108, 20), (109, 13), (105, 9), (100, 13), (103, 2), (99, 8), (98, 16), (92, 21), (87, 21), (80, 14), (77, 8), (73, 17), (70, 22), (66, 25), (57, 26), (50, 30), (56, 24), (59, 22), (52, 16), (44, 13), (39, 21), (35, 28), (34, 32), (36, 36), (28, 36), (26, 40), (23, 37), (19, 41), (13, 45), (18, 40), (16, 38), (12, 42), (8, 44), (3, 42), (0, 39), (-5, 36)],
        "uk": [(-5, 50), (1, 51), (0, 54), (-3, 58), (-6, 57), (-4, 54)],
        "af": [(-6, 35), (10, 37), (12, 33), (20, 31), (32, 31), (36, 23), (43, 12), (51, 12), (41, -2), (40, -15), (35, -24), (28, -33), (18, -34), (12, -17), (13, -5), (9, 4), (-4, 5), (-12, 8), (-17, 15), (-13, 27)],
        "mg": [(44, -16), (50, -15), (47, -25), (44, -23)],
        "au": [(114, -22), (122, -17), (130, -12), (136, -12), (141, -17), (143, -11), (147, -19), (153, -27), (150, -37), (141, -38), (132, -32), (116, -35)],
        "jp": [(130, 32), (135, 34), (140, 35), (142, 40), (145, 43), (141, 45), (139, 38), (132, 35)],
        "bo": [(109, 1), (117, 7), (118, 1), (114, -4), (110, -3)], "su": [(95, 5), (104, -2), (106, -6), (101, -3)], "ng": [(131, -1), (141, -3), (150, -10), (142, -9), (138, -8)],
        "nz": [(173, -35), (178, -38), (172, -44), (167, -46), (172, -41)], "ic": [(-24, 65), (-14, 66), (-15, 64), (-22, 63)], "ph": [(120, 18), (124, 12), (126, 7), (122, 8), (120, 14)],
    }
    for nm, pts in land.items():
        q = [P(*p) for p in pts]
        pa = smooth([(x, y) for x, y in q], True, 0.22)
        S.c.save(); S.c.translate(10, 14); S.path(pa, "#0a3c45", 0.6, blur=8); S.c.restore()
        S.path(pa, "#f1dcae"); S.path(pa, "#c79a55", w=6)
    S.rect(0, 0, W, H, "#7a4a22", stroke=60)
    S.grain(4, 23, 9).save("worldmap.png")


if __name__ == "__main__":
    takeoff(); finlogo(); notice(); orders(); testplate(); throttle(); screens(); worldmap()
