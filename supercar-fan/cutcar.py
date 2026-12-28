"""Set: the fan car sliced open lengthways on a strip of road: seats, engine, the channel from the floor up to the fan.   Lens on the +x side."""
import sys
sys.path[:0] = ["/home/claude/jet/car"]
from town import *
import town as TW, car3d, body as B, cliff
from skimage.measure import find_contours

CH = [(.62, .125, .09), (.10, .130, .095), (-.42, .150, .11), (-.86, .22, .14), (-1.20, .38, .185), (-1.50, .55, .225), (-1.80, .655, .252)]      # channel: y, z of its middle, radius


def build(quick=False):
    M = car3d.mats(); T = TW.mats(); d = B.make("w", .0125 if not quick else .02, hole=1, tag="_hole"); d = {k: v.copy() for k, v in d.items()}
    # keep the far half only
    V, F = d["V"], d["T"]; F = F[(V[F][:, :, 0] < 1e-4).all(1)]; d["T"] = F; car3d.shell(d, car3d.skin("skin_cut", "#f4f3ee", "#ff7a1a", stripe=((.235, .262, "#ff7a1a"),), inner="#5b6070"))
    # the cut edge: a band along the outline at x = 0
    c = B.Car("w"); y = np.arange(c.tail - .05, c.nose + .06, .008, np.float32); z = np.arange(.08, 1.44, .008, np.float32); Y, Z = np.meshgrid(y, z, indexing="ij"); D = c.f(np.zeros_like(Y), Y, Z, hole=1); sec = surf("section", "#ff7a1a", .45, coat=.3, dirt=0, var=0); mk = lambda P, nm, mat, dp=.0: None
    for q in find_contours(D, 0.0):
        P = np.stack([y[0] + q[:, 0] * .008, z[0] + q[:, 1] * .008], 1)
        if len(P) < 60: continue
        t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.stack([t[:, 1], -t[:, 0]], 1); m = P + n * .012; v = c.f(np.zeros(len(P), np.float32), m[:, 0].astype(np.float32), m[:, 1].astype(np.float32), hole=1); n = np.where((v > 0)[:, None], -n, n); I = P + n * .034; k = len(P)
        R = [[(.004, *P[i]), (.004, *I[i])] for i in range(k)]; o = rows_mesh(R, "sec", [sec], closed=False); R = [[(.004, *I[i]), (-.05, *I[i])] for i in range(k)]; rows_mesh(R, "sec2", [sec], closed=False)
    # cabin: one seat, dash, wheel; the bulkhead
    lea = M["leat"]; car3d.seat(M, 0, .16, lea, 1.0, .20); car3d.seat(M, -.43, -.32, lea, .82, .22); car3d.steering(M, 0, .60, .73); box((.70, 1.96, .045), (-.36, .05, .195), mat=M["carp"], bevel=0); box((.72, .06, .84), (-.36, -.70, .58), (-10, 0, 0), M["leab"], .02)
    a = np.linspace(math.radians(-30), math.radians(170), 10); R = np.array([[(x, .95 + .23 * math.cos(t) - .02 * x * x, .64 + .17 * math.sin(t) - .05 * x * x) for t in a] for x in np.linspace(-.74, .0, 8)]); rows_mesh(R, "dash", [M["leab"]], closed=False, smooth=60)
    # engine above the channel
    box((.40, .62, .26), (-.10, -1.02, .92 - .10), mat=M["steel"], bevel=.025); [cyl(.040, .10, (-.10, -1.24 + .112 * k, 1.00), mat=M["chrome"], n=20, r2=.055) for k in range(5)]; box((.20, .60, .10), (-.10, -1.02, .94), mat=M["oran"], bevel=.03)
    # the channel: half a pipe, open toward the lens, its inside lit blue by the film
    C_ = curve_pts([(p[0], p[1], p[2]) for p in CH], 8); C_ = np.array(C_); t = np.gradient(C_[:, :2], axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1); th = np.linspace(0, math.pi, 22); duct = surf("chan", "#7fd0f2", .35, coat=.4, dirt=0, var=.02); out_ = surf("chano", "#3b6f8c", .4, dirt=0, var=.02)
    for off, mat in ((0, duct), (.022, out_)):
        R = [[(-(C_[i, 2] + off) * math.sin(q) * 1.0, C_[i, 0] + n[i, 0] * (C_[i, 2] + off) * math.cos(q), C_[i, 1] + n[i, 1] * (C_[i, 2] + off) * math.cos(q)) for q in th] for i in range(len(C_))]; rows_mesh(R, "chan", [mat], closed=False, smooth=60)
    for s in (-1, 1):
        R = [[(.004, C_[i, 0] + s * n[i, 0] * C_[i, 2], C_[i, 1] + s * n[i, 1] * C_[i, 2]), (.004, C_[i, 0] + s * n[i, 0] * (C_[i, 2] + .026), C_[i, 1] + s * n[i, 1] * (C_[i, 2] + .026))] for i in range(len(C_))]; rows_mesh(R, "chs", [sec], closed=False)
    # fan: half the ring; the film draws the turning blades
    car3d.fan_ring(M, half=True)
    for w, (y_, r), x in ((.27, B.FA, -.855), (.34, B.RA, -.865)):
        b4 = set(bpy.data.objects); car3d.wheel(M, r, w, -1, "w"); [setattr(o, "location", Vector(o.location) + Vector((x, y_, r))) for o in bpy.data.objects if o not in b4]
    car3d.lights(M, B.make("w", .0125 if not quick else .02, hole=1, tag="_hole"), "w"); bpy.context.view_layer.update(); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type == "MESH" and o.name.split(".")[0] not in ("shell", "box") and sum((o.matrix_world @ Vector(q)).x for q in o.bound_box) / 8 > .35]
    # road slab, sliced in front of the car
    asp = cliff.asphalt(); X0 = 1.25; box((9.0, 60, .16), (X0 - 4.5, 0, -.08), mat=asp, bevel=0); wh = surf("rline", "#f7f3e8", .6, dirt=.3, var=.05)
    for k, (h, c_) in enumerate(((.10, "#4a4a50"), (.16, "#8c7a62"), (.34, "#a8713f"), (.9, "#7d4f2c"))): z = -.0 - sum((.10, .16, .34, .9)[:k]); box((.5, 60, h), (X0 - .25 + .002 * (4 - k), 0, z - h / 2 - .002), mat=surf("lay%d" % k, c_, .9, dirt=.3, var=.25, scale=.3), bevel=0)
    for q in np.arange(-28, 28, 3.4): box((.10, 1.7, .004), (-2.6, q, .003), mat=wh, bevel=0)
    box((.44, 60, .66), (-4.9, 0, .30), mat=T["wall"], bevel=.03); box((.56, 60, .10), (-4.9, 0, .66), mat=T["stone"], bevel=.02); p = TW.plants(); r = random.Random(3)
    for i, q in enumerate(np.arange(-26, 26, 5.2)): leafy(p[("pine", "bou", "cyp", "gin")[i % 4]][0], (-6.2, q, -.6 if i % 2 == 0 else .3), (.62, .9, .6, .9)[i % 4], 60 * i)
    x = -np.geomspace(6, 7000, 90); y = np.concatenate([-np.geomspace(5000, 120, 30), np.linspace(-110, 110, 60), np.geomspace(120, 5000, 30)]); X, Y = np.meshgrid(x, y); grid("sea", np.stack([X, Y, np.full_like(X, -22.0)], -1), sea_mat(), attrs=dict(near=np.zeros_like(X)), flip=True)
    o = cliff.far("a", 700, -900, 900, 210, 3, ("#5f7a5a", "#7f9468", "#a89a78"), z0=-24); o.rotation_euler = (0, 0, math.pi / 2); o = cliff.far("b", 1700, -2600, 2200, 520, 5, ("#6a8a8c", "#84a09a", "#a8b4a8"), z0=-24); o.rotation_euler = (0, 0, math.pi / 2)
    sky(1.0); sun(Vector((-.55, -.30, -.78)).normalized(), 4.6, "#ffedcf", 1.0); area((4.6, 1.2, 2.0), (0, -.2, .5), 2.6, 120, "#fff4e4")
    return (lambda v: None), dict(bounces=5, diffuse=3, glossy=3, thr=.05, spp=18)
