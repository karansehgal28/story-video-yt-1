"""Set: the street with the cafe above the harbour.   build() -> pick(variant), quality.
Variants of the parked car: none | parked (tail toward -y at PK)."""
import sys
sys.path[:0] = ["/home/claude/jet/car"]
from town import *
import town as TW

PK = (0.35, 0.0)                                   # where the fan car stands on hair dryer day (its middle)
WX = 4.10                                          # sea wall
AW = dict(y=1.0, w=9.2, d=3.2, z=3.55, drop=.95)   # the cafe's awning
TABLES = [(-4.3, -2.4), (-6.0, -.6), (-4.2, .9), (-6.1, 2.6), (-4.3, 4.3)]
SEAT = [(tx + sx, ty + sy) for tx, ty in TABLES for sx, sy in ((-.15, -.72), (.12, .74))]


STOOL = (.15, -3.45)                               # the customer's seat in front of the fan, top at z .60


def stool(M, x, y):
    """Barber's stool: red cushion on a chrome post."""
    import car3d; m = car3d.mats(); red = surf("stred", "#c4161c", .32, coat=.5, dirt=.05); cyl(.25, .13, (x, y, .535), mat=red, n=64, bevel=.045); cyl(.262, .035, (x, y, .470), mat=m["chrome"], n=64, bevel=.012); cyl(.045, .40, (x, y, .25), mat=m["chrome"], n=32); cyl(.20, .045, (x, y, .0225), mat=m["chrome"], n=64, bevel=.018, r2=.15)


def shore(y):
    """x of the waterline."""
    return np.where(y < 34, WX + .4, WX + .4 + 1.15 * np.maximum(0, y - 34) ** .92)


def hill(x, y):
    """Ground of the town's hill."""
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.maximum(-(x + 17) * 1.0, (y - 36) * .62) ; side = ss(-2, 26, shore(y) - x); h = 74 * ss(0, 210, d) + 9 * fbm(x, y, .02, 71, 4) * ss(2, 40, d); return h * side - 2.6 * (1 - side) + .0


def build(quick=False):
    M = mats(); P = plants(); r = random.Random(2); g = np.random.default_rng(6); G = {}
    # ground: street, pavement, sea wall, quay
    box((7.2, 74, .3), (.45, 0, -.15), mat=stones(), bevel=0); box((5.4, 74, .3), (-5.6, 0, -.03), mat=stones("slabs", "#d9c7a4", "#efe2c6", "#8c7a5c", 2.6, .5, strength=.4), bevel=.02); box((.22, 74, .3), (-2.95, 0, -.02), mat=M["stone"], bevel=.025)
    box((.46, 74, .72), (WX, 0, .30), mat=M["wall"], bevel=.03); box((.62, 74, .10), (WX, 0, .70), mat=M["stone"], bevel=.03); box((.5, 74, 4.0), (WX + .1, 0, -2.0), mat=M["wall"], bevel=0); box((3.0, 9.0, .22), (WX + 1.9, 11.5, -1.0), mat=M["wood"], bevel=.02)
    for y in (7.5, 11.5, 15.5): [cyl(.13, 2.4, (WX + q, y, -1.3), mat=M["wood"], n=16) for q in (.8, 3.2)]
    # the post the seagull sits on, and two more
    for x, y, h in ((WX + 1.25, 2.3, 1.34), (WX + 1.9, 5.4, .75), (WX + 1.5, -3.2, .9)): cyl(.12, h + 2.6, (x, y, (h - 2.6) / 2), mat=M["wood"], n=20, bevel=.02); cyl(.135, .10, (x, y, h - .02), mat=M["white"], n=20, bevel=.02); cyl(.137, .16, (x, y, h - .45), mat=M["red"], n=20)
    # house fronts on the left, all looking at the sea
    F = [(-20.0, 8.6, 3, "#e9a7a0", "#2f6b4f", "door", 5), (-11.4, 8.4, 4, "#f2c879", "#1d4fa0", "shop", 7), (-3.0 + 4.0, 9.6, 3, "#e9c39a", "#1f6b4a", "shop", 11), (9.8, 7.8, 4, "#f7ecd2", "#2f7f86", "shop", 8), (17.6, 7.6, 3, "#e07a52", "#2f6b4f", "door", 3), (25.4, 7.8, 4, "#f6d56a", "#7a3a24", "door", 13), (33.2, 7.6, 3, "#efb3a4", "#1d4fa0", "door", 2)]
    for y, w, fl, c, sh, gr, sd in F: house(sd, w, 9.0, fl, c, sh, gr).put((-8.3, y, 0), (0, 0, 90))
    for x, w, fl, c, sh, sd in ((-6.2, 7.6, 3, "#f2c879", "#2f6b4f", 21), (1.4, 7.2, 4, "#e88f6a", "#1d4fa0", 23)): house(sd, w, 8, fl, c, sh, "door").put((x + 2, 43 + .6 * (x + 6), 1.2), (0, 0, 0))
    for x, w, fl, c, sh, sd in ((-6.0, 8.0, 3, "#e9a7a0", "#1f6b4a", 31), (2.2, 8.0, 3, "#f6e2b0", "#2f7f86", 33)): house(sd, w, 8, fl, c, sh, "door").put((x, -31.0, 0), (0, 0, 180))
    box((22, 9.5, 3.2), (-1.5, 46.4, -.42), mat=M["wall"], bevel=.05); box((22.3, .5, .16), (-1.5, 41.7, 1.22), mat=M["stone"], bevel=.03); [pot_tree(k, (x, 41.0, .0), 1.3) for x, k in ((-8, "lemon"), (-3.2, "bou"), (1.2, "lemon"), (5.0, "gin"))]          # the end of the street stands on a terrace
    # cafe: awning, name, lamps, tables, chairs, pots
    awning(AW["w"], AW["d"], AW["z"], AW["drop"], (-8.24, AW["y"], 0), (0, 0, 90)); quad(4.6, .88, (-8.12, 1.0, 4.02), (0, 0, 90), picture("s_caffe", T4 + "s_caffe.png", .5, alpha=True)); quad(2.3, .96, (-8.12, 9.8, 3.62), (0, 0, 90), picture("s_barber", T4 + "s_barber.png", .5, alpha=True)); quad(2.6, .95, (-8.12, -11.4, 3.62), (0, 0, 90), picture("s_pane", T4 + "s_pane.png", .5, alpha=True)); awning(6.6, 1.5, 3.25, .5, (-8.24, 9.8, 0), (0, 0, 90), ("cream", "green"), .36); awning(7.0, 1.5, 3.25, .5, (-8.24, -11.4, 0), (0, 0, 90), ("cream", "pot"), .4)
    z = -8.05                                                            # the barber's pole
    R = [[(z + .11 * math.cos(t), 6.6 + .11 * math.sin(t), h) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)] for h in np.linspace(1.5, 2.5, 40)]; rows_mesh(R, "pole", [M["red"], M["cream"], surf("tblue", "#1d4fa0", .5)], lambda i, j: (0, 1, 2, 1)[((i + j * 40 // 24) // 5) % 4], smooth=60); [ball(.13, (z, 6.6, h), M["brass"]) for h in (1.46, 2.54)]
    for (x, y) in TABLES: table().put((x, y, .12), (0, 0, r.uniform(0, 360)))
    for i, (x, y) in enumerate(SEAT): t = TABLES[i // 2]; chair().put((x, y, .12), (0, 0, math.degrees(math.atan2(t[1] - y, t[0] - x)) + 90 - 180 + 0))
    for x, y, k in ((-3.35, -4.6, "lemon"), (-3.35, 6.2, "lemon"), (-7.6, -4.3, "bou"), (-7.6, 6.0, "gin"), (-3.35, 13.6, "lemon"), (-3.35, -8.0, "gin"), (-7.7, 13.9, "bou"), (-3.35, 21.0, "lemon")): pot_tree(k, (x, y, .12), 1.0)
    for y in (-14, -6.2, 8.4, 20.0): lamppost().put((WX - .62, y, 0), (0, 0, 180))
    for y, s in ((-9.0, 1.0), (15.0, 1.1), (27.0, 1.2)): bunting((-8.2, y, 6.0 * s), (WX - .62, y + 2.0, 3.6), 1.0, 20)
    for y, zz, s in ((5.6, 4.6, 1.5), (14.0, 3.6, 1.3), (-7.2, 4.4, 1.4)): [leafy(P["bou"][k % 2], (-8.1 + .1 * k, y + (k - 1) * .75, zz - .35 * abs(k - 1)), s, 77 * k) for k in range(3)]
    # quay side: boats, sea, hill, far coast
    for i, (x, y, a, c, mst) in enumerate(((8.6, 1.4, 14, "#1d4fa0", 1), (11.5, 7.5, -20, "#d2281c", 0), (9.4, 14.5, 8, "#2f8f86", 0), (15.0, 13.0, 30, "#f0a21c", 1), (13.0, -6.0, -12, "#1f6b4a", 1), (20.5, 22.0, 12, "#1d4fa0", 1), (24.0, 4.0, 40, "#d2281c", 0), (30.0, 34.0, 20, "#f4efe2", 1))): boat(c, mst).put((x, y, -1.72), (r.uniform(-3, 3), r.uniform(-4, 4), a))
    x = np.concatenate([np.linspace(WX + .2, 60, 90), np.linspace(66, 6000, 60)]); y = np.concatenate([np.linspace(-900, -44, 30), np.linspace(-40, 330, 120), np.linspace(360, 9000, 50)]); X, Y = np.meshgrid(x, y); near = np.exp(-np.maximum(0, X - shore(Y)) / 16.0); grid("sea", np.stack([X, Y, np.full_like(X, -1.75)], -1), sea_mat(), attrs=dict(near=near))
    x = np.concatenate([np.linspace(-190, -20, 60), np.linspace(-18, 60, 60), np.linspace(64, 330, 70)]); y = np.linspace(-60, 330, 190); X, Y = np.meshgrid(x, y); Z = hill(X, Y); Z = np.where((X > -17) & (Y < 37), -3.0, Z - .02); grid("hill", np.stack([X, Y, Z], -1), rock_mat())
    keep = lambda x, y: x < float(shore(np.array(y))) - 6 and not (x > -19 and y < 52) and float(hill(np.array(x), np.array(y))) < 58
    D = slope_town((-85, 170), 4, 70 if quick else 210, 34, 250, hill, keep); church((34, 118, float(hill(34, 118)) - .3), 1.25, -14)
    n = 60 if quick else 420; x, y = g.uniform(-120, 210, n * 4), g.uniform(30, 300, n * 4); q = [i for i in range(len(x)) if x[i] < float(shore(np.array(y[i]))) - 4 and not (x[i] > -20 and y[i] < 50) and all((x[i] - a) ** 2 + (y[i] - b) ** 2 > 26 for a, b in D)][:n]; x, y = x[q], y[q]; z = hill(x, y); k = g.integers(5, size=len(x))
    for i, me in enumerate((P["cyp"][0], P["pine"][0], P["tree"][0], P["tree"][1], P["pine"][1])): FL.scatter("ht%d" % i, me, np.stack([x, y, z - .3], 1)[k == i], g.uniform(.8, 1.35, (k == i).sum()), g.uniform(0, 6.28, (k == i).sum()))
    ridge("a", 520, 120, 1500, 230, 3, ("#5f7a5a", "#7f9468", "#a89a78")); ridge("b", 1500, -300, 2600, 520, 5, ("#6a8a8c", "#84a09a", "#a8b4a8")); ridge("c", 3200, 900, 5200, 900, 8, ("#8aa8bc", "#9cb6c6", "#b4c8d2"), depth=1500)
    # the parked car
    c0 = set(bpy.data.objects); import car3d; c = car3d.white(os.environ.get("CARSTATE", "fan")); c.location = (PK[0], PK[1], 0); stool(M, *STOOL); G["parked"] = [o for o in bpy.data.objects if o not in c0]
    sky(.95); sun(SUN, 5.0, "#ffe9c6", .8)
    V = dict(none=(), parked=("parked",))

    def pick(v):
        for k, o in G.items():
            for e in o: e.hide_render = k not in V[v]
    return pick, dict(bounces=5, diffuse=2, glossy=3, thr=.055, spp=16)


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; reset(); t = time.time(); pick, q = build(quick="q" in A); print("built %.1f" % (time.time() - t), flush=True)
    C = {"20": ((-1.7, -6.6, 1.5), (-2.6, 3, 1.35), 27, "none"), "21": ((2.1, 9.5, 1.55), (-2.9, 0, 1.4), 28, "none"), "22": ((-.4, -4.4, 1.65), (5.0, 2.6, 1.75), 30, "none"), "23": ((-1.0, -7.6, 1.45), (.45, -1.5, 1.25), 32, "parked"), "49": ((.9, -5.2, 1.1), (-3.7, 1.4, 3.5), 25, "none")}
    for k in [a for a in A if a in C]:
        l, tg, f, v = C[k]; pick(v); cycles(486, 864, 12, 5, 2, 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(dict(loc=l, target=tg, lens=f, roll=0)).data.clip_end = 30000; t = time.time(); render("/home/claude/jet/car/pv/town_%s.png" % k); print(k, "%.1f" % (time.time() - t), flush=True)
