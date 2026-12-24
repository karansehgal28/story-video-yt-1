"""The co-star: a big turbofan. Axis along Y, intake toward +Y, exhaust toward -Y, centre at the origin."""
import math
import random

import bpy
import numpy as np
from kit3d import *

NT = 16          # teeth around the ring
AMP = 0.52       # how far a tooth sticks out (m)


def mats():
    return dict(
        cowl=surf("cowl", "#f3efe6", 0.26, coat=0.6, dirt=0.10, var=0.03, bump="orange", bstr=0.06, bscale=1.2),
        band=surf("band", "#d23a1e", 0.25, coat=0.7, dirt=0.12, var=0.04, bump="orange", bstr=0.06, bscale=1.2),
        teal=surf("tealp", "#0f7f8c", 0.25, coat=0.7, dirt=0.12, var=0.04, bump="orange", bstr=0.06, bscale=1.2),
        steel=surf("steel", "#dfe3e8", 0.20, metal=1.0, dirt=0.10, var=0.05, streak=0.16, scale=0.5),
        lip=surf("lip", "#eef0f3", 0.09, metal=1.0, dirt=0.03, var=0.02),
        edge=surf("edge", "#ffffff", 0.14, metal=1.0, dirt=0.0, var=0.0),
        titan=surf("titan", "#d2b698", 0.33, metal=0.82, dirt=0.12, var=0.06, streak=0.16, scale=0.5, color2="#a893bd"),
        bronze=surf("bronze", "#d49c5e", 0.26, metal=0.95, dirt=0.15, var=0.08, streak=0.15, scale=0.6, color2="#8f78ad"),
        dark=surf("darkin", "#4a535f", 0.42, metal=0.35, dirt=0.2, var=0.05),
        inner=surf("innerst", "#e2e4e8", 0.27, metal=0.70, dirt=0.12, var=0.05, streak=0.12, scale=0.5),
        seam=surf("seam", "#1b1d22", 0.7, dirt=0.0, var=0.0),
        vane=surf("vane", "#8d96a3", 0.30, metal=0.9, dirt=0.15, var=0.05),
        blade=surf("blade", "#3a4250", 0.24, metal=0.85, dirt=0.05, var=0.04, coat=0.3),
        stand=surf("standp", "#f2b21c", 0.42, coat=0.15, dirt=0.40, var=0.08, scratch=0.5, bump="orange", bstr=0.1),
        rubber=surf("rubber", "#17181b", 0.75, dirt=0.3, dirt_col="#5a5048", var=0.05),
        pipe=surf("pipe", "#c9ced6", 0.22, metal=1.0, dirt=0.15, var=0.05),
        copper=surf("copper", "#d9814a", 0.22, metal=1.0, dirt=0.15, var=0.05),
        red=surf("redp", "#cf2f2a", 0.35, coat=0.3, dirt=0.25, var=0.06, scratch=0.3),
        hose=surf("hose", "#20242c", 0.55, dirt=0.2, var=0.04),
    )


def lathe(ctrl, n, name, mat_list, mi=None, per=6, teeth=None, smooth=38, raw=False, uv=False, flip=False, th0=0.0):
    """Revolve (y, r) control points about the Y axis. teeth(y_index_fraction) -> weight of the zigzag."""
    P = np.asarray(ctrl, float) if raw else curve_pts(ctrl, per)
    th = th0 + np.linspace(0, 2 * math.pi, n, endpoint=False)
    R = np.zeros((len(P), n, 3))
    for i, (y, r) in enumerate(P[:, :2]):
        yy = np.full(n, y)
        rr = np.full(n, r)
        if teeth is not None:
            dy, dr = teeth(i, len(P), th, y, r)
            yy = yy + dy
            rr = rr + dr
        R[i, :, 0] = rr * np.cos(th)
        R[i, :, 1] = yy
        R[i, :, 2] = rr * np.sin(th)
    return rows_mesh(R, name, mat_list, mi, smooth=smooth, uv=uv, flip=flip)


def tooth_wave(th, n=NT, seed=3, jag=0.10):
    """0 in the valley, 1 at the tip; every tooth a little different because he cut them by hand."""
    r = random.Random(seed)
    amp = np.array([1 + r.uniform(-jag, jag) for _ in range(n)])
    t = (th * n / (2 * math.pi)) % n
    k = np.floor(t).astype(int) % n
    f = t - np.floor(t)
    return (1 - np.abs(2 * f - 1)) * amp[k]


def ring_dots(r, y, n, size, mat, name="rivets", skip=None):
    """Rivet heads in one mesh."""
    V, F = [], []
    prof = [(1.0, 0.0), (0.92, 0.35), (0.62, 0.72), (0.0, 0.85)]
    for k in range(n):
        a = 2 * math.pi * k / n
        if skip and skip(a):
            continue
        c, s = math.cos(a), math.sin(a)
        base = len(V)
        for rr, hh in prof[:-1]:
            for j in range(8):
                b = 2 * math.pi * j / 8
                u, v = size * rr * math.cos(b), size * rr * math.sin(b)
                rad = r + size * hh
                V.append((rad * c - u * s, y + v, rad * s + u * c))
        V.append(((r + size * 0.85) * c, y, (r + size * 0.85) * s))
        top = len(V) - 1
        for q in range(2):
            for j in range(8):
                a0, a1 = base + q * 8 + j, base + q * 8 + (j + 1) % 8
                F.append((a0, a0 + 8, a1 + 8, a1))
        for j in range(8):
            F.append((base + 16 + j, top, base + 16 + (j + 1) % 8))
    return mesh(name, V, F, mat, smooth=70)


def seam(r, y, mat, w=0.010):
    n = 96
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    R = []
    for dy, dr in ((-w, 0.0005), (-w * 0.5, 0.004), (w * 0.5, 0.004), (w, 0.0005)):
        R.append(np.stack([(r + dr) * np.cos(th), np.full(n, y + dy), (r + dr) * np.sin(th)], -1))
    return rows_mesh(R, "seam", [mat], smooth=60)


def cowl_r(y):
    P = OUTER
    return float(np.interp(-y, -P[:, 0], P[:, 1]))


OUTER = curve_pts([(2.62, 1.375), (2.60, 1.42), (2.48, 1.50), (2.20, 1.585), (1.70, 1.655), (1.00, 1.690), (0.20, 1.670), (-0.50, 1.605), (-1.05, 1.520), (-1.45, 1.450)], 8)


def decal(th0, th1, y0, y1, mat, off=0.004, n=24, m=10, flipx=False):
    """Curved label that hugs the cowl between two angles (degrees) and two y positions."""
    V, F, U = [], [], []
    for j in range(m + 1):
        for i in range(n + 1):
            u, v = i / n, j / m
            a = math.radians(th0 + (th1 - th0) * v)
            y = y0 + (y1 - y0) * u
            r = cowl_r(y) + off
            V.append((r * math.cos(a), y, r * math.sin(a)))
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i
            F.append((a, a + 1, a + n + 2, a + n + 1))
            for (di, dj) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                uu = (i + di) / n
                U.append((1 - uu if flipx else uu, (j + dj) / m))
    return mesh("decal", V, F, mat, smooth=60, uv=U)


def engine(teeth=True, band="band", detail=True, name="engine", fan_rot=0.0, logo=None, n_teeth=NT, amp=AMP, glowc="#c4e6ff", glows=1.5, cut=None):
    """Builds one engine into its own collection and returns the Bag."""
    M = mats()
    n = n_teeth * 10
    bag = Bag(name, link=False)
    with bag:
        # ---- outer cowl, polished lip, painted band
        P = OUTER
        k_lip = int(np.argmin(np.abs(P[:, 0] - 2.42)))
        k_b0 = int(np.argmin(np.abs(P[:, 0] - 0.35)))
        k_b1 = int(np.argmin(np.abs(P[:, 0] + 0.42)))
        k_noz = int(np.argmin(np.abs(P[:, 0] + 0.80)))

        def mi(i, j):
            if i < k_lip:
                return 1
            if k_b0 <= i < k_b1:
                return 2
            return 0

        lathe(P[:k_noz + 1], n, "cowl", [M["cowl"], M["lip"], M[band]], mi, raw=True, smooth=50)
        # ---- the nozzle ring: outside, cut edge, inside
        y0, r0 = P[k_noz]
        yb = -1.45
        rows = [(y0 - 0.012, r0 - 0.006)]
        for t in np.linspace(0, 1, 9)[1:]:
            y = y0 + (yb - y0) * t
            rows.append((y, float(np.interp(-y, -P[:, 0], P[:, 1])) - 0.006))
        n_out = len(rows)
        rows.append((yb, rows[-1][1] - 0.012))
        rows.append((yb, rows[-1][1] - 0.012))
        n_edge = len(rows)
        for t in np.linspace(0, 1, 7)[1:]:
            rows.append((yb + (y0 - yb) * t, 1.405 + 0.075 * t))
        rows += [(-0.2, 1.50), (0.6, 1.50), (0.9, 1.49)]
        th_ = np.linspace(0, 2 * math.pi, n, endpoint=False)
        wave = tooth_wave(th_, n_teeth)
        if cut is not None:
            # half-finished ring: teeth between the two angles (degrees), untouched metal everywhere else
            d = np.degrees(th_)
            inside = np.zeros(n, bool)
            for k in (-360, 0, 360):
                inside |= (d + k >= cut[0] - 1e-6) & (d + k <= cut[1] + 1e-6)
            wave = np.where(inside, np.minimum(wave, 1.0), 1.0)

        def tw(i, N_, th, y, r):
            if not teeth:
                return 0.0, 0.0
            # zigzag weight grows toward the cut edge on both faces
            if i < n_out:
                w = max(0.0, (i / (n_out - 1) - 0.25) / 0.75)
            elif i < n_edge:
                w = 1.0
            else:
                w = max(0.0, 1 - (i - n_edge + 1) / 5.0)
            return -amp * wave * w, -0.055 * wave * w ** 2

        lathe(rows, n, "nozzle", [M["steel"], M["edge"], M["dark"], M["inner"]],
              lambda i, j: 0 if i < n_out - 1 else (1 if i < n_edge - 1 else (3 if i < n_edge + 5 else 2)), raw=True, teeth=tw, smooth=32)
        seam(r0 - 0.002, y0 - 0.004, M["seam"], 0.014)
        # ---- inlet throat back to the fan
        lathe([(2.62, 1.375), (2.55, 1.325), (2.35, 1.285), (2.00, 1.300), (1.60, 1.345), (1.45, 1.350)], 96, "throat", [M["lip"], M["dark"]],
              lambda i, j: 0 if i < 9 else 1, per=5, flip=False, smooth=60)
        # ---- core cowl, core nozzle and plug
        core = [(1.0, 1.02), (0.2, 1.06), (-0.6, 1.02), (-1.3, 0.90), (-1.9, 0.74), (-2.30, 0.655)]
        cp = curve_pts(core, 6)
        ncore = 12 * 10
        cw = tooth_wave(np.linspace(0, 2 * math.pi, ncore, endpoint=False), 12, 9)

        def ctw(i, N_, th, y, r):
            if not teeth:
                return 0.0, 0.0
            w = max(0.0, (y + 1.75) / (-2.30 + 1.75)) if y < -1.75 else 0.0
            return -0.26 * cw * min(w, 1), -0.03 * cw * min(w, 1)

        rows2 = [tuple(p) for p in cp] + [(-2.30, 0.632), (-1.9, 0.640), (-1.2, 0.66)]
        lathe(rows2, ncore, "core", [M["titan"], M["dark"]], lambda i, j: 0 if i < len(cp) else 1, raw=True, teeth=ctw, smooth=34)
        lathe([(-1.2, 0.46), (-1.9, 0.47), (-2.3, 0.42), (-2.75, 0.27), (-3.12, 0.12), (-3.30, 0.035), (-3.33, 0.0)], 64, "plug", [M["bronze"]], per=5, smooth=60)
        # core turbine: a dim ring of vanes between core nozzle and plug
        for k in range(28):
            a = 2 * math.pi * k / 28
            o = box((0.016, 0.22, 0.20), mat=M["vane"], bevel=0, name="tv")
            o.location = (0.555 * math.cos(a), -1.35, 0.555 * math.sin(a))
            o.rotation_euler = (0, -a + math.pi / 2, 0.5)
        lathe([(-1.15, 0.0), (-1.15, 0.70)], 48, "tdisk", [M["dark"]], raw=True)
        # ---- bypass duct: outlet guide vanes and a dark back wall
        for k in range(40):
            a = 2 * math.pi * k / 40
            o = box((0.022, 0.42, 0.50), mat=M["vane"], bevel=0.004, seg=1, name="ogv")
            o.location = (1.27 * math.cos(a), 0.15, 1.27 * math.sin(a))
            o.rotation_euler = (0, -a + math.pi / 2, 0.22)
        lathe([(0.75, 0.9), (0.75, 1.52)], 64, "backwall", [M["dark"]], raw=True)
        if glowc:
            # inspection light deep in the duct: makes the vanes read as silhouettes
            g = lathe([(0.60, 1.06), (0.60, 1.49)], 64, "ductglow", [glow("duct_" + glowc, glowc, glows)], raw=True)
            g = lathe([(-1.12, 0.40), (-1.12, 0.66)], 48, "coreglow", [glow("core_" + glowc, "#ff9a4a", glows * 0.9)], raw=True)
        # ---- fan and spinner
        fan(M, fan_rot)
        # ---- seams, rivets, latches
        if detail:
            for y in (1.55, 0.36, -0.43):
                seam(cowl_r(y) + 0.001, y, M["seam"], 0.008)
            ring_dots(cowl_r(-0.70) + 0.0, -0.70, 72, 0.013, M["steel"])
            ring_dots(cowl_r(-0.90) - 0.006, -0.90, 72, 0.013, M["steel"])
            ring_dots(cowl_r(1.46) + 0.0, 1.46, 72, 0.011, M["cowl"])
            ring_dots(cowl_r(2.36) + 0.0, 2.36, 72, 0.011, M["lip"])
            for a in (-70, -110):
                for y in (1.1, 0.7, 0.05):
                    r = cowl_r(y) + 0.008
                    t = math.radians(a)
                    o = box((0.09, 0.16, 0.022), mat=M["steel"], bevel=0.006, name="latch")
                    o.location = (r * math.cos(t), y, r * math.sin(t))
                    o.rotation_euler = (0, -t + math.pi / 2, 0)
            # lengthwise split line along the side
            for a in (0, 180):
                pts = [((cowl_r(y) + 0.001) * math.cos(math.radians(a)), y, (cowl_r(y) + 0.001) * math.sin(math.radians(a))) for y in np.linspace(1.5, -0.75, 24)]
                tube(pts, 0.006, M["seam"], res=2)
        if logo:
            for (t0, t1, y0_, y1_, m, fx) in logo:
                decal(t0, t1, y0_, y1_, m, flipx=fx)
    return bag


def fan(M, rot=0.0, blades=20):
    rows_all = []
    spin = curve_pts([(2.34, 0.0), (2.30, 0.10), (2.10, 0.26), (1.86, 0.37), (1.60, 0.42)], 5)
    lathe([tuple(p) for p in spin], 48, "spinner", [M["dark"]], raw=True, smooth=60)
    # white swirl on the spinner
    sw = []
    for k in range(26):
        t = k / 25
        y = 2.27 - 0.52 * t
        r = float(np.interp(-y, -spin[:, 0], spin[:, 1])) + 0.006
        a = rot + 1.0 + 4.3 * t
        sw.append((r * math.cos(a), y, r * math.sin(a)))
    tube(sw, 0.017, glow_paint(), res=2)
    for b in range(blades):
        a0 = rot + 2 * math.pi * b / blades
        R = []
        for i in range(9):
            t = i / 8
            r = 0.38 + (1.335 - 0.38) * t
            tw = math.radians(30 + 34 * t)
            ch = 0.30 + 0.17 * math.sin(math.pi * min(1, t * 1.05)) + 0.05 * t
            sweep = 0.10 * math.sin(t * math.pi) - 0.08 * t * t
            row = []
            for q in range(7):
                s = q / 6 - 0.5
                camber = 0.05 * (1 - (2 * s) ** 2)
                u = s * ch
                dx = u * math.sin(tw) + camber * math.cos(tw)
                dy = -u * math.cos(tw) + camber * math.sin(tw)
                ang = a0 + dx / max(r, 0.3)
                row.append((r * math.cos(ang), 1.86 + dy + sweep, r * math.sin(ang)))
            R.append(row)
        o = rows_mesh(R, "blade", [M["blade"]], closed=False, smooth=60)
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness = 0.016
        s.offset = 0


def glow_paint():
    return surf("whitep", "#ffffff", 0.35, dirt=0.0, var=0.0)


def stand(M=None, h=2.15, name="stand"):
    """Yellow transport cradle; engine centre sits at height h above the floor."""
    M = M or mats()
    bag = Bag(name, link=False)
    Y = M["stand"]
    with bag:
        base = 0.42
        for sx in (-1, 1):
            beam((sx * 1.30, 1.75, base), (sx * 1.30, -0.95, base), 0.16, 0.18, Y, 0.012)
            for y in (1.45, -0.65):
                # caster: fork and wheel
                box((0.20, 0.22, 0.05), (sx * 1.30, y, base - 0.12), mat=M["steel"], bevel=0.008)
                for dx in (-0.075, 0.075):
                    box((0.016, 0.12, 0.22), (sx * 1.30 + dx, y, base - 0.22), mat=M["steel"], bevel=0.003)
                cyl(0.155, 0.11, (sx * 1.30, y, 0.155), (0, 90, 0), M["rubber"], 32, bevel=0.02)
                cyl(0.075, 0.125, (sx * 1.30, y, 0.155), (0, 90, 0), M["steel"], 24, bevel=0.005)
            # uprights leaning in to the trunnions
            for y in (1.15, -0.35):
                beam((sx * 1.30, y, base), (sx * (cowl_r(y) + 0.10), y, h), 0.12, 0.14, Y, 0.010)
            beam((sx * 1.33, 1.15, base + 0.1), (sx * (cowl_r(-0.35) + 0.06), -0.35, h - 0.45), 0.07, 0.07, Y, 0.008)
            beam((sx * 1.33, -0.35, base + 0.1), (sx * (cowl_r(1.15) + 0.06), 1.15, h - 0.45), 0.07, 0.07, Y, 0.008)
            for y in (1.15, -0.35):
                r = cowl_r(y)
                cyl(0.105, 0.20, (sx * (r + 0.05), y, h), (0, 90, 0), M["steel"], 32, bevel=0.012)
                cyl(0.150, 0.05, (sx * (r + 0.12), y, h), (0, 90, 0), Y, 32, bevel=0.010)
                for k in range(6):
                    a = k * math.pi / 3
                    cyl(0.014, 0.02, (sx * (r + 0.152), y + 0.115 * math.cos(a), h + 0.115 * math.sin(a)), (0, 90, 0), M["steel"], 6)
        for y in (1.45, 0.35, -0.65):
            beam((-1.30, y, base), (1.30, y, base), 0.12, 0.14, Y, 0.010)
        # tow bar
        beam((-0.5, -0.65, base), (0, -1.55, 0.30), 0.06, 0.06, Y, 0.006)
        beam((0.5, -0.65, base), (0, -1.55, 0.30), 0.06, 0.06, Y, 0.006)
        # hazard plates
        hz = picture("hazard", "hazard.png", 0.5, wear=0.35)
        for sx in (-1, 1):
            quad(1.2, 0.15, (sx * 1.384, 0.40, base), (0, 0, 90 * sx), hz)
        quad(1.7, 0.12, (0, -0.725, base), (0, 0, 0), hz)
    return bag


def full_engine(teeth=True, band="band", h=2.15, name="eng", logo=None, detail=True, fan_rot=0.0, with_stand=True, **kw):
    """Engine on its stand, standing on z = 0. Returns one Bag to instance."""
    e = engine(teeth, band, detail, name + "_e", fan_rot, logo, **kw)
    s = stand(h=h, name=name + "_s") if with_stand else None
    bag = Bag(name, link=False)
    with bag:
        e.put((0, 0, h))
        if s:
            s.put((0, 0, 0))
    return bag
