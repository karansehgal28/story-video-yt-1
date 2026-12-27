"""Set: inside the long-nosed train. Aisle along y, the lens looks toward +y; 2 + 2 seats, windows with green light outside."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy, cv2
import numpy as np
from kit3d import *
import flora as FL
import land

TEX = "/home/claude/jet/train/tex/"
PITCH, NR = 1.02, 11
SUN = Vector((0.78, 0.22, -0.42)).normalized()


def seat(m):
    """Two seats side by side on one frame, facing -y (towards the lens), 1.02 m wide in all."""
    with Bag("seat", False) as b:
        for x in (-0.255, 0.255):
            box((0.47, 0.46, 0.17), (x, -0.06, 0.44), (4, 0, 0), m["seat"], bevel=0.055, seg=4)
            box((0.47, 0.15, 0.74), (x, 0.22, 0.86), (-13, 0, 0), m["seat"], bevel=0.055, seg=4)
            box((0.36, 0.07, 0.56), (x, 0.145, 0.84), (-13, 0, 0), m["seat2"], bevel=0.03, seg=3)
            box((0.40, 0.17, 0.26), (x, 0.325, 1.30), (-13, 0, 0), m["seat"], bevel=0.06, seg=4)
            box((0.41, 0.185, 0.20), (x, 0.322, 1.325), (-13, 0, 0), m["white"], bevel=0.05, seg=4)
        for x in (-0.52, 0.0, 0.52):
            box((0.055, 0.44, 0.06), (x, -0.02, 0.68), mat=m["grey"], bevel=0.02); box((0.045, 0.40, 0.24), (x, 0.0, 0.53), mat=m["dark"], bevel=0.02)
        box((0.90, 0.36, 0.30), (0, 0.02, 0.18), mat=m["dark"], bevel=0.03)
    return b


def build():
    m = dict(seat=surf("cseat", "#2f62c4", 0.75, dirt=0.06, var=0.06, scale=2, sheen=0.5), seat2=surf("cseat2", "#4a84e8", 0.75, dirt=0.04, var=0.05, sheen=0.5), white=surf("cwhite", "#fbfaf4", 0.7, dirt=0.03, var=0.02), grey=surf("cgrey", "#b9bec6", 0.4, dirt=0.1),
             dark=surf("cdark", "#3a3f4a", 0.5, dirt=0.2), wall=surf("cwall", "#f4efe2", 0.42, coat=0.25, dirt=0.05, var=0.02), ceil=surf("cceil", "#fbf9f2", 0.5, dirt=0.03, var=0.02), floor=surf("cfloor", "#8a5f3a", 0.45, coat=0.25, dirt=0.15, var=0.12, bump="wood", bstr=0.05),
             carpet=surf("ccarp", "#31507e", 0.95, dirt=0.1, var=0.10, scale=3), steel=surf("csteel", "#d5dae0", 0.2, metal=1.0, dirt=0.05), gold=surf("cgold", "#e0ac4b", 0.25, metal=1.0, dirt=0.05), wood=surf("cwood", "#b9824c", 0.4, coat=0.3, dirt=0.1, var=0.12, bump="wood", bstr=0.05))
    L = PITCH * NR + 2.4; y0, y1 = -3.4, PITCH * NR + 0.9
    # shell: floor, side walls bending into the ceiling
    box((3.1, y1 - y0, 0.06), (0, (y0 + y1) / 2, -0.03), mat=m["floor"], bevel=0); box((0.56, y1 - y0, 0.012), (0, (y0 + y1) / 2, 0.004), mat=m["carpet"], bevel=0)
    prof = [(1.52, 0.0), (1.55, 0.6), (1.56, 0.86)]
    up = [(1.55, 1.72), (1.50, 1.95), (1.40, 2.14), (1.22, 2.26), (0.95, 2.33), (0.5, 2.38), (0.0, 2.40)]
    for s in (-1, 1):
        for P, nm in ((prof, "low"), (up, "up")):
            G = np.zeros((2, len(P), 3))
            for i, y in enumerate((y0, y1)):
                for j, (x, z) in enumerate(P):
                    G[i, j] = (s * x, y, z)
            land.grid(nm, G, m["wall"], flip=s < 0)
        # window band with rounded frames
        for k in range(NR + 3):
            c = -2.4 + PITCH * k; w, h = 0.70, 0.62
            V, F = [], []; n = 40; ring_ = []
            for i in range(n):
                a = 2 * math.pi * i / n; q = 6.0; r_ = (abs(math.cos(a)) ** q + abs(math.sin(a)) ** q) ** (-1 / q); ring_.append((w / 2 * r_ * math.cos(a), 1.29 + h / 2 * r_ * math.sin(a)))
            import mathutils.geometry as Gm
            out_ = [(-PITCH / 2, 0.86), (PITCH / 2, 0.86), (PITCH / 2, 1.72), (-PITCH / 2, 1.72)]
            tri = Gm.tessellate_polygon([[Vector((a, b, 0)) for a, b in out_], [Vector((a, b, 0)) for a, b in ring_]]); al = out_ + ring_
            V = [(s * (1.56 if z < 1 else 1.555), c + a, z) for a, z in al] + [(s * 1.66, c + a, z) for a, z in ring_]
            F = [tuple(t) for t in tri] + [(4 + i, 4 + (i + 1) % n, 4 + n + (i + 1) % n, 4 + n + i) for i in range(n)]
            o = mesh("winp", V, F, m["wall"])
            box((0.05, w + 0.1, 0.05), (s * 1.545, c, 0.955), mat=m["grey"], bevel=0.015)
        # luggage rack and warm light line
        for y in np.arange(y0 + 0.4, y1, 1.02):
            box((0.30, 0.03, 0.05), (s * 1.36, y, 1.90), mat=m["steel"], bevel=0.008)
        for x in (1.22, 1.32, 1.42):
            rod((s * x, y0, 1.925), (s * x, y1, 1.925), 0.011, m["steel"])
        box((0.05, y1 - y0, 0.035), (s * 1.20, (y0 + y1) / 2, 1.91), mat=glow("crack", "#ffe3b0", 5.0), bevel=0)
        box((0.10, y1 - y0, 0.02), (s * 0.42, (y0 + y1) / 2, 2.372), mat=glow("cline", "#fff1d6", 7.5), bevel=0)
    S = seat(m); g = random.Random(2)
    for k in range(NR):
        for s in (-1, 1):
            S.put((s * 0.94, PITCH * k + 0.2, 0.0), (0, 0, 0))
    # end wall with the sliding door and the board above it
    y = y1
    box((3.1, 0.08, 2.5), (0, y + 0.04, 1.2), mat=m["wood"], bevel=0); box((0.92, 0.06, 2.02), (0, y - 0.03, 1.01), mat=m["wall"], bevel=0.02); box((0.26, 0.03, 0.9), (0.18, y - 0.07, 1.35), mat=surf("cgl", "#22324a", 0.1, coat=0.6, dirt=0), bevel=0.05); cyl(0.02, 0.4, (-0.30, y - 0.09, 1.1), mat=m["gold"])
    pass
    # display hanging over the aisle, close enough to read
    for x in (-0.42, 0.42):
        rod((x, 1.0, 2.05), (x, 1.0, 2.40), 0.014, m["steel"])
    box((1.24, 0.10, 0.50), (0, 1.0, 1.86), mat=m["dark"], bevel=0.03); quad(1.16, 0.406, (0, 0.945, 1.86), (0, 0, 0), picture("led", TEX + "led.png", 0.4, emit=3.0))
    # outside: a green hillside rushing past (drawn long, blurred along the travel)
    r = np.random.default_rng(4); W, H = 2048, 512; n = np.zeros((H, W), np.float32)
    for o in range(6):
        n += cv2.resize(r.random((4 * 2 ** o + 2, 3 * 2 ** o + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 0.55 ** o
    n = (n - n.min()) / (n.max() - n.min()); n = cv2.blur(n, (81, 5)); v = np.linspace(1, 0, H)[:, None]; hill = np.clip((v - 0.02 + 0.35 * (n - 0.5)) / 0.05, 0, 1)
    a, b, c = np.array([42, 92, 34.0]), np.array([150, 196, 70.0]), np.array([214, 236, 250.0]); g_ = a + (b - a) * np.clip((n[..., None] - 0.3) * 2.2, 0, 1); sky = v[..., None] > 0.70 + 0.10 * (n[..., None] - 0.5)
    im = np.where(sky, c, g_ * (0.8 + 0.5 * v[..., None])); cv2.imwrite(TEX + "rush.png", np.clip(im, 0, 255).astype(np.uint8)[..., ::-1])
    for s in (-1, 1):
        o = quad(26, 6.5, (s * 6.0, 4, 1.6), (0, 0, 90 * s if s > 0 else -90), picture("rush", TEX + "rush.png", 0.9, emit=1.9)); o.visible_shadow = False
    world_gradient("#e6f4ff", "#8fc4ec", "#8fb060", 1.6); sun(SUN, 6.0, "#ffe6ba", 0.8)
    area((0, -2.6, 2.1), (0, 1.6, 0.9), 1.4, 26, "#fff3e0"); area((0, 6, 2.33), (0, 6, 0), 2.0, 22, "#fff1da")
    return (lambda v: None), dict(bounces=6, diffuse=4, glossy=3, thr=0.04, spp=14)


CAMS = {"13": dict(loc=(0.0, -3.0, 1.50), target=(0.0, 4.0, 1.42), lens=24), "14": dict(loc=(0.34, -1.55, 1.18), target=(1.02, 0.55, 1.10), lens=36)}

if __name__ == "__main__":
    import time
    reset(); t = time.time(); pick, q = build(); print("BUILD", round(time.time() - t, 1), flush=True)
    for id in sys.argv[3:]:
        cycles(int(sys.argv[1]), int(sys.argv[2]), 14, bounces=6, diffuse=4, glossy=3); bpy.context.scene.cycles.adaptive_threshold = 0.07; set_cam(CAMS[id]); t = time.time(); plate("/home/claude/jet/train/pv/cab%s.exr" % id); print("RENDER", id, round(time.time() - t, 1), flush=True)
