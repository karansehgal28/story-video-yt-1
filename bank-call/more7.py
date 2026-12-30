"""The other places: hall (corridor to the secret room), cut (the bank cut open), cash (the mountain of money at night), gem (diamonds on velvet, the scale), port (airport), cabin (aeroplane), home, law, fbi, porch, mug, court, steps, page."""
import sys; sys.path.insert(0, "/home/claude/jet/bnk")
from props7 import *
import wire7 as WI


def noglo(a): a.visible_glossy = False; return a


# ------------------------------------------------------------------ corridor: 2.7 m wide, along y from -9 to 3; the door at the end
def hall(quick=False):
    m = M7(); G = {}; add = adder(G); w = 1.45; H = 2.75; cr = surf("hcream", "#efe3c8", .55, coat=.15, dirt=.10, var=.04); box((2 * w, 14, .1), (0, -3.0, -.05), mat=WI.lino("hlino", "#d8c8a6", "#3f7d78", .725, .10), bevel=0)
    st = pic("stripes", .5, coat=.2)
    for s in (-1, 1):
        o = quad(7.33, 2.75, (s * w, .6, H / 2), (0, 0, -90 * s), st); o2 = quad(7.33, 2.75, (s * w, -6.73, H / 2), (0, 0, -90 * s), st) 
        box((.03, 14, .14), (s * (w - .012), -3, .07), mat=m["dark"], bevel=.004)
        u = o2.data.uv_layers[0].data; [setattr(d, "uv", (.02 + .5 * d.uv[0], d.uv[1])) for d in u]
        if s > 0: u = o.data.uv_layers[0].data; [setattr(d, "uv", (1 - d.uv[0], d.uv[1])) for d in u]; u = o2.data.uv_layers[0].data; [setattr(d, "uv", (1 - d.uv[0], d.uv[1])) for d in u]
    box((2 * w, .1, H), (0, 3.05, H / 2), mat=cr, bevel=0); box((1.34, .12, 2.42), (0, 3.0, 1.21), mat=m["chr"], bevel=.01); box((1.16, .10, 2.30), (0, 2.96, 1.15), mat=m["org"], bevel=.01); quad(.92, .475, (0, 2.90, 1.68), (0, 0, 0), pic("s_wire", .4, emit=.25)); ball(.045, (.46, 2.86, 1.05), m["brass"], seg=20); [box((.16, .02, .30), (.46, 2.905, 1.05), mat=m["brass"], bevel=.004)]
    lm = glow("hred", "#ff4a2a", 5.0); cyl(.07, .10, (0, 2.90, 2.55), (90, 0, 0), lm, n=28, bevel=.02); point((0, 2.7, 2.5), 6, "#ff5a3a", .06)
    WI.ceiling(m, (0,), (-8.0, -5.6, -3.2, -.8, 1.6), H, (.9, .55), 24, "#fff0d6", -w, w, -10, 4); [rod((s * 1.25, -10, H - .12), (s * 1.25, 3, H - .12), .045, m["steel"] if s < 0 else m["org"], n=18) for s in (-1, 1)]
    [(box((.10, .94, 2.16), (s * (w - .0), y, 1.08), mat=m["chr"], bevel=.01), box((.12, .82, 2.08), (s * (w - .0), y, 1.04), mat=m[c], bevel=.01), ball(.035, (s * (w - .10), y - s * 0 - .32, 1.02), m["brass"], seg=16)) for s, y, c in ((-1, -.2, "teal"), (1, -.9, "mus"), (-1, -5.2, "mus"), (1, -5.9, "teal"))]
    # water cooler, plant, fire extinguisher
    cyl(.17, .85, (-1.16, -1.8, .43), mat=m["white"], n=36, bevel=.03); lathe([(.86, .05), (.90, .14), (1.25, .155), (1.32, .10), (1.33, 0)], surf("hwater", "#9fd8ea", .05, coat=1.0, dirt=0), "z", 40).location = (-1.16, -1.8, 0); TW.pot_tree("lemon", (1.12, -4.6, 0), .55) if False else None; cyl(.075, .42, (1.33, -2.4, 1.1), mat=m["red"], n=28, bevel=.02); cyl(.03, .08, (1.33, -2.4, 1.35), mat=m["blk"], n=16)
    noglo(area((0, -9.4, 1.9), (0, 0, 1.2), 2.0, 55, "#ffe2c0")); world_gradient("#fff0d6", "#fff0d6", "#c8a888", .25); return picker(G), dict(Q, bounces=6, diffuse=4)


# ------------------------------------------------------------------ the bank cut open like a cake: street on top (z = 0), the secret room deep below
CUTR = (-3.4, 3.4, -8.6, -5.4)                                               # the room: x0 x1 floor ceiling
def cut(quick=False):
    m = M7(); G = {}; r = random.Random(2); x0, x1, z0, z1 = CUTR; F = 0.0; D = 6.0; so_ = surf("ctsoil", "#7a4a34", .95, dirt=.35, var=.22, scale=.35, bump="plaster_n", bstr=1.0, bscale=.5); s2 = surf("ctsoil2", "#5a3428", .95, dirt=.35, var=.22, scale=.3, bump="plaster_n", bstr=1.0, bscale=.5); s3 = surf("ctsoil3", "#a0684a", .95, dirt=.3, var=.2, scale=.4, bump="plaster_n", bstr=1.0, bscale=.5); X0, X1, Zb = -11, 11, -24
    def block(xa, xb, za, zb, q): box((xb - xa, D, zb - za), ((xa + xb) / 2, F + D / 2, (za + zb) / 2), mat=q, bevel=.03)
    for za, zb, q in ((-1.6, -.25, s3), (-5.0, -1.6, so_), (-9.4, -5.0, s2), (Zb, -9.4, so_)):
        if zb <= z1 + .4 and za >= z0 - .8 or za < z1 + .4 and zb > z0 - .4: block(X0, x0 - .3, za, zb, q); block(x1 + .3, X1, za, zb, q); (block(x0 - .3, x1 + .3, z1 + .3, zb, q) if zb > z1 + .3 else None); (block(x0 - .3, x1 + .3, za, z0 - .3, q) if za < z0 - .3 else None)
        else: block(X0, X1, za, zb, q)
    for i in range(46):
        x, z = r.uniform(-10.5, 10.5), r.uniform(-13.5, -.6); s = r.uniform(.12, .42)
        if x0 - .8 < x < x1 + .8 and z0 - .8 < z < z1 + .8 or abs(x - 1.9) < .8 and z > z1: continue
        o = ball(s, (x, F - .02, z), surf("ctrock%d" % (i % 3), ("#b8a898", "#8a7a74", "#d0c0a8")[i % 3], .85, dirt=.3, var=.15), seg=10, scale=(1.3, .6, .8)); o.rotation_euler = (r.random(), r.random(), r.random())
    conc = surf("ctconc", "#b9b2a8", .8, dirt=.3, var=.08, bump="concrete_n", bstr=.2); box((x1 - x0 + .6, D, .3), ((x0 + x1) / 2, D / 2, z1 + .15), mat=conc, bevel=.02); box((x1 - x0 + .6, D, .3), ((x0 + x1) / 2, D / 2, z0 - .15), mat=conc, bevel=.02); [box((.3, D, z1 - z0), (x, D / 2, (z0 + z1) / 2), mat=conc, bevel=.02) for x in (x0 - .15, x1 + .15)]
    # the room
    wall = surf("w7wall", "#3f7d78", .62, dirt=.16, var=.06, scale=.25); box((x1 - x0, .1, z1 - z0), (0, 4.4, (z0 + z1) / 2), mat=wall, bevel=0); [box((.02, 4.4, z1 - z0), (x * 3.39, 2.2, (z0 + z1) / 2), mat=wall, bevel=0) for x in (-1, 1)]; box((x1 - x0, 4.4, .02), (0, 2.2, z0 + .01), mat=WI.lino(), bevel=0); mw = 5.4; box((mw + .2, .08, mw * 1280 / 2880 + .2), (0, 4.32, z0 + 1.85), mat=m["dgrey"], bevel=.03); quad(mw, mw * 1280 / 2880, (0, 4.27, z0 + 1.85), (0, 0, 0), pic("map", .25, emit=.6, coat=.4))
    [desk(m, 1.55, .80, "teal").put((x, y, z0), (0, 0, 180)) for x, y in ((-2.2, 1.7), (0, 1.7), (2.2, 1.7))]; [deskphone(m, c).put((x, 1.55, z0 + .768), (0, 0, 0), 1.3) for x, c in ((-2.2, "red"), (0, "cream"), (2.2, "mus"))]; [banker(m).put((x + .6, 1.75, z0 + .768)) for x in (-2.2, 0, 2.2)]; [noglo(area((x, 2.0, z1 - .05), (x, 2, z0), 1.2, 62, "#fff0d6")) for x in (-1.8, 1.8)]; [box((1.3, .5, .03), (x, 2.0, z1 - .02), mat=glow("cttube", "#fff3dc", 6.0), bevel=0) for x in (-1.8, 1.8)]; noglo(area((0, 3.6, z0 + 1.8), (0, 0, z0 + 1), 3.0, 34, "#62f0dc"))
    # lift shaft down to it
    lx = 2.6; box((1.5, .05, -z1 - .3), (lx, 1.2, z1 / 2), mat=surf("ctshaft", "#2a2428", .8, dirt=.2), bevel=0); [box((.12, 1.2, -z1 - .25), (lx + s * .75, .6, z1 / 2), mat=conc, bevel=.01) for s in (-1, 1)]; [box((1.35, 1.0, .08), (lx, .55, z), mat=m["steel"], bevel=.01) for z in np.arange(z1 + .9, -.4, .9)] if False else [rod((lx + s * .4, .5, z1), (lx + s * .4, .5, 0), .02, m["steel"]) for s in (-1, 1)]; box((1.2, .9, 1.7), (lx, .6, -2.6), mat=m["org"], bevel=.04); box((.9, .02, 1.2), (lx, .14, -2.55), mat=glow("ctlift", "#ffdf9a", 2.4), bevel=0); point((lx, -.3, -2.5), 20, "#ffcf80", .2)
    # pipes
    [rod((X0, .05, z), (x0 - .3 if z < z1 + 1 else 1.7, .05, z), q, mm, n=20) for z, q, mm in ((-3.2, .22, m["steel"]), (-3.75, .12, m["org"]))]; rod((3.6, .05, -4.2), (X1, .05, -4.2), .20, m["teal"], n=20)
    # up in the street
    walk = surf("s7walk", "#b9aca0", .70, dirt=.28, var=.08, scale=.5); box((X1 - X0, D, .25), (0, D / 2, -.125), mat=walk, bevel=.03); mar = surf("s7mar", "#e9dccb", .42, coat=.25, dirt=.16, var=.07, scale=.12); by = 3.2; [box((11 - .4 * i, 2.0 - .4 * i, .16), (0, by - .6 + .1 * i, .08 + .16 * i), mat=mar, bevel=.02) for i in range(3)]; box((10.4, 5, 6.0), (0, by + 3.4, 3.4), mat=mar, bevel=.05); box((11.0, 2.4, 1.5), (0, by + .8, 6.2), mat=mar, bevel=.06); box((11.5, 2.8, .32), (0, by + .8, 7.1), mat=mar, bevel=.08, seg=4); [cyl(.40, 4.9, (-4.6 + 9.2 * i / 5, by, 2.95), mat=mar, n=36, r2=.35) for i in range(6)]; quad(5.0, 1.45, (0, by - .43, 6.2), (0, 0, 0), pic("s_bank", .4, emit=2.0, alpha=True)); box((1.9, .1, 3.0), (0, by + .85, 2.0), mat=glow("s7door", "#ffcf86", 2.2), bevel=0); [box((1.2, .1, 2.2), (x, by + .85, 2.5), mat=glow("s7win", "#ffb866", 1.1), bevel=0) for x in (-3.7, -1.85, 1.85, 3.7)]
    import street7 as ST; None; [FO.put_palm(1 + i % 4, (x, y, 0), (s * .7, s * .7, s * 1.15), 77 * i) for i, (x, y, s) in enumerate(((-8.2, 1.6, .9), (8.6, 1.4, 1.0), (-10.2, 3.5, 1.1), (10.6, 3.8, .9)))]; [ST.tower(x, y, w, 12, h, k, "#a08a94", False) for x, y, w, h, k in ((-24, 60, 9, 17, 1), (26, 64, 9, 23, 2), (12, 90, 10, 24, 1), (-13, 90, 9, 20, 2), (44, 70, 14, 30, 1), (-42, 70, 14, 26, 2))]
    sunset(.95); sun(SUNS, 5.0, "#ffa050", .9); noglo(area((-5, -12, 4), (0, 0, -3), 7.0, 1500, "#ffdcc0")); noglo(area((8, -10, -8), (0, 0, -7), 5.0, 420, "#c8b8ff")); return picker(G, tuple(SUNS)), dict(Q, bounces=5)


# ------------------------------------------------------------------ the mountain of money, at night
def cash(quick=False):
    m = M7(); G = {}; g = FO.noise_bump(surf("chfl", "#2a2c3c", .16, coat=.5, dirt=.12, var=.10), ((9, .25, .006),)); box((160, 120, .2), (0, 30, -.1), mat=g, bevel=0)
    pile(m, 420 if quick else 2600, 3.0, 4.6, 3, (0, 2.6, 0)); cyl(2.55, 4.0, (0, 2.6, 1.9), mat=surf("chcore", "#7fa06a", .9, dirt=.3), n=40, r2=.25)
    import street7 as ST; [ST.tower(x, y, w, 12, h, k, "#3a3448", False) for x, y, w, h, k in ((-17, 40, 13, 38, 0), (0, 52, 14, 60, 1), (17, 44, 12, 30, 2), (-36, 50, 18, 56, 1), (36, 52, 18, 62, 0), (-62, 60, 22, 40, 2), (62, 60, 22, 44, 1))]; [FO.put_palm(1 + i % 4, (x, y, 0), (.8, .8, 1.35), 91 * i) for i, (x, y) in enumerate(((-7.5, 12), (8.4, 13), (-13, 16), (14, 18)))]
    world_gradient("#4a2f6e", "#0c1230", "#0c0c18", .55); noglo(area((-5.5, -5.5, 6.0), (0, 2.4, 1.8), 1.6, 900, "#fff2cc")); noglo(area((6.5, -2.5, 5.0), (0, 2.6, 2.2), 1.6, 420, "#9fc0ff")); noglo(area((0, 9.0, 7.0), (0, 2, 3), 3.0, 700, "#ffb05a")); noglo(area((0, -7, 2.2), (0, 1, 1.4), 2.6, 110, "#ffe0c0")); return picker(G), dict(Q, bounces=4, diffuse=2)


# ------------------------------------------------------------------ jeweller's table: velvet, loose stones, the old scale
GT = .80                                                                    # top of the table
PANL, PANR = (-.52, .0, 1.075), (.52, .0, 1.045)                              # the two pans of the scale
def gem(quick=False):
    m = M7(); G = {}; add = adder(G); vel = surf("gmvel", "#0c1030", .95, dirt=.04, var=.10, sheen=.35, spec=.1); gr = surf("gmwall", "#1f4a3c", .7, dirt=.12, var=.06); box((2.6, 1.3, .06), (0, .1, GT - .03), mat=m["dark"], bevel=.02, seg=3); box((8, .2, 4), (0, 2.6, 2.0), mat=gr, bevel=0); [box((.05, .06, 4), (x, 2.48, 2), mat=m["dark"], bevel=.01) for x in np.arange(-3.5, 3.6, 1.0)]; box((8, 6, .1), (0, 0, -.05), mat=m["dark"], bevel=0)
    # shelves with little drawers behind
    for k in range(8):
        for j in range(5): box((.40, .06, .20), (-1.62 + .465 * k, 2.38, .55 + .27 * j), mat=m["wood"], bevel=.012); ball(.017, (-1.62 + .465 * k, 2.33, .55 + .27 * j), m["brass"], seg=12)
    def cloth_():
        nx = 60; V = [[(-.62 + 1.24 * i / nx, -.42 + .84 * j / nx, GT + .012 + .005 * math.sin(9 * i / nx * 2 + 5 * j / nx) * math.sin(7 * j / nx) + (.012 if 0 else 0)) for i in range(nx + 1)] for j in range(nx + 1)]; rows_mesh(V, "cloth", [vel], closed=False, smooth=60)
    add("velvet", lambda: (cloth_(), heap(170 if quick else 520, .26, .075, 4, (.011, .021), (0.02, .02, GT + .014)), gems(60, lambda i, r: (r.gauss(0, .22), r.gauss(0, .16), GT + .022), (.010, .018), 9)))
    def scale():
        b = m["brass"]; lathe([(0, .24), (.02, .245), (.05, .17), (.075, .06), (.12, .038), (.62, .026), (.66, .042), (.70, .020), (.74, .0)], b, "z", 56).location = (0, .10, GT); z = GT + .665; dz = .015; beam((-.54, .10, z + dz), (.54, .10, z - dz), .030, .040, b, .010); ball(.040, (0, .10, z), b, seg=20); [ball(.026, (s * .54, .10, z - s * dz), b, seg=16) for s in (-1, 1)]
        for s, (px, py, pz) in ((-1, PANL), (1, PANR)):
            lathe([(-.045, 0), (-.043, .10), (-.020, .215), (.010, .245), (.016, .245), (-.010, .205), (-.032, .10), (-.034, 0)], b, "z", 56).location = (px, py + .10, pz)
            [rod((px + .235 * math.cos(q), py + .10 + .235 * math.sin(q), pz + .012), (s * .54, .10, z - s * dz), .0045, b, n=8) for q in (.5, 2.6, 4.7)]
        heap(120 if quick else 330, .185, .085, 6, (.012, .020), (PANL[0], PANL[1] + .10, PANL[2] - .030))
    add("scale", scale)
    def ty():
        with Bag("tyb") as q: tyre(m, .20, .13)
        for o in q.c.objects: o.location = Vector(o.location) + Vector((PANR[0], PANR[1] + .10, PANR[2] + .175))
    add("tyre", ty)
    world_gradient("#6a5a50", "#2a2438", "#1a1418", .35); noglo(area((-1.2, -1.0, 2.6), (0, 0, GT), .5, 60, "#fff4e0")); area((1.3, -.4, 2.0), (0, .1, GT), .3, 16, "#cfe0ff"); area((.2, 1.5, 2.3), (0, 0, GT), .5, 26, "#ffd8a0"); [area((x, y, 1.9), (0, 0, GT), .08, 8, "#ffffff") for x, y in ((-.5, -.7), (.6, -.9), (-.9, .5), (.9, .7), (0, .9), (.25, -.5))]; noglo(area((0, 1.4, 2.8), (0, 2.6, 1.2), 1.4, 60, "#ffcf90")); return picker(G), dict(Q, bounces=9, diffuse=3, glossy=5, trans=8, spp=22, thr=.04)


# ------------------------------------------------------------------ airport
BELT = (-.2, .62)                                                             # y of the belt's middle, its height
def port(quick=False):
    m = M7(); G = {}; add = adder(G); box((20, 16, .1), (0, 3, -.05), mat=surf("ptfl", "#d9cfbf", .12, coat=.6, dirt=.12, var=.05), bevel=0); [box((.012, 16, .004), (x, 3, 0), mat=m["grey"], bevel=0) for x in np.arange(-8, 9, 1.0)]; box((20, 16, .1), (0, 3, 4.6), mat=surf("ptcl", "#f0e6d2", .8, dirt=.04), bevel=0); [box((.5, 9, .04), (x, 3, 4.55), mat=glow("ptgl", "#fff2dc", 3.0), bevel=0) for x in (-2.6, .9, 4.2)]
    y, z = BELT; box((9, .86, .10), (0, y, z - .06), mat=surf("ptbelt", "#26262c", .7, dirt=.1), bevel=.03, seg=4); [box((9, .07, .22), (0, y + s * .47, z - .06), mat=m["chr"], bevel=.02, seg=3) for s in (-1, 1)]; box((9, .80, z - .2), (0, y, (z - .2) / 2), mat=m["org"], bevel=.02); [box((.012, .84, .004), (x, y, z - .008), mat=m["dgrey"], bevel=0) for x in np.arange(-4.4, 4.5, .28)]
    # the arch where the bags go in, big window, plane outside
    box((.5, 1.5, 1.9), (2.55, y, z + .55), mat=m["mus"], bevel=.06, seg=4); box((.52, .84, .86), (2.55, y, z + .40), mat=m["blk"], bevel=.03); [box((.012, .135, .80), (2.27, y - .34 + .137 * k, z + .39), (0, 4, 0), m["rub"], 0) for k in range(6)]
    for x in np.arange(-9, 10, 1.58): box((.12, .18, 4.6), (x, 8.0, 2.3), mat=m["chr"], bevel=.01)
    [box((20, .14, .10), (0, 8.0, q), mat=m["chr"], bevel=.01) for q in (.5, 3.6)]; box((20, .2, .5), (0, 8.0, .25), mat=m["org"], bevel=.01); quad(3.4, 1.02, (-1.1, 4.4, 3.75), (0, 0, 0), pic("s_gate", .4, emit=.9)); box((3.55, .14, 1.16), (-1.1, 4.49, 3.75), mat=m["blk"], bevel=.03); [rod((-1.1 + s * 1.4, 4.49, 4.3), (-1.1 + s * 1.4, 4.49, 4.6), .03, m["chr"]) for s in (-1, 1)]
    for i in range(4): x = -4.2 + .72 * i; box((.62, .58, .10), (x + 4.2, 6.6, .46), mat=m["mus"] if i % 2 else m["org"], bevel=.04, seg=4); box((.62, .10, .60), (x + 4.2, 6.92, .80), (-10, 0, 0), m["mus"] if i % 2 else m["org"], .04, 4)
    # plane: white hull along x with an orange stripe
    wh = surf("ptpl", "#f7f4ec", .25, coat=.8, dirt=.05); lathe([(-16, 0), (-15.6, .55), (-14.6, 1.15), (-12.5, 1.75), (-10, 1.95), (10, 1.95), (16, 1.2), (20, .3)], wh, "x", 72).location = (3, 26, 3.6); [lathe([(-13.5, 1.0), (10, 1.0)], m["org"], "x", 72).__setattr__("location", (3, 26, 3.6)) for _ in ()]; box((24, .06, .32), (3.4, 24.02, 3.25), mat=m["org"], bevel=0); box((24, .06, .12), (3.4, 24.01, 2.95), mat=m["mus"], bevel=0); [box((.30, .06, .42), (-6.5 + 1.0 * k, 24.03, 3.95), mat=m["pane"], bevel=.05) for k in range(20)]; box((3.4, .3, 6.2), (19.5, 26, 7.4), (0, 24, 0), m["org"], .1); box((5, 14, .3), (5, 17, 2.6), (0, 0, -14), wh, .1); cyl(.75, 3.2, (3.2, 19.5, 1.7), (0, 90, 0), wh, n=40, bevel=.1)
    quad(700, 180, (0, 330, 60), (0, 0, 0), pic("skyblue", 1, emit=1.0)); box((400, 300, .1), (0, 160, -.3), mat=surf("ptap", "#b8b4ac", .8, dirt=.2), bevel=0); [FO.put_palm(1 + i % 4, (x, y_, -.3), (1, 1, 1.4), 66 * i) for i, (x, y_) in enumerate(((-22, 60), (-14, 66), (14, 62), (26, 70), (-34, 64)))]
    def sc():
        with Bag("scb") as q: suitcase(m, .80, .54, .26)
        for o in q.c.objects: o.location = Vector(o.location) + Vector((.30, y - .02, z))
    add("case", sc)
    TW.SUN = Vector((-.45, .55, -.70)).normalized(); FO.sky(1.0); sun((-.50, -.52, -.62), 4.5, "#fff0d8", .8); noglo(area((-2.4, -5.0, 3.8), (0, 0, 1), 2.6, 230, "#fff0dc")); noglo(area((2.6, -3.0, 4.0), (0, .5, .8), 2.0, 110, "#e4f0ff")); [noglo(area((x, 2.5, 4.5), (x, 2.5, 0), 1.8, 60, "#fff4e4")) for x in (-3, 3)]; return picker(G), dict(Q, bounces=5)


# ------------------------------------------------------------------ in the plane
def cabin(quick=False):
    m = M7(); G = {}; pn = surf("cbpan", "#f3ead6", .45, coat=.25, dirt=.05, var=.03); box((6, 5, .1), (0, 1, -.05), mat=surf("cbfl", "#b5482a", .95, dirt=.08, var=.12), bevel=0)
    a = np.linspace(math.radians(-8), math.radians(112), 26); R_ = 1.75; prof = [(1.05, 1.92)] + [(1.05 + 1.0 * (math.cos(t) - 1), 1.94 + .55 * math.sin(t)) for t in a if t > .05]           # wall that bends over (y, z)
    xs = np.linspace(-3, 3, 2); rows_mesh([[(x, y, z) for x in xs] for y, z in [(1.05, -.02)] + prof], "cbw", [pn], closed=False, smooth=70, flip=True)
    sky_ = glow("cbsky", "#6fb8ee", 1.15); 
    for k in (-1, 0, 1, 2):
        x = -.20 + .78 * k; box((.50, .04, .64), (x, 1.035, 1.62), mat=pn, bevel=.018, seg=4); lathe([(-.03, .175), (-.03, .235), (.0, .245), (.02, .20)], m["white"], "y", 48, smooth=60).__setattr__("location", (x, 1.0, 1.64)); o = bpy.context.scene.collection.objects[-1]; o.scale = (.86, 1, 1.22); q = cyl(.20, .006, (x, .985, 1.64), (90, 0, 0), glow("cbs0", "#59b0f0", 1.3), n=48); q.scale = (.80, 1.12, 1)
        cl = glow("cbcl", "#ffffff", 1.7); [ball(.055 + .02 * ((j * 7 + k) % 3), (x - .10 + .07 * j, .980, 1.52 + .02 * ((j * 5 + k) % 3)), cl, seg=18, scale=(1.3, .06, .8)) for j in range(4)]
    box((6, .06, .10), (0, .98, .72), mat=m["org"], bevel=.01); box((6, .55, .42), (0, .72, 2.62), mat=pn, bevel=.10, seg=5); [box((.012, .02, .40), (x, .44, 2.62), mat=m["grey"], bevel=0) for x in (-1.2, 0, 1.2)]; box((6, .05, .05), (0, .50, 2.38), mat=glow("cbl", "#ffe2b0", 5.0), bevel=0)
    # two orange seats with a brown one behind
    def st_(mat, mat2):
        def go(): box((.62, .60, .20), (0, 0, .42), mat=mat, bevel=.07, seg=5); box((.62, .20, .86), (0, .30, .90), (-9, 0, 0), mat, .08, 5); box((.48, .06, .60), (0, .19, .86), (-9, 0, 0), mat2, .03, 4); box((.44, .16, .22), (0, .37, 1.38), (-9, 0, 0), m["white"], .06, 5); [box((.09, .56, .10), (s * .36, 0, .66), mat=m["dark"], bevel=.03, seg=4) for s in (-1, 1)]; [box((.07, .5, .5), (s * .36, 0, .40), mat=m["grey"], bevel=.02) for s in (-1, 1)]
        return go
    s0 = once("cbseat", st_(m["org"], m["mus"])); [s0.put((x, .25, 0)) for x in (-1.36, -.58, .20 + .0, .98)]
    with Bag("cbcase") as q: suitcase(m, .50, .40, .22)
    for o in q.c.objects: o.location = Vector(o.location) + Vector((.20, .06, .52))
    bl = surf("cbbelt", "#2b56b0", .6, dirt=.05); box((.54, .03, .055), (.20, -.075, .70), mat=bl, bevel=.006); box((.10, .04, .085), (.20, -.09, .70), mat=m["chr"], bevel=.012); [box((.03, .30, .055), (.20 + s * .285, .06, .66), (24, 0, 0), bl, .006) for s in (-1, 1)]
    world_gradient("#fff0d8", "#fff0d8", "#d8a888", .45); noglo(area((-1.0, -2.6, 2.4), (0, .3, 1.1), 1.6, 70, "#ffecd0")); noglo(area((1.6, -1.6, 1.8), (0, .3, 1.0), 1.0, 18, "#cfe6ff")); return picker(G), dict(Q, bounces=6, diffuse=4)


# ------------------------------------------------------------------ his living room, evening
def home(quick=False):
    m = M7(); G = {}; add = adder(G); pan = surf("hmpan", "#8a4f28", .38, coat=.35, dirt=.12, var=.20, bump="wood", bstr=.10); [box((.30, .05, 3.0), (-3.3 + .306 * k, 2.0, 1.5), mat=surf("hmpan%d" % (k % 3), ("#8a4f28", "#7c4522", "#985a30")[k % 3], .38, coat=.35, dirt=.12, var=.18, bump="wood", bstr=.10), bevel=.008) for k in range(24)]; box((9, 8, .1), (0, -1.8, 3.05), mat=surf("hmcl", "#e8dcc4", .9, dirt=.04), bevel=0); [box((.1, 7, 3.0), (s * 3.55, -1.4, 1.5), mat=m["mus"], bevel=0) for s in (-1, 1)]
    rug = FO.noise_bump(surf("hmrug", "#c8743c", 1.0, dirt=.05, var=.12, scale=.6, color2="#e2a050", spec=.1), ((60, 1.0, .03), (150, .8, .015))); box((9, 8, .1), (0, -1.8, -.05), mat=surf("hmfl", "#6a3a20", .35, coat=.4, dirt=.1), bevel=0); box((4.2, 3.2, .05), (0, -.7, .02), mat=rug, bevel=.02)
    br = surf("hmsofa", "#7a3a1c", .85, dirt=.05, var=.08, sheen=.4); box((1.96, .92, .30), (0, .85, .30), mat=br, bevel=.10, seg=5); [box((.92, .80, .20), (-.47 + .94 * k, .80, .52), mat=br, bevel=.08, seg=5) for k in range(2)]; [box((.92, .26, .60), (-.47 + .94 * k, 1.22, .84), (-10, 0, 0), br, .10, 5) for k in range(2)]; [box((.30, .95, .62), (s * 1.10, .85, .42), mat=br, bevel=.11, seg=5) for s in (-1, 1)]; box((.42, .16, .40), (-.72, 1.0, .80), (-14, 8, 6), m["mus"], .07, 5); box((.42, .16, .40), (.72, 1.0, .80), (-14, -10, -6), m["org"], .07, 5)
    # coffee table with the stones, lava lamp, sunburst clock, window with the city, record player
    cyl(.62, .05, (0, -.55, .42), mat=m["wood"], n=64, bevel=.015); [rod((.40 * math.cos(q), -.55 + .40 * math.sin(q), .40), (.52 * math.cos(q), -.55 + .52 * math.sin(q), .0), .025, m["dark"]) for q in np.arange(4) * 1.571 + .785]; add("dia", lambda: heap(130 if quick else 420, .24, .17, 5, (.016, .030), (0, -.55, .452)))
    cyl(.30, .04, (1.58, .9, .62), mat=m["wood"], n=48, bevel=.01); cyl(.03, .60, (1.58, .9, .30), mat=m["dark"], n=16); cyl(.20, .03, (1.58, .9, .02), mat=m["dark"], n=36); lathe([(0, .10), (.12, .06), (.14, .065)], m["brass"], "z", 36).location = (1.58, .9, .64); lathe([(.14, .065), (.24, .085), (.50, .045)], surf("hmlava", "#ff8a2a", .1, coat=1.0, dirt=0, emit="#ff6a1a", estr=2.2), "z", 36).location = (1.58, .9, .64); [ball(q, (1.58 + dx, .9 - .055, .64 + z), glow("hmblob", "#ffd23f", 4.0), seg=16) for q, dx, z in ((.035, .01, .22), (.024, -.015, .33), (.017, .01, .42))]; lathe([(.50, .046), (.60, .02), (.62, 0)], m["brass"], "z", 36).location = (1.58, .9, .64); point((1.58, .55, .98), 14, "#ff8a3a", .1)
    cz = (.86, 1.94, 2.02); cyl(.17, .05, cz, (90, 0, 0), m["brass"], n=40, bevel=.01); cyl(.145, .02, (cz[0], cz[1] - .03, cz[2]), (90, 0, 0), m["cream"], n=40); [beam((cz[0] + .18 * math.sin(q), cz[1], cz[2] + .18 * math.cos(q)), (cz[0] + (.46 if k % 2 else .34) * math.sin(q), cz[1], cz[2] + (.46 if k % 2 else .34) * math.cos(q)), .022, .012, m["brass"] if k % 2 else m["dark"], .003) for k, q in enumerate(np.arange(24) * math.pi / 12)]; box((.012, .01, .10), (cz[0] + .02, cz[1] - .045, cz[2] + .04), (0, 25, 0), m["blk"], 0); box((.012, .01, .07), (cz[0] - .03, cz[1] - .045, cz[2] + .01), (0, -70, 0), m["blk"], 0)
    wx = -.62; box((1.7, .06, 1.35), (wx, 1.955, 1.85), mat=m["white"], bevel=.015); q = quad(1.55, 1.2, (wx, 1.915, 1.85), (0, 0, 0), glow("hmnight", "#1c2458", .9)); r = random.Random(3); [box((w, .004, h), (x, 1.910, 1.25 + h / 2), mat=surf("hmtow", "#0e1230", .9, dirt=0, var=0), bevel=0) for x, w, h in ((wx - .6, .22, .55), (wx - .3, .25, .85), (wx + .05, .28, .60), (wx + .38, .22, .95), (wx + .64, .2, .5))]; [box((.018, .004, .022), (x, 1.905, z), mat=glow("hmlit", "#ffd890", 3.0), bevel=0) for x, z in ((wx + r.uniform(-.72, .72), 1.27 + r.random() ** 1.6 * .75) for _ in range(90))]; cyl(.07, .005, (wx + .30, 1.905, 2.30) if False else (wx - .05, 1.905, 2.28), (90, 0, 0), glow("hmmoon", "#fff4d0", 2.5), n=30); box((.05, .05, 1.25), (wx, 1.89, 1.85), mat=m["white"], bevel=.01)
    lp = (-1.55, 1.05); rod((*lp, 0), (*lp, 1.5), .018, m["brass"]); lathe([(1.42, .26), (1.80, .17)], surf("hmshade", "#ffcf8a", .9, dirt=0, emit="#ffa850", estr=2.0), "z", 40).location = (*lp, 0); point((*lp, 1.60), 62, "#ffc88a", .12)
    world_gradient("#4a3040", "#2a2038", "#3a2018", .40); noglo(area((-1.8, -4.6, 2.7), (0, .4, .9), 1.8, 120, "#ffe6cc")); noglo(area((2.6, -3.4, 2.4), (0, .4, .9), 1.4, 50, "#8fa0ff")); area((0, -.55, 2.6), (0, -.55, .4), .35, 24, "#fff4e4"); return picker(G), dict(Q, bounces=6, diffuse=3, trans=6)


# ------------------------------------------------------------------ the lawyer's office
def law(quick=False):
    m = M7(); G = {}; add = adder(G); wd = surf("lwwd", "#5a2e18", .34, coat=.5, dirt=.10, var=.18, bump="wood", bstr=.10); box((8, 7, .1), (0, 0, -.05), mat=surf("lwfl", "#7a2a22", .95, dirt=.05, var=.10), bevel=0); box((8, .1, 3.6), (0, 2.6, 1.8), mat=wd, bevel=0); [box((.1, 7, 3.6), (s * 3.2, 0, 1.8), mat=wd, bevel=0) for s in (-1, 1)]; box((8, 7, .1), (0, 0, 3.6), mat=m["cream"], bevel=0)
    # book shelves
    r = random.Random(7); C_ = ["#7a1c1c", "#1f4a3c", "#23386e", "#8a5a24", "#4a2438", "#2f2a26", "#a8742c"]; bm = [surf("lwb%d" % k, c, .5, coat=.2, dirt=.12, var=.06) for k, c in enumerate(C_)]
    for sx in (-1.95, 0, 1.95):
        [box((1.86, .36, .05), (sx, 2.38, z), mat=m["dark"], bevel=.008) for z in np.arange(.90, 3.4, .46)]; [box((.06, .38, 2.6), (sx + s * .93, 2.38, 2.1), mat=m["dark"], bevel=.01) for s in (-1, 1)]; box((1.86, .40, .88), (sx, 2.38, .44), mat=wd, bevel=.01)
        for z in np.arange(.925, 3.0, .46):
            x = sx - .88; k = r.randrange(7)
            while x < sx + .84:
                w = r.uniform(.045, .085); h = r.uniform(.28, .37); k = k if r.random() < .6 else r.randrange(7); box((round(w, 2), .22, round(h, 2)), (x + w / 2, 2.32 + r.uniform(-.01, .01), z + h / 2), mat=bm[k], bevel=.008); (box((round(w, 2) + .002, .222, .02), (x + w / 2, 2.32, z + h * .8), mat=m["brass"], bevel=0) if k % 2 == 0 else None); x += w + .004
    # desk, chair, lamp, phone, name plate, the stones
    box((2.3, 1.05, .07), (0, .1, .80), mat=m["dark"], bevel=.02, seg=3); box((2.1, .90, .70), (0, .12, .42), mat=wd, bevel=.02); [box((.62, .02, .50), (x, -.345, .44), mat=m["dark"], bevel=.02) for x in (-.70, 0, .70)]; box((1.4, .62, .008), (0, .0, .838), mat=surf("lwpad", "#1f4a3c", .7, dirt=.05), bevel=.003); lc = surf("lwch", "#4a1c14", .35, coat=.5, dirt=.08, var=.06); box((.96, .26, 1.15), (0, 1.32, 1.12), (-6, 0, 0), lc, .10, 5); [ball(.014, (x, 1.17, z), m["brass"], seg=10) for x in (-.32, -.11, .11, .32) for z in (.95, 1.2, 1.45)]
    banker(m).put((-.86, .22, .835), (0, 0, 12), 1.45); add("phone", lambda: deskphone(m, "blk").put((.80, .02, .835), (0, 0, -10), 1.45)); add("phone0", lambda: deskphone(m, "blk", False).put((.80, .02, .835), (0, 0, -10), 1.45)); q = box((.62, .06, .14), (.0, -.33, .905), (-14, 0, 0), m["brass"], .008); quad(.58, .145, (.0, -.368, .905), (-14, 0, 0), pic("s_law", .4)); add("dia", lambda: heap(130 if quick else 360, .25, .11, 8, (.016, .028), (-.12, .02, .845)))
    # window with blinds on the left wall, diploma
    box((.04, 1.5, 1.7), (-3.13, .3, 1.9), mat=glow("lwwin", "#ffe2a8", 3.2), bevel=0); [box((.05, 1.5, .012), (-3.08, .3, 1.10 + .075 * k), (0, 24, 0), m["white"], 0) for k in range(22)]
    noglo(area((-2.9, .2, 2.4), (.4, .2, .9), 1.4, 210, "#ffd8a0")); noglo(area((1.8, -3.0, 2.8), (0, .4, 1.1), 1.8, 170, "#ffe6cc")); area((0, -.2, 3.2), (0, 0, .8), .4, 30, "#fff0d8"); world_gradient("#5a4030", "#3a2a28", "#3a2018", .4); return picker(G), dict(Q, bounces=6, diffuse=3, trans=6)


def fbi(quick=False):
    m = M7(); G = {}; add = adder(G); box((8, 7, .1), (0, 0, -.05), mat=surf("fbfl", "#4a5058", .3, coat=.3, dirt=.12), bevel=0); box((8, .1, 3.4), (0, 2.2, 1.7), mat=surf("fbwl", "#c8c2b0", .7, dirt=.14, var=.05), bevel=0); box((8, .06, 1.05), (0, 2.14, .52), mat=surf("fbwl2", "#5a6a78", .5, coat=.2, dirt=.12), bevel=0); [box((.1, 7, 3.4), (s * 3.2, 0, 1.7), mat=surf("fbwl", "#c8c2b0", .7), bevel=0) for s in (-1, 1)]; box((8, 7, .1), (0, 0, 3.4), mat=m["white"], bevel=0)
    cyl(.80, .06, (0, 2.12, 2.18), (90, 0, 0), m["brass"], n=80, bevel=.02); quad(1.54, 1.54, (0, 2.07, 2.18), (0, 0, 0), pic("fbi", .35, coat=.5, alpha=True)); [box((.46, .55, 1.34), (x, 1.80, .67), mat=m["dgrey"], bevel=.015) for x in (-2.55, -2.06, 2.06, 2.55)]; [box((.40, .02, .28), (x, 1.515, .20 + .32 * k), mat=m["grey"], bevel=.01) for x in (-2.55, -2.06, 2.06, 2.55) for k in range(4)]
    # flag on a pole (plain red and white, blue corner)
    rod((1.42, 1.8, 0), (1.42, 1.8, 2.5), .022, m["brass"]); ball(.05, (1.42, 1.8, 2.52), m["brass"], seg=16); [rows_mesh([[(1.42 + .05 + .030 * math.sin(5 * v + u * 3) + .42 * u * (1 - .55 * v), 1.78 - .05 * math.sin(12 * u), 2.36 - .16 * k - .16 * v - .55 * u * 0) for u in np.linspace(0, 1, 16)] for v in (0, 1)], "fl", [m["red"] if k % 2 == 0 else m["white"]], closed=False, smooth=60) for k in range(8)]; rows_mesh([[(1.43 + .05 + .22 * u, 1.765 - .05 * math.sin(12 * u), 2.36 - .60 * v) for u in np.linspace(0, 1, 8)] for v in (0, 1)], "flb", [m["blue"]], closed=False, smooth=60)
    desk(m, 1.9, .85, "grey").put((0, .1, 0), (0, 0, 180)); add("phone0", lambda: deskphone(m, "blk", False).put((.62, .02, .768), (0, 0, -8), 1.4)); banker(m).put((-.72, .20, .768), (0, 0, 10), 1.2); [box((.26, .34, .02), (-.18 + .01 * k, -.02, .775 + .022 * k), (0, 0, 5 * k - 8), (m["mus"], m["paper"], m["mus"])[k % 3], .003) for k in range(5)]; cyl(.045, .10, (.26, .0, .82), mat=m["white"], n=28, bevel=.006)
    box((.04, 1.5, 1.6), (-3.13, .2, 1.9), mat=glow("lwwin", "#ffe2a8", 3.0), bevel=0); [box((.05, 1.5, .012), (-3.08, .2, 1.12 + .075 * k), (0, 24, 0), m["white"], 0) for k in range(22)]; noglo(area((-2.8, .0, 2.5), (.4, .3, .9), 1.4, 120, "#ffdcae")); noglo(area((1.8, -3.0, 2.9), (0, .4, 1.1), 1.8, 90, "#eaf2ff")); noglo(area((0, .4, 3.3), (0, .8, 1), 1.2, 46, "#fff4e4")); world_gradient("#8a94a0", "#6a727c", "#4a4a50", .4); return picker(G), Q


# ------------------------------------------------------------------ his front door at midnight
def porch(quick=False):
    m = M7(); G = {}; add = adder(G); sd = surf("pcsd", "#7fa8a0", .7, dirt=.14, var=.05); [box((9, .05, .19), (0, 1.0 + .012 * (k % 2) * 0, .10 + .185 * k), (5, 0, 0), sd, .006) for k in range(30)]; box((9, 3.2, .16), (0, -.6, -.08), mat=surf("pcfl", "#8a5a3a", .6, coat=.2, dirt=.2, var=.12, bump="wood", bstr=.1), bevel=.01); [box((9, .008, .01), (0, y, .001), mat=m["blk"], bevel=0) for y in np.arange(-2.1, 1, .16)]
    box((1.44, .14, 2.50), (0, .97, 1.25), mat=m["white"], bevel=.015, seg=3); box((1.18, .16, 2.30), (0, .965, 1.17), mat=glow("pcin", "#e88a3a", .55), bevel=0); [box((.05, .18, 2.30), (x, .96, 1.17), mat=glow("pcin2", "#ffb860", .8), bevel=0) for x in np.arange(-.48, .5, .16)]; lathe([(0, .10), (.16, .06)], glow("pcin3", "#fff0c0", 5.0), "z", 24).location = (.22, .86, 1.62); box((1.9, .9, .14), (0, .55, 2.72), mat=m["white"], bevel=.02); [cyl(.075, 2.7, (s * 2.1, -1.6, 1.35), mat=m["white"], n=28) for s in (-1, 1)]
    def leaf(a_):
        def go():
            with Bag("pdl%d" % a_) as b: box((1.12, .06, 2.24), (.56, 0, 1.14), mat=m["red"], bevel=.01); [box((.36, .03, q), (.56 + s * .24, -.04, z), mat=m["red"], bevel=.02, seg=3) for s in (-1, 1) for z, q in ((.55, .70), (1.55, .95))]; ball(.04, (1.02, -.08, 1.05), m["brass"], seg=16)
            T_ = Matrix.Translation((-.58, .90, 0)) @ Matrix.Rotation(math.radians(a_), 4, "Z")
            for o in b.c.objects: o.matrix_world = T_ @ (Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4())
        return go
    add("open", leaf(78)); add("shut", leaf(0)); [box((.95, .05, 1.35), (s * 2.0, .98, 1.55), mat=m["white"], bevel=.015) for s in (-1, 1)]; [box((.80, .06, 1.20), (s * 2.0, .97, 1.55), mat=surf("pcwin", "#2a3358", .1, coat=1.0, dirt=.05), bevel=0) for s in (-1, 1)]; [box((.03, .08, 1.2), (s * 2.0, .96, 1.55), mat=m["white"], bevel=0) for s in (-1, 1)]
    lx = .98; lathe([(0, .05), (.03, .09), (.20, .11), (.24, .04), (.28, 0)], surf("pclamp", "#fff0c0", .3, dirt=0, emit="#ffc070", estr=6.0), "z", 28).location = (lx, .80, 1.95); point((lx, .62, 2.05), 46, "#ffb860", .08); P = TW.plants(); [TW.leafy(P["bou"][k % 2], (x, .5, 0), .8, 50 * k) for k, x in enumerate((-3.3, -2.7, 2.8, 3.4))]; [box((.62, .40, .02), (0, .35, .012), mat=surf("pcmat", "#6a4a2a", .95), bevel=.005)]
    world_gradient("#2a3468", "#0c1230", "#0a0c18", .55); noglo(area((-3.6, -4.4, 1.8), (0, .9, 1.3), .7, 170, "#ff2a1a")); noglo(area((3.6, -4.4, 1.8), (0, .9, 1.3), .7, 230, "#2a5aff")); noglo(area((.2, -5.0, 1.7), (0, .9, 1.25), .35, 95, "#fff4dc")); noglo(area((0, .7, 2.3), (0, -.4, .9), .6, 16, "#ffcf90")); return picker(G), Q


# ------------------------------------------------------------------ police: height lines / a cell
def mug_(quick=False):
    m = M7(); G = {}; add = adder(G); W_ = 1.75; box((6, .02, 5), (0, .63, 2), mat=surf("mgbk", "#e9e4d6", .8, dirt=.05), bevel=0); quad(W_, W_ * 1.25, (0, .6, W_ * .625 - .07), (0, 0, 0), pic("mug", .8)); box((9, 6, .1), (0, -1.5, -.05), mat=surf("mgfl", "#6a727c", .4, coat=.2, dirt=.2), bevel=0); [box((3, .1, 4), (s * 3.0, .62, 2), mat=surf("mgwl", "#e2dccb", .8, dirt=.08), bevel=0) for s in (-1, 1)]
    def bars(): st = m["steel"]; [cyl(.035, 3.4, (x, -1.15, 1.7), mat=st, n=24) for x in np.arange(-1.95, 2.0, .39)]; [box((4.4, .05, .09), (0, -1.15, z), mat=st, bevel=.01) for z in (.35, 2.55)]
    def cell(): w = surf("mgcell", "#8a94a0", .85, dirt=.4, var=.12, scale=.5, bump="concrete_n", bstr=.4); box((6, .1, 4), (0, .55, 2), mat=w, bevel=0); [box((.1, 3, 4), (s * 1.9, -.9, 2), mat=w, bevel=0) for s in (-1, 1)]; box((1.5, .55, .10), (.95, .25, .52), mat=m["grey"], bevel=.02); box((1.5, .5, .10), (.95, .25, .62), mat=m["white"], bevel=.04, seg=4); box((.72, .06, .52), (-.75, .52, 2.62), mat=glow("mgwin", "#ffe2a0", 5.0), bevel=0); [box((.035, .08, .52), (-.75 + .16 * k, .48, 2.62), mat=m["blk"], bevel=0) for k in (-1.5, -.5, .5, 1.5)]
    add("mug", lambda: (noglo(area((-1.6, -3.0, 2.6), (0, .4, 1.4), 1.2, 105, "#fff4e0")), noglo(area((1.8, -2.6, 1.8), (0, .4, 1.4), 1.2, 40, "#d8e6ff")))); add("cell", lambda: (cell(), bars(), noglo(area((-.75, .30, 2.70), (.3, -1.0, .6), .5, 62, "#ffd890")), noglo(area((1.2, -4.2, 2.6), (0, 0, 1.2), 1.4, 62, "#9fb8e8")))); world_gradient("#8a94a8", "#6a727c", "#4a4a50", .30); return picker(G), Q


# ------------------------------------------------------------------ the judge's bench
def court(quick=False):
    m = M7(); G = {}; wd = surf("lwwd", "#6a3a1e", .32, coat=.5, dirt=.10, var=.18, bump="wood", bstr=.10); mar = surf("crmar", "#e6dccb", .35, coat=.3, dirt=.10, var=.08, scale=.3); box((9, .1, 8), (0, 2.4, 4), mat=mar, bevel=0); [box((.42, .16, 8), (x, 2.28, 4), mat=mar, bevel=.03) for x in (-2.6, -1.35, 1.35, 2.6)]; box((9, .10, 1.4), (0, 2.30, .7), mat=wd, bevel=0); box((9, 8, .1), (0, 0, -.05), mat=wd, bevel=0)
    box((3.4, .9, 1.28), (0, .3, .64), mat=wd, bevel=.02); box((3.6, 1.05, .09), (0, .28, 1.30), mat=m["dark"], bevel=.025, seg=4); [box((.80, .03, .84), (x, -.165, .66), mat=m["dark"], bevel=.03, seg=3) for x in (-1.05, 0, 1.05)]; box((1.0, .30, 1.6), (0, 1.35, 1.9), (-4, 0, 0), surf("lwch", "#4a1c14", .35, coat=.5, dirt=.08), .12, 5); quad(.86, .215, (-.62, -.20, 1.455), (-10, 0, 0), pic("s_judge", .4)); box((.90, .04, .24), (-.62, -.17, 1.455), (-10, 0, 0), m["brass"], .01); cyl(.13, .05, (.82, -.02, 1.37), mat=m["wood"], n=40, bevel=.012)
    # scales of justice on the wall
    b = m["brass"]; Y = 2.18; Z = 3.55; cyl(.60, .05, (0, Y + .03, Z), (90, 0, 0), m["dark"], n=64, bevel=.015); rod((0, Y - .02, Z - .38), (0, Y - .02, Z + .36), .022, b); rod((-.36, Y - .02, Z + .26), (.36, Y - .02, Z + .26), .016, b); [(rod((s * .36, Y - .02, Z + .26), (s * .36 - .10, Y - .02, Z - .06), .006, b), rod((s * .36, Y - .02, Z + .26), (s * .36 + .10, Y - .02, Z - .06), .006, b), lathe([(0, 0), (.0, .13), (.05, .14)], b, "z", 30).__setattr__("location", (s * .36, Y - .04, Z - .10))) for s in (-1, 1)]; box((.34, .05, .05), (0, Y - .02, Z - .40), mat=b, bevel=.01)
    noglo(area((-3.0, -3.4, 4.0), (0, .4, 1.8), 1.8, 230, "#ffe2bc")); noglo(area((3.0, -2.8, 3.4), (0, .4, 1.8), 1.4, 90, "#dfeaff")); noglo(area((0, 1.6, 4.6), (0, 2.2, 3.0), 1.0, 60, "#ffd8a0")); world_gradient("#8a7a6a", "#6a6058", "#4a3020", .35); return picker(G), dict(Q, bounces=5)


# ------------------------------------------------------------------ outside the court on a fine day; a phone booth waits at the foot of the steps
SBOOTH = (1.25, -1.5)
def steps(quick=False):
    m = M7(); G = {}; mar = surf("stmar", "#e2cfae", .6, coat=.05, dirt=.16, dirt_col="#8a7a68", var=.07, scale=.2); box((120, 30, .2), (0, -9, -.1), mat=surf("s7walk2", "#b8a48c", .75, dirt=.25, var=.08, scale=.5, bump="concrete_n", bstr=.2), bevel=.02); [box((15, .03, .02), (0, 5.0 + .21 * i + .3 - (9 - .42 * i) / 2 - .005, .165 + .17 * i), mat=m["dgrey"], bevel=0) for i in range(9)]; [box((15 - .0 * i, 9 - .42 * i, .17), (0, 5.0 + .21 * i + .3, .085 + .17 * i), mat=mar, bevel=.015) for i in range(9)]; [box((1.4, 4.0, 1.9), (s * 7.2, 3.4, .95), mat=mar, bevel=.05) for s in (-1, 1)]
    z0 = 1.53; [(lathe([(0, .62), (.14, .62), (.20, .54), (.26, .50), (5.6, .43), (5.7, .50), (5.85, .56)], mar, "z", 48, smooth=40).__setattr__("location", (-5.4 + 2.16 * i, 7.0, z0)), box((1.2, 1.2, .16), (-5.4 + 2.16 * i, 7.0, z0 + .06), mat=mar, bevel=.03), box((1.25, 1.25, .24), (-5.4 + 2.16 * i, 7.0, z0 + 5.95), mat=mar, bevel=.04)) for i in range(6)]; box((13.4, 2.4, 1.2), (0, 7.4, z0 + 6.65), mat=mar, bevel=.05); box((14.2, 3.0, .35), (0, 7.4, z0 + 7.4), mat=mar, bevel=.08); mesh("ped", [(-7.0, 6.0, z0 + 7.5), (7.0, 6.0, z0 + 7.5), (0, 6.0, z0 + 10.0), (-7.0, 9, z0 + 7.5), (7.0, 9, z0 + 7.5), (0, 9, z0 + 10.0)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], mar); box((13, .3, 7), (0, 9.4, z0 + 3.2), mat=surf("stbk", "#cdbfa8", .7, dirt=.2), bevel=0); box((2.4, .2, 4.2), (0, 9.2, z0 + 2.1), mat=m["dark"], bevel=.03)
    x, y = SBOOTH; a = set(bpy.data.objects); booth(m, phone=False); 
    with Bag("phs") as b: payphone(m); dw = None
    for o in b.c.objects: o.location = Vector(o.location) + Vector((.17, .565, 1.47))
    with Bag("phs2") as b2: dialwheel(m)
    for o in b2.c.objects: o.location = Vector(o.location) + Vector((.17, .565 - .240, 1.575))
    with Bag("phs3") as b3: handset(m)
    for o in b3.c.objects: o.location = Vector(o.location) + Vector((.17 - .30, .565 - .13, 1.60))
    for o in [q for q in bpy.context.scene.collection.all_objects if q not in a]: o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(24), 4, "Z") @ (Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4() @ Matrix.Diagonal((*o.scale, 1)))
    [FO.put_palm(1 + i % 4, (x_, y_, 0), (.8, .8, 1.35), 77 * i) for i, (x_, y_) in enumerate(((-9.6, 2.0), (9.6, 2.4), (-13, 8), (13.4, 9), (-17, 14), (18, 16)))]; P = TW.plants(); [TW.leafy(P["bou"][k % 2], (s * (8.6 + .8 * k), .8, 0), .9, 50 * k) for s in (-1, 1) for k in range(4)]
    SU = Vector((.74, .16, -.62)).normalized(); FO.sky(1.0); sun(SU, 4.4, "#ffe2b8", .8); pk = picker(G, tuple(SU)); return pk, dict(Q, bounces=4)


# ------------------------------------------------------------------ the phone book, very close
def page(quick=False):
    m = M7(); G = {}; al = surf("bthal", "#cdd5da", .24, metal=1.0, dirt=.10, streak=.2); box((2.6, 1.6, .04), (0, .1, -.02), mat=al, bevel=.02); pw, ph = .50, .70
    for s, n in ((-1, "book2"), (1, "book")):
        nx = 24; R_ = [[(s * (pw * u) , -ph / 2 + ph * v, .052 + .050 * math.sin(math.pi * min(1, u * 1.15 + .02)) ** .7 * (1 - .55 * u)) for u in np.linspace(0, 1, nx)] for v in (0, 1)]; V = [p for q in R_ for p in q]; F = [(i, i + 1, nx + i + 1, nx + i) if s > 0 else (i + 1, i, nx + i, nx + i + 1) for i in range(nx - 1)]; uu = np.linspace(0, 1, nx); U = []
        for i in range(nx - 1):
            q = [(uu[i], 0), (uu[i + 1], 0), (uu[i + 1], 1), (uu[i], 1)] if s > 0 else [(1 - uu[i + 1], 0), (1 - uu[i], 0), (1 - uu[i], 1), (1 - uu[i + 1], 1)]; U += q
        mesh("pg", V, F, pic(n, .85), smooth=60, uv=U); box((pw + .01, ph + .01, .045), (s * (pw / 2 + .004), 0, .024), mat=m["paper"], bevel=.004); box((pw + .03, ph + .03, .012), (s * (pw / 2 + .008), 0, .004), mat=m["mus"], bevel=.004)
    rod((-.62, .30, .03), (-.80, -.10, .03), .014, m["mus"], n=6); sunset(.75); sun(Vector((.55, -.60, -.42)).normalized(), 4.6, "#ffab60", .8); noglo(area((-.8, -1.4, 1.6), (0, 0, 0), .8, 14, "#ffe0c8")); noglo(area((.9, .9, 1.4), (0, 0, 0), .6, 8, "#c8b8ff")); return picker(G), Q


C = {"hall": ("hall", (.0, -8.8, 1.25), (0, 1, 1.35), 26, ""), "cut": ("cut", (0, -21, 2.6), (0, 2, -.6), 24, ""), "cut2": ("cut", (0, -9.5, -6.2), (0, 2, -6.8), 26, ""), "cash": ("cash", (-.6, -7.4, 1.3), (0, 2, 2.35), 28, ""), "gem": ("gem", (-.02, -.72, 1.42), (0, .02, .82), 32, "velvet"), "scale": ("gem", (-.05, -2.35, 1.42), (0, .2, 1.18), 30, "scale.tyre"), "port": ("port", (-.9, -4.0, 1.5), (.0, 1.5, 1.35), 28, "case"), "cabin": ("cabin", (-.1, -2.3, 1.40), (-.15, .4, 1.22), 27, ""), "home": ("home", (-.2, -3.6, 1.30), (0, .8, 1.10), 26, "dia"), "law": ("law", (0, -2.7, 1.55), (0, .5, 1.25), 27, "dia.phone"), "fbi": ("fbi", (.1, -2.6, 1.5), (0, .5, 1.45), 27, "phone0"), "porch": ("porch", (.1, -3.8, 1.45), (0, .9, 1.35), 29, "open"), "mug": ("mug_", (0, -3.0, 1.45), (0, .4, 1.45), 34, "mug"), "cell": ("mug_", (0, -3.9, 1.35), (0, .4, 1.45), 32, "cell"), "court": ("court", (.2, -3.4, 1.9), (0, .6, 2.1), 28, ""), "steps": ("steps", (-.6, -7.6, 1.3), (.2, 2, 2.2), 25, ""), "page": ("page", (.22, -.62, .92), (.25, .05, .04), 35, "")}
if __name__ == "__main__":
    import time; quick = os.environ.get("QUICK", "1") == "1"
    for k in [a for a in sys.argv[1:] if a in C]:
        fn, l, tg, f, v = C[k]
        try:
            reset(); clear(); t = time.time(); pick, q = globals()[fn](quick); t1 = time.time(); pick(v); cycles(378, 672, 10, q["bounces"], q["diffuse"], q["glossy"], q.get("trans", 4)); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 30000; K.render("/home/claude/jet/bnk/pv/m_%s.png" % k); print("OK", k, "%.1f %.1f" % (t1 - t, time.time() - t1), flush=True)
        except Exception as e:
            import traceback; print("FAIL", k, traceback.format_exc()[-700:], flush=True)
