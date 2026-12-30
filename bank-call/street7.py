"""Los Angeles, 1978, just before sunset: the phone booth and, across the street, the bank.  Booth at 0,0; the lens looks towards +y."""
import sys; sys.path.insert(0, "/home/claude/jet/bnk")
from props7 import *
PHONE = (.17, .565, 1.47)                                                   # middle of the pay phone's back
DC = np.array([PHONE[0], PHONE[1] - .240, PHONE[2] + .105])                 # middle of the dial wheel


def tower(x, y, w, d, h, k, tint="#8a7f86", fins=True, sgn=None):
    m = pic("win%d" % k, .25, emit=.55, coat=.3); c = surf("tw%d" % (int(x * 7) % 97), tint, .7, dirt=.15, var=.05, scale=.05)
    for a, ww, px, py in ((0, w, x, y), (90, d, x + w / 2, y + d / 2), (-90, d, x - w / 2, y + d / 2)):
        nx, nz = ww / 16., h / 80.; o = quad(ww, h, (px, py, h / 2), (0, 0, a), m); u = o.data.uv_layers[0].data; q = np.empty(8, np.float32); u.foreach_get("uv", q); q = q.reshape(-1, 2) * [max(1, round(nx * 1.2)) * .5, max(.5, round(nz * 2) / 2)]; u.foreach_set("uv", q.ravel().astype(np.float32))
    box((w + .5, d + .5, 1.6), (x, y + d / 2, h + .8), mat=c, bevel=.1)
    if fins: [box((.55, .9, h), (x - w / 2 + w * i / (int(w / 2.6)), y - .3, h / 2), mat=c, bevel=.05) for i in range(int(w / 2.6) + 1)]


def build(quick=False):
    m = M7(); G = {}; add = adder(G); r = random.Random(4)
    for k in range(3): bpy.data.images  # noqa
    # ground
    walk = surf("s7walk", "#b9aca0", .70, dirt=.28, dirt_col="#5a4a48", var=.08, scale=.5, bump="concrete_n", bstr=.25); asp = FO.noise_bump(surf("s7asp", "#4a4650", .38, dirt=.2, var=.10), ((14, .4, .01),)); curb = surf("s7curb", "#cfc4b8", .7, dirt=.3); yel = surf("s7yel", "#ffc41f", .55, dirt=.15); wh = m["white"]
    box((260, 9.0, .16), (0, -2.0, -.08), mat=walk, bevel=.02); [box((.018, 9.0, .004), (x, -2.0, .0), mat=surf("s7joint", "#6a5c58", .9, dirt=0), bevel=0) for x in np.arange(-21.4, 22, 1.5)]; [box((60, .018, .004), (0, y, .0), mat=surf("s7joint", "#6a5c58", .9, dirt=0), bevel=0) for y in (-3.4, -1.9, -.4 + .55 * 2)]; box((260, .22, .20), (0, 2.6, -.09), mat=curb, bevel=.03); box((260, 13.0, .1), (0, 9.1, -.20), mat=asp, bevel=0); [box((2.6, .13, .01), (x, 9.0 + s * .16, -.147), mat=yel, bevel=0) for x in (0,) for s in ()]
    [box((260, .12, .01), (0, 9.0 + s * .17, -.146), mat=yel, bevel=0) for s in (-1, 1)]; [box((2.4, .12, .01), (x, y, -.146), mat=wh, bevel=0) for x in np.arange(-60, 60, 6.0) for y in (5.9, 12.1)]; box((260, 80, .2), (0, 55.6, -.10), mat=walk, bevel=.02); box((260, .22, .20), (0, 15.6, -.09), mat=curb, bevel=.03)
    # the bank: marble box with columns and its name, the tower on top
    mar = surf("s7mar", "#e9dccb", .42, coat=.25, dirt=.16, dirt_col="#8a6a5c", var=.07, scale=.12); bx, by = 9.6, 26.0; steps = [box((19 - .5 * i, 3.4 - .5 * i, .18), (bx, by - 1.2 + .1 * i, .09 + .18 * i), mat=mar, bevel=.02) for i in range(4)]
    box((17, 14, 8.6), (bx, by + 9.6, 4.9), mat=mar, bevel=.06); box((18.2, 5.0, 1.9), (bx, by + 1.6, 8.6), mat=mar, bevel=.08); box((18.8, 5.6, .45), (bx, by + 1.6, 9.8), mat=mar, bevel=.10, seg=4); [cyl(.62, 6.9, (bx - 7.6 + 15.2 * i / 5, by, 4.15), mat=mar, n=40, r2=.54) for i in range(6)]; [box((1.6, 1.6, .35), (bx - 7.6 + 15.2 * i / 5, by, z), mat=mar, bevel=.05) for i in range(6) for z in (.90, 7.55)]
    quad(6.6, 2.05, (bx, by - .93, 8.62), (0, 0, 0), pic("s_bank", .4, emit=2.0, alpha=True)); dg = glow("s7door", "#ffcf86", 2.2); box((3.0, .1, 4.6), (bx, by + 2.55, 3.0), mat=dg, bevel=0); [box((.14, .2, 4.7), (bx + x, by + 2.45, 3.0), mat=m["brass"], bevel=.02) for x in (-1.5, 0, 1.5)]; [box((2.0, .1, 3.4), (bx + x, by + 2.55, 3.6), mat=glow("s7win", "#ffb866", 1.1), bevel=0) for x in (-6.1, -3.05, 3.05, 6.1)]
    tower(bx + .5, by + 6, 21, 20, 118, 0, "#cdbcb4"); quad(15, 4.7, (bx + .5, by + 5.0, 108), (0, 0, 0), pic("s_bank", .4, emit=2.4, alpha=True)); box((21.4, .8, 9), (bx + .5, by + 5.4, 108), mat=surf("s7crown", "#7a1c1c", .5, dirt=.1), bevel=.1)
    for i, (x, y, w, d, h, k) in enumerate(((-40, 44, 20, 16, 74, 1), (-62, 60, 24, 20, 106, 2), (36, 44, 18, 18, 60, 2), (60, 70, 26, 22, 128, 1), (-21, 46, 13, 14, 34, 1), (24, 30, 10, 14, 20, 2), (-92, 50, 26, 20, 60, 0), (95, 60, 30, 22, 84, 0), (-46, 24, 18, 14, 16, 1), (52, 24, 20, 14, 18, 0))): tower(x, y, w, d, h, k, ("#a08a94", "#8f8090", "#b09a8c", "#84788c")[i % 4], i % 3 != 1)
    # palms, lamp posts, a car at the kerb
    for i, (x, y, s) in enumerate(((-6.2, 17.4, 1.0), (-12.5, 17.0, 1.15), (10.6, 17.2, 1.1), (17.4, 17.6, .95), (-20, 17.2, 1.05), (25, 17.2, 1.1), (-4.6, 1.6, .95), (6.6, 1.7, 1.05), (13.4, 1.6, 1.1), (-11.5, 1.7, 1.1), (-30, 17, 1.1), (36, 17, 1.0))): FO.put_palm(1 + i % 4, (x, y, -.15), (s * .78, s * .78, s * 1.55), 77 * i)
    [TW.lamppost().put((x, y, 0), (0, 0, a)) for x, y, a in ((-8.6, 16.6, 0), (8.2, 16.6, 0), (-7.6, 1.9, 180), (9.4, 1.9, 180))]
    import car7
    c = car7.roadster(); c.rotation_euler = (0, 0, math.radians(90)); c.location = (4.9, 4.1, -.15); c.scale = (1.05,) * 3
    c = car7.roadster(); c.rotation_euler = (0, 0, math.radians(-90)); c.location = (-9.6, 13.8, -.15)
    B0 = Vector((0, 0, 0)); booth(m)
    def ph(hs):
        with Bag("ph%d" % hs) as b: payphone(m)
        for o in b.c.objects: o.location = Vector(o.location) + Vector(PHONE)
    ph(1)
    def wh_():
        with Bag("dwb") as b: dialwheel(m)
        for o in b.c.objects: o.location = Vector(o.location) + Vector(DC)
    add("dial", wh_)
    def hk():
        with Bag("hsb") as b: handset(m)
        for o in b.c.objects: o.location = Vector(o.location) + Vector((PHONE[0] - .30, PHONE[1] - .13, PHONE[2] + .13))
    add("hook", hk)
    bin_ = surf("s7bin", "#2f5a4a", .5, coat=.3, dirt=.25); lathe([(0, .27), (.05, .29), (.80, .31), (.84, .33), (.88, .31), (.88, .25)], bin_, "z", 40).location = (-1.75, .9, 0)
    sunset(.95); so = sun(SUNS, 5.5, "#ffa050", .9); area((-1.6, -4.2, 3.4), (.0, .3, 1.4), 2.6, 120, "#ffd6b0"); area((2.6, -3.0, 2.2), (.1, .4, 1.3), 1.6, 40, "#c8b8ff"); [setattr(q, "visible_glossy", False) for q in bpy.data.objects if q.type == "LIGHT" and q.name.startswith("area")]; pt = point((0, -.1, 2.30), 26, "#ffe0b0", .16); pt.visible_glossy = False; return picker(G, tuple(SUNS)), dict(Q, bounces=6, trans=5, spp=16)


C = {"a": ((-.42, -3.75, 1.42), (.10, .4, 1.56), 34, "dial"), "b": ((-1.9, -3.0, .55), (.9, 10, 8.5), 24, "dial"), "c": ((DC[0] - .10, DC[1] - 1.05, DC[2] + .06), (DC[0] - .03, DC[1], DC[2] - .02), 40, ""), "d": ((1.9, -2.3, 1.2), (.0, .3, 1.42), 30, "dial.hook"), "e": ((.1, -1.55, 1.36), (.25, .4, 1.22), 34, "dial.hook")}
if __name__ == "__main__": preview(C, build, sys.argv[1:], pre="st")
