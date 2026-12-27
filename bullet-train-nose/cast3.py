"""New drawings for this short: the kingfisher, the sleeping cat, ear muffs for the villagers."""
import math, sys
sys.path.insert(0, "/home/claude/jet/art"); sys.path.insert(0, "/home/claude/jet/comp")
import rig
from ink import *


def bird(a, t=0.0):
    """Kingfisher: far too long a beak, blue back, orange belly, white throat. Faces right, feet at (0, 1)."""
    BL, BD, BLt = "#1f7fd6", "#0c3f86", "#7fd0ff"
    # tail and feet
    tl = smooth([(-0.42, 0.42, "c"), (-0.98, 0.98, "c"), (-0.74, 1.06, "c"), (-0.20, 0.72, "c")])
    a.shape(tl, BD, 0.060, shade="#06234f", sa=0.6, sdx=0.05, sdy=0.05, sblur=0.04)
    for x in (-0.02, 0.20):
        a.line([(x, 0.74), (x + 0.02, 0.97)], 0.075, "#e2502a", taper=None)
        a.line([(x - 0.10, 1.0), (x + 0.15, 1.0)], 0.070, "#e2502a", taper=None)
    # body: orange belly under a blue back
    bd = smooth([(-0.30, -0.32), (0.18, -0.36), (0.50, 0.02), (0.50, 0.46), (0.18, 0.80), (-0.22, 0.74), (-0.52, 0.38), (-0.52, 0.0)])
    a.shape(bd, "#ff8a2a", 0.064, shade="#b3430c", sa=0.6, sdx=0.10, sdy=0.09, sblur=0.07, lite="#ffd08a", la=0.6)
    wg = smooth([(-0.34, -0.26), (0.02, -0.18), (0.10, 0.18), (-0.14, 0.56), (-0.66, 0.84, "c"), (-0.58, 0.30), (-0.52, 0.0)])
    a.shape(wg, BL, 0.056, shade=BD, sa=0.6, sdx=0.08, sdy=0.07, sblur=0.06, lite=BLt, la=0.7)
    for k in range(4):
        a.shape(oval(-0.26 + 0.10 * (k % 2) - 0.05 * k, 0.02 + 0.14 * k, 0.035), BLt, 0.0)
    a.line([(-0.50, 0.55), (-0.30, 0.46), (-0.10, 0.40)], 0.030, BD); a.line([(-0.56, 0.68), (-0.36, 0.60)], 0.030, BD)
    # beak
    bk = smooth([(0.46, -0.76, "c"), (1.02, -0.68), (1.86, -0.52, "c"), (1.02, -0.50), (0.46, -0.44, "c")])
    a.shape(bk, "#2c3346", 0.060, shade="#0e1220", sa=0.6, sdx=0.02, sdy=0.05, sblur=0.03, lite="#8794b4", la=0.8)
    a.line([(0.50, -0.585), (1.10, -0.565), (1.66, -0.53)], 0.026, "#0b0e18")
    # head
    hd = smooth([(0.0, -1.16), (0.40, -1.04), (0.60, -0.70), (0.52, -0.34), (0.16, -0.16), (-0.26, -0.22), (-0.50, -0.54), (-0.42, -0.96)])
    a.shape(hd, BL, 0.066, shade=BD, sa=0.55, sdx=0.10, sdy=0.09, sblur=0.07, lite=BLt, la=0.8)
    with a.clip(hd):
        a.shape(smooth([(0.10, -0.52), (0.70, -0.60), (0.62, -0.10), (0.10, -0.10), (-0.20, -0.30)]), "#ffffff", 0.0)
        a.shape(smooth([(-0.44, -0.56), (-0.10, -0.62), (0.02, -0.44), (-0.22, -0.28), (-0.52, -0.34)]), "#ff8a2a", 0.0)
        for k in range(6):
            a.shape(oval(-0.30 + 0.13 * k, -0.98 + 0.05 * abs(k - 2.5), 0.032), BLt, 0.0)
    a.ink(hd, 0.066)
    # eye: half closed and very pleased with itself
    a.shape(oval(0.20, -0.70, 0.155), "#ffffff", 0.046)
    a.shape(oval(0.255, -0.68, 0.082), INK, 0.0); a.shape(oval(0.285, -0.715, 0.028), "#ffffff", 0.0)
    a.line([(0.02, -0.80), (0.20, -0.86), (0.38, -0.80)], 0.052, INK, taper=(0.2, 0.2))
    # crest
    for q in ([(-0.30, -1.02), (-0.52, -1.22), (-0.72, -1.22)], [(-0.40, -0.88), (-0.64, -1.00), (-0.82, -0.96)]):
        a.line(q, 0.085, INK, taper=(0.0, 0.8)); a.line(q, 0.045, BL, taper=(0.0, 0.8))


def bird_fly(a, flap=1.0):
    """Kingfisher on the wing, seen from the side, beak first, flying to the right. flap: 1 wings up, 0 edge on, -0.7 wings down."""
    BL, BD, BLt = "#1f7fd6", "#0c3f86", "#7fd0ff"; fl = flap if abs(flap) > 0.12 else 0.12 * (1 if flap >= 0 else -1)

    def wing(pts, col, dk, feathers):
        r = -0.16 if col != BL else 0.02; m = lambda P: [(x + 0.16 * (1 - fl), r + fl * (y - r), *c) for x, y, *c in P]; pts = m(pts); feathers = [m(q) for q in feathers]
        a.shape(smooth(pts), col, 0.062, shade=dk, sa=0.6, sdx=0.08, sdy=0.08, sblur=0.07, lite=BLt if col == BL else None, la=0.7) if col == BL else a.shape(smooth(pts), col, 0.062)
        for q in feathers:
            a.line(q, 0.032, "#06234f", taper=(0.2, 0.3))
    # far wing
    wing([(0.05, -0.18), (-0.05, -0.80), (0.28, -1.62, "c"), (0.62, -1.10), (0.60, -0.40), (0.42, -0.10)], "#155fa8", BD, [[(0.24, -0.40), (0.34, -1.20)]])
    # tail
    a.shape(smooth([(-0.80, 0.02), (-1.62, 0.10, "c"), (-1.52, 0.38, "c"), (-0.76, 0.34)]), BD, 0.060, shade="#06234f", sa=0.6, sdx=0.05, sdy=0.05, sblur=0.04)
    # body
    bd = smooth([(0.66, -0.34), (0.16, -0.30), (-0.52, -0.12), (-0.98, 0.16), (-0.60, 0.46), (0.02, 0.52), (0.52, 0.34), (0.86, 0.04)])
    a.shape(bd, "#ff8a2a", 0.064, shade="#b3430c", sa=0.6, sdx=0.08, sdy=0.10, sblur=0.07, lite="#ffd08a", la=0.4)
    with a.clip(bd):
        a.shape(smooth([(0.9, -0.5), (-1.2, -0.4), (-1.2, 0.20), (-0.5, 0.14), (0.2, 0.02), (0.8, -0.10)]), BL, 0.0)
    a.ink(bd, 0.064)
    # beak
    bk = smooth([(1.16, -0.50, "c"), (1.72, -0.36), (2.52, -0.14, "c"), (1.68, -0.16), (1.12, -0.16, "c")])
    a.shape(bk, "#2c3346", 0.060, shade="#0e1220", sa=0.6, sdx=0.02, sdy=0.05, sblur=0.03, lite="#8794b4", la=0.8)
    a.line([(1.18, -0.33), (1.74, -0.25), (2.30, -0.16)], 0.026, "#0b0e18")
    # head
    hd = smooth([(0.80, -0.80), (1.16, -0.68), (1.32, -0.34), (1.18, -0.02), (0.82, 0.14), (0.46, 0.04), (0.30, -0.30), (0.44, -0.66)])
    a.shape(hd, BL, 0.066, shade=BD, sa=0.55, sdx=0.09, sdy=0.08, sblur=0.07, lite=BLt, la=0.8)
    with a.clip(hd):
        a.shape(smooth([(0.86, -0.20), (1.42, -0.26), (1.34, 0.22), (0.82, 0.22), (0.56, 0.0)]), "#ffffff", 0.0)
        a.shape(smooth([(0.30, -0.24), (0.66, -0.28), (0.78, -0.10), (0.54, 0.08), (0.26, 0.0)]), "#ff8a2a", 0.0)
        for k in range(5):
            a.shape(oval(0.52 + 0.13 * k, -0.62 + 0.05 * abs(k - 2), 0.030), BLt, 0.0)
    a.ink(hd, 0.066)
    a.shape(oval(0.95, -0.38, 0.145), "#ffffff", 0.044); a.shape(oval(1.00, -0.36, 0.078), INK, 0.0); a.shape(oval(1.03, -0.395, 0.026), "#ffffff", 0.0)
    a.line([(0.78, -0.50), (0.95, -0.55), (1.11, -0.48)], 0.050, INK, taper=(0.2, 0.2))
    for q in ([(0.50, -0.72), (0.30, -0.90), (0.08, -0.92)], [(0.40, -0.58), (0.16, -0.70), (-0.04, -0.68)]):
        a.line(q, 0.085, INK, taper=(0.0, 0.8)); a.line(q, 0.045, BL, taper=(0.0, 0.8))
    # near wing, swept up and back
    wing([(0.40, -0.02), (0.18, -0.46), (-0.22, -1.10), (-1.02, -1.78, "c"), (-1.08, -1.44), (-1.30, -1.30, "c"), (-1.20, -1.04), (-1.36, -0.86, "c"), (-1.12, -0.66), (-1.16, -0.44, "c"), (-0.72, -0.10), (-0.10, 0.22)], BL, BD,
         [[(-0.16, -0.36), (-0.62, -0.98), (-1.00, -1.56)], [(-0.24, -0.20), (-0.76, -0.72), (-1.20, -1.10)], [(-0.26, -0.06), (-0.74, -0.42), (-1.18, -0.76)]])
    for k in range(5):
        a.shape(oval(0.10 - 0.13 * k + 0.16 * (1 - fl), 0.02 + fl * (-0.28 - 0.19 * k), 0.040), BLt, 0.0)


def cat(a, t=0.0, muffs=False):
    """Calico cat, curled up and fast asleep. Lies on y = 1, about 3.4 wide."""
    W, WS, OR, BK = "#fff8ee", "#c9b8bf", "#f39a3c", "#3b3340"
    body = smooth([(-1.52, 0.98), (-1.70, 0.46), (-1.30, -0.20), (-0.50, -0.52), (0.44, -0.46), (1.16, -0.10), (1.52, 0.50), (1.38, 0.98), (0.2, 1.04)])
    a.shape(body, W, 0.072, shade=WS, sa=0.75, sdx=0.16, sdy=0.14, sblur=0.12)
    with a.clip(body):
        a.shape(smooth([(-1.9, 0.5), (-1.45, -0.35), (-0.75, -0.62), (-0.42, -0.20), (-0.80, 0.30), (-1.30, 0.62)]), OR, 0.0, shade="#a9540f", sa=0.5, sdx=0.10, sdy=0.10, sblur=0.10)
        a.shape(smooth([(0.10, -0.70), (0.80, -0.55), (1.10, -0.10), (0.62, 0.12), (0.18, -0.12)]), BK, 0.0)
        a.shape(smooth([(1.15, 0.30), (1.8, 0.2), (1.7, 0.95), (1.22, 0.86)]), OR, 0.0)
    a.ink(body, 0.072)
    a.line([(0.50, 0.42), (0.92, 0.30), (1.20, 0.52), (1.24, 0.84)], 0.046, taper=(0.3, 0.2))
    # tail wrapped around the front
    tl = smooth([(1.46, 0.60), (1.30, 0.92), (0.60, 1.02), (-0.20, 0.98), (-0.52, 0.88)], closed=False)
    a.ink(tl, 0.40, INK, bias=0); a.ink(tl, 0.265, OR, bias=0, taper=(0, 0.1)); a.ink(xf(tl, dy=0.06), 0.07, "#a9540f", 0.6, bias=0, taper=(0.2, 0.2))
    a.ink(smooth([(-0.20, 0.98), (-0.52, 0.88)], closed=False), 0.265, BK, bias=0)
    # head resting on the paws
    with a.at(-0.86, 0.44, -6):
        for s in (-1, 1):
            e = smooth([(s * 0.18, -0.52, "c"), (s * 0.56, -0.92, "c"), (s * 0.70, -0.26, "c")])
            a.shape(e, OR if s < 0 else BK, 0.064); a.shape(smooth([(s * 0.32, -0.54, "c"), (s * 0.53, -0.76, "c"), (s * 0.60, -0.40, "c")]), "#f7a9b0", 0.0)
        hd = smooth([(0, -0.60), (0.46, -0.52), (0.78, -0.12), (0.72, 0.30), (0.36, 0.54), (0, 0.58), (-0.36, 0.54), (-0.72, 0.30), (-0.78, -0.12), (-0.46, -0.52)])
        a.shape(hd, W, 0.068, shade=WS, sa=0.7, sdx=0.10, sdy=0.09, sblur=0.08)
        with a.clip(hd):
            a.shape(smooth([(-0.95, -0.7), (-0.10, -0.75), (-0.14, -0.26), (-0.46, 0.02), (-0.92, 0.0)]), OR, 0.0)
            a.shape(smooth([(0.24, -0.75), (0.95, -0.6), (0.92, 0.0), (0.52, -0.06), (0.22, -0.34)]), BK, 0.0)
        a.ink(hd, 0.068)
        for s in (-1, 1):
            a.line([(s * 0.50, 0.02), (s * 0.35, 0.12), (s * 0.18, 0.03)], 0.058, INK if s < 0 else INK, taper=(0.25, 0.25))
            for k in (-1, 1):
                a.line([(s * 0.56, 0.24 + 0.05 * k), (s * 1.02, 0.20 + 0.13 * k)], 0.024, taper=(0.1, 0.7))
        a.shape(smooth([(-0.075, 0.17), (0.075, 0.17), (0.0, 0.25)]), "#f0808c", 0.026)
        a.line([(-0.15, 0.33), (-0.06, 0.37), (0, 0.29), (0.06, 0.37), (0.15, 0.33)], 0.038, taper=(0.2, 0.2))
        for s in (-1, 1):
            a.shape(oval(s * 0.46, 0.27, 0.085), "#ffb3b0", 0.0)
        if muffs:
            b = smooth([(-0.80, -0.05), (-0.62, -0.62), (0, -0.86), (0.62, -0.62), (0.80, -0.05)], closed=False)
            a.ink(b, 0.17, INK, bias=0); a.ink(b, 0.085, "#e23b3b", bias=0)
            for s in (-1, 1):
                a.shape(oval(s * 0.82, 0.02, 0.24), "#ff5a4a", 0.058, shade="#8d1420", sa=0.5, sdx=0.06, sdy=0.05, sblur=0.05, lite="#ffc0b0", la=0.7)
    pw = smooth([(-1.34, 0.86), (-1.05, 0.74), (-0.66, 0.78), (-0.60, 1.0), (-1.30, 1.02)])
    a.shape(pw, W, 0.060, shade=WS, sa=0.6, sdx=0.06, sdy=0.06, sblur=0.05)
    a.line([(-1.06, 0.88), (-1.04, 1.0)], 0.032); a.line([(-0.86, 0.88), (-0.84, 1.0)], 0.032)


def zzz(a, x, y, s=1.0):
    for k, (dx, dy, q) in enumerate(((0, 0, 0.26), (0.34, -0.42, 0.36), (0.80, -0.92, 0.50))):
        with a.at(x + dx * s, y + dy * s, -10 + 9 * k, s, s):
            P = [(-q / 2, -q / 2), (q / 2, -q / 2), (-q / 2, q / 2), (q / 2, q / 2)]
            a.line(P, 0.175, INK, taper=None); a.line(P, 0.085, "#ffffff", taper=None)


MF = dict(beard=(1.02, 0.02, 1.0, -1.42), bun=(0.94, 0.06, 0.94, -1.30), laugher=(1.08, 0.06, 1.04, -1.42))


def fluffy(a, r=0.33, col="#ff6a52", dk="#8d1420", lt="#ffc7b4"):
    """One round, soft ear pad."""
    p = oval(0, 0, r * 1.04, r * 1.18)
    a.shape(p, col, 0.056, shade=dk, sa=0.5, sdx=0.09, sdy=0.08, sblur=0.08, lite=lt, la=0.8)
    for t in (200, 235, 270, 20, 60):
        q = math.radians(t); x, y = r * 0.62 * math.cos(q), r * 0.72 * math.sin(q)
        a.line([(x, y), (x * 1.32 + 0.02, y * 1.30 - 0.02)], 0.030, lt if t >= 200 else dk, 0.9, taper=(0.2, 0.5))


def with_muffs(name, p, cols=("#ff6a52", "#8d1420", "#ffc7b4"), band="#3a4258"):
    """The villager with big fluffy ear muffs on."""
    ex, ey, k, top = MF[name]

    def f(a):
        rig.DRAW[name](a, p)
        foot, piv = {"beard": (5.24, 3.3), "bun": (4.72, 3.0), "laugher": (4.10, 2.6)}[name]
        with rig.body_xf(a, p, foot, piv):
            with a.at(p["hx"], p["hy"] + 0.6, p["ht"] - (7 if name == "laugher" else 0)):
                with a.at(0, -0.6):
                    b = smooth([(-ex - 0.10, ey), (-ex * 1.02, ey - 0.86), (-0.62, top + 0.16), (0, top), (0.62, top + 0.16), (ex * 1.02, ey - 0.86), (ex + 0.10, ey)], closed=False)
                    a.ink(b, 0.215, INK, bias=0); a.ink(b, 0.125, band, bias=0); a.ink(xf(b, dy=-0.025), 0.032, "#b9c4dc", 0.9, bias=0, taper=(0.3, 0.3))
                    for s in (-1, 1):
                        with a.at(s * (ex + 0.12), ey + 0.06):
                            fluffy(a, 0.35 * k, *cols)
    return f


if __name__ == "__main__":
    import cv2
    A = Art(30.0, 7.4, 2.2, 1.9, 74, bg="#7fae6a")
    p = rig.pose("beard", lid=0.42); with_muffs("beard", p)(A)
    with A.at(3.7, 0.5):
        with_muffs("bun", rig.pose("bun", lid=0.40, look=0.6, plans=False, hr=(0.98, 1.55), sr="fist"), ("#ffd34d", "#a3650c", "#fff3c0"))(A)
    with A.at(7.3, 1.1):
        with_muffs("laugher", rig.pose("laugher"), ("#7fd0ff", "#1c5a94", "#e2f6ff"))(A)
    with A.at(11.6, 0.65):
        rig.boss(A, rig.pose("boss", mouth="grin", eyes="", lid=0.55, browA=0.0, look=0.9, lean=24, ht=6, hr=(1.62, 0.02), sr="open", rr=-88, hl=(-0.95, 2.30), sl="fist", front="r"))
    with A.at(16.3, 0.65):
        rig.boss(A, rig.pose("boss", mouth="scowl", lid=0.40, browA=1.0, look=0.7, hl=(0.62, 1.86), hr=(-0.62, 1.92), sl="fist", sr="fist", front="lr"))
    with A.at(20.4, 0.5):
        rig.hero(A, rig.pose("hero", mouth="smirk", look=0.9, lid=0.36, lid2=0.36, browR=0.14))
    with A.at(23.9, 3.6):
        bird(A)
    with A.at(23.9, 0.6):
        cat(A); zzz(A, 0.2, -1.0)
    with A.at(20.9, 4.4, 0, 0.8, 0.8):
        bird_fly(A)
    with A.at(27.2, 4.0):
        cat(A, muffs=True)
    im = A.rgba(); cv2.imwrite("/tmp/cast3.png", im[..., [2, 1, 0]])
