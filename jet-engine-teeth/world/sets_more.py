"""The smaller sets: test cell, assembly hall, map office, cloud sea, notice corridor, cockpit, control tower."""
import math
import random
import sys

sys.path.insert(0, "/home/claude/jet/world")
import bpy
import numpy as np
import engine3d as E
import jet3d as J
import props3d as PR
import set_hall as H
import set_runway as R
from kit3d import *


def ambient(col="#4b7f96", s=0.10):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = lin(col)
    bg.inputs[1].default_value = s


def nog(o):
    o.visible_glossy = False
    return o


def card(loc, tgt, w, h, col, s, name="card"):
    """Reflection card: seen by shiny things only."""
    o = quad(w, h, loc, (0, 0, 0), glow(f"{name}_{col}_{s}", col, s), name=name)
    aim(o, loc, tgt)
    o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(-90), 3, "X")).to_euler()
    for a in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        setattr(o, a, False)
    return o


def gloss_floor(name, base, x0, x1, y0, y1, r0=0.08, r1=0.28, tint2="#3a3029", coat=0.35, sc=0.16):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = Nodes(m.node_tree)
    b = N.n["Principled BSDF"]
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    a = N.tex("concrete_a", co, sc, box=False)
    g = N.tex("grunge", co, sc * 0.7, box=False)
    g2 = N.tex("grunge", co, sc * 2.3, box=False, offset=(0.4, 0.2, 0))
    cc = N.add("ShaderNodeCombineColor")
    v = N.math("MULTIPLY_ADD", N.math("SUBTRACT", a, 0.60), 3.0, 1.0)
    for i in range(3):
        N.link(v, cc.inputs[i])
    c = N.mixc(1.0, lin(base), cc.outputs[0], "MULTIPLY")
    c = N.mixc(N.math("MULTIPLY", g, 0.35), c, lin(tint2))
    N.link(c, b.inputs["Base Color"])
    N.link(N.math("MULTIPLY_ADD", g2, r1, r0), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    return mesh(name, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], m)


# ------------------------------------------------------------------ B: test cell
def test_cell(teeth=False):
    p = PR.P()
    W, D, Hh = 6.6, 17.0, 8.6
    conc = surf("tc_wall", "#8c8f8c", 0.7, dirt=0.35, var=0.09, bump="plaster_n", bstr=0.4, bscale=0.4, drips=0.35, scale=0.2)
    teal = surf("tc_teal", "#185f6b", 0.5, dirt=0.35, var=0.08, drips=0.3)
    gloss_floor("tcfloor", "#6d6f6c", -W, W, -9, D)
    box((0.3, D + 9, Hh), (-W - 0.15, (D - 9) / 2, Hh / 2), mat=conc, bevel=0)
    box((0.3, D + 9, Hh), (W + 0.15, (D - 9) / 2, Hh / 2), mat=conc, bevel=0)
    box((2 * W, 0.3, Hh), (0, D, Hh / 2), mat=conc, bevel=0)
    box((2 * W, 0.3, Hh), (0, -9, Hh / 2), mat=conc, bevel=0)
    box((2 * W, D + 9, 0.3), (0, (D - 9) / 2, Hh + 0.15), mat=conc, bevel=0)
    # sound-soaking foam wedges on the far and side walls
    foam = surf("foam", "#2b3a44", 0.95, dirt=0.15, var=0.05, sheen=0.3)
    foam2 = surf("foam2", "#d9672a", 0.95, dirt=0.15, var=0.05, sheen=0.3)
    we = Bag("wedge", link=False)
    n = 4
    with we:
        V, F = [], []
        for i in range(n):
            y = -0.5 + i / n
            k = len(V)
            V += [(-0.5, 0, y), (0.5, 0, y), (0.5, 0, y + 1 / n), (-0.5, 0, y + 1 / n), (-0.5, -0.42, y + 0.5 / n), (0.5, -0.42, y + 0.5 / n)]
            F += [(k, k + 1, k + 5, k + 4), (k + 4, k + 5, k + 2, k + 3), (k, k + 4, k + 3), (k + 1, k + 2, k + 5)]
        mesh("w", V, F, foam)
        box((1, 0.04, 1), (0, 0.02, 0), mat=foam, bevel=0)
    for ix in range(13):
        for iz in range(8):
            x, z = -W + 0.55 + ix * 1.02, 0.55 + iz * 1.02
            if abs(x) < 2.6 and abs(z - 3.0) < 2.4:
                continue
            we.put((x, D - 0.18, z), (0, 90 * ((ix + iz) % 2), 0))
    for iy in range(14):
        for iz in range(3, 8):
            y, z = 3.0 + iy * 1.02, 0.55 + iz * 1.02
            we.put((W - 0.02, y, z), (0, 90 * ((iy + iz) % 2), -90)); we.put((-W + 0.02, y, z), (0, 90 * ((iy + iz) % 2), 90))
    for sx in (-1, 1):
        box((0.06, D + 9, 3.0), (sx * (W - 0.03), (D - 9) / 2, 1.5), mat=teal, bevel=0)
        box((0.08, D + 9, 0.12), (sx * (W - 0.04), (D - 9) / 2, 3.02), mat=p["yel"], bevel=0)
    # the big air tube the engine breathes from
    n = 64
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    pr = [(D - 0.2, 2.35), (D - 1.0, 2.3), (D - 1.7, 2.45), (D - 1.9, 2.55), (D - 1.75, 2.62), (D - 0.9, 2.55), (D - 0.2, 2.6)]
    rows_mesh([np.stack([r * np.cos(th), np.full(n, y), 3.0 + r * np.sin(th)], -1) for y, r in pr], "tube", [p["yel"]], smooth=40)
    cyl(2.4, 0.1, (0, D - 0.25, 3.0), (90, 0, 0), surf("tubein", "#0d1216", 0.8, dirt=0), 64)
    for k in range(6):
        a = k * math.pi / 3
        rod((0, D - 0.5, 3.0), (2.4 * math.cos(a), D - 0.5, 3.0 + 2.4 * math.sin(a)), 0.05, p["iron"])
    # engine hanging from an overhead test frame
    lo, lt = picture("logoO", "logo_org.png", 0.35, alpha=True), picture("logoT", "logo_teal.png", 0.35, alpha=True)
    lg = lt if teeth else lo
    e = E.engine(teeth, "teal" if teeth else "band", True, "tce", 0.0, [(14, 33, 0.55, 2.15, lg, False), (166, 147, 0.55, 2.15, lg, True)], glowc="#ff9a5a" if not teeth else "#ffc27a", glows=3.4)
    e.put((0, 5.0, 3.0))
    for sx in (-1, 1):
        for y in (6.6, 4.2):
            ibeam((sx * 1.95, y, 0), (sx * 1.95, y, 6.4), 0.30, 0.34, p["yel"], 0.03)
            beam((sx * 1.95, y, 3.0), (sx * 1.60, y, 3.0), 0.16, 0.20, p["yel"], 0.01)
            box((0.6, 0.6, 0.06), (sx * 1.95, y, 0.03), mat=p["yel"], bevel=0.01)
        ibeam((sx * 1.95, 7.2, 6.4), (sx * 1.95, 3.6, 6.4), 0.30, 0.34, p["yel"], 0.03)
    for y in (6.6, 4.2):
        ibeam((-2.1, y, 6.4), (2.1, y, 6.4), 0.30, 0.34, p["yel"], 0.03, roll=90)
        beam((0, y, 6.3), (0, y, 4.65), 0.24, 0.24, p["yel"], 0.01)
    # hoses and wires
    r = random.Random(4)
    for k, c in enumerate(("redm", "blue", "yel", "black", "green")):
        x = -1.3 + 0.18 * k
        tube([(x, 5.6 + 0.2 * k, 4.5), (x - 0.9, 5.4, 5.6 + 0.1 * k), (-3.4 - 0.1 * k, 5.6, 4.6), (-W + 0.35, 6.4 + 0.25 * k, 2.4)], 0.028 + 0.008 * (k % 2), p[c])
    # wall kit
    PR.pipes(16).put((W - 0.25, 4, 3.4), (0, 0, 180)); PR.pipes(16).put((-W + 0.25, 4, 3.4))
    v = PR.valve()
    v.put((-W + 0.45, 1.6, 3.4), (0, 0, 90)); v.put((W - 0.45, 2.6, 3.4), (0, 0, -90))
    PR.tool_chest("redm").put((-W + 0.8, 0.6, 0), (0, 0, 78)); PR.drum("blue").put((W - 0.8, 1.2, 0)); PR.drum("yel").put((W - 0.85, 1.9, 0))
    PR.extinguisher().put((-W + 0.2, 2.6, 1.1), (0, 0, 90)); PR.cone().put((2.7, 1.0, 0)); PR.cone().put((-2.8, 1.2, 0))
    for sx in (-1, 1):
        box((0.10, 13.5, 0.004), (sx * 2.9, 4.0, 0.002), mat=surf("floorline", "#f0b01e", 0.35, dirt=0.55, var=0.08, coat=0.2, scratch=0.6), bevel=0)
    # name plate over the engine and the great thrust dial
    quad(3.6, 0.86, (0, 3.32, 6.95), (-6, 0, 0), picture("plate" + str(teeth), "plate_teeth.png" if teeth else "plate_smooth.png", 0.5, wear=0.05))
    d = PR.dial_post("dial_thrust.png", "thrust", 0.86, 2.05)
    d.put((1.62, -0.9, 0), (0, 0, 6))
    # lamps
    for y in (0.5, 5.5, 10.5):
        for sx in (-1, 1):
            o = box((0.34, 1.7, 0.10), (sx * 3.6, y, Hh - 0.12), mat=p["dteal"], bevel=0.02)
            o = box((0.26, 1.6, 0.04), (sx * 3.6, y, Hh - 0.18), mat=glow("strip", "#fff0d6", 9), bevel=0)
            nog(area((sx * 3.6, y, Hh - 0.25), (sx * 2.6, y, 0), (0.4, 1.6), 260, "#ffe6c4"))
    spot((-5.4, -3.4, 7.6), (0.2, 4.0, 3.0), 2600, "#ffcf96", 46, 0.5, 0.25)
    spot((5.8, 9.5, 7.8), (0.0, 4.6, 3.2), 2200, "#8fd0ff", 60, 0.6, 0.3)
    nog(area((0.5, -8.2, 5.0), (0, 4, 2.6), (6, 4), 420, "#ffe2c2"))
    for sx in (-1, 1):
        ball(0.13, (sx * 3.2, 14.6, 6.2), glow("warn", "#ff5a2a", 35), seg=16)
        point((sx * 3.2, 14.3, 6.2), 160, "#ff6a2a", 0.15)
    card((-6.0, -8.4, 4.6), (0, 4, 3), 4.5, 7, "#ffdcb0", 3.0); card((6.0, -8.4, 4.6), (0, 4, 3), 3.5, 7, "#bfe4ff", 2.2)
    ambient("#3f7288", 0.12)
    return p


# ------------------------------------------------------------------ C: assembly hall
def assembly():
    p = PR.P()
    W, Y0, Y1, Hh = 40.0, -46.0, 52.0, 24.0
    wall = surf("as_wall", "#d8dcd6", 0.6, dirt=0.25, var=0.05, drips=0.25, scale=0.1)
    tl = p["dteal"]
    gloss_floor("asfloor", "#b8bcb6", -W, W, Y0, Y1, 0.05, 0.24, "#6a6a66", 0.5, 0.08)
    ln = surf("floorline", "#f0b01e", 0.35, dirt=0.4, var=0.08, coat=0.2, scratch=0.6)
    for x in (-24, -17, 17, 24):
        box((0.22, Y1 - Y0, 0.004), (x, 3, 0.002), mat=ln, bevel=0)
    for y in (-30, 28):
        box((48, 0.22, 0.004), (0, y, 0.002), mat=ln, bevel=0)
    box((0.4, Y1 - Y0, Hh), (-W, 3, Hh / 2), mat=wall, bevel=0); box((0.4, Y1 - Y0, Hh), (W, 3, Hh / 2), mat=wall, bevel=0)
    box((2 * W, 0.4, Hh), (0, Y0, Hh / 2), mat=wall, bevel=0); box((2 * W, 0.4, Hh), (0, Y1, Hh / 2), mat=wall, bevel=0)
    for sx in (-1, 1):
        box((0.1, Y1 - Y0, 3.4), (sx * (W - 0.24), 3, 1.7), mat=surf("as_teal", "#1c6470", 0.6, dirt=0.3, var=0.06, drips=0.3), bevel=0)
    # end wall: glowing glazed doors with frames
    sky = H.sky_mat("skyAs", "#ffdca4", "#d6efff", 5.5, 4.2, a=0.0, b=20.0)
    fr = surf("winframe", "#0b3a44", 0.45, dirt=0.25, var=0.05)
    for y, s in ((Y0 + 0.5, 1), (Y1 - 0.5, -1)):
        o = quad(60, 18.5, (0, y, 10.2), (0, 0, 0 if s < 0 else 180), sky)
        o.visible_shadow = False
        for k in range(21):
            box((0.45 if k % 4 == 0 else 0.14, 0.2, 19), (-30 + 3 * k, y + 0.2 * s, 10.2), mat=fr, bevel=0)
        for k in range(8):
            box((60, 0.18, 0.40 if k in (0, 7) else 0.13), (0, y + 0.2 * s, 0.9 + 18.6 * k / 7), mat=fr, bevel=0)
    # roof: white deck, trusses, skylight strips
    rf = surf("as_roof", "#8fa3a8", 0.6, dirt=0.3, var=0.05)
    box((2 * W, Y1 - Y0, 0.3), (0, 3, Hh + 2.4), mat=rf, bevel=0)
    t = PR.truss(2 * W - 1, 2.2, surf("astruss", "#e9ecea", 0.45, dirt=0.2, var=0.03))
    for k in range(9):
        t.put((0, Y0 + 6 + 11 * k, Hh - 0.6))
    sl = H.sky_mat("skyS2", "#e6f4ff", "#e6f4ff", 5.0, 5.0)
    for k in range(8):
        for x in (-26, -9, 9, 26):
            o = box((6.0, 4.2, 0.03), (x, Y0 + 11.5 + 11 * k, Hh + 2.2), mat=sl, bevel=0)
            o.visible_shadow = False; o.visible_diffuse = False
    lamp = PR.pendant()
    for k in range(8):
        for x in (-18, 18):
            lamp.put((x, Y0 + 8 + 12 * k, 17), scale=2.4)
    # the half-built jet in green primer: one wing still waiting for its engine
    lo = picture("logoO", "logo_org.png", 0.35, alpha=True)
    j = J.jetliner("livery_primer.png", False, "band", [(14, 33, 0.55, 2.15, lo, False), (166, 147, 0.55, 2.15, lo, True)], engines=(False, True), primer=True, name="build")
    j.put((0, 0, 0))
    J.pylon(E.mats(), -1) if False else None
    with Bag("py", link=True):
        J.pylon(E.mats(), -1)
    # work docks: yellow scaffolds along the hull
    sc = Bag("dock", link=False)
    with sc:
        for z in (2.6, 5.2):
            box((7, 2.2, 0.12), (0, 0, z), mat=p["steel"], bevel=0.01)
            for y in (-1.1, 1.1):
                box((7, 0.08, 0.22), (0, y, z), mat=p["yel"], bevel=0)
                rod((-3.5, y, z + 1.05), (3.5, y, z + 1.05), 0.03, p["yel"]); rod((-3.5, y, z + 0.55), (3.5, y, z + 0.55), 0.022, p["yel"])
        for x in (-3.5, -1.2, 1.2, 3.5):
            for y in (-1.1, 1.1):
                box((0.10, 0.10, 6.3), (x, y, 3.15), mat=p["yel"], bevel=0)
        for x in (-3.5, 1.2):
            beam((x, -1.1, 0.1), (x + 2.3, -1.1, 2.6), 0.06, 0.06, p["yel"], 0); beam((x, -1.1, 2.7), (x + 2.3, -1.1, 5.2), 0.06, 0.06, p["yel"], 0)
        for k in range(9):
            box((0.9, 0.24, 0.05), (4.2 + 0 * k, -1.0 - 0.27 * k + 1.0, 2.6 - 0.28 * k), mat=p["steel"], bevel=0)
    for y in (20, 11.5, -14, -22.5):
        sc.put((-5.3, y, 0), (0, 0, 90)); sc.put((5.3, y, 0), (0, 0, -90))
    # stands, carts and crates for scale
    e2 = E.full_engine(False, "band", name="spare", logo=[(14, 33, 0.55, 2.15, lo, False), (166, 147, 0.55, 2.15, lo, True)])
    for q in ((-29, 16, 20), (-29, 6, 10), (29, 14, -20), (29, 4, -8)):
        e2.put((q[0], q[1], 0), (0, 0, q[2]))
    for i, q in enumerate(((-13.5, 21), (-20, 14), (13, 20), (-15.6, -6), (20.5, 19))):
        PR.tool_chest(("redm", "blue", "teal")[i % 3]).put((q[0], q[1], 0), (0, 0, 40 * i))
    cr = PR.crate(1.6, 1.2, 1.1)
    for q in ((-21, 24, 12), (-19.2, 24.6, -8), (21, 25, 30), (-23, 1, 5)):
        cr.put((q[0], q[1], 0), (0, 0, q[2]))
    cn = PR.cone()
    for q in ((-12.8, 13.5), (-7.0, 13.8), (-13, 5), (-6.8, 17.6)):
        cn.put((*q, 0), scale=1.4)
    # crane bridge over the wing (hook and engine are a separate moving layer)
    Y = p["yel"]
    for y in (10.2, 11.8):
        box((2 * W - 2, 0.5, 1.3), (0, y, 19.6), mat=Y, bevel=0.02)
    box((3.2, 3.0, 0.9), (-9.9, 11.0, 20.6), mat=p["redm"], bevel=0.04)
    quad(9, 9 * 500 / 1400, (4, 9.93, 19.6), (0, 0, 0), picture("wallmk", "wallmark.png", 0.5, alpha=True))
    # light
    s = Vector((0.55, 0.62, -0.56)).normalized()
    sun(s, 9.0, "#ffd9a0", 0.5)
    for x in (-26, -9, 9, 26):
        nog(area((x, 3, Hh + 1.8), (x, 3, 0), (7, 80), 5200, "#dff1ff"))
    nog(area((0, Y0 + 1.5, 10), (0, 0, 4), (55, 17), 9000, "#ffe6bd")); nog(area((0, Y1 - 1.5, 10), (0, 0, 4), (55, 17), 6500, "#ffe6bd"))
    ambient("#9fc2d0", 0.22)
    return p


def assembly_engine():
    """The hanging engine by itself: hook, chains, cradle bar and engine at its final height."""
    p = PR.P()
    lo = picture("logoO", "logo_org.png", 0.35, alpha=True)
    e = E.engine(False, "band", True, "hang", 0.0, [(14, 33, 0.55, 2.15, lo, False), (166, 147, 0.55, 2.15, lo, True)], glowc="#ffc9a0", glows=1.2)
    x, y, z = -9.9, 11.0, 3.6
    e.put((x, y, z))
    Y = p["yel"]
    box((0.30, 3.6, 0.34), (x, y, z + 3.1), mat=Y, bevel=0.02)
    for dy in (-1.4, 1.4):
        for sx in (-1, 1):
            rod((x, y + dy, z + 3.0), (x + sx * 1.35, y + dy * 0.8, z + 1.0), 0.035, p["iron"])
        cyl(1.74, 0.16, (x, y + dy * 0.62, z), (90, 0, 0), p["black"], 64, cap=False)
    box((0.8, 0.5, 0.8), (x, y, z + 4.6), mat=p["redm"], bevel=0.05)
    cyl(0.26, 0.55, (x, y, z + 4.7), (90, 0, 0), p["iron"], 28)
    tube([(x, y, z + 4.2), (x, y, z + 3.9), (x + 0.25, y, z + 3.62), (x, y, z + 3.42), (x - 0.22, y, z + 3.6)], 0.06, p["iron"])
    for dx in (-0.2, 0.2):
        rod((x + dx, y, z + 5.0), (x + dx, y, z + 30), 0.03, p["iron"], 8)
    s = Vector((0.55, 0.62, -0.56)).normalized()
    sun(s, 9.0, "#ffd9a0", 0.5)
    nog(area((x - 6, y + 14, 12), (x, y, z), (16, 10), 2600, "#ffe6bd")); nog(area((x, y, 22), (x, y, z), (20, 20), 3800, "#dff1ff"))
    card((x - 14, y + 20, 7), (x, y, z), 16, 14, "#fff0d8", 2.4); card((x + 16, y + 10, 7), (x, y, z), 12, 14, "#cfe6f2", 1.6)
    card((x, y, 0.2), (x, y, z), 30, 30, "#a8aca6", 0.35)
    ambient("#9fc2d0", 0.35)
    return p


# ------------------------------------------------------------------ D: office with the world map
def office():
    p = PR.P()
    wood = surf("panel", "#7a4a26", 0.42, coat=0.25, dirt=0.25, var=0.12, color2="#55301a", scale=0.35)
    cream = surf("ofwall", "#24616a", 0.65, dirt=0.2, var=0.05, bump="plaster_n", bstr=0.25, bscale=0.5)
    box((14, 0.2, 7), (0, 0.1, 3.5), mat=cream, bevel=0)
    gloss_floor("offloor", "#5b371f", -7, 7, -8, 0, 0.12, 0.25, "#2a180c", 0.4, 0.3)
    for k in range(9):
        box((1.36, 0.06, 1.05), (-5.6 + 1.4 * k, -0.03, 0.62), mat=wood, bevel=0.03)
    box((14, 0.10, 0.09), (0, -0.05, 1.20), mat=wood, bevel=0.015); box((14, 0.08, 0.14), (0, -0.04, 0.07), mat=wood, bevel=0.015)
    # the map: slightly bowed sheet in a brass-cornered frame
    w, h = 4.4, 4.4 * 1700 / 3200
    quad(w, h, (0, -0.10, 2.72), (0, 0, 0), picture("wmap", "worldmap.png", 0.42, coat=0.25))
    for sx in (-1, 1):
        box((0.12, 0.09, h + 0.24), (sx * (w / 2 + 0.05), -0.10, 2.72), mat=wood, bevel=0.02)
        for sz in (-1, 1):
            box((0.18, 0.11, 0.18), (sx * (w / 2 + 0.05), -0.10, 2.72 + sz * (h / 2 + 0.05)), mat=p["brass"], bevel=0.02)
    for sz in (-1, 1):
        box((w + 0.24, 0.09, 0.12), (0, -0.10, 2.72 + sz * (h / 2 + 0.05)), mat=wood, bevel=0.02)
    # picture lights
    for x in (-1.3, 1.3):
        tube([(x, -0.05, 4.25), (x, -0.40, 4.42), (x, -0.62, 4.30)], 0.018, p["brass"])
        cyl(0.07, 0.62, (x, -0.62, 4.27), (0, 90, 0), p["brass"], 24, bevel=0.01)
        area((x, -0.60, 4.20), (x, -0.08, 2.5), (0.6, 0.08), 46, "#ffd49a")
    # shelf, globe, model plane and lamp in the foreground
    box((6.4, 0.62, 0.08), (0, -0.95, 1.02), mat=wood, bevel=0.015)
    for x in (-2.6, 0, 2.6):
        box((0.10, 0.5, 1.0), (x, -0.95, 0.5), mat=wood, bevel=0.01)
    ball(0.30, (-1.02, -0.98, 1.50), surf("globe", "#2f8fb0", 0.25, coat=0.6, dirt=0.05, color2="#d9c27a", scale=1.4), seg=40)
    tube([(-1.02 + 0.36 * math.cos(a), -0.98, 1.50 + 0.36 * math.sin(a)) for a in np.linspace(-1.9, 1.3, 14)], 0.016, p["brass"])
    cyl(0.16, 0.05, (-1.02, -0.98, 1.09), mat=p["brass"], n=32, bevel=0.012); rod((-1.02, -0.98, 1.08), (-1.06, -0.98, 1.17), 0.02, p["brass"])
    for i, (x, c) in enumerate(((0.62, "redm"), (0.70, "teal"), (0.79, "yel"), (0.87, "blue"), (0.96, "redm"))):
        box((0.075, 0.30, 0.36 + 0.05 * (i % 3)), (x, -0.95, 1.06 + (0.36 + 0.05 * (i % 3)) / 2), (0, 5 if i == 4 else 0, 0), p[c], 0.008)
    j = J.jetliner("livery_red.png", False, "band", gear_down=False, detail=False, name="model")
    j.put((0.18, -1.02, 1.30), (6, 0, 118), 0.0125)
    rod((0.18, -1.02, 1.06), (0.18, -1.02, 1.36), 0.010, p["brass"]); cyl(0.08, 0.02, (0.18, -1.02, 1.07), mat=p["brass"], n=28)
    # slatted sunlight from a window out of frame
    sun(Vector((0.62, 0.55, -0.46)), 6.5, "#ffc983", 0.35)
    for k in range(22):
        b = box((0.05, 5.5, 0.20), (-4.2, -4.4, 1.4 + 0.27 * k), (0, 28, 0), p["white"], 0)
        b.visible_camera = False; b.visible_glossy = False
    for y, wd in ((-9.4, 5.0), (0.2, 3.9)):
        b = box((0.1, wd, 9), (-4.2, y, 4), mat=p["white"], bevel=0); b.visible_camera = False; b.visible_glossy = False
    nog(area((2.5, -5.5, 4.5), (0, 0, 2.4), (4, 3), 110, "#ffe2c2")); nog(area((-3.5, -5.0, 3.0), (0, 0, 2.4), (2, 3), 40, "#9fd0ff"))
    ambient("#365a66", 0.18)
    return p


# ------------------------------------------------------------------ E: sea of clouds
def clouds(seed=2):
    r = random.Random(seed)
    m = bpy.data.materials.new("cloud")
    m.use_nodes = True
    N = Nodes(m.node_tree)
    b = N.n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.93, 0.92, 0.94, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    b.inputs["Subsurface Weight"].default_value = 0.0
    b.inputs["Sheen Weight"].default_value = 0.25
    puffs = []
    import mathutils
    for v in range(5):
        # one puff: an icosphere pushed out by noise
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0)
        o = bpy.context.object
        me = o.data
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        out = np.empty(len(co), np.float32)
        for i, c in enumerate(co):
            q = Vector(c) * 1.7 + Vector((v * 7.1, 0, 0))
            out[i] = 1.0 + 0.20 * mathutils.noise.noise(q) + 0.11 * abs(mathutils.noise.noise(q * 2.3)) + 0.055 * abs(mathutils.noise.noise(q * 5.1)) + 0.02 * abs(mathutils.noise.noise(q * 11.0))
        me.vertices.foreach_set("co", (co * out[:, None]).ravel()); me.materials.append(m); me.shade_smooth(); me.update()
        o.location = (0, 0, -5000)
        puffs.append(me)
        bpy.data.objects.remove(o)
    def puff(x, y, z, s, fl=0.72):
        o = bpy.data.objects.new("p", r.choice(puffs))
        o.location = (x, y, z)
        o.scale = (s * r.uniform(0.9, 1.25), s * r.uniform(0.9, 1.25), s * fl * r.uniform(0.85, 1.1))
        o.rotation_euler = (0, 0, r.uniform(0, 6.28))
        link(o)
    # carpet of low cloud, taller towers here and there
    y = -60
    while y < 900:
        step = 11 + 0.045 * max(0, y)
        x = -260 - 0.5 * max(0, y)
        while x < 260 + 0.5 * max(0, y):
            h = 7 * math.sin(x * 0.021 + 1.3) * math.cos(y * 0.017) + 5 * math.sin(x * 0.047 + y * 0.031)
            puff(x + r.uniform(-5, 5), y + r.uniform(-5, 5), h - 34 + r.uniform(-2, 2), step * r.uniform(0.75, 1.15), 0.55)
            x += step
        y += step
    for k in range(34):
        tx, ty = r.uniform(-260, 260), r.uniform(90, 760)
        if abs(tx) < 40 and ty < 220:
            continue
        s = r.uniform(12, 26) * (1 + ty / 900)
        for q in range(15):
            a, d = r.uniform(0, 6.28), r.uniform(0, 1) ** 0.6 * s * 1.5
            hh = (1 - d / (s * 1.6)) * s * 1.7
            puff(tx + d * math.cos(a), ty + d * math.sin(a), -32 + r.uniform(0, 1) * hh, s * r.uniform(0.35, 0.62), 0.92)
    s = Vector((-0.62, -0.72, -0.30)).normalized()
    sun(s, 8.5, "#ffb765", 1.2)
    world_gradient("#ffc48a", "#2f6fb0", "#c98f8a", 0.95)
    # a warm glow around the sun itself, for the lens only
    d = -s
    g = quad(420, 420, tuple(d * 2400), (0, 0, 0), None)
    gm = bpy.data.materials.new("sunglow"); gm.use_nodes = True
    G = Nodes(gm.node_tree); G.n.clear()
    co = G.add("ShaderNodeTexCoord").outputs["Object"]
    ln = G.add("ShaderNodeVectorMath", operation="LENGTH"); G.link(co, ln.inputs[0])
    f = G.ramp(ln.outputs["Value"], 0.0, 200.0, 1.0, 0.0)
    e = G.add("ShaderNodeEmission"); e.inputs[0].default_value = lin("#ffd9a0"); G.link(G.math("MULTIPLY", G.math("POWER", f, 5.0), 30.0), e.inputs[1])
    tr = G.add("ShaderNodeBsdfTransparent"); ad = G.add("ShaderNodeAddShader"); G.link(e.outputs[0], ad.inputs[0]); G.link(tr.outputs[0], ad.inputs[1])
    ot = G.add("ShaderNodeOutputMaterial"); G.link(ad.outputs[0], ot.inputs[0])
    g.data.materials.clear(); g.data.materials.append(gm)
    aim(g, tuple(d * 2400), (0, 0, 0)); g.rotation_euler = (g.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(-90), 3, "X")).to_euler()
    for a in ("visible_diffuse", "visible_shadow", "visible_glossy"):
        setattr(g, a, False)


def cloud_jet():
    """The finished airliner in cruise, lit like the cloud sea."""
    lo = picture("logoO", "logo_org.png", 0.35, alpha=True)
    j = J.jetliner("livery_red.png", False, "band", [(14, 33, 0.55, 2.15, lo, False), (166, 147, 0.55, 2.15, lo, True)], gear_down=False, name="cruise", glowc=("#ffb070", 2.0))
    j.put((0, 0, 0))
    s = Vector((-0.62, -0.72, -0.30)).normalized()
    sun(s, 8.5, "#ffb765", 1.0)
    world_gradient("#ffc48a", "#2f6fb0", "#e8b8a0", 1.0)


# ------------------------------------------------------------------ G: corridor with the notice board
def corridor():
    p = PR.P()
    wall = surf("wallL", "#1c6470", 0.6, dirt=0.35, var=0.09, bump="plaster_n", bstr=0.35, bscale=0.4, drips=0.35, scale=0.18)
    cream = surf("cream", "#e9d9b6", 0.62, dirt=0.28, var=0.07, bump="plaster_n", bstr=0.35, bscale=0.4, drips=0.30, scale=0.18)
    gloss_floor("cofloor", "#b9a88c", -8, 8, -9, 0)
    box((16, 0.2, 5), (0, 0.1, 2.5), mat=cream, bevel=0)
    box((16, 0.06, 1.25), (0, -0.03, 0.625), mat=wall, bevel=0); box((16, 0.08, 0.10), (0, -0.04, 1.29), mat=p["yel"], bevel=0)
    box((16, 9, 0.2), (0, -4.5, 5.1), mat=p["dteal"], bevel=0)
    w = 3.1; h = w * 1600 / 2400
    quad(w, h, (0, -0.07, 2.62), (0, 0, 0), picture("notice", "notice.png", 0.85, bump="cork", bstr=0.0))
    wd = p["wood"]
    for sx in (-1, 1):
        box((0.10, 0.13, h + 0.18), (sx * (w / 2 + 0.03), -0.062, 2.62), mat=wd, bevel=0.015)
    for sz in (-1, 1):
        box((w + 0.12, 0.11, 0.10), (0, -0.06, 2.62 + sz * (h / 2 + 0.03)), mat=wd, bevel=0.015)
    PR.locker(3, "teal").put((-3.1, -0.32, 0)); PR.locker(3, "redm").put((3.15, -0.32, 0))
    PR.extinguisher().put((1.95, -0.14, 0.75)); PR.bin_().put((-2.05, -0.55, 0)); PR.pipes(16).put((0, -0.25, 4.25), (0, 0, 90))
    cyl(0.26, 0.07, (0, -0.06, 4.02), (90, 0, 0), p["black"], 40, bevel=0.012)
    cyl(0.225, 0.075, (0, -0.063, 4.02), (90, 0, 0), p["paper"], 40)
    beam((0, -0.105, 4.02), (0.09, -0.105, 4.13), 0.018, 0.008, p["black"], 0); beam((0, -0.105, 4.02), (-0.02, -0.105, 4.19), 0.012, 0.008, p["black"], 0)
    lamp = PR.pendant()
    for x in (-2.4, 2.4):
        lamp.put((x, -1.9, 3.75)); point((x, -1.9, 3.6), 130, "#ffc27a", 0.12)
    # boards and beams overhead, lit from behind the pipes
    for k in range(9):
        box((0.16, 9, 0.20), (-3.8 + 0.95 * k, -4.5, 4.92), mat=p["wood"], bevel=0.02)
    nog(area((0, -0.75, 4.42), (0, -2.0, 5.1), (6.0, 0.25), 150, "#ffbd78"))
    nog(area((0, -3.6, 3.9), (0, -3.2, 5.1), (5.0, 1.2), 60, "#ffd9a8"))
    # window light thrown across the wall
    sun(Vector((0.55, 0.62, -0.42)), 9.0, "#ffcf8a", 0.3)
    fr = p["dteal"]
    def blk(*a, **k):
        b = box(*a, **k); b.visible_camera = False; b.visible_glossy = False
        return b
    for x0, x1 in ((-20, -7.2), (-4.2, -3.2), (-0.2, 20)):
        blk((x1 - x0, 0.1, 9), ((x0 + x1) / 2, -6.0, 4.5), mat=fr, bevel=0)
    blk((40, 0.1, 3.5), (0, -6.0, 1.75), mat=fr, bevel=0); blk((40, 0.1, 5), (0, -6.0, 10.8), mat=fr, bevel=0)
    for k in range(10):
        blk((0.06, 0.1, 6), (-7.2 + 0.75 * k, -6.0, 6), mat=fr, bevel=0)
    for k in range(6):
        blk((9, 0.1, 0.06), (-3.5, -6.0, 4.0 + 0.8 * k), mat=fr, bevel=0)
    nog(area((2.5, -7.0, 4.2), (0, 0, 2.2), (5, 2), 260, "#ffe6cc")); nog(area((-4, -6.5, 3.0), (0, 0, 2.2), (2, 3), 90, "#a9d8ff"))
    ambient("#4b7f96", 0.14)
    return p


# ------------------------------------------------------------------ J: cockpit throttle
def cockpit(th=0.0):
    """th 0 LOW .. 0.5 HALF .. 1 FULL. The quadrant faces the lens; levers swing up the slot."""
    p = PR.P()
    grey = surf("ckgrey", "#55636f", 0.42, dirt=0.2, var=0.05, bump="orange", bstr=0.10, scratch=0.25)
    dk = surf("ckdark", "#262f38", 0.5, dirt=0.15, var=0.05, bump="orange", bstr=0.10)
    # pedestal: a sloping box seen from the pilot's seat
    box((0.78, 0.16, 1.02), (0, 0.10, 0.51), mat=grey, bevel=0.03)
    box((0.66, 0.03, 0.92), (0, 0.012, 0.52), mat=dk, bevel=0.012)
    quad(0.155, 0.62, (0.0, -0.008, 0.52), (0, 0, 0), picture("throttle", "throttle.png", 0.45, emit=0.55))
    LV = []
    for sx in (-1, 1):
        box((0.055, 0.02, 0.66), (sx * 0.17, -0.002, 0.52), mat=surf("slot", "#07090b", 0.8, dirt=0, var=0), bevel=0.01)
        z = 0.245 + 0.545 * th
        # lever: steel stalk, big two-tone grip
        a = math.radians(26 - 52 * th)
        LV.append(rod((sx * 0.17, 0.05, z - 0.02), (sx * 0.17, -0.20, z), 0.017, p["steel"], 16))
        LV.append(cyl(0.052, 0.19, (sx * 0.17, -0.225, z), (0, 90, 0), p["white"], 40, bevel=0.018, seg=3))
        LV.append(cyl(0.054, 0.05, (sx * 0.17, -0.225, z), (0, 90, 0), p["redm"], 40, bevel=0.008))
    LV.append(rod((-0.10, -0.225, 0.245 + 0.545 * th), (0.10, -0.225, 0.245 + 0.545 * th), 0.022, p["steel"], 20))
    for o in LV:
        o["lever"] = 1
    # the console runs back between the two seats, covered in radio panels
    box((0.80, 1.20, 0.10), (0, -0.62, 0.02), mat=grey, bevel=0.025)
    for k, y in enumerate((-0.16, -0.40, -0.66)):
        box((0.70, 0.215, 0.02), (0, y, 0.078), mat=dk, bevel=0.008)
        q_ = quad(0.24, 0.10, (0.0, y + 0.02, 0.0895), (-90, 0, 0), glow("cks%d" % (k % 2), ("#58e6c8", "#ffb95a")[k % 2], 2.6))
        for j in range(3):
            for sx in (-1, 1):
                cyl(0.024, 0.034, (sx * (0.175 + 0.065 * j), y + 0.045, 0.10), mat=p["black"], n=24, bevel=0.005)
                box((0.032, 0.026, 0.012), (sx * (0.175 + 0.065 * j), y - 0.045, 0.092), mat=glow("ckb%d" % ((j + k) % 4), ("#ffd9a0", "#7fd6ff", "#ff7a4a", "#a9ffcf")[(j + k) % 4], 2.4), bevel=0.005)
    # carpet and the two seats
    box((4.0, 3.2, 0.04), (0, -0.6, -0.06), mat=surf("ckcarpet", "#2b3440", 0.95, dirt=0.3, var=0.12, bump="orange", bstr=0.4), bevel=0)
    lea = surf("ckseat", "#b2602c", 0.45, coat=0.25, dirt=0.2, var=0.10, color2="#8c451d", scale=0.5, bump="orange", bstr=0.25)
    for sx in (-1, 1):
        box((0.56, 0.62, 0.20), (sx * 0.86, -0.62, 0.36), (4, 0, 0), lea, 0.085, 5)
        box((0.10, 0.66, 0.16), (sx * 0.545, -0.62, 0.46), (4, 0, 0), dk, 0.05, 4)
        for k in range(3):
            box((0.50, 0.012, 0.012), (sx * 0.86, -0.42 - 0.17 * k, 0.462 - 0.012 * k), (4, 0, 0), surf("ckstitch", "#5a2a12", 0.6), 0.004)
        box((0.60, 0.40, 0.22), (sx * 0.86, -0.60, 0.13), mat=dk, bevel=0.03)
    # lower dash behind the quadrant, so nothing floats
    box((3.2, 0.10, 1.05), (0, 0.60, 0.42), mat=dk, bevel=0.02)
    for sx in (-1, 1):
        box((0.86, 0.05, 0.60), (sx * 0.98, 0.53, 0.52), mat=grey, bevel=0.03)
        for k in range(4):
            for q in range(3):
                cyl(0.028, 0.04, (sx * (0.70 + 0.19 * k), 0.49, 0.34 + 0.17 * q), (90, 0, 0), p["black"], 24, bevel=0.006)
                box((0.006, 0.01, 0.022), (sx * (0.70 + 0.19 * k), 0.466, 0.35 + 0.17 * q), mat=p["white"], bevel=0)
        for k in range(6):
            ball(0.010, (sx * (0.66 + 0.13 * k), 0.498, 0.79), glow("dsh%d" % (k % 3), ("#ffb23a", "#5dff9a", "#ff5a3a")[k % 3], 10), seg=10)
    r = random.Random(3)
    for k in range(5):
        for sx in (-1, 1):
            x, z = sx * 0.28, 0.14 + 0.18 * k
            cyl(0.026, 0.03, (x, -0.01, z), (90, 0, 0), p["black"], 24, bevel=0.005)
            if k % 2:
                cyl(0.008, 0.07, (x, -0.04, z), (70, 0, 0), p["steel"], 12, r2=0.012)
            else:
                box((0.008, 0.012, 0.04), (x, -0.03, z), mat=p["white"], bevel=0.002)
            ball(0.009, (x, -0.006, z + 0.055), glow(("ledg", "leda")[r.randrange(2)], ("#5dff9a", "#ffb23a")[r.randrange(2)], 14), seg=12)
    # main panel behind, screens glowing
    box((3.2, 0.12, 0.86), (0, 0.62, 1.30), (-14, 0, 0), grey, 0.03)
    for i, (x, s) in enumerate(((-0.92, "scr_nav"), (-0.46, "scr_att"), (0.0, "scr_eng"), (0.46, "scr_att"), (0.92, "scr_nav"))):
        box((0.43, 0.05, 0.43), (x, 0.555, 1.32), (-14, 0, 0), dk, 0.02)
        quad(0.37, 0.37, (x, 0.524, 1.325), (-14, 0, 0), picture(s, s + ".png", 0.2, emit=2.2, coat=0.6))
    for k in range(24):
        box((0.05, 0.03, 0.035), (-1.32 + k * 0.115, 0.50, 1.055), (-14, 0, 0), glow("btn%d" % (k % 4), ("#ffd9a0", "#7fd6ff", "#ff7a4a", "#a9ffcf")[k % 4], 2.2), 0.006)
    box((3.4, 0.7, 0.05), (0, 0.80, 1.78), (4, 0, 0), dk, 0.03)
    # windscreen posts and the dawn outside
    for x0, x1 in ((-0.02, -0.02), (-1.15, -0.85), (1.15, 0.85)):
        beam((x0, 1.55, 1.75), (x1, 0.95, 2.75), 0.09, 0.13, dk, 0.02)
    box((3.6, 0.5, 0.2), (0, 0.85, 2.78), (20, 0, 0), dk, 0.04)
    for k in range(16):
        ball(0.012, (-1.1 + k * 0.147, 0.62, 2.68), glow("ovh%d" % (k % 3), ("#ffd9a0", "#7fd6ff", "#a9ffcf")[k % 3], 8), seg=10)
    sk = R.sky_png()
    R.world_tex(sk, 0.75)
    nog(area((-0.9, -1.3, 1.7), (0, 0, 0.5), (0.5, 0.5), 16, "#ffcf9a")); nog(area((1.1, -0.9, 1.2), (0, 0, 0.5), (0.4, 0.7), 8, "#8fd0ff"))
    nog(area((0, 0.45, 1.3), (0, -0.4, 0.4), (1.6, 0.3), 3.5, "#9fe0ff"))
    spot((0.3, -1.0, 2.4), (0, 0, 0.55), 30, "#ffe2b8", 40, 0.6, 0.06)
    # low sun through the side window: warm streak across the quadrant and the seat, cool answer from the other side
    spot((-2.6, -1.5, 2.1), (0.05, -0.05, 0.50), 900, "#ff9a4c", 19, 0.45, 0.05)
    nog(area((1.9, -0.9, 1.1), (0.1, -0.1, 0.4), (0.5, 0.9), 34, "#6fb8ff"))
    nog(area((-0.4, -1.9, 2.0), (0, -0.2, 0.4), (1.2, 0.8), 22, "#ffd9b0"))
    return p


# ------------------------------------------------------------------ K: control tower cab
def tower_cab():
    """Inside the tower: slanted glass all round, console under it, dawn airfield outside. Camera looks along +y."""
    p = PR.P()
    fr = p["dteal"]
    wallm = surf("cbwall", "#d9cdb4", 0.6, dirt=0.2, var=0.05, bump="plaster_n", bstr=0.2)
    gloss_floor("cbfloor", "#51666c", -4.5, 4.5, -5, 3.0, 0.10, 0.25, "#1c2a2e", 0.4, 0.3)
    # five panes in a shallow bow
    ang = [-62, -31, 0, 31, 62]
    R0_ = 3.5
    pts = [(R0_ * math.sin(math.radians(a)), R0_ * math.cos(math.radians(a)) - 0.7) for a in (-77.5, -46.5, -15.5, 15.5, 46.5, 77.5)]
    out = [(1.17 * x, 1.17 * (y + 0.7) - 0.7) for x, y in pts]
    z0, z1 = 1.02, 3.05
    for i in range(5):
        a, b, c, d = pts[i], pts[i + 1], out[i + 1], out[i]
        mesh("sill", [(*a, 0), (*b, 0), (*b, z0), (*a, z0)], [(0, 1, 2, 3)], wallm)
        beam((*a, z0), (*b, z0), 0.12, 0.10, fr, 0.01); beam((*d, z1), (*c, z1), 0.14, 0.14, fr, 0.01)
    for a, d in zip(pts, out):
        beam((*a, z0), (*d, z1), 0.11, 0.13, fr, 0.012)
    # console following the glass
    des = surf("cbdesk", "#3d7480", 0.38, coat=0.3, dirt=0.18, var=0.06, bump="orange", bstr=0.08)
    kick = surf("cbkick", "#1d2a31", 0.5, dirt=0.2, var=0.05)
    top = surf("cbtop", "#b8743a", 0.35, coat=0.35, dirt=0.2, var=0.10, color2="#8f5528", scale=0.6)
    ins = [(0.80 * x, 0.80 * (y + 0.7) - 0.7) for x, y in pts]
    for i in range(5):
        a, b, c, d = pts[i], pts[i + 1], ins[i + 1], ins[i]
        V = [(*d, 0.90), (*c, 0.90), (*b, 0.96), (*a, 0.96), (*d, 0.84), (*c, 0.84), (*b, 0.88), (*a, 0.88)]
        mesh("top", V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1)], top)
        mesh("front", [(*d, 0.0), (*c, 0.0), (*c, 0.84), (*d, 0.84)], [(0, 1, 2, 3)], des)
        # cupboard doors, kick board and a strip of lit buttons, so the desk front has something to say
        D0, D1 = np.array([*d, 0.0]), np.array([*c, 0.0]); u = (D1 - D0) / np.linalg.norm(D1 - D0); nn = np.array([u[1], -u[0], 0.0]); rz = math.degrees(math.atan2(u[1], u[0])); Lw = np.linalg.norm(D1 - D0)
        box((Lw, 0.03, 0.10), tuple(D0 + u * Lw / 2 + nn * 0.012 + [0, 0, 0.05]), (0, 0, rz), kick, 0.005)
        for k in (0.27, 0.73):
            box((Lw * 0.41, 0.022, 0.46), tuple(D0 + u * Lw * k + nn * 0.012 + [0, 0, 0.36]), (0, 0, rz), des, 0.012)
            cyl(0.018, 0.05, tuple(D0 + u * (Lw * k + (0.15 if k < 0.5 else -0.15) * Lw) + nn * 0.040 + [0, 0, 0.42]), (90, 0, rz), p["brass"], 16)
        box((Lw * 0.90, 0.03, 0.14), tuple(D0 + u * Lw / 2 + nn * 0.012 + [0, 0, 0.71]), (0, 0, rz), kick, 0.01)
        cs = ("#ffb648", "#53e08a", "#ff5a48", "#5cc8ff", "#fff0c8")
        nb_ = 9
        for k in range(nb_):
            q = D0 + u * Lw * (0.11 + 0.78 * k / (nb_ - 1)) + nn * 0.030
            box((0.052, 0.016, 0.036), tuple(q + [0, 0, 0.735]), (0, 0, rz), glow("cbk%d" % ((k * 3 + i) % 5), cs[(k * 3 + i) % 5], 3.2 if (k + i) % 3 else 0.5) if (k + i) % 3 else p["white"], 0.006)
            cyl(0.012, 0.02, tuple(q + [0, 0, 0.675]), (90, 0, rz), p["white"], 12)
    # screens, radio, desk mic
    for x, y, rz, s in ((-1.75, 1.25, 38, "scr_nav"), (1.85, 1.15, -40, "scr_eng"), (-2.35, 0.42, 62, "scr_att")):
        box((0.62, 0.06, 0.46), (x, y, 1.28), (-10, 0, rz), p["black"], 0.02)
        q = quad(0.55, 0.39, (x - 0.036 * math.sin(math.radians(-rz)) * -1, y - 0.036 * math.cos(math.radians(rz)), 1.285), (-10, 0, rz), picture(s, s + ".png", 0.2, emit=2.2, coat=0.6))
        cyl(0.10, 0.03, (x, y, 0.96), mat=p["black"], n=24); rod((x, y, 0.95), (x, y, 1.1), 0.02, p["black"])
    box((0.52, 0.26, 0.17), (1.12, 1.88, 1.05), (0, 0, -16), p["org"], 0.02)
    for k in range(4):
        cyl(0.022, 0.03, (0.97 + 0.09 * k, 1.735 + 0.022 * k, 1.05), (90, 0, -16), p["white"], 20)
    # lamps and ceiling
    box((9, 8, 0.15), (0, -1.0, 3.22), mat=surf("cbceil", "#5d7f86", 0.7, dirt=0.2, var=0.05), bevel=0)
    for k in range(9):
        box((9, 0.03, 0.03), (0, -4.5 + k * 0.9, 3.13), mat=fr, bevel=0)
    for x, y in ((-1.02, 1.05), (1.02, 1.05), (-1.9, -0.6), (1.9, -0.6)):
        rod((x, y, 3.14), (x, y, 2.80), 0.012, p["black"], 10)
        cyl(0.055, 0.10, (x, y, 2.80), mat=p["brass"], n=28, r2=0.045, bevel=0.006)
        cyl(0.21, 0.15, (x, y, 2.69), mat=surf("cbshade", "#e2703a", 0.3, coat=0.6, dirt=0.1, var=0.04), n=40, r2=0.06, bevel=0.006, cap=False)
        ball(0.070, (x, y, 2.645), glow("cbbulb", "#ffd9a0", 26), seg=20)
        point((x, y, 2.52), 26, "#ffc27c", 0.07)
    return p


def desk_things():
    """Mugs, a pencil pot and a stapler on the tower desk; rendered on their own so they can hop."""
    p = PR.P()
    for i, (x, y, c) in enumerate(((-0.95, 1.62, "redm"), (0.62, 1.86, "teal"), (-0.52, 1.92, "yel"))):
        z = 0.955
        m = p[c]
        n = 40
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        R_ = [np.stack([x + r * np.cos(th), y + r * np.sin(th), np.full(n, z + h)], -1) for h, r in ((0, 0.0), (0, 0.052), (0.01, 0.058), (0.12, 0.060), (0.126, 0.056), (0.12, 0.052), (0.10, 0.051), (0.10, 0.0))]
        rows_mesh(R_, "mug", [m, surf("coffee", "#2a1208", 0.15, dirt=0, var=0)], lambda i_, j: 1 if i_ == 6 else 0, smooth=50)
        a = 0.4 + 1.9 * i
        tube([(x + 0.055 * math.cos(a), y + 0.055 * math.sin(a), z + 0.10), (x + 0.105 * math.cos(a), y + 0.105 * math.sin(a), z + 0.085), (x + 0.10 * math.cos(a), y + 0.10 * math.sin(a), z + 0.04), (x + 0.056 * math.cos(a), y + 0.056 * math.sin(a), z + 0.025)], 0.010, m)
    x, y, z = 0.95, 1.55, 0.95
    cyl(0.045, 0.12, (x, y, z + 0.06), mat=p["org"], n=28, bevel=0.006)
    for k in range(5):
        a = k * 1.3
        rod((x + 0.015 * math.cos(a), y + 0.015 * math.sin(a), z + 0.05), (x + 0.045 * math.cos(a), y + 0.045 * math.sin(a), z + 0.21 + 0.02 * (k % 3)), 0.006, p[("yel", "redm", "blue", "teal", "white")[k]], 8)


def tower_outside():
    """What the cab looks out on: the runway set far below, with the red jet screaming."""
    bpy_objs = set(o.name for o in bpy.data.objects)
    R.build(jets=(True, True), signs=False, cars=True)


def tower_lights():
    sk = R.sky_png()
    R.world_tex(sk, 1.0)
    sun(Vector((-0.55, -0.80, -0.235)), 7.5, "#ffb46a", 0.6)
    nog(area((-1.6, -3.6, 2.6), (0, 1, 1.4), (2.2, 1.6), 75, "#ffdcb4")); nog(area((2.6, -2.8, 2.4), (0, 1, 1.2), (1.2, 1.8), 32, "#a9d8ff"))
