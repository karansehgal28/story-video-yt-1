"""Set: a green mountain valley in Japan in early summer, with a railway tunnel under the hill.
build(tip, heading, near) puts everything in; near = (x, y, radius) of the spot in front of the lens that gets grass, ferns and stones."""
import math, os, random, sys, time
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy, cv2
import numpy as np
import kit3d as K
from kit3d import *
import flora as FL
import land
from land import height, slope, fbm, ss, grid, axis, HOUSES
import train3d

TX = -10.7                                                         # shrine gate and steps
SUN = Vector((0.74, 0.36, -0.56)).normalized()                    # morning light from the left, a little from behind the lens
R0, HA = 3.35, 6.9                                                # tunnel: half width, height of the crown


def arch(r=R0, h=HA, n=40, foot=-0.62):
    """Horseshoe: straight legs and a round crown, from the left foot over the top to the right foot."""
    c = h - r
    t = np.linspace(math.pi, 0, n)
    top = np.stack([r * np.cos(t), c + r * np.sin(t)], 1)
    legs = np.linspace(foot, c, 8)[:-1]
    return np.concatenate([np.stack([np.full(7, -r), legs], 1), top, np.stack([np.full(7, r), legs[::-1]], 1)])


def half_open(z, r=R0, h=HA):
    c = h - r
    return r if z <= c else math.sqrt(max(0.0, r * r - (z - c) ** 2))


# ------------------------------------------------------------------ materials
def mats():
    m = {}
    m["stone"] = [surf("st%d" % i, c, 0.82, dirt=0.55, dirt_col="#2f3a24", var=0.22, scale=0.5, bump="plaster_n", bstr=0.9, bscale=1.4) for i, c in enumerate(("#a59d8c", "#968f80", "#b3a995", "#8a857a"))]
    m["ring"] = surf("stR", "#c3b9a4", 0.75, dirt=0.45, dirt_col="#38422a", var=0.15, scale=0.6, bump="plaster_n", bstr=0.7, bscale=1.4)
    m["conc"] = surf("conc", "#a8a59c", 0.8, dirt=0.45, dirt_col="#3a4030", var=0.18, scale=0.25, bump="plaster_n", bstr=0.5, bscale=0.8, drips=0.6)
    m["dark"] = surf("tun", "#34343a", 0.9, dirt=0.6, var=0.2, scale=0.2)
    m["rail"] = surf("rail", "#d6dbe2", 0.16, metal=1.0, dirt=0.05, var=0.05)
    m["rust"] = surf("rust", "#6d4630", 0.75, metal=0.3, dirt=0.4)
    m["slp"] = surf("slp", "#a9a498", 0.85, dirt=0.4, var=0.2)
    m["gravel"] = surf("grav", "#7d7468", 0.95, dirt=0.4, var=0.3, scale=1.2, bump="plaster_n", bstr=1.2, bscale=3.0)
    m["pebble"] = [surf("peb%d" % i, c, 0.9, dirt=0.2, var=0.25, scale=2) for i, c in enumerate(("#8c8274", "#6f675c", "#a89d8b"))]
    m["mast"] = surf("mast", "#8c959c", 0.45, metal=0.6, dirt=0.3)
    m["wire"] = surf("wire", "#23262b", 0.5, metal=0.4, dirt=0)
    m["red"] = surf("torii", "#d8321c", 0.42, dirt=0.22, dirt_col="#4a120a", var=0.08, coat=0.25)
    m["blk"] = surf("tblk", "#1d1d22", 0.5, dirt=0.2)
    m["tile"] = surf("tile", "#59636f", 0.34, dirt=0.35, var=0.20, scale=0.8, coat=0.15)
    m["plas"] = surf("plas", "#efe6d2", 0.85, dirt=0.25, var=0.06, scale=0.4)
    m["wood"] = surf("dwood", "#4a3222", 0.65, dirt=0.3, var=0.2, scale=0.9)
    m["wood2"] = surf("lwood", "#8a6440", 0.65, dirt=0.3, var=0.2, scale=0.9)
    m["shoji"] = glow("shoji", "#ffdfa6", 1.15)
    m["path"] = surf("path", "#a3977f", 0.95, dirt=0.35, var=0.25, scale=0.8, bump="plaster_n", bstr=0.8, bscale=2)
    return m


def ground_mat():
    """Grass, moss, soil on steep cuts; water and young rice on the paddies."""
    m = bpy.data.materials.new("ground"); m.use_nodes = True
    N = Nodes(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    def ns(sc, d=5):
        t = N.add("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = sc; t.inputs["Detail"].default_value = d; N.link(co, t.inputs[0]); return t.outputs[0]
    a, f, q = ns(0.12), ns(1.7), ns(9.0, 3)
    g = N.mixc(N.ramp(a, 0.35, 0.65), lin("#35591c"), lin("#587f28"))
    g = N.mixc(N.math("MULTIPLY", N.ramp(f, 0.40, 0.72), 0.65), g, lin("#86a53c"))
    g = N.mixc(N.math("MULTIPLY", N.ramp(q, 0.52, 0.75), 0.5), g, lin("#274515"))
    at = N.add("ShaderNodeAttribute"); at.attribute_name = "wood"
    g = N.mixc(N.math("MULTIPLY", at.outputs["Fac"], 0.8), g, N.mixc(N.ramp(f, 0.35, 0.7), lin("#2a3f1a"), lin("#4c4a2a")))
    w = N.add("ShaderNodeAttribute"); w.attribute_name = "wet"
    p = N.add("ShaderNodeAttribute"); p.attribute_name = "paddy"
    pc = N.mixc(N.ramp(f, 0.3, 0.7), lin("#86b83a"), lin("#a6cf4c"))
    c = N.mixc(p.outputs["Fac"], g, pc)
    c = N.mixc(w.outputs["Fac"], c, lin("#2b2a1c"))
    N.link(c, b.inputs["Base Color"])
    N.link(N.math("SUBTRACT", 0.92, N.math("MULTIPLY", w.outputs["Fac"], 0.88)), b.inputs["Roughness"])
    N.link(N.math("ADD", 0.25, N.math("MULTIPLY", w.outputs["Fac"], 0.55)), b.inputs["Specular IOR Level"])
    bu = N.add("ShaderNodeBump"); bu.inputs["Distance"].default_value = 0.12
    N.link(N.math("SUBTRACT", 0.55, N.math("MULTIPLY", w.outputs["Fac"], 0.545)), bu.inputs["Strength"]); N.link(f, bu.inputs["Height"]); N.link(bu.outputs[0], b.inputs["Normal"])
    return m


def ridge_mat(name, a, b_, c_):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = Nodes(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    t = N.add("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 0.012; t.inputs["Detail"].default_value = 8; N.link(co, t.inputs[0])
    v = N.add("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 0.11; N.link(co, v.inputs[0])
    c = N.mixc(N.ramp(t.outputs[0], 0.35, 0.65), lin(a), lin(b_)); c = N.mixc(N.math("MULTIPLY", N.ramp(v.outputs[0], 0.75, 0.0), 0.75), c, lin(c_))
    N.link(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Specular IOR Level"].default_value = 0.1
    return m


def fuji_mat():
    m = bpy.data.materials.new("fuji"); m.use_nodes = True
    N = Nodes(m.node_tree); b = m.node_tree.nodes["Principled BSDF"]
    a = N.add("ShaderNodeAttribute"); a.attribute_name = "snow"
    N.link(N.mixc(a.outputs["Fac"], lin("#4a5f78"), lin("#ffffff")), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    return m


# ------------------------------------------------------------------ sky
def sky(path="/home/claude/jet/train/tex/day5.hdr", W=4096, H=2048, seed=23):
    if os.path.exists(path):
        return path
    r = np.random.default_rng(seed)
    el = (0.5 - (np.arange(H) + 0.5) / H) * math.pi; az = ((np.arange(W) + 0.5) / W - 0.5) * 2 * math.pi
    AZ, EL = np.meshgrid(az.astype(np.float32), el.astype(np.float32))
    D = np.stack([np.cos(EL) * np.sin(AZ), np.cos(EL) * np.cos(AZ), np.sin(EL)], -1)
    s = -np.array(SUN, np.float32); cs = np.clip(D @ s, -1, 1); up = np.clip(EL / (math.pi / 2), 0, 1)
    L = lambda h, k=1.0: np.array(lin(h, k)[:3], np.float32)
    st = [(0.0, L("#fff1dc", 1.05)), (0.05, L("#eaf1f2", 0.98)), (0.14, L("#b9dcf0", 0.88)), (0.32, L("#6cb4e6", 0.74)), (0.6, L("#3a86cf", 0.60)), (1.0, L("#2566b0", 0.5))]
    im = np.stack([np.interp(up, [q[0] for q in st], [q[1][c] for q in st]) for c in range(3)], -1).astype(np.float32)
    im += np.exp((cs - 1) * 7)[..., None] * L("#ffdca0", 0.55) + np.exp((cs - 1) * 90)[..., None] * L("#fff0c8", 2.5)

    def noise(X, Y, f, k=64, again=False):
        if not again: noise.G = np.pad(r.random((k, k)).astype(np.float32), ((0, 2), (0, 2)), mode="wrap")
        G = noise.G
        return cv2.remap(G, ((X * f) % k).astype(np.float32), ((Y * f) % k).astype(np.float32), cv2.INTER_CUBIC)
    # heaped clouds sitting low, wisps higher up
    n = np.zeros((H, W), np.float32); a, f = 0.5, 5.0
    wr = np.clip((AZ - math.pi + 0.7) / 0.7, 0, 1); wr = wr * wr * (3 - 2 * wr)           # the right end of the panorama turns into its left end: no seam behind the camera
    for o in range(7):
        q = noise((AZ + 4) * 0.62, (EL + 2) * 1.55, f); n += a * (q * (1 - wr) + wr * noise((AZ - 2 * math.pi + 4) * 0.62, (EL + 2) * 1.55, f, again=True)); a *= 0.53; f *= 2.05
    base = np.exp(-((up - 0.17) / 0.13) ** 2)
    m = np.clip((n - 0.625 + 0.16 * base) / 0.075, 0, 1); m = m * m * (3 - 2 * m)
    dn = np.zeros_like(n); sh = 16; dn[sh:] = n[:-sh]                                   # what sits above a point shades it
    shade = np.clip((dn - 0.44) / 0.24, 0, 1)[..., None]
    cl = L("#fffaf0", 1.60) * (1 - shade) + L("#d3e0ee", 1.02) * shade
    im = im * (1 - 0.93 * m[..., None]) + cl * 0.93 * m[..., None]
    b = np.clip(-EL / 0.03, 0, 1)[..., None]
    im = im * (1 - b) + L("#7f9a74", 0.5) * b
    cv2.imwrite(path, im[..., ::-1].astype(np.float32))
    return path


def world_tex(p, k):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True
    N = Nodes(w.node_tree); N.n.clear()
    e = N.add("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(p)
    mp = N.add("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, -math.pi / 2)
    N.link(N.add("ShaderNodeTexCoord").outputs["Generated"], mp.inputs[0]); N.link(mp.outputs[0], e.inputs[0])
    b = N.add("ShaderNodeBackground"); N.link(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = k
    o = N.add("ShaderNodeOutputWorld"); N.link(b.outputs[0], o.inputs[0])


# ------------------------------------------------------------------ built things
def portal(m, r):
    A = arch(); W, TOP = 6.3, 9.15
    # block wall
    z = -0.62; row = 0
    while z < TOP - 0.05:
        h = 0.56; x = -W - (0.55 if row % 2 else 0)
        while x < W:
            w = r.uniform(0.95, 1.25); a, b = max(x, -W), min(x + w, W); x += w
            for sg, p, q in ((1, max(a, 0.0), b), (-1, max(-b, 0.0), -a)):                    # right half, then the mirrored left half
                if q - p < 0.02:
                    continue
                Z_ = np.linspace(z + 0.012, z + h - 0.012, 7); rr = R0 + 0.31
                xi = np.array([rr if t <= HA - R0 else math.sqrt(max(0.0, rr * rr - (t - HA + R0) ** 2)) for t in Z_])
                lo = np.maximum(p + (0.012 if p > 0 else 0), xi); hi = q - 0.012
                if (hi - lo).max() < 0.08:
                    continue
                lo = np.minimum(lo, hi - 0.004)
                ring_ = [(hi, Z_[0]), (hi, Z_[-1])] + [(lo[i], Z_[i]) for i in range(6, -1, -1)]
                if (lo - lo[0]).std() < 1e-6:
                    ring_ = [(hi, Z_[0]), (hi, Z_[-1]), (lo[0], Z_[-1]), (lo[0], Z_[0])]
                n = len(ring_); y0 = -0.03 + r.uniform(-0.025, 0.025); V = [(sg * X_, y0, t) for X_, t in ring_] + [(sg * X_, 0.87, t) for X_, t in ring_]
                F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
                e = mesh("wallb", V, F if sg < 0 else [f[::-1] for f in F], r.choice(m["stone"]), smooth=40)
                bv = e.modifiers.new("b", "BEVEL"); bv.width = 0.026; bv.segments = 2; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(50)
        z += h; row += 1
    # ring of cut stones and the keystone
    c = HA - R0; n = 17
    for i in range(n):
        t = math.pi * (i + 0.5) / n; key = i == n // 2
        d = 0.80 if key else 0.62
        box((math.pi * (R0 + d / 2) / n - 0.03, 1.15 if key else 1.02, d), ((R0 + d / 2) * math.cos(t), 0.36 - (0.06 if key else 0), c + (R0 + d / 2) * math.sin(t)), (0, 90 - math.degrees(t), 0), m["ring"], bevel=0.045)
    for sg in (-1, 1):
        for k in range(7):
            h = (c + 0.62) / 7
            box((0.60 if k % 2 else 0.76, 1.02, h - 0.03), (sg * (R0 + (0.30 if k % 2 else 0.38)), 0.36, -0.62 + h * (k + 0.5)), mat=m["ring"], bevel=0.045)
    box((2 * W + 0.7, 1.35, 0.42), (0, 0.42, TOP + 0.16), mat=m["ring"], bevel=0.06)
    box((2 * W + 0.3, 1.15, 0.22), (0, 0.42, TOP - 0.16), mat=m["ring"], bevel=0.04)
    # name plate: "Yamabiko" is the Japanese word for a mountain echo
    from PIL import Image, ImageDraw, ImageFont
    p = "/home/claude/jet/train/tex/plate.png"
    box((3.60, 0.10, 1.46), (0, -0.075, 8.12), mat=m["blk"], bevel=0.02)
    quad(3.46, 1.36, (0, -0.135, 8.12), (0, 0, 0), picture("plate", p, rough=0.5, wear=0.12))
    # wing walls that hold the hill back, with a sloping cap
    T = lambda y: 7.25 + 0.84 * y
    for sg in (-1, 1):
        z = -0.62; row = 0
        while z < 7.0:
            y = -0.02 + (0.5 if row % 2 else 0)
            while y > -9.0:
                w = r.uniform(0.95, 1.25); p, q = max(y - w, -9.0) + 0.012, min(y, -0.02) - 0.012; y -= w
                if q - p < 0.1:
                    continue
                Q = [(p, z + 0.012), (q, z + 0.012), (q, z + 0.548), (p, z + 0.548)]; C = []
                for (y1, z1), (y2, z2) in zip(Q, Q[1:] + Q[:1]):
                    d1, d2 = z1 - T(y1), z2 - T(y2)
                    if d1 <= 0:
                        C.append((y1, z1))
                    if d1 * d2 < 0:
                        k = d1 / (d1 - d2); C.append((y1 + (y2 - y1) * k, z1 + (z2 - z1) * k))
                if len(C) < 3:
                    continue
                n = len(C); o = r.uniform(-0.02, 0.02); x0, x1 = sg * 5.72 - 0.31 + o, sg * 5.72 + 0.31 + o
                e = mesh("wb", [(x0, a_, b_) for a_, b_ in C] + [(x1, a_, b_) for a_, b_ in C], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], r.choice(m["stone"]), smooth=40)
                bv = e.modifiers.new("b", "BEVEL"); bv.width = 0.028; bv.segments = 2; bv.limit_method = "ANGLE"
            z += 0.56; row += 1
        for i in range(8):
            y = -0.55 - 1.07 * i; box((0.88, 1.07 * 1.306 - 0.025, 0.17), (sg * 5.72, y, T(y) + 0.07), (math.degrees(math.atan(0.84)), 0, 0), m["ring"], bevel=0.035)
        box((0.95, 0.95, 1.45), (sg * 5.72, -9.35, 0.02), mat=m["ring"], bevel=0.05); box((1.18, 1.18, 0.20), (sg * 5.72, -9.35, 0.83), mat=m["ring"], bevel=0.05)
    # lining
    Y = np.array([0.7, 3, 8, 16, 30, 50, 80, 130]); P = np.zeros((len(Y), len(A), 3))
    for i, y in enumerate(Y):
        P[i, :, 0], P[i, :, 1], P[i, :, 2] = A[:, 0] * 0.995, y, A[:, 1]
    grid("lining", P, m["dark"]); box((8, 0.2, 9), (0, 129, 3), mat=m["blk"])
    box((7, 130, 0.2), (0, 65.5, -0.72), mat=m["dark"])
    lm = glow("tlamp", "#ffc46a", 5.0)
    for y in (14, 26, 40, 56, 76, 100):
        box((0.08, 0.5, 0.12), (-R0 + 0.12, y, 3.1), mat=lm, bevel=0)


def track(m, r, y0=-330, y1=128):
    prof = [(-3.1, -0.95), (-2.35, -0.40), (-1.6, -0.24), (1.6, -0.24), (2.35, -0.40), (3.1, -0.95)]
    P = np.zeros((90, 6, 3)); Y = np.linspace(y0, y1, 90)
    for i, y in enumerate(Y):
        for j, (a, b) in enumerate(prof):
            P[i, j] = (a, y, b)
    grid("bed", P, m["gravel"], flip=True)
    with Bag("sleeper", False) as b:
        box((2.5, 0.26, 0.20), (0, 0, -0.27), mat=m["slp"], bevel=0.02)
        for x in (-0.72, 0.72):
            box((0.34, 0.17, 0.05), (x, 0, -0.165), mat=m["rust"], bevel=0.01)
    for i, y in enumerate(np.arange(-200, 40, 0.62)):
        b.put((0, y, 0))
    for x in (-0.72, 0.72):
        box((0.14, y1 - y0, 0.03), (x, (y0 + y1) / 2, -0.150), mat=m["rust"], bevel=0)
        box((0.025, y1 - y0, 0.13), (x, (y0 + y1) / 2, -0.09), mat=m["rust"], bevel=0)
        box((0.075, y1 - y0, 0.045), (x, (y0 + y1) / 2, -0.022), mat=m["rail"], bevel=0.008)


def pebbles(m, r, near):
    x0, y0, R = near
    g = np.random.default_rng(4)
    for k, mt in enumerate(m["pebble"]):
        V = FL.sphere_dirs(26, np.random.default_rng(k)) * np.array([1, 0.8, 0.62]) * 0.5
        import bmesh
        bm = bmesh.new()
        for v in V:
            bm.verts.new(v)
        bmesh.ops.convex_hull(bm, input=bm.verts); me = bpy.data.meshes.new("peb"); bm.to_mesh(me); bm.free(); me.materials.append(mt)
        n = 15000; y = g.uniform(y0 - R, min(y0 + R, 3), n); x = g.uniform(-3.0, 3.0, n); ax = np.abs(x)
        z = np.interp(ax, [0, 1.6, 2.35, 3.1], [-0.25, -0.25, -0.40, -0.95])
        ok = ~((np.abs(((y + 200) % 0.62) - 0.31) > 0.17) & (ax < 1.3) & (g.random(n) < 0.93)) & (np.abs(ax - 0.72) > 0.10)
        P = np.stack([x, y, z], 1)[ok]
        FL.scatter("pebs%d" % k, me, P, g.uniform(0.05, 0.12, len(P)), g.uniform(0, 6.28, len(P)))


def masts(m, wires=True):
    for y in (-19, -64, -100, -136, -172, -208):
        x = 3.95
        cyl(0.13, 7.6, (x, y, 3.0), mat=m["mast"], n=20, r2=0.10)
        rod((x, y, 6.3), (0.15, y, 5.95), 0.035, m["mast"]); rod((x, y, 5.1), (0.15, y, 5.95), 0.030, m["mast"]); rod((x, y, 5.1), (0.9, y, 5.32), 0.022, m["mast"])
        for q in ((x - 0.25, y, 6.28), (x - 0.25, y, 5.2)):
            for k in range(4):
                cyl(0.075, 0.035, (q[0] - 0.07 * k, q[1], q[2] - 0.02 * k), (0, 90, 0), m["red"], n=14)
        rod((0.25, y, 5.95), (0.05, y, 5.18), 0.016, m["wire"])
    if not wires:
        return
    Y = [8, -19, -64, -100, -136, -172, -208]
    rod((0, 60, 5.15), (0, -330, 5.15), 0.011, m["wire"], n=6)
    for a, b in zip(Y, Y[1:]):
        P = [(0, a + (b - a) * u, 5.95 - 0.55 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 13)]
        tube(P, 0.011, m["wire"], res=2)
        for q in P[1:-1:2]:
            rod(q, (0, q[1], 5.15), 0.006, m["wire"], n=5)


def roof(w, d, h, ov, m, y0=0.0, name="roof"):
    """Tiled gable roof, slightly hollow, with round tile ribs, ridge and end tiles."""
    nx = int((w + 2 * ov) / 0.045); X = np.linspace(-w / 2 - ov, w / 2 + ov, nx)
    rib = 0.030 * np.abs(np.sin(X * math.pi / 0.27)) ** 0.7
    for sg in (-1, 1):
        U = np.linspace(0, 1, 26); P = np.zeros((26, nx, 3))
        for i, u in enumerate(U):
            st = 0.018 * ((u * 13) % 1)
            P[i, :, 0] = X; P[i, :, 1] = sg * (d / 2 + ov) * u; P[i, :, 2] = y0 + h * (1 - u) ** 1.22 + rib - st + 0.10 * (X / (w / 2 + ov)) ** 4 * u
        grid(name, P, m["tile"], flip=sg > 0)
        box((w + 2 * ov, 0.07, 0.13), (0, sg * (d / 2 + ov - 0.02), y0 - 0.045), mat=m["wood"], bevel=0.01)
    for k in range(3):
        box((w + 2 * ov + 0.05 - 0.03 * k, 0.34 - 0.07 * k, 0.085), (0, 0, y0 + h + 0.05 + 0.085 * k), mat=m["tile"], bevel=0.02)
    cyl(0.085, w + 2 * ov + 0.12, (0, 0, y0 + h + 0.33), (0, 90, 0), m["tile"], n=16)
    for sg in (-1, 1):
        box((0.12, 0.46, 0.50), (sg * (w / 2 + ov + 0.03), 0, y0 + h + 0.18), mat=m["tile"], bevel=0.05)
        V = [(sg * w / 2, -d / 2, y0 - 0.05), (sg * w / 2, d / 2, y0 - 0.05)] + [(sg * w / 2, d / 2 * u, y0 + h * (1 - abs(u) * (d / 2) / (d / 2 + ov)) ** 1.22 - 0.06) for u in np.linspace(1, -1, 15)]
        mesh("gab", V, [tuple(range(len(V)))[::sg]], m["plas"])


def farmhouse(m, name="house", w=9.5, d=6.2):
    with Bag(name, False) as b:
        box((w + 0.5, d + 0.5, 0.7), (0, 0, -0.15), mat=m["stone"][0], bevel=0.05)
        box((w, d, 2.7), (0, 0, 1.55), mat=m["plas"], bevel=0.01)
        for sx in np.linspace(-w / 2, w / 2, 6):
            for sy in (-1, 1):
                box((0.17, 0.10, 2.75), (sx, sy * (d / 2 + 0.02), 1.55), mat=m["wood"], bevel=0.01)
        for sy in np.linspace(-d / 2, d / 2, 4):
            for sx in (-1, 1):
                box((0.10, 0.17, 2.75), (sx * (w / 2 + 0.02), sy, 1.55), mat=m["wood"], bevel=0.01)
        for z in (0.28, 2.05, 2.86):
            box((w + 0.08, d + 0.08, 0.13), (0, 0, z), mat=m["wood"], bevel=0.01)
        for sy in (-1, 1):
            for i in range(5):
                x = -w / 2 + w / 5 * (i + 0.5)
                if i in (1, 2, 3):
                    box((w / 5 - 0.2, 0.05, 1.62), (x, sy * (d / 2 + 0.015), 1.17), mat=m["shoji"], bevel=0)
                    for q in np.linspace(-0.5, 0.5, 5):
                        box((0.028, 0.05, 1.62), (x + q * (w / 5 - 0.24), sy * (d / 2 + 0.035), 1.17), mat=m["wood"], bevel=0)
                    for q in np.linspace(0.45, 1.85, 5):
                        box((w / 5 - 0.2, 0.05, 0.028), (x, sy * (d / 2 + 0.035), q), mat=m["wood"], bevel=0)
        for sx in (-1, 1):
            box((0.05, 1.3, 0.9), (sx * (w / 2 + 0.015), 0.3, 1.45), mat=m["shoji"], bevel=0)
            for q in (-0.45, 0, 0.45):
                box((0.05, 0.03, 0.9), (sx * (w / 2 + 0.035), 0.3 + q, 1.45), mat=m["wood"], bevel=0)
        box((w - 0.6, 1.0, 0.09), (0, -d / 2 - 0.55, 0.36), mat=m["wood2"], bevel=0.015)
        for x in np.linspace(-w / 2 + 0.5, w / 2 - 0.5, 5):
            rod((x, -d / 2 - 0.98, -0.3), (x, -d / 2 - 0.98, 2.3), 0.055, m["wood"])
        P = np.zeros((8, int(w / 0.045), 3)); X = np.linspace(-w / 2 - 0.2, w / 2 + 0.2, P.shape[1])
        for i, u in enumerate(np.linspace(0, 1, 8)):
            P[i, :, 0], P[i, :, 1], P[i, :, 2] = X, -d / 2 - 1.35 * u, 2.78 - 0.45 * u + 0.028 * np.abs(np.sin(X * math.pi / 0.27)) ** 0.7
        grid("hisashi", P, m["tile"])
        roof(w, d, 2.55, 0.85, m, 3.0)
    return b


def torii(m, x, y, z, s=1.0, rot=0.0):
    with Bag("torii", False) as b:
        for sg in (-1, 1):
            rod((sg * 1.62, 0, -0.3), (sg * 1.45, 0, 3.75), 0.165, m["red"], n=28)
            cyl(0.235, 0.55, (sg * 1.61, 0, 0.12), mat=m["blk"], n=28, bevel=0.03)
        box((3.75, 0.20, 0.30), (0, 0, 2.95), mat=m["red"], bevel=0.02)
        for zz, h, w, mt in ((3.78, 0.26, 4.3, m["red"]), (4.03, 0.24, 4.95, m["red"]), (4.20, 0.11, 5.15, m["blk"])):
            X = np.linspace(-w / 2, w / 2, 25); P = np.zeros((25, 4, 3)); lift = 0.30 * (np.abs(X) / 2.5) ** 2.4; dp = 0.20 if mt is m["red"] else 0.27
            for j, (a, c) in enumerate(((-dp, 0), (dp, 0), (dp, h), (-dp, h))):
                P[:, j, 0], P[:, j, 1], P[:, j, 2] = X, a, zz + c + lift
            o = grid("kas", P, mt, closed=True, smooth=False); o.data.flip_normals()
            for sg in (-1, 1):
                l = 0.30 * (w / 5) ** 2.4; box((0.02, 2 * dp, h), (sg * w / 2, 0, zz + h / 2 + l), mat=mt, bevel=0)
        box((0.50, 0.10, 0.72), (0, -0.05, 3.44), mat=surf("gold", "#d8a93c", 0.35, metal=0.7, dirt=0.2), bevel=0.02); box((0.38, 0.12, 0.60), (0, -0.06, 3.44), mat=m["blk"], bevel=0.02)
    b.put((x, y, z), (0, 0, rot), s)


def lantern(m):
    with Bag("toro", False) as b:
        s = m["stone"][3]
        cyl(0.34, 0.20, (0, 0, 0.06), mat=s, n=6, bevel=0.02); cyl(0.13, 0.95, (0, 0, 0.62), mat=s, n=18); cyl(0.30, 0.14, (0, 0, 1.14), mat=s, n=6, bevel=0.02)
        cyl(0.20, 0.34, (0, 0, 1.38), mat=m["shoji"], n=6)
        for k in range(6):
            t = math.pi / 3 * k; box((0.06, 0.06, 0.36), (0.20 * math.cos(t), 0.20 * math.sin(t), 1.38), (0, 0, 60 * k), s, bevel=0.01)
        cyl(0.46, 0.24, (0, 0, 1.67), mat=s, n=6, r2=0.12, bevel=0.02); ball(0.095, (0, 0, 1.87), s)
    return b


def steps(m, r, x, y, n=22):
    """Mossy stone steps from the torii up into the forest."""
    for i in range(n):
        yy = y + 0.42 * i; z = float(height(x, yy))
        box((2.0 + r.uniform(-0.1, 0.1), 0.46, 0.30), (x + r.uniform(-0.04, 0.04), yy, z + 0.02), (0, 0, r.uniform(-1.5, 1.5)), r.choice(m["stone"]), bevel=0.035)


# ------------------------------------------------------------------ plants
def in_house(x, y, pad=0.0):
    k = np.zeros(np.shape(x), bool)
    for hx, hy, _, s in HOUSES:
        k |= np.hypot(x - hx, y - hy) < 7.2 * s + pad
    return k


def plants(near, dens=1.0, quick=False, clear=()):
    g = np.random.default_rng(21)
    br = FL.bark(); br2 = FL.bark("bark2", "#6a4a38")
    LA = FL.leaf_mat("lfA", "#1c4a1a", "#4a9029", "#bfe04a"); LB = FL.leaf_mat("lfB", "#0f3a22", "#2a6b38", "#7fb24c", trans=0.22)
    LC = FL.leaf_mat("lfC", "#2a5a16", "#74a92c", "#e0ec62", trans=0.42); LM = FL.leaf_mat("lfBm", "#3a6a1c", "#86b83a", "#d8ee7a", trans=0.45)
    GR = FL.leaf_mat("lfG", "#2c5f1c", "#68a82e", "#cfe862", trans=0.4); RI = FL.leaf_mat("lfR", "#5a8f22", "#9fd23a", "#e2f77a", trans=0.45, vary=0.05)
    HB = FL.leaf_mat("flH", "#3f4fd0", "#7a8df4", "#d9dcff", trans=0.2, vary=0.16)
    ST = surf("bstem", "#8fae45", 0.35, dirt=0.15, var=0.15)
    TR = [FL.broadleaf("b%d" % i, 3 + i, LA if i % 2 else LC, br, h=h, w=w) for i, (h, w) in enumerate(((8.0, 3.7), (9.5, 4.0), (7.0, 3.5), (8.6, 3.4)))]
    CE = [FL.cedar("c%d" % i, 40 + i, LB, br2, h=h, w=w) for i, (h, w) in enumerate(((17, 2.5), (19, 2.7), (15, 2.3)))]
    BM = [FL.bamboo("bm%d" % i, 60 + i, LM, ST) for i in range(3)]
    BU = [FL.bush("bu%d" % i, 70 + i, (LA, LC, LA)[i]) for i in range(3)]
    HY = [FL.bush("hy%d" % i, 80 + i, LA, flower=HB, nf=30, size=0.095) for i in range(3)]
    GS = [FL.blades("gs%d" % i, 90 + i, GR) for i in range(3)]; GL = FL.blades("gl", 95, GR, n=60, h=0.9, r=0.3, w=0.02, lean=0.8)
    FN = [FL.fern("fn%d" % i, 97 + i, GR) for i in range(2)]; RC = FL.blades("rc", 99, RI, n=18, h=0.52, r=0.09, w=0.014, lean=0.35)

    def put(name, ms, x, y, s, sink=0.0, z=None, nrm=None):
        if len(x) == 0:
            return                                              # nothing of this kind grows near this camera
        z = height(x, y) if z is None else z
        k = g.integers(len(ms), size=len(x))
        for i, me in enumerate(ms):
            q = k == i
            if q.any():
                FL.scatter(name + str(i), me, np.stack([x[q], y[q], z[q] - sink], 1), s[q], g.uniform(0, 6.28, q.sum()), None if nrm is None else nrm[q])

    # forest on every slope, on a jittered grid so the crowns sit side by side
    def field(x0, x1, y0, y1, st):
        X, Y = np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)); X = X + g.uniform(-0.42, 0.42, X.shape) * st; Y = Y + g.uniform(-0.42, 0.42, Y.shape) * st
        return X.ravel(), Y.ravel()
    x, y = field(-140, 140, -175, 330, 3.9 / math.sqrt(dens)); z = height(x, y); sl = slope(x, y)
    wood = (z > 2.2) & ((x > 12.5) | (y > 4)) & ~((np.abs(x) < 9.5) & (y < 3)) & ~in_house(x, y, 1.5) & ~((np.abs(x - TX) < 2.3) & (y < 12))
    wood |= (x < -106) & (z > -13)
    edge = (~wood) & (x < -12) & (sl > 0.5) & (g.random(len(x)) < 0.02)
    cedar = fbm(x, y, 0.017, 71, 2) > 0.02
    keep = wood
    for cx, cy, cr in clear:
        keep &= np.hypot(x - cx, y - cy) > cr
    q = keep & cedar; put("Fc", CE, x[q], y[q], g.uniform(0.62, 1.05, q.sum()), 0.3)
    q = keep & ~cedar; put("Fb", TR, x[q], y[q], g.uniform(0.75, 1.30, q.sum()), 0.6)
    q = edge; put("Fe", TR, x[q], y[q], g.uniform(0.5, 0.8, q.sum()), 0.2)
    # bamboo beside the line
    x = g.uniform(12.0, 25, 62); y = g.uniform(-27, -9, 62); q = height(x, y) > 0.0; put("Bm", BM, x[q], y[q], g.uniform(0.8, 1.15, q.sum()), 0.1)
    # shrubs that soften every edge
    x, y = field(-22, 24, -80, 14, 1.35); z = height(x, y); n = fbm(x, y, 0.13, 77, 2)
    q = (((x > 7.4) & (x < 15)) | ((np.abs(x) > 6.6) & (y > -10) & (z > 0.4))) & (n > -0.12) & ~((np.abs(x - TX) < 1.7)) & (y < 9) & ~in_house(x, y)
    put("Bu", BU, x[q], y[q], g.uniform(0.7, 1.5, q.sum()), 0.12)
    x, y = field(-34, 34, -44, 34, 1.9); z = height(x, y); q = (z > 1.0) & ((x > 9) | (y > 3)) & (g.random(len(x)) < 0.75) & ~((np.abs(x) < 9.5) & (y < 3.4)) & ~((np.abs(x - TX) < 1.7) & (y < 9)) & ~in_house(x, y)
    put("Bw", BU, x[q], y[q], g.uniform(0.9, 1.9, q.sum()), 0.12)
    # hydrangeas along the railway, as on Japan's mountain lines
    y = np.concatenate([np.arange(-78, -10.5, 1.25), np.arange(-78, -2, 1.5)]); x = np.concatenate([np.full(54, 6.6), np.full(len(y) - 54, -7.9)]) + g.normal(0, 0.35, len(y)); y = y + g.normal(0, 0.3, len(y))
    q = (fbm(x, y, 0.10, 79, 2) > -0.16) & ~((x < 0) & (y > -19) & (y < -3.0)); put("Hy", HY, x[q], y[q], g.uniform(0.9, 1.35, q.sum()), 0.05)
    # on top of the tunnel mouth
    x = g.uniform(-6.6, 6.6, 46); y = g.uniform(1.4, 3.4, 46); put("Bt", BU + HY[:1], x, y, g.uniform(0.7, 1.2, 46), 0.15)
    x = g.uniform(-6.4, 6.4, 170); y = g.uniform(0.55, 1.2, 170); put("Ft", FN + GS[:2], x, y, g.uniform(0.6, 1.25, 170), 0, z=np.full(170, 9.36))
    # grass, ferns
    X0, Y0, R = near
    n = int(56000 * (0.4 if quick else 1)); a, q = g.uniform(0, 6.28, n), R * np.sqrt(g.random(n)); x, y = X0 + q * np.cos(a), Y0 + q * np.sin(a)
    _, flat, _ = land.terrace(x, y); pad = (x < -15) & (flat > 0.02) & (height(x, y) < 0.5)
    ok = (np.abs(x) > 3.15) & ~((np.abs(x) > 5.3) & (np.abs(x) < 6.3) & (y > -10.2)) & (y < 0) | (np.abs(x) > 6.3) & (y > -10); ok &= ~pad & ~in_house(x, y, -1.8) & (height(x, y) > -11.5)
    w = ok & (np.abs(x - TX) < 1.0) & (y > -7.6); ok &= ~w
    path_ = (np.abs(x + 4.6) < 0.75); ok &= ~(path_ & (g.random(n) < 0.90))
    put("Gs", GS, x[ok], y[ok], g.uniform(0.45, 1.0, ok.sum()) * np.where(path_[ok], 0.4, 1))
    n = int(n * 0.05); a, q = g.uniform(0, 6.28, n), R * np.sqrt(g.random(n)); x, y = X0 + q * np.cos(a), Y0 + q * np.sin(a)
    ok = ((x > 6.3) | ((x < -6.8) & (y > -9.5))) & (height(x, y) > -0.9) & ~((np.abs(x - TX) < 1.2)) & ~in_house(x, y); put("Fn", FN + [GL], x[ok], y[ok], g.uniform(0.7, 1.3, ok.sum()))
    fw = [FL.daisy("dz%d" % i, i, surf("pt%d" % i, c, 0.6, dirt=0, var=0.05), surf("yk", "#ffc21a", 0.6, dirt=0, var=0), GR) for i, c in enumerate(("#ffffff", "#ffe25a", "#ff9fc4"))]
    c_ = g.uniform(-1, 1, (46, 2)) * R * 0.8 + np.array([X0, Y0]); i = g.integers(46, size=1500); x, y = c_[i, 0] + g.normal(0, 0.9, 1500), c_[i, 1] + g.normal(0, 0.9, 1500)
    ok = (np.abs(x) > 5.9) & ~((np.abs(x) < 6.6) & (y > -10.4)) & ~in_house(x, y) & (height(x, y) > -1.75) & (np.abs(x - TX) > 1.5) & (x > -21); put("Dz", fw, x[ok], y[ok], g.uniform(0.75, 1.25, ok.sum()))
    # rice in rows
    X, Y = np.meshgrid(np.arange(-82, -15, 0.62), np.arange(-95, 95, 0.40)); x, y = X.ravel(), Y.ravel()
    z, flat, lv = land.terrace(x, y); ok = (flat > 0.9) & (np.abs(height(x, y) - z) < 0.12) & ~in_house(x, y, -0.6)
    x, y, z = x[ok] + g.normal(0, 0.03, ok.sum()), y[ok] + g.normal(0, 0.03, ok.sum()), z[ok]; dry = (lv[ok] % 3) == 1
    FL.scatter("Rc", RC, np.stack([x, y, z - 0.02], 1), g.uniform(0.75, 1.15, len(x)) * np.where(dry, 1.25, 0.85), g.uniform(0, 6.28, len(x)))
    # ivy hanging over the wall
    P, D, S, NR, U = [], [], [], [], []
    for k in range(64):
        vx = g.uniform(-6.2, 6.2) if k < 40 else g.choice((-1, 1)) * g.uniform(3.8, 6.2)
        L_ = g.uniform(0.6, 2.3) if abs(vx) < 3.4 else g.uniform(1.2, 6.0)
        m_ = int(L_ * 34); zz = 9.38 - L_ * g.random(m_) ** 0.85; xx = vx + 0.22 * np.sin(zz * 2.1 + k) + g.normal(0, 0.12, m_)
        k_ = (np.abs(xx) > np.array([half_open(min(q, HA - .01)) if q < HA else 0 for q in zz]) + 0.5) & ~((np.abs(xx) < 2.05) & (zz > 7.2) & (zz < 9.05))
        xx, zz = xx[k_], zz[k_]; m_ = len(xx)
        P.append(np.stack([xx, -0.10 - g.uniform(0, 0.10, m_) - 0.28 * (zz > 8.95), zz], 1)); d = g.normal(0, 0.5, (m_, 3)) + np.array([0, -1.0, 0.25]); D.append(d / np.linalg.norm(d, axis=1, keepdims=True))
        S.append(g.uniform(0.07, 0.13, m_)); NR.append(np.tile([0, -0.9, 0.45], (m_, 1))); U.append(np.stack([g.random(m_), g.uniform(0.25, 1, m_)], 1))
    P, D, S, NR, U = (np.concatenate(q) for q in (P, D, S, NR, U))
    me = FL.build_cards("ivy", [(*FL.leaves(P, D, S * 1.12, NR, U, g), 0)], [LA]); link(bpy.data.objects.new("ivy", me))
    return dict(TR=TR, CE=CE, LA=LA, LB=LB, LC=LC)


def ridges(pl):
    """Layers of mountains going up the valley."""
    g = np.random.default_rng(8)
    LP = [FL.lump("lp%d" % i, i, (pl["LA"], pl["LB"], pl["LB"], pl["LC"])[i]) for i in range(4)]
    SP = [FL.cedar("spk%d" % i, 200 + i, pl["LB"], K._mat["bark2"], h=14, w=2.6, tiers=14) for i in range(2)]
    # name, distance, depth, height, x range, gap position, gap width, spacing, tree size
    Q = [("r1", 420, 190, 88, (-620, 560), -181, 70, 6.6, 1.10), ("r2", 780, 310, 176, (-1000, 800), -318, 110, 8.6, 1.42), ("r3", 1400, 500, 335, (-1700, 1100), -556, 200, 11.8, 1.95), ("r4", 2500, 850, 660, (-3000, 1800), -980, 380, 20, 3.3)]
    cols = [("#2f5f2a", "#3f7430", "#6b9a3c"), ("#2c5c34", "#3a6e3a", "#5f9046"), ("#2f6044", "#3f7450", "#5c8c56"), ("#3a6a5a", "#46786a", "#5c8c7a")]
    for i, (nm, D, W, H, (xa, xb), gx, gw, sp, ts) in enumerate(Q):
        def hz(x, y, H=H, D=D, W=W, gx=gx, gw=gw, i=i):
            wx = x + 0.10 * W * fbm(x, y, 1.1 / W, 230 + i, 2)
            rg = 1 - 2.0 * np.abs(fbm(wx, y * 0.42, 2.3 / W, 30 + 5 * i, 4))                      # spurs and gullies running down
            prof = 0.74 + 0.72 * fbm(x, 0 * y + 17 * i, 1.35 / W, 130 + i, 4)
            az = np.degrees(np.arctan2(x - EYE[0], D - EYE[1])); far = math.hypot(D - EYE[1], 1)
            for a_, e_, w_ in PEAKS.get(D, ()):                                                    # peaks placed where the wide view has room for them
                prof = np.maximum(prof, (far * math.tan(math.radians(e_)) + EYE[2] + 16) / H * np.exp(-np.abs((az - a_) / w_) ** 1.25) * (1 + 0.22 * fbm(x, 0 * y, 5.0 / W, 330 + i, 3)))
            v = 1 - 0.86 * np.exp(-np.abs((x - gx - 0.10 * W * np.sin(y * 3 / W)) / gw) ** 2.4)
            return -16 + H * prof * v * ss(D - W, D, y) ** 0.85 * (0.66 + 0.52 * np.clip(rg, 0, 1)) * (1 - 0.7 * ss(D, D + W, y))
        st = W / 110
        X, Y = np.meshgrid(np.arange(xa, xb, st), np.arange(D - W, D + W * 0.7, st)); Z = hz(X, Y)
        grid(nm, np.stack([X, Y, Z], -1), ridge_mat(nm, *cols[i]))
        X, Y = np.meshgrid(np.arange(xa, xb, sp), np.arange(D - W, D + W * 0.22, sp)); X, Y = (X + g.uniform(-.45, .45, X.shape) * sp).ravel(), (Y + g.uniform(-.45, .45, X.shape) * sp).ravel()
        Z = hz(X, Y); q = Z > -9; X, Y, Z = X[q], Y[q], Z[q]; k = g.random(len(X)); c = fbm(X, Y, 1.6 / W, 66 + i, 2) > 0.03
        for j, me in enumerate(LP):
            q = ~c & (k * 4 // 1 == j); FL.scatter(nm + "l%d" % j, me, np.stack([X, Y, Z - 0.5 * ts], 1)[q], ts * g.uniform(0.75, 1.25, q.sum()), g.uniform(0, 6.28, q.sum()))
        for j, me in enumerate(SP):
            q = c & (k * 2 // 1 == j); FL.scatter(nm + "s%d" % j, me, np.stack([X, Y, Z - 1.0 * ts], 1)[q], ts * 0.85 * g.uniform(0.7, 1.2, q.sum()), g.uniform(0, 6.28, q.sum()))
    # Mount Fuji far behind
    R = np.linspace(0, 1, 70); T = np.linspace(0, 2 * math.pi, 240, endpoint=False)
    RR, TT = np.meshgrid(R, T, indexing="ij"); hh = 2050 * (np.clip((1 - RR), 0, 1) ** 1.95); hh = np.minimum(hh, 2050 * 0.90 + 14 * np.sin(TT * 5) + 9 * np.sin(TT * 11))
    n = fbm(TT * 30, RR * 3, 1.0, 55, 4)
    hh = hh + 60 * n * RR * (1 - RR) * 4
    sn = np.clip((hh / 2050 - 0.60 + 0.20 * n) / 0.05, 0, 1)
    grid("fuji", np.stack([FUJI[0] + 5000 * RR * np.cos(TT), FUJI[1] + 5000 * RR * np.sin(TT), hh - 30], -1), fuji_mat(), closed=True, attrs=dict(snow=sn))


EYE = (16, -92, 34)                                                 # the wide view
PEAKS = {780: ((-7.5, 10.6, 11.0), (-31, 10.0, 7.0)), 1400: ((3.0, 13.2, 10.0), (-35, 13.0, 8)), 2500: ((-5.0, 15.2, 9.0), (10, 16.4, 9), (-37, 15, 8))}
FUJI = [-3590.0, 9300.0]


def ground():
    """Near land: fine near the line, coarser up the hills."""
    G = ground_mat()
    X = axis((-140, -84, 1.6), (-84, -15, 0.36), (-15, 16, 0.40), (16, 140, 1.5)); Y = axis((-180, -100, 1.4), (-100, 12, 0.42), (12, 100, 0.62), (100, 335, 2.0))
    xx, yy = np.meshgrid(X, Y); Z = height(xx, yy); tz, flat, lv = land.terrace(xx, yy)
    on = (xx < -15) & (np.abs(Z - tz) < 0.12); fl = np.where(on, flat, 0)
    kind = np.mod(lv, 3)
    wet = np.where(kind != 1, fl, 0); wet = np.where((xx < -84) & (Z < -13.6), 1.0, wet)
    pad = np.where(kind == 1, fl, 0); wd = np.maximum(ss(1.0, 5.0, Z) * ((xx > 12) | (yy > 0)), 0.75 * (1 - ss(5.2, 6.2, np.abs(xx))))
    k = (yy[:-1, :-1] < 0.7) & (yy[1:, 1:] >= 0.7) & (np.abs(xx[:-1, :-1]) < 5.7) & (np.abs(xx[1:, 1:]) < 5.7)
    grid("land", np.stack([xx, yy, Z], -1), G, drop=k, attrs=dict(wet=wet, paddy=pad, wood=wd))


# ------------------------------------------------------------------ station
SY0, SY1, SZ = -135.0, -101.5, 1.08                                 # platform along the right side of the track


def station(m):
    TEX = "/home/claude/jet/train/tex/"
    plat = surf("plat", "#b9b4a8", 0.55, coat=0.12, dirt=0.35, var=0.10, scale=0.5); tac = surf("tact", "#f6c21a", 0.5, dirt=0.25); wht = surf("pwht", "#f3f1ea", 0.4, coat=0.2, dirt=0.15); grn = surf("pgrn", "#2f7d54", 0.4, coat=0.2, dirt=0.2); stl = surf("pstl", "#dfe3e6", 0.35, metal=0.3, dirt=0.15)
    yc, L = (SY0 + SY1) / 2, SY1 - SY0; x0, x1 = 1.86, 7.4
    box((x1 - x0, L, 0.30), ((x0 + x1) / 2, yc, SZ - 0.15), mat=plat, bevel=0.02); box((x1 - x0 - 0.5, L - 0.4, 1.9), ((x0 + x1) / 2 + 0.25, yc, SZ - 1.2), mat=m["conc"], bevel=0)
    box((0.10, L, 0.012), (x0 + 0.06, yc, SZ + 0.003), mat=wht, bevel=0)
    for k in range(int(L / 0.42)):
        box((0.40, 0.40, 0.012), (x0 + 0.92, SY0 + 0.25 + 0.42 * k, SZ + 0.004), mat=tac, bevel=0.004)
    with Bag("tdots", False) as b:
        for i in range(4):
            for j in range(4):
                cyl(0.022, 0.012, (-0.15 + 0.10 * i, -0.15 + 0.10 * j, 0.012), mat=tac, n=10)
    for k in range(int(L / 0.42)):
        b.put((x0 + 0.92, SY0 + 0.25 + 0.42 * k, SZ + 0.004))
    # canopy on green posts
    for y in np.arange(SY0 + 3, SY1 - 1, 5.6):
        box((0.20, 0.20, 3.3), (5.2, y, SZ + 1.65), mat=grn, bevel=0.02)
        for sx in (-1, 1):
            beam((5.2, y, SZ + 2.35), (5.2 + sx * 1.5, y, SZ + 3.28), 0.12, 0.12, grn, 0.01)
        beam((2.5, y, SZ + 3.36), (7.6, y, SZ + 3.36), 0.13, 0.20, grn, 0.01)
    P = np.zeros((2, 70, 3)); X = np.linspace(2.35, 7.75, 70)
    for i, y in enumerate((SY0 + 1, SY1 - 0.6)):
        P[i, :, 0], P[i, :, 1], P[i, :, 2] = X, y, SZ + 3.52 + 0.16 * np.abs(X - 5.2) / 2.7 + 0.025 * np.sign(np.sin(X * 24))
    grid("canopy", P, stl); box((0.10, L - 1.6, 0.34), (2.36, yc + 0.2, SZ + 3.62), mat=grn, bevel=0.01)
    lm = glow("plamp", "#fff3d2", 5.0)
    for y in np.arange(SY0 + 5.8, SY1 - 2, 5.6):
        box((0.16, 1.5, 0.07), (4.0, y, SZ + 3.34), mat=lm, bevel=0.01)
    # station signs, clock, bench, drinks machine, flowers
    for y in (SY0 + 12.2, SY1 - 5.4):
        for x in (5.75, 7.15):
            box((0.07, 0.07, 2.0), (x, y, SZ + 1.0), mat=grn, bevel=0.01)
        box((1.72, 0.07, 0.68), (6.45, y, SZ + 1.72), mat=wht, bevel=0.01); quad(1.66, 0.622, (6.45, y - 0.045, SZ + 1.72), (0, 0, 0), picture("stsign", TEX + "station.png", 0.3, coat=0.3))
    for y in (-124.0, -108.5):
        box((0.05, 1.86, 0.74), (7.24, y, SZ + 1.80), mat=grn, bevel=0.01); quad(1.78, 0.667, (7.20, y, SZ + 1.80), (0, 0, -90), picture("stsign", TEX + "station.png", 0.3, coat=0.3))
    cyl(0.30, 0.10, (3.6, SY1 - 6.3, SZ + 3.02), (90, 0, 0), grn, n=36, bevel=0.02); cyl(0.26, 0.112, (3.6, SY1 - 6.3, SZ + 3.02), (90, 0, 0), wht, n=36); rod((3.6, SY1 - 6.3, SZ + 3.3), (3.6, SY1 - 6.3, SZ + 3.55), 0.02, grn)
    for a, l in ((52, 0.13), (300, 0.20)):
        rod((3.6, SY1 - 6.365, SZ + 3.02), (3.6 + l * math.sin(math.radians(a)), SY1 - 6.365, SZ + 3.02 + l * math.cos(math.radians(a))), 0.012, m["blk"])
    for y in (-126.5, -112.0):
        box((0.80, 0.98, 1.86), (6.85, y, SZ + 0.93), mat=m["red"], bevel=0.03); quad(0.96, 1.72, (6.44, y, SZ + 0.95), (0, 0, -90), picture("vend", TEX + "vending.png", 0.25, emit=0.55, coat=0.4))
    for y in (-119.5, -117.2, -104.8):
        for k in range(4):
            box((0.44, 0.42, 0.05), (6.75, y + 0.47 * k, SZ + 0.44), mat=grn, bevel=0.02); box((0.05, 0.42, 0.36), (6.99, y + 0.47 * k, SZ + 0.72), (0, 10, 0), grn, bevel=0.02)
        box((0.10, 1.8, 0.40), (6.8, y + 0.70, SZ + 0.21), mat=stl, bevel=0.01)
    for y in np.arange(SY0 + 1, SY1, 2.0):
        for z in (0.45, 0.95):
            box((0.05, 1.95, 0.05), (7.36, y + 0.5, SZ + z), mat=wht, bevel=0.008)
        box((0.07, 0.07, 1.05), (7.36, y - 0.5, SZ + 0.52), mat=wht, bevel=0.008)


def board(m, x, y, rot, v=320, z=1.0, s=1.0):
    """Trackside speed display."""
    with Bag("spd%d" % v, False) as b:
        for sx in (-0.75, 0.75):
            box((0.12, 0.12, 3.4), (sx, 0.10, 0.5), mat=m["mast"], bevel=0.01)
        box((2.08, 0.26, 2.14), (0, 0, 2.05), mat=m["blk"], bevel=0.04); quad(1.92, 1.984, (0, -0.135, 2.05), (0, 0, 0), picture("spdp%d" % v, "/home/claude/jet/train/tex/speed%d.png" % v, 0.35, emit=2.4)); box((2.3, 0.62, 0.07), (0, -0.14, 3.18), (8, 0, 0), m["mast"], bevel=0.01)
    return b.put((x, y, z), (0, 0, rot), s)


def warning(m, x, y, rot, z=None, s=1.0):
    """The sign that tells everybody about the boom. The boss stands right next to it."""
    z = float(height(x, y)) if z is None else z
    with Bag("warn", False) as b:
        cyl(0.045, 2.6, (0, 0.05, 1.2), mat=m["mast"], n=16); quad(1.0, 1.29, (0, -0.012, 1.95), (0, 0, 0), picture("warnp", "/home/claude/jet/train/tex/boom.png", 0.4, coat=0.2, wear=0.06)); box((1.02, 0.02, 1.31), (0, 0.0, 1.95), mat=m["mast"], bevel=0.0)
    return b.put((x, y, z), (0, 0, rot), s)


def turn_ridges(objs, about=(0.0, -88.0)):
    """The same mountains, standing at the lower end of the valley, for views that look away from the tunnel."""
    M = Matrix.Translation((about[0], about[1], 0)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-about[0], -about[1], 0))
    for o in objs:
        if o.parent is None:
            o.matrix_world = M @ o.matrix_world


def build(tip=-6.0, heading=1, near=(0, -14, 26), train=True, lights_on=True, dens=1.0, quick=False, sunk=4.6, skyk=0.95, clear=(), wires=True, stat=False, turned=False, extra=None, sunk_=None):
    r = random.Random(5); m = mats(); t0 = time.time()
    ground(); portal(m, r); track(m, r); masts(m, wires)
    pebbles(m, r, near)
    h = farmhouse(m)
    for x, y, a, s in HOUSES:
        z = float(np.max(height(np.array([x, x - 3, x + 3, x, x]), np.array([y, y, y, y - 2.5, y + 2.5]))))
        h.put((x, y, z + 0.25), (0, 0, a), s)
        box((10.6 * s, 8.6 * s, 1.2), (x, y, z - 0.45), (0, 0, a), m["stone"][1], bevel=0.05)
    torii(m, TX, -7.6, float(height(TX, -7.6)), 0.98); steps(m, r, TX, -6.8)
    L = lantern(m)
    for sx in (-2.35, 2.35):
        L.put((TX + sx, -8.7, float(height(TX + sx, -8.7))))
    # footpath beside the line
    Y = np.arange(-110, -9.6, 0.5); P = np.zeros((len(Y), 5, 3))
    for i, yy in enumerate(Y):
        for j, q in enumerate((-0.72, -0.4, 0, 0.4, 0.72)):
            px = -4.6 + q + 0.10 * math.sin(yy * 0.7 + j); P[i, j] = (px, yy, float(height(px, yy)) + 0.045 - 0.05 * (abs(q) > 0.6))
    grid("path", P, m["path"], flip=True)
    pl = plants(near, dens, quick, clear); o0 = set(bpy.context.scene.collection.objects); ridges(pl)
    if turned:
        turn_ridges([o for o in bpy.context.scene.collection.objects if o not in o0])
    if stat:
        station(m)
    if extra:
        extra(m)
    if train:
        train3d.build(tip=tip, heading=heading, lights_on=lights_on)
    world_tex(sky(), skyk); sun(SUN, sunk, "#ffedc8", 0.9)
    print("BUILD", round(time.time() - t0, 1), flush=True)
    return m


SHOTS = {
    "wide": dict(cam=dict(loc=(16, -92, 34), target=(-1.6, -14, 23.6), lens=33), tip=-41, heading=-1, near=(-10, -38, 34), clear=((16, -92, 46), (14, -52, 17), (13, -36, 12))),
    "nose": dict(cam=dict(loc=(-15.4, -34.6, 1.25), target=(-2.8, -6.6, 4.2), lens=29.5), tip=-2.4, heading=1, near=(-9, -17, 25)),
    "exit": dict(cam=dict(loc=(-4.7, -21.8, 1.15), target=(0.35, -4, 3.8), lens=30), tip=-14.0, heading=-1, near=(-3, -11, 20)),
    "ear": dict(cam=dict(loc=(-1.2, -10.4, 1.3), target=(-0.25, 0, 3.6), lens=27), tip=0, heading=1, near=(-1, -4, 16), train=False, wires=False),
}

if __name__ == "__main__":
    nm, W_, H_, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    S = SHOTS[nm]; reset()
    build(S["tip"], S["heading"], S["near"], S.get("train", True), quick=W_ < 600, clear=S.get("clear", ()), wires=S.get("wires", True))
    cycles(W_, H_, spp, bounces=5, diffuse=2, glossy=3, trans=2)
    c = bpy.context.scene.cycles; c.adaptive_threshold = float(sys.argv[6]) if len(sys.argv) > 6 else 0.07
    o = set_cam(S["cam"]); o.data.clip_end = 30000
    t0 = time.time(); plate(out); print("RENDER", nm, round(time.time() - t0, 1), flush=True)
