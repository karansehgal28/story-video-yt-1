"""The two supercars, the fan, the wing and the wheels in Blender.   car3d.white(state) / car3d.red() return an empty that carries everything.
Front +y, wheels on z = 0.  state: whole | cut (half sawn) | hole | fan (duct and hub, blades drawn by the film) | blades (blades in 3D)."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/car", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import body as B

STEP = float(os.environ.get("STEP", ".0125"))
from fandim import FY, FZ, FR


# ------------------------------------------------------------------ materials
def _attr(N, name): a = N.add("ShaderNodeAttribute"); a.attribute_name = name; return a.outputs["Fac"]


def _edge(N, v, w=.0016, at=0.0): return N.ramp(v, at - w, at + w)


def skin(name, base, accent, inner="#23242a", see=.90, stripe=None, tint="#dfeef4"):
    """Car paint, windows, black trim, door lines: all from the signed distances stored on the mesh, so edges stay sharp."""
    if name in K._mat: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); N.n.clear(); co = N.add("ShaderNodeTexCoord").outputs["Object"]; xyz = N.add("ShaderNodeSeparateXYZ"); N.link(co, xyz.inputs[0]); X, Y, Z = xyz.outputs
    gls, trm, raw, pan = (_attr(N, k) for k in ("gls", "trm", "raw", "pan"))
    c = lin(base)
    if stripe:
        ax = N.math("ABSOLUTE", X)
        for x0, x1, col in stripe: c = N.mixc(N.math("MULTIPLY", _edge(N, ax, .001, x0), N.math("SUBTRACT", 1.0, _edge(N, ax, .001, x1))), c, lin(col))
    sill = N.math("MULTIPLY", N.math("SUBTRACT", 1.0, _edge(N, Z, .001, .232)), _edge(N, Z, .001, .206)); c = N.mixc(sill, c, lin(accent))
    g = N.tex("grunge", co, .5); c = N.mixc(N.math("MULTIPLY", g, .06), c, lin("#8a7a66"))
    line = N.math("SUBTRACT", 1.0, N.ramp(N.math("ABSOLUTE", pan), .0022, .0048)); c = N.mixc(N.math("MULTIPLY", line, .93), c, lin("#1a1b20"))
    blk = N.math("MAXIMUM", _edge(N, trm), _edge(N, gls, .0016, -.010)); c = N.mixc(blk, c, lin("#17181c")); rw = _edge(N, raw); c = N.mixc(rw, c, lin("#c9ccd2"))
    p = N.add("ShaderNodeBsdfPrincipled"); N.link(c, p.inputs["Base Color"]); N.link(N.math("ADD", N.math("MULTIPLY", blk, .18), .30), p.inputs["Roughness"]); N.link(N.math("SUBTRACT", 1.0, N.math("MULTIPLY", N.math("MAXIMUM", blk, rw), .75)), p.inputs["Coat Weight"]); p.inputs["Coat Roughness"].default_value = .03; p.inputs["Coat IOR"].default_value = 1.6; N.link(rw, p.inputs["Metallic"])
    nm = N.add("ShaderNodeNormalMap"); nm.inputs[0].default_value = .035; N.link(N.tex("orange", co, 2.0), nm.inputs[1]); N.link(nm.outputs[0], p.inputs["Normal"])
    # inside of the shell
    d = N.add("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = lin(inner); gm = N.add("ShaderNodeNewGeometry"); q = N.add("ShaderNodeMixShader"); N.link(gm.outputs["Backfacing"], q.inputs[0]); N.link(p.outputs[0], q.inputs[1]); N.link(d.outputs[0], q.inputs[2])
    # glass
    t = N.add("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = lin(tint, see); gl = N.add("ShaderNodeBsdfGlossy"); gl.inputs[0].default_value = (1, 1, 1, 1); gl.inputs[1].default_value = .02; fr = N.add("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.45
    gx = N.add("ShaderNodeMixShader"); N.link(N.math("MULTIPLY", N.math("ADD", N.math("MULTIPLY", fr.outputs[0], .9), .02), N.math("SUBTRACT", 1.0, gm.outputs["Backfacing"])), gx.inputs[0]); N.link(t.outputs[0], gx.inputs[1]); N.link(gl.outputs[0], gx.inputs[2])
    x = N.add("ShaderNodeMixShader"); N.link(_edge(N, gls), x.inputs[0]); N.link(q.outputs[0], x.inputs[1]); N.link(gx.outputs[0], x.inputs[2]); o = N.add("ShaderNodeOutputMaterial"); N.link(x.outputs[0], o.inputs[0]); K._mat[name] = m; return m


def mats():
    return dict(rub=surf("crub", "#1c1d20", .72, dirt=.25, dirt_col="#5a5048", var=.05), blk=surf("cblk", "#15161a", .35, coat=.4, dirt=.08, var=.04), carb=surf("ccarb", "#1b1c21", .28, coat=.8, dirt=.05, var=.05), steel=surf("csteel", "#dfe3e8", .18, metal=1.0, dirt=.05, var=.04), chrome=surf("cchr", "#f2f4f6", .06, metal=1.0, dirt=.0, var=.0),
                gold=surf("cgold", "#e0a24a", .20, metal=.95, dirt=.05, var=.04), dark=surf("cdark", "#3a3d45", .3, metal=.7, dirt=.05, var=.04), disc=surf("cdisc", "#b9bdc4", .28, metal=1.0, dirt=.15, var=.05), oran=surf("coran", "#ff7a1a", .22, coat=.8, dirt=.03, var=.03), blade=surf("cblade", "#ff7d1c", .24, metal=.35, coat=.9, dirt=.0, var=.02), redp=surf("credp", "#d8201a", .22, coat=1.0, dirt=.03, var=.03),
                leat=surf("cleat", "#c46a2c", .5, coat=.15, dirt=.12, var=.08, bump="orange", bstr=.12, bscale=3.0), leab=surf("cleab", "#2b2d34", .55, dirt=.1, var=.08, bump="orange", bstr=.12, bscale=3.0), carp=surf("ccarp", "#33363e", .95, dirt=.1, var=.1), white=surf("cwhite", "#f7f6f2", .25, coat=.9, dirt=.03, var=.02),
                lampw=glow("clampw", "#fff4de", 5.0), drl=glow("cdrl", "#ffffff", 9.0), lampr=glow("clampr", "#ff1a10", 4.5), brk=glow("cbrk", "#ff2414", 16.0), ambr=glow("cambr", "#ff9a1e", 3.0), scr=glow("cscr", "#8fe6ff", 1.6), glass=glassy("cglass"), lens=glassy("clens", .10), duct=surf("cduct", "#6b727d", .35, metal=.55, dirt=.1, var=.04))


def glassy(name, k=.05, tint="#dfeaf0"):
    if name in K._mat: return K._mat[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = Nodes(m.node_tree); N.n.clear(); t = N.add("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = lin(tint); g = N.add("ShaderNodeBsdfGlossy"); g.inputs[1].default_value = .02; f = N.add("ShaderNodeFresnel"); f.inputs[0].default_value = 1.45
    x = N.add("ShaderNodeMixShader"); N.link(N.math("ADD", N.math("MULTIPLY", f.outputs[0], .9), k), x.inputs[0]); N.link(t.outputs[0], x.inputs[1]); N.link(g.outputs[0], x.inputs[2]); o = N.add("ShaderNodeOutputMaterial"); N.link(x.outputs[0], o.inputs[0]); K._mat[name] = m; return m


# ------------------------------------------------------------------ pieces
def shell(d, mat, name="shell"):
    V, T, Nn = d["V"], d["T"], d["N"]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(T.size); me.loops.foreach_set("vertex_index", T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set("loop_start", np.arange(0, T.size, 3, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(T), bool))
    for k in ("gls", "trm", "raw", "pan"): a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", d[k])
    me.materials.append(mat); me.update(calc_edges=True); me.normals_split_custom_set(Nn[T.ravel()]); o = bpy.data.objects.new(name, me); return link(o)


def lathe(ctrl, mat, axis="x", n=72, per=1, name="lathe", smooth=35, th=(0, 2 * math.pi), closed=True, mats_=None, mi=None):
    """Revolve (a, r) points around an axis; a runs along it."""
    P = np.asarray(ctrl, float) if per == 1 else curve_pts(ctrl, per); t = np.linspace(*th, n, endpoint=not closed); R = np.zeros((len(P), n, 3)); k = "xyz".index(axis); u, v = [(1, 2), (2, 0), (0, 1)][k]
    for i, (a, r) in enumerate(P[:, :2]): R[i, :, k] = a; R[i, :, u] = r * np.cos(t); R[i, :, v] = r * np.sin(t)
    return rows_mesh(R, name, mats_ or [mat], mi, closed=closed, smooth=smooth, flip=True)


def wheel(M, r, w, side, style="w"):
    """Wheel with its middle at the origin, axle along x, outside toward side (+1 right)."""
    s = side; rr = r * .735; q = lambda a: a * s; lathe([(q(-w / 2 + .02), rr - .01), (q(-w / 2 + .004), rr + .02), (q(-w / 2), r - .075), (q(-w / 2 + .012), r - .03), (q(-w / 2 + .035), r - .006), (q(0), r), (q(w / 2 - .035), r - .006), (q(w / 2 - .012), r - .03), (q(w / 2 + .004), r - .075), (q(w / 2 - .004), rr + .02), (q(w / 2 - .02), rr - .01)], M["rub"], name="tire", smooth=50, n=96)
    for a in (-.30, -.10, .10, .30): cyl(r + .0012, .010, (a * w, 0, 0), (0, 90, 0), M["blk"], n=96)
    rim = M["gold"] if style == "w" else M["dark"]; lathe([(q(-w / 2 + .03), rr - .012), (q(-w / 2 + .03), rr - .04), (q(w / 2 - .06), rr - .05), (q(w / 2 - .022), rr - .022), (q(w / 2 - .008), rr - .004), (q(w / 2 - .012), rr + .008), (q(w / 2 - .024), rr + .008)], rim, name="rim", smooth=40, n=96)
    face = q(w / 2 - .045); hub = q(w / 2 - .075); n = 7 if style == "w" else 5
    for k in range(n):
        t = 2 * math.pi * k / n + .2
        for j in ((-1, 1) if style == "w" else (0,)):
            u = t + j * .17; a, b = (hub, .055 * math.cos(t), .055 * math.sin(t)), (face, (rr - .012) * math.cos(u), (rr - .012) * math.sin(u)); beam(a, b, .026 if style == "w" else .070, .030, rim, .006)
    lathe([(q(w / 2 - .13), .085), (q(w / 2 - .075), .080), (q(w / 2 - .050), .055), (q(w / 2 - .045), .0)], rim, n=32, name="hub"); cyl(.026, .02, (q(w / 2 - .045), 0, 0), (0, 90, 0), M["oran"] if style == "w" else M["steel"], n=20)
    cyl(rr * .80, .022, (q(.02), 0, 0), (0, 90, 0), M["disc"], n=64)


def caliper(M, r, side, style="w"):
    s = side; rr = r * .735
    for k in range(5): t = math.radians(150 + 14 * k); box((.075, .075, .085), (s * .035, rr * .70 * math.cos(t), rr * .70 * math.sin(t)), (math.degrees(t) - 90, 0, 0), M["oran"] if style == "w" else M["gold"], .012)


def seat(M, x, y, mat, s=1.0, z=.20):
    e = bpy.data.objects.new("seat", None); link(e); q = []
    q.append(box((.46 * s, .46, .13), (x, y, z + .065), (6, 0, 0), mat, .05, 4)); q.append(box((.46 * s, .13, .62), (x, y - .27, z + .39), (-14, 0, 0), mat, .05, 4))
    for i in (-1, 1): q.append(box((.09, .42, .16), (x + i * .215 * s, y - .01, z + .11), (6, 0, 0), M["leab"], .035, 3)); q.append(box((.09, .16, .46), (x + i * .215 * s, y - .235, z + .36), (-14, 0, 0), M["leab"], .035, 3))
    q.append(box((.25 * s, .09, .15), (x, y - .375, z + .775), (-10, 0, 0), M["leab"], .035, 3)); return q


def steering(M, x, y, z, r=.155, tilt=66):
    a = np.linspace(0, 2 * math.pi, 28, endpoint=False); c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); P = [(x + r * math.cos(t), y + r * .92 * math.sin(t) * c, z + r * .92 * math.sin(t) * s) for t in a]; tube(P, .017, M["leab"], cyclic=True, res=4, u=3)
    for t in (0, math.pi, -math.pi / 2): beam((x, y, z), (x + r * math.cos(t), y + r * .92 * math.sin(t) * c, z + r * .92 * math.sin(t) * s), .030, .012, M["steel"], .003)
    cyl(.045, .03, (x, y, z), (90 - tilt + 180, 0, 0), M["oran"], n=24); rod((x, y, z), (x, y + .30, z - .10), .02, M["blk"])


def interior(M, kind):
    w = kind == "w"; lea = M["leat"] if w else M["leab"]; box((1.50, 2.0, .05), (0, .05, .185), mat=M["carp"], bevel=0); box((1.34, .08, .80), (0, -.80, .56), (-12, 0, 0), M["leab"], .03)
    if w: seat(M, 0, .16, lea, 1.0, .20); seat(M, .43, -.32, lea, .82, .22); seat(M, -.43, -.32, lea, .82, .22); steering(M, 0, .60, .73)
    else: seat(M, -.33, -.02, lea, 1.0, .18); seat(M, .33, -.02, lea, 1.0, .18); steering(M, -.33, .42, .74); box((.15, 1.1, .30), (0, .0, .32), mat=M["leab"], bevel=.04)
    # dash: a soft roll across, a screen, two air outlets
    a = np.linspace(math.radians(-30), math.radians(170), 10); R = np.array([[(x, .95 + (.23 if w else .20) * math.cos(t) - .02 * x * x, (.64 if w else .64) + .17 * math.sin(t) - .05 * x * x) for t in a] for x in np.linspace(-.74, .74, 15)]); rows_mesh(R, "dash", [M["leab"]], closed=False, smooth=60)
    x0 = 0 if w else -.33; box((.30, .02, .11), (x0, .735, .80 if w else .79), (-18, 0, 0), M["blk"], .012); box((.26, .006, .080), (x0, .722, .80 if w else .79), (-18, 0, 0), M["scr"], 0)


def lights(M, d, kind):
    """Eyes and tail lamps sit in the real surface: their places are read from the mesh."""
    V = d["V"]; N = d["N"]; w = kind == "w"
    def at(x, y): q = np.where((np.abs(V[:, 0] - x) < .05) & (np.abs(V[:, 1] - y) < .05) & (N[:, 2] > .15) & (V[:, 2] > .44))[0]; i = q[np.argmin((V[q, 0] - x) ** 2 + (V[q, 1] - y) ** 2)]; return Vector(V[i].tolist()), Vector(N[i].tolist())
    for s in (-1, 1):
        for k, (x, y, r) in enumerate(((.755, 1.86, .072), (.640, 1.985, .058)) if w else ((.760, 1.90, .060), (.655, 1.985, .052), (.545, 2.06, .046))):
            p, n = at(s * x, y); R = n.to_track_quat("Z", "Y").to_euler(); e = [math.degrees(a) for a in R]; cyl(r * 1.22, .018, p + n * .002, e, M["blk"], n=40, bevel=.004); cyl(r * .98, .010, p + n * .010, e, M["chrome"], n=40); cyl(r * .52, .008, p + n * .016, e, M["lampw"], n=32)
            a = np.linspace(0, 2 * math.pi, 40, endpoint=False); u = n.orthogonal().normalized(); v = n.cross(u); tube([p + n * .017 + (u * math.cos(t) + v * math.sin(t)) * r * .84 for t in a], .0065, M["drl"], cyclic=True, res=3, u=2); ball(r * 1.12, p - n * r * .35, M["lens"], seg=32, scale=None)
        T = B.Car(kind).tail
        for k, x in enumerate((.665, .54) if w else (.70, .57)):
            c = (s * x, T + .058, .665); lathe([(c[1] - .030, .056), (c[1] - .040, .050), (c[1] - .030, .040)], M["lampr"], "y", 40, name="tail").location = (c[0], 0, c[2]); cyl(.060, .03, (c[0], c[1] - .012, c[2]), (90, 0, 0), M["blk"], n=36); cyl(.026, .02, (c[0], c[1] - .034, c[2]), (90, 0, 0), M["lampr"], n=24)


def fan_ring(M, half=False):
    """The fan unit without its blades (half = only the part at x < 0, for the cut-open car): dark duct, polished lip, carbon flange with bolts and an orange line, guide vanes, spinner."""
    k = FR / .250; q = lambda P: [(y, r * k) for y, r in P]; o = dict(th=(math.pi, 2 * math.pi), closed=False) if half else {}; put = lambda P, m, name, n=128, **k_: setattr(lathe(q(P), m, "y", n, name=name, smooth=50, **k_), "location", (0, 0, FZ))
    put([(FY - .02, .2565), (FY - .120, .257), (FY - .160, .262), (FY - .184, .272), (FY - .192, .283), (FY - .184, .293), (FY - .160, .299), (FY - .120, .300), (FY - .02, .300)], M["chrome"], "lip", **o)
    put([(FY - .116, .299), (FY - .134, .301), (FY - .140, .306), (FY - .140, .328), (FY - .134, .334), (FY - .100, .336), (FY + .02, .336)], M["carb"], "flange", **o); put([(FY - .1385, .3075), (FY - .1435, .3085), (FY - .1435, .3125), (FY - .1385, .3135)], M["oran"], "line", **o)
    put([(-1.42, .235), (FY + .10, .254), (FY - .12, .2572)], M["duct"], "duct", **o); half or cyl(.24 * k, .01, (0, -1.44, FZ), (90, 0, 0), M["blk"], n=64)
    put([(FY + .10, .050), (FY + .05, .060), (FY - .045, .062), (FY - .075, .058)], M["oran"], "hub", 64); put([(FY - .073, .0585), (FY - .100, .051), (FY - .128, .036), (FY - .146, .018), (FY - .150, .0)], M["chrome"], "spinner", 64)
    for t in [math.radians(12 + 360 / 7 * i) for i in range(7)]:
        if half and math.cos(t) > .05: continue
        a, b = .055 * k, .252 * k; beam((a * math.cos(t), FY + .15, FZ + a * math.sin(t)), (b * math.cos(t), FY + .15, FZ + b * math.sin(t)), .055, .010, M["dark"], .003)
    for t in np.linspace(0, 2 * math.pi, 12, endpoint=False) + .13:
        if not (half and math.cos(t) > .02): cyl(.0062 * k, .012, (.3215 * k * math.cos(t), FY - .142, FZ + .3215 * k * math.sin(t)), (90, 0, 0), M["steel"], n=6)


def blades(M, rot=0.0, n=13, mat=None):
    """Slim swept blades, like a jet engine's."""
    e = bpy.data.objects.new("blades", None); link(e)
    for b in range(n):
        a0 = 2 * math.pi * b / n; R = []
        for i in range(14):
            t = i / 13; r = .056 / .250 * FR + (FR * .988 - .056 / .250 * FR) * t; tw = math.radians(30 + 34 * t); ch = (.066 + .052 * math.sin(math.pi * min(1, .12 + .80 * t)) - .012 * t ** 6) * FR / .250; row = []
            for q in range(9): s = q / 8 - .5; cam = .014 * FR / .250 * (1 - (2 * s) ** 2); u = s * ch; dx = u * math.sin(tw) + cam * math.cos(tw); dy = -u * math.cos(tw) + cam * math.sin(tw); an = a0 + dx / r + .10 * math.sin(math.pi * t) - .30 * t * t; row.append((r * math.cos(an), dy, r * math.sin(an)))
            R.append(row)
        o = rows_mesh(R, "blade", [mat or M["blade"]], closed=False, smooth=60); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .0055; s.offset = 0; bv = o.modifiers.new("b", "BEVEL"); bv.width = .0018; bv.segments = 2; o.parent = e
    e.location = (0, FY, FZ); e.rotation_euler = (0, math.radians(rot), 0); return e


def wing(M, mat=None, z=1.60, y=-1.98, span=2.36, tilt=9):
    """The giant wing: two planes, end plates, two swan necks."""
    e = bpy.data.objects.new("wing", None); link(e); q = []; mat = mat or M["carb"]
    def plane(ch, th, y0, z0, t):
        P = []; a = np.linspace(0, 2 * math.pi, 36, endpoint=False)
        for k in a: u = .5 + .5 * math.cos(k); yt = 5 * th * (.2969 * math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4); cam = -.32 * th * 4 * u * (1 - u); P.append((-(u - .35) * ch, cam + (yt if math.sin(k) >= 0 else -yt)))
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); R = [[(x, y0 + p[0] * c + p[1] * s, z0 - p[0] * s + p[1] * c) for p in P] for x in np.linspace(-span / 2, span / 2, 9)]; q.append(rows_mesh(R, "wing", [mat], smooth=60, flip=True))
    plane(.50, .050, 0, 0, tilt); plane(.20, .022, -.34, .115, tilt + 20)
    for s in (-1, 1):
        P = np.array([(-.52, -.10), (-.56, .20), (-.40, .29), (.05, .20), (.27, .08), (.27, -.16), (.05, -.24), (-.40, -.24)]); n = len(P); V = [(s * (span / 2 - .012), a, b) for a, b in P] + [(s * (span / 2 + .012), a, b) for a, b in P]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]; o = mesh("plate", V, F, M["redp"] if mat is not M["redp"] else M["blk"], smooth=30); q.append(o)
        w = [(s * .62, .16, .93 - z), (s * .62, .30, 1.20 - z), (s * .62, .26, .16), (s * .62, .10, .115), (s * .62, .02, .04)]; R = [[(p[0] + a * .013, p[1] + b * .060 * (1 - .35 * i / 4), p[2] + b * .03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i, p in enumerate(curve_pts(w, 5))]; q.append(rows_mesh(R, "neck", [M["steel"]], smooth=30))
    for o in q: o.parent = e
    e.location = (0, y, z); return e


def mirror(M, mat, kind):
    for s in (-1, 1):
        y, z, x = (.86, .93, .80) if kind == "w" else (.62, .93, .86); rod((s * (x - .08), y, z - .06), (s * (x + .16), y - .02, z + .04), .012, M["blk"]); box((.19, .10, .115), (s * (x + .23), y - .03, z + .07), (0, 0, -s * 8), mat, .04, 4); box((.155, .004, .085), (s * (x + .23), y - .083, z + .07), (0, 0, -s * 8), M["chrome"], .01)


def screen(M):
    """Low windscreen of the open car."""
    R = []
    for i in range(17):
        x = -.66 + 1.32 * i / 16; k = 1 - (x / .66) ** 2; R.append([(x * (1 - .14 * v), .98 - .16 * (x / .66) ** 2 * 1.2 - .46 * v, .80 + .02 * k + .40 * v) for v in np.linspace(0, 1, 5)])
    rows_mesh(R, "screen", [M["glass"]], closed=False, smooth=60); T = [r[-1] for r in R]; tube([R[0][0], *T, R[-1][0]], .015, M["blk"], res=3, u=3, smooth=False)


def number(M, txt, kind, col, bg):
    """Round race number on both doors and on the front lid, a hair above the paint."""
    import cv2
    p = f"{B.C4}tex/num_{kind}.png"
    if not os.path.exists(p):
        from PIL import Image, ImageDraw, ImageFont
        im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((6, 6, 506, 506), fill=bg); d.ellipse((24, 24, 488, 488), outline=col, width=10); f = ImageFont.truetype(font(), 300); b = d.textbbox((0, 0), txt, font=f); d.text((256 - (b[0] + b[2]) / 2, 256 - (b[1] + b[3]) / 2), txt, font=f, fill=col); im.save(p)
    return picture("num_" + kind, p, .3, coat=.8, alpha=True)


def font():
    for p in ("/home/claude/jet/fonts/Poppins-ExtraBold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p): return p
    import glob
    return glob.glob("/home/claude/jet/**/*.ttf", recursive=True)[0]


def decal(d, mat, c, r, side=None, off=.0025, turn=0.0):
    """Lays a round picture onto the body: a small patch of the mesh, copied and lifted."""
    V, T, N = d["V"], d["T"], d["N"]; k = 0 if side else 2
    m = (np.abs(V[:, 1] - c[1]) < r * 1.1) & (np.abs(V[:, 2 if side else 0] - c[2 if side else 0]) < r * 1.1) & ((V[:, 0] * side > .55) & (N[:, 0] * side > .25) if side else (N[:, 2] > .4) & (V[:, 2] > .5)); f = m[T].all(1); T2 = T[f]; u, inv = np.unique(T2, return_inverse=True); P = V[u] + N[u] * off; F = inv.reshape(T2.shape)
    if side: U = np.stack([(P[:, 1] - c[1]) * side, P[:, 2] - c[2]], 1)
    else: U = np.stack([-(P[:, 0] - c[0]), -(P[:, 1] - c[1])], 1)
    q = math.radians(turn); U = np.stack([U[:, 0] * math.cos(q) - U[:, 1] * math.sin(q), U[:, 0] * math.sin(q) + U[:, 1] * math.cos(q)], 1) / (2 * r) + .5
    me = bpy.data.meshes.new("decal"); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.uv_layers.new(name="UVMap").data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel()); me.materials.append(mat); me.update(calc_edges=True); me.normals_split_custom_set(N[u][F.ravel()]); o = bpy.data.objects.new("decal", me); o.visible_shadow = False; return link(o)


def _car(kind, d, mat, num=None, sink=0.0):
    """Body in one empty (so that it can sink), wheels beside it."""
    M = mats(); root = bpy.data.objects.new("car_" + kind, None); link(root); up = bpy.data.objects.new("body_" + kind, None); link(up); up.parent = root; before = set(bpy.data.objects)
    shell(d, mat); interior(M, kind); lights(M, d, kind); mirror(M, M["white"] if kind == "w" else M["redp"], kind)
    if num: nm = number(M, num, kind, "#15161a", "#ffffff" if kind == "r" else "#ffd23a"); [decal(d, nm, (0, .10, .545), .165, s) for s in (-1, 1)]; decal(d, nm, (0, 1.62, 0), .17, None)
    # exhausts, floor
    for s in (-1, 1):
        if kind == "w": cyl(.050, .16, (s * .475, B.Car("w").tail + .05, .415), (90, 0, 0), M["steel"], n=32); cyl(.040, .17, (s * .475, B.Car("w").tail + .045, .415), (90, 0, 0), M["blk"], n=32)
        else: cyl(.060, .16, (s * .13, B.Car("r").tail + .05, .52), (90, 0, 0), M["steel"], n=32); cyl(.048, .17, (s * .13, B.Car("r").tail + .045, .52), (90, 0, 0), M["blk"], n=32)
    for x in (-.45, -.15, .15, .45): box((.014, .50, .16), (x, B.Car(kind).tail + .20, .27), (-22, 0, 0), M["carb"], .003)
    if kind == "r": screen(M)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None: o.parent = up
    W = []
    for (y, r), w, x in ((B.FA, .27, .855), (B.RA, .34, .865)):
        for s in (-1, 1):
            before = set(bpy.data.objects); wheel(M, r, w, s, kind); e = bpy.data.objects.new("wheel", None); link(e); q = [o for o in bpy.data.objects if o not in before and o is not e]
            for o in q: o.parent = e
            e.location = (s * x, y, r); e.parent = root; W.append(e); before = set(bpy.data.objects); caliper(M, r, s, kind)
            for o in [o for o in bpy.data.objects if o not in before]: o.location = Vector(o.location) + Vector((s * x, y, r)); o.parent = root
    up.location.z = -sink; root["wheels"] = [e.name for e in W]; root["body"] = up.name; return root, up, W, M


def white(state="fan", num="50", sink=0.0, step=None):
    d = B.make("w", step or STEP, hole=int(state in ("hole", "fan", "blades")), slot=-.9 if state == "cut" else 0.0, tag=dict(whole="", cut="_cut").get(state, "_hole"))
    root, up, W, M = _car("w", d, skin("skin_w", "#f4f3ee", "#ff7a1a", stripe=((.235, .262, "#ff7a1a"),)), num, sink); before = set(bpy.data.objects)
    if state in ("fan", "blades"): fan_ring(M)
    if state == "hole": cyl(.29, .02, (0, -1.40, FZ), (90, 0, 0), M["blk"], n=48)
    b = blades(M) if state == "blades" else None
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.parent is None: o.parent = up
    return root


def red(num="1", sink=0.0, step=None, wing_=True):
    d = B.make("r", step or STEP); root, up, W, M = _car("r", d, skin("skin_r", "#d3170f", "#f4f3ee", stripe=((0.0, .085, "#f4f3ee"),)), num, sink)
    if wing_: wing(M, surf("wingy", "#ffb914", .26, coat=.8, dirt=.05, var=.03)).parent = up
    return root


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; reset(); W, H, spp = int(A[0]), int(A[1]), int(A[2]); t = time.time()
    world_gradient("#cfe3f2", "#7fb0dc", "#8a8378", .75); sun((-.5, -.35, -.75), 3.6, "#fff0d6", 1.2); box((60, 60, .1), (0, 0, -.05), mat=surf("fl", "#8d8f92", .45, dirt=.3, coat=.1), bevel=0)
    for a in A[3:]:
        k, st, vw = (a.split(":") + ["f34"])[:3]
        for o in [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "EMPTY") and o.name != "box"]: bpy.data.objects.remove(o, do_unlink=True)
        r = white(st) if k == "w" else red()
        V = dict(f34=((3.6, 4.6, 1.75), (0, .05, .62), 46), r34=((-3.3, -4.9, 1.9), (0, -.1, .68), 46), side=((6.6, 0, 1.1), (0, 0, .66), 50), back=((.5, -5.6, 1.35), (0, 0, .72), 48), tail=((.95, -4.6, 1.20), (0, -1.9, .66), 52), front=((.2, 6.2, 1.2), (0, 0, .66), 48), top=((1.2, 1.5, 6.5), (0, 0, .5), 42), cab=((1.0, 3.3, 1.75), (0, .1, .95), 60))[vw]
        cycles(W, H, spp, 6, 3, 4, 4); bpy.context.scene.cycles.adaptive_threshold = .06; cam = dict(loc=V[0], target=V[1], lens=V[2], roll=0); set_cam(cam); sc = bpy.context.scene; sc.render.image_settings.quality = 90; render(f"{B.C4}pv/car_{k}_{st}_{vw}.png"); print(a, "%.1fs" % (time.time() - t), flush=True); t = time.time()
