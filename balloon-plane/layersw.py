"""Moving things as see-through layers: layers6.py <scale> <spp> <folder layers|layers_s> shot[@n] ...  -> <folder>/<shot>_<thing>/<i>.exr + .json {u, cam in the thing's own frame}
A few pictures per shot are enough: the film moves their pixels in 3D for the frames in between."""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/wing", "/home/claude/jet/sub"]
import plan, motionw as MO                                                # before the sets, which put other folders in front of the path
import setsw
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW, planew as PW, landw as LW
from dims import *
OUT = "/home/claude/jet/wing/" + A[3]


def hide(o): o.visible_camera = False; return o


def stage(s, sun_, k):
    """Light around, unseen by the lens."""
    reset(); TW._B.clear(); v = (s.var or "").split(".")
    if "in" in v: world_gradient("#dbe6f4", "#c3d3ea", "#8fa3c2", 1.15); sun(Vector((-.5, -.45, -.75)).normalized(), 2.2, "#fff4e2", 6.0)
    elif s.set == "sky": setsw.hsky(setsw.SUN0["sky"], 47); sun(Vector(sun_ or setsw.SUN0["sky"]).normalized(), 4.2, "#fff0d8", 1.0)
    else: setsw.hsky(setsw.SUN0["base"], 41); sun(Vector(sun_ or setsw.SUN0["base"]).normalized(), 4.0, "#ffdfae", .8); hide(box((90, 200, .2), (0, -80, -.1), mat=surf("lg", "#c9d2dc", .8), bevel=0))


def make(k, c):
    return PW.plane(dict(h="his", b="boss")[k[0]], **{q: w for q, w in c["v"].items()})


def main():
    sc, spp = float(A[1]), int(A[2]); last = None
    for a in A[4:]:
        id = a.split("@")[0]; s = plan.S[id]; n, k0 = MO.KEY[id]; n = int(a.split("@")[1]) if "@" in a else n; W, H = int(round(540 * sc * k0)) * 2, int(round(960 * sc * k0)) * 2; sun_ = s.o.get("sun")
        for k in MO.M[id]:
            d = f"{OUT}/{id}_{k}"; os.makedirs(d, exist_ok=True); us = [(i / (n - 1) if n > 1 else .5) for i in range(n)]
            for i, u in enumerate(us):
                p = f"{d}/{i:02d}.exr"
                if os.path.exists(p): continue
                try: os.close(os.open(p + ".lock", os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                t = s.t0 + u * (s.t1 - s.t0) * .9999; c = [q for q in MO.things(id, t) if q["k"] == k][0]; key = (s.var, str(sun_), k, str({a: round(float(b), 4) for a, b in c["v"].items()}))
                if key != last: stage(s, sun_, k); root = make(k, c); root.rotation_mode = "XYZ"; last = key
                root.location = (c["x"], c["y"], c["z"]); root.rotation_euler = tuple(math.radians(c[q]) for q in "pra"); q = s.key_cam(u, W, H)
                cycles(q.W, q.H, spp, bounces=5, diffuse=2, glossy=3, trans=2); bpy.context.scene.cycles.adaptive_threshold = .07; o = set_cam(q.key()); o.data.clip_end = 30000; o.data.clip_start = .03; t0 = time.time(); plate(p + ".part", transparent=True); os.replace(p + ".part", p)
                json.dump(dict(u=u, cam=MO.own_cam(c, q).key()), open(p[:-4] + ".json", "w")); print("LAY", id, k, i, round(time.time() - t0, 1), time.strftime("%H:%M:%S"), flush=True)
            if all(os.path.exists(f"{d}/{i:02d}.json") for i in range(n)): json.dump(n, open(d + "/done", "w"))
    print("LAYDONE", flush=True)


if __name__ == "__main__": main()
