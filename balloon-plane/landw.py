"""Snow, mountains, firs, chalets, clouds."""
import math, random, sys
sys.path[:0] = ["/home/claude/jet/wing", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/bridge"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import flora as FL, land, town as TW
from land import grid, fbm, ss
import set_valley as SV
from dims import *
T10 = "/home/claude/jet/wing/tex/"


def snow_mat(name="w_snow", rock=False, bump=.35):
    if name in K._mat and K._mat[name].name in bpy.data.materials: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; c = lin("#f3f7fd"); b.inputs["Roughness"].default_value = .62; b.inputs["Specular IOR Level"].default_value = .35; b.inputs["Subsurface Weight"].default_value = .0
    def noise(s, d=4): n = N.add("ShaderNodeTexNoise"); N.link(co, n.inputs["Vector"]); n.inputs["Scale"].default_value = s; n.inputs["Detail"].default_value = d; return n.outputs[0]
    if rock:
        a = N.add("ShaderNodeAttribute"); a.attribute_name = "rock"; r = N.ramp(N.math("ADD", a.outputs["Fac"], N.math("MULTIPLY", N.math("SUBTRACT", noise(.035, 6), .5), 1.1)), .46, .60); rc = N.mixc(N.ramp(noise(.02, 8), .35, .65), lin("#4a5468"), lin("#8a8f9c")); N.link(N.mixc(r, c, rc), b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value = c
    bp = N.add("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 6.0 if rock else .05; N.link(noise(.05 if rock else 3.5, 6), bp.inputs["Height"]); N.link(bp.outputs[0], b.inputs["Normal"]); K._mat[name] = m; return m


def ridged(x, y, f, seed, oct=5):
    s, a, w = 0, 1.0, 1.0
    for k in range(oct): n = 1 - 2 * np.abs(land.vnoise(x + 31 * k, y - 17 * k, f, seed + k)); n = n * n; s = s + a * n * w; w = np.clip(n * 1.5, 0, 1); a *= .5; f *= 2.07
    return s / 1.7


def peaks(x, y, r0, r1, H, seed):
    r = np.hypot(x, y); return ss(r0, r1, r) ** 1.15 * H * (.22 + 1.05 * ridged(x, y, .0016, seed)) + ss(r0 * .6, r1, r) * 18 * fbm(x, y, .01, seed + 9, 4)


def mountains(r0=90, r1=620, H=330, seed=3, far=3200, n=(200, 420), hole=0.0, gap=None):
    """A ring of snowy mountains round the place. gap = (angle, half width): a valley there."""
    r = np.concatenate([np.linspace(hole, r0, 40), np.geomspace(r0 * 1.02, far, n[0])]); t = np.linspace(0, 2 * math.pi, n[1], endpoint=False); R, T = np.meshgrid(r, t, indexing="ij"); X, Y = R * np.cos(T), R * np.sin(T); Z = peaks(X, Y, r0, r1, H, seed)
    if gap: d = np.abs((T - math.radians(gap[0]) + math.pi) % (2 * math.pi) - math.pi); Z = Z * (1 - .80 * (1 - ss(math.radians(gap[1]) * .5, math.radians(gap[1]), d)))
    gr = np.gradient(Z, axis=0) / np.maximum(np.gradient(R, axis=0), 1e-3); gt = np.gradient(Z, axis=1) / np.maximum(R * 2 * math.pi / n[1], 1); sl = np.hypot(gr, gt); return grid("mount", np.stack([X, Y, Z], -1), snow_mat("w_mount", True, .5), closed=True, attrs=dict(rock=np.clip(sl * .78 - .10 + .15 * ss(150, 400, Z), 0, 1.2)))


def height_at(x, y, r0, r1, H, seed): return peaks(np.asarray(x, float), np.asarray(y, float), r0, r1, H, seed)


def fir(name="fir", seed=1, h=9.0, w=2.5, tiers=8, snow=.75):
    """Fir tree with snow on every branch; one mesh."""
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    g = np.random.default_rng(seed); before = set(bpy.data.objects); gm = surf("w_fir", "#1c4a38", .85, dirt=.1, var=.14, scale=.8); sm = snow_mat(); tr = surf("w_trunk", "#4a3222", .9, dirt=.2)
    V, F, MI = [], [], []
    def add(P, mi, n):
        o = len(V); V.extend(P.reshape(-1, 3)); m = len(P)
        for i in range(m - 1):
            for j in range(n): F.append((o + i * n + j, o + i * n + (j + 1) % n, o + (i + 1) * n + (j + 1) % n, o + (i + 1) * n + j)); MI.append(mi)
    n = 26; t = np.linspace(0, 2 * math.pi, n, endpoint=False); add(np.array([np.stack([.16 * k * np.cos(t), .16 * k * np.sin(t), np.full(n, z)], 1) for k, z in ((1.1, -.5), (.8, h * .5))]), 2, n)
    for i in range(tiers):
        u = i / tiers; z0 = h * (.10 + .82 * u); R = w * (1 - u) ** .85 * (1 + .1 * g.normal()) + .15; L = h / tiers * 1.75; ph = g.uniform(0, 6.28); sp = 1 + .26 * np.cos(t * 9 + ph) + .12 * np.cos(t * 5 + 2 * ph) + .08 * g.normal(size=n); dr = .30 * (sp - 1) * R
        add(np.array([np.stack([R * k * sp ** (k > .3) * np.cos(t), R * k * sp ** (k > .3) * np.sin(t), z0 + L * (1 - k) * .85 - dr * k - .25 * R * k ** 2], 1) for k in (1.0, .92, .6, .3, .02)]), 0, n); q = .93 * (1 + .05 * g.normal(size=n)); add(np.array([np.stack([R * k * q * sp ** (k > .3) * np.cos(t), R * k * q * sp ** (k > .3) * np.sin(t), z0 + .12 * R * (1 - k ** 3) + .05 + L * (1 - k) * .85 - dr * k - .25 * R * k ** 2 + (.09 if k < .95 else -.02)], 1) for k in (1.0, .9, .6, .3, .02)]), 1, n)
    o = mesh(name, np.array(V), F, smooth=40, mats=[gm, sm, tr], mi=MI); me = o.data; me.name = name; bpy.data.objects.remove(o); return me


def forest(n, r0, r1, H, seed, rmin, rmax, zmax=170, keep=None, s=(.8, 1.5), g0=7):
    g = np.random.default_rng(g0); m = n * 6; t = g.uniform(0, 2 * math.pi, m); r = np.sqrt(g.uniform(rmin ** 2, rmax ** 2, m)); x, y = r * np.cos(t), r * np.sin(t); z = height_at(x, y, r0, r1, H, seed); ok = (z < zmax * g.uniform(.5, 1, m)) & (fbm(x, y, .012, 77, 3) > -.10); ok &= keep(x, y) if keep else True; i = np.where(ok)[0][:n]; k = g.integers(0, 3, len(i))
    for j in range(3): FL.scatter("firs%d_%d" % (j, g0), fir("fir%d" % j, j + 1, 9.5 + j, 2.4 + .2 * j, 8), np.stack([x[i], y[i], z[i] - .4], 1)[k == j], g.uniform(*s, (k == j).sum()), g.uniform(0, 6.28, (k == j).sum()))


# ------------------------------------------------------------------ houses
def cmats():
    return dict(wood=surf("c_wood", "#7a4a28", .65, dirt=.25, var=.16, bump="wood", bstr=.3), wood2=surf("c_wood2", "#5a3219", .6, dirt=.2, var=.14, bump="wood", bstr=.3), pane=glow("c_pane", "#ffbf66", 1.9), dpane=surf("c_dp", "#22344a", .08, coat=1.0, dirt=0, var=0), white=surf("c_wht", "#fbf6ea", .7, dirt=.1, var=.04), ice=surf("c_ice", "#cfeaf8", .08, coat=1.0, dirt=0, var=0), stone=surf("c_stone", "#9a948a", .9, dirt=.3, var=.2, bump="plaster_n", bstr=.8), iron=surf("c_iron", "#22262c", .45, metal=.6, dirt=.1), snow=snow_mat())


def planks(w, h, c, n, mat, rot=0):
    for i in range(n): box((w, .06, h / n - .012), (c[0], c[1], c[2] - h / 2 + h * (i + .5) / n), (0, 0, rot), mat, .006)


def chalet(seed, w=8.5, d=9.0, col="#f6e9cf", sh="#1f6b4a", sign=None, lit=.75, flo=True):
    """Front looks to -y, foot at y = 0. The roof ridge runs from front to back, half a metre of snow on it."""
    k = ("ch", seed, w, d, col, sh, sign)
    if k in TW._B: return TW._B[k]
    M = cmats(); r = random.Random(seed); H1, H2 = 3.0, 2.7; a = math.radians(27); ov = 1.05; rise = (w / 2) * math.tan(a); S = surf("csh" + sh, sh, .55, dirt=.15, var=.08, coat=.1); pl = surf("cpl" + col, col, .88, dirt=.18, var=.06, bump="plaster_n", bstr=.3)
    def win(x, z, ww=.95, hh=1.15, on=True):
        quad(ww, hh, (x, -.02, z), (0, 0, 0), M["pane"] if on else M["dpane"]); [box((.09, .10, hh + .18), (x + s * (ww / 2 + .04), -.05, z), mat=M["white"], bevel=.01) for s in (-1, 1)]; [box((ww + .2, .12, .09), (x, -.05, z + s * (hh / 2 + .05)), mat=M["white"], bevel=.01) for s in (-1, 1)]; box((.05, .06, hh), (x, -.04, z), mat=M["white"], bevel=0); box((ww, .06, .05), (x, -.04, z + .1), mat=M["white"], bevel=0); box((ww + .34, .26, .14), (x, -.14, z - hh / 2 + .0), mat=M["snow"], bevel=.06, seg=3)
        for s in (-1, 1): box((.46, .05, hh + .05), (x + s * (ww / 2 + .32), -.06, z), (0, 0, s * 5), S, .01); box((.10, .055, .10), (x + s * (ww / 2 + .32), -.075, z), (0, 45, s * 5), M["white"], 0)
    with Bag("chalet%d" % seed, False) as b:
        box((w, d, H1), (0, d / 2, H1 / 2), mat=pl, bevel=.05); box((w + .1, d + .1, .9), (0, d / 2, .42), mat=M["stone"], bevel=.04); box((w - .02, d - .02, H2), (0, d / 2, H1 + H2 / 2), mat=M["wood"], bevel=.02); planks(w + .02, H2, (0, -.01, H1 + H2 / 2), 11, M["wood"])
        for y in (.0, d): mesh("gable", [(-w / 2, y, H1 + H2), (w / 2, y, H1 + H2), (0, y, H1 + H2 + rise)], [(0, 1, 2), (2, 1, 0)], M["wood"])
        for i in range(9): z = H1 + H2 + rise * (i + .5) / 9; ww = w * (1 - (i + .5) / 9); box((ww, .06, rise / 9 - .012), (0, -.01, z), mat=M["wood"], bevel=.006)
        L = (w / 2 + ov) / math.cos(a)
        for s in (-1, 1):
            c = np.array([s * (w / 2 + ov) / 2, d / 2 - .35, H1 + H2 + rise - (w / 2 + ov) / 2 * math.tan(a)]); n = np.array([s * math.sin(a), 0, math.cos(a)]); box((L, d + 2.5, .16), tuple(c + n * .10), (0, s * 27, 0), M["wood2"], .02); th = .46 + .1 * r.random(); box((L + .16, d + 2.66, th), tuple(c + n * (.18 + th / 2)), (0, s * 27, 0), M["snow"], .20, 5); box((L, .09, .30), tuple(c + n * .06 + [0, -(d + 2.5) / 2, 0]), (0, s * 27, 0), M["white"], .01)
            ex = s * (w / 2 + ov - .02); ez = H1 + H2 - ov * math.tan(a) + .10
            for i in range(20): y = -1.5 + (d + 2.3) * (i + r.random()) / 20; q = r.uniform(.15, .75); cyl(.045, q, (ex, y, ez - q / 2), (180, 0, 0), M["ice"], n=8, r2=.004)
        # balcony with a carved railing
        z = H1 + .05; box((w + .1, 1.15, .12), (0, -.58, z), mat=M["wood2"], bevel=.02); box((w + .1, .10, .12), (0, -1.12, z + .98), mat=M["wood2"], bevel=.02); box((w + .16, .26, .17), (0, -1.12, z + 1.10), mat=M["snow"], bevel=.07, seg=4); [box((.13, .04, .84), (x, -1.12, z + .50), mat=M["wood"], bevel=.01) for x in np.arange(-w / 2 + .1, w / 2, .19)]; [box((.14, .14, 1.0), (x, -1.12, z + .5), mat=M["wood2"], bevel=.02) for x in (-w / 2, 0, w / 2)]
        m = max(2, int(w / 2.7)); [win(-w / 2 + w * (i + .5) / m, H1 + 1.55, on=r.random() < lit) for i in range(m)]; win(0, H1 + H2 + rise * .36, .8, .9, r.random() < lit)
        for i in range(m):
            x = -w / 2 + w * (i + .5) / m
            if i == seed % m and not sign: box((1.1, .1, 2.2), (x, -.03, 1.25), mat=S, bevel=.02)
            else: win(x, 1.75, 1.0, 1.15, r.random() < lit)
        if sign: quad(w * .56, w * .56 * .31, (0, -1.22, z + .50), (0, 0, 0), picture(sign, T10 + sign + ".png", .4, coat=.3, alpha=True))
        cx = w * .22 * (1 if seed % 2 else -1); zc = H1 + H2 + rise - abs(cx) * math.tan(a); box((.8, .8, 2.0), (cx, d * .62, zc + .75), mat=M["stone"], bevel=.03); box((1.0, 1.0, .34), (cx, d * .62, zc + 1.90), mat=M["snow"], bevel=.14, seg=4)
    TW._B[k] = b; return b


def church(seed=1):
    M = cmats(); W = surf("c_chw", "#fdf7ea", .85, dirt=.15, var=.05, bump="plaster_n", bstr=.3); gm = surf("c_green", "#2f8a78", .35, metal=.4, dirt=.25, var=.15); gold = surf("c_gold", "#ffc53a", .2, metal=1.0, dirt=0)
    with Bag("church", False) as b:
        box((5.2, 5.2, 17), (0, 0, 8.5), mat=W, bevel=.08); box((5.7, 5.7, .5), (0, 0, 13.0), mat=W, bevel=.08); box((5.9, 5.9, .55), (0, 0, 17.1), mat=W, bevel=.08); box((6.1, 6.1, .34), (0, 0, 17.5), mat=M["snow"], bevel=.15, seg=4)
        pr = curve_pts(np.array([(17.6, 2.5), (18.3, 2.9), (19.2, 3.1), (20.3, 2.7), (21.3, 1.7), (22.3, .9), (23.6, .50), (26.5, .10), (28.0, .03)]), 6); t = np.linspace(0, 2 * math.pi, 48, endpoint=False); R = np.array([np.stack([q * np.cos(t), q * np.sin(t), np.full(48, z)], 1) for z, q in pr]); grid("onion", R, [gm, M["snow"]], closed=True); R2 = np.array([np.stack([(q + .10) * np.cos(t), (q + .10) * np.sin(t), z + .12 + .10 * np.sin(5 * t) - .0 * t], 1) for z, q in pr[12:30]]); grid("onsnow", R2, M["snow"], closed=True); rod((0, 0, 27.5), (0, 0, 29.4), .06, gold); ball(.24, (0, 0, 28.2), gold, seg=18); box((.9, .10, .12), (0, 0, 29.0), mat=gold, bevel=.01)
        for a in (0, 90, -90):
            e = [cyl(1.65, .12, (0, -2.66, 15.0), (90, 0, 0), M["white"], n=48, bevel=.02), cyl(1.75, .08, (0, -2.63, 15.0), (90, 0, 0), gold, n=48, bevel=.02)] + [box((.12, .06, .34), (1.30 * math.sin(q), -2.75, 15.0 + 1.30 * math.cos(q)), (0, math.degrees(q), 0), M["iron"], .005) for q in np.arange(12) * math.pi / 6] + [box((.15, .06, .95), (-.24, -2.77, 15.34), (0, -35, 0), M["iron"], .01), box((.11, .06, 1.25), (.36, -2.79, 15.40), (0, 42, 0), M["iron"], .01)]
            if a: 
                for o in e: o.matrix_world = Matrix.Rotation(math.radians(a), 4, "Z") @ o.matrix_world if False else o.matrix_world
                [bpy.data.objects.remove(o) for o in e]
        box((1.5, .1, 2.6), (0, -2.62, 10.3), mat=M["iron"], bevel=.3, seg=5); box((1.5, .1, 2.6), (0, -2.62, 4.0), mat=M["pane"], bevel=.3, seg=5)
        box((8.5, 15, 7.0), (0, 9.5, 3.5), mat=W, bevel=.05)
        for s in (-1, 1): box((6.4, 16.2, .5), (s * 2.35, 9.6, 8.6), (0, s * 42, 0), M["snow"], .2, 5)
    return b


def lamp():
    M = cmats()
    with Bag("wlamp", False) as b:
        rod((0, 0, -1.5), (0, 0, 2.9), .055, M["iron"]); cyl(.11, .3, (0, 0, .1), mat=M["iron"], n=18); [rod((0, 0, 2.9), (s * .0, 0, 3.0), .05, M["iron"]) for s in (1,)]; box((.34, .34, .46), (0, 0, 3.22), mat=glow("c_lamp", "#ffcf80", 6.0), bevel=.03); [box((.03, .03, .50), (x * .17, y * .17, 3.22), mat=M["iron"], bevel=0) for x in (-1, 1) for y in (-1, 1)]; cyl(.30, .16, (0, 0, 3.53), mat=M["iron"], n=4, r2=.05); ball(.27, (0, 0, 3.66), M["snow"], seg=20, scale=(1, 1, .6))
    return b


# ------------------------------------------------------------------ clouds
def cloud_mat(name, c="#ffffff", glow_=.0, gc="#8fa6c8"):
    if name in K._mat and K._mat[name].name in bpy.data.materials: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(c); b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.0; b.inputs["Emission Color"].default_value = lin(gc); b.inputs["Emission Strength"].default_value = glow_; K._mat[name] = m; return m


def _ball():
    if "cl_ball" in bpy.data.meshes: return bpy.data.meshes["cl_ball"]
    o = ball(1.0, (0, 0, 0), None, seg=40); me = o.data; me.name = "cl_ball"; me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); bpy.data.objects.remove(o); return me


def puff(c, R, mat, seed=1, sq=.80, n1=70, n2=260, **k):
    """One heap of a cloud: a big ball covered with smaller and smaller ones."""
    g = np.random.default_rng(seed); c = np.asarray(c, float); d = lambda n: (lambda q: q / np.linalg.norm(q, axis=1, keepdims=True))(g.normal(size=(n, 3)))
    D1 = d(n1); r1 = g.uniform(.20, .46, n1) * R; P1 = D1 * R * g.uniform(.72, .94, (n1, 1)); q = g.integers(0, n1, n2); D2 = d(n2) * .8 + D1[q]; D2 /= np.linalg.norm(D2, axis=1, keepdims=True); r2 = r1[q] * g.uniform(.22, .50, n2); P2 = P1[q] + D2 * (r1[q] * .92)[:, None]
    P = np.vstack([[0, 0, 0], P1, P2]) * [1, 1, sq] + c; S = np.concatenate([[R * .92], r1, r2]); me = _ball(); k_ = "cl_" + mat.name
    if k_ not in bpy.data.meshes: m2 = me.copy(); m2.name = k_; m2.materials.clear(); m2.materials.append(mat)
    return FL.scatter("cloud", bpy.data.meshes[k_], P, S, g.uniform(0, 6.28, len(P)))


def cloud(c, W, H, mat, n=14, seed=1, D=None, seg=64, R=None):
    g = np.random.default_rng(seed); D = D or W * .6
    for i in range(n): x, y = g.uniform(-1, 1), g.uniform(-1, 1); e = max(.1, 1 - .6 * (x * x + y * y)); r = (R or H * .55) * (.55 + .6 * g.random()) * (.6 + .5 * e); puff((c[0] + x * W / 2, c[1] + y * D / 2, c[2] + g.uniform(-.2, .8) * H * .5 * e), r, mat, seed * 31 + i, seg=seg)
