"""Picture 26, rendered frame by frame: red scissors glide through sea-blue wrapping paper, which opens to both sides like the water at his nose.
wrap7.py <scale> <spp> <folder> <n frames> [first] [step] [test.png]"""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/ship"]
import plan
sys.path[:0] = ["/home/claude/jet/" + p for p in ("sub", "car", "train", "world", "shots")]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
TEX = "/home/claude/jet/ship/tex/wrap.png"


def paint():
    """Gift paper: rows of white waves and little red ships on sea blue."""
    sys.path.append("/home/claude/jet/art"); import skia; from ink import Art, rrect, poly, smooth
    a = Art(12, 25, 0, 0, 110, "#1687a8"); r = np.random.default_rng(2)
    for j in range(26):
        for i in range(-1, 9):
            x, y = i * 1.6 + (.8 if j % 2 else 0), j * 1.0 + .4
            if (i + 2 * j) % 5 == 2 and j % 2 == 0: a.fill(poly([(x - .42, y - .02), (x + .42, y - .02), (x + .26, y + .26), (x - .26, y + .26)]), "#e8452c"); a.fill(rrect(x - .18, y - .24, .30, .22, .03), "#ffffff"); a.fill(rrect(x - .02, y - .40, .10, .18, .02), "#ffd23f")
            else: a.line([(x - .55, y + .10), (x - .28, y - .10), (x, y + .10), (x + .28, y - .10), (x + .55, y + .10)], .12, "#e9f7fa", taper=None)
    a.surf.makeImageSnapshot().save(TEX)


YS = lambda u: -.42 + .98 * (u * .86 + .14 * u * u * (3 - 2 * u))                    # where the blades meet, along the paper


def paper(me, side, ys, X, Y, t):
    """One half of the sheet at this moment."""
    d = np.maximum(0, ys - Y); k = np.clip(d / .75, 0, 1); gap = .115 * np.sin(np.pi / 2 * np.clip(d / .42, 0, 1)) ** 1.0; lift = .150 * np.clip(d / .30, 0, 1) ** 1.3 * np.exp(-1.1 * np.maximum(0, d - .55)); q = np.abs(X); e = np.exp(-(q / .16)); wob = .012 * np.sin(9 * Y + 5 * t + side) * np.clip(d / .3, 0, 1) * np.exp(-q / .3); front = .016 * np.exp(-((Y - ys - .05) / .07) ** 2) * np.exp(-(q / .10) ** 2)
    x = X + side * gap * np.exp(-q / .34); z = .004 + lift * e + wob + front; x = x + side * lift * .55 * e * e; me.vertices.foreach_set("co", np.stack([x, Y, z], -1).ravel().astype(np.float32)); me.update()


def main():
    sc, spp, out, n = float(A[1]), int(A[2]), A[3], int(A[4]); first = int(A[5]) if len(A) > 5 else 0; step = int(A[6]) if len(A) > 6 else 1; test = A[7] if len(A) > 7 else None; s = plan.S["26"]
    if not os.path.exists(TEX): paint()
    reset(); P = picture("wpap", TEX, .38, coat=.35); back = surf("wback", "#eef6f8", .5); wood = surf("wtab", "#a8683a", .42, coat=.4, dirt=.12, var=.18, bump="wood", bstr=.10); red = surf("wred", "#e2381e", .18, coat=1.0, dirt=.02, var=.02); steel = surf("wst", "#d8dee6", .14, metal=1.0, dirt=.03); gold = surf("wgo", "#ffc83a", .3, coat=.8, dirt=.02); white = surf("wwh", "#fbfbf8", .3, coat=.6, dirt=.02)
    for i in range(-6, 7): box((.235, 5, .05), (i * .24, 0, -.030), mat=wood, bevel=.006)
    nx, ny = 46, 170; H = []
    for side in (-1, 1):
        q = np.linspace(0, 1, nx) ** 1.7 * .52; y = np.linspace(-1.25, .86, ny); X, Y = np.meshgrid(side * q, y); V = np.stack([X, Y, 0 * X], -1).reshape(-1, 3); F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; F = F if side > 0 else [f[::-1] for f in F]; UV = np.stack([.5 - X / 1.04, 1 - (Y + 1.25) / 2.11], -1).reshape(-1, 2); o = mesh("half%d" % side, [tuple(v) for v in V], F, P, smooth=60, uv=[tuple(UV[k]) for f in F for k in f]); H.append((o, side, X, Y))
    e = bpy.data.objects.new("sc", None); bpy.context.scene.collection.objects.link(e); L0 = set(bpy.data.objects)
    arms = []
    for d in (-1, 1):
        b0 = set(bpy.data.objects); T = [(-.012, -.10), (.020, -.10), (.024, .06), (.012, .24), (.001, .385), (-.006, .30), (-.012, .10)]; T = [(d * x, y) for x, y in T]; m_ = len(T); zt = .0045; z0 = .002 * d
        V = [(x, y, z0 + zt) for x, y in T] + [(x, y, z0 - zt) for x, y in T]; F = [tuple(range(m_)), tuple(range(2 * m_ - 1, m_ - 1, -1))] + [(i, m_ + i, m_ + (i + 1) % m_, (i + 1) % m_) for i in range(m_)]; mesh("blade", V, F, steel)
        c = (d * -.062, -.265); r = (.056, .082); tube([(c[0] + r[0] * math.cos(t) * (1 + .10 * math.sin(t)), c[1] + r[1] * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)], .017, red, cyclic=True, res=8, u=3); tube([(d * .006, -.06, 0), (d * -.004, -.12, 0), (d * -.026, -.18, 0), (d * -.040, -.205, 0)], .019, red, res=8, u=6); p = bpy.data.objects.new("arm%d" % d, None); bpy.context.scene.collection.objects.link(p); p.parent = e
        for o in bpy.data.objects:
            if o not in b0 and o is not p and o.parent is None: o.parent = p
        arms.append((p, d))
    s0 = set(bpy.data.objects); cyl(.016, .022, (0, 0, .004), mat=gold, n=30, bevel=.003); [setattr(o, "parent", e) for o in bpy.data.objects if o not in s0 and o.parent is None]
    # things on the table: a spool of ribbon, a finished parcel, tape
    cyl(.10, .11, (-.68, .10, .05), mat=red, n=48, bevel=.004); cyl(.115, .012, (-.68, .10, .112), mat=white, n=48); cyl(.115, .012, (-.68, .10, .0), mat=white, n=48); box((.34, .34, .26), (.74, -.34, .13), (0, 0, 14), P, .008); box((.05, .346, .266), (.74, -.34, .13), (0, 0, 14), red, .004); box((.346, .05, .266), (.74, -.34, .13), (0, 0, 14), red, .004); [ball(.055, (.74 + dx, -.34 + dy, .285), red, scale=(1.5, .8, .7)) for dx, dy in ((-.05, .01), (.05, -.01))]
    world_gradient("#e8e2d4", "#cfd8dc", "#8a6a4a", .55); sun(Vector((-.45, -.55, -.80)), 3.6, "#ffe6bc", 2.0); area((-1.0, 1.0, 1.2), (0, .1, 0), .8, 22, "#fff2dc"); area((1.1, -.8, 1.3), (0, .1, 0), .8, 14, "#d8ecff"); D = "/home/claude/jet/ship/" + out; os.makedirs(D, exist_ok=True); W, Hh = int(round(540 * sc)) * 2, int(round(960 * sc)) * 2; cycles(W, Hh, spp, bounces=5, diffuse=3, glossy=3, trans=2); bpy.context.scene.cycles.adaptive_threshold = .06
    json.dump(dict(n=n), open(D + "/meta.json", "w")); json.dump(n, open(D + "/n.json", "w")); hand = []
    for i in range(first, n, step):
        p = f"{D}/{i:03d}.exr"
        if os.path.exists(p) and not test: continue
        u = i / (n - 1); t = u * (s.t1 - s.t0); ys = YS(u); [paper(o.data, q, ys, X, Y, t) for o, q, X, Y in H]; op = 3.4 + .7 * math.sin(7 * t); e.location = (0, ys - .13, .020); e.rotation_euler = (math.radians(-1.5), 0, 0)
        for a, d in arms: a.rotation_euler = (math.radians(-4.2 if d > 0 else 1.0), 0, math.radians(-d * op))
        c = s.camera(s.t0 + t * .9999, W, Hh); o = set_cam(dict(loc=list(map(float, c.loc)), target=list(map(float, c.loc + c.f)), lens=float(s.pose(u)[2]), W=W, H=Hh, roll=0.0)); o.data.clip_start = .02; t0 = time.time()
        if test: K.render(test); print("test", time.time() - t0); return
        plate(p + ".part"); os.replace(p + ".part", p); print("WRAP", i, round(time.time() - t0, 1), flush=True)
    print("WRAPDONE", flush=True)


if __name__ == "__main__": main()
