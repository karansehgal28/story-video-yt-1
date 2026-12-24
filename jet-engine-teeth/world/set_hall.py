"""Set A: the jet-engine factory. Camera usually looks along +y, sun comes in through the left windows."""
import math
import random
import sys

sys.path.insert(0, "/home/claude/jet/world")
import bpy
import numpy as np
import engine3d as E
import props3d as PR
from kit3d import *

W, Y0, Y1 = 12.0, -16.0, 46.0
SUN = Vector((0.80, -0.42, -0.42)).normalized()
WIN = [(-9.0 + 6.0 * k, 1.95, 2.6, 9.4) for k in range(10)]   # y centre, half width, z0, z1 on the left wall x=-W


def window_wall(p, glassmat):
    """Left wall: brick-teal piers with tall factory windows."""
    wall = surf("wallL", "#1c6470", 0.6, dirt=0.35, var=0.09, bump="plaster_n", bstr=0.35, bscale=0.4, drips=0.35, scale=0.18)
    cream = surf("cream", "#e9d9b6", 0.62, dirt=0.28, var=0.07, bump="plaster_n", bstr=0.35, bscale=0.4, drips=0.30, scale=0.18)
    fr = surf("winframe", "#0b3a44", 0.45, dirt=0.25, var=0.05)
    edges = [Y0] + [v for (c, hw, a, b) in WIN for v in (c - hw, c + hw)] + [Y1]
    th = 0.36
    for i in range(0, len(edges), 2):
        a, b = edges[i], edges[i + 1]
        if b - a > 0.02:
            box((th, b - a, 13.0), (-W - th / 2, (a + b) / 2, 6.5), mat=cream, bevel=0.0)
            box((0.05, b - a, 2.0), (-W + 0.025, (a + b) / 2, 1.0), mat=wall, bevel=0.0)
    for (c, hw, z0, z1) in WIN:
        box((th, 2 * hw, z0), (-W - th / 2, c, z0 / 2), mat=cream, bevel=0)
        box((0.05, 2 * hw, 2.0), (-W + 0.025, c, 1.0), mat=wall, bevel=0)
        box((th, 2 * hw, 13.0 - z1), (-W - th / 2, c, (13.0 + z1) / 2), mat=cream, bevel=0)
        box((th + 0.16, 2 * hw + 0.24, 0.12), (-W - th / 2 + 0.06, c, z0 - 0.02), mat=fr, bevel=0.01)
        # steel glazing bars
        x = -W - 0.20
        for k in range(5):
            y = c - hw + 2 * hw * k / 4
            box((0.09, 0.075 if k in (0, 4) else 0.045, z1 - z0), (x, y, (z0 + z1) / 2), mat=fr, bevel=0)
        for k in range(8):
            z = z0 + (z1 - z0) * k / 7
            box((0.09, 2 * hw, 0.10 if k in (0, 7, 5) else 0.045), (x, c, z), mat=fr, bevel=0)
    # what you see through the glass: glowing sky (camera and reflections only)
    o = mesh("sky", [(-W - 0.9, Y0, 1.5), (-W - 0.9, Y1, 1.5), (-W - 0.9, Y1, 10.5), (-W - 0.9, Y0, 10.5)], [(0, 1, 2, 3)], glassmat, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for a in ("visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
        setattr(o, a, False)
    return cream, wall


def sky_mat(name, lo, hi, s0, s1, axis=2, a=1.5, b=10.5):
    if name in __import__("kit3d")._mat:
        return __import__("kit3d")._mat[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = Nodes(m.node_tree)
    N.n.clear()
    g = N.add("ShaderNodeNewGeometry").outputs[0]
    sp = N.add("ShaderNodeSeparateXYZ")
    N.link(g, sp.inputs[0])
    t = N.ramp(sp.outputs[axis], a, b)
    e = N.add("ShaderNodeEmission")
    N.link(N.mixc(t, lin(lo), lin(hi)), e.inputs[0])
    N.link(N.math("MULTIPLY_ADD", t, s1 - s0, s0), e.inputs[1])
    o = N.add("ShaderNodeOutputMaterial")
    N.link(e.outputs[0], o.inputs[0])
    __import__("kit3d")._mat[name] = m
    return m


def floor(p):
    m = bpy.data.materials.new("floor")
    m.use_nodes = True
    N = Nodes(m.node_tree)
    b = N.n["Principled BSDF"]
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    a = N.tex("concrete_a", co, 0.16, box=False)
    g = N.tex("grunge", co, 0.11, box=False)
    g2 = N.tex("grunge", co, 0.37, box=False, offset=(0.4, 0.2, 0))
    s = N.tex("scratch", co, 0.45, box=False)
    sp = N.add("ShaderNodeSeparateXYZ")
    N.link(co, sp.inputs[0])
    ax = N.math("ABSOLUTE", sp.outputs[0])
    aisle = N.ramp(ax, 3.55, 3.50)
    base = N.mixc(aisle, lin("#2c6e74"), lin("#b9a88c"))
    cc = N.add("ShaderNodeCombineColor")
    v = N.math("MULTIPLY_ADD", N.math("SUBTRACT", a, 0.60), 3.2, 1.0)
    for i in range(3):
        N.link(v, cc.inputs[i])
    c = N.mixc(1.0, base, cc.outputs[0], "MULTIPLY")
    c = N.mixc(N.math("MULTIPLY", g, 0.42), c, lin("#3a3029"))
    c = N.mixc(N.math("MULTIPLY", s, 0.25), c, lin("#e6dcc8"))
    N.link(c, b.inputs["Base Color"])
    r = N.math("ADD", N.math("MULTIPLY", g2, 0.22), N.math("MULTIPLY_ADD", a, 0.25, 0.06))
    N.link(r, b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.10
    nm = N.add("ShaderNodeNormalMap")
    nm.inputs[0].default_value = 0.12
    N.link(N.tex("concrete_n", co, 0.3, box=False), nm.inputs[1])
    N.link(nm.outputs[0], b.inputs["Normal"])
    mesh("floor", [(-W, Y0, 0), (W, Y0, 0), (W, Y1, 0), (-W, Y1, 0)], [(0, 1, 2, 3)], m)
    line = surf("floorline", "#f0b01e", 0.35, dirt=0.55, var=0.08, coat=0.2, scratch=0.6)
    wl = surf("floorwhite", "#efe7d6", 0.4, dirt=0.55, var=0.08, coat=0.2, scratch=0.6)
    for sx in (-1, 1):
        box((0.12, Y1 - Y0, 0.004), (sx * 3.5, (Y0 + Y1) / 2, 0.002), mat=line, bevel=0)
        for k in range(9):
            y = -1.5 + 7.0 * k - 3.5
            box((W - 3.6, 0.09, 0.004), (sx * (W + 3.6) / 2, y, 0.002), mat=line, bevel=0)
    # expansion joints
    j = surf("joint", "#2b2622", 0.9, dirt=0, var=0)
    for k in range(10):
        box((2 * W, 0.018, 0.003), (0, -13 + 6.0 * k, 0.0016), mat=j, bevel=0)
    return line, wl


def shell(p, cream, wall):
    """Right wall, far wall, back wall, roof, columns, crane rails."""
    roof = surf("roof", "#27505a", 0.6, dirt=0.35, var=0.08, scale=0.15)
    # right wall
    box((0.3, Y1 - Y0, 13), (W + 0.15, (Y0 + Y1) / 2, 6.5), mat=cream, bevel=0)
    box((0.05, Y1 - Y0, 2.4), (W - 0.025, (Y0 + Y1) / 2, 1.2), mat=wall, bevel=0)
    st = surf("stripe", "#f0b01e", 0.45, dirt=0.3, var=0.05)
    box((0.06, Y1 - Y0, 0.12), (W - 0.03, (Y0 + Y1) / 2, 2.44), mat=st, bevel=0)
    box((0.06, Y1 - Y0, 0.12), (-W + 0.03, (Y0 + Y1) / 2, 2.04), mat=st, bevel=0)
    # small high windows on the right, bluish
    rs = sky_mat("skyR", "#a9c9e6", "#8fb7e0", 1.6, 2.2)
    fr = surf("winframe", "#0b3a44", 0.45, dirt=0.25, var=0.05)
    for k in range(10):
        y = -9 + 6 * k
        o = quad(3.4, 1.9, (W - 0.02, y, 7.9), (0, 0, -90), rs)
        for a in ("visible_diffuse", "visible_shadow"):
            setattr(o, a, False)
        for q in range(5):
            box((0.06, 0.05, 1.9), (W - 0.04, y - 1.7 + 3.4 * q / 4, 7.9), mat=fr, bevel=0)
        for q in range(4):
            box((0.06, 3.4, 0.05), (W - 0.04, y, 6.95 + 1.9 * q / 3), mat=fr, bevel=0)
    # far wall with giant glazed hangar doors
    box((2 * W, 0.3, 13), (0, Y1 + 1.4, 6.5), mat=cream, bevel=0)
    fs = sky_mat("skyF", "#ffd9a0", "#bfe0ee", 5.0, 3.4, a=0.5, b=9.5)
    o = quad(16.4, 9.0, (0, Y1 + 1.2, 4.8), (0, 0, 0), fs)
    for a in ("visible_shadow",):
        setattr(o, a, False)
    for k in range(13):
        big = k % 3 == 0
        box((0.30 if big else 0.10, 0.14, 9.2), (-8.2 + 16.4 * k / 12, Y1 + 1.0, 4.7), mat=fr, bevel=0)
    for k in range(9):
        box((16.6, 0.12, 0.34 if k in (0, 8) else 0.09), (0, Y1 + 1.0, 0.3 + 9.0 * k / 8), mat=fr, bevel=0)
    box((17.4, 0.4, 0.5), (0, Y1 + 0.9, 9.6), mat=p["yel"], bevel=0.02)
    # back wall behind the camera (keeps reflections interior)
    box((2 * W, 0.3, 13), (0, Y0 - 0.15, 6.5), mat=cream, bevel=0)
    # roof: two slopes with ribs and skylight strips
    for sx in (-1, 1):
        V = [(0, Y0, 13.2), (sx * W, Y0, 12.2), (sx * W, Y1 + 1.5, 12.2), (0, Y1 + 1.5, 13.2)]
        mesh("roof", V, [(0, 1, 2, 3)], roof)
        for k in range(32):
            y = Y0 + 1 + k * 1.95
            beam((0, y, 13.12), (sx * W, y, 12.12), 0.08, 0.10, roof, 0)
    sl = sky_mat("skyS", "#cfe6f2", "#cfe6f2", 2.6, 2.6)
    for sx in (-1, 1):
        for k in range(5):
            y = -7 + 12 * k
            a = math.degrees(math.atan2(1.0, W))
            o = box((3.2, 2.6, 0.02), (sx * 5.0, y, 13.2 - 5.0 / 12.0 - 0.06), (0, sx * a, 0), sl, 0)
            for at in ("visible_shadow", "visible_diffuse"):
                setattr(o, at, False)
    # columns, rails, trusses
    colm = p["dteal"]
    for k in range(11):
        y = -12 + 6 * k
        if y > Y1:
            break
        for sx in (-1, 1):
            ibeam((sx * (W - 0.30), y, 0), (sx * (W - 0.30), y, 11.4), 0.36, 0.42, colm, 0.035, roll=90)
            box((0.62, 0.62, 0.05), (sx * (W - 0.32), y, 0.025), mat=colm, bevel=0.006)
            box((0.70, 0.40, 0.40), (sx * (W - 0.60), y, 9.55), mat=colm, bevel=0.01)
            hz = picture("hazard", "hazard.png", 0.5, wear=0.35)
            quad(0.9, 0.36, (sx * (W - 0.30), y - 0.215, 0.9), (0, 90, 0), hz)
    for sx in (-1, 1):
        ibeam((sx * (W - 0.75), Y0, 9.95), (sx * (W - 0.75), Y1, 9.95), 0.30, 0.46, p["yel"], 0.035)
    t = PR.truss(2 * W - 0.4, 1.7)
    for k in range(11):
        t.put((0, -12 + 6 * k, 11.1))


def dress(p, hero_bay=True, seed=5):
    """Furniture along the walls and down the hall."""
    r = random.Random(seed)
    lamp = PR.pendant()
    for k in range(8):
        for sx in (-4.2, 4.2):
            lamp.put((sx, -6 + 6.0 * k + 3, 6.6))
    cw = PR.catwalk(6.0, 1.5)
    for k in range(9):
        cw.put((W - 0.95, -9 + 6 * k, 4.35), (0, 0, -90))
        for y in (-11.8 + 6 * k,):
            beam((W - 1.6, y, 4.2), (W - 0.45, y, 3.2), 0.08, 0.08, p["dteal"], 0)
    ch = {c: PR.tool_chest(c) for c in ("redm", "blue", "teal")}
    b1, b2 = PR.bench(2.6, True, 1), PR.bench(2.2, True, 7)
    dr = {c: PR.drum(c) for c in ("blue", "redm", "yel", "teal")}
    cr = PR.crate()
    gas = PR.gas_bottles()
    lk = PR.locker(4, "teal")
    sh = PR.shelf()
    cone = PR.cone()
    ex = PR.extinguisher()
    # right wall furniture (faces -x)
    for k, y in enumerate(range(-10, 44, 6)):
        q = k % 4
        if q == 0:
            b1.put((W - 0.75, y + 0.2, 0), (0, 0, -90)); ch["redm"].put((W - 0.8, y + 2.3, 0), (0, 0, -90))
        elif q == 1:
            lk.put((W - 0.6, y, 0), (0, 0, -90)); gas.put((W - 0.9, y + 1.8, 0), (0, 0, -80)); dr["blue"].put((W - 0.9, y - 1.7, 0))
        elif q == 2:
            sh.put((W - 0.7, y, 0), (0, 0, -90)); cr.put((W - 1.0, y + 2.0, 0), (0, 0, 12)); cr.put((W - 0.95, y + 2.0, 0.62), (0, 0, -8), 0.8)
        else:
            b2.put((W - 0.75, y, 0), (0, 0, -90)); dr["yel"].put((W - 0.8, y + 1.9, 0)); dr["redm"].put((W - 1.4, y + 2.1, 0))
        ex.put((W - 0.18, y + 2.75, 1.1), (0, 0, -90))
    # left wall furniture (faces +x)
    for k, y in enumerate(range(-9, 44, 6)):
        q = (k + 2) % 4
        if q == 0:
            b2.put((-W + 0.75, y, 0), (0, 0, 90)); ch["blue"].put((-W + 0.8, y + 2.2, 0), (0, 0, 90))
        elif q == 1:
            for i in range(4):
                dr[["blue", "teal", "redm", "yel"][i]].put((-W + 0.8 + 0.62 * (i % 2), y - 0.9 + 0.64 * (i // 2) + 0.1 * (i % 2), 0), (0, 0, 40 * i))
            cr.put((-W + 0.9, y + 1.5, 0), (0, 0, 84))
        elif q == 2:
            b1.put((-W + 0.75, y, 0), (0, 0, 90)); ch["redm"].put((-W + 0.8, y - 2.2, 0), (0, 0, 90))
        else:
            cr.put((-W + 1.0, y, 0), (0, 0, 92)); cr.put((-W + 1.0, y + 0.95, 0), (0, 0, 88)); cr.put((-W + 1.0, y + 0.45, 0.62), (0, 0, 95)); gas.put((-W + 0.9, y + 2.2, 0), (0, 0, 85))
    # pipes along the right wall
    pp = PR.pipes(Y1 - Y0 - 1)
    pp.put((W - 0.22, (Y0 + Y1) / 2, 3.15), (0, 0, 180))
    v = PR.valve()
    for y in (-5, 8, 20):
        v.put((W - 0.42, y, 3.15), (0, 0, -90))
    # signs
    for i, (y, z) in enumerate(((-4.5, 5.9), (1.5, 5.9), (7.5, 5.9), (13.5, 5.9))):
        quad(1.75, 0.75, (W - 0.03, y, z), (0, 0, -90), picture(f"bay{i + 1}", f"bay{i + 1}.png", 0.5, wear=0.2))
    pos = picture("poster", "poster.png", 0.55, wear=0.10)
    saf = picture("safety", "safety.png", 0.5, wear=0.15)
    return pos, saf


def banner(p, y=17.0, z=9.25, w=13.0):
    h = w * 760 / 3000
    m = picture("banner", "banner.png", 0.85, wear=0.06)
    o = quad(w, h, (0, y, z), (0, 0, 0), m, nx=60, ny=16, warp=lambda u, v: 0.10 * math.sin(u * 21) * (1 - v) + 0.05 * math.sin(u * 47 + 1) * (1 - v))
    rod((-w / 2 - 0.2, y, z + h / 2), (w / 2 + 0.2, y, z + h / 2), 0.04, p["steel"])
    for sx in (-1, 1):
        rod((sx * w / 2, y, z + h / 2), (sx * w / 2, y, 11.2), 0.012, p["black"], 6)
    return o


def lights(sun_e=16.0, fill=1.0, warm=1.0, front=1.0, pend=1.0, cards=1.0):
    sun(SUN, sun_e, "#ffcd84", 0.28)
    # sky light entering through each window (cool), aimed down into the hall
    for (c, hw, z0, z1) in WIN:
        o = area((-W + 0.15, c, (z0 + z1) / 2), (0, c - 0.5, 2.0), (2 * hw, z1 - z0), 260 * fill, "#bfe0ff", "winfill")
        o.visible_glossy = False
    # big glow from the hangar doors
    o = area((0, Y1 + 0.6, 5.0), (0, 0, 2), (15, 8), 2600 * fill, "#ffe2b4", "door")
    o.visible_glossy = False
    # soft lens-side fill so fronts never go black
    o = area((3.5, Y0 + 1.5, 8.5), (0, 6, 1.0), (9, 5), 900 * front, "#ffe9cf", "front")
    o.visible_glossy = False
    # right bounce
    o = area((W - 0.4, 2, 6.2), (0, 2, 1.0), (16, 3), 420 * front, "#ffc58a", "bounce")
    o.visible_glossy = False
    # photographer's cards: only polished metal and the glossy floor see them
    for i, (loc, tgt, sz, c, st) in enumerate((((-7.5, Y0 + 0.4, 5.5), (0, 2, 2.2), (5, 9), "#ffe3bf", 3.2 * cards), ((8.5, Y0 + 0.4, 5.0), (0, 2, 2.2), (4, 8), "#cfe6ff", 2.2 * cards),
                                             ((0, Y0 + 2.0, 11.6), (0, 2, 2.2), (14, 3), "#fff4e2", 2.4 * cards))):
        o = quad(sz[0], sz[1], loc, (0, 0, 0), glow(f"card{i}", c, st), name="card")
        aim(o, loc, tgt)
        o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(-90), 3, "X")).to_euler()
        for a in ("visible_camera", "visible_diffuse", "visible_shadow", "visible_transmission", "visible_volume_scatter"):
            setattr(o, a, False)
    for k in range(8):
        for sx in (-4.2, 4.2):
            point((sx, -3 + 6.0 * k, 6.45), 75 * pend, "#ffbf73", 0.12)
    # dim ambient so corners keep colour
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = lin("#4b7f96")
    bg.inputs[1].default_value = 0.10


def build(hero=True, hero_pos=(0, 1.6), hero_rot=0.0, rows=True, ban=True, engines=5, **kw):
    p = PR.P()
    gl = sky_mat("skyL", "#ffcf8e", "#fff0cf", 6.0, 9.0)
    cream, wall = window_wall(p, gl)
    line, wl = floor(p)
    shell(p, cream, wall)
    dress(p)
    lt = picture("logoT", "logo_teal.png", 0.35, alpha=True)
    lo = picture("logoO", "logo_org.png", 0.35, alpha=True)
    out = {}
    if rows:
        eng = E.full_engine(False, "band", name="smooth", logo=[(14, 33, 0.55, 2.15, lo, False), (166, 147, 0.55, 2.15, lo, True)], glowc="#ffc9a0", glows=0.9)
        r = random.Random(3)
        for k in range(engines):
            for sx in (-1, 1):
                eng.put((sx * 7.0, 5.5 + 7.0 * k, 0), (0, 0, sx * -14 + r.uniform(-3, 3)))
        out["smooth"] = eng
    if hero:
        he = E.full_engine(True, "teal", name="hero", logo=[(14, 33, 0.55, 2.15, lt, False), (166, 147, 0.55, 2.15, lt, True)])
        he.put((hero_pos[0], hero_pos[1], 0), (0, 0, hero_rot))
        out["hero"] = he
    if ban:
        banner(p)
    cr = PR.crane(2 * W - 1.5, 2.0, 2.2)
    cr.put((0, 26, 10.2))
    return out, p
