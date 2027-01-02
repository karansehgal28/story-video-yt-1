"""The two planes: body, wings, engines, tail, and what grows on the wings (ice, balloons).
plane(kind, gear, infl, ice, props): kind "his" (turquoise and orange, balloons) | "boss" (cherry red, smooth).   infl 0..1 air in the balloons, ice 0..1 how much ice."""
import math, random, sys
sys.path[:0] = ["/home/claude/jet/wing", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
from land import grid, fbm, ss
from dims import *
T10 = "/home/claude/jet/wing/tex/"
PI = math.pi


def mats(kind):
    his = kind == "his"; g = lambda n, c, **k: surf(n, c, k.pop("rough", .20), coat=1.0, dirt=.03, var=.03, coat_rough=.05, **k)
    return dict(a=g("p_his_a", "#0e93a6") if his else g("p_boss_a", "#c9101c"), b=g("p_his_b", "#ff8a1e") if his else g("p_boss_b", "#fff1d2"), w=g("p_his_w", "#1286a2") if his else g("p_boss_w", "#d0121e", rough=.10),
                steel=surf("p_steel", "#cfd5dc", .22, metal=1.0, dirt=.05, var=.03), dark=surf("p_dark", "#15181d", .7, dirt=0, var=0), rub=surf("p_rub", "#1d1e22", .7, dirt=.1, var=.05), blade=surf("p_blade", "#2a2d33", .35, coat=.4, dirt=.05), yel=surf("p_yel", "#ffc81e", .4), seat=surf("p_seat", "#8a4a22" if his else "#3a2a5a", .6, dirt=.1), glass=surf("p_gl", "#16303c", .04, coat=1.0, dirt=0, var=0, spec=.9), warm=glow("p_warm", "#ffc978", 1.6), inner=surf("p_in", "#3c4a52", .8, dirt=0, var=0), chrome=surf("p_chr", "#f2f5f8", .07, metal=1.0, dirt=0, var=0), cream=g("p_cream", "#fff3da"),
                red=surf("p_bred", "#e8212b", .16, coat=1.0, dirt=0, var=.02, coat_rough=.02), yb=surf("p_byel", "#ffc412", .16, coat=1.0, dirt=0, var=.02, coat_rough=.02), glue=surf("p_glue", "#f7f3e4", .25, coat=.8, dirt=0, var=0))


def ice_mat(name="p_ice"):
    """White ice: rough and frosty on the thick lumps, glassy blue in the thin places."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; co = N.add("ShaderNodeTexCoord").outputs["Object"]; nz = N.add("ShaderNodeTexNoise"); N.link(co, nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 7.0; nz.inputs["Detail"].default_value = 6.0; r = N.ramp(nz.outputs[0], .35, .62)
    N.link(N.mixc(r, lin("#9fd3ee"), lin("#f4fbff")), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .22; b.inputs["Coat Weight"].default_value = .9; b.inputs["Coat Roughness"].default_value = .06; b.inputs["Subsurface Weight"].default_value = .35; b.inputs["Subsurface Radius"].default_value = (.10, .16, .22); b.inputs["Subsurface Scale"].default_value = .5; b.inputs["Emission Color"].default_value = lin("#bfe6ff"); b.inputs["Emission Strength"].default_value = .10
    n2 = N.add("ShaderNodeTexNoise"); N.link(co, n2.inputs["Vector"]); n2.inputs["Scale"].default_value = 26.0; n2.inputs["Detail"].default_value = 4.0; bp = N.add("ShaderNodeBump"); bp.inputs["Strength"].default_value = .32; bp.inputs["Distance"].default_value = .03; N.link(n2.outputs[0], bp.inputs["Height"]); N.link(bp.outputs[0], b.inputs["Normal"]); return m


# ------------------------------------------------------------------ body
_y = np.array([4.62, 4.60, 4.50, 4.30, 3.95, 3.50, 3.10, 2.70, 2.20, 1.4, 0, -1.4, -2.6, -3.6, -4.5, -5.2, -5.55])
_r = np.array([.02, .10, .22, .36, .50, .62, .72, .86, .96, .98, .98, .96, .86, .68, .46, .26, .14])
_c = np.array([-.28, -.28, -.28, -.27, -.25, -.20, -.13, -.05, 0, 0, 0, .02, .09, .20, .34, .46, .52])
def body_r(y): o = np.argsort(_y); return np.interp(y, _y[o], _r[o])
def body_c(y): o = np.argsort(_y); return FZ + np.interp(y, _y[o], _c[o])


def body(M, kind):
    C = curve_pts(np.stack([_y, _r, _c], 1), 8); C = C[np.argsort(-C[:, 0])]; n = 128; t = np.linspace(0, 2 * PI, n, endpoint=False); R = np.array([np.stack([r * np.cos(t), np.full(n, y), FZ + c + r * np.sin(t) * 1.04], 1) for y, r, c in C]); mid = (R[:-1] + R[1:]) / 2; mid = (mid + np.roll(mid, -1, 1)) / 2; d = np.degrees(t + PI / n); ym = mid[..., 1]; top = np.minimum(np.abs(d - 90), 360 - np.abs(d - 90))[None]                       # angle away from straight up
    side = (ym > 1.55) & (ym < 2.72) & (top > 26) & (top < 82) & ~((ym > 2.42) & (ym < 2.50)); front = (ym > 2.78) & (ym < 3.52) & (top > 3.0) & (top < 74) & ~((top > 47) & (top < 51)); hole = side | front
    mi = np.where(ym > 3.62, 1, 0); low = top > 128; mi = np.where(low, 1, mi); stripe = (top > 100) & (top < 108); mi = np.where(stripe, 2, mi)
    grid("pbody", R, [M["a"], M["b"], M["cream"]], closed=True, drop=hole, mi=mi[~hole])
    R2 = R.copy(); cy = np.array([FZ + c for _, _, c in C])[:, None]; R2[..., 0] *= .955; R2[..., 2] = cy + (R2[..., 2] - cy) * .955; k = (C[:, 0] < 3.72) & (C[:, 0] > 1.2); grid("pin", R2[k], M["inner"], closed=True, drop=hole[k[:-1]][: k.sum() - 1]); cyl(.93, .04, (0, 1.22, FZ), (90, 0, 0), M["inner"], n=40)
    # frames round the windows
    def P(y, a, k=1.005): q = math.radians(90 - a); return (body_r(y) * k * math.cos(q), y, body_c(y) + body_r(y) * k * 1.04 * math.sin(q))
    for s in (-1, 1):
        for a0, a1, y0, y1 in ((26, 82, 1.55, 2.42), (26, 82, 2.50, 2.72), (3, 47, 2.78, 3.52), (51, 74, 2.78, 3.52)): L = [P(y, s * a0) for y in np.linspace(y0, y1, 8)] + [P(y1, s * a) for a in np.linspace(a0, a1, 9)[1:]] + [P(y, s * a1) for y in np.linspace(y1, y0, 8)[1:]] + [P(y0, s * a) for a in np.linspace(a1, a0, 9)[1:-1]]; tube(L, .022, M["steel"], cyclic=True, res=4)
        for y in (.75, -.05, -.85, -1.65, -2.4): q = P(y, s * 68, 1.0); nx = math.cos(math.radians(22)); a = math.degrees(math.atan2(.37, .93)); cyl(.205, .04, (q[0] - s * .005, y, q[2]), (0, 90 - s * a if s > 0 else -(90 - a), 0), M["steel"], n=30, bevel=.015); cyl(.165, .05, (q[0] + s * .003, y, q[2]), (0, 90 - s * a if s > 0 else -(90 - a), 0), M["warm"] if kind == "his" else M["glass"], n=28)
    # inside: two seats, board with dials, wheels to steer
    for s in (-1, 1): box((.50, .12, .78), (s * .38, 1.58, FZ + .0), (-8, 0, 0), M["seat"], .06); box((.50, .5, .12), (s * .38, 1.85, FZ - .34), mat=M["seat"], bevel=.05)
    box((1.25, .30, .26), (0, 3.02, FZ - .02), (20, 0, 0), M["dark"], .05)


def lift(name, y0, sec, mat, flip=False): return rows_mesh(sec, name, [mat], smooth=50, flip=flip)


def wing(M, kind, n=80, m=70):
    u = np.concatenate([np.linspace(-1, -.2, 24), np.linspace(-.18, .18, 25), np.linspace(.2, 1, 24)]); xs = np.concatenate([np.linspace(X0, 5.9, 30), np.linspace(6.0, 6.72, 16)])
    for s in (-1, 1):
        X, U = np.meshgrid(xs, u, indexing="ij"); P = wp(X, U); P[..., 0] *= s; z = P[..., 2]; mi = np.where((X[:-1, :-1] > 6.05), 1, 0); grid("wing", P, [M["w"], M["b"]], flip=(s > 0), mi=mi)
        e = wp(np.full(len(u), 6.72), u); e[:, 0] *= s; mesh("tip", e, [tuple(range(len(u))), tuple(range(len(u)))[::-1]], M["b"])
        for x0, x1 in ((1.1, 3.9), (4.1, 6.0)): L = [wp(x, -.86, .004) * [s, 1, 1] for x in np.linspace(x0, x1, 12)]; tube(L, .012, M["dark"], res=3); [tube([wp(x, -v, .004) * [s, 1, 1] for v in np.linspace(.86, 1, 5)], .012, M["dark"], res=3) for x in (x0, x1)]
        ball(.07, wp(6.72, 0.0) * [s, 1, 1] + [s * .02, -.45, 0], glow("nav%d" % s, "#37ff6a" if s > 0 else "#ff3a2a", 5.0), seg=14)


def balloons(M, infl=0.0, only=None, wavy=1.0, seed=3):
    """Long balloons glued along the front edge. Flat they look like a soft strip, blown up like sausages with a knot."""
    u = np.linspace(-.46, .46, 41); i = 0
    for s in (-1, 1):
        for j, (a, b) in enumerate(SEG):
            k = infl[i % len(infl)] if isinstance(infl, (list, tuple)) else infl; i += 1; xs = np.linspace(a, b, 46); X, U = np.meshgrid(xs, u, indexing="ij"); v = (X - a) / (b - a) * 2 - 1; e = np.clip(1 - np.abs(v) ** 7, 0, 1) ** .5; q = np.clip(1 - (U / .46) ** 2, 0, 1); n = fbm(X * 3 + 10 * j + 40 * s, U * 3, 1.0, seed, 3); h = e * (.030 * q ** .3 * (1 + .5 * wavy * n * (1 - k)) + k * (.215 * q ** .62 + .012 * n)) - .012; U2 = U * (1 - .10 * k * q)
            P = wp(X, U2, h); P[..., 0] *= s; grid("ball", P, M["red"] if j % 2 == 0 else M["yb"], flip=(s > 0)); c = M["red"] if j % 2 == 0 else M["yb"]
            kx = b + .02; K = wp(kx, .0, .03 + .10 * k) * [s, 1, 1]; cyl(.035, .05, tuple(K), (0, 90, 0), c, n=14, r2=.02); cyl(.05, .035, tuple(K + [s * .04, 0, 0]), (0, 90, 0), c, n=14, r2=.03 if s > 0 else .05)
            if k > .25: P = wp(np.linspace(a + .18, b - .25, 14), -.16, .0) ; L = [tuple(wp(x, -.17, .032 + k * .205 + .006) * [s, 1, 1]) for x in np.linspace(a + .22, a + .22 + .45 * (b - a), 12)]; tube(L, .012, M["cream"], res=4)


def bulge(x, u, k):
    """How far the blown-up balloons push whatever lies on them outwards."""
    o = np.zeros(np.broadcast(x, u).shape)
    for a, b in SEG: v = np.clip((x - a) / (b - a), 0, 1) * 2 - 1; o = np.maximum(o, np.clip(1 - np.abs(v) ** 7, 0, 1) ** .5 * k * .215 * np.clip(1 - (u / .46) ** 2, 0, 1) ** .62)
    return o


def vn(x, y, s): return fbm(x, y, 1.0, 40 + s, 3)


def ice(amount=.5, kind="front", seed=5, x0=.95, x1=6.72, over=0.0, cracked=0.0, sides=(-1, 1), skip=(), ride=0.0):
    """Ice on the wings. amount = thickness of the lumps at the front edge (metres / .3), over = how far it goes back over the wing (0..1)."""
    if amount <= .01: return
    M = ice_mat(); um = .50 + .42 * over; F_ = 3 if cracked > 0 else 1; u = np.concatenate([np.linspace(-um, -.14, 46 * F_), np.linspace(-.13, .13, 31 * F_), np.linspace(.14, .60, 26 * F_)])
    for s in sides:
        xs = np.linspace(x0, x1, 300 * F_); X, U = np.meshgrid(xs, u, indexing="ij"); n = fbm(X * 1.0 + 50 * s, U * 2.6, 1.25, seed, 4); n2 = np.abs(fbm(X + 9 * s, U * 2.2, 3.1, seed + 3, 3)); lump = np.clip(.62 + .85 * n + .55 * n2, .10, 2.0); q = np.where(U < 0, np.clip(1 - (np.abs(U) / um) ** 2.2, 0, 1), np.clip(1 - (U / .60) ** 2, 0, 1)) ** .7; edge = np.clip((x1 - X) / .25, 0, 1) ** .5 * np.clip((X - x0) / .2, 0, 1) ** .5; h = (.30 * amount * lump * (.42 + .58 * np.exp(-(U / .24) ** 2)) + .010) * q * edge - .010 + bulge(X, U, ride); P = wp(X, U, h); P[..., 2] -= np.where(U > .05, .0, 0); P[..., 0] *= s; drop = None
        if cracked > 0: w1, w2 = .55 * vn(X * 2.1, U * 3, seed), .55 * vn(X * 3.3, U * 5, seed + 2); c = (np.abs(np.sin(X * 2.9 + 2.2 * w1 + 1.1 * np.sin(U * 9 + X))) < cracked * .13) | (np.abs(np.sin(U * 9.5 + 2.6 * w2 + .9 * X)) < cracked * .11); drop = c[:-1, :-1]
        for a, b in skip: d2 = (X[:-1, :-1] > a) & (X[:-1, :-1] < b); drop = d2 if drop is None else drop | d2
        grid("ice", P, M, flip=(s > 0), drop=drop)
        # icicles below the front edge
        r = random.Random(seed + s)
        if amount > .35:
            for i in range(int(30 * amount)): x = r.uniform(x0 + .2, x1 - .3); L = r.uniform(.10, .34) * amount; p = wp(x, .22, .10 * amount) * [s, 1, 1]; cyl(.035 * (1 + amount), L, (p[0], p[1], p[2] - L / 2), (180, 0, 0), M, n=9, r2=.003)


def engine(M, s, blades=True, ice_=0.0, rot=0.0):
    ys = np.array([2.12, 2.10, 2.0, 1.75, 1.3, .6, -.3, -1.0, -1.45]); rs = np.array([.20, .30, .36, .41, .44, .43, .36, .22, .05]); C = curve_pts(np.stack([ys, rs, 0 * ys], 1), 5); t = np.linspace(0, 2 * PI, 44, endpoint=False); z0 = zw(ENG) + .02; R = np.array([np.stack([s * ENG + r * np.cos(t), np.full(44, y), z0 + r * 1.05 * np.sin(t)], 1) for y, r, _ in C]); ym = (R[:-1, :, 1] + R[1:, :, 1]) / 2; grid("nac", R, [M["a"], M["b"]], closed=True, mi=np.where(ym > 1.62, 1, 0)); cyl(.19, .05, (s * ENG, 2.11, z0), (90, 0, 0), M["dark"], n=30)
    for a in (-1, 1): tube([(s * ENG + a * .40, y, z0 - .10 - .05 * (1.3 - y)) for y in np.linspace(1.4, .9, 6)], .05, M["steel"], res=5)
    ys = np.linspace(0, 1, 14); R = np.array([np.stack([s * ENG + .20 * math.sqrt(1 - q ** 2.2) * np.cos(t) + 0, np.full(44, 2.14 + .40 * q), z0 + .20 * math.sqrt(1 - q ** 2.2) * np.sin(t)], 1) for q in ys]); grid("spin", R, M["chrome"], closed=True)
    if blades:
        for k in range(4):
            a = rot + k * PI / 2 + .35 * s; d = np.array([math.cos(a), 0, math.sin(a)]); w = np.array([-math.sin(a), 0, math.cos(a)]); Q = []
            for v, wd, tw in ((.16, .07, .9), (.35, .11, .8), (.6, .135, .6), (.85, .125, .45), (1.0, .09, .35), (1.06, .02, .3)): c = np.array([s * ENG, 2.24, z0]) + d * v; f = w * math.cos(tw) + np.array([0, 1, 0]) * math.sin(tw); b = np.cross(d, f); Q.append([c + f * wd * math.cos(p) + b * .018 * math.sin(p) for p in np.linspace(0, 2 * PI, 12, endpoint=False)])
            Q = np.array(Q); grid("blade", Q, [M["blade"], M["yel"]], closed=True, mi=np.repeat(np.array([0, 0, 0, 1, 1])[:, None], 12, 1), flip=True)


def tail(M, kind):
    def fin(P0, P1, c0, c1, t, mat, ax):                                  # lofted flat wing from P0 to P1 (front edges)
        u = np.linspace(-1, 1, 40); R = []
        for k in np.linspace(0, 1, 16): e = math.sqrt(max(.02, 1 - max(0, (k - .82) / .18) ** 2.4)); p = np.array(P0) + (np.array(P1) - P0) * k; c = (c0 + (c1 - c0) * k); off = c * (1 - e) * .5; c *= e; a = np.abs(u); h = np.sign(u) * half(a * a, t) * c; q = np.zeros((40, 3)); q[:, 1] = -a * a * c - off; q[:, ax] = h; R.append(p + q)
        R = np.array(R); grid("fin", R, [mat, M["b"]], mi=np.repeat((np.arange(15) >= 12).astype(int)[:, None], 39, 1)); R2 = R[:, ::-1]; grid("fin2", R2, [mat, M["b"]], mi=np.repeat((np.arange(15) >= 12).astype(int)[:, None], 39, 1)); [mesh("fc", r, [tuple(range(40)), tuple(range(40))[::-1]], M["b"]) for r in (R[-1],)]
    fin((0, -3.35, FZ + .55), (0, -4.75, FZ + 2.75), 2.1, 1.15, .11, M["a"], 0)
    for s in (-1, 1): fin((0, -4.15, FZ + .42), (s * 2.35, -4.60, FZ + .52), 1.35, .80, .12, M["w"], 2)
    for s in (-1, 1): mesh("logo", [(s * .112, -4.35 - s * .5, FZ + 1.30), (s * .112, -4.35 + s * .5, FZ + 1.30), (s * .082, -4.35 + s * .5, FZ + 2.30), (s * .082, -4.35 - s * .5, FZ + 2.30)], [(0, 1, 2, 3)], picture("w_" + kind, T10 + f"w_{kind}.png", .35, coat=.6, alpha=True), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def gears(M):
    for x, y, r in ((0, 3.35, .26), (-ENG, .25, .36), (ENG, .25, .36)):
        z = body_c(3.35) - .6 if x == 0 else zw(ENG) - .35; rod((x, y, z), (x, y, r), .055, M["steel"]); cyl(r, .20, (x, y, r), (0, 90, 0), M["rub"], n=36, bevel=.05, seg=3); cyl(r * .5, .215, (x, y, r), (0, 90, 0), M["cream"], n=28, bevel=.01)


def wrap(before, name="plane"):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    for o in bpy.data.objects:
        if o not in before and o is not e and o.parent is None: o.parent = e
    return e


def plane(kind="his", gear=False, infl=0.0, ice_=0.0, over=0.0, blades=True, cracked=0.0, rot=0.0, bodyice=0.0, ride=0.0):
    b = set(bpy.data.objects); M = mats(kind); body(M, kind); wing(M, kind); tail(M, kind)
    for s in (-1, 1): engine(M, s, blades, rot=rot)
    if gear: gears(M)
    if kind == "his": balloons(M, infl)
    ice(ice_, over=over, cracked=cracked, ride=ride * (infl if not isinstance(infl, (list, tuple)) else 0))
    if bodyice > 0: bice(bodyice)
    return wrap(b)


def bice(k, seed=8):
    """Ice on the nose, the back and the tail of the boss's plane."""
    M = ice_mat(); g = random.Random(seed)
    def lump(c, r, sc): o = ball(r, c, M, seg=26, scale=sc); d = bpy.data.textures.new("l", "CLOUDS"); d.noise_scale = .35; q = o.modifiers.new("d", "DISPLACE"); q.texture = d; q.strength = r * .9; q.mid_level = .5; return o
    lump((0, 4.35, body_c(4.3) + .05), .42 * (.6 + .5 * k), (1, .7, .9))
    for s in (-1, 1): lump((s * ENG, 2.05, zw(ENG) + .05), .44 * (.7 + .4 * k), (1, .55, 1.0)); lump((s * 2.0, -4.55, FZ + .52), .36 * (.6 + .5 * k), (1.3, .6, .55)); lump((s * 1.1, -4.3, FZ + .50), .34 * (.6 + .5 * k), (1.3, .7, .5))
    for i in range(6): y = 1.0 - i * .75; lump((g.uniform(-.2, .2), y, body_c(y) + body_r(y) * 1.0), .40 * (.6 + .6 * k) * g.uniform(.8, 1.2), (1.1, 1.3, .45))
    for v in (.35, .65, .95): lump((0, -3.4 - 1.4 * v, FZ + .6 + 2.2 * v), .34 * (.6 + .5 * k), (.6, .9, 1.0))
