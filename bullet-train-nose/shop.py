"""Set: the timber train shed. The long-nosed train stands on x = 2 with its tip at y = -6, pointing at the lens (-y).
build() returns pick(variant): 'hole' / 'whole' wall on the right, 'bus' shows the city bus, 'saw' and so on are 2D props."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy, cv2
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import flora as FL
import land
import train3d as T

TEX = "/home/claude/jet/train/tex/"
TX, TIP = 2.0, -6.0                       # train axis and nose tip
XR, XL, Y0, Y1 = 5.2, -9.0, -19.4, 34.4   # inside faces of the walls
EAVE, BAY = 7.2, 3.4
SUN = Vector((-0.72, -0.28, -0.63)).normalized()
HOLE = (-0.70, 2.42)                      # y, z of the middle of the boss-shaped hole
WINS = [(Y0 + BAY * (k + 0.5), 1.22, 4.45, 6.55) for k in range(16)]


def hole_shape():
    """Outline of the boss flying flat out, arms and legs spread: points (y right, z up) in metres, drawn by hand."""
    P = [(0.00, 1.42), (0.30, 1.40), (0.46, 1.20), (0.47, 0.96), (0.36, 0.74), (0.28, 0.62, "c"), (0.62, 0.62), (1.00, 0.86), (1.22, 1.10), (1.42, 1.12), (1.50, 0.94), (1.36, 0.74), (1.10, 0.46), (0.84, 0.16), (0.72, -0.08),
         (0.66, -0.34), (0.80, -0.66), (0.98, -0.96), (1.26, -1.00), (1.32, -1.18), (1.14, -1.30), (0.78, -1.26), (0.52, -0.90), (0.22, -0.58, "c"), (0.0, -0.56)]
    Q = P + [(-x, y, *r) for x, y, *r in P[-2:0:-1]]
    return Q


def outline(jag=0.030, seed=3, n=230):
    """The same outline as a dense, splintered polygon."""
    sys.path.insert(0, "/home/claude/jet/art")
    import skia
    from ink import smooth
    m = skia.PathMeasure(smooth(hole_shape()), False); L = m.getLength(); r = np.random.default_rng(seed); out = []
    for i in range(n):
        p, t = m.getPosTan(L * i / n); q = r.uniform(-1, 1) * jag * (1 if i % 2 else 0.4)
        out.append((p.x() + t.y() * q, p.y() - t.x() * q))
    return np.array(out)


def mats():
    m = {}
    m["floor"] = surf("sfloor", "#5f9a7c", 0.26, coat=0.35, dirt=0.42, dirt_col="#4a3a28", var=0.10, scale=0.16, scratch=0.4)
    m["line"] = surf("sline", "#f4c222", 0.35, coat=0.2, dirt=0.35, var=0.05)
    m["conc"] = surf("sconc", "#b7b3a8", 0.7, dirt=0.4, var=0.12, scale=0.3)
    m["plas"] = surf("splas", "#f3e6c8", 0.85, dirt=0.28, dirt_col="#9a7a4c", var=0.06, scale=0.35, bump="plaster_n", bstr=0.35, bscale=0.9)
    m["post"] = surf("spost", "#6a4226", 0.55, dirt=0.3, var=0.16, color2="#4a2c18", bump="wood", bstr=0.12)
    m["wain"] = [surf("swain%d" % i, c, 0.55, dirt=0.35, var=0.14, bump="wood", bstr=0.12) for i, c in enumerate(("#8a5a34", "#7c4f2c", "#966640"))]
    m["roof"] = surf("sroof", "#a9774a", 0.7, dirt=0.3, var=0.18)
    m["raw"] = surf("sraw", "#d9b07a", 0.8, dirt=0.1, var=0.15)
    m["blk"] = surf("sblk", "#1d1d22", 0.5, dirt=0.2)
    m["rail"] = surf("srail", "#d6dbe2", 0.16, metal=1.0, dirt=0.05, var=0.05)
    m["red"] = surf("sred", "#d8321c", 0.4, dirt=0.15, coat=0.25)
    m["paper"] = glow("slan", "#ffe2ae", 2.6)
    m["redp"] = glow("slanr", "#ff5a34", 1.5)
    return m


def wall_side(m, x, sg, holes=()):
    """Long wall at x; sg = -1 faces -x (right wall), +1 faces +x (left wall). holes: bays built elsewhere."""
    r = random.Random(3 if sg < 0 else 4); n = int(round((Y1 - Y0) / BAY)); d = -sg
    for k in range(n + 1):
        y = Y0 + BAY * k
        box((0.34, 0.34, EAVE + 0.3), (x - d * 0.06, y, (EAVE + 0.3) / 2), mat=m["post"], bevel=0.02)
        box((0.46, 0.46, 0.34), (x - d * 0.06, y, 0.17), mat=m["conc"], bevel=0.02)
        beam((x - d * 0.10, y, 5.9), (x - d * 1.35, y, EAVE + 0.06), 0.16, 0.16, m["post"], 0.012)
    for z, h in ((1.20, 0.20), (4.28, 0.26), (6.72, 0.22), (EAVE + 0.05, 0.34)):
        box((0.24, Y1 - Y0, h), (x + d * 0.02, (Y0 + Y1) / 2, z), mat=m["post"], bevel=0.015)
    for k in range(n):
        c = Y0 + BAY * (k + 0.5)
        if k in holes:
            continue
        box((0.14, BAY, 3.0), (x + d * 0.12, c, 2.72), mat=m["plas"], bevel=0)
        box((0.14, BAY, 0.6), (x + d * 0.12, c, 6.95), mat=m["plas"], bevel=0)
        w = 0.20; y = c - BAY / 2 + w / 2
        while y < c + BAY / 2:
            box((0.10, w - 0.012, 1.10), (x + d * 0.08, y, 0.58), mat=r.choice(m["wain"]), bevel=0.01); y += w
        window(m, x + d * 0.10, c)


def window(m, x, c):
    for s in (-1, 1):
        box((0.12, 0.42, 2.4), (x, c + s * 1.46, 5.5), mat=m["plas"], bevel=0)
        box((0.16, 0.10, 2.2), (x, c + s * 1.24, 5.5), mat=m["post"], bevel=0.01)
    for q in (-0.61, 0.0, 0.61):
        box((0.06, 0.05, 2.1), (x, c + q, 5.5), mat=m["post"], bevel=0)
    for q in np.linspace(4.45, 6.55, 5):
        box((0.06, 2.45, 0.05), (x, c, q), mat=m["post"], bevel=0)


def bay_with_hole(m, k):
    """One bay of the right wall as a single thick sheet with the boss-shaped hole through plaster and planks."""
    c = Y0 + BAY * (k + 0.5); H = []
    P = outline()
    # wall sheet from z = 0.03 to 4.2 with the hole, 0.16 thick, made by triangulating with the hole as an inner contour
    import mathutils.geometry as G
    ring = [(-BAY / 2, 0.03), (BAY / 2, 0.03), (BAY / 2, 4.2), (-BAY / 2, 4.2)]
    hole = [(float(a) + HOLE[0] - c, float(b) + HOLE[1]) for a, b in P]
    allp = ring + hole
    tri = G.tessellate_polygon([[Vector((a, b, 0)) for a, b in ring], [Vector((a, b, 0)) for a, b in hole]])
    V = [(XR + 0.06, c + a, b) for a, b in allp] + [(XR + 0.10, c + a, b) for a, b in allp]; n = len(allp)
    F = []
    for t in tri:
        a, b, q = (Vector(V[i]) for i in t)
        nx = (b - a).cross(q - a).x
        F.append(tuple(t) if nx < 0 else tuple(t[::-1])); F.append(tuple(i + n for i in (t[::-1] if nx < 0 else t)))
    o = mesh("holewall", V, F, m["plas"]); H.append(o)
    # raw broken edge all round
    e0 = 4; nn = len(hole); F2 = [(e0 + i, e0 + (i + 1) % nn, n + e0 + (i + 1) % nn, n + e0 + i) for i in range(nn)]
    H.append(mesh("holerim", V, F2, m["raw"]))
    # planks below are part of the sheet: paint them on as thin boards, skipping the hole
    r = random.Random(9); hp = cv2.convexHull(np.array(hole, np.float32)); hc = np.array(hole, np.float32)
    w = 0.20; y = -BAY / 2 + w / 2
    while y < BAY / 2:
        z1 = 1.12
        zs = [z for z in np.linspace(0.05, 1.12, 60) if cv2.pointPolygonTest(hc.reshape(-1, 1, 2), (float(y), float(z)), True) < -0.02 - r.uniform(0, 0.02)]
        lo = 0.05
        zz = [z for z in np.linspace(0.05, 1.12, 60)]; ok = [z in zs for z in zz]
        i = 0
        while i < 60:
            if ok[i]:
                j = i
                while j + 1 < 60 and ok[j + 1]:
                    j += 1
                if zz[j] - zz[i] > 0.05:
                    H.append(box((0.10, w - 0.012, zz[j] - zz[i]), (XR + 0.05, c + y, (zz[i] + zz[j]) / 2), mat=r.choice(m["wain"]), bevel=0.008))
                i = j + 1
            else:
                i += 1
        y += w
    H.append(box((0.24, 0.36, 0.20), (XR + 0.02, c - BAY / 2 + 0.20, 1.20), mat=m["post"], bevel=0.015)); H.append(box((0.24, 0.36, 0.20), (XR + 0.02, c + BAY / 2 - 0.20, 1.20), mat=m["post"], bevel=0.015))
    # splinters sticking inward
    for i in range(0, nn, 5):
        a = np.array(hole[i]); t = np.array(hole[(i + 1) % nn]) - np.array(hole[i - 1]); t /= np.linalg.norm(t) + 1e-9; nrm_ = np.array([t[1], -t[0]])
        L = r.uniform(0.05, 0.17); q = a + nrm_ * -L * 0.35
        H.append(beam((XR + 0.10, c + a[0], a[1]), (XR - r.uniform(0.02, 0.22), c + q[0] + r.uniform(-0.05, 0.05), q[1] + r.uniform(-0.05, 0.05)), r.uniform(0.02, 0.05), 0.015, m["raw"], 0.002))
    # cracks running away from it, and a little rubble on the floor
    for i in range(7):
        a = np.array(hole[(i * 33 + 7) % nn]); d = a - np.array([HOLE[0] - c, HOLE[1]]); d /= np.linalg.norm(d); p = [(XR + 0.052, c + a[0], a[1])]
        for q in range(4):
            a = a + d * r.uniform(0.10, 0.20) + np.array([r.uniform(-0.08, 0.08), r.uniform(-0.08, 0.08)]); p.append((XR + 0.052, c + max(-1.55, min(1.55, a[0])), min(4.1, max(0.1, a[1]))))
        H.append(tube(p, 0.012, m["blk"], smooth=False, res=2))
    for i in range(46):
        s = r.uniform(0.03, 0.13); H.append(box((s, s * r.uniform(0.6, 1.5), s * 0.5), (XR - 0.15 - abs(r.gauss(0, 0.45)), HOLE[0] + r.gauss(0, 0.8), 0.03 + s * 0.2), (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), r.choice([m["plas"], m["plas"], m["raw"]]), bevel=0.006))
    window(m, XR + 0.10, c); return H


def bay_whole(m, k):
    c = Y0 + BAY * (k + 0.5); r = random.Random(9)
    o = [box((0.18, BAY, 4.2), (XR + 0.15, c, 2.1), mat=m["plas"], bevel=0), box((0.24, BAY, 0.20), (XR + 0.02, c, 1.20), mat=m["post"], bevel=0.015)]; w = 0.20; y = c - BAY / 2 + w / 2
    while y < c + BAY / 2:
        o.append(box((0.10, w - 0.012, 1.10), (XR + 0.05, y, 0.58), mat=r.choice(m["wain"]), bevel=0.008)); y += w
    return o


def lantern(m, red=False):
    """Paper lantern with ribs."""
    with Bag("plant" + "rw"[not red], False) as b:
        n = 22; V = []; Z = np.linspace(-0.42, 0.42, 18); P = np.zeros((18, n, 3))
        for i, z in enumerate(Z):
            rr = 0.33 * math.sqrt(max(0.05, 1 - (z / 0.47) ** 2)) + 0.012 * (i % 2)
            for j in range(n):
                a = 2 * math.pi * j / n; P[i, j] = (rr * math.cos(a), rr * math.sin(a), z)
        land.grid("lan", P, m["redp"] if red else m["paper"], closed=True)
        for z in (-0.44, 0.44):
            cyl(0.13, 0.07, (0, 0, z), mat=m["blk"], n=20, bevel=0.008)
        rod((0, 0, 0.46), (0, 0, 1.3), 0.012, m["blk"])
    return b


def carp(col, scale, seed):
    """Carp streamer hanging from the rafters, as on Children's Day."""
    W, H = 1024, 512; im = np.zeros((H, W, 3), np.uint8); c = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)]); im[:] = c
    im[:, :150] = (250, 246, 236); d = (c * 0.55).astype(int).tolist()
    for i in range(13):
        for j in range(-1, 9):
            x, y = 230 + i * 56, int((j + (0.5 if i % 2 else 0)) * 64); cv2.circle(im, (x, y), 36, (250, 246, 236), -1, cv2.LINE_AA); cv2.circle(im, (x - 9, y), 34, tuple(int(q) for q in c), -1, cv2.LINE_AA); cv2.circle(im, (x - 9, y), 34, tuple(d), 3, cv2.LINE_AA)
    for y in (128, 384):
        cv2.circle(im, (120, y), 58, (20, 20, 26), -1, cv2.LINE_AA); cv2.circle(im, (120, y), 46, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, (112, y), 26, (20, 20, 26), -1, cv2.LINE_AA)
    p = TEX + "carp%d.png" % seed; cv2.imwrite(p, im[..., ::-1])
    n, k = 28, 30; P = np.zeros((k, n, 3)); U = np.zeros((k, n + 1, 2)); L = 2.6 * scale
    for i in range(k):
        u = i / (k - 1); rr = 0.27 * scale * (1 - 0.62 * u ** 1.4) * (1 - 0.4 * max(0, 0.08 - u) / 0.08) if u < 0.86 else 0.27 * scale * (0.45 + 1.8 * (u - 0.86))
        fl = 1.0 if u < 0.5 else 1 - 0.75 * (u - 0.5) / 0.5
        for j in range(n):
            a = 2 * math.pi * j / n; P[i, j] = (rr * math.cos(a) * fl + 0.10 * math.sin(3 * u + seed), rr * math.sin(a), -L * u)
        U[i, :, 0] = u; U[i, :, 1] = np.linspace(0, 1, n + 1)
    with Bag("carp%d" % seed, False) as b:
        land.grid("carp", P, picture("carp%d" % seed, p, rough=0.7), uv=U, closed=True)
        tube([(0.27 * scale * math.cos(a), 0.27 * scale * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 20)], 0.012 * scale, surf("carpr", "#d9dde2", 0.3, metal=1.0), cyclic=True)
        for a in (0, 2.1, 4.2):
            rod((0.27 * scale * math.cos(a), 0.27 * scale * math.sin(a), 0), (0, 0, 0.42 * scale), 0.006, surf("carps", "#efe6d2", 0.8))
        rod((0, 0, 0.42 * scale), (0, 0, 1.7), 0.008, surf("carps", "#efe6d2", 0.8))
    return b


def bus(m):
    """City bus, 11 m long, nose at y = 0 pointing to -y, wheels on the floor."""
    p = PR.P(); B = []
    with Bag("bus", False) as b:
        L, W, H = 11.0, 2.45, 2.95
        side = picture("busS", TEX + "bus_side.png", 0.25, coat=0.4); front = picture("busF", TEX + "bus_front.png", 0.25, coat=0.4)
        body = surf("busb", "#f4efe0", 0.3, coat=0.5, dirt=0.1); roof = surf("busr", "#f4efe0", 0.4, coat=0.3, dirt=0.15)
        box((W, L, H - 0.36), (0, L / 2, 0.36 + (H - 0.36) / 2), mat=body, bevel=0.14, seg=5)
        quad(L - 0.34, H - 0.52, (-W / 2 - 0.004, L / 2, 0.40 + (H - 0.52) / 2), (0, 0, -90), side); quad(L - 0.34, H - 0.52, (W / 2 + 0.004, L / 2, 0.40 + (H - 0.52) / 2), (0, 0, 90), side)
        quad(W - 0.30, H - 0.50, (0, -0.004, 0.40 + (H - 0.50) / 2), (0, 0, 0), front)
        # the roof carries its name, because the lens looks down on it
        from PIL import Image, ImageDraw, ImageFont
        im = Image.new("RGB", (2600, 620), "#f4efe0"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 2600, 40), fill="#2e8f52"); d.rectangle((0, 580, 2600, 620), fill="#2e8f52")
        d.text((640, 312), "市バス", font=ImageFont.truetype("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf", 370), fill="#1f6b3c", anchor="mm", stroke_width=9, stroke_fill="#1f6b3c")
        d.text((1880, 316), "CITY BUS", font=ImageFont.truetype("/home/claude/jet/fonts/oswald-latin-700-normal.ttf", 380), fill="#1f6b3c", anchor="mm"); im.save(TEX + "bus_roof.png")
        quad(7.4, 1.76, (0, 5.4, H + 0.006), (-90, 0, 90), picture("busR", TEX + "bus_roof.png", 0.4, coat=0.2))
        for y in (1.0, 9.9):
            box((1.5, 0.9, 0.16), (0, y, H + 0.07), mat=roof, bevel=0.05)
        for y in (2.55, 8.6):
            for s in (-1, 1):
                cyl(0.50, 0.30, (s * (W / 2 - 0.13), y, 0.50), (0, 90, 0), p["rub"], n=40, bevel=0.05); cyl(0.27, 0.32, (s * (W / 2 - 0.12), y, 0.50), (0, 90, 0), p["steel"], n=30, bevel=0.02)
                box((0.03, 1.22, 0.66), (s * (W / 2 + 0.003), y, 0.68), mat=m["blk"], bevel=0.0)
        for s in (-1, 1):
            tube([(s * (W / 2 - 0.1), 0.05, 2.45), (s * (W / 2 + 0.20), -0.16, 2.40), (s * (W / 2 + 0.24), -0.18, 2.1)], 0.025, m["blk"]); box((0.20, 0.07, 0.40), (s * (W / 2 + 0.24), -0.18, 1.98), mat=m["blk"], bevel=0.02)
            cyl(0.12, 0.05, (s * 0.92, -0.01, 0.92), (90, 0, 0), glow("buslamp", "#fff2d0", 3.0), n=24)
    return b


def bolts(m):
    """Flange with big hex bolts right in front of the hero: the nose is bolted on."""
    s = 1.02; q, z = T.ring(s); w, top, bot, n = T.section(s); zc = bot + (top - bot) * 0.47
    st = surf("flange", "#aeb6c2", 0.28, metal=1.0, dirt=0.2, scratch=0.3); br = surf("bbrass", "#e0a83c", 0.22, metal=1.0, dirt=0.15)
    P = np.zeros((4, len(q), 3))
    for i, (ds, k) in enumerate(((0, 1.005), (0, 1.075), (0.16, 1.075), (0.16, 1.005))):
        a, b = T.ring(s + ds); P[i, :, 0] = TX + a * k; P[i, :, 1] = TIP + s + ds; P[i, :, 2] = zc + (b - zc) * k
    land.grid("flange", P, st, closed=True, smooth=False)
    for k in range(9):
        a = math.radians(-30 + 240 * k / 8); d = np.array([math.cos(a), math.sin(a)])
        i = int(np.argmin(np.abs(np.angle(np.exp(1j * (np.arctan2(z - zc, q) - a)))))); p = np.array([TX + q[i] * 1.075, TIP + s + 0.08, zc + (z[i] - zc) * 1.075])
        n_ = Vector((q[i] / w ** 2, 0, (z[i] - zc) / ((top - bot) / 2) ** 2)).normalized(); o = cyl(0.062, 0.06, (0, 0, 0), mat=br, n=6, bevel=0.008); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(n_); o.location = Vector(p) + n_ * 0.025


def outside(m):
    """What the windows, the hole and the open door look out on: trees and grass in the sun."""
    LA = FL.leaf_mat("soA", "#1c4a1a", "#4a9029", "#bfe04a"); LC = FL.leaf_mat("soC", "#2a5a16", "#74a92c", "#e0ec62", trans=0.42); br = FL.bark("sobark")
    TR = [FL.broadleaf("so%d" % i, 3 + i, LA if i else LC, br, h=h, w=w) for i, (h, w) in enumerate(((8.0, 3.7), (9.0, 4.0)))]
    g = np.random.default_rng(5); n = 60
    x = np.concatenate([g.uniform(15, 34, 34), g.uniform(-14, 16, 26)]); y = np.concatenate([g.uniform(-16, 40, 34), g.uniform(52, 90, 26)]); k = g.random(n) < 0.5
    for i, me in enumerate(TR):
        q = k == bool(i); FL.scatter("soT%d" % i, me, np.stack([x[q], y[q], np.where(x[q] > 15, -8.2, -1.5)], 1), g.uniform(0.8, 1.25, q.sum()), g.uniform(0, 6.28, q.sum()))
    gr = surf("sogr", "#5b8f2c", 0.95, dirt=0.3, var=0.3)
    mesh("sog", [(XR + 0.4, -60, -0.3), (90, -60, -9), (90, 120, -9), (XR + 0.4, 120, -0.3)], [(0, 1, 2, 3)], gr); mesh("sog2", [(-60, Y1 + 0.4, -0.2), (XR + 0.4, Y1 + 0.4, -0.2), (XR + 0.4, 130, 7), (-60, 130, 7)], [(0, 1, 2, 3)], gr)


def build():
    m = mats(); p = PR.P(); G = {}
    # floor with painted lanes and sunk rails
    box((XR - XL + 0.8, Y1 - Y0 + 1, 0.2), ((XR + XL) / 2, (Y0 + Y1) / 2, -0.10), mat=m["floor"], bevel=0)
    for x in (TX - 2.35, TX + 2.35, -6.4):
        box((0.12, Y1 - Y0 - 2, 0.008), (x, (Y0 + Y1) / 2, 0.003), mat=m["line"], bevel=0)
    for k in range(9):
        box((2.1, 0.12, 0.008), (TX, Y0 + 3 + 0.8 * k, 0.003), (0, 0, 32), m["line"], bevel=0)
    for x in (-0.72, 0.72):
        box((0.10, Y1 - Y0, 0.03), (TX + x, (Y0 + Y1) / 2, 0.002), mat=m["rail"], bevel=0.006); box((0.05, Y1 - Y0, 0.012), (TX + x * 0.90, (Y0 + Y1) / 2, 0.0), mat=m["blk"], bevel=0)
    kh = int((HOLE[0] - Y0) / BAY)
    wall_side(m, XR, -1, (kh,)); wall_side(m, XL, 1)
    G["hole"] = bay_with_hole(m, kh); G["whole"] = bay_whole(m, kh)
    # end walls
    xr0, W = -1.7, XR - XL
    for y, sg in ((Y1, 1), (Y0, -1)):
        for a, b, z0, z1 in ((XL, TX - 2.5, 0, EAVE), (TX + 2.5, XR, 0, EAVE), (TX - 2.5, TX + 2.5, 5.6, EAVE)):
            box((b - a, 0.2, z1 - z0), ((a + b) / 2, y + sg * 0.1, (z0 + z1) / 2), mat=m["plas"], bevel=0)
        mesh("gab", [(XL - 0.3, y + sg * 0.1, EAVE), (XR + 0.3, y + sg * 0.1, EAVE), (xr0, y + sg * 0.1, 10.9)], [(0, 1, 2)], m["plas"])
        for x in np.linspace(XL, TX - 2.5, 4):
            box((0.3, 0.3, EAVE), (x, y - sg * 0.02, EAVE / 2), mat=m["post"], bevel=0.02)
        for x in (TX - 2.6, TX + 2.6):
            box((0.36, 0.36, 5.8), (x, y - sg * 0.02, 2.9), mat=m["post"], bevel=0.02)
        for z in (1.2, 4.28, EAVE):
            box((TX - 2.6 - XL, 0.26, 0.24), ((TX - 2.6 + XL) / 2, y, z), mat=m["post"], bevel=0.015)
        box((5.6, 0.40, 0.42), (TX, y - sg * 0.02, 5.75), mat=m["post"], bevel=0.02)
    # roof: boards, purlins and king-post trusses
    for a, b in (((XL - 0.6, EAVE + 0.10), (xr0, 10.95)), ((XR + 0.6, EAVE + 0.10), (xr0, 10.95))):
        mesh("roofp", [(a[0], Y0 - 0.5, a[1] + 0.2), (b[0], Y0 - 0.5, b[1] + 0.2), (b[0], Y1 + 0.5, b[1] + 0.2), (a[0], Y1 + 0.5, a[1] + 0.2)], [(0, 1, 2, 3)], m["roof"])
        for u in np.linspace(0.08, 0.95, 7):
            x, z = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; box((0.12, Y1 - Y0, 0.16), (x, (Y0 + Y1) / 2, z + 0.08), mat=m["post"], bevel=0)
    n0 = len(bpy.context.scene.collection.objects)
    for k in range(int((Y1 - Y0) / (2 * BAY)) + 1):
        y = Y0 + 2 * BAY * k
        beam((XL, y, EAVE + 0.10), (XR, y, EAVE + 0.10), 0.26, 0.34, m["post"], 0.02)
        for a in (XL, XR):
            beam((a, y, EAVE + 0.1), (xr0, y, 10.75), 0.20, 0.26, m["post"], 0.015)
        beam((xr0, y, EAVE + 0.1), (xr0, y, 10.8), 0.22, 0.22, m["post"], 0.015)
        for s, a in ((-1, XL), (1, XR)):
            q = (a + xr0) / 2; beam((xr0 + s * 0.05, y, EAVE + 0.3), (q, y, (EAVE + 10.75) / 2), 0.14, 0.16, m["post"], 0.01)
    # lanterns and carp streamers
    LW, LR = lantern(m), lantern(m, True)
    for i, y in enumerate(np.arange(-15.5, 30, 3.4)):
        (LR if i % 2 else LW).put((-1.0, y, 5.45)); (LW if i % 2 else LR).put((-6.2, y, 5.45))
    for i, (c, s) in enumerate((("#2f6fd0", 1.25), ("#e2402c", 1.0), ("#2a2d36", 1.35))):
        carp(c, s, i).put(((-3.6, -2.9, -4.5)[i], (5.6, -7.4, 9.0)[i], 6.0), (0, 0, 20 * i))
    G["high"] = list(bpy.context.scene.collection.objects)[n0:]
    # signs
    quad(2.6, 0.898, (XR - 0.17, HOLE[0], 3.92), (0, 0, -90), picture("safety", TEX + "safety.png", 0.4, coat=0.2, wear=0.05)); box((0.05, 2.72, 1.02), (XR - 0.12, HOLE[0], 3.92), mat=m["post"], bevel=0.01)
    # furniture
    PR.tool_chest("redm").put((-0.35, -2.1, 0), (0, 0, 62)); PR.tool_chest("teal").put((-6.9, 1.2, 0), (0, 0, 88)); PR.bench(2.4).put((-8.2, 5.2, 0), (0, 0, 90)); PR.shelf(2.4, 2.6).put((-8.4, 9.4, 0), (0, 0, 90)); PR.shelf(2.4, 2.6, 7).put((-8.4, -2.4, 0), (0, 0, 90))
    for i, (x, y, c) in enumerate(((-7.9, 12.2, "blue"), (-7.2, 12.7, "redm"), (-7.7, 13.2, "blue"), (4.55, 4.2, "redm"), (4.6, 5.0, "blue"), (-8.2, -6.2, "yel"))):
        PR.drum(c).put((x, y, 0), (0, 0, 40 * i))
    C = PR.crate(); CS = PR.crate(0.7, 0.6, 0.5)
    for x, y, z, a in ((-7.6, -9.0, 0, 8), (-7.7, -8.9, 0.6, -6), (-6.6, -9.3, 0, 20), (-8.0, 16.0, 0, 5), (-7.2, 16.4, 0, -12), (-8.0, 16.1, 0.6, 14), (4.55, -4.4, 0, 6)):
        C.put((x, y, z), (0, 0, a))
    CS.put((4.55, -4.35, 0.6), (0, 0, -14))
    PR.step_ladder(1.25).put((-4.6, 2.6, 0), (0, 0, 130)); PR.cone().put((-0.7, -7.5, 0)); PR.cone().put((4.4, -7.2, 0)); PR.cone().put((-0.7, 3.4, 0))
    PR.gas_bottles().put((4.75, 7.4, 0), (0, 0, -90)); PR.extinguisher().put((XR - 0.12, -4.1, 0.9), (0, 0, -90)); PR.locker(4, "teal").put((-8.5, 21, 0), (0, 0, 90)); PR.bin_(0.29, 0.62).put((-1.3, 1.2, 0))
    # the train itself, and an old one with a round nose for the picture where the others are proud of theirs
    c0 = set(bpy.context.scene.collection.objects); t = T.build(tip=TIP, heading=-1, cars=3); t.location.x = TX; bolts(m); G["long"] = [o for o in bpy.context.scene.collection.objects if o not in c0]
    import round3d
    c0 = set(bpy.context.scene.collection.objects); round3d.build(tip=TIP, heading=-1, cars=3, x=TX); G["round"] = [o for o in bpy.context.scene.collection.objects if o not in c0]
    G["bus"] = [bus(m).put((-2.05, TIP, 0), (0, 0, 0))]
    outside(m)
    # light: sun from the right, sky, and soft fill from the lens side
    world_gradient("#dff0fa", "#5fa9e4", "#7fa050", 1.5); sun(SUN, 9.5, "#ffe2ae", 0.7)
    area((-4.5, -15.5, 6.3), (1.4, -2, 1.4), 5.0, 620, "#fff0d8"); area((-6.5, 6, 6.5), (0.5, 4, 1.0), 6.0, 480, "#ffe8c8"); area((TX + 0.5, 29.0, 5.2), (TX, 10, 2.0), 4.0, 260, "#dff0ff")
    area((3.4, -13.5, 5.4), (2.0, -4, 1.2), 3.5, 260, "#fff4e2")
    V = dict(hole=("hole", "high", "long"), whole=("whole", "high", "long"), bus=("hole", "bus", "long"), round=("whole", "high", "round"), empty=("hole", "high"))

    def pick(v):
        for k, o in G.items():
            on = k in V[v]
            for e in o:
                e.hide_render = not on
                if e.type == "EMPTY":
                    e.instance_type = "COLLECTION" if on else "NONE"
    return pick, dict(bounces=5, diffuse=3, glossy=3, thr=0.04, spp=10)


CAMS = {"1": dict(loc=(0.42, -8.05, 1.80), target=(2.02, -4.55, 1.78), lens=29), "2": dict(loc=(-0.05, -12.6, 8.9), target=(-0.05, 0.9, 0.2), lens=26),
        "3": dict(loc=(0.5, -11.4, 1.0), target=(1.75, -1.0, 2.5), lens=30), "4": dict(loc=(-1.6, -6.5, 1.5), target=(-3.4, -1.0, 1.55), lens=34)}

if __name__ == "__main__":
    import time
    reset(); t = time.time(); pick, q = build(); print("BUILD", round(time.time() - t, 1), flush=True)
    W, H = int(sys.argv[1]), int(sys.argv[2])
    for a in sys.argv[3:]:
        id, v = a.split(":"); pick(v)
        cycles(W, H, 12, bounces=5, diffuse=3, glossy=3); bpy.context.scene.cycles.adaptive_threshold = 0.08; set_cam(CAMS[id])
        t = time.time(); plate("/home/claude/jet/train/pv/shop%s.exr" % id); print("RENDER", id, round(time.time() - t, 1), flush=True)
