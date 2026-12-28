"""Set: the race road above the sea.   build() -> pick(variant), quality.   Variants: start | road | fence (whole) | holes (car-shaped holes) | boss (the newest hole)
The road runs along +y from the start line (y = 0), then turns left round the rock. Straight ahead at the turn stands a white fence, behind it only air."""
import sys
sys.path[:0] = ["/home/claude/jet/car"]
from town import *
import town as TW
import mathutils.geometry as MG

YC, R, TURN = 240.0, 25.0, math.radians(118)            # where the turn starts, its radius (middle of the road), its angle
HW, SEA = 4.1, -24.0                                    # half width of the road, height of the sea
SUN5 = Vector((-.52, -.34, -.78)).normalized()          # from the front right of the cars
L1 = YC + R * TURN
FEN = (YC - 3.0, YC + 34.0)                             # stretch of the outside edge (along s) where the fence stands instead of the wall
FOFF, FH = 6.3, 1.18                                    # fence: metres right of the road's middle, height


def C(s):
    """Middle of the road at s metres after the start line -> x, y, yaw (0 = +y, positive = left)."""
    s = np.asarray(s, float); a = np.clip((s - YC) / R, 0, TURN); e = np.maximum(0, s - L1); y0 = np.minimum(s, YC); return -R + R * np.cos(a) - e * np.sin(a), y0 + R * np.sin(a) + e * np.cos(a), a


def P(s, off, z=0.0):
    """Point 'off' metres to the right of the road's middle."""
    x, y, a = C(s); return np.stack([x + off * np.cos(a), y + off * np.sin(a), np.broadcast_to(z, np.shape(x + off * 0.0)) + 0.0], -1)


def green_hill(name, a, b, c, k=1.0):
    """Wooded far hills: soft patches instead of dots."""
    if name in K._mat: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); bs = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; u = None
    for sc, lo_, hi, cc, am in ((.006, .36, .64, b, 1.0), (.03, .48, .70, c, .55), (.11, .50, .72, "#2f4a2c", .55), (.5, .45, .75, "#dfe0a8", .16)): t = N.add("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = sc * k; t.inputs["Detail"].default_value = 5; N.link(co, t.inputs[0]); u = N.mixc(N.math("MULTIPLY", N.ramp(t.outputs[0], lo_, hi), am), u if u is not None else lin(a), lin(cc))
    N.link(u, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .95; bs.inputs["Specular IOR Level"].default_value = .1; K._mat[name] = m; return m


def far(name, *a, k=1.0, **q):
    o = ridge(name, *a, **q); o.data.materials.clear(); o.data.materials.append(green_hill("gh" + name, *a[5], k=k)); return o


def asphalt():
    if "asph" in K._mat: return K._mat["asph"]
    m = surf("asph", "#7d7975", .82, dirt=.25, dirt_col="#5c564e", var=.10, scale=.18, bump="plaster_n", bstr=.35, bscale=5.0, scratch=.05); N = Nodes(m.node_tree); bs = N.n["Principled BSDF"]; old = bs.inputs["Base Color"].links[0].from_socket; co = N.add("ShaderNodeTexCoord").outputs["Object"]; t = N.add("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 28; t.inputs["Detail"].default_value = 2; N.link(co, t.inputs[0]); c = N.mixc(N.math("MULTIPLY", N.ramp(t.outputs[0], .52, .72), .20), old, lin("#b9b2a8")); a = N.add("ShaderNodeAttribute"); a.attribute_name = "tyre"; c = N.mixc(N.math("MULTIPLY", a.outputs["Fac"], .42), c, lin("#3c3a3a")); N.link(c, bs.inputs["Base Color"]); return m


def strip(name, s0, s1, o0, o1, z, mat, ds=1.0, **k):
    s = np.linspace(s0, s1, max(2, int((s1 - s0) / ds) + 1)); return grid(name, np.stack([P(s, o0, z), P(s, o1, z)], 1), mat, flip=k.pop("flip", False), **k)


def cliff_left(s0, s1, ds, seed=5):
    """The rock on the left of the road."""
    pr = np.array([(-4.55, 0.02), (-5.1, -.10), (-5.5, .10), (-5.9, 1.2), (-6.3, 3.2), (-6.7, 5.2), (-7.6, 6.6), (-8.4, 8.6), (-8.9, 11.0), (-10.6, 12.6), (-13.2, 15.0), (-17.5, 17.5), (-24.5, 21.0)]); q = np.linspace(0, len(pr) - 1, 74); off = np.interp(q, range(len(pr)), pr[:, 0]); z = np.interp(q, range(len(pr)), pr[:, 1])
    s = np.arange(s0, s1 + ds, ds); S_, O = np.meshgrid(s, off, indexing="ij"); Z = np.broadcast_to(z, O.shape).copy(); k = ss(.2, 2.2, Z); n1 = fbm(S_, Z * 1.6, .16, seed, 5); n2 = fbm(S_, O * .5 + Z, .035, seed + 7, 3)
    d = (1.05 * n1 + 1.7 * n2) * k; O2 = np.clip(O + d, -R + .8, -5.3 + .8 * (1 - k)); O2 = np.where(Z < .15, O, O2); Z = Z * (1 + .22 * n2 * k) + .35 * fbm(S_, O, .4, seed + 3, 3) * k; x, y, a = C(S_); return grid("rock%d" % seed, np.stack([x + O2 * np.cos(a), y + O2 * np.sin(a), Z], -1), rock_mat("rockc", "#d9c8a4", "#a8906a", "#6f8f3a"), flip=True), s, off, np.stack([x + O2 * np.cos(a), y + O2 * np.sin(a), Z], -1)


def edge_right(s0, s1, ds, seed=9):
    """Verge and the drop to the sea on the right."""
    s = np.arange(s0, s1 + ds, ds); w = 5.6 + 5.2 * ss(FEN[0] - 6, FEN[0] + 8, s) * (1 - ss(FEN[1] - 4, FEN[1] + 10, s)); pr = np.array([(0, 0), (.25, .0), (.6, .02), (1.0, -.05), (1.15, -1.0), (1.5, -4.0), (2.1, -9.0), (3.0, -16.0), (4.4, SEA - 1.5)]); q = np.linspace(0, len(pr) - 1, 40); u = np.interp(q, range(len(pr)), pr[:, 0]); z = np.interp(q, range(len(pr)), pr[:, 1]); G = np.zeros((len(s), len(q), 3))
    for j in range(len(q)): o = HW + .35 + np.minimum(u[j], 1) * (w - HW - .35) + np.maximum(0, u[j] - 1) * 5.5; n = fbm(s, s * 0 + z[j] * 1.4, .13, seed, 5) * (1.9 if z[j] < -.5 else 0) + (.10 * fbm(s, s * 0 + u[j] * 6, .5, seed + 2, 3) if 0 < u[j] < 1 else 0); G[:, j] = P(s, o + (n if z[j] < -.5 else 0), z[j] + (0 if z[j] < -.5 else n) - (.03 if j == 0 else 0))
    return grid("verge", G, rock_mat("rockc")), w


HOLE = [(-1.36, .0), (-1.28, .34), (-1.05, .62), (-.86, .80), (-.72, .84), (-.58, .80), (-.98, 1.06), (-1.02, 1.20), (-.80, 1.19), (-.42, .98), (-.30, 1.10), (-.24, 1.3), (.24, 1.3), (.30, 1.10), (.42, .98), (.80, 1.19), (1.02, 1.20), (.98, 1.06), (.58, .80), (.72, .84), (.86, .80), (1.05, .62), (1.28, .34), (1.36, .0)]


def carhole(wing=True, arms=False):
    """Outline of a race car seen from behind (x, z): body, driver's head, wing; with arms = the boss waves in it."""
    P_ = [(-1.05, .0), (-1.08, .55), (-.92, .84), (-.55, .92)]
    if wing: P_ += [(-.52, 1.42), (-1.22, 1.42), (-1.24, 1.74), (-.62, 1.74) if arms else (0, 1.74)]
    if arms: P_ += [(-.95, 2.30), (-1.10, 2.62), (-.86, 2.72), (-.60, 2.42), (-.30, 1.95), (-.27, 2.16), (-.16, 2.36), (0, 2.42)]
    if not wing: P_ += [(-.34, 1.02), (-.28, 1.24), (-.12, 1.38), (0, 1.40)]
    return P_ + [(-x, z) for x, z in reversed(P_) if x < 0]


def fence(m, holes, name):
    """A tall fence of white boards with a red cap; whoever went through it left an outline."""
    r = random.Random(4); before = set(bpy.data.objects); H = 2.95; bw = .27; red_ = m["red"]
    polys = [(c, np.array([(x * 1.08, max(-.2, z * 1.06)) for x, z in o], float)) for c, o in holes]; V, F, MI = [], [], []; W2 = [[], []]
    for i, s in enumerate(np.arange(FEN[0], FEN[1], bw)):
        x, y, a = C(s + bw / 2); t = np.array([-math.sin(a), math.cos(a)]); nn = np.array([math.cos(a), math.sin(a)]); c = np.array([x, y]) + nn * (FOFF + .012 * (i % 2)); w = bw / 2 - .006; top = H + .05 * math.sin(i * 2.4)
        n = 13; us = np.linspace(-w, w, n)                               # each board: thin columns, cut exactly where the outline runs
        for k in range(n - 1):
            u0, u1 = us[k], us[k + 1]; um = (u0 + u1) / 2; iv = [(.06, top)]
            for cs, o in polys:
                q = s + bw / 2 + um - cs
                if abs(q) > 1.7: continue
                zz = []; m_ = len(o)
                for e in range(m_):
                    (x0, z0), (x1, z1) = o[e], o[(e + 1) % m_]
                    if (x0 <= q < x1) or (x1 <= q < x0): zz.append(z0 + (z1 - z0) * (q - x0) / (x1 - x0))
                zz.sort(); jag = .035 * math.sin(i * 5.1 + k * 2.2) + .02 * math.sin(k * 5 + i)
                for z0, z1 in zip(zz[::2], zz[1::2]):
                    new = []
                    for a0, a1 in iv:
                        if z1 <= a0 or z0 >= a1: new.append((a0, a1)); continue
                        if z0 > a0 + .03: new.append((a0, z0 + jag))
                        if z1 < a1 - .03: new.append((z1 + jag, a1))
                    iv = new
            for z0, z1 in iv:
                cuts = [z0] + [z for z in (.30, .62) if z0 < z < z1] + [z1]
                for za, zb in zip(cuts, cuts[1:]):
                    b0 = len(V); V += [(*(c + t * u + nn * d), z) for d in (-.014, .014) for u, z in ((u0, za), (u1, za), (u1, zb), (u0, zb))]; f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]; F += [tuple(b0 + j for j in q) for q in f]; MI += [1 if .29 < (za + zb) / 2 < .63 else 0] * 6
    me = mesh("boards", V, F, m["white"]).data; me.materials.append(red_); me.polygons.foreach_set("material_index", MI)
    def inside(s, z, d): return any(cv2.pointPolygonTest(o.astype(np.float32).reshape(-1, 1, 2), (float(s - c), float(z)), True) > d for c, o in polys)
    for z in (.95, 2.45):                                                  # rails behind the boards
        s = np.arange(FEN[0], FEN[1], .12); i = 0; ok = [not inside(q, z, -.05) for q in s]
        while i < len(s) - 1:
            if ok[i] and ok[i + 1]:
                j = i + 1
                while j + 1 < len(s) and ok[j + 1] and j - i < 12: j += 1
                beam(tuple(P(s[i], FOFF + .06, z)), tuple(P(s[j], FOFF + .06, z)), .06, .13, m["white"], .006); i = j
            else: i += 1
    for s in np.arange(FEN[0], FEN[1] + .1, 3.0):
        if not inside(s, .6, -.1) and not inside(s, 2.3, -.1): p = P(s, FOFF + .16, 0); box((.15, .15, 3.1), (p[0], p[1], 1.55), (0, 0, math.degrees(C(s)[2])), m["white"], .012); ball(.10, (p[0], p[1], 3.16), m["red"], seg=16)
    s = np.arange(FEN[0], FEN[1], 1.0); [beam(tuple(P(q, FOFF, H + .06)), tuple(P(q + 1.0, FOFF, H + .06)), .10, .07, red_, .01) for q in s if not inside(q + .5, H + .1, -.3)]
    return [o for o in bpy.data.objects if o not in before]


def stand_sign(m, s, off, png, w, h, z, name, turn=0.0, post=True):
    x, y, a = C(s); p = P(s, off, 0); q = math.degrees(float(a)) + turn; quad(w, h, (p[0], p[1], z), (0, 0, q), picture(name, T4 + png, .45, alpha=True)); b = math.radians(q); box((w * .98, .03, h * .96), (p[0] - .02 * math.sin(b), p[1] + .022 * math.cos(b), z), (0, 0, q), m["wood"], .01) if post is not None else None
    if post: [rod((p[0] + k * w * .36 * math.cos(b) - .06 * math.sin(b), p[1] + k * w * .36 * math.sin(b) + .06 * math.cos(b), 0), (p[0] + k * w * .36 * math.cos(b) - .06 * math.sin(b), p[1] + k * w * .36 * math.sin(b) + .06 * math.cos(b), z + h * .4), .045, m["wood"]) for k in (-1, 1)]


HOLES = [(YC + 5.0, carhole(True)), (YC + 9.0, carhole(False)), (YC + 18.6, carhole(True)), (YC + 24.0, carhole(False))]
BOSS = (YC + 13.4, carhole(True, True))


def build(quick=False, seed=1):
    M = mats(); pl = plants(); g = np.random.default_rng(3); r = random.Random(8); G = {}; asp = asphalt(); wh = surf("rline", "#f7f3e8", .6, dirt=.3, var=.05); rd = surf("kerbr", "#d8281c", .55, dirt=.2, var=.05)
    S0, S1 = -70.0, L1 + 60
    s = np.concatenate([np.arange(S0, YC - 2, 2.0), np.arange(YC - 2, L1 + 2, .5), np.arange(L1 + 2, S1, 2.0)]); o = np.linspace(-HW - .5, HW + .4, 40); SS, OO = np.meshgrid(s, o, indexing="ij"); x, y, a = C(SS); ty = np.exp(-((np.abs(OO - 1.9) - .85) / .30) ** 2) + np.exp(-((np.abs(OO + 1.9) - .85) / .30) ** 2)
    sk = np.exp(-((np.abs(OO - (1.6 + .010 * np.maximum(0, SS - YC + 26) ** 1.5 * (SS < YC + 10))) - .8) / .16) ** 2) * ss(YC - 28, YC - 20, SS) * (1 - ss(YC + 3, YC + 10, SS)); grid("road", np.stack([x + OO * np.cos(a), y + OO * np.sin(a), .02 - .012 * (OO / HW) ** 2], -1), asp, attrs=dict(tyre=np.clip(.45 * ty + 1.6 * sk, 0, 1)))
    for o0 in (-3.86, 3.74): strip("ln", S0, S1, o0, o0 + .13, .026, wh)
    for q in np.arange(S0, S1, 7.0): strip("ds", q, q + 3.0, -.06, .07, .028, wh)
    # start line: chequered band, grid boxes
    n = 20; w = 2 * 3.7 / n
    for i in range(n):
        for j in range(4): box((w, w, .006), (-3.7 + (i + .5) * w, -.2 + j * w, .024), mat=wh if (i + j) % 2 else M["iron"], bevel=0)
    # kerbs in the turn
    for side, a0, a1 in ((-1, YC - 6, L1 + 6), (1, YC - 26, FEN[1] + 6)):
        for k, q in enumerate(np.arange(a0, a1, 1.0)): o0 = side * (HW - .02); strip("kb", q, q + .98, min(o0, o0 + side * .55), max(o0, o0 + side * .55), .055, rd if k % 2 else wh, ds=.5)
    # rock on the left, verge and drop on the right
    _, sl, ol, PL_ = cliff_left(S0, L1 + 50, .55 if not quick else 1.2); edge_right(S0, L1 + 50, .8)
    wall = M["wall"]
    for a0, a1 in ((S0, FEN[0]), (FEN[1], L1 + 45)):
        for q in np.arange(a0, a1 - .1, 4.0): e = min(a1, q + 4.0); p, t = P(q, 5.05, .20), P(e, 5.05, .20); beam(tuple(p), tuple(t), .42, .66, wall, .03); p, t = P(q, 5.05, .57), P(e, 5.05, .57); beam(tuple(p), tuple(t), .54, .10, M["stone"], .02)
    # plants: on the ledges, along the foot of the rock, on the verge
    nr = len(sl); flat = [(i, j) for i in range(1, nr - 1, 2) for j in range(20, 72, 3)]; r.shuffle(flat); cnt = 0
    for i, j in flat:
        p = PL_[i, j]; d = PL_[i, min(73, j + 2)] - PL_[i, j - 2]; slope = abs(d[2]) / (math.hypot(d[0], d[1]) + 1e-6)
        if slope < 1.6:
            k = r.random(); kind = "mac" if k < .55 else ("bou" if k < .68 else ("gin" if k < .80 else ("cyp" if p[2] > 9 and k < .86 else ("pine" if p[2] > 9 and k < .93 else "mac")))); v = pl[kind]; leafy(v[r.randrange(len(v))], tuple(p + np.array([0, 0, -.25])), r.uniform(.7, 1.3) * (1.0 if kind not in ("cyp", "pine") else .8), r.uniform(0, 360)); cnt += 1
            if cnt > (260 if not quick else 90): break
    for q in np.arange(S0, L1 + 30, 2.1): 
        if r.random() < .75: p = P(q + r.uniform(-1, 1), -5.25 + r.uniform(-.25, .15), -.02); leafy(pl["grass"][r.randrange(2)], tuple(p), r.uniform(.7, 1.3), r.uniform(0, 360))
        if r.random() < .16: p = P(q, -5.75, .0); leafy(pl[("bou", "mac", "gin")[r.randrange(3)]][0], tuple(p), r.uniform(.5, .85), r.uniform(0, 360))
        if r.random() < .30: p = P(q, 5.75 + r.uniform(0, .5), -.1); leafy(pl[("mac", "bou", "gin", "grass")[r.randrange(4)]][0], tuple(p), r.uniform(.5, .95), r.uniform(0, 360))
    for q in np.arange(FEN[0], FEN[1], .55): 
        for _ in range(3): o_ = r.uniform(FOFF + .3, FOFF + 4.2); p = P(q, o_, -.03); leafy(pl["grass"][r.randrange(2)], tuple(p), r.uniform(.5, 1.0), r.uniform(0, 360))
    for i, q in enumerate(np.arange(S0 + 3, FEN[0] - 24, 11.5)):            # sea side: umbrella pines, cypresses, flowers hanging over the wall
        q += r.uniform(-2.5, 2.5); p = P(q, 6.0, -.4)
        if abs(q - 4) > 12: leafy(pl[("pine", "cyp", "pine")[i % 3]][0 if i % 3 == 1 else i % 2], tuple(p), (.72, .55, .80)[i % 3], 70 * i)
        for k in range(2): p = P(q + 4.2 + 1.1 * k, 5.05 + .1 * k, .42); leafy(pl[("bou", "gin")[(i + k) % 3 == 2]][0], tuple(p), r.uniform(.55, .8), r.uniform(0, 360))
    # start: banner over the road, bunting, flower tubs
    for sx in (-1, 1): cyl(.10, 5.7, (sx * 4.62, 2.4, 2.85), mat=M["white"], n=20, bevel=.01); ball(.17, (sx * 4.62, 2.4, 5.78), M["brass"]); [cyl(.102, .28, (sx * 4.62, 2.4, z), mat=M["red"], n=20) for z in (.8, 1.9, 3.0)]
    quad(5.4, 1.987, (0, 2.30, 4.62), (0, 0, 0), picture("s_start", T4 + "s_start.png", .5, alpha=False)); quad(5.4, 1.987, (0, 2.50, 4.62), (0, 0, 180), picture("s_start", T4 + "s_start.png", .5, alpha=False)); [rod((-4.6, 2.4, z), (4.6, 2.4, z), .03, M["iron"]) for z in (3.62, 5.62)]
    for a_, b_ in (((-7.4, -6, 7.2), (4.62, 2.4, 5.6)), ((-7.6, 12, 7.5), (4.62, 2.4, 5.6)), ((-7.4, -20, 7.0), (5.0, -12, 4.2))): bunting(a_, b_, .9, 18)
    rod((5.0, -12, 0), (5.0, -12, 4.3), .05, M["white"])
    for q in (-9.0, -4.5, 7.0, 11.0): pot_tree("lemon" if q % 2 else "bou", (4.35, q, 0), .9)
    # straw bales and tyres where the turn begins
    st = surf("straw", "#d9b04a", .95, dirt=.2, var=.25, scale=.3, bump="wood", bstr=.5)
    for i, q in enumerate(np.arange(FEN[0] - 14, FEN[0] - 1, 1.55)): p = P(q, 4.62, .28); box((.55, 1.45, .56), tuple(p), (0, r.uniform(-2, 2), math.degrees(float(C(q)[2])) + r.uniform(-4, 4)), st, .05)
    stand_sign(M, YC - 7.0, 6.9, "s_corner.png", 3.3, 1.53, 2.35, "s_corner", -4)
    base = dict(road=fence(M, HOLES[:0], "fw"), holes=fence(M, HOLES, "fh"), boss=fence(M, HOLES + [BOSS], "fb"))
    # sea, far coast, the town we come from
    x = np.concatenate([-np.geomspace(6000, 80, 40), np.linspace(-70, 260, 110), np.geomspace(275, 7000, 50)]); y = np.concatenate([-np.geomspace(5000, 200, 30), np.linspace(-190, 420, 120), np.geomspace(440, 9000, 40)]); X, Y = np.meshgrid(x, y); near = np.exp(-np.maximum(0, np.maximum(X - 12, 0) + np.maximum(0, Y - YC - R - 14)) / 16.0) * (X > -160); near = np.maximum(near, np.exp(-np.abs(np.hypot(X - 60, Y + 330) - 150) / 12.0) * .8); grid("sea", np.stack([X, Y, np.full_like(X, SEA)], -1), sea_mat(), attrs=dict(near=near))
    def hill(x, y): x, y = np.asarray(x, float), np.asarray(y, float); d = -(y + 215) * .55 - np.maximum(0, x - 40) * .55 + np.maximum(0, -x) * .2; return SEA - 3 + 78 * ss(0, 160, d + 8 * fbm(x, y, .012, 31, 3)) + 10 * fbm(x, y, .02, 33, 4) * ss(5, 40, d)
    x = np.linspace(-420, 330, 150); y = np.linspace(-620, -190, 90); X, Y = np.meshgrid(x, y); grid("oldtown", np.stack([X, Y, hill(X, Y)], -1), rock_mat("rockt", g="#5f8a34")); keep = lambda x, y: SEA + 1.5 < float(hill(np.array(x), np.array(y))) < 34
    D = slope_town((-190, 200), 6, 60 if quick else 210, -470, -205, hill, keep); church((-28, -330, float(hill(-28, -330)) - .3), 1.7, 180)
    n = 50 if quick else 330; x, y = g.uniform(-300, 260, n * 5), g.uniform(-560, -200, n * 5); z = hill(x, y); q = [i for i in range(len(x)) if z[i] > SEA + 2 and all((x[i] - a) ** 2 + (y[i] - b) ** 2 > 26 for a, b in D)][:n]; k = g.integers(4, size=len(q))
    for i, me in enumerate((pl["cyp"][0], pl["pine"][0], pl["tree"][0], pl["pine"][1])): FL.scatter("ot%d" % i, me, np.stack([x[q], y[q], z[q] - .3], 1)[k == i], g.uniform(.9, 1.5, (k == i).sum()), g.uniform(0, 6.28, (k == i).sum()))
    for i, (x, y, a, c, mst, s_) in enumerate(((95, 58, 30, "#1d4fa0", 1, 4.2), (130, 84, -20, "#d2281c", 1, 4.6), (90, 108, 60, "#f4efe2", 1, 4.0), (140, 150, 10, "#f0a21c", 1, 4.6), (100, 176, -40, "#2f8f86", 1, 4.0), (190, 120, 30, "#d2281c", 1, 5.0), (60, 60, 20, "#d2281c", 1, 3.0), (85, 130, -15, "#1d4fa0", 1, 3.2), (48, 190, 40, "#f0a21c", 1, 2.6), (120, 20, 70, "#2f8f86", 1, 3.4), (70, 330, 10, "#d2281c", 1, 3.0), (20, 380, -30, "#1d4fa0", 1, 3.2), (-40, 420, 25, "#f0a21c", 1, 3.0), (150, 240, 60, "#f4efe2", 1, 3.6), (40, -60, -50, "#1f6b4a", 1, 2.6))): boat(c, mst).put((x, y, SEA + .1), (r.uniform(-3, 3), r.uniform(-4, 4), a), s_)
    far("a", 900, -900, 1500, 260, 3, ("#5f7a5a", "#7f9468", "#a89a78"), z0=SEA - 3); far("b", 1900, -2600, 1200, 560, 5, ("#6a8a8c", "#84a09a", "#a8b4a8"), z0=SEA - 3); far("c", 3600, -900, 5200, 900, 8, ("#8aa8bc", "#9cb6c6", "#b4c8d2"), z0=SEA - 3, depth=1500)
    # mountains behind the town, seen when we look back
    o = far("d", 0, -2600, 1500, 620, 12, ("#6a8a8c", "#84a09a", "#a8b4a8"), z0=SEA - 3); o.rotation_euler = (0, 0, math.pi); o.location = (0, -1500, 0); o = far("e", 0, -1500, 600, 300, 14, ("#5f7a5a", "#7f9468", "#a89a78"), z0=SEA - 3); o.rotation_euler = (0, 0, math.pi); o.location = (0, -760, 0)
    sky(.95); L = sun(SUN5, 5.2, "#ffe9c6", .8)

    def pick(v):
        for k, o in base.items():
            for e in o: e.hide_render = k != (v if v in base else "road")
    def aim(d): L.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()
    pick.aim = aim; pick.sun0 = SUN5; return pick, dict(bounces=4, diffuse=2, glossy=3, thr=.06, spp=14)


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; reset(); t = time.time(); pick, q = build(quick="q" in A); print("built %.1f" % (time.time() - t), flush=True)
    V = {"27": ((-1.2, 11.0, 1.7), (.3, 0, 1.5), 27, "road"), "29": ((-3.9, 52.0, 1.25), (4.0, 56, .85), 26, "road"), "33": ((.8, 118.0, 1.25), (-.2, 108, 1.1), 30, "road"), "40": ((-.4, YC - 20, 1.45), (4.2, YC + 13, 1.55), 27, "holes"), "44": ((7.9, YC + 17.2, 1.35), (0, YC - 4, .9), 27, "holes"), "42": ((3.4, YC + 24.5, 1.5), (-1.0, YC, .9), 26, "holes"), "48": ((1.0, YC + 1.0, 1.7), (*P(YC + 14.6, FOFF)[:2], 1.5), 30, "boss"), "up": ((9, -14, 9.5), (-2, 40, 0), 22, "road")}
    for k in [a for a in A if a in V]:
        l, tg, f, v = V[k]; pick(v); cycles(486, 864, 10, 4, 2, 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tuple(float(e) for e in tg), lens=f, roll=0)).data.clip_end = 30000; t = time.time(); render("/home/claude/jet/car/pv/cliff_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
