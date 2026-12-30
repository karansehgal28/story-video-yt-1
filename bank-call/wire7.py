"""The secret room in the basement: glowing map of the world, desks, telephones, tape machines, the wall with the note.  Also the corridor.
Room: x -6 .. 6, y -5.5 .. 6, 4.3 m high.  Door in the left wall; the note hangs on the right wall."""
import sys; sys.path.insert(0, "/home/claude/jet/bnk")
from props7 import *
RX, RY0, RY1, RH = 6.0, -5.6, 6.0, 4.3
MAPC, MAPW, MAPH = (-.6, RY1 - .10, 2.42), 7.6, 7.6 * 1280 / 2880
NOTE = (RX - .055, 1.35, 1.95)                                              # middle of the note on the right wall
DESKS = [(-3.0, .6, "teal", "red"), (0.0, .6, "teal", "cream"), (3.0, .6, "teal", "mus"), (-3.6, 3.2, "teal", "green"), (-1.2, 3.2, "teal", "red"), (1.2, 3.2, "teal", "blue"), (3.6, 3.2, "teal", "cream")]
DOOR = (-RX, -2.6)


def city(lat, lon):
    """World point of a town on the map."""
    u, v = ((lon + 180 - 12) % 360) / 360, (74 - lat) / 128; return np.array([MAPC[0] + (u - .5) * MAPW, MAPC[1] - .06, MAPC[2] + (.5 - v) * MAPH])


def lino(name="w7lino", a="#d9cdb0", b="#8c4a30", s=.60, rough=.16):
    if name in K._mat: return K._mat[name]
    m = surf(name, a, rough, coat=.35, dirt=.16, dirt_col="#4a3a30", var=.05, scale=.4); N = Nodes(m.node_tree); bs = N.n["Principled BSDF"]; ch = N.add("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = 1 / s; N.link(N.add("ShaderNodeTexCoord").outputs["Object"], ch.inputs[0]); ch.inputs[1].default_value = (1, 1, 1, 1); ch.inputs[2].default_value = (0, 0, 0, 1)
    old = bs.inputs["Base Color"].links[0].from_socket; N.link(N.mixc(ch.outputs[1], N.mixc(.82, old, lin(b)), old), bs.inputs["Base Color"]); return m


def ceiling(m, xs, ys, h, s=(1.5, .62), pw=30, col="#fff3dc", x0=-RX, x1=RX, y0=RY0, y1=RY1):
    box((x1 - x0, y1 - y0, .1), ((x0 + x1) / 2, (y0 + y1) / 2, h + .05), mat=surf("w7ceil", "#c9c4b6", .9, dirt=.15, var=.05), bevel=0); g = glow("w7tube", col, 6.0)
    for x in xs:
        for y in ys: box((s[0] + .10, s[1] + .10, .06), (x, y, h - .02), mat=m["white"], bevel=.01); box((s[0], s[1], .02), (x, y, h - .055), mat=g, bevel=0); a = area((x, y, h - .09), (x, y, 0), max(s), pw, col); a.visible_glossy = False


def corkboard(m, note, x=RX):
    """On the right wall (faces -x): cork, note, menu, small papers."""
    cork = surf("w7cork", "#c08a4e", .9, dirt=.1, var=.1, bump="cork", bstr=.3, bscale=1.5) if os.path.exists(TEX + "cork.png") else m["wood"]; Y, Z = NOTE[1], NOTE[2]; box((.04, 3.3, 1.75), (x - .02, Y + .35, Z - .02), mat=cork, bevel=.004); [box((.07, 3.42, .07), (x - .03, Y + .35, Z - .02 + s * .89), mat=m["dark"], bevel=.012) for s in (-1, 1)]; [box((.07, .07, 1.85), (x - .03, Y + .35 + s * 1.68, Z - .02), mat=m["dark"], bevel=.012) for s in (-1, 1)]
    quad(.66, .91, (x - .05, Y + 1.40, Z + .02), (0, 0, -90), pic("menu", .7)); pin = lambda y, z, c="red", r=.022: (ball(r, (x - .07, y, z), m[c], seg=16), cyl(r * .5, .02, (x - .055, y, z), (0, 90, 0), m[c], n=12))
    pin(Y + 1.40, Z + .43, "blue")
    for i, (y, z, w, k, a) in enumerate(((Y - .98, Z + .45, .34, 1, 5), (Y - .94, Z - .45, .36, 3, -6), (Y + .87, Z - .60, .26, 2, 8))): quad(w, w * 9 / 7, (x - .047 - .001 * i, y, z), (0, a, -90), pic("pap%d" % k, .8)); pin(y, z + w * .5, "mus", .016)
    if note: q = quad(1.12, .82, (x - .058, Y, Z), (0, 2.0, -90), pic(note, .75), nx=8, ny=6, warp=lambda u, v: -.035 * (1 - v) ** 2 - .012 * math.sin(6 * u) * (1 - v)); pin(Y, Z + .37, "red", .034)


def build(quick=False):
    m = M7(); G = {}; add = adder(G); wall = surf("w7wall", "#3f7d78", .62, dirt=.16, var=.06, scale=.25, bump="plaster_n", bstr=.12); low = surf("w7low", "#235450", .45, coat=.25, dirt=.18, var=.05); st = m["org"]
    box((2 * RX, RY1 - RY0, .1), (0, (RY0 + RY1) / 2, -.05), mat=lino(), bevel=0)
    def W(size, loc): box(size, loc, mat=wall, bevel=0)
    W((2 * RX, .2, RH), (0, RY1 + .1, RH / 2)); W((2 * RX, .2, RH), (0, RY0 - .1, RH / 2)); W((.2, RY1 - RY0, RH), (RX + .1, (RY0 + RY1) / 2, RH / 2)); dy = DOOR[1]; W((.2, dy - .62 - RY0, RH), (-RX - .1, (RY0 + dy - .62) / 2, RH / 2)); W((.2, RY1 - dy - .62, RH), (-RX - .1, (RY1 + dy + .62) / 2, RH / 2)); W((.2, 1.24, RH - 2.35), (-RX - .1, dy, (RH + 2.35) / 2))
    box((2 * RX, .03, .95), (0, RY1 - .015, .475), mat=low, bevel=0); box((.03, RY1 - RY0, .95), (RX - .015, (RY0 + RY1) / 2, .475), mat=low, bevel=0); box((2 * RX, .04, .10), (0, RY1 - .02, 1.0), mat=st, bevel=.004); box((.04, RY1 - RY0, .10), (RX - .02, (RY0 + RY1) / 2, 1.0), mat=st, bevel=.004); box((.03, RY1 - dy - .62, .95), (-RX + .015, (RY1 + dy + .62) / 2, .475), mat=low, bevel=0); box((.04, RY1 - dy - .62, .10), (-RX + .02, (RY1 + dy + .62) / 2, 1.0), mat=st, bevel=.004)
    # the map
    x, y, z = MAPC; box((MAPW + .36, .16, MAPH + .36), (x, y + .02, z), mat=m["dgrey"], bevel=.05, seg=4); box((MAPW + .10, .06, MAPH + .10), (x, y - .05, z), mat=m["chr"], bevel=.015); quad(MAPW, MAPH, (x, y - .085, z), (0, 0, 0), pic("map", .25, emit=.85, coat=.4)); a = area((x, y - .5, z), (x, 0, .8), 4.6, 170, "#62f0dc"); a.visible_glossy = False
    # tape machines: two at the right end of the back wall, three on the left wall
    [tapes(m, k).put((3.75 + .88 * k, RY1 - .36, 0)) for k in range(3)]; [tapes(m, k + 1 if k < 2 else 0).put((-RX + .36, 4.9 - .88 * k, 0), (0, 0, 90)) for k in range(3)]
    # desks with their things
    r = random.Random(5)
    for i, (dx, dy_, c, ph) in enumerate(DESKS):
        desk(m, 1.7, .82, c).put((dx, dy_, 0), (0, 0, 180)); f = 1; telex(m).put((dx + (.45 if i % 2 else -.45), dy_ + .02, .768), (0, 0, 180 + r.uniform(-6, 6)), .82)
        banker(m).put((dx + (-.70 if i % 2 else .70), dy_ + .05, .768), (0, 0, r.uniform(-15, 15)))
        [box((.23, .30, .012 + .02 * r.random()), (dx + (-.32 if i % 2 else .30) + r.uniform(-.03, .03), dy_ + .20 + r.uniform(-.03, .03), .775 + .02 * k), (0, 0, r.uniform(-12, 12)), m["paper"], .001) for k in range(3)]
        key = "p%d" % i
        with Bag("dp%d" % i): pass
        add(key, lambda dx=dx, dy_=dy_, i=i, ph=ph: deskphone(m, ph).put((dx + (0.02 if i % 2 else -.02), dy_ - .20, .768), (0, 0, 0), 1.30)); add("o%d" % i, lambda dx=dx, dy_=dy_, i=i, ph=ph: deskphone(m, ph, False).put((dx + (0.02 if i % 2 else -.02), dy_ - .20, .768), (0, 0, 0), 1.30))
    def term():
        x, y = 3.0, .52; c = surf("w7term", "#e9dfc6", .45, coat=.25, dirt=.10); k = surf("w7term2", "#3a3a44", .5, dirt=.1); box((.60, .46, .46), (x + .06, y + .10, 1.01), mat=c, bevel=.05, seg=5); box((.50, .02, .37), (x + .06, y - .132, 1.02), mat=k, bevel=.03, seg=4); quad(.44, .32, (x + .06, y - .144, 1.02), (0, 0, 0), pic("screen", .15, emit=1.5, coat=1.0)); box((.62, .22, .05), (x + .06, y - .30, .795), (6, 0, 0), c, .015, 3); [box((.030, .028, .018), (x - .17 + .036 * i + .008 * j, y - .365 + .036 * j, .824 + .004 * j), (6, 0, 0), k, .005) for i in range(9) for j in range(4)]; box((.085, .10, .030), (x + .27, y - .32, .828), (6, 0, 0), m["red"], .010, 3); a = point((x, y - .5, 1.05), 5, "#7dffb0", .1); a.visible_glossy = False
    add("term", term)
    # chairs behind the desks
    def ch():
        def go(): box((.46, .44, .07), (0, 0, .48), mat=m["org"], bevel=.03, seg=4); box((.44, .06, .34), (0, .22, .82), (-8, 0, 0), m["org"], .025, 4); cyl(.022, .30, (0, 0, .30), mat=m["chr"], n=16); [rod((0, 0, .12), (.26 * math.cos(q), .26 * math.sin(q), .05), .016, m["chr"]) for q in np.arange(5) * 1.2566]
        return once("ochair", go)
    # clock, sign over the map, pipes under the ceiling, extinguisher
    cyl(.34, .05, (0 + 4.6, RY1 - .05, 3.35), (90, 0, 0), m["dgrey"], n=48, bevel=.01); cyl(.30, .02, (4.6, RY1 - .085, 3.35), (90, 0, 0), m["white"], n=48); [box((.02, .01, .05), (4.6 + .25 * math.sin(q * math.pi / 6), RY1 - .10, 3.35 + .25 * math.cos(q * math.pi / 6)), (0, 30 * q, 0), m["blk"], 0) for q in range(12)]; box((.022, .012, .20), (4.6 + .05, RY1 - .105, 3.35 + .08), (0, 32, 0), m["blk"], 0); box((.026, .012, .14), (4.6 - .06, RY1 - .105, 3.35 + .02), (0, -70, 0), m["blk"], 0)
    [rod((-RX, y_, RH - .28), (RX, y_, RH - .28), q, mm, n=20) for y_, q, mm in ((-3.6, .09, m["steel"]), (-3.35, .05, m["org"]), (-3.2, .05, m["steel"]))]; [rod((x_, RY0, RH - .20), (x_, RY1, RH - .20), q, mm, n=20) for x_, q, mm in ((5.55, .10, m["steel"]), (5.3, .06, m["org"]), (-5.5, .08, m["steel"]))]
    ceiling(m, (-3.0, 0, 3.0), (-3.9, -.6, 2.4), RH, (1.7, .55), 21, "#fff0d6")
    add("n1", lambda: corkboard(m, "note1")); add("n2", lambda: corkboard(m, "note2")); add("n0", lambda: corkboard(m, None))
    # door frame, corridor light behind it
    [box((.26, .09, 2.40), (-RX - .1, dy + s * .64, 1.2), mat=m["chr"], bevel=.01) for s in (-1, 1)]; box((.26, 1.37, .09), (-RX - .1, dy, 2.39), mat=m["chr"], bevel=.01); box((2.7, 4, .04), (-RX - 1.34, dy, -.022), mat=surf("w7corf", "#d8b48a", .35, coat=.4, dirt=.10), bevel=0); box((.06, 4, .14), (-RX - 2.52, dy, .07), mat=m["org"], bevel=.01); box((.1, 4, 4), (-RX - 2.6, dy, 1.6), mat=surf("w7cor", "#e8c48a", .8, dirt=.05, emit="#ffcf8a", estr=.16), bevel=0)
    def leaf(a_):
        def go():
            with Bag("dleaf%d" % a_) as b: box((1.16, .05, 2.30), (.58, 0, 1.16), mat=m["org"], bevel=.01); ball(.035, (1.06, -.06, 1.05), m["brass"], seg=16); quad(.72, .37, (.58, -.03, 1.72), (0, 0, 0), pic("s_wire", .4)); quad(.72, .37, (.58, .03, 1.72), (0, 0, 180), pic("s_wire", .4))
            e = b.c; R_ = Matrix.Rotation(math.radians(a_), 4, "Z"); T_ = Matrix.Translation((-RX - .02, dy - .58, 0))
            for o in e.objects: o.matrix_world = T_ @ R_ @ (Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4())
        return go
    add("open", leaf(-8)); add("shut", leaf(90))
    world_gradient("#26403e", "#1c2c2e", "#241c18", .28); a = area((0, -5.0, 3.4), (0, 1.5, 1.2), 3.0, 90, "#ffe6c4"); a.visible_glossy = False
    return picker(G), dict(Q, bounces=5, diffuse=3)


ALLP = ".p0.p1.p2.p3.p4.p5.p6"
C = {"wide": ((-1.0, -5.2, 1.75), (-.5, 5, 1.95), 25, "n1.open" + ALLP), "note": ((2.2, -1.6, 1.55), (6, 1.55, 1.75), 27, "n1.open" + ALLP), "door": ((1.2, .1, 1.5), (-6, -2.8, 1.35), 27, "n1.open" + ALLP), "map": ((-1.8, 1.0, 1.9), (-2.9, 6, 2.6), 30, "n1.open" + ALLP), "desk": ((0, -2.6, 1.35), (0, .8, 1.2), 34, "n1.open" + ALLP)}
if __name__ == "__main__": preview(C, build, sys.argv[1:], pre="wi")
