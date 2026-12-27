"""Plants for the valley: fluffy broadleaf trees, cedars, bamboo, cherry trees, hydrangeas, ferns, grass, ivy.
Every plant is one mesh made of small leaf cards. UV.x is a random number per leaf, UV.y is how deep it sits (0 inside, 1 outside)."""
import math, sys
sys.path.insert(0, "/home/claude/jet/world")
import bpy
import numpy as np
import kit3d as K
from kit3d import *


def leaf_mat(name, dark, mid, light, trans=0.35, rough=0.55, vary=0.16, flower=None):
    """Leaf colour from the card's own random number and depth, a little different on every plant."""
    if name in K._mat:
        return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = Nodes(m.node_tree); N.n.clear()
    uv = N.add("ShaderNodeSeparateXYZ"); N.link(N.add("ShaderNodeTexCoord").outputs["UV"], uv.inputs[0])
    rnd = N.add("ShaderNodeObjectInfo").outputs["Random"]
    f = N.math("ADD", N.math("MULTIPLY", uv.outputs[1], 0.72), N.math("MULTIPLY", uv.outputs[0], 0.34))
    c = N.mixc(N.ramp(f, 0.05, 0.55), lin(dark), lin(mid))
    c = N.mixc(N.ramp(f, 0.55, 1.05), c, lin(light))
    hs = N.add("ShaderNodeHueSaturation")
    N.link(N.math("ADD", 0.5, N.math("MULTIPLY", N.math("SUBTRACT", rnd, 0.5), vary * 0.32)), hs.inputs["Hue"])
    N.link(N.math("ADD", 1.0, N.math("MULTIPLY", N.math("SUBTRACT", N.math("FRACT", N.math("MULTIPLY", rnd, 7.31)), 0.5), vary * 2.6)), hs.inputs["Value"])
    N.link(c, hs.inputs["Color"])
    c = hs.outputs[0]
    at = N.add("ShaderNodeAttribute"); at.attribute_name = "fn"
    vt = N.add("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="OBJECT", convert_to="WORLD"); N.link(at.outputs["Vector"], vt.inputs[0])
    d = N.add("ShaderNodeBsdfDiffuse"); N.link(c, d.inputs[0]); N.link(vt.outputs[0], d.inputs["Normal"])
    t = N.add("ShaderNodeBsdfTranslucent"); N.link(N.mixc(0.45, c, lin(light), "MIX"), t.inputs[0]); N.link(vt.outputs[0], t.inputs["Normal"])
    x = N.add("ShaderNodeMixShader"); x.inputs[0].default_value = trans
    N.link(d.outputs[0], x.inputs[1]); N.link(t.outputs[0], x.inputs[2])
    g = N.add("ShaderNodeBsdfGlossy"); g.inputs[0].default_value = (1, 1, 1, 1); g.inputs[1].default_value = rough
    y = N.add("ShaderNodeMixShader"); y.inputs[0].default_value = 0.045
    N.link(x.outputs[0], y.inputs[1]); N.link(g.outputs[0], y.inputs[2])
    o = N.add("ShaderNodeOutputMaterial"); N.link(y.outputs[0], o.inputs[0])
    K._mat[name] = m
    return m


def bark(name="bark", col="#5b4434"):
    return surf(name, col, 0.85, dirt=0.35, var=0.18, scale=0.9, bump="plaster_n", bstr=0.8, bscale=1.2)


def cards(P, D, S, NRM, U, elong=1.0, fold=0.25, up=None, rng=None):
    """Leaf cards: centre P, facing D, size S, shading normal NRM, U = (random, depth). Two triangles folded on the long axis."""
    n = len(P)
    r = rng.normal(size=(n, 3)) if up is None else up + 0.25 * rng.normal(size=(n, 3))
    a = r - D * (r * D).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
    b = np.cross(D, a)
    S = np.asarray(S).reshape(-1, 1)
    L, W = a * S * elong, b * S
    q = D * S * fold
    V = np.stack([P - L, P + W * 0.62 - q * 0.6, P + L, P - W * 0.62 - q * 0.6], 1).reshape(-1, 3)
    F = np.arange(4 * n).reshape(-1, 4)
    g = np.cross(V[1::4] - V[0::4], V[2::4] - V[0::4]); bad = (g * NRM).sum(1) < 0
    F[bad] = F[bad][:, ::-1]
    N_ = np.repeat(NRM[:, None], 4, 1).reshape(-1, 3)
    UV = np.repeat(U[:, None], 4, 1).reshape(-1, 2)
    return V, F, N_, UV


def leaves(P, D, S, NRM, U, rng):
    """Pointed heart-shaped leaves hanging tip down, folded along the middle: two quads each."""
    n = len(P); r = np.tile([0.0, 0.0, -1.0], (n, 1)) + 0.45 * rng.normal(size=(n, 3))
    a = r - D * (r * D).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; b = np.cross(D, a); S = np.asarray(S).reshape(-1, 1)
    q = lambda u, w, f: P + a * S * u + b * S * w - D * S * f
    base, tip = q(-0.55, 0, 0), q(1.15, 0, 0.10)
    R1, R2, L1, L2 = q(-0.80, 0.62, 0.22), q(0.10, 0.78, 0.30), q(-0.80, -0.62, 0.22), q(0.10, -0.78, 0.30)
    V = np.stack([base, R1, R2, tip, base, tip, L2, L1], 1).reshape(-1, 3); F = np.arange(8 * n).reshape(-1, 4)
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N2 = np.repeat(NRM, 2, 0); bad = (g * N2).sum(1) < 0; F[bad] = F[bad][:, ::-1]
    U2 = np.repeat(U, 8, 0).copy(); U2[1::8, 1] *= 0.82; U2[2::8, 1] *= 0.82; U2[6::8, 1] *= 0.82; U2[7::8, 1] *= 0.82
    return V, F, np.repeat(NRM, 8, 0), U2


def daisy(name, seed, petal, eye, green, h=0.42, r=0.075):
    """Small wildflower on a stem."""
    rng = np.random.default_rng(seed); parts = []
    for k in range(3):
        o = np.array([rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), h * rng.uniform(0.85, 1.15)]); ax = np.array([rng.uniform(-0.5, 0.2), rng.uniform(-0.6, 0.0), 1.0]); ax /= np.linalg.norm(ax)
        parts.append((*pipe([(o[0] * 0.4, o[1] * 0.4, -0.02), (o[0] * 0.7, o[1] * 0.7, o[2] * 0.6), o], [0.006, 0.005, 0.004], 5), 2))
        x = np.cross(ax, [0, 1, 0.1]); x /= np.linalg.norm(x); y = np.cross(ax, x); V, F = [], []
        for j in range(9):
            t = 2 * math.pi * j / 9; d = x * math.cos(t) + y * math.sin(t); s = np.cross(ax, d); i = len(V)
            V += [o + d * r * 0.2, o + d * r * 0.72 + s * r * 0.24 + ax * 0.008, o + d * r * 1.05 + ax * 0.004, o + d * r * 0.72 - s * r * 0.24 + ax * 0.008]; F.append((i, i + 3, i + 2, i + 1))
        V = np.array(V); parts.append((V, np.array(F), np.tile(ax, (len(V), 1)), np.full((len(V), 2), 0.8), 0))
        V = np.array([o + (x * math.cos(t) + y * math.sin(t)) * r * 0.30 * q + ax * z_ for q, z_ in ((1, 0.006), (0.55, 0.022)) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)] + [o + ax * 0.026] * 8)
        F = [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [(8 + i, 8 + (i + 1) % 8, 16 + (i + 1) % 8, 16 + i) for i in range(8)]; parts.append((V, np.array(F), np.tile(ax, (len(V), 1)), np.full((len(V), 2), 0.8), 1))
    return build_cards(name, parts, [petal, eye, green])


def build_cards(name, parts, mats):
    """parts: list of (V, F, N, UV, material index). Faces may be quads only."""
    V = np.concatenate([p[0] for p in parts]); UV = np.concatenate([p[3] for p in parts]); NR = np.concatenate([p[2] for p in parts])
    F, MI, k = [], [], 0
    for p in parts:
        F.append(p[1] + k); MI.append(np.full(len(p[1]), p[4], np.int32)); k += len(p[0])
    F, MI = np.concatenate(F), np.concatenate(MI)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(4 * len(F)); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(F), 4, dtype=np.int32))
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", MI)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", UV[F.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True)
    fa = me.attributes.new("fn", "FLOAT_VECTOR", "POINT")
    fa.data.foreach_set("vector", (NR / (np.linalg.norm(NR, axis=1, keepdims=True) + 1e-9)).astype(np.float32).ravel())
    nn = NR[F.ravel()]; nn = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
    me.normals_split_custom_set(nn.astype(np.float32))
    return me


def pipe(P, R, n=7):
    """Tapered round branch through points P with radii R, as quads."""
    P = np.asarray(P, float); m = len(P)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    ref = np.array([0.31, 0.95, 0.05])
    V, NR = [], []
    for p, t, r in zip(P, T, R):
        a = np.cross(t, ref); a /= np.linalg.norm(a) + 1e-9; b = np.cross(t, a)
        for k in range(n):
            q = 2 * math.pi * k / n
            d = a * math.cos(q) + b * math.sin(q)
            V.append(p + d * r); NR.append(d)
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)]
    V, NR = np.array(V), np.array(NR)
    UV = np.zeros((len(V), 2)); UV[:, 1] = 0.5
    return V, np.array(F), NR, UV


def sphere_dirs(n, rng):
    d = rng.normal(size=(n, 3)); return d / np.linalg.norm(d, axis=1, keepdims=True)


def blob_leaves(centres, radii, per, size, crown, rng, elong=1.15, squash=0.86, jitter=0.55):
    """Leaves on the skin of overlapping blobs, skipping the ones buried in a neighbour."""
    out = []
    C, R = np.asarray(centres, float), np.asarray(radii, float)
    zlo, zhi = (C[:, 2] - R).min(), (C[:, 2] + R).max()
    for i in range(len(C)):
        n = int(per * (R[i] / R.mean()) ** 2)
        d = sphere_dirs(n, rng)
        rad = R[i] * rng.uniform(0.80, 1.06, n)
        P = C[i] + d * rad[:, None] * np.array([1, 1, squash])
        keep = np.ones(n, bool)
        for j in range(len(C)):
            if j != i:
                q = (P - C[j]) / np.array([1, 1, squash])
                keep &= (q ** 2).sum(1) > (0.74 * R[j]) ** 2
        P, d, rad = P[keep], d[keep], rad[keep]
        face = d + jitter * rng.normal(size=d.shape); face /= np.linalg.norm(face, axis=1, keepdims=True)
        o = P - crown; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9
        nr = 0.62 * d + 0.38 * o + np.array([0, 0, 0.16]); nr /= np.linalg.norm(nr, axis=1, keepdims=True)
        hz = np.clip((P[:, 2] - zlo) / (zhi - zlo), 0, 1)
        dep = np.clip(0.50 * hz + 0.30 * (d[:, 2] * 0.5 + 0.5) + 0.30 * (rad / R[i] - 0.80) / 0.26, 0, 1)
        out.append((P, face, size * rng.uniform(0.75, 1.3, len(P)), nr, np.stack([rng.random(len(P)), dep], 1)))
    P, D, S, N_, U = (np.concatenate(q) for q in zip(*out))
    return cards(P, D, S, N_, U, elong=elong, rng=rng)


def broadleaf(name, seed, mat, trunk, h=8.0, w=3.7, blobs=26, per=1200, size=0.100, open_=0.0):
    rng = np.random.default_rng(seed)
    crown = np.array([0, 0, h * 0.62])
    C, R = [], []
    for k in range(blobs):
        d = sphere_dirs(1, rng)[0]
        q = rng.uniform(0.35, 1.0) ** 0.6
        c = crown + d * q * np.array([w * 0.80, w * 0.80, h * 0.29])
        C.append(c); R.append(rng.uniform(0.22, 0.42) * w * (1.08 - 0.30 * q))
    C.append(crown); R.append(0.52 * w)
    parts = [(*blob_leaves(C, R, per, size, crown - np.array([0, 0, h * 0.15]), rng), 0)]
    base = np.array([0, 0, -0.3]); bend = rng.normal(size=3) * np.array([0.35, 0.35, 0])
    tr = [base, base + [0, 0, h * 0.16] + bend * 0.2, base + [0, 0, h * 0.34] + bend * 0.7, crown + bend * 0.3]
    parts.append((*pipe(curve_pts(tr, 4), np.linspace(0.055 * w + 0.06, 0.05, 13)), 1))
    for k in range(6 + int(open_ * 5)):
        c = C[k]
        s = np.array(tr[1]) * 0.35 + np.array(tr[2]) * 0.65
        parts.append((*pipe(curve_pts([s, (s + c) / 2 + [0, 0, -0.25], c], 4), np.linspace(0.11, 0.03, 9), 5), 1))
    return build_cards(name, parts, [mat, trunk])


def cedar(name, seed, mat, trunk, h=17.0, w=2.6, tiers=50):
    """Japanese cedar: tall, narrow, soft drooping tufts."""
    rng = np.random.default_rng(seed)
    P, D, S, NR, U = [], [], [], [], []
    for i in range(tiers):
        t = i / (tiers - 1)
        z = h * (0.15 + 0.85 * t)
        r = w * (1 - t) ** 0.72 * rng.uniform(0.82, 1.12) + 0.16
        n = int(12 + 24 * (1 - t))
        a = rng.uniform(0, 2 * math.pi, n)
        for u, m in ((1.0, 1.0), (0.62, 0.8)):
            rr = r * u * rng.uniform(0.75, 1.12, n)
            p = np.stack([rr * np.cos(a), rr * np.sin(a), z - 0.34 * rr + rng.normal(0, 0.18, n)], 1)
            o = np.stack([np.cos(a), np.sin(a), np.full(n, 0.55)], 1); o /= np.linalg.norm(o, axis=1, keepdims=True)
            for j in range(8):
                q = p + rng.normal(size=p.shape) * 0.19
                P.append(q); D.append(o + 0.55 * rng.normal(size=o.shape)); S.append(rng.uniform(0.13, 0.22, n) * m); NR.append(o)
                U.append(np.stack([rng.random(n), np.clip((0.35 + 0.55 * t) * (0.35 + 0.65 * u) + rng.normal(0, 0.12, n) + 0.18 * (u == 1), 0, 1)], 1))
            a = a + 0.4
    P, D, S, NR, U = (np.concatenate(q) for q in (P, D, S, NR, U))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    up = np.stack([P[:, 0], P[:, 1], np.full(len(P), -1.6)], 1); up /= np.linalg.norm(up, axis=1, keepdims=True)
    parts = [(*cards(P, D, S, NR, U, elong=2.5, up=up, rng=rng), 0)]
    parts.append((*pipe([(0, 0, -0.4), (0, 0, h * 0.4), (0, 0, h * 0.98)], [0.030 * h * 0.55, 0.02 * h * 0.5, 0.03]), 1))
    return build_cards(name, parts, [mat, trunk])


def bamboo(name, seed, mat, stem, n=15, h=11.0, spread=1.5):
    rng = np.random.default_rng(seed)
    parts, P, D, S, NR, U = [], [], [], [], [], []
    for k in range(n):
        a, r = rng.uniform(0, 6.28), spread * math.sqrt(rng.random())
        b = np.array([r * math.cos(a), r * math.sin(a), -0.2]); H = h * rng.uniform(0.72, 1.08)
        la = rng.uniform(0, 6.28); ln = rng.uniform(0.5, 2.0)
        pts = [b + np.array([math.cos(la) * ln * u ** 3, math.sin(la) * ln * u ** 3, H * u - 0.7 * u ** 5]) for u in np.linspace(0, 1, 12)]
        parts.append((*pipe(pts, np.linspace(0.055, 0.014, 12) * rng.uniform(0.8, 1.2), 7), 1))
        for u in np.linspace(0.34, 1.0, 15):
            c = b + np.array([math.cos(la) * ln * u ** 3, math.sin(la) * ln * u ** 3, H * u - 0.7 * u ** 5])
            m = 15
            o = sphere_dirs(m, rng) * np.array([1, 1, 0.55])
            q = c + o * rng.uniform(0.25, 0.95, m)[:, None] * (1.15 - 0.45 * u)
            P.append(q); d = o + 0.8 * rng.normal(size=o.shape); d[:, 2] += 0.5; D.append(d / np.linalg.norm(d, axis=1, keepdims=True))
            nr = o + np.array([0, 0, 0.55]); NR.append(nr / np.linalg.norm(nr, axis=1, keepdims=True))
            S.append(rng.uniform(0.10, 0.17, m)); U.append(np.stack([rng.random(m), np.clip(0.25 + 0.6 * u + rng.normal(0, 0.12, m), 0, 1)], 1))
    P, D, S, NR, U = (np.concatenate(q) for q in (P, D, S, NR, U))
    parts.insert(0, (*cards(P, D, S, NR, U, elong=2.6, up=np.tile([0.3, 0.2, -1.0], (len(P), 1)), rng=rng), 0))
    return build_cards(name, parts, [mat, stem])


def bush(name, seed, mat, r=0.75, blobs=10, per=300, size=0.066, flower=None, nf=0, fr=0.115):
    """Low round shrub, with ball flowers (hydrangea) if a flower material is given."""
    rng = np.random.default_rng(seed)
    C, R = [], []
    for k in range(blobs):
        a, q = rng.uniform(0, 6.28), math.sqrt(rng.random())
        C.append((r * 0.8 * q * math.cos(a), r * 0.8 * q * math.sin(a), r * (0.62 - 0.25 * q) + rng.uniform(-0.05, 0.08))); R.append(r * rng.uniform(0.34, 0.50))
    cr = np.array([0, 0, 0.1])
    parts = [(*blob_leaves(C, R, per, size, cr, rng, elong=1.3), 0)]
    if flower is not None:
        P, D, S, NR, U = [], [], [], [], []
        C, R = np.array(C), np.array(R)
        for k in range(nf):
            i = rng.integers(len(C)); d = sphere_dirs(1, rng)[0]; d[2] = abs(d[2]) * 0.9 + 0.12; d /= np.linalg.norm(d)
            c = C[i] + d * R[i] * 1.02
            m = 64; o = sphere_dirs(m, rng)
            P.append(c + o * fr * np.array([1, 1, 0.82])); D.append(o); S.append(np.full(m, fr * 0.30) * rng.uniform(0.8, 1.2, m)); NR.append(o)
            tone = rng.random()
            U.append(np.stack([np.clip(tone + rng.normal(0, 0.10, m), 0, 1), np.clip(0.5 + 0.5 * o[:, 2], 0, 1)], 1))
        P, D, S, NR, U = (np.concatenate(q) for q in (P, D, S, NR, U))
        parts.append((*cards(P, D, S, NR, U, elong=1.0, fold=0.1, rng=rng), 1))
    return build_cards(name, parts, [mat] + ([flower] if flower else []))


def blades(name, seed, mat, n=46, h=0.55, r=0.24, w=0.016, lean=0.5):
    """Grass tuft: bent blades of three quads each."""
    rng = np.random.default_rng(seed)
    V, F, NR, U = [], [], [], []
    for k in range(n):
        a, q = rng.uniform(0, 6.28), r * math.sqrt(rng.random())
        b = np.array([q * math.cos(a), q * math.sin(a), -0.03]); la = a + rng.normal(0, 0.9); H = h * rng.uniform(0.55, 1.1); ln = lean * H * rng.uniform(0.3, 1.2)
        side = np.array([-math.sin(la + 0.4), math.cos(la + 0.4), 0]); out = np.array([math.cos(la), math.sin(la), 0]); rn = rng.random()
        for i, u in enumerate((0.0, 0.38, 0.72, 1.0)):
            c = b + out * ln * u ** 2 + np.array([0, 0, H * (u - 0.18 * u ** 3)]); ww = w * (1 - u ** 2.2) + 0.0015
            V += [c - side * ww, c + side * ww]; NR += [out * 0.35 + np.array([0, 0, 0.94])] * 2; U += [(rn, 0.08 + 0.92 * u)] * 2
        m = len(V) - 8
        F += [(m + 2 * i, m + 2 * i + 1, m + 2 * i + 3, m + 2 * i + 2) for i in range(3)]
    return build_cards(name, [(np.array(V), np.array(F), np.array(NR), np.array(U), 0)], [mat])


def fern(name, seed, mat, n=11, L=0.85):
    rng = np.random.default_rng(seed)
    P, D, S, NR, U, A = [], [], [], [], [], []
    for k in range(n):
        a = 2 * math.pi * k / n + rng.normal(0, 0.2); l = L * rng.uniform(0.75, 1.1)
        o = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-o[1], o[0], 0]); rn = rng.random()
        for u in np.linspace(0.12, 1, 17):
            c = o * l * u * 0.92 + np.array([0, 0, l * (0.95 * u - 0.98 * u ** 2.3) + 0.04])
            w = 0.24 * l * math.sin(math.pi * min(1, u * 0.93 + 0.07)) ** 0.8
            for sg in (-1, 1):
                P.append(c + s * sg * w * 0.5); A.append(s * sg + o * 0.35); S.append(w * 0.52 + 0.004)
                D.append(np.array([0, 0, 1.0]) + o * (u - 0.3) * 0.8); NR.append(np.array([0, 0, 0.9]) + o * 0.45); U.append((rn, 0.25 + 0.7 * u))
    P, D, S, NR, U, A = map(np.array, (P, D, S, NR, U, A))
    D /= np.linalg.norm(D, axis=1, keepdims=True); NR /= np.linalg.norm(NR, axis=1, keepdims=True)
    S = np.asarray(S); a = A - D * (A * D).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(D, a)
    V = np.stack([P - a * S[:, None], P + b * S[:, None] * 0.24, P + a * S[:, None], P - b * S[:, None] * 0.24], 1).reshape(-1, 3)
    m = len(P)
    return build_cards(name, [(V, np.arange(4 * m).reshape(-1, 4), np.repeat(NR, 4, 0), np.repeat(U, 4, 0), 0)], [mat])


def lump(name, seed, mat, r=3.4):
    """Cheap far-away tree crown."""
    rng = np.random.default_rng(seed)
    C = [(rng.normal(0, r * 0.35), rng.normal(0, r * 0.35), r * 0.9 + rng.normal(0, r * 0.2)) for _ in range(5)]
    return build_cards(name, [(*blob_leaves(C, [r * rng.uniform(0.5, 0.75) for _ in C], 60, r * 0.16, np.array([0, 0, r * 0.4]), rng), 0)], [mat])


def scatter(name, me, P, S, R=None, N_=None):
    """Instance one mesh on many points: every point becomes a small face whose size and turn drive the copy."""
    P = np.asarray(P, float); n = len(P)
    if n == 0:
        return None
    S = np.broadcast_to(np.asarray(S, float), (n,)); R = np.zeros(n) if R is None else np.asarray(R, float)
    up = np.tile([0, 0, 1.0], (n, 1)) if N_ is None else N_ / np.linalg.norm(N_, axis=1, keepdims=True)
    x = np.stack([np.cos(R), np.sin(R), np.zeros(n)], 1); x -= up * (x * up).sum(1, keepdims=True); x /= np.linalg.norm(x, axis=1, keepdims=True)
    y = np.cross(up, x); h = (S / 2)[:, None]
    V = np.stack([P - x * h - y * h, P + x * h - y * h, P + x * h + y * h, P - x * h + y * h], 1).reshape(-1, 3)
    g = bpy.data.meshes.new(name + "_pts")
    g.vertices.add(4 * n); g.vertices.foreach_set("co", V.astype(np.float32).ravel())
    g.loops.add(4 * n); g.loops.foreach_set("vertex_index", np.arange(4 * n, dtype=np.int32))
    g.polygons.add(n); g.polygons.foreach_set("loop_start", np.arange(0, 4 * n, 4, dtype=np.int32))
    g.update(calc_edges=True)
    par = bpy.data.objects.new(name + "_pts", g); link(par)
    ch = bpy.data.objects.new(name, me); link(ch); ch.parent = par
    par.instance_type = "FACES"; par.use_instance_faces_scale = True; par.instance_faces_scale = 1.0
    par.show_instancer_for_render = False
    return par
