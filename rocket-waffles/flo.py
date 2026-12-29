"""Florida: sky, sand, warm sea, palms, beach things, pastel houses."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/rkt", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import flora as FL
import town as TW
import set_valley as SV
from land import grid, fbm

T6 = "/home/claude/jet/rkt/tex/"
SUN_L = Vector((.44, .56, -.70)).normalized()                 # for looks at the land
SUN_S = Vector((-.50, -.46, -.73)).normalized()               # for looks out to sea


def sky(k=.95):
    SV.SUN = Vector((.44, .56, -.70)).normalized(); p = SV.sky(T6 + "sky_f.hdr", seed=58); return SV.world_tex(p, k)


def noise_bump(m, L):
    """Adds small bumps to a surface: (scale, strength, depth) ..."""
    N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; prev = None
    for sc, st, di in L:
        t = N.add("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = sc; t.inputs["Detail"].default_value = 4; N.link(co, t.inputs[0]); u = N.add("ShaderNodeBump"); u.inputs["Strength"].default_value = st; u.inputs["Distance"].default_value = di; N.link(t.outputs[0], u.inputs["Height"])
        if prev is not None: N.link(prev, u.inputs["Normal"])
        prev = u.outputs[0]
    N.link(prev, b.inputs["Normal"]); return m


def sand():
    if "f_sand" in K._mat: return K._mat["f_sand"]
    return noise_bump(surf("f_sand", "#ecd6a6", .92, dirt=.16, dirt_col="#b08a58", var=.10, scale=.20, color2="#f6e7c2", spec=.2), ((.9, .45, .10), (4.0, .4, .035), (17., .4, .008)))


def ribs(name, col, pitch=.30, axis=0, rough=.45, coat=.2, depth=.030, dirt=.12):
    """Painted sheet metal with ribs across an axis (0 = x, 1 = y, 2 = z, 3 = x + y)."""
    if name in K._mat: return K._mat[name]
    m = surf(name, col, rough, coat=coat, dirt=dirt, dirt_col="#7a6a58", var=.04, scale=.25); N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; sp = N.add("ShaderNodeSeparateXYZ"); N.link(co, sp.inputs[0]); s = N.math("ADD", sp.outputs[0], sp.outputs[1]) if axis == 3 else sp.outputs[axis]
    f = N.math("FRACT", N.math("DIVIDE", N.math("ADD", s, 60.0), pitch)); h = N.math("MINIMUM", N.math("MULTIPLY", N.math("MINIMUM", f, N.math("SUBTRACT", 1.0, f)), 5.0), 1.0); u = N.add("ShaderNodeBump"); u.inputs["Strength"].default_value = .9; u.inputs["Distance"].default_value = depth; N.link(h, u.inputs["Height"]); N.link(u.outputs[0], b.inputs["Normal"])
    old = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None; c0 = old if old is not None else tuple(b.inputs["Base Color"].default_value); cc = N.mixc(N.math("MULTIPLY", N.math("SUBTRACT", 1.0, h), .28), c0, lin("#3a3f46")); N.link(cc, b.inputs["Base Color"]); K._mat[name] = m; return m


def palm_mat():
    """Shiny leaves that let the light through."""
    if "f_palm" in K._mat: return K._mat["f_palm"]
    m = bpy.data.materials.new("f_palm"); m.use_nodes = True; N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; b.inputs["Roughness"].default_value = .42; n = N.add("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .9; N.link(N.add("ShaderNodeTexCoord").outputs["Object"], n.inputs[0]); c = N.mixc(N.ramp(n.outputs[0], .35, .65), lin("#5c9a36"), lin("#9cc64c")); N.link(c, b.inputs["Base Color"])
    t = N.add("ShaderNodeBsdfTranslucent"); N.link(N.mixc(.5, c, lin("#d8ec6a")), t.inputs[0]); mx = N.add("ShaderNodeMixShader"); mx.inputs[0].default_value = .45; N.link(b.outputs[0], mx.inputs[1]); N.link(t.outputs[0], mx.inputs[2]); N.link(mx.outputs[0], N.n["Material Output"].inputs[0]); K._mat["f_palm"] = m; return m


def palm(seed, h=8.0):
    """Coconut palm: one mesh, two materials."""
    key = ("palm", seed)
    if key in TW._B: return TW._B[key]
    r = random.Random(seed); g = palm_mat(); bk = surf("f_trunk", "#a58a68", .85, dirt=.35, var=.2, scale=.8, bump="wood", bstr=.3); lean = r.uniform(.10, .24); ph = r.uniform(0, 6.28); V, F, MI = [], [], []; n = 26; k = 12; top = None
    for i in range(n):
        u = i / (n - 1); c = np.array([lean * h * u ** 1.7 * math.cos(ph), lean * h * u ** 1.7 * math.sin(ph), h * u]); rr = (.24 - .12 * u + .10 * math.exp(-u * 14)) * (1 + (.07 if i % 2 else 0)); top = c
        for j in range(k): a = 2 * math.pi * j / k; V.append(tuple(c + [rr * math.cos(a), rr * math.sin(a), 0]))
    for i in range(n - 1):
        for j in range(k): F.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)); MI.append(1)
    nf = 19
    for q in range(nf):
        az = 2 * math.pi * q * .382 + r.uniform(-.15, .15); el = math.radians(r.choice((62, 40, 22, 6, -14))) + r.uniform(-.1, .1); L = r.uniform(2.7, 3.4) * h / 8; d = np.array([math.cos(az), math.sin(az), 0]); sd = np.array([-math.sin(az), math.cos(az), 0]); P = []; p = top.copy(); e = el; m_ = 24
        for i in range(m_ + 1): P.append(p.copy()); p = p + (d * math.cos(e) + np.array([0, 0, 1]) * math.sin(e)) * L / m_; e -= (.055 + .045 * i / m_)
        for i in range(1, m_ + 1):
            u = i / m_; w = .78 * math.sin(math.pi * min(1, .10 + .88 * u)) ** .6 * (1 - .25 * u) * h / 8; t = P[i] - P[i - 1]; t = t / np.linalg.norm(t)
            for s in (-1, 1):
                tip = P[i] + sd * s * w * .86 + t * w * .52 + np.array([0, 0, -.20 * w - .10 * w * r.random()]); b = len(V); V += [tuple(P[i - 1]), tuple(P[i]), tuple((P[i] + tip) / 2 + t * .05 + np.array([0, 0, .05])), tuple(tip)]; F.append((b, b + 1, b + 2) if s > 0 else (b + 2, b + 1, b)); MI.append(0); F.append((b, b + 2, b + 3) if s > 0 else (b + 3, b + 2, b)); MI.append(0)
    co = [(top + np.array([.20 * math.cos(a), .20 * math.sin(a), -.20])) for a in (0, 1.9, 3.8)]
    for c in co:
        b = len(V); V += [tuple(c + .15 * np.array(v)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.1), (0, 0, -1.1))]; F += [(b, b + 2, b + 4), (b + 2, b + 1, b + 4), (b + 1, b + 3, b + 4), (b + 3, b, b + 4), (b + 2, b, b + 5), (b + 1, b + 2, b + 5), (b + 3, b + 1, b + 5), (b, b + 3, b + 5)]; MI += [1] * 8
    me = bpy.data.meshes.new("palm%d" % seed); me.from_pydata(V, [], F); me.materials.append(g); me.materials.append(bk); me.polygons.foreach_set("material_index", MI); 
    uv = me.uv_layers.new(name="UVMap"); at = me.attributes
    me.update(); TW._B[key] = me; return me


def put_palm(seed, loc, s=1.0, rot=0): return TW.leafy(palm(seed), loc, s, rot)


def sea(M=None, y1=-9.0, z=-1.3, near=9.0, xr=70, name="f_sea"):
    """Water from the beach line y1 toward -y; turquoise near the sand."""
    xs = np.concatenate([np.linspace(-6000, -xr - 6, 40), np.linspace(-xr, xr, 130), np.linspace(xr + 6, 6000, 40)]); ys = np.concatenate([np.linspace(-9000, -190, 50), np.linspace(-180, y1, 120)]); X, Y = np.meshgrid(xs, ys); nr = np.exp(-np.maximum(0, y1 - Y) / (near * 2.6)); return grid(name, np.stack([X, Y, np.full_like(X, z)], -1), TW.sea_mat("fsea", "#0b5c86", "#1793ad", "#5fd6cc"), attrs=dict(near=nr))


UM = ("#e2483a", "#ffc93a", "#2f9ec0", "#ff8a5a")


def umbrella(c="#e2483a", h=2.5, r=1.35):
    key = ("umb", c)
    if key in TW._B: return TW._B[key]
    M = TW.mats()
    with Bag("umb" + c, False) as b:
        n = 48; a = surf("um" + c, c, .7, dirt=.05, var=.03); R = [[(rr * math.cos(t) * (1 - .05 * abs(math.sin(4 * t)) * (rr / r)), rr * math.sin(t) * (1 - .05 * abs(math.sin(4 * t)) * (rr / r)), z - .05 * abs(math.sin(4 * t)) * rr / r) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for rr, z in ((.02, h + .10), (r * .4, h - .02), (r * .8, h - .26), (r, h - .45), (r * 1.0, h - .56))]; o = rows_mesh(R, "umb", [a, M["cream"]], lambda i, j: (j // 6) % 2, smooth=50, flip=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .012; rod((0, 0, 0), (0, 0, h + .22), .026, M["white"]); ball(.05, (0, 0, h + .20), a, seg=16)
    TW._B[key] = b; return b


def lounger(c="#2f9ec0"):
    key = ("lou", c)
    if key in TW._B: return TW._B[key]
    M = TW.mats()
    with Bag("lou" + c, False) as b:
        f = surf("lo" + c, c, .8, dirt=.05); w = M["white"]
        for s in (-1, 1): rod((s * .30, -.8, .30), (s * .30, .45, .30), .025, w); rod((s * .30, .45, .30), (s * .30, 1.05, .85), .025, w); [rod((s * .30, y, .30), (s * .30, y + .06, 0), .022, w) for y in (-.7, .35)]
        mesh("clo", [(-.29, -.8, .31), (.29, -.8, .31), (.29, .45, .29), (-.29, .45, .29), (.29, 1.05, .85), (-.29, 1.05, .85)], [(0, 1, 2, 3), (3, 2, 4, 5)], f)
    TW._B[key] = b; return b


PAS = ("#f7b7a3", "#9adbc8", "#ffe08a", "#a8d4ee", "#f4a6bd", "#fbf3e2", "#ffbf7a")


def deco(k, w=10.0, d=8.0, fl=3):
    """Pastel seaside house: round corners, bands, wide windows.  Front looks to -y, foot at 0."""
    key = ("deco", k)
    if key in TW._B: return TW._B[key]
    M = TW.mats(); c = PAS[k % len(PAS)]; t = PAS[(k + 3) % len(PAS)]; H = 3.1 * fl + .5
    with Bag("deco%d" % k, False) as b:
        wa = surf("dc%d" % (k % 7), c, .75, dirt=.10, dirt_col="#9a8a70", var=.05, scale=.3); tr = surf("dt%d" % ((k + 3) % 7), t, .6, dirt=.08); wh = M["white"]; box((w, d, H), (0, d / 2, H / 2), mat=wa, bevel=.55, seg=6); box((w * .30, .6, H + 1.4), (0, .1, (H + 1.4) / 2), mat=wh, bevel=.12, seg=4); [box((.18, .7, H + 1.0 - .3 * abs(q)), (q * .55, -.05, (H + 1.0 - .3 * abs(q)) / 2 + .5), mat=tr, bevel=.05) for q in (-1, 0, 1)]
        for f in range(fl):
            z = 3.1 * f + 1.75
            for s in (-1, 1):
                x = s * w * .33; quad(w * .27, 1.35, (x, -.02, z), (0, 0, 0), M["pane"]); box((w * .30, .5, .14), (x, -.12, z + .85), mat=wh, bevel=.05); box((w * .30, .22, .10), (x, -.06, z - .74), mat=wh, bevel=.03); [box((.07, .08, 1.35), (x + q * w * .09, -.03, z), mat=wh, bevel=0) for q in (-1.5, -.5, .5, 1.5)]
            box((w + .08, d + .08, .12), (0, d / 2, 3.1 * f + 3.02), mat=tr, bevel=.05)
        box((w + .2, d + .2, .30), (0, d / 2, H), mat=wh, bevel=.10, seg=4); box((1.5, .2, 2.3), (0, -.28, 1.15), mat=M["pane"], bevel=.02)
    TW._B[key] = b; return b


def tower(M=None):
    """Launch tower beside the pad (foot at 0), arm toward -x."""
    key = ("ltower",)
    if key in TW._B: return TW._B[key]
    s = surf("ltw", "#c8402c", .5, coat=.2, dirt=.2); w = surf("ltg", "#dfe4e8", .5, dirt=.2); H = 25.0
    with Bag("ltower", False) as b:
        for x in (-1.3, 1.3):
            for y in (-1.3, 1.3): beam((x, y, 0), (x, y, H), .26, .26, s, .02)
        for k in range(10):
            z = 2.5 * k
            for i, (a, c) in enumerate((((-1.3, -1.3), (1.3, -1.3)), ((1.3, -1.3), (1.3, 1.3)), ((1.3, 1.3), (-1.3, 1.3)), ((-1.3, 1.3), (-1.3, -1.3)))): beam((*a, z + 2.5), (*c, z + 2.5), .14, .14, s, .01); beam((*a, z), (*c, z + 2.5), .09, .09, s, .008); beam((*c, z), (*a, z + 2.5), .09, .09, s, .008)
            box((2.4, 2.4, .08), (0, 0, z + 2.5), mat=w, bevel=.01)
        for z in (11.0, 17.5): box((3.4, .9, .9), (-3.0, 0, z), mat=w, bevel=.05); box((.5, 1.4, 1.2), (-4.7, 0, z), mat=s, bevel=.06)
        rod((0, 0, H), (0, 0, H + 6.5), .10, w); ball(.22, (0, 0, H + 6.5), glow("ltr", "#ff4a3a", 3.0), seg=16)
    TW._B[key] = b; return b
