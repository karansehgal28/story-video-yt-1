"""Moving things as see-through layers: layers5.py <scale> <spp> <folder layers|layers_s> shot[@n] ...  -> <folder>/<shot>_<thing>/<i>.exr + .json {u, cam in the thing's own frame}
A few pictures per shot are enough: the film moves their pixels in 3D for the frames in between."""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/sub"]
import plan, motion5 as MO                                                # before the sets, which put other folders in front of the path
import sets5
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import craft, deep, harbor, town as TW, shop5, shop4
OUT = "/home/claude/jet/sub/" + A[3]


def hide(o): o.visible_camera = False; return o


def stage(set_, sun_):
    """Light and the big surfaces around, unseen by the lens."""
    reset(); TW._B.clear()
    if set_ == "shop":
        hide(box((16, 17, .2), (-1, -1.4, -.10), mat=surf("lgs", "#a8794c", .4, dirt=.2, coat=.4), bevel=0)); hide(box((16, .2, 5), (-1, 7, 2.5), mat=surf("lws", "#c98a52", .8), bevel=0)); hide(box((16, 17, .2), (-1, -1.4, 6.6), mat=surf("lcs", "#a8703c", .9), bevel=0)); world_gradient("#dcecf6", "#5fa6e4", "#a89878", 1.0)
        area((-3.4, -9.0, 4.6), (.2, -2.2, 1.0), 4.0, 330, "#fff0dc"); area((4.4, -8.4, 4.6), (0, -2.0, 1.0), 3.2, 210, "#ffe8cc"); area((-7.8, -3.7, 3.4), (-3.6, 1.0, 1.4), 2.6, 170, "#ffeeda"); return
    if set_ in ("deep", "void"): deep.neutral(); return hide(box((80, 80, .2), (0, 0, -.12), mat=surf("lmud", "#8f8069", .9), bevel=0)) if set_ == "deep" else None
    if set_ == "harbor": hide(box((92, 9, .2), (0, 4.5, -.12), mat=surf("lq", "#a88e70", .8), bevel=0)); hide(box((92, 1, 9), (0, 16.5, 4.5), mat=surf("lh", "#c8a890", .8), bevel=0))
    hide(box((900, 900, .2), (0, -450 if set_ == "harbor" else 0, harbor.SEA - .1 if set_ == "harbor" else -.1), mat=surf("lsea", "#14708c", .15), bevel=0)); harbor.sky(); sun(Vector(sun_).normalized(), 5.0, "#ffe9c6", .8)


def make(k, c, set_):
    if k == "y": e = craft.yellow(); return harbor.named(e) if c.get("name", 1) and plan.S["23"].t0 < 999 else e
    if k == "b": return craft.black()
    if k == "t":
        e = craft.pickup((), ())
        for s in (-1, 1): q = quad(.86, .40, (s * .934, -.08, .92), (0, 0, -90 if s < 0 else 90), picture("n_boss", shop5.T5 + "n_boss.png", .3, coat=.6, alpha=True)); q.parent = e
        return e
    if k == "w": return craft.group("wheel", lambda: craft.wheel(craft.mats(), -1))
    if k == "an":
        e = craft.group("anchor", anchor); e.scale = (1.7, 1.7, 1.7); return e
    if k == "j":
        e = craft.boat()
        for o in bpy.data.objects:
            if o.name.startswith("wsc"): o.hide_render = True
        return e


def anchor():
    """An old iron anchor lying on its side, dragged along by its chain: it moves toward +y (own frame)."""
    M = craft.mats(); m = surf("an_iron", "#6a4a3a", .65, metal=.4, dirt=.4, dirt_col="#2a1a14", var=.25, scale=.8, color2="#8a5a3c"); L = 1.25; rod((0, -.35, .30), (0, L, .40), .060, m, n=20); beam((-.42, L - .12, .39), (.42, L - .12, .39), .08, .08, m, .02); tube([(.11 * math.cos(t), L + .14 + .11 * math.sin(t), .42) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], .032, m, cyclic=True, res=3, u=2)
    P = [(0, -.35 + .10 * math.cos(q) - .10, .30 + .62 * math.sin(q)) for q in (-1.05, -.7, -.35, 0, .35, .7, 1.05)]; P = [(p[0], -.35 + .34 * (1 - math.cos(q)), .30 + .56 * math.sin(q)) for p, q in zip(P, (-1.35, -.9, -.45, 0, .45, .9, 1.35))]; tube(P, .062, m, u=3)
    for s in (-1, 1): q = P[0] if s < 0 else P[-1]; mesh("flk", [(q[0] - .16, q[1] - .06, q[2] - s * .16), (q[0] + .16, q[1] - .06, q[2] - s * .16), (q[0], q[1] + .22, q[2] + s * .04), (q[0], q[1] - .05, q[2] - s * .02)], [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)], m)
    for i in range(16):
        c = np.array([0, L + .30 + .155 * i, .43 + .006 * i ** 1.75]); t = np.linspace(0, 2 * math.pi, 14, endpoint=False); a = i % 2; tube([tuple(c + np.array([.050 * math.cos(q) * (1 - a), .10 * math.sin(q), .050 * math.cos(q) * a])) for q in t], .016, m, cyclic=True, res=2, u=2)


def main():
    sc, spp = float(A[1]), int(A[2]); last = None
    for a in A[4:]:
        id = a.split("@")[0]; s = plan.S[id]; n, k0 = MO.KEY[id]; n = int(a.split("@")[1]) if "@" in a else n; W, H = int(round(540 * sc * k0)) * 2, int(round(960 * sc * k0)) * 2; sun_ = s.o.get("sun", tuple(harbor.SUNH))
        for k in MO.M[id]:
            d = f"{OUT}/{id}_{k}"; os.makedirs(d, exist_ok=True); us = [(i / (n - 1) if n > 1 else .5) for i in range(n)]
            for i, u in enumerate(us):
                p = f"{d}/{i:02d}.exr"
                if os.path.exists(p): continue
                t = s.t0 + u * (s.t1 - s.t0) * .9999; c = [q for q in MO.things(id, t) if q["k"] == k][0]; key = (s.set, tuple(sun_), k, c.get("name", 1))
                if key != last: stage(s.set, sun_); root = make(k, c, s.set); root.rotation_mode = "XYZ"; last = key
                root.location = (c["x"], c["y"], c["z"]); root.rotation_euler = tuple(math.radians(c[q]) for q in "pra"); q = s.key_cam(u, W, H)
                cycles(q.W, q.H, spp, bounces=5, diffuse=2, glossy=4, trans=3); bpy.context.scene.cycles.adaptive_threshold = .06; o = set_cam(q.key()); o.data.clip_end = 3000; o.data.clip_start = .03; t0 = time.time(); plate(p + ".part", transparent=True); os.replace(p + ".part", p)
                json.dump(dict(u=u, cam=MO.own_cam(c, q).key()), open(p[:-4] + ".json", "w")); print("LAY", id, k, i, round(time.time() - t0, 1), time.strftime("%H:%M:%S"), flush=True)
            json.dump(n, open(d + "/done", "w"))
    print("LAYDONE", flush=True)


if __name__ == "__main__": main()
