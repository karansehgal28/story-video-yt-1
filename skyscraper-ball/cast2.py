"""New props and party wear for the cast of the first video."""
import math, sys
sys.path.insert(0, "/home/claude/jet/art"); sys.path.insert(0, "/home/claude/jet/comp")
import rig
from cast import *
from ink import *
from rig import arm, body_xf, layer, layer_boot, legs


# ------------------------------------------------------------------ bolt cutters as long as the man who carries them
def cutters(a, open_=1.0):
    """Pivot at the origin, jaws toward +x, handles toward -x. open_ 0 closed .. 1 wide."""
    RED, RD, RL = "#d8262c", "#6d0b16", "#ff9a8a"
    ang = 5 + 17 * open_
    for s in (1, -1):
        with a.at(0, 0, s * ang):
            # steel tube handle, red paint, black rubber grip
            h = smooth([(-0.18, s * 0.10), (-0.62, s * 0.20), (-1.20, s * 0.22), (-3.05, s * 0.16)], closed=False)
            a.ink(h, 0.235, INK, bias=0)
            a.ink(h, 0.150, RED, bias=0)
            a.ink(xf(h, dy=-0.035), 0.036, RL, 0.95, bias=0, taper=(0.2, 0.2))
            a.ink(xf(h, dy=0.045), 0.030, RD, 0.7, bias=0, taper=(0.2, 0.2))
            g = capsule(-2.28, s * 0.185, -3.10, s * 0.155, 0.150, 0.160)
            a.shape(g, "#2b2836", 0.050, shade="#0c0a12", sa=0.6, sdx=0.03, sdy=0.05, sblur=0.04, lite="#8d86a6", la=0.6)
            for k in range(5):
                x = -2.42 - 0.14 * k
                a.line([(x, s * 0.18 - 0.10), (x, s * 0.18 + 0.10)], 0.026, "#0c0a12", taper=None)
    for s in (1, -1):
        with a.at(0, 0, s * (2 + 15 * open_)):
            # short, thick jaws
            j = smooth([(-0.30, s * 0.05, "c"), (-0.26, s * 0.27), (0.10, s * 0.33), (0.50, s * 0.30), (0.84, s * 0.10), (0.88, -s * 0.01, "c"), (0.46, s * 0.012), (0.10, s * 0.0)])
            a.lin(j, (0, -0.30), (0, 0.32), ["#f3f7fc", "#b9c6d6", "#75849a"], [0, 0.45, 1])
            a.inner(j, "#4c5a70", 0.5, 0.05, 0.05, 0.05)
            a.line([(0.14, s * 0.055), (0.46, s * 0.060), (0.80, s * 0.040)], 0.026, "#ffffff", 0.95, taper=(0.2, 0.2))
            a.ink(j, 0.052)
            button(a, -0.12, s * 0.17, 0.062, "#8b98ab")
    a.shape(rrect(-0.34, -0.12, 0.42, 0.24, 0.10), "#5d6a7e", 0.050, shade="#262f3e", sa=0.6, sdx=0.04, sdy=0.04, sblur=0.04, lite="#c6d2e2", la=0.7)
    button(a, -0.02, 0.0, 0.080, "#d7dfe9"); button(a, -0.24, 0.0, 0.055, "#d7dfe9")


def hero_cut(p, open_=1.0, piv=(2.05, 1.62), rot=-6.0, s=0.86, nightcap=False):
    """The engineer with both hands on the cutters."""
    ang = math.radians(5 + 17 * open_)
    def grip(sg):
        x, y = -2.62, sg * 0.175
        c, k = math.cos(sg * ang), math.sin(sg * ang)
        x, y = x * c - y * k, x * k + y * c
        R = math.radians(rot)
        return piv[0] + s * (x * math.cos(R) - y * math.sin(R)), piv[1] + s * (x * math.sin(R) + y * math.cos(R))
    lo, hi = grip(-1), grip(1)          # handle rotated the other way ends up on the other side
    if lo[1] < hi[1]:
        lo, hi = hi, lo
    q = dict(p)
    q.update(hl=lo, hr=hi, sl="none", sr="none", front="")
    def f(a):
        rig.hero(a, q)
        with body_xf(a, q, 4.74, 2.6):
            with a.at(piv[0], piv[1], rot, s, s):
                cutters(a, open_)
            for side, H, r in ((-1, lo, rot - 78), (1, hi, rot + 96)):
                fist(a, H[0], H[1] + 0.02, r if side > 0 else r, 1 if side > 0 else -1, 1.02)
    return f, rig.FOOT["hero"], (lo, hi)


# ------------------------------------------------------------------ party wear
def party_hat(a):
    with a.at(-0.06, -0.93, -9):
        c = smooth([(-0.62, 0.10, "c"), (-0.05, -1.42, "c"), (0.05, -1.42, "c"), (0.62, 0.10, "c"), (0.30, 0.20), (0, 0.23), (-0.30, 0.20)])
        a.lin(c, (-0.6, 0), (0.6, 0), ["#ffd34d", "#ffc02a", "#d98a12"], [0, 0.45, 1])
        with a.clip(c):
            for k in range(4):
                y = 0.10 - 0.42 * k
                a.line([(-0.9, y + 0.10), (0.9, y - 0.22)], 0.150, ("#e2324e", "#15808c")[k % 2], taper=None)
        a.inner(c, "#7a3a08", 0.45, 0.12, 0.02, 0.10)
        a.ink(c, 0.056)
        for k in range(9):
            t = 2 * math.pi * k / 9
            a.line([(0, -1.46), (0.24 * math.cos(t), -1.46 + 0.24 * math.sin(t))], 0.075, INK, taper=(0, 0.2))
        for k in range(9):
            t = 2 * math.pi * k / 9
            a.line([(0, -1.46), (0.21 * math.cos(t), -1.46 + 0.21 * math.sin(t))], 0.040, "#ff6f91", taper=(0, 0.2))
        a.shape(oval(0, -1.46, 0.10), "#ffd0dc", 0.030)


def bow_tie(a, x=0.0, y=1.13, s=1.0):
    with a.at(x, y, 0, s, s):
        for d in (-1, 1):
            w = smooth([(d * 0.05, -0.05), (d * 0.34, -0.19), (d * 0.42, -0.10), (d * 0.42, 0.12), (d * 0.34, 0.20), (d * 0.05, 0.06)])
            a.shape(w, "#e2324e", 0.044, shade="#6d0b20", sa=0.6, sdx=0.05, sdy=0.05, sblur=0.04, lite="#ff9fb0", la=0.6)
            a.line([(d * 0.10, 0.0), (d * 0.25, -0.03)], 0.026, "#6d0b20")
        a.shape(rrect(-0.085, -0.095, 0.17, 0.19, 0.05), "#c71f3c", 0.040)


_hat0 = rig.B_hat


def party_boss(on=True):
    """Swap the hard hat for a cone hat over the comb-over."""
    def h(a):
        rig.boss_hair(a, 0.0, 0.0)
        party_hat(a)
    rig.B_hat = h if on else _hat0
    for k in list(rig._pics):
        if (k[0] if isinstance(k, tuple) else k) == "b_hat":
            rig._pics.pop(k)


if __name__ == "__main__":
    import cv2, numpy as np
    party_boss()
    A = Art(14.0, 7.8, 3.2, 2.7, 100, bg="#5a6a86")
    f, foot, h = hero_cut(rig.pose("hero", mouth="grit", eyes="drop", browA=0.8, look=0.8, lean=3), 1.0)
    f(A)
    with A.at(8.0, 0):
        p = rig.pose("boss", mouth="yell", open=1.0, eyes="wide", browA=1.0, look=-1, flush=0.85, steam=1.0, vein=1.0, t=0.3, hl=(-2.05, 0.95), sl="open", rl=-150, hr=(1.95, 0.2), sr="open", rr=-70)
        rig.boss(A, p); 
    im = A.rgba(); cv2.imwrite("/tmp/cast2.png", im[..., [2, 1, 0]])
