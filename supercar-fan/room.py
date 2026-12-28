"""Set: the mayor's living room with a hungry vacuum cleaner."""
import sys
sys.path[:0] = ["/home/claude/jet/car"]
from town import *
import town as TW, car3d
import props3d as PR
VAC = (.98, -.95)                                        # the vacuum cleaner; its hose starts at (x - .05, y, .34)


def wallpaper():
    p = T4 + "wallp.png"
    if not os.path.exists(p):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (1024, 1024), "#e8c26a"); d = ImageDraw.Draw(im)
        for i in range(8): d.rectangle((i * 128, 0, i * 128 + 63, 1023), fill="#f2d48a"); d.line((i * 128 + 96, 0, i * 128 + 96, 1023), fill="#c99a3a", width=4)
        for i in range(8):
            for j in range(8): x, y = i * 128 + 31, j * 128 + (64 if i % 2 else 0) + 20; d.ellipse((x - 9, y - 14, x + 9, y + 14), fill="#b5472f"); d.ellipse((x - 24, y - 6, x - 8, y + 6), fill="#4f8a5a"); d.ellipse((x + 8, y - 6, x + 24, y + 6), fill="#4f8a5a")
        im.save(p)
    return p


def build(quick=False):
    M = car3d.mats(); T = TW.mats(); wp = wallpaper(); paper = picture("wallp", wp, .85); wood = surf("rwood", "#8a5a34", .30, coat=.4, dirt=.1, var=.16, bump="wood", bstr=.08); dark = surf("rdark", "#5a341e", .35, coat=.4, dirt=.1, var=.12, bump="wood", bstr=.08); white = T["white"]
    for i, x in enumerate(np.arange(-3.4, 3.4, .22)): box((.216, 6.4, .04), (x, -2.4, -.02), mat=surf("pl%d" % (i % 3), ("#9a683c", "#8a5a34", "#a8744a")[i % 3], .28, coat=.5, dirt=.08, var=.12, bump="wood", bstr=.06), bevel=.003)
    # back wall with a window on the left, side walls
    U = lambda x0, x1, z0, z1: mesh("wl", [(x0, .8, z0), (x1, .8, z0), (x1, .8, z1), (x0, .8, z1)], [(0, 1, 2, 3)], paper, uv=[(x0 / 1.6, z0 / 1.6), (x1 / 1.6, z0 / 1.6), (x1 / 1.6, z1 / 1.6), (x0 / 1.6, z1 / 1.6)]); wx0, wx1, wz0, wz1 = -1.72, -.62, .95, 2.35
    U(-3.4, wx0, 0, 3.4); U(wx1, 3.4, 0, 3.4); U(wx0, wx1, 0, wz0); U(wx0, wx1, wz1, 3.4)
    for s in (-1, 1): mesh("ws", [(s * 2.7, .8, 0), (s * 2.7, -5.6, 0), (s * 2.7, -5.6, 3.4), (s * 2.7, .8, 3.4)], [(0, 1, 2, 3)], paper, uv=[(0, 0), (4, 0), (4, 2.1), (0, 2.1)])
    box((6.8, 7, .1), (0, -2.4, 3.42), mat=white, bevel=0); box((6.8, .06, .20), (0, .77, .10), mat=white, bevel=.012); box((6.8, .10, .10), (0, .75, 3.32), mat=white, bevel=.02)
    for x in (wx0, wx1, (wx0 + wx1) / 2): box((.07, .12, wz1 - wz0), (x, .78, (wz0 + wz1) / 2), mat=white, bevel=.01)
    for z in (wz0, wz1, wz0 + .92): box((wx1 - wx0 + .07, .12, .07), ((wx0 + wx1) / 2, .78, z), mat=white, bevel=.01)
    box((wx1 - wx0 + .3, .26, .05), ((wx0 + wx1) / 2, .70, wz0 - .05), mat=white, bevel=.01); red = surf("rcur", "#b5281f", .8, dirt=.08, var=.08)
    for s, x in ((-1, wx0 - .10), (1, wx1 + .10)): t = np.linspace(0, 1, 40); rows_mesh([[(x + s * (.30 * u - .12) * 1.0, .66 + .045 * math.sin(u * 28), z) for u in t] for z in np.linspace(.35, 2.62, 12)], "cur", [red], closed=False, smooth=60)
    rod((wx0 - .5, .64, 2.66), (wx1 + .5, .64, 2.66), .02, T["brass"]); [ball(.045, (x, .64, 2.66), T["brass"], seg=16) for x in (wx0 - .5, wx1 + .5)]
    # rug, armchair, table with a lamp, portrait, plant
    rug = surf("rrug", "#a82a28", .95, dirt=.05, var=.10); box((2.9, 2.2, .025), (.15, -1.15, .012), mat=rug, bevel=.01); box((2.6, 1.9, .027), (.15, -1.15, .013), mat=surf("rrug2", "#e8c26a", .95, dirt=.05), bevel=.01); box((2.44, 1.74, .029), (.15, -1.15, .014), mat=rug, bevel=.01)
    gr = surf("rchair", "#2f6b5a", .75, dirt=.06, var=.06, bump="orange", bstr=.1); cx, cy = -1.45, -.05; [box(q, p, r, gr, .09, 5) for q, p, r in (((.86, .80, .30), (cx, cy, .36), (0, 0, 0)), ((.86, .24, .95), (cx, cy + .36, .78), (-8, 0, 0)), ((.20, .78, .50), (cx - .46, cy - .02, .50), (0, 0, 0)), ((.20, .78, .50), (cx + .46, cy - .02, .50), (0, 0, 0)))]; [cyl(.03, .20, (cx + a * .38, cy + b * .32, .10), mat=dark, n=16) for a in (-1, 1) for b in (-1, 1)]
    tx, ty = 1.72, .30; cyl(.34, .04, (tx, ty, .66), mat=dark, n=48, bevel=.012); cyl(.04, .64, (tx, ty, .33), mat=dark, n=20); cyl(.22, .04, (tx, ty, .02), mat=dark, n=36, bevel=.012); cyl(.09, .20, (tx, ty, .78), mat=T["brass"], n=28, r2=.05, bevel=.01); rod((tx, ty, .86), (tx, ty, 1.12), .014, T["brass"]); sh = surf("rshade", "#fff0cf", .9, dirt=0, var=0); car3d.lathe([(1.06, .27), (1.40, .17)], glow("rshg", "#ffdf9a", 1.5), "z", 48, name="shade").location = (tx, ty, 0); point((tx, ty, 1.25), 38, "#ffd08a", .10)
    quad(.86, 1.10, (.78, .765, 1.98), (0, 0, 0), picture("s_mayor", T4 + "s_mayor.png", .4, coat=.3)); [box(q, p, mat=T["brass"], bevel=.014) for q, p in (((1.02, .06, .09), (.78, .76, 2.56)), ((1.02, .06, .09), (.78, .76, 1.40)), ((.09, .06, 1.25), (.31, .76, 1.98)), ((.09, .06, 1.25), (1.25, .76, 1.98)))]; pot_tree("lemon", (2.25, -.35, 0), .95)
    # the vacuum cleaner: a fat red cylinder on wheels with a chrome belt
    x, y = VAC; body = surf("rvac", "#d8261c", .22, coat=1.0, dirt=.03, var=.03); car3d.lathe([(-.34, .0), (-.335, .10), (-.30, .165), (-.22, .195), (.18, .195), (.27, .17), (.32, .10), (.33, .0)], body, "x", 56, name="vac", smooth=50).location = (x, y, .24); [car3d.lathe([(q, .199), (q + .05, .199)], M["chrome"], "x", 56).__setattr__("location", (x, y, .24)) for q in (-.20, .12)]; [cyl(.085, .05, (x + a, y + b, .085), (90, 0, 0), M["rub"], n=32, bevel=.012) for a in (-.2, .2) for b in (-.17, .17)]; tube([(x - .15, y, .43), (x - .12, y, .53), (x + .10, y, .53), (x + .13, y, .43)], .018, M["blk"], res=6, u=3); cyl(.075, .07, (x - .335, y, .27), (0, 90, 0), M["blk"], n=28, bevel=.01); box((.05, .05, .02), (x + .20, y, .44), mat=M["oran"], bevel=.006)
    P = TW.plants(); [leafy(P["bou"][k], (wx0 + .3 + .5 * k, 1.35, .72), .45, 40 * k) for k in range(2)]; x = np.linspace(-900, 900, 60); y_ = np.geomspace(14, 6000, 80); X, Y = np.meshgrid(x, y_); grid("sea", np.stack([X * np.maximum(1, Y / 500), Y, np.full_like(X, -14.0)], -1), sea_mat(), attrs=dict(near=np.exp(-(Y - 14) / 30))); import cliff; cliff.far("a", 500, -900, 700, 190, 3, ("#5f7a5a", "#7f9468", "#a89a78"), z0=-15); cliff.far("b", 1500, -2300, 1900, 460, 5, ("#6a8a8c", "#84a09a", "#a8b4a8"), z0=-15)
    TW.SUN = Vector((.45, -.62, -.64)).normalized(); sky(1.0); sun(TW.SUN, 6.0, "#ffe6bd", .7); area((-.5, -4.8, 3.0), (.1, 0, 1.0), 2.6, 150, "#ffeed4"); area((2.3, -2.4, 2.6), (0, -.4, 1.0), 1.4, 40, "#ffe0b0")
    return (lambda v: None), dict(bounces=6, diffuse=4, glossy=3, thr=.05, spp=14)
