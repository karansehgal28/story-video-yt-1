"""Set: the little white harbour town with the canal.   build(quick) -> pick(variant), quality.
Variants (joined with '.'): bdown | bup (the boss's road, lying down or at the top; without one of them it is missing and comes as a moving layer) | edeck (the engineer's road in its place) | cut (the earth is sliced open at y = CUT) | model (table without its models is always there) | nochurch"""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR, town as TW, flora as FL, set_valley as SV
from land import grid, fbm, ss
from dims import *
T8 = "/home/claude/jet/bridge/tex/"
SUNL = Vector((-.44, .56, -.70)).normalized()                 # lights the houses on the left bank
SUNR = Vector((.50, .50, -.71)).normalized()                  # lights the right bank
SUNS = Vector((-.50, -.46, -.73)).normalized()                # for looks out to sea
BLUE, BLUD = "#1f63b8", "#174a90"


def mats():
    if "G" in TW._B and TW._B["G"]["wht"].name in bpy.data.materials: return TW._B["G"]
    M = TW.mats(); bl = surf("gblue", BLUE, .42, coat=.25, dirt=.10, var=.06); M["green"] = bl; M["red"] = surf("gblc", "#2a72c8", .8, dirt=.06, var=.05); M["cream"] = surf("gwhc", "#fbfbf6", .8, dirt=.05, var=.03)
    G = dict(M, wht=surf("gwht", "#fcf9f0", .86, dirt=.07, dirt_col="#a88a60", var=.035, scale=.35, bump="plaster_n", bstr=.22, bscale=.8, drips=.05), blu=bl, dome=surf("gdome", "#2468c0", .34, coat=.35, dirt=.08, var=.06), slab=TW.stones("g_slab", "#cfc4ae", "#efe6d2", "#a59a84", 2.6, .6, strength=.35), road=surf("g_road", "#8d8a86", .85, dirt=.25, var=.10, scale=.5, bump="concrete_n" if os.path.exists("/home/claude/jet/tex/concrete_n.png") else None, bstr=.3),
             quay=TW.stones("g_quay", "#b9a888", "#dccdaa", "#7c6c50", 3.4, .75, strength=.9), cap=surf("g_cap", "#e9e0cc", .7, dirt=.22, var=.08, scale=.5), sand=surf("g_sand", "#e8d9ae", .95, dirt=.10, dirt_col="#8a8a5a", var=.16, scale=.12, color2="#d8c690"), iron=M["iron"], redp=surf("g_redp", "#cf2b1c", .38, coat=.35, dirt=.14, var=.06, drips=.12), wp=surf("g_wp", "#f7f4ec", .4, coat=.3, dirt=.10, var=.03), steel=surf("g_steel", "#aab2ba", .35, metal=.9, dirt=.2), yel=surf("g_yel", "#ffc21c", .42, coat=.3, dirt=.12),
             earth=surf("g_earth", "#b88a52", .95, dirt=.3, dirt_col="#6a4a2a", var=.22, scale=.16, color2="#d8b070"), rock=surf("g_rock2", "#9a8f7a", .95, dirt=.3, var=.2, scale=.2), lred=glow("g_lred", "#ff2414", 9.0), dark=surf("g_dark", "#1b2028", .5, dirt=.1))
    TW._B["G"] = G; return G


def parapet(M, w, d, z, h=.55, t=.24, y0=0.0):
    for s in (-1, 1): box((t, d, h), (s * (w / 2 - t / 2), y0 + d / 2, z + h / 2), mat=M["wht"], bevel=.06, seg=3)
    for y in (y0 + t / 2, y0 + d - t / 2): box((w - 2 * t + .02, t - .006, h - .006), (0, y, z + h / 2), mat=M["wht"], bevel=.05, seg=3)


def dome(M, x, y, z, r, cross=True):
    cyl(r * 1.02, r * .55, (x, y, z + r * .27), mat=M["wht"], n=40, bevel=.05); t = np.linspace(0, 2 * math.pi, 40, endpoint=False); P = [(r * math.cos(a), r * math.sin(a) * 1.04) for a in np.linspace(0, math.pi / 2 - .02, 10)]; rows_mesh([[(x + q * math.cos(a), y + q * math.sin(a), z + r * .52 + h) for a in t] for q, h in P], "dome", [M["dome"]], smooth=60)
    if cross: q = z + r * 1.56; rod((x, y, q - .1), (x, y, q + r * .55), r * .045, M["wht"]); rod((x - r * .17, y, q + r * .33), (x + r * .17, y, q + r * .33), r * .045, M["wht"])


def ghouse(seed, w, d, floors, ground="door", top="flat"):
    """White house; front looks to -y, foot at y = 0."""
    k = ("gh", seed, w, d, floors, ground, top)
    if k in TW._B: return TW._B[k]
    M = mats(); W2 = dict(M, white=M["blu"]); r = random.Random(seed); FH = 3.15; H = FH * floors + .25; fl = ("#e2306a", "#d8201a", "#f05a9a")[seed % 3]
    with Bag("gh%d_%d" % (seed, floors), False) as b:
        box((w, d, H), (0, d / 2, H / 2), mat=M["wht"], bevel=.12, seg=3); box((w + .05, d + .05, .5), (0, d / 2, .22), mat=surf("gfoot", "#dfe6ee", .9, dirt=.25, var=.05), bevel=.03); parapet(M, w, d, H); n = max(2, int(w / 2.3)); bal = r.randrange(n)
        for f in range(floors):
            z = FH * f + 1.02
            for i in range(n):
                x = -w / 2 + w * (i + .5) / n
                if f == 0 and ground == "shop":
                    if i == 0: gw = w - 1.6; quad(gw, 2.2, (0, -.02, 1.4), (0, 0, 0), M["pane"]); [box((.12, .14, 2.45), (-gw / 2 + gw * q / 4, -.05, 1.3), mat=M["blu"], bevel=.01) for q in range(5)]; box((gw + .2, .16, .14), (0, -.06, 2.55), mat=M["blu"], bevel=.01); box((gw + .1, .12, .5), (0, -.04, .28), mat=M["blu"], bevel=.01)
                    continue
                if f == 0 and i == seed % n:
                    box((1.15, .10, 2.30), (x, -.02, 1.15), mat=M["blu"], bevel=.02); [box((.38, .05, .80), (x + s * .26, -.08, zz), mat=M["blu"], bevel=.02) for s in (-1, 1) for zz in (.62, 1.62)]; box((1.7, .8, .18), (x, -.35, .09), mat=M["wht"], bevel=.05, seg=3); ball(.04, (x + .1, -.14, 1.15), M["brass"], seg=12); continue
                if f and i == bal: TW.window(W2, x, z - .85, 1.0, 2.1, BLUE); TW.balcony(dict(M, iron=M["blu"]), x, z - .85, 2.0, .85, fl)
                else: TW.window(W2, x, z, .92, 1.25, BLUE, fl if r.random() < .5 else None)
        if top == "dome": dome(M, 0, d * .5, H, min(w, d) * .30)
        if top == "room": q = w * .5; box((q, d * .6, 2.7), (-w * .2, d * .6, H + 1.3), mat=M["wht"], bevel=.1, seg=3); TW.window(W2, -w * .2, H + .95, .8, 1.0, None); [setattr(o, "location", (o.location[0], o.location[1] + d * .3, o.location[2])) for o in list(b.c.objects)[-9:] if False]
        if top == "perg":
            for x in (-w * .36, 0, w * .36): [rod((x, y, H), (x, y, H + 2.3), .06, M["wht"]) for y in (.5, d * .55)]; box((.09, d * .62, .12), (x, d * .28, H + 2.3), mat=M["blu"], bevel=.01)
            [box((w * .84, .07, .08), (0, .3 + i * .5, H + 2.42), mat=M["blu"], bevel=.01) for i in range(int(d * .55 / .5))]; P = TW.plants()["bou"]; [TW.leafy(P[i % 2], (-w * .36 + i * w * .24, .4 + .3 * (i % 2), H + 2.35), (.9, .8, .55), 50 * i) for i in range(4)]
        cyl(.22, .9, (w * .32, d * .7, H + .45), mat=M["wht"], n=20, bevel=.05)
        if seed % 2: P = TW.plants()["bou"]; x = (-w / 2 + .5) * (1 if seed % 4 == 1 else -1); [TW.leafy(P[i % 2], (x + .15 * math.sin(3 * i), -.22, .7 + .62 * i), (.62 + .05 * i, .42, .6), 70 * i) for i in range(int(min(H, 5.6) / .62))]
    TW._B[k] = b; return b


def fwhite(k):
    """House on the hill, a few boxes."""
    if ("fw", k) in TW._B: return TW._B["fw", k]
    M = mats(); r = random.Random(k); w, d = 7.5, 6.5; pn = surf("gfp", "#24486e", .4, dirt=.1)
    with Bag("fw%d" % k, False) as b:
        h = (4.2, 6.6, 5.2)[k % 3]; box((w, d, h + 5), (0, d / 2, h / 2 - 2.5), mat=M["wht"], bevel=.1); parapet(M, w, d, h, .5, .25); box((w * .55, d * .7, h * .62 + 4), (w * .62, d * .45, h * .31 - 2), mat=M["wht"], bevel=.1)
        for z in np.arange(1.0, h - 1, 2.6):
            for i in range(3): x = -w / 2 + w * (i + .5) / 3; quad(.9, 1.25, (x, -.03, z + .6), (0, 0, 0), M["blu"] if (i + k + int(z)) % 3 == 0 else pn); [box((.34, .05, 1.25), (x + s * .64, -.04, z + .6), mat=M["blu"], bevel=0) for s in (-1, 1)]
            for s in (-1, 1): quad(.9, 1.2, (s * (w / 2 + .03), d / 2, z + .6), (0, 0, 90 * s), pn)
        if k % 4 == 1: dome(M, 0, d * .5, h, 1.9)
        if k % 4 == 3: box((w * .5, d * .5, 2.6), (-w * .2, d * .6, h + 1.3), mat=M["wht"], bevel=.1)
    TW._B["fw", k] = b; return b


def church():
    M = mats()
    with Bag("gchurch", False) as b:
        box((9, 15, 8.5), (0, 7.5, 4.25), mat=M["wht"], bevel=.15, seg=3); a = np.linspace(0, math.pi, 20); rows_mesh([[(4.5 * math.cos(t), y, 8.4 + 3.0 * math.sin(t)) for t in a] for y in (0, 15)], "vault", [M["wht"]], closed=False, smooth=60); [mesh("gab", [(4.5 * math.cos(t), y, 8.4 + 3.0 * math.sin(t)) for t in a], [tuple(range(20)) if y else tuple(range(19, -1, -1))], M["wht"]) for y in (0, 15)]
        dome(M, 0, 10.0, 10.4, 3.6); box((1.9, .12, 3.3), (0, -.03, 1.65), mat=M["blu"], bevel=.02); cyl(.95, .12, (0, -.03, 3.3), (90, 0, 0), M["blu"], n=32); cyl(.75, .08, (0, -.04, 7.3), (90, 0, 0), M["pane"], n=32); [quad(.9, 1.9, (s * 4.53, y, 5.2), (0, 0, 90 * s), M["pane"]) for s in (-1, 1) for y in (3, 7, 11)]
        x0 = 6.6; box((3.6, 3.6, 11), (x0, 2, 5.5), mat=M["wht"], bevel=.12, seg=3)
        for z, q in ((11, 3.4), (14.4, 2.9)):
            box((q + .5, q + .5, .35), (x0, 2, z + .12), mat=M["wht"], bevel=.06)
            for sx in (-1, 1):
                for sy in (-1, 1): box((.62, .62, 3.2), (x0 + sx * (q / 2 - .31), 2 + sy * (q / 2 - .31), z + 1.7), mat=M["wht"], bevel=.08)
            box((q, q, .6), (x0, 2, z + 3.1), mat=M["wht"], bevel=.08); cyl(.18, .6, (x0, 2, z + 2.35), mat=M["brass"], n=24, r2=.10); cyl(.62, .75, (x0, 2, z + 1.85), mat=M["brass"], n=28, r2=.30, bevel=.03)
        dome(M, x0, 2, 17.8, 1.45)
    return b


def ground(x, y):
    """Height of the land: flat town, hills behind it, yellow cliffs where the canal cuts through the land."""
    x, y = np.asarray(x, float), np.asarray(y, float); a = np.abs(x); n = fbm(x, y, .011, 5, 5); hill = 62 * ss(44, 210, a) ** 1.15 * (1 + .45 * n) * ss(SEAY - 5, 60, y); cl = (40 + 7 * n) * ss(118, 172, y) * ss(12.4 + 1.0 * n, 21 + 3 * n, a); return np.where(a < 12.45, -9.0, 1.90 + np.maximum(hill, cl) + .0 * n)


def cliff_mat():
    """Layered yellow rock, green on top."""
    return TW.rock_mat("g_cliff", "#ecd08c", "#c99a4e", "#8a9a4a")


def sky():
    SV.SUN = SUNL; p = SV.sky(T8 + "sky.hdr", seed=61); return SV.world_tex(p, 1.0)


def barrier(M, x, y0, y1, pivot):
    """Post of the gate with its lamps; the arm is a thing of its own (arm())."""
    py = y0 if pivot < 0 else y1; box((.34, .34, 1.05), (x, py + .25 * pivot, Q + .52), mat=M["yel"], bevel=.03)
    rod((x + .0, py + .7 * pivot, Q), (x, py + .7 * pivot, Q + 2.7), .05, M["iron"]); box((.30, .36, .80), (x, py + .7 * pivot, Q + 2.9), mat=M["dark"], bevel=.03)
    for s in (-1, 1): cyl(.12, .05, (x + s * .16, py + .7 * pivot, Q + 3.08), (0, 90, 0), M["iron"], n=24); cyl(.12, .05, (x + s * .16, py + .7 * pivot, Q + 2.74), (0, 90, 0), M["iron"], n=24)


def arm(M, x, y0, y1, pivot, up=0.0):
    """Red and white arm, origin at its hinge.  up = degrees it is raised."""
    py = y0 if pivot < 0 else y1; d = -pivot; L = abs(y1 - y0); n = 9; before = set(bpy.data.objects)
    for i in range(n): box((.07, L / n + .002, .15), (0, d * L * (i + .5) / n, 0), mat=M["redp"] if i % 2 == 0 else M["wp"], bevel=.004)
    box((.10, .5, .20), (0, -d * .12, 0), mat=M["steel"], bevel=.02); ball(.09, (0, d * L * .5, .16), M["lred"], seg=14)
    e = bpy.data.objects.new("garm", None); bpy.context.scene.collection.objects.link(e)
    for o in bpy.data.objects:
        if o not in before and o is not e and o.parent is None: o.parent = e
    e.location = (x, py, Q + 1.02); e.rotation_euler = (math.radians(up * d), 0, 0); return e


def hut(M):
    """Where the bridge is worked from."""
    x, y = 20.3, -6.7; box((2.9, 2.9, 2.8), (x, y, Q + 1.4), mat=M["wht"], bevel=.10, seg=3); box((3.3, 3.3, .20), (x, y, Q + 2.9), mat=M["blu"], bevel=.05)
    for rz, (dx, dy) in ((-90, (-1, 0)), (180, (0, 1)), (0, (0, -1))):
        c = (x + dx * 1.47, y + dy * 1.47, Q + 1.62); quad(1.7, 1.1, c, (0, 0, rz), M["pane"]); t = Vector((math.cos(math.radians(rz)), math.sin(math.radians(rz)), 0))
        for s in (-1, 1): box((.10 if dy else .08, .08 if dy else .10, 1.3), Vector(c) + t * s * .9, mat=M["blu"], bevel=.01); box((1.99 if dy else .096, .096 if dy else 1.99, .104), Vector(c) + Vector((0, 0, s * .6)), mat=M["blu"], bevel=.01)
    rod((x + 1.1, y + 1.1, Q + 3), (x + 1.1, y + 1.1, Q + 6.2), .04, M["wp"]); R = [[(x + 1.1 - 1.5 * u, y + 1.1 + .12 * math.sin(7 * u), Q + 6.1 - v + .04 * math.sin(5 * u)) for u in np.linspace(0, 1, 14)] for v in np.linspace(0, 1.0, 10)]; rows_mesh(R, "flag", [surf("gfl1", "#1f5fb4", .8, dirt=.03, var=.02), surf("gfl2", "#ffffff", .8, dirt=.03, var=.02)], lambda i, j: i % 2, closed=False, smooth=70)
    quad(1.5, .60, (x - .2, y - 1.52, Q + 2.52), (0, 0, 0), picture("g_bridge", T8 + "g_bridge.png", .4, coat=.3, alpha=True))
    # foot of the lever
    lx, ly, _ = LEV; box((.62, .62, .16), (lx, ly, Q + .08), mat=M["steel"], bevel=.03); box((.40, .30, .62), (lx, ly, Q + .44), mat=M["yel"], bevel=.05, seg=3); cyl(.17, .46, (lx, ly, Q + .70), (90, 0, 0), M["steel"], n=28, bevel=.02); tube([(lx + .2, ly, Q + .2), (lx + .9, ly - .3, Q + .06), (x - 1.3, y + .6, Q + .05), (x - 1.45, y + .6, Q + .5)], .035, M["dark"])


def towers(M):
    """The boss's lift towers, red steel, with their big wheels and weights."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = sx * TX, BB + sy * TY; h = TH; box((2.6, 2.6, 1.0), (x0 + sx * .7, y0, Q + .4), mat=M["cap"], bevel=.06)
            for a in (0, 1.5):
                for b_ in (-.75, .75): box((.26, .26, h), (x0 + sx * a, y0 + b_, Q + h / 2), mat=M["redp"], bevel=.03)
            k = int(h / 2.2)
            for i in range(k):
                z = Q + .9 + i * 2.2; s = 1 if i % 2 else -1
                for b_ in (-.75, .75): beam((x0, y0 + b_, z), (x0 + sx * 1.5, y0 + b_, z + 2.2), .10, .10, M["redp"]) if s > 0 else beam((x0 + sx * 1.5, y0 + b_, z), (x0, y0 + b_, z + 2.2), .10, .10, M["redp"]); box((1.5, .12, .14), (x0 + sx * .75, y0 + b_, z), mat=M["redp"], bevel=0)
                for a in (0, 1.5): beam((x0 + sx * a, y0 - .75 * s, z), (x0 + sx * a, y0 + .75 * s, z + 2.2), .10, .10, M["redp"]); box((.12, 1.5, .14), (x0 + sx * a, y0, z), mat=M["redp"], bevel=0)
            box((2.6, 2.4, .5), (x0 + sx * .75, y0, Q + h + .2), mat=M["wp"], bevel=.05); cyl(1.15, .32, (x0 + sx * .6, y0, Q + h + 1.5), (90, 0, 0), M["yel"], n=48, bevel=.04); cyl(.3, .5, (x0 + sx * .6, y0, Q + h + 1.5), (90, 0, 0), M["steel"], n=24); [rod((x0 + sx * .6 + 1.0 * math.cos(t), y0 - .18, Q + h + 1.5 + 1.0 * math.sin(t)), (x0 + sx * .6, y0 - .18, Q + h + 1.5), .06, M["dark"], n=8) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
        box((.5, 2 * TY + 1.5, .7), (sx * (TX + .75), BB, Q + TH - .5), mat=M["redp"], bevel=.04); box((.4, 2 * TY + 1.5, .5), (sx * (TX + .75), BB, Q + TH * .5), mat=M["redp"], bevel=.04)


def cliffs_and_hills(M, quick):
    xs = np.concatenate([np.linspace(-520, -130, 30), np.linspace(-125, -30, 50), np.linspace(-29, -12.45, 34)]); ys = np.concatenate([np.linspace(SEAY, 112, 70), np.linspace(114, 200, 80), np.linspace(204, 900, 60)])
    for s in (1, -1):
        X, Y = np.meshgrid(xs * s, ys); Z = ground(X, Y); Z[:, -1] = np.where(Y[:, -1] > 118, 1.0, 1.9); P = np.stack([X, Y, Z], -1)
        if quick is not None: n2 = fbm(X, Y * .4 + Z * 2.2, .09, 8, 4); P[..., 0] += s * n2 * 1.6 * ss(4, 12, Z) * ss(118, 140, Y) * -1
        o = grid("land", P, cliff_mat(), flip=(s == -1))
    # the sides of the cut go down into the water
    for s in (-1, 1): mesh("foot", [(s * 12.45, 118, 2.5), (s * 12.45, 900, 2.5), (s * 12.0, 900, BED), (s * 12.0, 118, BED)], [(0, 1, 2, 3), (3, 2, 1, 0)], cliff_mat())


def lit(m, k):
    """A material that shines a little in its own colour (the sliced earth lies in the shade of what the camera cuts away)."""
    t = m.node_tree; p = [n for n in t.nodes if n.type == "BSDF_PRINCIPLED"][0]; b = p.inputs["Base Color"]; e = p.inputs["Emission Color"]
    if b.links: t.links.new(b.links[0].from_socket, e)
    else: e.default_value = b.default_value
    p.inputs["Emission Strength"].default_value = k


def build(quick=False):
    M = mats(); G = {}; r = random.Random(7); g = np.random.default_rng(4); P = TW.plants()
    cliffs_and_hills(M, quick)
    # bottom of the canal and of the sea
    X, Y = np.meshgrid(np.concatenate([np.linspace(-2500, -60, 20), np.linspace(-50, 50, 80), np.linspace(60, 2500, 20)]), np.concatenate([np.linspace(-6000, -300, 20), np.linspace(-290, SEAY, 60), np.linspace(SEAY + 1, 200, 200)])); deep = np.maximum(0, SEAY - 6 - Y) * .055; grid("bed", np.stack([X, Y, BED - np.minimum(deep, 16) + .16 * np.sin(1.1 * Y + .5 * np.sin(.7 * X)) + .55 * fbm(X, Y, .08, 3, 4) * (np.abs(Y) > 6)], -1), M["sand"])
    for i in range(26): x, y = r.uniform(-11, 11), r.uniform(-50, 110); ball(r.uniform(.3, .8), (x, y, BED + .1), M["rock"], seg=10, scale=(1, 1.3, .6)) if abs(y) > 7 else None
    for i in range(0 if quick else 60): x = r.choice((-1, 1)) * r.uniform(7, 11.5); y = r.uniform(-50, 60); (TW.leafy(P["grass"][i % 2], (x, y, BED), r.uniform(1.6, 3.2), 50 * i) if abs(y) > 6.5 else None)
    # quays: walls, edge stones, paving, roads
    for s in (-1, 1):
        box((1.0, 118 - SEAY, 11.2), (s * (CW + .5), (118 + SEAY) / 2, Q - 5.65), mat=M["quay"], bevel=0); [box((1.1, 2.45, .26), (s * (CW + .53), y, Q - .05), mat=M["cap"], bevel=.035) for y in np.arange(SEAY + 2.30, 118, 2.5)]
        box((240, 1.0, 11), (s * (CW + 120), SEAY + .5, Q - 5.55), mat=M["quay"], bevel=0); [box((2.45, 1.1, .262), (s * (CW + 1.2 + i * 2.5), SEAY + .5, Q - .05), mat=M["cap"], bevel=.035) for i in range(40)]
        box((34, 118 - SEAY, .3), (s * (CW + 18), (118 + SEAY) / 2, Q - .14), mat=M["slab"], bevel=0)
        for y in (EB, BB): box((40, 7.0, .32), (s * (CW + 20.2), y, Q - .135), mat=M["road"], bevel=0); [box((2.0, .16, .005), (s * (CW + 2.2 + 4 * i), y, Q + .028), mat=M["wp"], bevel=0) for i in range(9)]; [box((40, .22, .14), (s * (CW + 20.2), y + q * 3.6, Q + .05), mat=M["cap"], bevel=.03) for q in (-1, 1)]
        for y in np.arange(SEAY + 4, 116, 8.5):
            if min(abs(y - EB), abs(y - BB)) > 7: cyl(.17, .5, (s * (CW + .75), y, Q + .22), mat=M["iron"], n=20, bevel=.03); cyl(.25, .10, (s * (CW + .75), y, Q + .46), mat=M["iron"], n=20, bevel=.03)
            if min(abs(y - 4 - EB), abs(y - 4 - BB)) > 7: tube([(s * (CW - .05) + 0, y + 4 + .34 * math.cos(t), .9 + .34 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], .09, M["dark"], cyclic=True, res=4)
        for y in (-6.3, 6.3): box((.5, .5, 11.3), (s * (CW + .1), y, Q - 5.5), mat=M["steel"], bevel=.04); box((.62, .62, .22), (s * (CW + .1), y, Q + .22), mat=M["yel"], bevel=.05)
        box((1.2, 2 * EH + .4, .5), (s * (CW - .55), EB, BED + .0), mat=M["cap"], bevel=.05)
    # first row of houses, both banks: y, w, d, floors, ground, top
    ROW = [(-47.5, 8.6, 8, 2, "door", "flat"), (-38.0, 8.0, 8.5, 1, "door", "dome"), (-25.5, 11.5, 8, 2, "shop", "perg"), (-13.2, 9.0, 8, 3, "door", "flat"), (12.0, 9.2, 8, 2, "shop", "dome"), (22.0, 8.4, 9, 3, "door", "perg"), (31.6, 8.6, 8, 2, "door", "flat"), (41.0, 8.4, 8, 1, "door", "dome"), (50.4, 8.8, 8, 3, "door", "flat"), (60.0, 8.6, 8, 2, "door", "perg"), (70.0, 9, 8, 2, "shop", "flat"), (104.0, 9, 8, 2, "door", "dome"), (113.6, 8.6, 8, 2, "door", "flat")]
    for i, (y, w, d, fl, gr, tp) in enumerate(ROW):
        if not (-34 < y - 76 < 12 and False) and not 62 < y < 84: ghouse(10 + i, w, d, fl, gr, tp).put((-22.0, y, Q), (0, 0, 90))
        j = len(ROW) - 1 - i; y2, w2, d2, f2, g2, t2 = ROW[i]; ghouse(40 + i, w2, d2, (2, 1, 3, 2, 3, 2)[i % 6], ("door", "door", "shop")[i % 3], ("dome", "flat", "perg", "flat", "flat", "dome")[i % 6]).put((23.5, y2 if y2 > -20 or y2 < -34 else y2 - .4, Q), (0, 0, -90))
    church().put((CHURCH[0], CHURCH[1], Q), (0, 0, 62), 1.25)
    for x, y in ((-28, 70), (-27.4, 88), (-43, 90), (-45, 70)): TW.leafy(P["cyp"][0], (x, y, Q), r.uniform(.95, 1.25), 50 * x)
    # white houses up the hills
    done = []
    for _ in range(9000):
        if len(done) >= (50 if quick else 190): break
        s = r.choice((-1, 1)); x, y = s * r.uniform(40, 175), r.uniform(SEAY + 8, 330)
        if y > 135 and abs(x) < 48: continue
        if any((x - a) ** 2 + (y - b) ** 2 < 10.0 ** 2 for a, b in done) or (abs(x + 33) < 16 and abs(y - 80) < 18): continue
        if r.random() < ss(60, 190, abs(x)) * .75 + ss(90, 330, y) * .5: continue
        done.append((x, y)); fwhite(r.randrange(12)).put((x, y, float(ground(x, y)) - .2), (0, 0, -90 * np.sign(x) * (1 if r.random() < .75 else 0) + r.uniform(-14, 14)), r.uniform(.9, 1.1))
    n = 60 if quick else 520; x = g.uniform(30, 260, n * 3) * g.choice([-1, 1], n * 3); y = g.uniform(SEAY + 6, 420, n * 3); q = [i for i in range(len(x)) if all((x[i] - a) ** 2 + (y[i] - b) ** 2 > 34 for a, b in done) and not (y[i] > 110 and abs(x[i]) < 27) and not (y[i] < 118 and abs(x[i]) < 47)][:n]; x, y = x[q], y[q]; k = g.integers(5, size=len(x))
    for i, me in enumerate((P["cyp"][0], P["pine"][1], P["tree"][1], P["tree"][0], P["mac"][1])): FL.scatter("ht%d" % i, me, np.stack([x, y, ground(x, y) - .3], 1)[k == i], g.uniform(.75, 1.3, (k == i).sum()), g.uniform(0, 6.28, (k == i).sum()))
    # the taverna on the left bank
    TW.awning(10.6, 4.4, 3.3, .7, (-21.95, -25.5, Q), (0, 0, 90), name="awt"); quad(3.4, .95, (-21.86, -25.5, Q + 4.6), (0, 0, 90), picture("g_tav", T8 + "g_tav.png", .4, coat=.3, alpha=True))
    for x, y, a in TABLES:
        TW.table().put((x, y, Q), (0, 0, 20 * a), 1.12); [TW.chair().put((x + .86 * math.cos(t), y + .86 * math.sin(t), Q), (0, 0, math.degrees(t) - 90), 1.1) for t in (a, a + 2.1, a + 4.2)]
    quad(2.6, .9, (23.38, 12.0, Q + 3.2), (0, 0, -90), picture("g_bak", T8 + "g_bak.png", .4, coat=.3, alpha=True)); TW.awning(7.6, 2.4, 2.95, .6, (23.45, 12.0, Q), (0, 0, -90), name="awb"); quad(2.2, .88, (-21.86, 12.0, Q + 3.2), (0, 0, 90), picture("g_fish", T8 + "g_fish.png", .4, coat=.3, alpha=True)); TW.awning(7.8, 2.2, 2.95, .6, (-21.95, 12.0, Q), (0, 0, 90), name="awf")
    hut(M); barrier(M, 14.2, -3.6, 3.6, -1); barrier(M, -14.2, -3.6, 3.6, 1); towers(M)
    rod((15.2, 5.6, Q), (15.2, 5.6, Q + 2.9), .05, M["iron"]); quad(.95, .95, (15.14, 5.6, Q + 3.0), (0, 0, -90), picture("g_stop", T8 + "g_stop.png", .35, coat=.4, alpha=True)); quad(.95, .95, (15.26, 5.6, Q + 3.0), (0, 0, 90), picture("g_stop", T8 + "g_stop.png", .35, coat=.4, alpha=True))
    for s in (-1, 1): quad(6.4, 1.03, (s * (TX + 2.35), BB - TY - 1.0, Q + 8.0), (0, 0, 0), picture("g_bboss", T8 + "g_bboss.png", .4, coat=.3, alpha=True)) if s > 0 else None
    # the drawing table with water painted on it
    x, y, _ = TAB; box((3.0, 1.5, .09), (x, y, Q + 1.0), mat=M["wood"], bevel=.02); [rod((x + a * 1.35, y + b * .6, Q), (x + a * 1.3, y + b * .55, Q + .97), .05, M["wood"]) for a in (-1, 1) for b in (-1, 1)]; quad(2.7, 1.25, (x, y, Q + 1.05), (-90, 0, 0), picture("g_plan", T8 + "g_plan.png", .6)) if False else mesh("sheet", [(x - 1.3, y - .62, Q + 1.05), (x + 1.3, y - .62, Q + 1.05), (x + 1.3, y + .62, Q + 1.05), (x - 1.3, y + .62, Q + 1.05)], [(0, 1, 2, 3)], picture("g_plan", T8 + "g_plan.png", .6), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # street things
    for s in (-1, 1):
        for y in (-44, -30 if s > 0 else -36, -12, 16, 30, 46, 62, 76, 104): TW.lamppost().put((s * 15.3, y, Q), (0, 0, 0 if s < 0 else 180), 1.25)
        for i, y in enumerate((-42, -33 if s > 0 else -12, 7.5, 18.0, 27.6, 36.0, 46, 55)): TW.pot_tree(("bou", "gin", "lemon")[i % 3], (s * (21.0 if s < 0 else 22.4), y, Q), 1.15)
        for y0, y1 in ((-44, -12 if s > 0 else -36), (16, 30), (30, 46), (46, 62)): TW.bunting((s * 15.3, y0, Q + 4.0), (s * 15.3, y1, Q + 4.0), .7, 16, (BLUE, "#ffffff", BLUE, "#ffffff"))
    for x, y, a, c, m in ((-10.3, -44, 3, "#d8402c", 1), (-10.4, -36, -2, "#ffffff", 0), (10.3, 24, 182, "#2f8f86", 0), (10.3, 33, 178, "#e8b030", 0), (-10.3, 30, 4, "#ffffff", 0), (-10.4, 40, -3, "#2468c0", 0), (-10.3, 52, 2, "#d8402c", 0), (10.3, 52, 180, "#ffffff", 0), (10.3, 62, 184, "#2468c0", 0), (26, -60, 80, "#d8402c", 0), (36, -61, 95, "#2468c0", 1), (-30, -61, 86, "#ffffff", 1)): TW.boat(c, m).put((x, y, .06), (1, -1, a))
    C = PR.crate(); [C.put((x, y, Q + z), (0, 0, a)) for x, y, z, a in ((14.9, -20.5, 0, 6), (14.95, -20.5, .6, -12), (15.9, -20.9, 0, 20), (-14.6, 9.6, 0, 40), (-14.6, 10.6, 0, 15))]
    # islands on the horizon
    for (x, y, w, h, sd) in ((-900, -2600, 1300, 150, 3), (1500, -3600, 1700, 230, 9), (300, -5200, 1500, 190, 5)):
        xx = np.linspace(-w / 2, w / 2, 90); yy = np.linspace(-.5, .5, 14); X, Y = np.meshgrid(xx, yy); e = np.cos(np.clip(2 * X / w, -1, 1) * math.pi / 2) ** .7 * np.cos(Y * math.pi); grid("isl", np.stack([x + X, y + Y * w * .4, -2 + h * e * (.65 + .6 * np.abs(fbm(X + sd * 99, Y * 300, .004, sd, 5)))], -1), cliff_mat())

    def add(key, fn): a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    import bridges as BR
    def at(e, z, y): e.location = (0, y, z)
    add("bdown", lambda: at(BR.boss(), Q, BB)); add("bup", lambda: at(BR.boss(), BUP, BB)); add("edeck", lambda: at(BR.his(), Q, EB)); add("elow", lambda: at(BR.his(), EDOWN, EB))
    add("shut", lambda: (arm(M, 14.2, -3.6, 3.6, -1), arm(M, -14.2, -3.6, 3.6, 1), [cyl(.118, .056, (x + s * .16, py, Q + 3.08), (0, 90, 0), M["lred"], n=24) for x, py in ((14.2, -4.3), (-14.2, 4.3)) for s in (-1, 1)])); add("shutl", lambda: arm(M, -14.2, -3.6, 3.6, 1)); add("open", lambda: (arm(M, 14.2, -3.6, 3.6, -1, 82), arm(M, -14.2, -3.6, 3.6, 1, 82)))

    add("fb", lambda: TW.boat("#d8402c", 0).put((-2.6, -82, .05), (0, 0, 25), 1.3))

    def park():
        import carb as CB; e = CB.car(False); e.location = PARK; e.rotation_euler = (0, 0, math.radians(90))
    add("pcar", park)

    def slice_():
        lit(M["earth"], .95); lit(M["rock"], .8); lit(M["sand"], .55) if False else None; e = M["earth"]; cw = surf("g_cutw", "#cdbd98", .9, dirt=.3, var=.12, scale=.6); lit(cw, .75)
        for s in (-1, 1): mesh("cutq", [(s * 12, CUT, Q - .28), (s * 80, CUT, Q - .28), (s * 80, CUT, -40), (s * 12, CUT, -40)], [(0, 1, 2, 3), (3, 2, 1, 0)], e); box((1.0, .05, 11.0), (s * 12.5, CUT - .03, Q - 5.5), mat=cw, bevel=0); box((68, .06, .34), (s * 46, CUT - .03, Q - .14), mat=M["cap"], bevel=0)
        mesh("cutb", [(-12, CUT, BED + .1), (12, CUT, BED + .1), (12, CUT, -40), (-12, CUT, -40)], [(0, 1, 2, 3), (3, 2, 1, 0)], e); box((24, .06, .5), (0, CUT - .03, BED - .05), mat=M["sand"], bevel=0); rr = random.Random(5); [ball(rr.uniform(.25, .9), (rr.choice((-1, 1)) * rr.uniform(0, 40), CUT, rr.uniform(-24, -10.5)), M["rock"], seg=12, scale=(1.3, .25, .8)) for _ in range(70)]; [ball(rr.uniform(.2, .6), (rr.choice((-1, 1)) * rr.uniform(14, 40), CUT, rr.uniform(-9, .6)), M["rock"], seg=12, scale=(1.3, .25, .8)) for _ in range(40)]
    add("cut", slice_)
    so = sun(SUNL, 5.0, "#ffeccc", .7); sky()

    def pick(v):
        v = (v or "").split(".")
        for k, o in G.items():
            for e in o: e.hide_render = k not in v
        pick.sun0 = tuple(SUNL)
    def aim_(d): so.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()
    pick.aim = aim_; pick.sun0 = tuple(SUNL); return pick, dict(bounces=5, diffuse=3, glossy=2, thr=.05, spp=13)


TABLES = ((-17.6, -29.6, .4), (-15.6, -27.2, 1.7), (-18.0, -25.0, .9), (-15.7, -22.9, 2.6), (-18.2, -20.6, 1.2))


def door(quick=False):
    """A blue doorway in a white wall; the sea shines behind it."""
    M = mats(); W2 = dict(M, white=M["blu"]); P = TW.plants(); w, h = 1.30, 2.62
    for s in (-1, 1): box((6.0, .55, 5.4), (s * (w / 2 + 3.0), 0, 2.7), mat=M["wht"], bevel=.06, seg=3)
    box((w + .5, .562, 5.4 - h), (0, 0, h + (5.4 - h) / 2), mat=M["wht"], bevel=.0)
    for s in (-1, 1): box((.20, .68, h + .1), (s * (w / 2 + .08), 0, h / 2), mat=M["blu"], bevel=.02); o = box((.07, w * .98, h - .06), (s * (w / 2 + .05), .80, h / 2), mat=M["blu"], bevel=.01); [box((.03, .38, .8), (s * (w / 2 + .01), .80 + q * .28, z), mat=M["blu"], bevel=.01) for q in (-1, 1) for z in (.65, 1.75)]
    box((w + .56, .70, .24), (0, 0, h + .12), mat=M["blu"], bevel=.02); box((40, 14, .2), (0, -6.5, -.1), mat=M["slab"], bevel=0); box((40, 9.0, .2), (0, 4.8, -.1), mat=M["slab"], bevel=0); box((w + .3, 1.0, .05), (0, 0, .02), mat=M["cap"], bevel=.02)
    for x in (-2.55, 2.55): TW.window(W2, x, 0, 0, 0, None) if False else None
    for s in (-1, 1): TW.pot_tree("gin" if s > 0 else "bou", (s * 1.55, -.72, 0), 1.0); [TW.leafy(P["bou"][i % 2], (s * (1.0 + .36 * i) , -.36, 3.35 + .22 * math.sin(2 * i) - .10 * i), (.62, .36, .55), 60 * i) for i in range(4)]
    [TW.leafy(P["bou"][i % 2], (-.8 + .5 * i, -.34, 3.55 + .08 * math.sin(3 * i)), (.55, .34, .5), 40 * i) for i in range(4)]
    for s in (-1, 1): box((18, .5, 1.0), (s * (9 + 1.6), 8.6, .5), mat=M["wht"], bevel=.1, seg=3)
    box((3.4, .5, 1.0), (0, 8.6, .5), mat=M["wht"], bevel=.1, seg=3); [TW.pot_tree("lemon", (x, 7.6, 0), 1.25) for x in (-2.6, 2.4)]
    X, Y = np.meshgrid(np.linspace(-900, 900, 30), np.linspace(20, 4000, 40)); grid("dsea", np.stack([X, Y, np.full_like(X, -14.0)], -1), TW.sea_mat("dsea", "#0c5a86", "#1a86b0", "#3fc0bf"), attrs=dict(near=np.zeros_like(X)))
    for i, (x, y, z) in enumerate(((-9, 30, -12), (2, 36, -14), (13, 33, -13), (-20, 44, -12), (24, 46, -11))): fwhite((1, 4, 5, 9, 2)[i]).put((x, y, z), (0, 0, 180), 1.3)
    so = sun((-.52, .60, -.62), 5.0, "#ffeccc", .7); sky(); area((0, -6, 6), (0, 0, 1.4), 5.0, 120, "#fff4e0")
    def pick(v): pass
    def aim_(d): so.rotation_euler = Vector(d).normalized().to_track_quat("-Z", "Y").to_euler()
    pick.aim = aim_; pick.sun0 = (-.52, .60, -.62); return pick, dict(bounces=6, diffuse=4, glossy=2, thr=.05, spp=14)
