"""The tallest sailing ship in the world.  ship(broken): bow = +y, z = 0 water line; every part hangs on one empty.  broken: the top of the front mast has folded back at the height of the boss's road."""
import math, random, sys
sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/car", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
from dims import *
from tdim import *
T8 = "/home/claude/jet/bridge/tex/"


def mats():
    return dict(navy=surf("t_navy", "#123064", .30, coat=.6, dirt=.10, var=.06, drips=.12, dirt_col="#3a3a3a"), white=surf("t_white", "#f8f5ea", .35, coat=.45, dirt=.10, var=.04, drips=.10), gold=surf("t_gold", "#e8b23a", .25, metal=.9, dirt=.08), red=surf("t_red", "#9c2a1c", .6, dirt=.35, var=.14, drips=.2), deck=surf("t_deck", "#c49a62", .6, dirt=.2, var=.15, bump="wood", bstr=.1), wood=surf("t_wood", "#8a5326", .42, coat=.35, dirt=.15, var=.12, bump="wood", bstr=.1), sail=sail(), rope=surf("t_rope", "#3a2c20", .9, dirt=0, var=0), glass=surf("t_glass", "#2a4a66", .08, coat=1, dirt=0, var=0), lamp=glow("t_lamp", "#ffd98a", 2.0))


def sail():
    """Cloth that lets the sun through, with its seams."""
    import kit3d as K
    if "t_sail" in K._mat: return K._mat["t_sail"]
    m = bpy.data.materials.new("t_sail"); m.use_nodes = True; N = Nodes(m.node_tree); N.n.clear(); u = N.add("ShaderNodeTexCoord").outputs["UV"]; s = N.add("ShaderNodeSeparateXYZ"); N.link(u, s.inputs[0]); w = N.math("FRACT", N.math("MULTIPLY", s.outputs[0], 11.0)); sm = N.math("LESS_THAN", w, .07); w2 = N.math("FRACT", N.math("MULTIPLY", s.outputs[1], 3.0)); s2 = N.math("LESS_THAN", w2, .035); c = N.mixc(N.math("MULTIPLY", N.math("MAXIMUM", sm, s2), .30), lin("#fffaf0"), lin("#b9a98a")); d = N.add("ShaderNodeBsdfDiffuse"); t = N.add("ShaderNodeBsdfTranslucent"); N.link(c, d.inputs[0]); N.link(c, t.inputs[0]); x = N.add("ShaderNodeMixShader"); x.inputs[0].default_value = .42; N.link(d.outputs[0], x.inputs[1]); N.link(t.outputs[0], x.inputs[2]); o = N.add("ShaderNodeOutputMaterial"); N.link(x.outputs[0], o.inputs[0]); K._mat["t_sail"] = m; return m


def hull(M):
    zs = np.array([-5.0, -4.7, -4.0, -3.0, -1.8, -.6, -.15, .35, 1.2, 2.0, 2.9]); n = 110; a = 1 - (1 - np.linspace(0, 1, n)) ** 1.3; R = []
    for z in zs: R.append((-AFT + a * (float(stem(z)) + AFT), np.full(n, z)))
    for j in range(1, 9):
        y = -AFT + a * (float(stem(4.0)) + AFT)
        for _ in range(6): z = 2.9 + (sheer(y) - 2.9) * j / 8; y = -AFT + a * (stem(z) + AFT)
        R.append((y, z))
    V, F, mi = [], [], []; m = len(R)
    for s in (1, -1):
        b = len(V)
        for y, z in R: x = np.maximum(half(y, z), .03) * s; x[-1] = 0; V += list(zip(x, y, z))
        for j in range(m - 1):
            for i in range(n - 1): q = b + j * n + i; f = (q, q + 1, q + n + 1, q + n); F.append(f if s > 0 else f[::-1]); mi.append(0 if zs[min(j, 10)] < -.2 else 1 if j < 8 else 2 if j < 9 else 3 if j in (10, 11, 12, 13) else 1)
    for j in range(m - 1): F.append((j * n, (j + 1) * n, m * n + (j + 1) * n, m * n + j * n)); mi.append(0 if j < 5 else 1)
    o = mesh("thull", V, F, smooth=50, mats=[M["red"], M["navy"], M["gold"], M["white"]], mi=mi); o.data.validate()
    for s in (1, -1): y, z = R[-1]; x = half(y, z) * s; x[-1] = 0; tube([(x[i], y[i], z[i]) for i in range(0, n, 2)] + [(0, y[-1], z[-1])], .13, M["gold"], res=3, u=2)
    for s in (1, -1):                                                # square windows in the white band
        for y in np.linspace(-26, 24, 17): z = float(sheer(y)) * .62 + 1.1; x = float(half(y, z)); box((.10, .9, .62), (s * (x + .01), y, z), (0, 0, -s * math.degrees(math.atan(float(half(y + .5, z) - half(y - .5, z))))), mat=M["glass"], bevel=.02); box((.06, 1.1, .82), (s * (x - .01), y, z), (0, 0, -s * math.degrees(math.atan(float(half(y + .5, z) - half(y - .5, z))))), mat=M["gold"], bevel=.02)
    ys = np.linspace(-AFT + .1, 32.5, 60); x = np.maximum(half(ys, sheer(ys) - .9) - .08, .02); zz = sheer(ys) - .95; mesh("tdeck", [(-a, b, c) for a, b, c in zip(x, ys, zz)] + [(a, b, c) for a, b, c in zip(x, ys, zz)], [(i, i + 1, 60 + i + 1, 60 + i)[::-1] for i in range(59)], M["deck"])
    # stern: gold frame, windows, lanterns
    for i in range(5): x = -2.6 + 1.3 * i; box((.95, .10, 1.2), (x, -AFT - .05, 3.1), mat=M["gold"], bevel=.03); box((.75, .14, 1.0), (x, -AFT - .06, 3.1), mat=M["glass"], bevel=.02)
    for z in (2.2, 4.1): box((7.2, .24, .20), (0, -AFT - .05, z), mat=M["gold"], bevel=.04)
    [(rod((s * 2.6, -AFT - .1, 5.6), (s * 2.6, -AFT - .3, 6.8), .05, M["gold"]), cyl(.26, .6, (s * 2.6, -AFT - .3, 7.1), mat=M["lamp"], n=8, r2=.34), cyl(.36, .25, (s * 2.6, -AFT - .3, 7.5), mat=M["gold"], n=8, r2=.05)) for s in (-1, 1)]
    # deck houses, boats, wheel
    for y, l, w in ((12, 5.0, 3.4), (-4, 4.4, 3.4), (-18, 5.5, 4.2)): z = float(sheer(y)) - .95; box((w, l, 2.1), (0, y, z + 1.05), mat=M["white"], bevel=.08); box((w + .4, l + .4, .18), (0, y, z + 2.15), mat=M["wood"], bevel=.05); [quad(.7, .7, (s * (w / 2 + .02), y + q, z + 1.3), (0, 0, 90 * s), M["glass"]) for s in (-1, 1) for q in (-1.3, 0, 1.3)]
    cyl(.9, .12, (0, -24.5, float(sheer(-24.5)) + .5), (90, 0, 0), M["wood"], n=24)
    # nose: bowsprit and a golden lady
    z0 = float(sheer(33)) - .3; beam((0, 30, z0 - .4), (0, BSP, z0 + 5.2), .42, .42, M["wood"], .12); ball(.55, (0, 34.6, z0 - .9), M["gold"], seg=20, scale=(.8, 1, 1.4)); ball(.36, (0, 35.1, z0 + .15), M["gold"], seg=16)
    return z0


def square(M, w0, w1, z0, z1, y, bil):
    """One square sail between two yards, blown forward."""
    U, V_ = np.linspace(-1, 1, 15), np.linspace(0, 1, 9); R, UV = [], []
    for v in V_: w = w0 + (w1 - w0) * v; R.append([(u * w * (1 - .05 * math.sin(math.pi * v)), y + bil * (1 - u * u) ** .7 * math.sin(math.pi * min(1, .12 + .88 * (1 - v * .93))) ** .8, z0 + (z1 - z0) * v + .5 * (1 - u * u) * (1 - v) * .6) for u in U])
    rows_mesh(R, "sq", [M["sail"]], closed=False, smooth=80, uv=True)


def ship(broken=False, state="full"):
    M = mats(); before = set(bpy.data.objects); z0 = hull(M); tips = []
    for k, (y, h) in enumerate(MASTS):
        zb = float(sheer(y)) - 1.0; b4 = set(bpy.data.objects); nY = 6; zs = np.array([zb + (h - zb) * q for q in (.20, .37, .53, .68, .81, .92)]); ws = np.array([11.2, 10.4, 9.0, 7.4, 5.8, 4.2]) * (h / 74) ** .6; rod((0, y, zb), (0, y, h * .62), .42, M["wood"], n=16); rod((0, y, h * .60), (0, y, h * .86), .28, M["wood"], n=14); rod((0, y, h * .84), (0, y, h), .16, M["wood"], n=12); ball(.30, (0, y, h), M["gold"], seg=14)
        for q in (.36, .62): box((2.6, 2.0, .16), (0, y, h * q), mat=M["wood"], bevel=.04)
        for i, (z, w) in enumerate(zip(zs, ws)): yy = y + .55; rod((-w, yy, z), (w, yy, z), .17 - .015 * i, M["wood"], n=10)
        for i in range(nY - 1): square(M, ws[i] * .95, ws[i + 1] * .95, zs[i] + .15, zs[i + 1] - .1, y + .62, 2.3 - .22 * i)
        if k == 0: square(M, ws[0] * .9, ws[0] * .95, zb + 2.6, zs[0] - .1, y + .62, 1.2)
        P = [(0, y - 2.6 * u, h + .2 - .35 * math.sin(5 * u) * u) for u in np.linspace(0, 1, 9)]; rows_mesh([[(a, b_ - 0, c + d * (1 - i / 8)) for i, (a, b_, c) in enumerate(P)] for d in (-.45, .45)], "pen", [surf("t_pen", ("#e8402c", "#2468c0", "#ffc21c", "#e8402c")[k], .8, dirt=0, var=0)], closed=False, smooth=70)
        for s in (-1, 1):
            for j in range(5): yb = y - 1.2 - 1.1 * j; x = float(half(yb, 4.0)) + .05; rod((s * x, yb, float(sheer(yb))), (s * .9, y - .5, h * .36), .050, M["rope"], n=5)
            for j in range(3): rod((s * 1.25, y - .9 + .5 * j, h * .36), (s * .7, y - .2, h * .62), .042, M["rope"], n=5); rod((s * .5, y, h * .62), (0, y, h * .9), .036, M["rope"], n=5) if j == 0 else None
        if broken and k == 0:                                         # everything above the bend leans back
            e = bpy.data.objects.new("fold", None); bpy.context.scene.collection.objects.link(e); zc = BREAK; e.location = (0, y, zc)
            for o in [o for o in bpy.data.objects if o not in b4 and o is not e]:
                bb = [o.matrix_basis @ Vector(c) for c in o.bound_box]; lo, hi = min(v.z for v in bb), max(v.z for v in bb)
                if lo > zc - .5: o.parent = e; o.location = o.location - Vector(e.location)
                elif hi > zc + 5: bpy.data.objects.remove(o)
            rod((0, y, zb), (0, y, zc), .42, M["wood"], n=16); q = rod((0, 0, 0), (0, 0, h * .86 - zc), .30, M["wood"], n=14); q.parent = e
            rr = random.Random(3)
            for i in range(9): t = 6.28 * i / 9; rod((.2 * math.cos(t), y + .2 * math.sin(t), zc - .5), (.4 * math.cos(t), y + .4 * math.sin(t), zc + rr.uniform(.4, 1.5)), .07, surf("t_spl", "#e8c48a", .8, dirt=0), n=5)
            e.rotation_euler = (math.radians(38), 0, math.radians(8))
    (y0, h0) = MASTS[0]
    if not broken:
        for i, (q, r_) in enumerate(((.92, .98), (.70, .74), (.50, .48))): a, b_, c = Vector((0, y0 + 1, h0 * q)), Vector((0, 33 + (BSP - 33) * r_, z0 + 5.2 * r_)), Vector((0, y0 + 4.6 + 1.5 * (2 - i) * .6, z0 + 3.0 + 2 * (2 - i))); mesh("jib", [tuple(a), tuple(b_), tuple(c), tuple((a + b_ + c) / 3 + Vector((.9, 0, 0)))], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], M["sail"], uv=[(0, 0), (1, 0), (.5, .5)] * 3, smooth=80); rod(a, b_, .05, M["rope"], n=5)
    for (ya, ha), (yb, hb) in zip(MASTS, MASTS[1:]): rod((0, ya, ha * .36), (0, yb, hb * .62), .045, M["rope"], n=5); rod((0, ya, ha * .62), (0, yb, hb * .9), .04, M["rope"], n=5) if not broken else None
    for s in (-1, 1):
        y = 27.0; x = float(half(y, 3.6)); d = math.degrees(math.atan(float(half(y + 1.5, 3.6) - half(y - 1.5, 3.6)) / 3)); quad(3.4, .95, (s * (x + .10), y, 2.2), (0, 0, 90 * s - s * 0 + (-d if s > 0 else d) * 1.0), picture("g_name", T8 + "g_name.png", .35, coat=.4, alpha=True))
    e = bpy.data.objects.new("tship", None); bpy.context.scene.collection.objects.link(e)
    for o in bpy.data.objects:
        if o not in before and o is not e and o.parent is None: o.parent = e
    return e
