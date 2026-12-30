"""Things of 1978: pay phone, booth, desk phones, desks, tape machines, money, diamonds, tyre, suitcase; sunset sky."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/bnk", "/home/claude/jet/rkt", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy, cv2
import numpy as np
from kit3d import *
import kit3d as K
import town as TW, set_valley as SV, flo as FO, car3d as C3D
from car3d import lathe, glassy
T7 = "/home/claude/jet/bnk/tex/"
_BG = {}


def once(key, fn):
    """A bag is built once per scene."""
    b = _BG.get(key)
    if b is not None:
        try:
            b.c.name; return b
        except ReferenceError: pass
    with Bag(key, False) as b: fn()
    _BG[key] = b; return b


def clear(): _BG.clear(); TW._B.clear()
def pic(n, rough=.6, emit=0.0, coat=0.0, alpha=False, **k): return picture("p7_" + n + ("e%.1f" % emit if emit else ""), T7 + n + ".png", rough, emit=emit, coat=coat, alpha=alpha, **k)


def M7():
    s = surf
    return dict(chr=s("m7chr", "#e9eef2", .10, metal=1.0, dirt=.03, var=.02), steel=s("m7steel", "#aeb8c0", .28, metal=1.0, dirt=.12, streak=.25), blk=s("m7blk", "#1a191d", .32, coat=.5, dirt=.10, var=.05), rub=s("m7rub", "#17161a", .70, dirt=.18), white=s("m7white", "#f6f1e4", .55, dirt=.08, var=.04), cream=s("m7cream", "#efe3c8", .60, dirt=.10, var=.05), wood=s("m7wood", "#8a4f28", .34, coat=.45, dirt=.12, var=.16, bump="wood", bstr=.08), dark=s("m7dark", "#4a2814", .34, coat=.5, dirt=.10, var=.14, bump="wood", bstr=.08), brass=s("m7brass", "#e6b04a", .18, metal=1.0, dirt=.06),
                teal=s("m7teal", "#2f7f7a", .50, coat=.25, dirt=.10, var=.05), org=s("m7org", "#e2601c", .45, coat=.3, dirt=.08, var=.04), mus=s("m7mus", "#e8a82c", .50, coat=.25, dirt=.08, var=.04), red=s("m7red", "#cf2a1e", .32, coat=.6, dirt=.06, var=.03), green=s("m7green", "#2f6b45", .45, coat=.3, dirt=.08), blue=s("m7blue", "#2b56b0", .40, coat=.4, dirt=.06), grey=s("m7grey", "#8f979c", .50, coat=.15, dirt=.12, var=.05), dgrey=s("m7dgrey", "#40464c", .5, coat=.2, dirt=.14), paper=s("m7paper", "#fbf8f0", .85, dirt=.03, var=.02), pane=s("m7pane", "#1c2830", .06, coat=1.0, dirt=.04, var=.05))


# ------------------------------------------------------------------ sky at sunset
SUNS = Vector((.21, -.97, -.115)).normalized()                                # the light travels this way: low sun behind the bank


def sunset(k=1.0, seed=11, W=4096, H=2048):
    p = T7 + "sky_set.hdr"
    if not os.path.exists(p):
        r = np.random.default_rng(seed); el = (.5 - (np.arange(H) + .5) / H) * math.pi; az = ((np.arange(W) + .5) / W - .5) * 2 * math.pi; AZ, EL = np.meshgrid(az.astype(np.float32), el.astype(np.float32)); D = np.stack([np.cos(EL) * np.sin(AZ), np.cos(EL) * np.cos(AZ), np.sin(EL)], -1); s = -np.array(SUNS, np.float32); cs = np.clip(D @ s, -1, 1); up = np.clip(EL / (math.pi / 2), 0, 1); L = lambda h, q=1.0: np.array(lin(h, q)[:3], np.float32)
        st = [(0, L("#ffa24a", 1.0)), (.045, L("#ff8c4c", .95)), (.11, L("#ff7a60", .82)), (.22, L("#e06a92", .62)), (.38, L("#a070c0", .56)), (.62, L("#5a5cb4", .42)), (1, L("#2c3c8c", .34))]; im = np.stack([np.interp(up, [q[0] for q in st], [q[1][c] for q in st]) for c in range(3)], -1).astype(np.float32); im += np.exp((cs - 1) * 5)[..., None] * L("#ff9a40", .30) + np.exp((cs - 1) * 70)[..., None] * L("#ffc070", 1.3) + np.exp((cs - 1) * 2600)[..., None] * L("#fff0c8", 60)
        def noise(X, Y, f): G = np.pad(r.random((64, 64)).astype(np.float32), ((0, 2), (0, 2)), mode="wrap"); return cv2.remap(G, ((X * f) % 64).astype(np.float32), ((Y * f) % 64).astype(np.float32), cv2.INTER_CUBIC)
        n = np.zeros((H, W), np.float32); a, f = .5, 4.0; A2 = np.where(AZ > 2.6, AZ - 2 * math.pi, AZ)
        for o in range(7): n += a * noise((A2 + 5) * .50, (EL + 2) * 2.3, f); a *= .54; f *= 2.05
        band = np.exp(-((up - .20) / .15) ** 2); m = np.clip((n - .64 + .17 * band) / .10, 0, 1); m = m * m * (3 - 2 * m); m *= np.clip((up - .02) / .05, 0, 1); dn = np.zeros_like(n); dn[:-22] = n[22:]; sh = np.clip((dn - .42) / .24, 0, 1)[..., None]                  # lit from below
        cl = L("#ffb27a", 1.55) * (1 - sh) + L("#a45a86", .72) * sh; cl = cl + np.exp((cs - 1) * 9)[..., None] * L("#ffd08a", 1.0); im = im * (1 - .90 * m[..., None]) + cl * .90 * m[..., None]; b = np.clip(-EL / .03, 0, 1)[..., None]; im = im * (1 - b) + L("#6a4a50", .5) * b; cv2.imwrite(p, im[..., ::-1].astype(np.float32))
    return SV.world_tex(p, k)


# ------------------------------------------------------------------ telephones
DR = .150                                              # radius of the pay phone's dial wheel
DANG = [math.radians(-62 + 30 * i) for i in range(10)]


def plate_holes(name, R, holes, th, mat, bevel=.0022):
    """Round plate with round holes, in the local xz plane, facing -y. holes = (x, z, r)."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = th / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 3
    for x, y, r in [(0, 0, R)] + list(holes):
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(3); q = .5523 * r
        for bp, (a, b, c, d) in zip(sp.bezier_points, ((r, 0, 0, q), (0, r, -q, 0), (-r, 0, 0, -q), (0, -r, q, 0))): bp.co = (x + a, y + b, 0); bp.handle_right = (x + a + c, y + b + d, 0); bp.handle_left = (x + a - c, y + b - d, 0)
        sp.use_cyclic_u = True
    cu.resolution_u = 14; cu.materials.append(mat); o = bpy.data.objects.new(name, cu); link(o); o.rotation_euler = (math.pi / 2, 0, 0); return o


def dialwheel(m, R=DR, mat=None):
    """Finger wheel with ten holes; middle at the origin, faces -y."""
    r = .72 * R; o = plate_holes("dwheel", R, [(r * math.cos(a), r * math.sin(a), .158 * R) for a in DANG], .008, mat or m["chr"]); cyl(.40 * R, .012, (0, -.007, 0), (90, 0, 0), m["blk"], n=48, bevel=.003); cyl(.36 * R, .004, (0, -.0145, 0), (90, 0, 0), m["cream"], n=48, bevel=.001); return o


def handset(m, mat=None):
    """Lies along z, ear on top, faces +x with its cups; .30 m long."""
    q = mat or m["blk"]; tube([(-.030, 0, -.115), (-.050, 0, -.05), (-.052, 0, .05), (-.030, 0, .115)], .021, q, res=8); [(cyl(.040, .036, (.006, 0, z), (0, 78 if z > 0 else 102, 0), q, n=36, r2=.035, bevel=.008)) for z in (-.118, .118)]; [cyl(.031, .004, (.026, 0, z), (0, 78 if z > 0 else 102, 0), m["dgrey"], n=30) for z in (-.121, .121)]


def payphone(m, hs=True, wheel=True):
    """Back at y = 0, faces -y, middle of the body at the origin; .46 wide, .92 high."""
    blk, ch = m["blk"], m["chr"]; box((.46, .19, .92), (0, -.095, 0), mat=blk, bevel=.035, seg=5); box((.40, .02, .50), (0, -.196, .13), mat=ch, bevel=.008, seg=3); box((.40, .02, .24), (0, -.196, -.29), mat=ch, bevel=.008, seg=3); box((.47, .20, .035), (0, -.098, -.135), mat=ch, bevel=.010, seg=3); box((.47, .20, .03), (0, -.098, .445), mat=ch, bevel=.012, seg=3)
    for i, (x, r) in enumerate(((-.10, .022), (0, .019), (.10, .026))): cyl(r + .012, .014, (x, -.210, .335), (90, 0, 0), m["brass"], n=36, bevel=.004); box((.006, .012, r * 1.9), (x, -.2165, .335), mat=surf("m7slot", "#050506", .8, dirt=0, var=0), bevel=0)
    quad(.13, .078, (.115, -.2075, .245), (0, 0, 0), pic("pcard", .35, coat=.5)) if False else None; cyl(DR + .022, .022, (0, -.212, .105), (90, 0, 0), blk, n=72, bevel=.007, seg=4)
    quad(2 * DR, 2 * DR, (0, -.2255, .105), (0, 0, 0), pic("dialplate", .4, alpha=True, coat=.4))
    stop = beam((.105, -.245, .038), (.150, -.236, .010), .012, .010, ch, .003)
    quad(.20, .12, (-.075, -.2075, -.245), (0, 0, 0), pic("pcard", .35, coat=.5)); box((.095, .03, .085), (.115, -.206, -.305), mat=blk, bevel=.012); box((.072, .018, .062), (.115, -.216, -.305), mat=m["steel"], bevel=.010); cyl(.017, .018, (.115, -.210, -.235), (90, 0, 0), ch, n=28, bevel=.004)
    box((.045, .07, .10), (-.262, -.10, .28), mat=ch, bevel=.012); box((.045, .07, .06), (-.262, -.10, -.03), mat=ch, bevel=.012)


def booth(m, hs=True, phone=True, wheel=True):
    """1.24 x 1.24 m, open to -y; the pay phone hangs on the back wall right of the middle."""
    al = surf("bthal", "#cdd5da", .24, metal=1.0, dirt=.10, streak=.2); rd = surf("bthred", "#c9281c", .30, coat=.7, dirt=.10, var=.04); gl = glassy("bthgl", .035, "#eef6f6"); w, h = .62, 2.42; box((1.36, 1.36, .07), (0, 0, .035), mat=surf("bthbase", "#8a8a88", .8, dirt=.3), bevel=.015)
    for x in (-w, w):
        for y in (-w, w): box((.065, .065, h), (x, y, h / 2 + .05), mat=rd, bevel=.012, seg=3)
    for z in (.10, .74, 2.40):
        for s in (-1, 1): box((.05, 2 * w - .06, .06), (s * w, 0, z), mat=al, bevel=.01)
        box((2 * w - .06, .05, .06), (0, w, z), mat=al, bevel=.01)
    for s in (-1, 1): box((.008, 2 * w - .08, 1.60), (s * w, 0, 1.57), mat=gl, bevel=0); box((.02, 2 * w - .08, .56), (s * w, 0, .42), mat=rd, bevel=.004)
    box((2 * w - .08, .008, 1.60), (0, w, 1.57), mat=gl, bevel=0); box((2 * w - .08, .02, .56), (0, w, .42), mat=rd, bevel=.004)
    box((1.44, 1.44, .30), (0, 0, h + .20), mat=rd, bevel=.05, seg=4); box((1.30, 1.30, .08), (0, 0, h + .38), mat=al, bevel=.03, seg=3); sg = pic("s_phone", .35, emit=1.5)
    for q in range(4): a = 90 * q; quad(1.16, .235, (.725 * math.sin(math.radians(a)), -.725 * math.cos(math.radians(a)), h + .20), (0, 0, a), sg)
    box((.62, .62, .02), (0, 0, h + .035), mat=glow("bthlamp", "#ffe2b0", 5.0), bevel=0)
    # door folded back to the left, and a shelf with the phone book
    box((.03, .52, 2.2), (-w - .02, -w - .28, 1.2), (0, 0, 0), al, .008); box((.008, .44, 1.5), (-w - .02, -w - .28, 1.5), mat=gl, bevel=0)
    if phone:
        box((.30, .30, .03), (-.40, w - .20, 1.02), mat=al, bevel=.008); bk = m["mus"]; box((.24, .20, .055), (-.40, w - .21, 1.065), (0, 0, 8), bk, .006); box((.232, .19, .040), (-.402, w - .215, 1.065), (0, 0, 8), m["paper"], 0)


def deskphone(m, col="red", hs=True):
    """Rotary desk phone; foot at 0, faces -y, .26 wide."""
    def go():
        c = m[col]; P = [(-.115, .055, .0), (-.115, -.115, .0), (.115, -.115, .0), (.115, .055, .0)]; R_ = [[(sx * .125, y, z) for sx, y, z in q] for q in ()]
        prof = [(-.125, .0), (-.130, .035), (-.045, .105), (.040, .118), (.075, .105), (.085, .0)]; V = [(s * (.128 - .020 * (z / .118)), y, z) for s in (-1, 1) for y, z in prof]; n = len(prof); F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n)), (n - 1, 0, n, 2 * n - 1)]; o = mesh("dph", V, [f[::-1] for f in F], c, smooth=30); b = o.modifiers.new("b", "BEVEL"); b.width = .014; b.segments = 4; b.limit_method = "ANGLE"; b.harden_normals = True
        t = 40; d = bpy.data.objects.new("dl", None); y, z = -.092, .070
        for q in (cyl(.060, .010, mat=m["blk"], n=48, bevel=.003), cyl(.055, .004, (0, 0, .007), mat=m["cream"], n=48), cyl(.024, .008, (0, 0, .010), mat=m["chr"], n=32, bevel=.002)): lx = Vector(q.location); r = Matrix.Rotation(math.radians(t), 3, "X"); q.location = r @ lx + Vector((0, y, z)); q.rotation_euler = (math.radians(t), 0, 0)
        for i in range(10): a = DANG[i]; q = cyl(.0085, .003, mat=m["blk"], n=16); lx = Vector((.040 * math.cos(a), .040 * math.sin(a), .0095)); r = Matrix.Rotation(math.radians(t), 3, "X"); q.location = r @ lx + Vector((0, y, z)); q.rotation_euler = (math.radians(t), 0, 0)
        [box((.030, .085, .050), (s * .066, .018, .130), mat=c, bevel=.010, seg=3) for s in (-1, 1)]
        if hs: tube([(-.10, .018, .150), (-.05, .018, .182), (.05, .018, .182), (.10, .018, .150)], .018, c, res=6); [cyl(.034, .030, (s * .108, .018, .150), (0, s * 14, 0), c, n=30, bevel=.008) for s in (-1, 1)]
    return once("dph_%s_%d" % (col, hs), go)


# ------------------------------------------------------------------ office
def desk(m, w=1.55, d=.80, col="teal"):
    """Steel desk, foot at 0, its front (the drawers) towards +y, the bare side towards the lens (-y)."""
    def go():
        body = m[col]; box((w, d, .045), (0, 0, .745), mat=m["wood"], bevel=.012, seg=3); box((w + .012, d + .012, .018), (0, 0, .738), mat=m["chr"], bevel=.004)
        box((w - .06, .03, .56), (0, -d / 2 + .05, .44), mat=body, bevel=.008); [box((.40, d - .08, .62), (s * (w / 2 - .22), 0, .40), mat=body, bevel=.014, seg=3) for s in (-1, 1)]; [box((.34, .012, .02), (s * (w / 2 - .22), d / 2 - .034, z), mat=m["chr"], bevel=.004) for s in (-1, 1) for z in (.30, .50, .66)]; [box((.03, .03, .10), (sx * (w / 2 - .06), sy * (d / 2 - .06), .05), mat=m["chr"], bevel=.004) for sx in (-1, 1) for sy in (-1, 1)]; box((w - .5, .012, .05), (0, -d / 2 + .034, .56), mat=m["chr"], bevel=.003)
    return once("desk_%s_%d" % (col, int(w * 100)), go)


def banker(m, on=True):
    """Desk lamp with a green glass shade."""
    def go(): cyl(.085, .025, (0, 0, .0125), mat=m["brass"], n=40, bevel=.008); rod((0, 0, .02), (0, .02, .30), .009, m["brass"]); g = surf("bankg", "#1f8a4a", .12, coat=1.0, dirt=.02, var=.02, emit="#2fd070", estr=.55 if on else 0); lathe([(-.15, .030), (-.145, .062), (0, .070), (.145, .062), (.15, .030)], g, "x", 40, th=(0, math.pi)).location = (0, 0, .30); box((.24, .05, .012), (0, 0, .306), mat=glow("bankl", "#ffe9b8", 7.0 if on else 0), bevel=0); ball(.012, (0, .0, .385), m["brass"], seg=12)
    return once("banker%d" % on, go)


def telex(m):
    """Typing machine with a roll of paper."""
    def go(): box((.50, .42, .13), (0, 0, .065), mat=m["mus"], bevel=.03, seg=4); box((.46, .20, .15), (0, .10, .18), mat=m["mus"], bevel=.03, seg=4); [cyl(.013, .012, (-.17 + .038 * i + .012 * (j % 2), -.165 + .036 * j, .136), mat=m["blk"], n=12, bevel=.002) for i in range(10) for j in range(3)]; cyl(.035, .44, (0, .10, .275), (0, 90, 0), m["blk"], n=28); quad(.32, .34, (0, .13, .43), (-12, 0, 0), pic("pap0", .8)); quad(.32, .34, (0, .131, .43), (12, 0, 180), m["paper"])
    return once("telex", go)


def tapes(m, k=0):
    """Tape machine, 1.95 m high, faces -y."""
    def go():
        box((.80, .66, 1.98), (0, 0, .99), mat=m["cream"], bevel=.02, seg=3); box((.70, .02, 1.06), (0, -.335, 1.36), mat=surf("tpbk", "#22343c", .35, coat=.4, dirt=.05), bevel=.01); box((.82, .03, .10), (0, -.335, .75), mat=m["org"], bevel=.006)
        for i, (x, z) in enumerate(((-.17, 1.62), (.17, 1.30))):
            cyl(.160, .030, (x, -.36, z), (90, 0, 0), surf("tptape", "#4a2a1c", .5, dirt=.05), n=48); plate_holes("reel%d%d" % (k, i), .185, [(.105 * math.cos(q + .5 * k + i), .105 * math.sin(q + .5 * k + i), .042) for q in (0, 2.094, 4.189)], .008, m["white"]).location = (x, -.384, z); cyl(.040, .02, (x, -.39, z), (90, 0, 0), m["org"], n=28, bevel=.005)
        [cyl(.013, .012, (-.27 + .06 * i, -.352, .92), (90, 0, 0), glow("tpl%d" % ((i * 7 + k) % 3), ("#ff5a3a", "#ffd23f", "#5fff9a")[(i * 7 + k) % 3], 3.5), n=16) for i in range(10)]
    return once("tapes%d" % k, go)


# ------------------------------------------------------------------ riches
def bundle(m):
    """Wad of notes, .30 x .135 x .07 (big, so that you can see it)."""
    def go(): box((.30, .135, .068), (0, 0, .034), mat=surf("bnside", "#b9d2a2", .8, dirt=.12, var=.10, scale=2.0, streak=.6), bevel=.004); quad(.296, .131, (0, 0, .0695), (-90, 0, 0), pic("bill", .7)); box((.055, .139, .072), (0, 0, .034), mat=m["cream"], bevel=.002)
    return once("bundle", go)


def pile(m, n=900, R=2.6, H=3.0, seed=3, loc=(0, 0, 0)):
    """A heap of money: wads that lie on an invisible cone, a few slid down."""
    r = random.Random(seed); b = bundle(m)
    for i in range(n):
        u = (i + r.random()) / n; h = H * (1 - math.sqrt(1 - u)) if False else H * u ** 1.55; rad = R * (1 - (h / H)) ** .85 * (.80 + .22 * r.random()); a = r.uniform(0, 6.283); h2 = max(0, h * (.93 + .07 * r.random())); b.put((loc[0] + rad * math.cos(a), loc[1] + rad * math.sin(a), loc[2] + h2), (r.uniform(-26, 26), r.uniform(-26, 26), r.uniform(0, 360)))
    for i in range(int(n * .12)): a = r.uniform(0, 6.283); q = R * r.uniform(1.0, 1.35); b.put((loc[0] + q * math.cos(a), loc[1] + q * math.sin(a), loc[2]), (0, 0, r.uniform(0, 360)))


def diamond_mat(name="dia", tint="#ffffff"):
    if name in K._mat: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); N.n.clear(); g = N.add("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value = 2.1; g.inputs["Roughness"].default_value = 0; g.inputs["Color"].default_value = lin(tint); e = N.add("ShaderNodeBsdfGlossy"); e.inputs[1].default_value = .03; e.inputs[0].default_value = (1, 1, 1, 1); x = N.add("ShaderNodeMixShader"); x.inputs[0].default_value = .30; N.link(g.outputs[0], x.inputs[1]); N.link(e.outputs[0], x.inputs[2]); ge = N.add("ShaderNodeNewGeometry"); dt = N.add("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = (1.9, -2.7, 2.3); N.link(ge.outputs["Normal"], dt.inputs[0]); fr = N.add("ShaderNodeMath"); fr.operation = "FRACT"; N.link(dt.outputs["Value"], fr.inputs[0]); rp = N.add("ShaderNodeValToRGB"); cr = rp.color_ramp; cr.interpolation = "CONSTANT"
    for i, (p, c) in enumerate(((0, "#2f7fb8"), (.22, "#8fd4f7"), (.48, "#d6f3ff"), (.70, "#5fb2e2"), (.84, "#ffffff"))): el = cr.elements[i] if i < 2 else cr.elements.new(p); el.position = p; el.color = (*lin(c)[:3], 1)
    N.link(fr.outputs[0], rp.inputs[0]); em = N.add("ShaderNodeEmission"); em.inputs[1].default_value = .80; N.link(rp.outputs[0], em.inputs[0]); y = N.add("ShaderNodeMixShader"); y.inputs[0].default_value = .50; N.link(x.outputs[0], y.inputs[1]); N.link(em.outputs[0], y.inputs[2]); o = N.add("ShaderNodeOutputMaterial"); N.link(y.outputs[0], o.inputs[0]); K._mat[name] = m; return m


def diamond(r=.02, mat=None):
    """Brilliant cut, girdle radius r, girdle at z = 0."""
    key = "diam_%.4f" % r
    if key in _BG: return _BG[key]
    V = [(0, 0, -.86 * r)]; n = 8; t = lambda k, o=0.0: 2 * math.pi * (k + o) / n
    V += [(r * math.cos(t(k / 2)), r * math.sin(t(k / 2)), -.02 * r) for k in range(16)] + [(r * math.cos(t(k / 2)), r * math.sin(t(k / 2)), .02 * r) for k in range(16)] + [(.80 * r * math.cos(t(k, .5)), .80 * r * math.sin(t(k, .5)), .17 * r) for k in range(8)] + [(.56 * r * math.cos(t(k)), .56 * r * math.sin(t(k)), .30 * r) for k in range(8)]; F = []
    for k in range(16): F += [(0, 1 + (k + 1) % 16, 1 + k), (1 + k, 1 + (k + 1) % 16, 17 + (k + 1) % 16, 17 + k)]
    for k in range(8): a, b, c = 17 + 2 * k, 17 + 2 * k + 1, 17 + (2 * k + 2) % 16; s = 33 + k; F += [(a, b, s), (b, c, s), (a, s, 41 + k), (c, 41 + (k + 1) % 8, s), (41 + k, s, 41 + (k + 1) % 8)]
    F.append(tuple(41 + k for k in range(8))); me = bpy.data.meshes.new("diam"); me.from_pydata(V, [], F); me.materials.append(mat or diamond_mat()); me.update(); me.shade_flat(); _BG[key] = me; return me


def gems(n, spot, size=(.012, .024), seed=2, tint=None):
    """n loose stones at spot(i, r) -> (x, y, z)."""
    r = random.Random(seed); ms = [diamond_mat(), diamond_mat("dia2", "#dff2ff"), diamond_mat("dia3", "#fff2dc")]; me = [diamond(.02)] 
    for i in range(n): o = bpy.data.objects.new("gem", me[0]); link(o); o.location = spot(i, r); q = r.uniform(*size) / .02; o.scale = (q, q, q); o.rotation_euler = (r.gauss(0, .7), r.gauss(0, .7), r.uniform(0, 6.28)); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = ms[i % 5 % 3]


def heap(n, R, H, seed=2, size=(.012, .024), c=(0, 0, 0)):
    def sp(i, r): u = r.random() ** .5; a = r.uniform(0, 6.283); return (c[0] + R * u * math.cos(a), c[1] + R * u * math.sin(a), c[2] + H * (1 - u ** 1.6) * r.uniform(.55, 1.0) + size[0] * .5)
    gems(n, sp, size, seed)


def tyre(m, R=.31, w=.19):
    """Stands upright, faces -y, middle at the origin."""
    tr = [(-.5, .62), (-.52, .78), (-.46, .93), (-.36, .985)] + [q for x in (-.24, -.12, 0, .12, .24) for q in ((x - .045, 1.0), (x - .02, 1.0), (x - .015, .955), (x + .015, .955), (x + .02, 1.0))] + [(.36, .985), (.46, .93), (.52, .78), (.5, .62), (.36, .60), (-.36, .60), (-.5, .62)]
    lathe([(a * w, r * R) for a, r in tr], m["rub"], "y", 88, smooth=40); [lathe([(s * w * .522, .73 * R), (s * w * .527, .75 * R), (s * w * .524, .83 * R), (s * w * .517, .84 * R)][::s], m["white"], "y", 88, smooth=60) for s in (-1, 1)]
    for k in range(44): a = 2 * math.pi * k / 44; box((.010, w * .82, .014), (.992 * R * math.cos(a), 0, .992 * R * math.sin(a)), (0, -math.degrees(a) + 90, 14), m["rub"], 0)


def suitcase(m, w=.72, h=.50, d=.22, open_=False):
    """Brown leather suitcase, foot at 0, faces -y."""
    le = surf("m7lea", "#8a4a22", .42, coat=.25, dirt=.22, var=.12, bump="orange", bstr=.18); dk = surf("m7lea2", "#5a2c12", .42, coat=.3, dirt=.12); box((w, d, h), (0, 0, h / 2), mat=le, bevel=.035, seg=5); box((w + .008, .03, h + .008), (0, 0, h / 2), mat=dk, bevel=.012)
    for sx in (-1, 1):
        for sz in (0, 1): box((.11, d + .012, .11), (sx * (w / 2 - .050), 0, h * sz + (.050 if sz == 0 else -.050)), mat=dk, bevel=.034, seg=4)
        box((.05, d + .016, h + .012), (sx * w * .24, 0, h / 2), mat=dk, bevel=.012); box((.062, .02, .045), (sx * w * .24, -d / 2 - .012, h * .80), mat=m["brass"], bevel=.006)
    tube([(-.10, 0, h), (-.095, 0, h + .055), (.095, 0, h + .055), (.10, 0, h)], .014, dk); [box((.05, .05, .02), (s * .10, 0, h + .008), mat=m["brass"], bevel=.005) for s in (-1, 1)]


def picker(G, sun0=(0, 0, -1)):
    def pick(v):
        v = (v or "").split(".")
        for k, o in G.items():
            for e in o: e.hide_render = k not in v
        pick.sun0 = sun0
    pick.sun0 = sun0; return pick


def adder(G):
    def add(key, fn):
        a = set(bpy.data.objects); fn(); G.setdefault(key, []).extend(o for o in bpy.context.scene.collection.all_objects if o not in a)
    return add


def preview(C, build_, A, w=378, spp=10, thr=.1, pre="p"):
    """python module.py shot ...: quick looks into bnk/pv."""
    import time
    reset(); clear(); t = time.time(); pick, q = build_(); print("built %.1f" % (time.time() - t), flush=True)
    for k in [a for a in A if a in C]:
        l, tg, f, v = C[k][:4]; pick(v); cycles(w, w * 16 // 9, spp, q["bounces"], q["diffuse"], q["glossy"], q.get("trans", 4)); bpy.context.scene.cycles.adaptive_threshold = thr; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 30000; t = time.time(); K.render("/home/claude/jet/bnk/pv/%s_%s.png" % (pre, k)); print(k, "%.1f" % (time.time() - t), flush=True)


Q = dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=14)
