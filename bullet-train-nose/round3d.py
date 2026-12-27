"""The old trains: same body, but a short nose as round as a light bulb. Cream and blue."""
import math, os, sys
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy, cv2
import numpy as np
from kit3d import *
import land
from land import ss
import train3d as T
from train3d import HW, ZT, ZB, NA, PNG, _f, paint, grid_uv

NL, LEN = 4.4, 25.0


def section(s):
    t = np.asarray(s, float) / NL
    zt = 1.50
    w = HW * _f(t, 2.1, 0.47)
    top = zt + (ZT - zt) * (0.52 * _f(t * 2.6, 2.0, 0.50) + 0.48 * ss(0.22, 1.0, t))
    bot = zt - (zt - ZB) * _f(t * 1.5, 2.2, 0.50)
    return w, top, bot, 2.0 + 0.45 * ss(0.3, 1.0, t)


def ring(s, na=NA):
    w, top, bot, n = section(s)
    zc = bot + (top - bot) * 0.47
    a = np.linspace(0, 2 * math.pi, na, endpoint=False) - math.pi / 2
    c, k = np.cos(a), np.sin(a); nl = np.where(k < 0, n + 1.5, n)
    return w * np.sign(c) * np.abs(c) ** (2 / nl), np.where(k > 0, zc + (top - zc) * np.abs(k) ** (2 / n), zc - (zc - bot) * np.abs(k) ** (2 / nl))


def v_of_z(z, s):
    w, top, bot, n = (float(q) for q in section(s)); zc = bot + (top - bot) * 0.47
    if z >= zc:
        return 0.25 + math.asin(min(1, ((z - zc) / (top - zc)) ** (n / 2))) / (2 * math.pi)
    return 0.25 - math.asin(min(1, ((zc - z) / (zc - bot)) ** ((n + 1.5) / 2))) / (2 * math.pi)


CREAM, BLUE, GLASS, FR = (248, 243, 228), (28, 78, 158), (14, 20, 32), (196, 206, 220)


def livery(front=True, W=5000, H=2600):
    p = PNG + ("rfront.png" if front else "rcar.png"); L = LEN
    im = np.empty((H, W, 3), np.uint8); im[:] = CREAM
    U = (np.arange(H) + 0.5) / H; HH = np.minimum(U, 1 - U)[:, None]; S = (np.arange(W) + 0.5) / W * L
    lo, hi = v_of_z(2.00, 20.0), v_of_z(3.02, 20.0); sk = v_of_z(0.92, 20.0)
    if front:                                                          # the blue band runs out to a point beside the nose
        k = np.clip((S - 1.15) / 2.6, 0, 1)[None]; lo_ = 0.262 + (lo - 0.262) * k; hi_ = 0.275 + (hi - 0.275) * k; on = (S > 1.15)[None]
        sk_ = 0.02 + (sk - 0.02) * np.clip((S - 0.6) / 2.6, 0, 1)[None]
    else:
        lo_, hi_, on, sk_ = lo, hi, True, sk
    im[np.broadcast_to((HH > lo_) & (HH < hi_) & on, (H, W))] = BLUE
    im[np.broadcast_to(HH < sk_, (H, W))] = BLUE
    im[np.broadcast_to(HH < 0.05, (H, W))] = (62, 68, 82)
    sx = W / L

    def px(s, v): return int(s * sx * 16), int(v * H * 16)

    def poly(P, c): cv2.fillPoly(im, [np.array(P, np.int32)], c, cv2.LINE_AA, 4)

    def rbox(s0, s1, z0, z1, r, col):
        v0, v1 = v_of_z(z0, 20.0), v_of_z(z1, 20.0)
        for side in (0, 1):
            P = []
            for cx, cy, a0 in ((s1 - r, z1 - r, 0), (s0 + r, z1 - r, 90), (s0 + r, z0 + r, 180), (s1 - r, z0 + r, 270)):
                for k in range(0, 91, 10):
                    t = math.radians(a0 + k); v = v0 + (v1 - v0) * (cy + r * math.sin(t) - z0) / (z1 - z0); P.append(px(cx + r * math.cos(t), v if side == 0 else 1 - v))
            poly(P, col)
    s = 7.6 if front else 2.6
    while s + 1.0 < (24.2 if front else 22.6):
        rbox(s - 0.05, s + 1.05, 2.16, 2.90, 0.15, FR); rbox(s, s + 1.0, 2.21, 2.85, 0.12, GLASS); s += 1.42
    for q in ((5.7,) if front else (0.9, 23.4)):
        rbox(q - 0.03, q + 0.83, 0.62, 3.05, 0.10, (40, 46, 60)); rbox(q, q + 0.80, 0.65, 3.02, 0.09, (236, 232, 222)); rbox(q + 0.22, q + 0.58, 2.15, 2.75, 0.10, GLASS)
    if front:
        for g, c in ((0.055, FR), (0.0, GLASS)):                       # two big panes, one for each side
            for sg in (-1, 1):
                poly([px(1.82 - g, 0.5 + sg * (0.006 - g * 0.05)), px(3.10 + g, 0.5 + sg * (0.006 - g * 0.05)), px(3.22 + g, 0.5 + sg * (0.085 + g * 0.09)), px(2.95, 0.5 + sg * (0.125 + g * 0.09)), px(2.02 - g, 0.5 + sg * (0.105 + g * 0.09))], c)
        for q, w_ in ((0.42, 3), (0.445, 3)):
            im[:, int(q * sx):int(q * sx) + w_] = (150, 150, 150)
    for q in np.arange(4.6 if front else 1.6, L, 2.45):
        im[:, int(q * sx):int(q * sx) + 3] = (im[:, int(q * sx):int(q * sx) + 3] * 0.72).astype(np.uint8)
    cv2.imwrite(p, im[..., ::-1]); g = im.astype(int).sum(-1) < 90; cv2.imwrite(p.replace(".png", "_g.png"), (g * 255).astype(np.uint8))


def build(tip=0.0, heading=1, cars=3, lights_on=True, x=0.0, name="rtrain"):
    for f in (True, False):
        if not os.path.exists(PNG + ("rfront.png" if f else "rcar.png")):
            livery(f)
    root = bpy.data.objects.new(name, None); link(root)
    mf, mc = paint(name + "f", PNG + "rfront.png"), paint(name + "c", PNG + "rcar.png")
    S = np.concatenate([0.0006 + 1.2 * np.linspace(0, 1, 44) ** 2.0, np.linspace(1.24, NL, 70), np.linspace(NL + 0.3, LEN, 26)]); P = np.zeros((len(S), NA, 3))
    for i, s in enumerate(S):
        q, z = ring(s); P[i, :, 0], P[i, :, 1], P[i, :, 2] = q, -s, z
    obs = [land.grid("rnose", P, mf, uv=grid_uv(S, LEN, NA), closed=True)]
    blk = surf("trblk", "#15171d", 0.6, dirt=0.4); stl = surf("trstl", "#7e8794", 0.4, metal=0.9, dirt=0.4)
    y = -LEN
    for c in range(cars - 1):
        S2 = np.array([0, 0.03, 0.12, 0.3, 1, 4, 8, 12, 16, 20, 24, 24.7, 24.88, 24.97, 25.0]); k = np.array([0.94, 0.975, 0.993, 1, 1, 1, 1, 1, 1, 1, 1, 1, .993, .975, .94])
        P = np.zeros((len(S2), NA, 3)); q, z = ring(20.0)
        for i, s in enumerate(S2):
            P[i, :, 0], P[i, :, 1], P[i, :, 2] = q * k[i], y - 0.55 - s, 2 + (z - 2) * k[i]
        obs.append(land.grid("rcar", P, mc, uv=grid_uv(S2, 25.0, NA), closed=True)); Q = np.zeros((9, NA, 3))
        for i in range(9):
            e = 0.86 + 0.05 * (i % 2); Q[i, :, 0], Q[i, :, 1], Q[i, :, 2] = q * e, y + 0.2 - 0.95 * i / 8, 2 + (z - 2) * e
        obs.append(land.grid("rbel", Q, blk, closed=True))
        if c == 0:
            yc = y - 13
            for a, b, r in (((-0.62, yc - 0.5, 4.0), (0.62, yc - 0.5, 4.0), 0.045), ((0, yc - 0.5, 4.0), (0, yc + 0.95, 4.55), 0.05), ((0, yc + 0.95, 4.55), (0, yc + 0.1, 5.12), 0.035), ((-0.85, yc + 0.1, 5.14), (0.85, yc + 0.1, 5.14), 0.035)):
                obs.append(rod(a, b, r, stl))
        y -= 25.55
    for yb in [-5.2, -20.5] + [-LEN - 0.55 - 25.55 * c - q for c in range(cars - 1) for q in (3.6, 21.4)]:
        obs.append(box((2.3, 2.9, 0.42), (0, yb, 0.42), mat=blk, bevel=0.05))
        for dy in (-1.15, 1.15):
            for sx in (-0.75, 0.75):
                obs.append(cyl(0.43, 0.13, (sx, yb + dy, 0.43), (0, 90, 0), stl, n=36, bevel=0.015))
    # round lamps like two wide open eyes, and the bright rim of the nose cap
    lens = glow("rlamp", "#fff2cf", 22.0 if lights_on else 1.2); rim = surf("rlrim", "#c7ced8", 0.18, metal=1.0, dirt=0.05)
    for sg in (-1, 1):
        s0 = 0.92; q, z = ring(s0); j = int(NA * 0.300) if sg > 0 else NA - int(NA * 0.300); p = np.array([q[j], -s0, z[j]])
        q1, z1 = ring(s0 - 0.2); ax = np.array([q1[j], -s0 + 0.2, z1[j]]) - p; ax /= np.linalg.norm(ax)
        w, top, bot, n = section(s0); a2 = np.array([q[j + 2] - q[j - 2], 0, z[j + 2] - z[j - 2]]); a2 /= np.linalg.norm(a2); nr = np.cross(a2, ax); nr *= np.sign(nr[0] * sg) if abs(nr[0]) > 1e-6 else 1
        for r, m, o, th in ((0.265, rim, 0.0, 0.30), (0.205, lens, 0.035, 0.30)):
            e = ball(r, (0, 0, 0), m, seg=32); M = Matrix([list(ax), list(np.cross(nr, ax)), list(nr)]).transposed().to_4x4(); M.translation = Vector(p + nr * o); e.matrix_world = M @ Matrix.Diagonal((1, 1, th, 1)); obs.append(e)
    for o in obs:
        o.parent = root
    root.location = (x, tip, 0); root.rotation_euler = (0, 0, 0 if heading > 0 else math.pi)
    return root


if __name__ == "__main__":
    for f in (True, False):
        livery(f)
    reset(); build(tip=0, heading=1)
    mesh("gnd", [(-60, -90, 0), (60, -90, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], surf("gr", "#7c8a78", 0.9, dirt=0.2, var=0.2))
    world_gradient("#dfeaf2", "#5fa2d8", "#6a7a50", 0.9); sun((0.7, 0.35, -0.5), 4.2, "#fff0d0", 1.0)
    cycles(520, 420, 16, bounces=4, diffuse=2, glossy=3); bpy.context.scene.cycles.adaptive_threshold = 0.1; bpy.context.scene.view_settings.exposure = -0.3
    camera((-4.2, 6.5, 2.4), (0, -2.5, 1.9), 30); render("/tmp/ra.png")
    camera((-9, 3.0, 3.0), (0, -6.0, 1.9), 26); render("/tmp/rb.png")
