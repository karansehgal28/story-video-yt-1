"""Set I: dawn runway. Two test jets side by side, noses toward the sunrise (+y); wet tarmac mirrors the sky."""
import math
import random
import sys

sys.path.insert(0, "/home/claude/jet/world")
import bpy
import numpy as np
import engine3d as E
import jet3d as J
import props3d as PR
from kit3d import *

SUN = Vector((-0.55, -0.80, -0.235)).normalized()      # light travels toward the camera, from the horizon ahead and to the right
JB, JY = 46.0, 54.0                                  # position of the smooth-engine jet (echelon, so both fit an upright frame)


def sky_png(path="/home/claude/jet/tex/gen/dawn.png", W=4096, H=2048, seed=5):
    """Equirect sunrise: warm horizon, teal-blue zenith, streaky lit clouds. Returns the path."""
    if os.path.exists(path.replace(".png", ".hdr")):
        return path.replace(".png", ".hdr")
    import cv2
    r = np.random.default_rng(seed)
    v = (np.arange(H) + 0.5) / H
    el = (0.5 - v) * math.pi
    u = (np.arange(W) + 0.5) / W
    az = (u - 0.5) * 2 * math.pi
    AZ, EL = np.meshgrid(az, el)
    AZ, EL = AZ.astype(np.float32), EL.astype(np.float32)
    D = np.stack([np.cos(EL) * np.sin(AZ), np.cos(EL) * np.cos(AZ), np.sin(EL)], -1)     # az 0 = +y
    s = -np.array(SUN)
    cs = np.clip(D @ s.astype(np.float32), -1, 1)
    up = np.clip(EL / (math.pi / 2), 0, 1)
    def L(h, k=1.0):
        return np.array(lin(h, k)[:3], np.float32)
    stops = [(0.0, L("#ff9a4e", 1.30)), (0.045, L("#ffab66", 1.12)), (0.11, L("#ffc795", 0.92)), (0.20, L("#c9cfd2", 0.74)), (0.33, L("#7fb0d4", 0.62)), (0.55, L("#3f7fbb", 0.47)), (1.0, L("#214f8d", 0.34))]
    sky = np.zeros((H, W, 3), np.float32)
    xs = [q[0] for q in stops]
    for c in range(3):
        sky[..., c] = np.interp(up, xs, [q[1][c] for q in stops])
    glow_ = np.exp((cs - 1) * 9)[..., None] * L("#ff9a4a", 1.6) + np.exp((cs - 1) * 60)[..., None] * L("#ffd08a", 3.2) + np.exp((cs - 1) * 700)[..., None] * L("#fff0c8", 14.0)
    away = (0.55 + 0.45 * np.clip(cs * 0.5 + 0.5, 0, 1))[..., None]
    sky = sky * away + glow_ * np.clip(1 - up * 1.4, 0, 1)[..., None]
    # clouds: fbm in a flattened dome projection so streaks converge toward the horizon
    k = 1.0 / (np.maximum(D[..., 2], 0.0) + 0.10)
    X, Y = D[..., 0] * k, D[..., 1] * k
    def noise(X, Y, f, n):
        G = r.random((n, n)).astype(np.float32)
        x, y = (X * f) % n, (Y * f) % n
        G = np.pad(G, ((0, 2), (0, 2)), mode="wrap")
        return cv2.remap(G, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC)
    n = np.zeros((H, W), np.float32); a = 0.5; f = 0.9
    for o in range(6):
        n += a * noise(X * 0.55 + 0.3 * o, Y * 1.5, f, 64); a *= 0.52; f *= 2.03
    m = np.clip((n - 0.50) / 0.20, 0, 1); m = m * m * (3 - 2 * m)
    m *= np.clip((EL - 0.015) / 0.06, 0, 1) * np.clip(1.25 - up * 0.9, 0, 1)
    n2 = np.clip((n - 0.58) / 0.22, 0, 1)
    lit = L("#ffb882", 1.55) * (0.55 + 1.1 * np.exp((cs - 1) * 2.0))[..., None] + np.exp((cs - 1) * 14)[..., None] * L("#ffd9a0", 2.2)
    sh = L("#7f86a6", 0.60) * np.ones_like(sky)
    cl = lit * (1 - 0.62 * n2[..., None]) + sh * 0.62 * n2[..., None]
    sky = sky * (1 - 0.80 * m[..., None]) + cl * 0.80 * m[..., None]
    # below the horizon: far haze
    gnd = L("#7d7f86", 0.42)
    b = np.clip(-EL / 0.03, 0, 1)[..., None]
    sky = sky * (1 - b) + gnd * b
    p = path.replace(".png", ".hdr")
    cv2.imwrite(p, sky[..., ::-1].astype(np.float32))
    return p


def world_tex(p, strength=1.0):
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    N = Nodes(w.node_tree)
    N.n.clear()
    co = N.add("ShaderNodeTexCoord").outputs["Generated"]
    mp = N.add("ShaderNodeMapping")
    N.link(co, mp.inputs[0])
    mp.inputs[2].default_value = (0, 0, math.radians(-90))       # az 0 of our map sits at +y
    im = bpy.data.images.load(p)
    t = N.add("ShaderNodeTexEnvironment", image=im)
    N.link(mp.outputs[0], t.inputs[0])
    bg = N.add("ShaderNodeBackground")
    N.link(t.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength
    o = N.add("ShaderNodeOutputWorld")
    N.link(bg.outputs[0], o.inputs[0])
    w.cycles.sampling_method = "MANUAL"
    w.cycles.sample_map_resolution = 1024
    return w


def tarmac():
    m = bpy.data.materials.new("tarmac")
    m.use_nodes = True
    N = Nodes(m.node_tree)
    b = N.n["Principled BSDF"]
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    a = N.tex("asphalt_a", co, 0.22, box=False)
    g = N.tex("grunge", co, 0.035, box=False)
    pud = N.tex("asphalt_r", co, 0.045, box=False)
    pud2 = N.tex("grunge", co, 0.09, box=False, offset=(0.3, 0.1, 0))
    c = N.mixc(N.math("MULTIPLY", g, 0.55), a, lin("#3a3d44"))
    c = N.mixc(1.0, c, (0.62, 0.62, 0.66, 1), "MULTIPLY")
    wet = N.ramp(N.math("ADD", N.math("MULTIPLY", N.math("SUBTRACT", 1.0, pud), 0.75), N.math("MULTIPLY", pud2, 0.35)), 0.44, 0.58)
    c = N.mixc(N.math("MULTIPLY", wet, 0.55), c, (0.012, 0.013, 0.017, 1))
    N.link(c, b.inputs["Base Color"])
    r = N.math("SUBTRACT", 0.46, N.math("MULTIPLY", wet, 0.42))
    N.link(r, b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.0
    nm = N.add("ShaderNodeNormalMap")
    N.link(N.math("MULTIPLY", N.math("SUBTRACT", 1.0, wet), 0.35), nm.inputs[0])
    N.link(N.tex("asphalt_n", co, 0.55, box=False), nm.inputs[1])
    N.link(nm.outputs[0], b.inputs["Normal"])
    return m


def grass():
    m = bpy.data.materials.new("grass")
    m.use_nodes = True
    N = Nodes(m.node_tree)
    b = N.n["Principled BSDF"]
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    g = N.tex("grass_v", co, 0.35, box=False)
    g2 = N.tex("grunge", co, 0.02, box=False)
    c = N.mixc(g, lin("#33501f"), lin("#8fa640"))
    c = N.mixc(N.math("MULTIPLY", g2, 0.5), c, lin("#a89a4a"))
    N.link(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Sheen Weight"].default_value = 0.3
    return m


def tower(p, x=-34.0, y=30.0, h=21.0):
    """Control tower with a glazed cab and a balcony."""
    conc = surf("twconc", "#e4dccb", 0.6, dirt=0.25, var=0.06, bump="plaster_n", bstr=0.3, drips=0.3)
    tl = p["dteal"]
    cyl(3.0, h, (x, y, h / 2), mat=conc, n=40, r2=2.5)
    for k in range(5):
        cyl(3.03 - k * 0.1, 0.35, (x, y, 3 + k * 4.0), mat=surf("twband", "#d23a1e", 0.5, dirt=0.2), n=40)
    cyl(5.6, 0.45, (x, y, h + 0.2), mat=tl, n=40, bevel=0.05)
    cyl(4.6, 0.9, (x, y, h - 0.4), mat=conc, n=40, r2=5.4)
    n = 12
    gl = surf("twglass", "#5f9fb5", 0.05, metal=0.0, dirt=0, var=0, coat=1.0, emit="#ffd9a0", estr=0.55)
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        r0, r1 = 4.2, 4.9
        P0 = [(x + r0 * math.cos(a0), y + r0 * math.sin(a0), h + 1.35), (x + r0 * math.cos(a1), y + r0 * math.sin(a1), h + 1.35),
              (x + r1 * math.cos(a1), y + r1 * math.sin(a1), h + 4.2), (x + r1 * math.cos(a0), y + r1 * math.sin(a0), h + 4.2)]
        mesh("pane", P0, [(0, 1, 2, 3)], gl)
        beam(P0[0], P0[3], 0.14, 0.14, tl, 0.01)
        beam(P0[0], P0[1], 0.16, 0.16, tl, 0.01)
        # wall under the glass
        mesh("sill", [(x + 4.2 * math.cos(a0), y + 4.2 * math.sin(a0), h + 0.4), (x + 4.2 * math.cos(a1), y + 4.2 * math.sin(a1), h + 0.4), P0[1], P0[0]], [(0, 1, 2, 3)], conc)
        # balcony rail
        b0, b1 = (x + 5.5 * math.cos(a0), y + 5.5 * math.sin(a0)), (x + 5.5 * math.cos(a1), y + 5.5 * math.sin(a1))
        rod((*b0, h + 0.4), (*b0, h + 1.4), 0.04, p["yel"]); rod((*b0, h + 1.4), (*b1, h + 1.4), 0.04, p["yel"]); rod((*b0, h + 0.9), (*b1, h + 0.9), 0.03, p["yel"])
    cyl(5.4, 0.5, (x, y, h + 4.45), mat=tl, n=40, r2=5.0, bevel=0.05)
    cyl(2.0, 0.6, (x, y, h + 4.95), mat=conc, n=32)
    rod((x, y, h + 5), (x, y, h + 9.5), 0.06, p["steel"]); rod((x + 1, y, h + 5), (x + 1, y, h + 7.5), 0.04, p["steel"])
    ball(0.18, (x, y, h + 9.6), glow("beacon", "#ff3a2a", 30))
    box((1.8, 0.25, 0.9), (x - 0.6, y, h + 6.6), (0, 0, 25), p["redm"], 0.08)


def hangar(p, x, y, w=34, d=26, h=13, rot=0, col="#2a7d8b", mark=True):
    bag = Bag("hangar", link=False)
    m = surf("hg" + col, col, 0.55, dirt=0.28, var=0.06, drips=0.3)
    roof = surf("hgroof", "#c9ced2", 0.4, metal=0.6, dirt=0.3, var=0.05)
    dk = surf("hgdark", "#12181d", 0.7, dirt=0.1)
    with bag:
        n = 18
        th = np.linspace(0, math.pi, n)
        arc = [(w / 2 * math.cos(t), h * 0.55 + h * 0.45 * math.sin(t)) for t in th]
        prof = [(w / 2, 0)] + arc + [(-w / 2, 0)]
        k = len(prof)
        V = [(a, -d / 2, b) for a, b in prof] + [(a, d / 2, b) for a, b in prof]
        F = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]
        mesh("shell", V, F, mats=[m, roof], mi=[0 if i in (0, k - 2) else 1 for i in range(k - 1)], smooth=40)
        mesh("front", [(a, -d / 2, b) for a, b in prof], [tuple(range(k))], m)
        mesh("back", [(a, d / 2, b) for a, b in prof], [tuple(range(k))[::-1]], m)
        box((w * 0.80, 0.3, h * 0.62), (0, -d / 2 - 0.05, h * 0.31), mat=dk, bevel=0)
        for i in range(9):
            box((w * 0.80 / 9 - 0.12, 0.25, h * 0.60), (-w * 0.4 + w * 0.8 / 9 * (i + 0.5), -d / 2 - 0.25 - 0.18 * (i % 2), h * 0.30), mat=surf("hgdoor", "#dfe3e4", 0.5, dirt=0.3, var=0.05, drips=0.4), bevel=0.03)
        if mark:
            quad(16, 16 * 500 / 1400, (0, -d / 2 - 0.12, h * 0.79), (0, 0, 0), picture("wallmk", "wallmark.png", 0.5, alpha=True))
        for i in range(5):
            box((0.5, 0.4, 0.3), (-w * 0.4 + i * w * 0.2, -d / 2 - 0.5, h * 0.655), mat=glow("flood", "#ffd9a0", 14), bevel=0.02)
    return bag.put((x, y, 0), (0, 0, rot))


def build(jets=(True, True), signs=True, eng_glow=None, cars=True, sign_xy=(-4.9, -21.0), tw=True):
    p = PR.P()
    M = E.mats()
    mesh("ground", [(-900, -300, -0.03), (900, -300, -0.03), (900, 1500, -0.03), (-900, 1500, -0.03)], [(0, 1, 2, 3)], grass())
    mesh("tarmac", [(-32, -120, 0), (96, -120, 0), (96, 900, 0), (-32, 900, 0)], [(0, 1, 2, 3)], tarmac())
    ln = surf("rwline", "#efe9da", 0.55, dirt=0.55, var=0.10, scratch=0.7)
    yl = surf("rwyel", "#f0b01e", 0.55, dirt=0.5, var=0.10, scratch=0.7)
    for cx in (0.0, JB):
        for k in range(26):
            box((0.9, 18, 0.006), (cx, 38 + 34 * k, 0.003), mat=ln, bevel=0)
        for q in range(-5, 6):
            if q:
                box((1.5, 22, 0.006), (cx + q * 2.7, 52, 0.003), mat=ln, bevel=0)
        box((0.35, 90, 0.006), (cx, -40, 0.003), mat=yl, bevel=0)
    for x in (-21.5, 21.5, JB - 21.5, JB + 21.5):
        box((0.7, 1000, 0.006), (x, 380, 0.003), mat=ln, bevel=0)
    # edge lights glowing down the strip
    lb = Bag("rwlight", link=False)
    with lb:
        cyl(0.10, 0.22, (0, 0, 0.11), mat=p["yel"], n=16)
        ball(0.085, (0, 0, 0.27), glow("rwl", "#ffcf7a", 16), seg=16)
    lr = Bag("rwlight2", link=False)
    with lr:
        cyl(0.10, 0.20, (0, 0, 0.10), mat=p["yel"], n=16)
        ball(0.080, (0, 0, 0.25), glow("rwl2", "#3aa8ff", 12), seg=16)
    for k in range(40):
        for x in (-23.5, 23.5, JB + 23.5):
            lb.put((x, -40 + 18 * k, 0))
    for k in range(14):
        lr.put((-31, -60 + 14 * k, 0)); lr.put((JB + 33, -60 + 14 * k, 0))
    lo, lt = picture("logoO", "logo_org.png", 0.35, alpha=True), picture("logoT", "logo_teal.png", 0.35, alpha=True)
    if jets[0]:
        a = J.jetliner("livery_teal.png", True, "teal", [(14, 33, 0.55, 2.15, lt, False), (166, 147, 0.55, 2.15, lt, True)], name="jetA", glowc=("#9fe8ff", 2.4))
        a.put((0, 0, 0))
    if jets[1]:
        b = J.jetliner("livery_red.png", False, "band", [(14, 33, 0.55, 2.15, lo, False), (166, 147, 0.55, 2.15, lo, True)], name="jetB", glowc=("#ff8a4a", 2.6))
        b.put((JB, JY, 0))
    if tw:
        tower(p)
    hangar(p, -74, 72, rot=38); hangar(p, -106, 34, rot=52, col="#c9502e", mark=False); hangar(p, 128, 92, rot=-34, col="#2a7d8b")
    # distant hills and trees
    r = random.Random(9)
    hill = surf("hill", "#5d7a86", 0.9, dirt=0, var=0.05)
    hill2 = surf("hill2", "#7f98a8", 0.9, dirt=0, var=0.05)
    for mt, y, h, sd in ((hill, 760, 38, 1), (hill2, 1050, 85, 2)):
        xs = np.linspace(-1000, 1100, 90)
        z = [h * (0.45 + 0.30 * math.sin(x * 0.006 + sd) + 0.18 * math.sin(x * 0.017 + 2 * sd) + 0.06 * math.sin(x * 0.051)) for x in xs]
        V = [(x, y, -2) for x in xs] + [(x, y + 40, q) for x, q in zip(xs, z)]
        nn = len(xs)
        mesh("hill", V, [(i, i + 1, nn + i + 1, nn + i) for i in range(nn - 1)], mt)
    tree = Bag("tree", link=False)
    tm = surf("tree", "#3c5a32", 0.9, dirt=0.2, var=0.2)
    with tree:
        for k in range(7):
            ball(r.uniform(1.6, 2.6), (r.uniform(-1.8, 1.8), r.uniform(-1.6, 1.6), r.uniform(2.6, 5.4)), tm, seg=12)
        cyl(0.25, 2.4, (0, 0, 1.2), mat=p["wood"], n=8)
    for k in range(150):
        x = r.uniform(-420, 460)
        if -40 < x < 104:
            continue
        tree.put((x, r.uniform(120, 420), 0), (0, 0, r.uniform(0, 360)), r.uniform(0.9, 2.0))
    if signs:
        sg = Bag("sign", link=False)
        with sg:
            quad(2.5, 1.35, (0, -0.045, 1.72), (0, 0, 0), picture("tko", "takeoff.png", 0.5, wear=0.08))
            box((2.62, 0.07, 1.47), (0, 0, 1.72), mat=p["dteal"], bevel=0.015)
            for s in (-1, 1):
                cyl(0.04, 1.75, (s * 0.95, 0.06, 0.87), mat=p["steel"], n=16)
                box((0.10, 0.8, 0.05), (s * 0.95, 0.06, 0.03), mat=p["dteal"], bevel=0.01)
        sg.put((*sign_xy, 0), (0, 0, 14))
    if cars:
        # tow tractor and stairs truck for scale
        tr = Bag("tug", link=False)
        with tr:
            box((2.2, 4.6, 0.75), (0, 0, 0.78), mat=p["yel"], bevel=0.10)
            box((1.9, 1.5, 0.95), (0, 0.9, 1.55), mat=p["yel"], bevel=0.12)
            box((1.75, 0.05, 0.60), (0, 1.67, 1.66), mat=surf("carglass", "#16242e", 0.06, dirt=0, var=0, coat=1), bevel=0.02)
            box((0.05, 1.1, 0.55), (0.96, 0.9, 1.68), mat=surf("carglass", "#16242e", 0.06, dirt=0, var=0, coat=1), bevel=0.02)
            box((0.05, 1.1, 0.55), (-0.96, 0.9, 1.68), mat=surf("carglass", "#16242e", 0.06, dirt=0, var=0, coat=1), bevel=0.02)
            for x in (-0.98, 0.98):
                for y in (-1.4, 1.4):
                    cyl(0.46, 0.36, (x, y, 0.46), (0, 90, 0), p["rub"], 32, bevel=0.06)
                    cyl(0.24, 0.38, (x, y, 0.46), (0, 90, 0), p["steel"], 24, bevel=0.02)
            ball(0.10, (0, 0.6, 2.1), glow("amber", "#ffb02a", 40), seg=16)
            quad(2.0, 0.22, (0, -2.31, 0.75), (0, 0, 0), picture("hazard", "hazard.png", 0.5, wear=0.35))
        tr.put((-17.0, 17.0, 0), (0, 0, 24)); tr.put((26.5, 12.0, 0), (0, 0, -16))
        cn = PR.cone()
        for q in ((-5.2, -9.5), (5.4, -9.0), (-15, -3), (15, -3), (JB - 5.4, -9), (JB + 5.4, -9.4), (18.5, -14), (-18.5, -14)):
            cn.put((*q, 0), (0, 0, r.uniform(0, 90)), 1.5)
    return p, M


def meter_stand(p, x, y, rot=0, r=0.42, h=1.62, side=1):
    """Noise meter dial with a microphone on a stand."""
    d = PR.dial_post("dial_noise.png", "nmeter", r, h)
    d.put((x, y, 0), (0, 0, rot))
    with Bag("mic") as b:
        pass
    a = math.radians(rot)
    ox, oy = x + side * 0.66 * math.cos(a), y + side * 0.66 * math.sin(a)
    rod((ox, oy, 0), (ox, oy, 1.55), 0.022, p["black"])
    for k in range(3):
        t = a + k * 2.094
        rod((ox, oy, 0.32), (ox + 0.36 * math.cos(t), oy + 0.36 * math.sin(t), 0.02), 0.016, p["black"])
    cyl(0.055, 0.26, (ox, oy, 1.66), mat=p["steel"], n=24, bevel=0.01)
    ball(0.13, (ox, oy, 1.86), surf("windsock", "#2a2d35", 0.95, sheen=0.6, dirt=0.1), seg=28)
    tube([(ox, oy, 1.5), (ox - side * 0.18, oy, 0.9), (x + side * 0.1, y, 0.9), (x, y + 0.02, 1.15)], 0.012, p["black"])


def lights(sun_e=7.5, sky=1.0):
    p = sky_png()
    world_tex(p, sky)
    sun(SUN, sun_e, "#ffb46a", 0.6)
