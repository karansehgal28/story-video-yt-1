"""Factory furniture: every function builds one prop into a Bag that can be placed many times."""
import math
import random

import bpy
import numpy as np
from kit3d import *


def P():
    """Shared finishes."""
    return dict(
        redm=surf("redm", "#c42a24", 0.32, coat=0.35, dirt=0.28, var=0.05, scratch=0.5, bump="orange", bstr=0.08),
        teal=surf("tealm", "#14707c", 0.36, coat=0.25, dirt=0.30, var=0.06, scratch=0.4, bump="orange", bstr=0.08),
        dteal=surf("dteal", "#0d4753", 0.45, dirt=0.30, var=0.08, scratch=0.2, bump="orange", bstr=0.08),
        yel=surf("yelm", "#f2b21c", 0.40, coat=0.2, dirt=0.35, var=0.06, scratch=0.5, bump="orange", bstr=0.08),
        org=surf("orgm", "#e2571c", 0.38, coat=0.25, dirt=0.30, var=0.06, scratch=0.4, bump="orange", bstr=0.08),
        blue=surf("bluem", "#2a62b8", 0.40, coat=0.2, dirt=0.35, var=0.06, scratch=0.5, bump="orange", bstr=0.08),
        green=surf("greenm", "#3f8f58", 0.40, coat=0.2, dirt=0.35, var=0.06, scratch=0.5, bump="orange", bstr=0.08),
        steel=surf("psteel", "#c9ced4", 0.28, metal=1.0, dirt=0.25, var=0.06, scratch=0.3),
        chrome=surf("chrome", "#eef1f4", 0.08, metal=1.0, dirt=0.03, var=0.0),
        iron=surf("iron", "#4b4f57", 0.45, metal=0.9, dirt=0.30, var=0.10, scratch=0.3),
        black=surf("blackm", "#1c1e23", 0.50, dirt=0.25, dirt_col="#5c5048", var=0.05),
        rub=surf("rub", "#1a1b1f", 0.80, dirt=0.35, dirt_col="#6a5c50", var=0.05),
        wood=surf("woodm", "#b97f46", 0.55, dirt=0.35, var=0.10, streak=0.0, color2="#8f5c30", bump="wood", bstr=0.0),
        wood2=surf("wood2", "#d3a064", 0.60, dirt=0.35, var=0.14, color2="#a87542"),
        paper=surf("paperm", "#f5efe0", 0.8, dirt=0.08, var=0.03),
        brass=surf("brass", "#e0ac4b", 0.20, metal=1.0, dirt=0.18, var=0.05),
        white=surf("whitem", "#efeee8", 0.42, coat=0.2, dirt=0.20, var=0.04),
        grey=surf("greym", "#8b949b", 0.45, dirt=0.30, var=0.06, scratch=0.3, bump="orange", bstr=0.08),
        cloth=surf("clothm", "#d8443a", 0.95, dirt=0.2, var=0.08, sheen=0.4),
    )


def tool_chest(color="redm"):
    p = P()
    bag = Bag("chest", link=False)
    with bag:
        C = p[color]
        box((1.05, 0.52, 0.80), (0, 0, 0.56), mat=C, bevel=0.018)
        box((0.98, 0.46, 0.30), (0, 0.01, 1.12), mat=C, bevel=0.016)
        for i, (h, z) in enumerate(((0.20, 0.28), (0.16, 0.47), (0.13, 0.63), (0.11, 0.77), (0.10, 0.89))):
            box((0.97, 0.03, h - 0.018), (0, -0.262, z), mat=C, bevel=0.008)
            box((0.80, 0.022, 0.022), (0, -0.292, z + h * 0.26), mat=p["chrome"], bevel=0.006)
        for i, z in enumerate((1.045, 1.125, 1.205)):
            box((0.90, 0.03, 0.066), (0, -0.222, z), mat=C, bevel=0.006)
            box((0.70, 0.018, 0.016), (0, -0.244, z + 0.014), mat=p["chrome"], bevel=0.004)
        for sx in (-0.42, 0.42):
            for sy in (-0.18, 0.18):
                cyl(0.075, 0.05, (sx, sy, 0.075), (0, 90, 0), p["rub"], 24, bevel=0.012)
                box((0.07, 0.09, 0.05), (sx, sy, 0.145), mat=p["steel"], bevel=0.006)
        tube([(0.53, -0.18, 0.80), (0.62, -0.18, 0.86), (0.62, 0.18, 0.86), (0.53, 0.18, 0.80)], 0.014, p["chrome"], smooth=False)
        # tools lying on top
        cyl(0.018, 0.34, (-0.2, -0.05, 1.29), (90, 0, 62), p["chrome"], 12)
        box((0.08, 0.05, 0.03), (-0.05, 0.03, 1.29), (0, 0, 28), p["chrome"], 0.01)
        cyl(0.05, 0.13, (0.26, 0.05, 1.335), mat=p["blue"], n=24, bevel=0.006)
        cyl(0.016, 0.22, (0.13, -0.09, 1.285), (90, 0, -40), p["org"], 12, bevel=0.004)
        box((0.20, 0.15, 0.01), (0.33, -0.12, 1.277), (0, 0, 14), p["cloth"], 0.004)
    return bag


def bench(w=2.4, back=True, seed=1):
    p = P()
    r = random.Random(seed)
    bag = Bag("bench", link=False)
    with bag:
        for k in range(4):
            box((w, 0.182, 0.055), (0, -0.285 + 0.19 * k, 0.905), mat=p["wood"], bevel=0.006)
        for sx in (-w / 2 + 0.08, w / 2 - 0.08):
            for sy in (-0.30, 0.30):
                box((0.07, 0.07, 0.87), (sx, sy, 0.44), mat=p["dteal"], bevel=0.006)
            box((0.05, 0.60, 0.06), (sx, 0, 0.20), mat=p["dteal"], bevel=0.005)
        box((w - 0.16, 0.05, 0.09), (0, 0.30, 0.80), mat=p["dteal"], bevel=0.006)
        box((w - 0.16, 0.05, 0.09), (0, -0.30, 0.80), mat=p["dteal"], bevel=0.006)
        box((w - 0.14, 0.62, 0.03), (0, 0, 0.22), mat=p["wood2"], bevel=0.004)
        # things under the bench
        for k in range(3):
            c = r.choice(["redm", "blue", "grey", "yel"])
            box((0.42, 0.40, 0.26), (-w / 2 + 0.45 + k * 0.62, 0.02, 0.365), (0, 0, r.uniform(-5, 5)), p[c], 0.014)
            box((0.12, 0.012, 0.03), (-w / 2 + 0.45 + k * 0.62, -0.19, 0.41), mat=p["chrome"], bevel=0.004)
        # vise
        vx = w / 2 - 0.42
        box((0.17, 0.20, 0.09), (vx, -0.20, 0.975), mat=p["blue"], bevel=0.016)
        box((0.19, 0.06, 0.13), (vx, -0.14, 1.07), mat=p["blue"], bevel=0.014)
        box((0.19, 0.06, 0.13), (vx, -0.27, 1.07), mat=p["blue"], bevel=0.014)
        box((0.19, 0.012, 0.05), (vx, -0.175, 1.115), mat=p["steel"], bevel=0.002)
        box((0.19, 0.012, 0.05), (vx, -0.235, 1.115), mat=p["steel"], bevel=0.002)
        cyl(0.018, 0.26, (vx, -0.40, 1.04), (90, 0, 0), p["steel"], 16)
        cyl(0.009, 0.24, (vx, -0.50, 1.04), (0, 78, 0), p["steel"], 12)
        # clutter
        cyl(0.055, 0.14, (-w / 2 + 0.30, 0.10, 1.005), mat=p["redm"], n=24, bevel=0.005)
        for k in range(7):
            a = r.uniform(0, 6.28)
            rod((-w / 2 + 0.30, 0.10, 1.0), (-w / 2 + 0.30 + 0.05 * math.cos(a), 0.10 + 0.05 * math.sin(a), 1.20 + r.uniform(0, 0.06)), 0.007, p[r.choice(["yel", "steel", "org", "teal"])], 8)
        box((0.34, 0.24, 0.008), (-0.15, -0.10, 0.938), (0, 0, 12), p["paper"], 0)
        box((0.34, 0.24, 0.008), (-0.10, -0.05, 0.945), (0, 0, -8), p["paper"], 0)
        cyl(0.035, 0.09, (0.22, 0.12, 0.98), mat=p["white"], n=24, bevel=0.004)
        box((0.36, 0.17, 0.15), (-w / 2 + 0.78, 0.13, 1.01), (0, 0, -6), p["yel"], 0.014)
        tube([(-w / 2 + 0.68, 0.13, 1.085), (-w / 2 + 0.72, 0.13, 1.14), (-w / 2 + 0.86, 0.125, 1.14), (-w / 2 + 0.90, 0.12, 1.085)], 0.010, p["black"], smooth=False)
        if back:
            peg = surf("peg", "#d8c39a", 0.8, dirt=0.25, var=0.06)
            box((w, 0.03, 1.0), (0, 0.36, 1.50), mat=peg, bevel=0.004)
            box((w + 0.06, 0.05, 0.05), (0, 0.36, 2.0), mat=p["dteal"], bevel=0.005)
            x = -w / 2 + 0.18
            while x < w / 2 - 0.15:
                k = r.randrange(5)
                z = 1.62 + r.uniform(-0.03, 0.05)
                if k == 0:
                    cyl(0.013, 0.36, (x, 0.325, z), mat=p["steel"], n=10)
                    cyl(0.032, 0.02, (x, 0.325, z + 0.18), (90, 0, 0), p["steel"], 6)
                    cyl(0.028, 0.02, (x, 0.325, z - 0.18), (90, 0, 0), p["steel"], 6)
                elif k == 1:
                    cyl(0.016, 0.30, (x, 0.325, z - 0.05), mat=p["wood2"], n=10)
                    box((0.13, 0.035, 0.045), (x, 0.325, z + 0.11), mat=p["iron"], bevel=0.006)
                elif k == 2:
                    cyl(0.020, 0.12, (x, 0.325, z + 0.08), mat=p["org"], n=12, bevel=0.004)
                    cyl(0.006, 0.18, (x, 0.325, z - 0.07), mat=p["steel"], n=8)
                elif k == 3:
                    beam((x - 0.03, 0.325, z - 0.14), (x + 0.012, 0.325, z + 0.02), 0.02, 0.018, p["redm"], 0.004)
                    beam((x + 0.03, 0.325, z - 0.14), (x - 0.012, 0.325, z + 0.02), 0.02, 0.018, p["redm"], 0.004)
                    cyl(0.02, 0.06, (x, 0.325, z + 0.05), mat=p["steel"], n=10, r2=0.006)
                else:
                    box((0.05, 0.02, 0.30), (x, 0.325, z - 0.02), mat=p["steel"], bevel=0.003)
                    box((0.045, 0.03, 0.11), (x, 0.325, z + 0.16), mat=p["wood"], bevel=0.008)
                x += r.uniform(0.13, 0.19)
            for k in range(4):
                box((0.16, 0.12, 0.09), (-w / 2 + 0.2 + k * 0.19, 0.29, 1.18), mat=p[["redm", "yel", "teal", "blue"][k]], bevel=0.010)
    return bag


def drum(color="blue"):
    p = P()
    bag = Bag("drum", link=False)
    with bag:
        prof = [(0, 0.0), (0, 0.285), (0.012, 0.298), (0.03, 0.292), (0.28, 0.29), (0.295, 0.302), (0.31, 0.29), (0.57, 0.29), (0.585, 0.302), (0.60, 0.29), (0.85, 0.29), (0.868, 0.298), (0.88, 0.288), (0.872, 0.275), (0.862, 0.27), (0.862, 0.0)]
        n = 40
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        R = [np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z)], -1) for z, r in prof]
        rows_mesh(R, "drum", [p[color]], smooth=40)
        cyl(0.035, 0.03, (0.16, 0.05, 0.872), mat=p["steel"], n=16, bevel=0.004)
        cyl(0.02, 0.03, (-0.17, -0.04, 0.872), mat=p["steel"], n=16, bevel=0.004)
    return bag


def crate(w=0.9, d=0.7, h=0.6):
    p = P()
    bag = Bag("crate", link=False)
    with bag:
        n = 4
        for sy in (-1, 1):
            for k in range(n):
                box((w, 0.022, h / n - 0.012), (0, sy * d / 2, h / n * (k + 0.5)), mat=p["wood2"], bevel=0.004)
            for sx in (-1, 1):
                box((0.08, 0.022, h), (sx * (w / 2 - 0.05), sy * (d / 2 + 0.020), h / 2), mat=p["wood"], bevel=0.004)
        for sx in (-1, 1):
            for k in range(n):
                box((0.022, d, h / n - 0.012), (sx * w / 2, 0, h / n * (k + 0.5)), mat=p["wood2"], bevel=0.004)
        for k in range(5):
            box((w + 0.05, d / 5 - 0.012, 0.022), (0, -d / 2 + d / 5 * (k + 0.5), h + 0.010), mat=p["wood2"], bevel=0.004)
    return bag


def step_ladder(h=1.25, w=0.72):
    """Rolling platform steps, climbs toward +y; platform top at height h."""
    p = P()
    bag = Bag("steps", link=False)
    with bag:
        Y = p["yel"]
        n = max(3, int(round(h / 0.25)))
        run = 0.23 * n
        for sx in (-w / 2, w / 2):
            beam((sx, -run, 0.10), (sx, 0, h), 0.05, 0.09, Y, 0.006)
            beam((sx, 0.62, 0.10), (sx, 0.62, h), 0.05, 0.05, Y, 0.006)
            beam((sx, 0, 0.10), (sx, 0, h), 0.05, 0.05, Y, 0.006)
            beam((sx, -run, 0.12), (sx, 0.62, 0.12), 0.05, 0.05, Y, 0.006)
            beam((sx, 0, 0.25), (sx, 0.62, h - 0.15), 0.035, 0.035, Y, 0.005)
            tube([(sx, -run + 0.10, 0.35), (sx, -run + 0.02, 0.95), (sx, -0.02, h + 0.90), (sx, 0.62, h + 0.95), (sx, 0.62, h)], 0.020, Y, smooth=False)
            tube([(sx, 0.0, h + 0.45), (sx, 0.62, h + 0.48)], 0.014, Y, smooth=False)
            for y in (-run + 0.05, 0.60):
                cyl(0.06, 0.045, (sx, y, 0.06), (0, 90, 0), p["rub"], 24, bevel=0.01)
        for k in range(1, n):
            z = h * k / n
            box((w - 0.03, 0.22, 0.035), (0, -run + 0.23 * k + 0.02, z), mat=p["steel"], bevel=0.005)
        box((w - 0.02, 0.66, 0.045), (0, 0.31, h - 0.02), mat=p["steel"], bevel=0.006)
        box((w + 0.02, 0.03, 0.10), (0, 0.63, h + 0.03), mat=Y, bevel=0.004)
    return bag


def bin_(r=0.26, h=0.62, color="grey"):
    p = P()
    bag = Bag("bin", link=False)
    with bag:
        n = 96
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        rib = 0.006 * np.cos(th * 24)
        R = []
        for z, k in ((0, 0.86), (0.02, 0.87), (h - 0.05, 0.99), (h - 0.045, 1.0)):
            rr = r * k + rib
            R.append(np.stack([rr * np.cos(th), rr * np.sin(th), np.full(n, z)], -1))
        for z, k in ((h, 1.03), (h + 0.012, 1.02), (h + 0.005, 0.97), (0.03, 0.83), (0.03, 0.0)):
            R.append(np.stack([r * k * np.cos(th), r * k * np.sin(th), np.full(n, z)], -1))
        rows_mesh(R, "bin", [p["steel"]], smooth=50)
        tube([(r * 1.03 * math.cos(t), r * 1.03 * math.sin(t), h) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 0.011, p["steel"], cyclic=True)
    return bag


def cone():
    p = P()
    bag = Bag("cone", link=False)
    with bag:
        box((0.36, 0.36, 0.03), (0, 0, 0.015), mat=p["rub"], bevel=0.010)
        n = 40
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        pr = [(0.03, 0.135), (0.18, 0.103), (0.30, 0.077), (0.42, 0.052), (0.54, 0.027), (0.555, 0.022), (0.555, 0.0)]
        R = [np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z)], -1) for z, r in pr]
        rows_mesh(R, "cone", [p["org"], p["white"]], lambda i, j: 1 if i in (1, 3) else 0, smooth=40)
    return bag


def gas_bottles():
    p = P()
    bag = Bag("gas", link=False)
    with bag:
        n = 32
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        pr = [(0.0, 0.0), (0.0, 0.105), (0.02, 0.115), (1.15, 0.115), (1.26, 0.095), (1.33, 0.05), (1.36, 0.03), (1.42, 0.03), (1.42, 0)]
        for x, c in ((-0.15, "green"), (0.15, "redm")):
            R = [np.stack([x + r * np.cos(th), r * np.sin(th), np.full(n, z + 0.09)], -1) for z, r in pr]
            rows_mesh(R, "bottle", [p[c]], smooth=40)
            box((0.05, 0.05, 0.07), (x, 0, 1.54), mat=p["brass"], bevel=0.008)
            cyl(0.045, 0.012, (x, 0, 1.60), mat=p["steel"], n=16)
            cyl(0.04, 0.03, (x, -0.06, 1.545), (90, 0, 0), p["white"], 20, bevel=0.004)
        box((0.62, 0.34, 0.04), (0, 0, 0.07), mat=p["black"], bevel=0.006)
        for sx in (-0.33, 0.33):
            cyl(0.09, 0.05, (sx, 0.14, 0.09), (0, 90, 0), p["rub"], 24, bevel=0.012)
            tube([(sx * 0.9, 0.16, 0.08), (sx * 0.9, 0.17, 1.35), (sx * 0.7, 0.25, 1.45)], 0.014, p["black"], smooth=False)
        box((0.58, 0.02, 0.05), (0, 0.13, 0.9), mat=p["black"], bevel=0.004)
        tube([(-0.15, -0.10, 1.54), (-0.05, -0.28, 1.2), (0.12, -0.26, 0.75), (0.30, -0.22, 1.0), (0.33, 0.0, 1.2)], 0.010, p["redm"])
    return bag


def extinguisher():
    p = P()
    bag = Bag("ext", link=False)
    with bag:
        n = 32
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        pr = [(0, 0), (0, 0.075), (0.02, 0.085), (0.42, 0.085), (0.48, 0.06), (0.50, 0.025), (0.54, 0.025), (0.54, 0)]
        rows_mesh([np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z)], -1) for z, r in pr], "ex", [p["redm"]], smooth=40)
        box((0.03, 0.14, 0.02), (0, -0.03, 0.57), (12, 0, 0), p["black"], 0.004)
        tube([(0.02, 0, 0.55), (0.10, 0, 0.45), (0.10, 0, 0.15)], 0.012, p["black"])
        box((0.10, 0.004, 0.14), (0, -0.087, 0.25), mat=p["white"], bevel=0.0)
    return bag


def pendant(lamp=True):
    """Hanging factory lamp, origin at the rim."""
    p = P()
    bag = Bag("pendant", link=False)
    with bag:
        n = 40
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        shell = surf("shade", "#0f5561", 0.35, coat=0.3, dirt=0.2, var=0.05)
        ins = surf("shadein", "#fff6e6", 0.6, dirt=0.05, var=0.0)
        pr = [(0.0, 0.36), (0.05, 0.345), (0.16, 0.27), (0.26, 0.15), (0.30, 0.09), (0.42, 0.075), (0.45, 0.03), (0.45, 0)]
        rows_mesh([np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z)], -1) for z, r in pr], "sh", [shell], smooth=50)
        pr = [(0.0, 0.352), (0.05, 0.337), (0.16, 0.262), (0.25, 0.14), (0.25, 0)]
        rows_mesh([np.stack([r * np.cos(th), r * np.sin(th), np.full(n, z)], -1) for z, r in pr], "in", [ins], smooth=50, flip=True)
        ball(0.095, (0, 0, 0.08), glow("bulb", "#ffd9a0", 28), seg=20)
        rod((0, 0, 0.44), (0, 0, 4.0), 0.008, p["black"], 8)
    return bag


def catwalk(L=6.0, D=1.4, rail=1.05):
    """Grated walkway along x; top surface at z=0, railing on the -y side."""
    p = P()
    bag = Bag("catwalk", link=False)
    with bag:
        n = int(L / 0.10)
        for k in range(n):
            box((0.022, D - 0.06, 0.035), (-L / 2 + (k + 0.5) * L / n, 0, -0.018), mat=p["iron"], bevel=0, name="grate")
        for y in (-D / 2, D / 2):
            box((L, 0.06, 0.20), (0, y, -0.09), mat=p["yel"], bevel=0.006)
        for y in (-D / 4, D / 4):
            box((L, 0.03, 0.05), (0, y, -0.06), mat=p["iron"], bevel=0)
        m = max(2, int(round(L / 1.5)) + 1)
        for k in range(m):
            x = -L / 2 + L * k / (m - 1)
            cyl(0.022, rail, (x, -D / 2, rail / 2), mat=p["yel"], n=14)
        for z in (rail, rail * 0.55):
            rod((-L / 2, -D / 2, z), (L / 2, -D / 2, z), 0.024 if z == rail else 0.018, p["yel"], 14)
        box((L, 0.012, 0.12), (0, -D / 2 + 0.01, 0.06), mat=p["yel"], bevel=0)
    return bag


def truss(L=26.0, H=1.7, mat=None):
    """Roof truss along x, bottom chord at z=0."""
    p = P()
    M = mat or p["dteal"]
    bag = Bag("truss", link=False)
    with bag:
        n = 10
        ibeam((-L / 2, 0, 0), (L / 2, 0, 0), 0.20, 0.22, M, 0.03, roll=90)
        top = lambda x: H * (1.0 - 0.45 * abs(x) / (L / 2))
        ibeam((-L / 2, 0, top(L / 2)), (0, 0, top(0)), 0.18, 0.20, M, 0.03, roll=90)
        ibeam((0, 0, top(0)), (L / 2, 0, top(L / 2)), 0.18, 0.20, M, 0.03, roll=90)
        for k in range(n + 1):
            x = -L / 2 + L * k / n
            beam((x, 0, 0), (x, 0, top(x)), 0.08, 0.08, M, 0)
            if k < n:
                x2 = -L / 2 + L * (k + 1) / n
                a, b = ((x, 0, 0), (x2, 0, top(x2))) if k < n / 2 else ((x, 0, top(x)), (x2, 0, 0))
                beam(a, b, 0.07, 0.07, M, 0)
            box((0.34, 0.02, 0.30), (x, -0.06, 0.05), mat=M, bevel=0)
    return bag


def crane(L=26.0, trolley=0.0, drop=4.0):
    """Bridge crane along x with hook; rail height is z=0."""
    p = P()
    bag = Bag("crane", link=False)
    with bag:
        Y = p["yel"]
        for y in (-0.55, 0.55):
            box((L, 0.32, 0.72), (0, y, 0.45), mat=Y, bevel=0.012)
            box((L, 0.42, 0.04), (0, y, 0.82), mat=Y, bevel=0.004)
            box((L, 0.42, 0.04), (0, y, 0.10), mat=Y, bevel=0.004)
        for sx in (-1, 1):
            box((0.5, 2.6, 0.40), (sx * (L / 2 - 0.3), 0, 0.24), mat=Y, bevel=0.012)
            for y in (-1.0, 1.0):
                cyl(0.20, 0.12, (sx * (L / 2 - 0.3), y, 0.10), (0, 90, 0), p["iron"], 28, bevel=0.012)
        hz = picture("hazard2", "hazard.png", 0.5, wear=0.35)
        quad(5.0, 0.60, (trolley, -0.715, 0.46), (0, 0, 0), picture("wallmk", "wallmark.png", 0.5, alpha=True))
        box((1.5, 1.7, 0.42), (trolley, 0, 1.06), mat=p["redm"], bevel=0.016)
        cyl(0.24, 1.1, (trolley, 0, 1.0), (90, 0, 0), p["iron"], 28)
        for dx in (-0.12, 0.12):
            rod((trolley + dx, 0, 0.9), (trolley + dx, 0, -drop + 0.35), 0.014, p["iron"], 8)
        box((0.46, 0.26, 0.46), (trolley, 0, -drop + 0.20), mat=Y, bevel=0.03)
        cyl(0.16, 0.30, (trolley, 0, -drop + 0.26), (90, 0, 0), p["iron"], 24, bevel=0.01)
        t = np.linspace(-0.5, 4.2, 16)
        hk = [(trolley, 0, -drop), (trolley, 0, -drop - 0.12)] + [(trolley - 0.0 + 0.16 * math.sin(a), 0, -drop - 0.30 + 0.16 * math.cos(a)) for a in t]
        tube(hk, 0.035, p["iron"])
    return bag


def pipes(L, rs=(0.09, 0.06, 0.06), cols=("grey", "redm", "yel"), gap=0.24):
    """Bundle of wall pipes along y at x=0, running up in z order."""
    p = P()
    bag = Bag("pipes", link=False)
    with bag:
        z = 0.0
        for r, c in zip(rs, cols):
            rod((0, -L / 2, z), (0, L / 2, z), r, p[c], 20)
            k = -L / 2 + 0.8
            while k < L / 2:
                cyl(r * 1.35, 0.07, (0, k, z), (90, 0, 0), p["steel"], 20, bevel=0.006)
                box((0.14, 0.05, 0.05), (0.09, k + 0.3, z), mat=p["iron"], bevel=0)
                k += 3.0
            z += gap
    return bag


def valve():
    p = P()
    bag = Bag("valve", link=False)
    with bag:
        tube([(0.16 * math.cos(a), 0, 0.16 * math.sin(a)) for a in np.linspace(0, 6.283, 24, endpoint=False)], 0.016, p["redm"], cyclic=True)
        for k in range(3):
            a = k * math.pi / 3
            rod((-0.16 * math.cos(a), 0, -0.16 * math.sin(a)), (0.16 * math.cos(a), 0, 0.16 * math.sin(a)), 0.010, p["redm"], 8)
        cyl(0.03, 0.18, (0, 0.08, 0), (90, 0, 0), p["steel"], 14)
        cyl(0.075, 0.12, (0, 0.17, 0), (90, 0, 0), p["brass"], 20, bevel=0.01)
    return bag


def locker(n=3, color="teal"):
    p = P()
    bag = Bag("locker", link=False)
    with bag:
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.46
            box((0.45, 0.50, 1.90), (x, 0, 1.0), mat=p[color], bevel=0.010)
            box((0.41, 0.02, 1.80), (x, -0.255, 1.0), mat=p[color], bevel=0.006)
            for q in range(4):
                box((0.20, 0.012, 0.012), (x, -0.268, 1.62 + q * 0.04), mat=p["black"], bevel=0)
            box((0.03, 0.03, 0.12), (x + 0.15, -0.275, 1.05), mat=p["chrome"], bevel=0.006)
    return bag


def shelf(w=2.4, h=2.6, seed=4):
    p = P()
    r = random.Random(seed)
    bag = Bag("shelf", link=False)
    with bag:
        for sx in (-w / 2, w / 2):
            for sy in (-0.28, 0.28):
                box((0.06, 0.06, h), (sx, sy, h / 2), mat=p["blue"], bevel=0.005)
        for z in (0.25, 1.05, 1.85):
            box((w, 0.60, 0.05), (0, 0, z), mat=p["wood2"], bevel=0.004)
            box((w, 0.04, 0.10), (0, -0.30, z - 0.02), mat=p["org"], bevel=0.004)
            x = -w / 2 + 0.10
            while x < w / 2 - 0.35:
                ww = r.uniform(0.28, 0.50)
                hh = r.uniform(0.22, 0.52)
                k = r.randrange(4)
                if k < 3:
                    box((ww, 0.42, hh), (x + ww / 2, 0, z + 0.025 + hh / 2), (0, 0, r.uniform(-4, 4)), p[["wood2", "grey", "redm", "teal", "yel"][r.randrange(5)]], 0.010)
                else:
                    cyl(ww * 0.40, hh, (x + ww / 2, 0, z + 0.025 + hh / 2), mat=p[["blue", "white", "org"][r.randrange(3)]], n=28, bevel=0.012)
                x += ww + r.uniform(0.03, 0.10)
    return bag


def dial_post(png, name, r=0.55, h=2.2, post=True):
    """Round instrument on a post. Face looks toward -y; needle is added separately."""
    p = P()
    bag = Bag(name, link=False)
    with bag:
        rr = curve_pts([(0.02, r * 1.00), (-0.06, r * 1.04), (-0.11, r * 1.13), (0.0, r * 1.18), (0.16, r * 1.14), (0.20, r * 0.6), (0.20, 0.0)], 5)
        n = 72
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        R = [np.stack([q * np.cos(th), np.full(n, y), h + q * np.sin(th)], -1) for y, q in rr]
        rows_mesh(R, "bezel", [p["yel"]], smooth=60)
        V, F, U = [(0, 0, h)], [], []
        for t in th:
            V.append((r * 1.02 * math.cos(t), 0, h + r * 1.02 * math.sin(t)))
        k = 0.5 * 1.02 * r / (r * 1.02) * 0.94
        for i in range(n):
            F.append((0, 1 + i, 1 + (i + 1) % n))
            for q in (None, th[i], th[(i + 1) % n]):
                U.append((0.5, 0.5) if q is None else (0.5 + k * math.cos(q), 0.5 + k * math.sin(q)))
        mesh("face", V, F, picture(name + "_face", png, 0.45, emit=0.25, coat=0.3), uv=U)
        for j in range(8):
            a = j * math.pi / 4 + 0.4
            cyl(0.022, 0.03, (r * 1.09 * math.cos(a), -0.105, h + r * 1.09 * math.sin(a)), (90, 0, 0), p["steel"], 6)
        if post:
            cyl(0.07, h - r, (0, 0.10, (h - r) / 2), mat=p["dteal"], n=24)
            cyl(0.30, 0.06, (0, 0.10, 0.03), mat=p["dteal"], n=32, bevel=0.012)
            for j in range(6):
                a = j * math.pi / 3
                cyl(0.018, 0.03, (0.23 * math.cos(a), 0.10 + 0.23 * math.sin(a), 0.07), mat=p["steel"], n=6)
    return bag


def needle(r=0.55, mat=None):
    """Pointer along +x from the pivot, thin in y."""
    p = P()
    V = [(-0.16 * r, -0.012, -0.035 * r), (0.74 * r, -0.012, -0.008 * r), (0.78 * r, -0.012, 0), (0.74 * r, -0.012, 0.008 * r), (-0.16 * r, -0.012, 0.035 * r)]
    V += [(x, 0.0, z) for x, y, z in V]
    F = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)]
    o = mesh("needle", V, F, mat or surf("needle", "#cf2f2a", 0.3, dirt=0, var=0, coat=0.5))
    return o
