"""The little Italian town by the sea: house builder, street furniture, sea, far coast.   build(...) = the street with the cafe.
The street runs along y (x -2.8 .. 3.4), cafe and house fronts on the left at x = -8, sea wall and harbour on the right."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world"]
import bpy, cv2
import numpy as np
from kit3d import *
import kit3d as K
import flora as FL, land
from land import grid, fbm, ss
import set_valley as SV

T4 = "/home/claude/jet/car/tex/"
SUN = Vector((-0.56, 0.40, -0.72)).normalized()
_B = {}


def sky(k=1.0):
    SV.SUN = SUN; p = SV.sky(T4 + "sky.hdr", seed=31); return SV.world_tex(p, k)


def plaster(col): return surf("pl" + col, col, .88, dirt=.20, dirt_col="#8a6a48", var=.07, scale=.35, bump="plaster_n", bstr=.30, bscale=.8, drips=.12)


def mats():
    if "M" in _B and _B["M"]["stone"].name in bpy.data.materials: return _B["M"]
    M = dict(stone=surf("tstone", "#d8ccb4", .8, dirt=.35, dirt_col="#5a5040", var=.12, scale=.5, bump="plaster_n", bstr=.5, bscale=1.2), wall=surf("twall", "#c9b894", .85, dirt=.45, dirt_col="#5a5040", var=.18, scale=.5, bump="plaster_n", bstr=.9, bscale=1.3), white=surf("twhite", "#f6efe0", .7, dirt=.15, var=.05, scale=.4),
             tile=surf("ttile", "#c9643a", .75, dirt=.35, dirt_col="#5a3020", var=.20, scale=.9, color2="#e08a55"), pane=surf("tpane", "#24323c", .07, coat=1.0, dirt=.05, var=.1), iron=surf("tiron", "#1f2329", .45, metal=.6, dirt=.1), wood=surf("twoodd", "#6a4226", .5, coat=.2, dirt=.2, var=.15, bump="wood", bstr=.12),
             cloth=surf("tcloth", "#fbf8f0", .9, dirt=.04, var=.03), red=surf("tred", "#d2281c", .8, dirt=.08, var=.05), cream=surf("tcream", "#fdf3dc", .8, dirt=.08, var=.04), green=surf("tgreen", "#1f6b4a", .55, dirt=.12, var=.05, coat=.15), pot=surf("tpot", "#c4663a", .7, dirt=.25, var=.12), brass=surf("tbrass", "#e0b04c", .22, metal=1.0, dirt=.05), lamp=glow("tlamp", "#ffe6b0", 1.6))
    _B["M"] = M; return M


# ------------------------------------------------------------------ textures
def cobble():
    p = T4 + "cobble.png"
    if os.path.exists(p): return p
    N, n = 1024, 9; r = np.random.default_rng(4); H = np.zeros((N, N), np.float32); C = np.zeros((N, N), np.float32); s = N / n; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for j in range(-1, n + 1):
        for i in range(-1, n + 1):
            q = np.random.default_rng((j % n) * 31 + (i % n) * 7 + 5).random(6); cx, cy = (i + .5 + .5 * ((j % n) % 2) + .10 * (q[0] - .5)) * s, (j + .5 + .10 * (q[1] - .5)) * s; hw, hh = s * (.44 + .03 * q[2]), s * (.43 + .04 * q[3])
            x0, x1, y0, y1 = int(max(0, cx - s)), int(min(N, cx + s)), int(max(0, cy - s)), int(min(N, cy + s))
            if x1 <= x0 or y1 <= y0: continue
            u, v = np.abs(xx[y0:y1, x0:x1] - cx) / hw, np.abs(yy[y0:y1, x0:x1] - cy) / hh; d = (u ** 4 + v ** 4) ** .25; h = np.clip((1.0 - d) / .28, 0, 1); h = h * h * (3 - 2 * h) * (.86 + .14 * q[4]); w = h > H[y0:y1, x0:x1]; H[y0:y1, x0:x1][w] = h[w]; C[y0:y1, x0:x1][w] = q[5]
    G = cv2.resize(r.random((128, 128)).astype(np.float32), (N, N), interpolation=cv2.INTER_CUBIC); cv2.imwrite(p, np.stack([C * 255, G * 255, np.clip(H * .94 + .06 * G * (H > .2), 0, 1) * 255], -1).astype(np.uint8)); return p                 # r = height, g = grain, b = stone


def stones(name="cobbles", a="#8d8679", b="#c2b8a4", joint="#5c5344", size=1.35, rough=.55, wet=0.0, strength=.9):
    if name in K._mat: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); bs = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; t = N.add("ShaderNodeTexImage", image=image(cobble(), True)); mp = N.add("ShaderNodeMapping"); mp.inputs[3].default_value = (1 / size,) * 3; N.link(co, mp.inputs[0]); N.link(mp.outputs[0], t.inputs[0]); s = N.add("ShaderNodeSeparateColor"); N.link(t.outputs[0], s.inputs[0]); h, g, st = s.outputs
    c = N.mixc(st, lin(a), lin(b)); c = N.mixc(N.math("MULTIPLY", N.tex("grunge", co, .22), .35), c, lin("#4a4236")); c = N.mixc(N.ramp(h, .02, .30), lin(joint), c); N.link(c, bs.inputs["Base Color"]); N.link(N.math("SUBTRACT", rough + .1, N.math("MULTIPLY", h, .16)), bs.inputs["Roughness"])
    bu = N.add("ShaderNodeBump"); bu.inputs["Strength"].default_value = strength; bu.inputs["Distance"].default_value = .02; N.link(h, bu.inputs["Height"]); N.link(bu.outputs[0], bs.inputs["Normal"]); K._mat[name] = m; return m


def sea_mat(name="sea", deep="#0a5470", mid="#127f97", shore="#3fc0bf", foam=False):
    """Water: colour from the point value 'near' (1 at the shore), small waves as bump."""
    if name in K._mat: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; a = N.add("ShaderNodeAttribute"); a.attribute_name = "near"
    c = N.mixc(N.ramp(a.outputs["Fac"], 0, .5), lin(deep), lin(mid)); c = N.mixc(N.ramp(a.outputs["Fac"], .45, 1.0), c, lin(shore)); n0 = N.add("ShaderNodeTexNoise"); n0.inputs["Scale"].default_value = .03; n0.inputs["Detail"].default_value = 4; N.link(co, n0.inputs[0]); c = N.mixc(N.math("MULTIPLY", N.ramp(n0.outputs[0], .42, .66), .35), c, lin(mid)); N.link(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .09; b.inputs["Specular IOR Level"].default_value = .55; prev = None
    for sc, st, di in ((.35, .25, .5), (1.6, .30, .12), (6.0, .25, .03)):
        n = N.add("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = 3; N.link(co, n.inputs[0]); u = N.add("ShaderNodeBump"); u.inputs["Strength"].default_value = st; u.inputs["Distance"].default_value = di; N.link(n.outputs[0], u.inputs["Height"])
        if prev is not None: N.link(prev, u.inputs["Normal"])
        prev = u.outputs[0]
    N.link(prev, b.inputs["Normal"]); K._mat[name] = m; return m


# ------------------------------------------------------------------ parts of a house
def bag(name):
    """Remembered instance: @bag-like helper."""
    def deco(fn):
        def get(*a):
            k = (name, *a)
            if k not in _B:
                with Bag(name + "_".join(str(q) for q in a), False) as b: fn(mats(), *a)
                _B[k] = freeze_bag(b)
            return _B[k]
        return get
    return deco


@bag("shutter")
def shutter(M, col):
    m = surf("sh" + col, col, .55, dirt=.18, var=.08, coat=.1); w, h = .46, 1.50
    for x in (-1, 1): box((.05, .035, h), (x * (w / 2 - .025), 0, 0), mat=m, bevel=.004)
    for z in (-h / 2 + .03, 0, h / 2 - .03): box((w - .1, .035, .06), (0, 0, z), mat=m, bevel=.004)
    for k in range(20):
        z = -h / 2 + .10 + (h - .2) * k / 19
        if abs(z) > .04: box((w - .1, .010, .058), (0, 0, z), (38, 0, 0), m, bevel=0)


@bag("geran")
def geranium(M, col):
    box((1.0, .20, .16), (0, 0, .08), mat=M["pot"], bevel=.012); r = random.Random(3); g = FL.leaf_mat("gerL", "#1f4a1c", "#4c8a2c", "#a9d050"); f = FL.leaf_mat("gerF" + col, col, col, "#ff9a8a", trans=.3); rng = np.random.default_rng(5); parts = []; n = 260
    P = np.stack([rng.uniform(-.48, .48, n), rng.normal(-.03, .08, n), .16 + .22 * rng.random(n) ** .7], 1); P[:, 2] -= .25 * (P[:, 1] < -.10); D = FL.sphere_dirs(n, rng); parts.append((*FL.cards(P, D, rng.uniform(.03, .05, n), D * .5 + [0, -.3, .8], np.stack([rng.random(n), rng.random(n)], 1), rng=rng), 0)); n = 170
    P = np.stack([rng.uniform(-.48, .48, n), rng.normal(-.06, .10, n), .27 + .16 * rng.random(n)], 1); D = FL.sphere_dirs(n, rng); parts.append((*FL.cards(P, D, rng.uniform(.024, .042, n), D * .5 + [0, -.5, .7], np.stack([rng.random(n), rng.random(n)], 1), rng=rng), 1)); o = bpy.data.objects.new("ger", FL.build_cards("ger", parts, [g, f])); link(o)


def tiles(w, d, rise, mat, y0=0.0, z0=0.0, pitch=.24, over=.35, name="tiles"):
    """Gable roof of round clay tiles, ridge along x."""
    for s in (1, -1):
        L = d / 2 + over; ny = int(L / .10); nx = int((w + .5) / pitch) * 8; x = np.linspace(-w / 2 - .25, w / 2 + .25, nx); t = np.linspace(0, 1, ny); X, Tt = np.meshgrid(x, t); q = Tt * L / .36; st = q - np.floor(q); jit = .012 * np.sin(np.floor(X / pitch) * 12.9 + np.floor(q) * 78.2)
        Z = z0 - rise * over / (d / 2) + rise * (1 + over / (d / 2)) * Tt + .070 * np.abs(np.sin(math.pi * X / pitch)) + .035 * (1 - st) + jit; Y = y0 + s * (-d / 2 - over + L * Tt) if s == 1 else y0 + d / 2 + over - L * Tt; grid(name, np.stack([X, Y if s == 1 else Y, Z], -1), mat, flip=(s == -1), smooth=True)
    tube([(-w / 2 - .25, y0, z0 + rise + .03), (w / 2 + .25, y0, z0 + rise + .03)], .11, mat, res=4, u=2, smooth=False)


def window(M, x, z, w, h, sh, flower=None, white=True):
    quad(w, h, (x, -.012, z + h / 2), (0, 0, 0), M["pane"])
    for a, b, c, d in ((w + .20, .10, 0, h + .05), (w + .30, .09, 0, -.045)): box((a, .10 if d > 0 else .17, b), (x, -.04 if d > 0 else -.07, z + d), mat=M["white"], bevel=.008)
    for s in (-1, 1): box((.10, .08, h), (x + s * (w / 2 + .05), -.03, z + h / 2), mat=M["white"], bevel=.006); box((.045, .05, h), (x + s * (w / 2 - .02), -.03, z + h / 2), mat=M["white"], bevel=0)
    box((.05, .05, h), (x, -.03, z + h / 2), mat=M["white"], bevel=0)
    for q in (.33, .66): box((w, .04, .035), (x, -.028, z + h * q), mat=M["white"], bevel=0)
    if sh:
        for s in (-1, 1): shutter(sh).put((x + s * (w / 2 + .33), -.075, z + h / 2), (0, 0, s * 4), (1.0, 1.0, h / 1.50))
    if flower: geranium(flower).put((x, -.20, z - .03), (0, 0, 0), (w / 1.0, 1, 1))


def balcony(M, x, z, w=2.2, d=.85, flower=None):
    box((w, d, .12), (x, -d / 2, z - .06), mat=M["stone"], bevel=.02)
    for s in (-1, 1): box((.14, d * .7, .22), (x + s * w * .36, -d * .35, z - .22), mat=M["stone"], bevel=.03)
    for a, b in (((x - w / 2 + .04, -d + .04), (x + w / 2 - .04, -d + .04)), ((x - w / 2 + .04, -d + .04), (x - w / 2 + .04, 0)), ((x + w / 2 - .04, -d + .04), (x + w / 2 - .04, 0))):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = int(L / .13)
        for zz in (.08, .92): rod((*a, z + zz), (*b, z + zz), .016 if zz < .5 else .024, M["iron"])
        for i in range(n + 1): u = i / n; p = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); rod((*p, z + .08), (*p, z + .92), .008, M["iron"], n=6)
    if flower:
        for q in np.linspace(-w / 2 + .55, w / 2 - .55, max(1, int(w / 1.05))): geranium(flower).put((x + q, -d - .06, z + .55))


@bag("house")
def house(M, seed, w, d, floors, col, sh, ground):
    """Front looks toward -y, its foot is y = 0, z = 0.   ground: 'door' | 'shop' | 'none'"""
    r = random.Random(seed); pl = plaster(col); G0, FH = 3.5, 3.05; H = G0 + FH * (floors - 1) + .35; box((w, d, H), (0, d / 2, H / 2), mat=pl, bevel=.03); box((w + .06, d + .06, .70), (0, d / 2, .35), mat=M["stone"], bevel=.02); box((w + .30, d + .3, .16), (0, d / 2, H - .06), mat=M["white"], bevel=.04); box((w + .12, d + .12, .12), (0, d / 2, G0 - .02), mat=M["white"], bevel=.03)
    n = max(2, int(w / 2.35)); fl = ("#d8201a", "#e84a7a", "#f08a1c")[seed % 3]; bal = r.randrange(n)
    for f in range(1, floors):
        z = G0 + FH * (f - 1) + .62
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n
            if i == bal and f == 1 + seed % 2: window(M, x, z - .60, 1.05, 2.15, sh); balcony(M, x, z - .60, 2.1, .85, fl)
            else: window(M, x, z, 1.0, 1.50, sh, fl if r.random() < .55 else None)
    if ground == "door":
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n
            if i == seed % n: box((1.25, .10, 2.45), (x, -.02, 1.22), mat=surf("dr" + sh, sh, .45, coat=.25, dirt=.15), bevel=.02); [box((.42, .05, .85), (x + s * .28, -.08, z), mat=surf("dr" + sh, sh, .45, coat=.25, dirt=.15), bevel=.02) for s in (-1, 1) for z in (.65, 1.75)]; box((1.55, .16, .18), (x, -.05, 2.54), mat=M["stone"], bevel=.02); [box((.16, .14, 2.5), (x + s * .70, -.04, 1.25), mat=M["stone"], bevel=.02) for s in (-1, 1)]; box((1.6, .6, .16), (x, -.25, .08), mat=M["stone"], bevel=.02)
            else: window(M, x, 1.05, 1.0, 1.45, sh, fl if r.random() < .5 else None)
    if ground == "shop":
        gw = (w - 1.0) / 2 - .75
        for s in (-1, 1): quad(gw, 2.15, (s * (w / 2 - .5 - gw / 2), -.02, 1.62), (0, 0, 0), M["pane"]); [box((gw + .16, .12, .10), (s * (w / 2 - .5 - gw / 2), -.05, z), mat=M["wood"], bevel=.01) for z in (.52, 2.72)]; [box((.10, .12, 2.3), (s * (w / 2 - .5 - gw / 2) + q * gw / 2, -.05, 1.62), mat=M["wood"], bevel=.01) for q in (-1, 0, 1)]; box((gw + .1, .10, .5), (s * (w / 2 - .5 - gw / 2), -.03, .27), mat=M["wood"], bevel=.01)
        quad(1.1, 2.4, (0, -.02, 1.25), (0, 0, 0), M["pane"]); [box((.10, .14, 2.55), (s * .60, -.05, 1.28), mat=M["wood"], bevel=.01) for s in (-1, 1)]; box((1.3, .14, .12), (0, -.05, 2.58), mat=M["wood"], bevel=.01); rod((.42, -.12, 1.0), (.42, -.12, 1.5), .018, M["brass"])
    tiles(w, d, 1.15 + .05 * w, M["tile"], d / 2, H, name="roof"); z = H + .55; box((.7, .7, 1.7), (w * .28, d * .38, z + .5), mat=pl, bevel=.03); box((.86, .86, .10), (w * .28, d * .38, z + 1.38), mat=M["tile"], bevel=.02)


def awning(w, d, z0, drop, loc, rot, cols=("red", "cream"), stripe=.42, name="awn"):
    """Striped cloth roof with a scalloped edge; back edge at y = 0, hanging out toward -y."""
    M = mats(); n = int(round(w / stripe)); X = np.linspace(-w / 2, w / 2, n * 6 + 1); R = []
    for v in np.linspace(0, 1, 9): R.append([(x, -d * v, z0 - drop * v - .07 * math.sin(math.pi * v) * (1 + .3 * math.sin(x * 2.1)) - .02 * abs(math.sin(math.pi * x / stripe / 1.0)) * v) for x in X])
    e = R[-1]; R.append([(p[0], p[1] - .01, p[2] - .05) for p in e]); R.append([(p[0], p[1] - .015, p[2] - .20 - .10 * abs(math.sin(math.pi * (x + w / 2) / stripe))) for p, x in zip(e, X)])
    o = rows_mesh(R, name, [M[cols[0]], M[cols[1]]], lambda i, j: (j // 6) % 2, closed=False, smooth=50, flip=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .012; e = bpy.data.objects.new("awn", None); link(e); o.parent = e
    for s in (-1, 1): q = rod((s * (w / 2 - .03), -.02, z0 - .55), (s * (w / 2 - .03), -d + .03, z0 - drop - .06), .018, M["iron"]); q.parent = e
    q = rod((-w / 2, -d + .02, z0 - drop - .05), (w / 2, -d + .02, z0 - drop - .05), .02, M["iron"]); q.parent = e; e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; return e


@bag("table")
def table(M):
    cyl(.42, .03, (0, 0, .74), mat=M["cloth"], n=48, bevel=.008); n = 72; R = []
    for z, k in ((.755, .425), (.73, .44), (.60, .455), (.46, .475)): R.append([((k + (.030 * (.755 - z) / .3) * math.cos(9 * t)) * math.cos(t), (k + (.030 * (.755 - z) / .3) * math.cos(9 * t)) * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    rows_mesh(R, "cloth", [M["cloth"]], smooth=70, flip=True); rod((0, 0, 0), (0, 0, .72), .028, M["iron"]); cyl(.24, .03, (0, 0, .015), mat=M["iron"], n=32, bevel=.006); cyl(.036, .10, (.10, .12, .81), mat=M["white"], n=20, r2=.045); cyl(.075, .012, (.10, .12, .764), mat=M["white"], n=24); cyl(.05, .11, (-.14, -.05, .815), mat=surf("tglas", "#c9862c", .08, coat=1), n=20); cyl(.045, .16, (.02, -.18, .84), mat=M["green"], n=16)


@bag("chair")
def chair(M):
    s = M["green"]; cyl(.21, .025, (0, 0, .46), mat=s, n=32, bevel=.006); [rod((.16 * a, .16 * b, .45), (.21 * a, .21 * b, 0), .012, M["iron"]) for a in (-1, 1) for b in (-1, 1)]; P = [(-.20, .13, .46), (-.21, .20, .70), (-.12, .23, .88), (.12, .23, .88), (.21, .20, .70), (.20, .13, .46)]; tube(P, .012, M["iron"], res=3); [rod((x, .17, .47), (x * .9, .23, .88), .007, M["iron"], n=6) for x in (-.12, -.04, .04, .12)]


@bag("lamp")
def lamppost(M):
    rod((0, 0, 0), (0, 0, 3.3), .045, M["iron"]); cyl(.12, .5, (0, 0, .25), mat=M["iron"], n=20, r2=.07); cyl(.09, .10, (0, 0, .55), mat=M["iron"], n=20); tube([(0, 0, 3.1), (.25, 0, 3.35), (.5, 0, 3.25)], .02, M["iron"]); cyl(.11, .30, (.5, 0, 2.98), mat=M["lamp"], n=6, r2=.16); cyl(.20, .12, (.5, 0, 3.18), mat=M["iron"], n=6, r2=.04); geranium("#e84a7a").put((0, .12, 2.1), (0, 0, 0), .6); geranium("#e84a7a").put((0, -.12, 2.1), (0, 0, 180), .6)


@bag("boat")
def boat(M, col, mast):
    h = surf("bt" + col, col, .35, coat=.5, dirt=.12, var=.05); R = []; L = 5.2
    for u in np.linspace(0, 1, 16):
        y = -L / 2 + L * u; w = .95 * (1 - max(0, (u - .45) / .55) ** 2.2) * (.82 + .18 * min(1, u * 5)); zt = .62 + .35 * max(0, u - .4) ** 2 * 2; R.append([(w * a, y + (.25 * max(0, u - .8) * (1 + b)), zt * b + (1 - b) * (-.35 + .25 * max(0, u - .7))) for a, b in ((-1.0, 1.0), (-.97, .75), (-.85, .35), (-.5, .05), (0, -.05), (.5, .05), (.85, .35), (.97, .75), (1.0, 1.0))])
    o = rows_mesh(R, "hull", [h, M["white"]], lambda i, j: 1 if j in (0, 7) else 0, closed=False, smooth=40); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .05; box((1.5, 3.9, .04), (0, -.3, .30), mat=M["wood"], bevel=0); [box((1.7, .30, .05), (0, y, .48), mat=M["wood"], bevel=.01) for y in (-1.5, -.3, .9)]
    if mast: rod((0, .7, .3), (0, .7, 5.6), .045, M["wood"]); rod((0, .6, 1.3), (0, -2.2, 1.45), .035, M["wood"]); mesh("sail", [(0, .62, 1.45), (0, -2.1, 1.6), (0, .66, 5.3)], [(0, 1, 2)], M["cloth"]); [rod((0, .7, 5.5), (s * .9, .2, .7), .008, M["iron"], n=5) for s in (-1, 1)]


def pine(name, seed, mat, trunk, h=9.0, w=3.4):
    """Umbrella pine: a long bent trunk and a flat green cloud."""
    rng = np.random.default_rng(seed); C, R = [], []
    for k in range(30): a = rng.uniform(0, 6.28); q = math.sqrt(rng.random()); C.append((q * w * math.cos(a), q * w * math.sin(a), h + .55 * (1 - q * q) * w * .35 + rng.uniform(-.1, .2))); R.append(rng.uniform(.75, 1.15) * w * .30)
    parts = [(*FL.blob_leaves(C, R, 850, .085, np.array([0, 0, h - 1.6]), rng, elong=1.9, squash=.62), 0)]; b = rng.normal(size=2) * .5; parts.append((*FL.pipe(curve_pts([(0, 0, -.5), (b[0] * .4, b[1] * .4, h * .35), (b[0], b[1], h * .72), (b[0] * .7, b[1] * .7, h * .98)], 5), np.linspace(.24, .11, 16)), 1))
    for k in range(9): c = C[k]; parts.append((*FL.pipe(curve_pts([(b[0], b[1], h * .70), ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2, h * .84), (c[0], c[1], c[2] - .2)], 4), np.linspace(.10, .035, 9), 5), 1))
    return FL.build_cards(name, parts, [mat, trunk])


def plants():
    """Meshes of everything green, once per scene."""
    if "PL" in _B: return _B["PL"]
    br = FL.bark("tbark", "#7a5a42"); A = FL.leaf_mat("tlA", "#1c4a22", "#4c8a34", "#bddc58"); P = FL.leaf_mat("tlP", "#173d22", "#3f7a36", "#9cc254", trans=.25); Cy = FL.leaf_mat("tlC", "#12331f", "#2b5c34", "#6a9a48", trans=.2); Ol = FL.leaf_mat("tlO", "#4a5c40", "#8a9c74", "#d3dcb8", trans=.3); fm = FL.leaf_mat("tbou", "#a8186a", "#e23a92", "#ff9ad0", trans=.35); yl = FL.leaf_mat("tgin", "#b88a10", "#f0c22a", "#fff08a", trans=.3); lem = FL.leaf_mat("tlem", "#e0a810", "#ffd21f", "#ffee8a", trans=.1)
    q = dict(pine=[pine("pine%d" % i, 11 + i, P, br, h, w) for i, (h, w) in enumerate(((8.5, 3.4), (7.0, 2.9)))], cyp=[FL.cedar("cyp", 21, Cy, br, h=9.5, w=1.05, tiers=40)], tree=[FL.broadleaf("tr%d" % i, 5 + i, (A, Ol)[i], br, h=h, w=w, per=900) for i, (h, w) in enumerate(((6.0, 2.8), (4.6, 2.4)))], bou=[FL.bush("bou%d" % i, 31 + i, A, r=.9, flower=fm, nf=170, fr=.10) for i in range(2)], gin=[FL.bush("gin", 37, A, r=.8, flower=yl, nf=150, fr=.07)], mac=[FL.bush("mac%d" % i, 41 + i, (P, Ol, A)[i], r=.8, blobs=9, per=260) for i in range(3)], lemon=[FL.bush("lem", 51, A, r=.55, blobs=9, per=340, flower=lem, nf=36, fr=.06)], grass=[FL.blades("tgs%d" % i, 61 + i, FL.leaf_mat("tgr", "#5f7a2c", "#9aa84a", "#e6dd8a", trans=.4), n=40, h=.45) for i in range(2)])
    _B["PL"] = q; return q


def leafy(me, loc, s=1.0, rot=0.0): o = bpy.data.objects.new("pl", me); o.location = loc; o.scale = (s,) * 3 if not isinstance(s, tuple) else s; o.rotation_euler = (0, 0, math.radians(rot)); return link(o)


# ------------------------------------------------------------------ the town further away
FAC = ("#f2c879", "#e88f6a", "#f3e2bd", "#e9a7a0", "#f6d9a8", "#d9694a", "#f4efe2", "#eab85c")


def facades():
    """Eight painted house fronts for the houses on the hill."""
    out = []
    for k, c in enumerate(FAC):
        p = T4 + "fac%d.png" % k
        if not os.path.exists(p):
            from PIL import Image, ImageDraw
            r = random.Random(k); im = Image.new("RGB", (512, 512), c); d = ImageDraw.Draw(im); sh = ("#2f6b4f", "#1d4fa0", "#7a4a2c", "#2f7f86")[k % 4]
            for j in range(3):
                for i in range(3):
                    x, y = 52 + i * 160, 34 + j * 166; d.rectangle((x - 6, y - 6, x + 94, y + 108), fill="#fff6e4"); d.rectangle((x + 4, y, x + 84, y + 100), fill="#26343f"); d.rectangle((x + 42, y, x + 46, y + 100), fill="#fff6e4")
                    if r.random() < .85: d.rectangle((x - 30, y, x - 4, y + 100), fill=sh); d.rectangle((x + 92, y, x + 118, y + 100), fill=sh)
                    if r.random() < .3: d.rectangle((x - 20, y + 108, x + 108, y + 122), fill="#5c9a3c")
            im.save(p)
        out.append(picture("fac%d" % k, p, .85))
    return out


def far_house(k):
    if ("fh", k) in _B: return _B["fh", k]
    M = mats(); f = facades()[k % 8]
    with Bag("fh%d" % k, False) as b:
        w, d, h = 7.0, 6.5, (6.4, 8.6, 5.2)[k % 3]; r = (.9, 1.3)[k % 2]
        for a in range(4): ww = w if a % 2 == 0 else d; dd = d / 2 if a % 2 == 0 else w / 2; t = math.radians(90 * a); quad(ww, h + 3, (dd * math.sin(t), -dd * math.cos(t), (h - 3) / 2), (0, 0, 90 * a), f)
        V = [(-w / 2 - .3, -d / 2 - .3, h), (w / 2 + .3, -d / 2 - .3, h), (w / 2 + .3, d / 2 + .3, h), (-w / 2 - .3, d / 2 + .3, h), (-w / 2 - .3, 0, h + r), (w / 2 + .3, 0, h + r)]; mesh("fr", V, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)], M["tile"])
    _B["fh", k] = b; return b


def church(loc, s=1.0, rot=0):
    M = mats(); pl = plaster("#f6e6c2")
    with Bag("church", False) as b:
        box((9, 14, 9), (0, 7, 4.5), mat=pl, bevel=.05); mesh("cg", [(-5, 0, 9), (5, 0, 9), (0, 0, 12), (-5, 14, 9), (5, 14, 9), (0, 14, 12)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (0, 2, 5, 3)], M["tile"]); box((3.4, 3.4, 17), (6.4, 3, 8.5), mat=pl, bevel=.05); [box((3.8, 3.8, .4), (6.4, 3, z), mat=M["white"], bevel=.05) for z in (10, 13.4, 17)]
        for a in range(4): t = math.radians(90 * a); quad(1.3, 2.3, (6.4 + 1.72 * math.sin(t), 3 - 1.72 * math.cos(t), 15.1), (0, 0, 90 * a), M["pane"])
        P = [(r, z) for r, z in ((1.9, 17.2), (1.85, 18.0), (1.5, 19.0), (.9, 19.7), (.2, 20.1), (.05, 21.2))]; t = np.linspace(0, 2 * math.pi, 28, endpoint=False); rows_mesh([[(6.4 + r * math.cos(a), 3 + r * math.sin(a), z) for a in t] for r, z in P], "dome", [surf("tdome", "#2f8f86", .3, coat=.5, dirt=.2, var=.12)], smooth=60, flip=False); quad(1.6, 2.8, (0, -.02, 1.4), (0, 0, 0), M["wood"]); cyl(.9, .06, (0, -.03, 6.4), (90, 0, 0), M["pane"], n=32)
    return b.put(loc, (0, 0, rot), s)


def rock_mat(name="rock", a="#cdbd9c", b="#9c8a6c", g="#6f8a3c"):
    """Pale limestone on steep faces, dry grass where it is flat."""
    if name in K._mat: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); bs = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]
    def ns(s, d=6): t = N.add("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = s; t.inputs["Detail"].default_value = d; N.link(co, t.inputs[0]); return t.outputs[0]
    mp = N.add("ShaderNodeMapping"); mp.inputs[3].default_value = (.12, .12, .9); N.link(co, mp.inputs[0]); w = N.add("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 1.0; w.inputs["Detail"].default_value = 7; N.link(mp.outputs[0], w.inputs[0]); n1, n2 = ns(.5), ns(3.0)
    c = N.mixc(N.ramp(w.outputs[0], .35, .65), lin(b), lin(a)); c = N.mixc(N.math("MULTIPLY", N.ramp(n1, .50, .72), .5), c, lin("#e8dcc0")); c = N.mixc(N.math("MULTIPLY", N.ramp(n2, .55, .75), .45), c, lin("#6a5c46")); ge = N.add("ShaderNodeNewGeometry"); sp = N.add("ShaderNodeSeparateXYZ"); N.link(ge.outputs["True Normal"], sp.inputs[0]); up = N.ramp(N.math("ADD", sp.outputs[2], N.math("MULTIPLY", N.math("SUBTRACT", n1, .5), .5)), .68, .84)
    gr = N.mixc(N.ramp(n1, .4, .65), lin(g), lin("#b0a457")); gr = N.mixc(N.math("MULTIPLY", N.ramp(n2, .5, .8), .5), gr, lin("#3f5f28")); c = N.mixc(up, c, gr); N.link(c, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .92; bs.inputs["Specular IOR Level"].default_value = .15; u = N.add("ShaderNodeBump"); u.inputs["Strength"].default_value = .7; u.inputs["Distance"].default_value = .25; N.link(N.math("ADD", n1, N.math("MULTIPLY", n2, .35)), u.inputs["Height"]); N.link(u.outputs[0], bs.inputs["Normal"]); K._mat[name] = m; return m


def ridge(name, y0, x0, x1, h, seed, cols, z0=-3, depth=900, n=260):
    """A far mountain range across the bay; haze is added by the film."""
    x = np.linspace(x0, x1, n); y = np.linspace(0, 1, 40); X, V = np.meshgrid(x, y); e = np.sin(np.clip((X - x0) / (x1 - x0), 0, 1) * math.pi) ** .55; H = h * e * (.55 + 1.0 * np.abs(fbm(X, V * 0 + seed, .0016 * 900 / max(200, x1 - x0) * 1.6, seed, 5))) ; prof = np.sin(np.clip(V, 0, 1) * math.pi) ** .8; Z = z0 + H * prof * (1 + .35 * fbm(X, V * depth, .006, seed + 9, 5)); return grid(name, np.stack([X, y0 + depth * (V - .1), Z], -1), SV.ridge_mat("rg" + name, *cols))


def pot_tree(kind, loc, s=1.0):
    M = mats(); cyl(.24 * s, .42 * s, (loc[0], loc[1], loc[2] + .21 * s), mat=M["pot"], n=32, r2=.32 * s, bevel=.02); cyl(.35 * s, .06 * s, (loc[0], loc[1], loc[2] + .41 * s), mat=M["pot"], n=32, bevel=.015); P = plants()
    if kind == "lemon": rod((loc[0], loc[1], loc[2] + .4 * s), (loc[0], loc[1], loc[2] + 1.1 * s), .035 * s, FL.bark("tbark")); leafy(P["lemon"][0], (loc[0], loc[1], loc[2] + 1.15 * s), 1.05 * s, 30)
    else: leafy(P[kind][0], (loc[0], loc[1], loc[2] + .45 * s), .62 * s, 70)


def bunting(p, q, sag=.8, n=16, cols=("#d8201a", "#ffffff", "#1f7a4d", "#ffce1f")):
    M = mats(); p, q = np.array(p, float), np.array(q, float); P = [p + (q - p) * u + np.array([0, 0, -sag * 4 * u * (1 - u)]) for u in np.linspace(0, 1, n + 1)]; tube([tuple(a) for a in P], .008, M["iron"], res=2, u=3); d = (q - p) / np.linalg.norm(q - p)
    for i in range(n): a = P[i] * .8 + P[i + 1] * .2; b = P[i] * .2 + P[i + 1] * .8; c = (a + b) / 2 + np.array([0, 0, -.42]) + .06 * np.array([-d[1], d[0], 0]) * math.sin(i * 1.7); mesh("fl", [a, b, c], [(0, 1, 2)], surf("fl" + cols[i % 4], cols[i % 4], .8, dirt=.05, var=.03))


def slope_town(xs, seed=4, n=130, y0=30, y1=230, hf=None, keep=lambda x, y: True):
    r = random.Random(seed); done = []
    for _ in range(n * 14):
        x, y = r.uniform(*xs), r.uniform(y0, y1)
        if not keep(x, y) or any((x - a) ** 2 + (y - b) ** 2 < 8.6 ** 2 for a, b in done): continue
        z = float(hf(np.array(x), np.array(y))); done.append((x, y)); far_house(r.randrange(24)).put((x, y, z), (0, 0, r.choice((0, 0, 12, -10, 25, -28))), r.uniform(.9, 1.15))
        if len(done) >= n: break
    return done
