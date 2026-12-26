"""The ball room at the top of the tower. Room centre (0, 1.5), camera looks along +y, 1 unit = 1 m."""
import math, random, sys
sys.path.insert(0, "/home/claude/jet/world")
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
import kit3d as K
from kit3d import *
import props3d as PR
import sets_more as SM

T = "/home/claude/jet/ball/tex/"
C0 = (0.0, 2.4)                     # room centre, right under the ball
RR = 9.4                            # wall radius
BC, BR = (0.0, 2.4, 5.30), 2.75     # ball
NS = 14                             # wall sides


def mats():
    p = PR.P()
    p.update(
        gold=surf("gold", "#e8ab3a", 0.24, metal=1.0, dirt=0.10, var=0.05),
        golds=surf("golds", "#c98a22", 0.38, metal=1.0, dirt=0.18, var=0.08),
        bronze=surf("bronze", "#8a5a2b", 0.34, metal=1.0, dirt=0.22, var=0.08),
        ebony=surf("ebony", "#12151d", 0.10, coat=0.8, dirt=0.05, var=0.0),
        velvet=surf("velvet", "#7d1230", 0.95, dirt=0.1, var=0.10, sheen=0.8),
        wallm=surf("wallm", "#12454f", 0.55, dirt=0.18, var=0.07, bump="plaster_n", bstr=0.2, bscale=0.4),
        ceil=surf("ceil", "#10313a", 0.6, dirt=0.15, var=0.06),
        chain=surf("chain", "#8d939c", 0.32, metal=1.0, dirt=0.35, var=0.10, scratch=0.5),
        ivory=surf("ivory", "#f7f1e2", 0.25, coat=0.5, dirt=0.03, var=0.0),
        cloth2=surf("cloth2", "#8c1836", 0.85, dirt=0.05, var=0.05, sheen=0.5),
    )
    return p


def disco(p, tile=0.185, seed=4):
    """Gold steel ball with little mirrors glued all over it (a few have fallen off)."""
    rnd = np.random.default_rng(seed)
    objs = [ball(BR, BC, p["golds"], seg=96, name="core")]
    V, F, MI = [], [], []
    rows = int(math.pi * BR / tile)
    c = np.array(BC)
    for i in range(1, rows - 1):
        tm = math.pi * (i + 0.5) / rows
        n = max(6, int(2 * math.pi * BR * math.sin(tm) / tile))
        for j in range(n):
            if rnd.random() < 0.012:
                continue
            ph = 2 * math.pi * (j + 0.5 * (i % 2)) / n
            nr = np.array([math.sin(tm) * math.cos(ph), math.sin(tm) * math.sin(ph), math.cos(tm)])
            e1 = np.array([-math.sin(ph), math.cos(ph), 0.0])
            e2 = np.array([math.cos(tm) * math.cos(ph), math.cos(tm) * math.sin(ph), -math.sin(tm)])
            q = nr + e1 * rnd.normal(0, 0.030) + e2 * rnd.normal(0, 0.030)
            q /= np.linalg.norm(q)
            a = e1 - q * (e1 @ q); a /= np.linalg.norm(a)
            b = np.cross(q, a)
            hw, hh = 0.455 * 2 * math.pi * BR * math.sin(tm) / n, 0.455 * tile
            o = c + nr * (BR + 0.028)
            k = len(V)
            top = [o + a * sx * hw + b * sy * hh for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            low = [t - q * 0.034 for t in top]
            V += top + low
            F += [(k, k + 1, k + 2, k + 3)] + [(k + u, k + 4 + u, k + 4 + (u + 1) % 4, k + (u + 1) % 4) for u in range(4)]
            m = int(rnd.choice(4, p=[.46, .30, .16, .08]))
            MI += [m] + [4] * 4
    mm = [surf("mir0", "#ffe3a6", 0.05, metal=1.0, dirt=0, var=0), surf("mir1", "#ffc65c", 0.06, metal=1.0, dirt=0, var=0),
          surf("mir2", "#fff6e2", 0.04, metal=1.0, dirt=0, var=0), surf("mir3", "#ffb04a", 0.12, metal=1.0, dirt=0, var=0), p["golds"]]
    o = mesh("tiles", V, F, mats=mm, mi=MI)
    # make sure the mirrors face outward
    objs.append(o)
    print("mirrors", len(F) // 5)
    return objs


def torus(R, r, loc, mat, rot=(0, 0, 0), n=72, name="torus"):
    o = tube([(R * math.cos(2 * math.pi * k / n), R * math.sin(2 * math.pi * k / n), 0) for k in range(n)], r, mat, cyclic=True, res=5, name=name, smooth=False)
    return place(o, loc, rot)


def link_bag(p, L=0.46, W=0.31, r=0.052):
    b = Bag("chainlink", link=False)
    with b:
        R = W / 2 - r
        s = L / 2 - W / 2
        P = []
        for k in range(13):
            t = math.pi * k / 12
            P.append((R * math.cos(t), 0, s + R * math.sin(t)))
        for k in range(13):
            t = math.pi + math.pi * k / 12
            P.append((R * math.cos(t), 0, -s + R * math.sin(t)))
        tube(P, r, p["chain"], cyclic=True, res=5, name="link", smooth=False)
        cyl(r * 1.05, W * 0.62, (0, 0, 0), (0, 90, 0), p["chain"], 14)          # stud across the middle, like a ship's chain
    return b, L - 2 * r


def chain(b, pitch, p0, p1, sag=0.0, twist=20.0, gap=None):
    """Links from p0 to p1; gap = (from, to) leaves some out."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    n = max(2, round(d.length / pitch))
    q0 = d.to_track_quat("Z", "Y")
    for k in range(n):
        u = (k + 0.5) / n
        if gap and gap[0] < u < gap[1]:
            continue
        c = p0 + d * u + Vector((0, 0, -sag * 4 * u * (1 - u)))
        m = q0.to_matrix() @ Matrix.Rotation(math.radians(twist + 90 * (k % 2)), 3, "Z")
        e = b.put(c, (0, 0, 0))
        e.rotation_euler = m.to_euler()


def anchor(p, x, y):
    box((0.62, 0.62, 0.07), (x, y, 0.035), (0, 0, 12), p["iron"], 0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = math.radians(12)
            u, v = sx * 0.235, sy * 0.235
            cyl(0.038, 0.06, (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), 0.09), mat=p["chrome"], n=6, bevel=0.006)
    o = torus(0.125, 0.042, (x, y, 0.16), p["chain"], (90, 0, 20), 32)


def bag_anchor_ring(p):
    """Collar under the ball that the chains are shackled to."""
    z = BC[2] - math.sqrt(BR ** 2 - 1.55 ** 2) - 0.02
    torus(1.55, 0.115, (BC[0], BC[1], z), p["iron"], n=96)
    torus(1.55, 0.05, (BC[0], BC[1], z + 0.17), p["gold"], n=96)
    return z


def cables(p):
    """Four bundles of steel rope that carry the ball."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = BC[0] + sx * 1.12, BC[1] + sy * 1.12
            z = BC[2] + math.sqrt(max(0.0, BR ** 2 - 2 * 1.12 ** 2))
            cyl(0.27, 0.34, (x, y, z + 0.10), mat=p["iron"], n=32, bevel=0.03)
            torus(0.28, 0.035, (x, y, z + 0.27), p["gold"], n=40)
            for k in range(5):
                a = 2 * math.pi * k / 5
                rod((x + 0.13 * math.cos(a), y + 0.13 * math.sin(a), z), (x + 0.13 * math.cos(a), y + 0.13 * math.sin(a), 11.6), 0.050, p["chrome"], 12)
                for j in range(3):
                    torus(0.185, 0.018, (x, y, z + 0.75 + 0.95 * j), p["gold"], n=28) if k == 0 else None


def wall_pt(k, r=RR):
    a = 2 * math.pi * (k + 0.5) / NS + math.pi / 2
    return C0[0] + r * math.cos(a), C0[1] + r * math.sin(a)


def walls(p):
    H = 9.4
    m_floor = K.picture("floorp", T + "floor.png", 0.16, coat=0.55)
    # brass inlay is metal: read it from its own mask
    N = Nodes(m_floor.node_tree)
    b = N.n["Principled BSDF"]
    img = [q for q in N.n if q.type == "TEX_IMAGE"][0]
    g = N.add("ShaderNodeTexImage", image=K.image(T + "floor_g.png", True), extension="EXTEND")
    N.link(g.outputs[0], b.inputs["Metallic"])
    co = N.add("ShaderNodeTexCoord").outputs["Object"]
    gr = N.tex("grunge", co, 0.21, box=False)
    N.link(N.math("MULTIPLY_ADD", gr, 0.16, 0.07), b.inputs["Roughness"])
    n = 96
    V = [(C0[0] + 10 * math.cos(2 * math.pi * k / n), C0[1] + 10 * math.sin(2 * math.pi * k / n), 0) for k in range(n)]
    U = [(0.5 + (v[0] - C0[0]) / 20, 0.5 + (v[1] - C0[1]) / 20) for v in V]
    mesh("floor", V, [tuple(range(n))], m_floor, uv=U)
    for k in range(NS):
        (x0, y0), (x1, y1) = wall_pt(k), wall_pt(k + 1)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        L = math.hypot(x1 - x0, y1 - y0)
        a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        u = ((x1 - x0) / L, (y1 - y0) / L)
        nx, ny = C0[0] - cx, C0[1] - cy
        q = math.hypot(nx, ny); nx, ny = nx / q, ny / q
        # pier: fluted bronze column with gold cap and foot
        cyl(0.30, H, (x0, y0, H / 2), mat=p["wallm"], n=24)
        for j in range(9):
            t = 2 * math.pi * j / 9
            cyl(0.045, H - 1.2, (x0 + 0.29 * math.cos(t), y0 + 0.29 * math.sin(t), H / 2), mat=p["bronze"], n=10)
        for z, h, r in ((0.22, 0.44, 0.42), (0.50, 0.08, 0.46), (H - 0.35, 0.5, 0.44), (H - 0.68, 0.08, 0.48)):
            cyl(r, h, (x0, y0, z), mat=p["gold"], n=36, bevel=0.02)
        back = cy < C0[1] - RR * 0.55
        if back:                                          # behind the camera: solid wall
            box((L, 0.2, H), (cx, cy, H / 2), (0, 0, a), p["wallm"], 0)
            continue
        box((L, 0.26, 0.42), (cx, cy, 0.21), (0, 0, a), p["ebony"], 0.01)
        box((L, 0.32, 0.05), (cx, cy, 0.445), (0, 0, a), p["gold"], 0.01)
        box((L, 0.30, 1.0), (cx, cy, H - 0.35), (0, 0, a), p["wallm"], 0.01)
        box((L, 0.34, 0.07), (cx, cy, H - 0.86), (0, 0, a), p["gold"], 0.01)
        for j in range(1, 4):                             # window bars
            s = -L / 2 + L * j / 4
            box((0.055, 0.09, H - 1.2), (cx + u[0] * s, cy + u[1] * s, H / 2), (0, 0, a), p["bronze"], 0)
        for z in (1.15, 3.6, 6.05):
            box((L, 0.09, 0.055), (cx, cy, z), (0, 0, a), p["bronze"], 0)
        for sg in (-1, 1):                                # stepped corner ornament
            for q_ in range(3):
                s = sg * (L / 2 - 0.42 - 0.26 * q_)
                box((0.26, 0.08, 0.62 - 0.20 * q_), (cx + u[0] * s, cy + u[1] * s, H - 0.86 - (0.62 - 0.20 * q_) / 2), (0, 0, a), p["gold"], 0.006)
    # ceiling: dark dome with ribs, two glowing coves and the shaft the cables run up
    zc = H + 0.05
    n = 72
    V, F = [], []
    prof = [(2.35, 11.8), (2.35, zc + 0.75), (4.9, zc + 0.62), (5.0, zc + 0.25), (7.4, zc + 0.18), (7.5, zc), (10.0, zc)]
    for (r, z) in prof:
        V += [(C0[0] + r * math.cos(2 * math.pi * k / n), C0[1] + r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    for i in range(len(prof) - 1):
        for k in range(n):
            F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    mesh("ceiling", V, F, p["ceil"], smooth=30)
    gl = glow("cove", "#ffb765", 7.0)
    for r, z in ((4.95, zc + 0.40), (7.46, zc + 0.08)):
        torus(r, 0.045, (C0[0], C0[1], z), gl, n=96)
        torus(r + 0.10, 0.05, (C0[0], C0[1], z - 0.12), p["gold"], n=96)
    torus(2.42, 0.10, (C0[0], C0[1], zc + 0.72), p["gold"], n=80)
    for k in range(28):
        t = 2 * math.pi * k / 28
        beam((C0[0] + 2.5 * math.cos(t), C0[1] + 2.5 * math.sin(t), zc + 0.66), (C0[0] + 4.85 * math.cos(t), C0[1] + 4.85 * math.sin(t), zc + 0.58), 0.10, 0.10, p["bronze"], 0)
        beam((C0[0] + 5.05 * math.cos(t), C0[1] + 5.05 * math.sin(t), zc + 0.20), (C0[0] + 7.35 * math.cos(t), C0[1] + 7.35 * math.sin(t), zc + 0.12), 0.10, 0.10, p["bronze"], 0)


def piano(p):
    """Baby grand, keyboard toward -y."""
    b = Bag("piano", link=False)
    with b:
        E = p["ebony"]
        out = [(-0.74, 0.0), (0.74, 0.0), (0.74, 0.50), (0.70, 0.78), (0.44, 1.06), (0.26, 1.34), (0.04, 1.62), (-0.30, 1.76), (-0.60, 1.66), (-0.74, 1.40)]
        import numpy as _n
        P_ = _n.array(out)
        # smooth the tail of the outline
        Q = [P_[0], P_[1], P_[2]] + [tuple(q) for q in curve_pts(P_[2:], 5)[1:]]
        n = len(Q)
        for z0, z1, sc, m in ((0.62, 0.93, 1.0, E),):
            V = [(x * sc, y * sc, z0) for x, y in Q] + [(x * sc, y * sc, z1) for x, y in Q]
            F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
            o = mesh("case", V, F, m, smooth=35)
            bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"
        # golden harp inside, seen under the open lid
        V = [(x * 0.92, 0.20 + (y - 0.2) * 0.92, 0.936) for x, y in Q if y > 0.18] ; mesh("harp", V, [tuple(range(len(V)))], p["gold"])
        # lid, propped open on the straight side (-x)
        lid = Bag("lid", link=False)
        with lid:
            L = [(x + 0.74, y, 0.0) for x, y in Q if y > 0.20]
            L = [(0.0, 0.22, 0.0), (1.48, 0.22, 0.0)] + [q for q in L if q[1] > 0.3]
            m_ = len(L)
            V = L + [(x, y, 0.03) for x, y, _ in L]
            mesh("lidm", V, [tuple(range(m_ - 1, -1, -1)), tuple(range(m_, 2 * m_))] + [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], E, smooth=30)
        lid.put((-0.74, 0, 0.945), (0, -38, 0))
        rod((0.70, 0.62, 0.93), (0.38, 0.62, 1.80), 0.014, p["gold"], 10)
        # keyboard
        box((1.50, 0.30, 0.07), (0, -0.12, 0.655), mat=E, bevel=0.01)
        for sx in (-1, 1):
            box((0.11, 0.32, 0.20), (sx * 0.695, -0.12, 0.74), mat=E, bevel=0.02)
        for k in range(36):
            box((0.0335, 0.20, 0.030), (-0.61 + 0.0349 * k, -0.155, 0.705), mat=p["ivory"], bevel=0.003)
            if k % 7 not in (2, 6):
                box((0.018, 0.12, 0.026), (-0.61 + 0.0349 * (k + 0.5), -0.112, 0.730), mat=E, bevel=0.003)
        box((1.28, 0.02, 0.18), (0, 0.03, 0.80), mat=E, bevel=0.004)
        box((0.80, 0.03, 0.34), (0, 0.30, 1.10), (-18, 0, 0), E, 0.008)
        box((0.50, 0.006, 0.28), (0.02, 0.27, 1.12), (-18, 0, 0), p["paper"], 0)
        for x, y in ((-0.60, 0.12), (0.60, 0.12), (-0.28, 1.42)):
            cyl(0.075, 0.52, (x, y, 0.37), mat=E, n=20, r2=0.10, bevel=0.01)
            cyl(0.055, 0.035, (x, y, 0.06), (90, 0, 20), p["gold"], 20, bevel=0.006)
        for x in (-0.07, 0.0, 0.07):
            box((0.035, 0.16, 0.012), (x, 0.10, 0.12), mat=p["gold"], bevel=0.004)
        box((0.26, 0.05, 0.52), (0, 0.22, 0.38), mat=E, bevel=0.01)
    return b


def table(p):
    b = Bag("table", link=False)
    with b:
        n = 90
        prof = [(0.0, 1.08), (0.44, 1.08), (0.47, 1.05), (0.44, 0.70), (0.40, 0.30), (0.56, 0.03)]
        V, F = [], []
        for i, (r, z) in enumerate(prof):
            for k in range(n):
                t = 2 * math.pi * k / n
                w = 1 + (0.17 * math.sin(9 * t) * (i - 2) / 3 if i > 2 else 0)
                V.append((r * w * math.cos(t), r * w * math.sin(t), z))
        for i in range(len(prof) - 1):
            for k in range(n):
                F.append((i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n))
        mesh("cloth", V, F, p["cloth2"], smooth=60)
        torus(0.462, 0.012, (0, 0, 1.065), p["gold"], n=48)
        cyl(0.05, 0.18, (0, 0, 1.17), mat=p["gold"], n=20, bevel=0.01)
        ball(0.075, (0, 0, 1.31), glow("tlamp", "#ffca86", 16), seg=20)
    return b


def glass_mat(name="glassm", col="#ffffff", r=0.0):
    if name in K._mat:
        return K._mat[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = Nodes(m.node_tree)
    N.n.clear()
    g = N.add("ShaderNodeBsdfGlossy"); g.inputs[0].default_value = lin(col); g.inputs[1].default_value = 0.03
    t = N.add("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = lin("#eef4f4")
    f = N.add("ShaderNodeLayerWeight"); f.inputs[0].default_value = 0.22
    x = N.add("ShaderNodeMixShader")
    N.link(N.math("MULTIPLY_ADD", f.outputs[1], 0.85, 0.08, clamp=True), x.inputs[0])
    N.link(t.outputs[0], x.inputs[1]); N.link(g.outputs[0], x.inputs[2])
    o = N.add("ShaderNodeOutputMaterial"); N.link(x.outputs[0], o.inputs[0])
    K._mat[name] = m
    return m


def coupe(p):
    """Champagne glass, half full."""
    b = Bag("coupe", link=False)
    with b:
        G = glass_mat()
        prof = [(0.045, 0.0), (0.043, 0.005), (0.008, 0.012), (0.005, 0.03), (0.005, 0.10), (0.012, 0.115), (0.045, 0.135), (0.062, 0.165), (0.066, 0.185)]
        n = 24
        R = [[(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)] for r, z in prof]
        rows_mesh(R, "coupe", [G], smooth=50)
        cyl(0.050, 0.030, (0, 0, 0.150), mat=surf("champ", "#f2b44a", 0.08, coat=0.6, dirt=0, var=0, emit="#e79a2e", estr=0.35), n=24, r2=0.060)
    return b


def balloon(p, col, name):
    b = Bag("bl" + name, link=False)
    with b:
        m = surf("bal" + name, col, 0.12, coat=0.9, dirt=0, var=0)
        ball(0.24, (0, 0, 0), m, seg=32, scale=(1, 1, 1.18))
        cyl(0.0, 0.05, (0, 0, -0.30), mat=m, n=12, r2=0.03)
        tube([(0, 0, -0.30), (0.03, 0.01, -0.62), (-0.03, 0, -0.95), (0.02, 0, -1.30)], 0.004, p["white"], res=2)
    return b


def city(lean=13.0, seed=5):
    """Everything outside, hung on one empty so the world can tip while the room stays put."""
    r = random.Random(seed)
    e = bpy.data.objects.new("outside", None)
    bpy.context.scene.collection.objects.link(e)
    m = bpy.data.materials.new("citym"); m.use_nodes = True
    N = Nodes(m.node_tree); N.n.clear()
    uv = N.add("ShaderNodeTexCoord").outputs["UV"]
    t = N.add("ShaderNodeTexImage", image=K.image(T + "city.png", False)); N.link(uv, t.inputs[0])
    em = N.add("ShaderNodeEmission")
    base = N.mixc(1.0, N.mixc(1.0, t.outputs[0], (1.15, 1.0, 0.82, 1), "MULTIPLY"), lin("#0b1a3a", 0.9), "ADD")
    cd = N.add("ShaderNodeCameraData").outputs[2]
    base = N.mixc(N.ramp(cd, 60.0, 900.0, 0.0, 0.80), base, lin("#4a4a86", 0.75))
    N.link(base, em.inputs[0]); em.inputs[1].default_value = 1.0
    o = N.add("ShaderNodeOutputMaterial"); N.link(em.outputs[0], o.inputs[0])
    roof = glow("roofs", "#0a1530", 1.0)
    red = glow("beacon", "#ff3b2e", 40.0)
    V, F, U, MI = [], [], [], []

    def tower(x, y, w, d, z0, z1, a):
        k = len(V)
        ca, sa = math.cos(a), math.sin(a)
        for z in (z0, z1):
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                u, v = sx * w / 2, sy * d / 2
                V.append((x + u * ca - v * sa, y + u * sa + v * ca, z))
        ou, ov = r.randrange(32) / 32, r.randrange(32) / 32
        q = 2.6 * 32
        for i in range(4):
            j = (i + 1) % 4
            L = w if i % 2 == 0 else d
            nu = max(1, round(L / 2.3)) / 32
            F.append((k + i, k + j, k + 4 + j, k + 4 + i))
            U.extend([(ou, ov), (ou + nu, ov), (ou + nu, ov + (z1 - z0) / q), (ou, ov + (z1 - z0) / q)])
            MI.append(0)
        F.append((k + 4, k + 5, k + 6, k + 7)); U.extend([(0, 0)] * 4); MI.append(1)

    # hand-placed neighbours that frame the ball, then a sea of smaller ones
    big = [(-34, 120, 20, 20, -9), (-80, 150, 26, 26, 30), (-15, 230, 30, 30, -4), (24, 170, 26, 26, 9), (46, 108, 22, 22, 34), (92, 190, 34, 34, 20), (-110, 210, 36, 34, 22), (8, 330, 40, 36, 26), (-52, 330, 40, 36, 34), (74, 330, 40, 40, 58)]
    for (x, y, w, d, top) in big:
        a = r.uniform(-0.5, 0.5)
        tower(x, y, w, d, -330, top - 14, a)
        tower(x, y, w * 0.72, d * 0.72, top - 14, top, a)
        tower(x, y, w * 0.40, d * 0.40, top, top + 9, a)
        rod_ = cyl(0.5, 16, (x, y, top + 17), mat=roof, n=6); rod_.parent = e
        bb = ball(0.95, (x, y, top + 25.5), red, seg=10); bb.parent = e
    for k in range(520):
        ang = math.radians(r.uniform(12, 168)); dist = 120 + 900 * r.random() ** 0.8
        x, y = dist * math.cos(ang), dist * math.sin(ang)
        top = -r.uniform(26, 170) + (dist - 120) * 0.03
        tower(x, y, r.uniform(16, 38), r.uniform(16, 38), -330, top, r.uniform(-0.7, 0.7))
    c = mesh("cityblocks", V, F, uv=U, mats=[m, roof], mi=MI); c.parent = e
    # streets far below
    g = mesh("ground", [(-2500, 0, -330), (2500, 0, -330), (2500, 2500, -330), (-2500, 2500, -330)], [(0, 1, 2, 3)], glow("ground", "#2a2440", 0.7)); g.parent = e
    # storm clouds on a far curved wall
    n = 48; R = 2300.0
    V2, F2, U2 = [], [], []
    for i in range(n + 1):
        a = math.radians(-20 + 220 * i / n)
        V2 += [(R * math.cos(a), R * math.sin(a), -260), (R * math.cos(a), R * math.sin(a), 2300)]
    for i in range(n):
        F2.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        u0, u1 = 1 - i / n * 2.0, 1 - (i + 1) / n * 2.0
        U2 += [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]
    sm = bpy.data.materials.new("skym"); sm.use_nodes = True
    N = Nodes(sm.node_tree); N.n.clear()
    tt = N.add("ShaderNodeTexImage", image=K.image(T + "sky.png", False)); N.link(N.add("ShaderNodeTexCoord").outputs["UV"], tt.inputs[0])
    ee = N.add("ShaderNodeEmission"); N.link(tt.outputs[0], ee.inputs[0]); ee.inputs[1].default_value = 1.15
    oo = N.add("ShaderNodeOutputMaterial"); N.link(ee.outputs[0], oo.inputs[0])
    s = mesh("storm", V2, F2, sm, uv=U2); s.parent = e
    e.rotation_euler = (0, math.radians(lean), 0)
    return e


def bolt(e, x, y, z0, z1, seed=2, w=2.6, mat=None):
    """Forked lightning far outside."""
    r = random.Random(seed)
    m = mat or glow("bolt", "#dfe8ff", 90.0)

    def run(p, q, n, amp, w, depth):
        P = [p]
        for k in range(1, n):
            u = k / n
            P.append((p[0] + (q[0] - p[0]) * u + r.uniform(-amp, amp), p[1], p[2] + (q[2] - p[2]) * u + r.uniform(-amp, amp) * 0.3))
        P.append(q)
        t = tube(P, w, m, res=2, name="bolt", smooth=False); t.parent = e
        if depth:
            for k in range(2, n - 1):
                if r.random() < 0.55:
                    s = r.choice((-1, 1))
                    L = (z0 - z1) * r.uniform(0.12, 0.30)
                    run(P[k], (P[k][0] + s * L * r.uniform(0.5, 1.0), y, P[k][2] - L), 6, amp * 0.55, w * 0.45, depth - 1)
    run((x, y, z0), (x + r.uniform(-60, 60), y, z1), 26, 17, w, 2)


def lights(balls, spots=1.0, flash=1.0, gold=1.0):
    # lightning through the left windows
    o = area((-15.5, 9.5, 8.5), (0.5, 0.0, 0.6), (3.2, 8.0), 5200 * flash, "#a9c4ff", "flash"); SM.nog(o)
    o = area((13.0, 13.0, 9.0), (0, 1.0, 1.5), (4, 7), 1500 * flash, "#7fa0ff", "flash2"); SM.nog(o)
    # warm party light: from the front, high right, and the ceiling coves
    o = area((4.6, -5.4, 6.6), (0.0, 1.2, 2.2), (2.6, 2.6), 900, "#ffd29a", "key"); SM.nog(o)
    o = area((-4.8, -5.2, 5.0), (0.0, 2.0, 3.0), (2.6, 3.4), 420, "#ffb072", "fill"); SM.nog(o)
    for k in range(10):
        t = 2 * math.pi * k / 10
        q = area((C0[0] + 6.2 * math.cos(t), C0[1] + 6.2 * math.sin(t), 9.3), (C0[0] + 5.2 * math.cos(t), C0[1] + 5.2 * math.sin(t), 0), (1.4, 1.4), 150, "#ffb667", "cove"); SM.nog(q)
    # pictures for the mirrors: bright cards only shiny things can see
    SM.card((0.0, -6.6, 4.6), BC, 17.0, 11.0, "#ffa436", 1.25 * gold)
    SM.card((0.0, -6.5, 7.6), BC, 13.0, 3.6, "#ffbe58", 2.8 * gold)
    SM.card((-6.5, -6.2, 6.5), BC, 2.2, 5.0, "#ffe9c4", 9.0)
    SM.card((6.5, -6.2, 5.0), BC, 2.6, 4.0, "#ffd08a", 7.0)
    SM.card((0.5, -6.2, 9.0), BC, 5.0, 1.6, "#fff6e6", 7.0)
    SM.card((-8.8, 1.0, 5.0), BC, 1.6, 6.0, "#8fb4ff", 9.0)
    SM.card((8.6, 0.0, 6.0), BC, 1.2, 5.0, "#ff8fb8", 5.0)
    for k, (x, y, z) in enumerate(((-3.5, -6.0, 2.0), (3.2, -6.1, 2.2), (-1.0, -6.2, 1.2))):
        SM.card((x, y, z), BC, 0.7, 0.7, ("#ffd9a0", "#ffb0c8", "#a8c8ff")[k], 14.0)
    # the disco sparkle: one lamp in the middle of the ball that throws spots, and that the ball itself does not block
    ld = bpy.data.lights.new("spots", "POINT")
    ld.energy = 30000 * spots; ld.shadow_soft_size = 0.0
    ld.use_nodes = True
    N = Nodes(ld.node_tree)
    em = [q for q in N.n if q.type == "EMISSION"][0]
    co = N.add("ShaderNodeTexCoord").outputs["Normal"]
    vo = N.add("ShaderNodeTexVoronoi", feature="F1", distance="EUCLIDEAN"); vo.inputs["Scale"].default_value = 6.0
    vo.inputs["Randomness"].default_value = 0.72
    N.link(co, vo.inputs["Vector"])
    sp = N.ramp(vo.outputs["Distance"], 0.27, 0.20)
    N.link(N.math("MULTIPLY", sp, 1.0), em.inputs[1])
    hs = N.add("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.35; hs.inputs["Value"].default_value = 1.6
    N.link(vo.outputs["Color"], hs.inputs["Color"])
    N.link(N.mixc(0.35, lin("#fff0cc"), hs.outputs[0]), em.inputs[0])
    o = bpy.data.objects.new("spots", ld); o.location = BC
    bpy.context.scene.collection.objects.link(o)
    col = bpy.data.collections.new("noblock")
    for b in balls:
        col.objects.link(b)
    try:
        o.light_linking.blocker_collection = col
        for c in (o.light_linking.blocker_collection,):
            for q in c.collection_objects:
                q.light_linking.link_state = "EXCLUDE"
    except Exception as ex:
        print("light linking", ex)
    o.visible_glossy = False
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = lin("#33508f"); bg.inputs[1].default_value = 0.10


A0 = (0.10, -1.62)                       # floor ring of the chain that gets cut


def build(chained=True, lean=13.0, party=True, seed=3):
    p = mats()
    r = random.Random(seed)
    balls = disco(p)
    zr = bag_anchor_ring(p)
    cables(p)
    walls(p)
    lb, pitch = link_bag(p)
    if chained:
        anchor(p, *A0); chain(lb, pitch, (A0[0], A0[1], 0.26), (0.12, BC[1] - 1.55, zr), twist=28)
        for (x, y), (u, v) in (((-3.6, 0.1), (-1.32, -0.80)), ((3.6, 0.4), (1.32, -0.80)), ((-2.6, 5.6), (-1.1, 1.1)), ((2.6, 5.6), (1.1, 1.1))):
            anchor(p, x, y); chain(lb, pitch, (x, y, 0.26), (BC[0] + u, BC[1] + v, zr), twist=10 + 40 * r.random())
        # the engineer's sign, knocked off and lying against the ring
        g = quad(0.98, 0.98 * 620 / 1400, (0, 0, 0), (0, 0, 0), K.picture("signp", T + "sign.png", 0.42, coat=0.25, wear=0.10), name="signq")
        bk = box((1.00, 0.035, 0.455), (0, 0.022, 0), mat=p["iron"], bevel=0.006)
        for o in (g, bk):
            M = Matrix.Translation((A0[0] - 0.02, A0[1] - 0.42, 0.235)) @ Euler((math.radians(-20), math.radians(5), math.radians(-6))).to_matrix().to_4x4()
            o.matrix_world = M @ Matrix.Translation(o.location)
    if party:
        pb = piano(p); pb.put((0.95, 4.7, 0), (0, 0, -30))
        tb = table(p); cg = coupe(p)
        for (x, y, a) in ((-3.7, 3.4, 0), (-1.9, 7.6, 20), (4.4, 6.3, 0), (4.0, 2.4, 0), (3.2, 9.4, 0)):
            tb.put((x, y, 0), (0, 0, a))
            for k in range(4):
                t = r.uniform(0, 6.28)
                cg.put((x - 0.16 + 0.22 * math.cos(t), y + 0.24 * math.sin(t), 1.08))
        # glasses that have slid off and are in the air
        for (x, y, z, rx, ry, rz) in ((-3.2, 0.9, 0.75, 40, -60, 10), (-3.6, 1.4, 1.02, -20, -85, 30), (-2.9, 1.9, 0.42, 70, -100, 0)):
            cg.put((x, y, z), (rx, ry, rz), 1.25)
        cols = dict(a="#e2324e", b="#f0b32a", c="#f4eee0", d="#19808c")
        bl = {k: balloon(p, c, k) for k, c in cols.items()}
        for (x, y, z, k, s) in ((-4.7, 3.4, 8.9, "a", 1.1), (-4.1, 3.9, 9.1, "b", 1.0), (-5.3, 4.6, 8.8, "c", 1.0), (4.6, 4.0, 8.9, "d", 1.1), (5.2, 3.4, 9.0, "b", 1.0), (4.2, 4.9, 9.1, "a", 1.0),
                                (-3.1, 3.2, 1.9, "b", 0.9), (4.7, 1.4, 3.1, "c", 0.95), (-3.9, 1.2, 3.4, "a", 0.9)):
            bl[k].put((x, y, z), (r.uniform(-16, 16), r.uniform(4, 22), r.uniform(0, 360)), s)
        # strings of bulbs from the columns to the shaft
        bulb = glow("bulb", "#ffc978", 20.0)
        for k in range(NS):
            x0, y0 = wall_pt(k, RR - 0.35)
            if y0 < -2:
                continue
            x1, y1 = C0[0] + 2.6 * math.cos(math.atan2(y0 - C0[1], x0 - C0[0])), C0[1] + 2.6 * math.sin(math.atan2(y0 - C0[1], x0 - C0[0]))
            P0 = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 8.2 + 1.5 * u - 1.35 * 4 * u * (1 - u) * 0.8) for u in np.linspace(0, 1, 15)]
            tube(P0, 0.010, p["black"], res=2)
            for q in P0[1:-1]:
                ball(0.045, (q[0], q[1], q[2] - 0.05), bulb, seg=10)
        # confetti on the floor
        cm = [surf("cf" + str(i), c, 0.6, dirt=0, var=0) for i, c in enumerate(("#e2324e", "#f0b32a", "#f4eee0", "#19a0a8", "#ff7fa6"))]
        for m in cm:
            V, F = [], []
            for k in range(170):
                t, q = r.uniform(0, 6.28), 9.0 * math.sqrt(r.random())
                x, y, a = C0[0] + q * math.cos(t), C0[1] + q * math.sin(t), r.uniform(0, 3.14)
                w, h, zt = r.uniform(0.014, 0.024), r.uniform(0.026, 0.045), r.uniform(0.002, 0.012)
                i = len(V)
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    V.append((x + sx * w * math.cos(a) - sy * h * math.sin(a), y + sx * w * math.sin(a) + sy * h * math.cos(a), 0.004 + zt * (sx > 0)))
                F.append((i, i + 1, i + 2, i + 3))
            mesh("conf", V, F, m)
    e = city(lean)
    lights(balls)
    return balls, e


if __name__ == "__main__":
    import json, time
    W_, H_, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    c = json.load(open("/home/claude/jet/ball/cam.json"))
    reset()
    t0 = time.time()
    build()
    cycles(W_, H_, spp, bounces=5, diffuse=3, glossy=4, trans=4)
    bpy.context.scene.cycles.adaptive_threshold = float(sys.argv[5]) if len(sys.argv) > 5 else 0.04
    set_cam(c)
    print("BUILD", round(time.time() - t0, 1)); t0 = time.time()
    plate(out)
    print("RENDER", round(time.time() - t0, 1))
