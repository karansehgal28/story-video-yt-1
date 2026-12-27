"""The engineer's train: round body, 15 m beak-like nose, painted in the kingfisher's colours (blue back, orange line, cream belly)."""
import math, os, sys
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy, cv2
import numpy as np
from kit3d import *
import land
from land import ss

HW, ZT, ZB, NL, LEN = 1.69, 3.78, 0.24, 15.0, 27.0
NA = 144
PNG = "/home/claude/jet/train/tex/"


def _f(t, p, q):
    return (1 - (1 - np.clip(t, 0, 1)) ** p) ** q


def section(s):
    """Half width, top, bottom, squareness at distance s from the tip."""
    t = np.asarray(s, float) / NL
    zt = 1.02
    w = HW * _f(t, 1.75, 0.66)
    top = zt + (ZT - zt) * _f(t, 1.62, 0.90)
    bot = zt - (zt - ZB) * _f(t, 5.0, 0.60)
    n = 2.0 + 0.45 * ss(0.25, 1.0, t)
    return w, top, bot, n


def ring(s, na=NA):
    """Points around the section, starting at the bottom centre, going up the +x side."""
    w, top, bot, n = section(s)
    zc = bot + (top - bot) * 0.47
    a = np.linspace(0, 2 * math.pi, na, endpoint=False) - math.pi / 2
    c, k = np.cos(a), np.sin(a)
    nl = np.where(k < 0, n + 1.5, n)
    x = w * np.sign(c) * np.abs(c) ** (2 / nl)
    z = np.where(k > 0, zc + (top - zc) * np.abs(k) ** (2 / n), zc - (zc - bot) * np.abs(k) ** (2 / nl))
    # cockpit bubble on top
    b = 0.34 * np.exp(-((s - 8.9) / (1.55 if s < 8.9 else 2.6)) ** 2)
    up = np.clip((k - 0.45) / 0.55, 0, 1)
    z = z + b * up ** 1.3
    return x, z


def v_of_z(z, s):
    """Which part of the way around (0 bottom .. 0.5 top) a height z sits at."""
    w, top, bot, n = (float(q) for q in section(s))
    zc = bot + (top - bot) * 0.47
    if z >= zc:
        return 0.25 + math.asin(min(1, ((z - zc) / (top - zc)) ** (n / 2))) / (2 * math.pi)
    return 0.25 - math.asin(min(1, ((zc - z) / (zc - bot)) ** ((n + 1.5) / 2))) / (2 * math.pi)


BLUE, DEEP, ORG, CREAM = (18, 98, 186), (8, 52, 124), (246, 122, 22), (246, 240, 226)


def livery(front=True, W=5400, H=2600):
    """u around (0..1, bottom to bottom), v along (0 = tip). Saved once as colour + gloss pictures."""
    p = PNG + ("front.png" if front else "car.png")
    L = LEN if front else 25.0
    S = (np.arange(W) + 0.5) / W * L
    U = (np.arange(H) + 0.5) / H
    im = np.empty((H, W, 3), np.uint8)
    im[:] = CREAM
    half = np.minimum(U, 1 - U)                                      # 0 bottom .. 0.5 top
    zl = 2.02                                                       # height of the colour line on the body
    line = np.empty(W)
    for i in range(0, W, 4):
        s = S[i] if front else 20.0
        w, top, bot, n = section(s)
        z = 1.02 + (zl - 1.02) * float(_f(s / NL, 1.5, 0.80)) if front else zl
        line[i:i + 4] = v_of_z(z, s)
    HH = half[:, None]
    d = (HH - line[None])
    circ = 11.0
    dm = d * circ
    wid = 0.115 * np.clip(S / 5.0, 0.35, 1) if front else np.full(W, 0.115)
    im[dm > wid] = BLUE
    top_ = HH > 0.5 - 0.085 * np.clip(S / 9, 0.2, 1)[None] if front else np.broadcast_to(HH > 0.415, (H, W))
    im[top_] = DEEP
    im[np.abs(dm) <= wid] = ORG
    im[(dm < -wid * 1.55) & (dm > -wid * 2.15)] = ORG
    im[np.broadcast_to(HH * circ < 0.9 * (np.clip(S / 6, 0, 1)[None] if front else 1.0), (H, W))] = (72, 78, 92)
    sx, sy = W / L, H / circ

    def px(s, v):
        return int(s * sx * 16), int(v * H * 16)

    def poly(pts, col):
        cv2.fillPoly(im, [np.array(pts, np.int32)], col, cv2.LINE_AA, 4)

    def rbox(s0, s1, z0, z1, r, col, ref=20.0):
        v0, v1 = v_of_z(z0, ref), v_of_z(z1, ref)
        for side in (0, 1):
            a, b = (v0, v1) if side == 0 else (1 - v0, 1 - v1)
            pts = []
            for cx, cy, a0 in ((s1 - r, z1 - r, 0), (s0 + r, z1 - r, 90), (s0 + r, z0 + r, 180), (s1 - r, z0 + r, 270)):
                for k in range(0, 91, 10):
                    t = math.radians(a0 + k); S_, Z_ = cx + r * math.cos(t), cy + r * math.sin(t)
                    v = v0 + (v1 - v0) * (Z_ - z0) / (z1 - z0)
                    pts.append(px(S_, v if side == 0 else 1 - v))
            poly(pts, col)
    GLASS, FR = (14, 20, 32), (196, 206, 220)
    k0, k1 = (17.6, 26.3) if front else (2.6, 22.6)
    s = k0
    while s + 0.62 < k1:
        rbox(s - 0.05, s + 0.67, 2.17, 2.87, 0.16, FR); rbox(s, s + 0.62, 2.22, 2.82, 0.13, GLASS); s += 1.04
    for q in ((15.9,) if front else (0.9, 23.4)):
        rbox(q - 0.03, q + 0.83, 0.62, 3.05, 0.10, (40, 46, 60)); rbox(q, q + 0.80, 0.65, 3.02, 0.09, (236, 232, 222)); rbox(q + 0.22, q + 0.58, 2.15, 2.75, 0.10, GLASS)
        rbox(q, q + 0.80, 1.90, 2.13, 0.01, ORG)
    if front:
        # windscreen: one dark drop-shaped pane over the bubble, with a thin bright frame
        for grow, col in ((0.11, (210, 218, 228)), (0.0, GLASS)):
            pts = []
            for k in range(181):
                t = k / 180.0
                s_ = 6.75 - grow + (3.55 + 2 * grow) * t
                h = 0.0935 * (math.sin(math.pi * min(1, t * 0.93 + 0.035)) ** 0.62) * (0.70 + 0.42 * t) + grow * 0.085
                pts.append((s_, h))
            poly([px(a, 0.5 - h) for a, h in pts] + [px(a, 0.5 + h) for a, h in reversed(pts)], col)
        for sg in (-1, 1):
            cv2.line(im, px(8.2, 0.5 + sg * 0.002), px(8.2, 0.5 + sg * 0.108), (210, 218, 228), 7, cv2.LINE_AA, 4)
        cv2.line(im, px(6.8, 0.5), px(8.2, 0.5), (210, 218, 228), 6, cv2.LINE_AA, 4)
    # panel joints and rivet rows
    for q in np.arange(1.6, L, 2.45):
        im[:, int(q * sx):int(q * sx) + 3] = (im[:, int(q * sx):int(q * sx) + 3] * 0.72).astype(np.uint8)
    cv2.imwrite(p, im[..., ::-1])
    g = im.astype(int).sum(-1) < 90
    cv2.imwrite(p.replace(".png", "_g.png"), (g * 255).astype(np.uint8))
    return p


def paint(name, png):
    """Glossy lacquer from the painted livery; glass where the picture is black."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = Nodes(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]
    t = N.add("ShaderNodeTexImage"); t.image = bpy.data.images.load(png); t.interpolation = "Cubic"; t.extension = "REPEAT"
    g = N.add("ShaderNodeTexImage"); g.image = bpy.data.images.load(png.replace(".png", "_g.png")); g.image.colorspace_settings.name = "Non-Color"
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    ns = N.add("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 5; N.link(co, ns.inputs[0])
    sz = N.add("ShaderNodeSeparateXYZ"); N.link(co, sz.inputs[0])
    low = N.math("MULTIPLY", N.ramp(sz.outputs[2], 1.3, 0.25), N.ramp(ns.outputs[0], 0.30, 0.75))      # travel dust along the skirts
    N.link(N.mixc(N.math("MULTIPLY", low, 0.55), t.outputs[0], lin("#7c6f5e")), b.inputs["Base Color"])
    N.link(N.math("ADD", N.math("MULTIPLY", low, 0.35), N.math("SUBTRACT", 0.24, N.math("MULTIPLY", g.outputs[0], 0.21))), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.035
    return m


def grid_uv(S, L, na):
    m = len(S)
    U = np.zeros((m, na + 1, 2)); U[..., 0] = (np.asarray(S) / L)[:, None]; U[..., 1] = 1 - np.linspace(0, 1, na + 1)[None]
    return U


def build(tip=-5.0, heading=1, cars=3, lights_on=True):
    """tip = y of the nose tip; heading +1 drives toward +y. Returns the parent empty."""
    os.makedirs(PNG, exist_ok=True)
    for f in (True, False):
        if not os.path.exists(PNG + ("front.png" if f else "car.png")):
            livery(f)
    root = bpy.data.objects.new("train", None); link(root)
    mf, mc = paint("pf", PNG + "front.png"), paint("pc", PNG + "car.png")
    S = np.concatenate([0.0008 + 2.2 * np.linspace(0, 1, 46) ** 2.1, np.linspace(2.27, 15, 150), np.linspace(15.4, LEN, 26)])
    P = np.zeros((len(S), NA, 3))
    for i, s in enumerate(S):
        x, z = ring(s); P[i, :, 0], P[i, :, 1], P[i, :, 2] = x, -s, z
    obs = [land.grid("nose", P, mf, uv=grid_uv(S, LEN, NA), closed=True, flip=False)]
    blk = surf("trblk", "#15171d", 0.6, dirt=0.4)
    stl = surf("trstl", "#7e8794", 0.4, metal=0.9, dirt=0.4)
    y = -LEN
    for c in range(cars - 1):
        S2 = np.array([0, 0.03, 0.12, 0.3, 1, 4, 8, 12, 16, 20, 24, 24.7, 24.88, 24.97, 25.0]); k = np.array([0.94, 0.975, 0.993, 1, 1, 1, 1, 1, 1, 1, 1, 1, .993, .975, .94])
        P = np.zeros((len(S2), NA, 3)); x, z = ring(20.0)
        for i, s in enumerate(S2):
            P[i, :, 0], P[i, :, 1], P[i, :, 2] = x * k[i], y - 0.55 - s, 2 + (z - 2) * k[i]
        obs.append(land.grid("car", P, mc, uv=grid_uv(S2, 25.0, NA), closed=True))
        Q = np.zeros((9, NA, 3))
        for i in range(9):
            q = 0.86 + 0.05 * (i % 2); Q[i, :, 0], Q[i, :, 1], Q[i, :, 2] = x * q, y + 0.2 - 0.95 * i / 8, 2 + (z - 2) * q
        obs.append(land.grid("bel", Q, blk, closed=True))
        # current collector
        if c == 0:
            yc = y - 13
            for sx in (-0.62, 0.62):
                obs.append(rod((sx, yc - 0.5, 3.72), (sx, yc - 0.5, 4.05), 0.05, stl))
            for a, b, r in (((-0.62, yc - 0.5, 4.0), (0.62, yc - 0.5, 4.0), 0.045), ((0, yc - 0.5, 4.0), (0, yc + 0.95, 4.55), 0.05), ((0, yc + 0.95, 4.55), (0, yc + 0.1, 5.12), 0.035), ((-0.85, yc + 0.1, 5.14), (0.85, yc + 0.1, 5.14), 0.035)):
                obs.append(rod(a, b, r, stl))
        y -= 25.55
    # wheels and bogies, mostly in shade
    for yb in [-9.5, -23.5] + [-LEN - 0.55 - 25.55 * c - q for c in range(cars - 1) for q in (3.6, 21.4)]:
        obs.append(box((2.3, 2.9, 0.42), (0, yb, 0.42), mat=blk, bevel=0.05))
        for dy in (-1.15, 1.15):
            for sx in (-0.75, 0.75):
                obs.append(cyl(0.43, 0.13, (sx, yb + dy, 0.43), (0, 90, 0), stl, n=36, bevel=0.015))
    # lamps set into the sides of the nose, just in front of the windscreen
    lens = glow("lamp", "#fff2cf", 26.0 if lights_on else 1.2)
    rim = surf("lamprim", "#2a2f3a", 0.25, metal=0.6)
    for sg in (-1, 1):
        for s0 in (5.35, 5.95):
            x, z = ring(s0); j = int(NA * 0.365) if sg > 0 else NA - int(NA * 0.365)
            p = np.array([x[j], -s0, z[j]])
            x1, z1 = ring(s0 - 0.2); q = np.array([x1[j], -s0 + 0.2, z1[j]]); ax = (q - p) / np.linalg.norm(q - p)
            w, top, bot, n = section(s0); nr = np.array([p[0] / w ** 2, 0.16, (p[2] - (bot + (top - bot) * 0.47)) / (top - bot) ** 2 * 4]); nr /= np.linalg.norm(nr)
            for r, m, o in ((0.170, rim, 0.0), (0.128, lens, 0.012)):
                e = ball(r, (0, 0, 0), m, seg=28); e.scale = (1.0, 0.62, 0.16)
                M = Matrix([list(ax), list(np.cross(nr, ax)), list(nr)]).transposed().to_4x4(); M.translation = Vector(p + nr * o)
                e.matrix_world = M @ Matrix.Diagonal((1.0, 0.62, 0.20, 1)); obs.append(e)
    for o in obs:
        o.parent = root
    root.location = (0, tip, 0); root.rotation_euler = (0, 0, 0 if heading > 0 else math.pi)
    return root


if __name__ == "__main__":
    reset(); r = build(tip=0, heading=1)
    mesh("gnd", [(-60, -90, 0), (60, -90, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], surf("gr", "#7c8a78", 0.9, dirt=0.2, var=0.2))
    world_gradient("#dfeaf2", "#5fa2d8", "#6a7a50", 0.9); sun((0.7, 0.35, -0.5), 4.2, "#fff0d0", 1.0)
    cycles(900, 420, 24, bounces=4, diffuse=2, glossy=3); bpy.context.scene.cycles.adaptive_threshold = 0.08
    bpy.context.scene.view_settings.exposure = -0.3
    camera((-19, 9, 3.4), (0, -11.5, 1.9), 34); render("/tmp/train_a.png")
    camera((-6.5, 9, 4.6), (0, -7, 2.0), 32); render("/tmp/train_b.png")
