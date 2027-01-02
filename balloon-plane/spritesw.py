"""Small things that fly about, rendered in 3D from many sides: spritesw.py <name> ...   -> spr/<name>_<i>.exr (see-through)
chunk0..2 pieces of ice that turn round (18 views each), big one large piece (30), fridge (32), sack, para (sack on a parachute), block0/block1 (the ice block: back, front), cup"""
import math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/wing"]
import plan
import planew as PW, landw as LW
from planew import *
OUT = "/home/claude/jet/wing/spr/"


def shell(seed, L=.75, th=.11, um=.42, x0=3.2, res=60):
    """A piece of ice that has the shape of the wing's front edge inside."""
    M = ice_mat(); n, m = res, res; xs = np.linspace(x0, x0 + L, n); u = np.linspace(-um * 1.15, um * .9, m); X, U = np.meshgrid(xs, u, indexing="ij"); k = fbm(X * 1.6, U * 4.0, 1.4, seed, 4); rx = np.abs(X - x0 - L / 2) / (L / 2); ru = np.abs(U + .05) / um; e = np.maximum(rx, ru) + .34 * fbm(X * 2, U * 5, 1.5, seed + 4, 3); ins = e < .92; t = np.clip((.92 - e) / .25, 0, 1) ** .5; h = (th * (.7 + .9 * k) + .02) * t + .004
    drop = ~ins[:-1, :-1]; a = grid("o", wp(X, U, np.maximum(h, .004)), M, drop=drop); b = grid("i", wp(X, U, 0.0), M, flip=True, drop=drop); c = np.array([x0 + L / 2, *wp(x0 + L / 2, 0.0)[1:]]) + [0, -.10, 0]; E = bpy.data.objects.new("piv", None); link(E)
    for o in (a, b): o.location = -c; o.parent = E
    return E


def fridge():
    w = surf("f_w", "#eef4f4", .18, coat=1.0, dirt=.02, var=.02); m = surf("f_m", "#7fd6c8", .18, coat=1.0, dirt=.02, var=.02); ch = surf("f_c", "#eef2f6", .1, metal=1.0, dirt=0, var=0); b0 = set(bpy.data.objects); box((.80, .72, 1.75), (0, 0, 0), mat=m, bevel=.12, seg=6); box((.76, .08, .48), (0, -.37, .56), mat=m, bevel=.06, seg=5); box((.76, .08, 1.10), (0, -.37, -.27), mat=m, bevel=.06, seg=5); [box((.05, .07, L), (-.28, -.45, z), mat=ch, bevel=.02) for z, L in ((.52, .26), (.02, .40))]; box((.34, .02, .09), (.10, -.415, .62), mat=ch, bevel=.01); [cyl(.05, .1, (x, y, -.92), mat=surf("f_d", "#222222", .7), n=14) for x in (-.3, .3) for y in (-.25, .25)]
    M = ice_mat(); g = np.random.default_rng(3); [ball(.10 + .08 * g.random(), (g.uniform(-.34, .34), g.uniform(-.3, .25), .88), M, seg=16, scale=(1.5, 1.4, .6)) for _ in range(14)]; [cyl(.03, q, (x, -.42, .32 - q / 2), (180, 0, 0), M, n=8, r2=.003) for x, q in zip(np.linspace(-.33, .33, 9), g.uniform(.06, .22, 9))]
    return wrap(b0, "fr")


def sack_(z=0.0):
    sk = surf("h_sack", "#c99a5e", .95, dirt=.25, var=.14, scale=1.2, bump="plaster_n", bstr=.8); rp = surf("s_rope", "#f0e2c0", .9, dirt=.1); b = curve_pts(np.array([(-.46, .10), (-.44, .30), (-.25, .40), (0, .40), (.25, .33), (.40, .17), (.47, .10), (.55, .20), (.60, .17)]), 6); t = np.linspace(0, 2 * math.pi, 48, endpoint=False); R = np.array([np.stack([r * np.cos(t) * (1 + .05 * np.sin(3 * t + 9 * h)), r * np.sin(t) * .82, np.full(48, z + h)], 1) for h, r in b]); grid("sack", R, sk, closed=True); mesh("sb", R[0], [tuple(range(48))[::-1]], sk); mesh("st", R[-1], [tuple(range(48))], sk); cyl(.125, .07, (0, 0, z + .47), mat=rp, n=20, bevel=.02)
    U = np.linspace(-.9, .9, 20); V = np.linspace(-.20, .22, 8); P = np.array([[(.415 * math.sin(a) * (1 - .55 * abs(v) ** 2), -.345 * math.cos(a) * (1 - .55 * abs(v) ** 2) - .01, z - .03 + v) for a in U] for v in V]); grid("lab", P, picture("w_sack", PW.T10 + "w_sack.png", .8, alpha=True), uv=np.array([[((a + .9) / 1.8, .5 + (v - .01) * 2.0) for a in U] for v in V]))


def para():
    sack_(0.0); a, b = surf("pa_r", "#e8212b", .7, dirt=.03, var=.03), surf("pa_w", "#fff3da", .7, dirt=.03, var=.03); n = 96; t = np.linspace(0, 2 * math.pi, n, endpoint=False); e = np.abs(np.sin(t * 4)); th = np.linspace(.02, 1.35, 22); R = np.array([np.stack([1.25 * math.sin(h) * (1 + .05 * e * (h / 1.35)) * np.cos(t), 1.25 * math.sin(h) * (1 + .05 * e * (h / 1.35)) * np.sin(t), 2.05 + .95 * math.cos(h) + .10 * e * (h / 1.35) ** 3 * -1 + .0 * t], 1) for h in th]); mi = np.repeat(((np.arange(n) // 12) % 2)[None], 21, 0); grid("chu", R, [a, b], closed=True, mi=mi, flip=True); R2 = R * [.985, .985, 1] - [0, 0, .015]; grid("chu2", R2, [a, b], closed=True, mi=mi)
    st = surf("s_rope", "#f0e2c0", .9); [rod(tuple(R[-1][int(k * n / 8)]), (0, 0, .52), .010, st, n=6) for k in range(8)]


def block(front):
    """A block of ice as large as the boss. front=False: the far walls and the cloudy inside; True: what lies in front of him."""
    m = bpy.data.materials.new("bl"); m.use_nodes = True; N = Nodes(m.node_tree); b = N.n["Principled BSDF"]; b.inputs["Roughness"].default_value = .10; b.inputs["Coat Weight"].default_value = 1.0; co = N.add("ShaderNodeTexCoord").outputs["Object"]; nz = N.add("ShaderNodeTexNoise"); N.link(co, nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 7.0; b.inputs["Base Color"].default_value = lin("#dff3ff" if front else "#a9dcf2"); b.inputs["Emission Color"].default_value = lin("#9fdcf6"); b.inputs["Emission Strength"].default_value = .12
    bp = N.add("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .03; N.link(nz.outputs[0], bp.inputs["Height"]); N.link(bp.outputs[0], b.inputs["Normal"])
    if front: fr = N.add("ShaderNodeLayerWeight"); fr.inputs[0].default_value = .35; N.link(N.math("ADD", N.math("MULTIPLY", N.ramp(nz.outputs[0], .52, .72), .42), N.math("ADD", .13, N.math("MULTIPLY", fr.outputs[1], .75)), clamp=True), b.inputs["Alpha"])
    o = box((1.05, .80, 1.75), (0, 0, 0), mat=m, bevel=.13, seg=6); d = bpy.data.textures.new("l", "CLOUDS"); d.noise_scale = .5; s = o.modifiers.new("s", "SUBSURF"); s.subdivision_type = "SIMPLE"; s.levels = s.render_levels = 4; q = o.modifiers.new("d", "DISPLACE"); q.texture = d; q.strength = .12; q.mid_level = .5
    M = ice_mat(); g = np.random.default_rng(4)
    if front: [cyl(.045, L, (x, -.36, -.78 - L / 2), (180, 0, 0), M, n=9, r2=.004) for x, L in zip(np.linspace(-.42, .42, 9), g.uniform(.10, .34, 9))]; [ball(.09 + .07 * g.random(), (g.uniform(-.45, .45), g.uniform(-.3, .2), .90), M, seg=16, scale=(1.5, 1.3, .6)) for _ in range(12)]


def rotm(ax, a): return Matrix.Rotation(a, 4, Vector(ax).normalized())


JOB = dict(chunk0=(18, 300, lambda: shell(5), .62), chunk1=(18, 300, lambda: shell(9, .55, .15, .36), .58), chunk2=(18, 300, lambda: shell(14, .95, .10, .46), .78), big=(30, 680, lambda: shell(5, .95, .13, .46, res=230), .74), fridge=(32, 520, fridge, 1.12), sack=(1, 420, lambda: sack_(0), .72), para=(1, 900, para, 1.95), block0=(1, 900, lambda: block(False), 1.22), block1=(1, 900, lambda: block(True), 1.22))
if __name__ == "__main__":
    for k in A[1:]:
        n, px, fn, half_ = JOB[k]; reset(); r = fn(); t0 = time.time(); world_gradient("#dfeaf8", "#b7cbe6", "#8ea6c6", 1.15); sun(Vector((.55, .60, -.72)), 3.0, "#fff2dc", 2.0)
        cz = 1.18 if k == "para" else 0.0; D = 9.0; lens = 18 * D / half_; cam = camera((0, -D, cz + (.9 if k not in ("para", "block0", "block1") else 0)), (0, 0, cz), lens)
        for i in range(n):
            p = f"{OUT}{k}_{i:02d}.exr"
            if os.path.exists(p): continue
            if r is not None and n > 1: u = i / n; r.matrix_world = (rotm((1, .35, .25), 2 * math.pi * u) @ rotm((0, 0, 1), .6)) if k.startswith("chunk") else (rotm((.5, .25, 1), -.9 + 1.9 * u) @ rotm((1, 0, 0), .5 + .9 * u)) if k == "big" else (rotm((0, 1, 0), -.5 + 3.6 * u) @ rotm((1, 0, 0), .35 - .7 * u) @ rotm((0, 0, 1), .5 + .5 * u))
            bpy.context.view_layer.update(); cycles(px, px, 18 if n > 1 else 28, bounces=5, diffuse=2, glossy=3, trans=3); bpy.context.scene.cycles.adaptive_threshold = .06; plate(p, transparent=True)
        print("SPR", k, n, round(time.time() - t0, 1), flush=True)
