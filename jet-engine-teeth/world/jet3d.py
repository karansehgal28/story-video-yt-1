"""A widebody twinjet built around our engine. Nose toward +y, ground at z = 0, engines at x = +-9.9."""
import math

import bpy
import numpy as np
import engine3d as E
from kit3d import *

R0, ZC = 2.92, 5.35          # hull radius and centreline height
YN, YT = 25.0, -33.0         # nose tip, tail tip
ENG = (9.9, 4.2, 2.55)       # engine centre (right side)


def hull_profile():
    """rows of (y, radius x, radius z, centre z)"""
    out = []
    for q in np.linspace(0, 1, 16) ** 1.7:           # nose: blunt, drooping a little
        d = q * 7.0
        r = R0 * math.sqrt(max(0.0, 1 - (1 - d / 7.0) ** 2.25))
        out.append((YN - d, r, r, ZC - 0.62 * (1 - d / 7.0) ** 1.8))
    for y in np.linspace(YN - 8.5, -13.0, 18):
        out.append((y, R0, R0, ZC))
    for q in np.linspace(0, 1, 16)[1:]:              # tail: tapers and sweeps up
        r = R0 * (1 - q ** 1.75) * 0.97 + 0.10
        out.append((-13.0 - 20.0 * q, r * (1 - 0.12 * q), r, ZC + 1.75 * q ** 1.6))
    return out


def fuselage(mat, n=72):
    P = hull_profile()
    V, F, U = [], [], []
    m = len(P)
    ys = np.array([p[0] for p in P])
    for i, (y, rx, rz, zc) in enumerate(P):
        for j in range(n + 1):
            a = -math.pi / 2 + 2 * math.pi * j / n      # v = 0 belly, 0.25 right side, 0.5 crown, 0.75 left
            V.append((rx * math.cos(a), y, zc + rz * math.sin(a)))
    uu = (YN - ys) / (YN - YT)
    for i in range(m - 1):
        for j in range(n):
            a = i * (n + 1) + j
            F.append((a, a + 1, a + n + 2, a + n + 1))
            U += [(uu[i], 1 - j / n), (uu[i], 1 - (j + 1) / n), (uu[i + 1], 1 - (j + 1) / n), (uu[i + 1], 1 - j / n)]
    return mesh("hull", V, F, mat, smooth=60, uv=U)


def foil(n=14, t=0.12):
    """Closed airfoil loop, unit chord, from the trailing edge over the top to the nose and back under."""
    x = 0.5 * (1 + np.cos(np.linspace(0, math.pi, n)))
    yt = 5 * t * (0.2969 * np.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    cam = 0.10 * t * np.sin(math.pi * x)
    top = np.stack([x, cam + yt], 1)
    bot = np.stack([x[::-1], (cam - yt * 0.85)[::-1]], 1)[1:]
    return np.concatenate([top, bot])


def wing(stations, mat, name="wing", side=1):
    """stations: (span x, leading-edge y, z, chord, thickness, twist deg)"""
    R, V, F, U = [], [], [], []
    for (x, y, z, c, t, tw) in stations:
        f = foil(14, t)
        a = math.radians(tw)
        px, pz = f[:, 0] * c, f[:, 1] * c
        yy = y - (px * math.cos(a) + pz * math.sin(a))
        zz = z + (pz * math.cos(a) - px * math.sin(a))
        R.append(np.stack([np.full(len(f), side * x), yy, zz], 1))
    n = len(R[0])
    fx = foil(14, 0.1)[:, 0]
    s0, s1 = stations[0][0], stations[-1][0]
    for r in R:
        V += list(map(tuple, r))
    for i in range(len(R) - 1):
        u0, u1 = (stations[i][0] - s0) / (s1 - s0), (stations[i + 1][0] - s0) / (s1 - s0)
        for j in range(n - 1):
            a = i * n + j
            q = (a, a + 1, a + n + 1, a + n)
            uv = [(u0, 1 - fx[j]), (u0, 1 - fx[j + 1]), (u1, 1 - fx[j + 1]), (u1, 1 - fx[j])]
            if side > 0:
                F.append(q); U += uv
            else:
                F.append(q[::-1]); U += uv[::-1]
    tip = [(len(R) - 1) * n + j for j in range(n - 1)]
    F.append(tuple(tip if side > 0 else tip[::-1])); U += [(1, 0.5)] * len(tip)
    return mesh(name, V, F, mat, smooth=45, uv=U)


WS = [(1.5, 9.2, 4.05, 12.2, 0.135, 2.5), (4.0, 7.4, 4.25, 10.4, 0.125, 2.0), (9.9, 3.1, 4.80, 7.6, 0.11, 1.0), (18.0, -2.6, 5.55, 5.0, 0.10, 0.0),
      (25.5, -7.8, 6.35, 3.0, 0.095, -1.0), (28.6, -10.6, 6.80, 1.6, 0.09, -1.5), (30.0, -12.6, 7.05, 0.5, 0.09, -1.5)]


def wing_z(x):
    return float(np.interp(x, [s[0] for s in WS], [s[2] for s in WS]))


def gear(M, x, y, h, wheels=2, r=0.62, name="gear", gap=0.62):
    st, ru = M["steel"], M["rubber"]
    cyl(0.17, h - r, (x, y, r + (h - r) / 2), mat=st, n=24)
    cyl(0.24, (h - r) * 0.5, (x, y, h - (h - r) * 0.25), mat=st, n=24)
    beam((x, y + 0.9, h - 0.2), (x, y + 0.1, r + 0.7), 0.10, 0.10, st, 0.01)
    ys = [y] if wheels == 1 else [y - 0.78, y + 0.78]
    if wheels > 1:
        beam((x, y - 0.95, r), (x, y + 0.95, r), 0.20, 0.22, st, 0.02)
    for yy in ys:
        cyl(0.07, 2 * gap + 0.2, (x, yy, r), (0, 90, 0), st, 16)
        for s in (-1, 1):
            cyl(r, 0.42, (x + s * gap, yy, r), (0, 90, 0), ru, 44, bevel=0.10, seg=3)
            cyl(r * 0.52, 0.44, (x + s * gap, yy, r), (0, 90, 0), M["cowl"], 32, bevel=0.03)
            for k in range(8):
                a = k * math.pi / 4
                cyl(0.035, 0.46, (x + s * gap, yy + r * 0.34 * math.cos(a), r + r * 0.34 * math.sin(a)), (0, 90, 0), M["dark"], 8)


def pylon(M, side, x=ENG[0], y=ENG[1], z=ENG[2]):
    """Strut between the cowl and the wing."""
    white = M["cowl"]
    R = []
    for t in np.linspace(0, 1, 7):
        zz = z + 1.45 + (wing_z(x) + 0.05 - z - 1.45) * t
        y0 = y + 1.0 - 0.2 * t
        y1 = y - 4.4 - 0.4 * t
        row = []
        for q in range(16):
            a = 2 * math.pi * q / 16
            c, s = math.cos(a), math.sin(a)
            yy = (y0 + y1) / 2 + (y0 - y1) / 2 * (abs(c) ** 0.8) * (1 if c > 0 else -1)
            xx = 0.24 * s * (1 - 0.25 * abs(c) ** 3)
            row.append((side * x + xx, yy, zz))
        R.append(row)
    rows_mesh(R, "pylon", [white], smooth=50)


def jetliner(livery="livery_red.png", teeth=False, band="band", logo=None, engines=(True, True), primer=False, gear_down=True, fin=True, detail=True, name="jet", eng_bag=None, glowc=None, fan_rot=0.0):
    M = E.mats()
    hull = picture("hull_" + livery, livery, 0.28 if not primer else 0.55, coat=0.6 if not primer else 0.0, wear=0.05 if not primer else 0.12)
    ws = "wingskin_primer.png" if primer else "wingskin.png"
    wm = picture("wing_" + ws, ws, 0.30 if not primer else 0.55, coat=0.35 if not primer else 0.0, wear=0.08)
    fincol = M[band] if not primer else hull
    bag = Bag(name, link=False)
    if eng_bag is None and any(engines):
        kw = {} if glowc is None else dict(glowc=glowc[0], glows=glowc[1])
        eng_bag = E.engine(teeth, band, detail, name + "_eng", fan_rot, logo, **kw)
    with bag:
        fuselage(hull)
        for s in (-1, 1):
            wing(WS, wm, "wing", s)
            # wing-to-body fairing
            for k in range(3):
                pass
            # flap track fairings
            for x, L in ((6.4, 4.6), (13.8, 3.6), (19.6, 2.9)):
                yc = float(np.interp(x, [q[0] for q in WS], [q[1] - q[3] for q in WS]))
                pr = [(yc + L * 0.62, 0.02), (yc + L * 0.45, 0.20), (yc + L * 0.15, 0.27), (yc - L * 0.12, 0.20), (yc - L * 0.38, 0.03)]
                n = 20
                th = np.linspace(0, 2 * math.pi, n, endpoint=False)
                Q = curve_pts(pr, 4)
                rows_mesh([np.stack([s * x + 0.8 * r * np.cos(th), np.full(n, y), wing_z(x) - 0.42 + r * np.sin(th)], -1) for y, r in Q], "canoe", [M["cowl"]], smooth=60)
            if engines[0 if s < 0 else 1]:
                eng_bag.put((s * ENG[0], ENG[1], ENG[2]))
                pylon(M, s)
            # tailplane
            wing([(0.4, -25.2, ZC + 1.15, 5.6, 0.10, 0), (5.0, -28.6, ZC + 1.65, 3.7, 0.09, 0), (9.6, -32.0, ZC + 2.15, 1.9, 0.08, 0), (10.1, -32.7, ZC + 2.2, 0.9, 0.08, 0)], wm, "stab", s)
        # belly fairing
        n = 40
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        Q = curve_pts([(11.5, 0.3), (10.0, 1.6), (6.0, 2.75), (0.0, 2.9), (-5.0, 2.5), (-8.0, 1.2), (-9.2, 0.3)], 5)
        rows_mesh([np.stack([1.08 * r * np.cos(th), np.full(n, y), ZC - 1.45 + 0.70 * r * np.sin(th)], -1) for y, r in Q], "belly", [M["cowl"] if not primer else hull], smooth=60)
        if fin:
            f = foil(14, 0.10)
            R = []
            for (z, y, c) in ((ZC + 1.6, -20.6, 9.4), (ZC + 3.2, -23.0, 7.7), (ZC + 7.2, -27.0, 5.0), (ZC + 10.4, -30.2, 2.9), (ZC + 10.9, -31.2, 1.8)):
                R.append(np.stack([f[:, 1] * c * 0.8, y - f[:, 0] * c, np.full(len(f), z)], 1))
            o = rows_mesh(R, "fin", [fincol], smooth=45)
            nn = len(f)
            mesh("fincap", [tuple(p) for p in R[-1]], [tuple(range(nn))], fincol)
            lg = picture("finlogo", "wallmark_fin.png", 0.35, alpha=True) if os.path.exists(PNG + "wallmark_fin.png") else None
            if lg:
                for s in (-1, 1):
                    quad(5.2, 5.2, (s * 0.44, -27.6, ZC + 6.1), (0, 0, 90 * s), lg)
        if gear_down:
            for s in (-1, 1):
                gear(M, s * 4.6, -2.2, 4.4, 2, 0.66)
            gear(M, 0, 19.0, 3.6, 1, 0.50, gap=0.36)
        # nav lights
        ball(0.12, (30.0, -12.7, 7.1), glow("navg", "#3dff8a", 25)); ball(0.12, (-30.0, -12.7, 7.1), glow("navr", "#ff3a2a", 25))
        ball(0.14, (0, 2, ZC + R0 + 0.05), glow("beacon", "#ff3a2a", 30))
    return bag
