"""Moving things as see-through layers: layers6.py <scale> <spp> <folder layers|layers_s> shot[@n] ...  -> <folder>/<shot>_<thing>/<i>.exr + .json {u, cam in the thing's own frame}
A few pictures per shot are enough: the film moves their pixels in 3D for the frames in between."""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/sub"]
import plan, motion8 as MO                                                # before the sets, which put other folders in front of the path
import setsb
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW, gtown as GT, bridges as BR, tallship as TS, carb as CB
from dims import *
OUT = "/home/claude/jet/bridge/" + A[3]


def hide(o): o.visible_camera = False; return o


def stage(set_, sun_, k):
    """Light around, unseen by the lens."""
    reset(); TW._B.clear(); GT.sky(); sun(Vector(sun_).normalized(), 5.0, "#ffeccc", .7)
    if k in ("ms", "mb"): hide(box((3.0, 1.5, .09), (TAB[0], TAB[1], Q + 1.0), mat=surf("ltab", "#2a66a8", .6), bevel=0)); return
    if k in ("kw", "ga"): return hide(box((60, 60, .2), (0, 0, Q - .1), mat=surf("lroad", "#8a8782", .8), bevel=0))
    hide(box((900, 900, .2), (0, 0, -40 if set_ == "deep" else BED - .1), mat=surf("lsea", "#5fb6b4", .8), bevel=0))


def make(k, c, set_):
    if k in ("s", "sb"): return TS.ship(k == "sb")
    if k == "b": return BR.boss()
    if k == "kw": return CB.car(False)
    if k in ("e", "ec", "eh"):
        e = BR.his()
        if k != "e": o = CB.car(k == "eh"); o.parent = e; o.location = (PARK[0], PARK[1], 0); o.rotation_euler = (0, 0, math.radians(90))
        return e
    if k == "ms": e = TS.ship(False); e.scale = (MO.SC["ms"],) * 3; return e
    if k == "mb": e = BR.his(); e.scale = (MO.SC["mb"],) * 3; return e
    if k == "ga": return GT.arm(GT.mats(), 0, 0, 7.2, -1)


def main():
    sc, spp = float(A[1]), int(A[2]); last = None
    for a in A[4:]:
        id = a.split("@")[0]; s = plan.S[id]; n, k0 = MO.KEY[id]; n = int(a.split("@")[1]) if "@" in a else n; W, H = int(round(540 * sc * k0)) * 2, int(round(960 * sc * k0)) * 2; sun_ = s.o.get("sun", (-.44, .56, -.70))
        for k in MO.M[id]:
            d = f"{OUT}/{id}_{k}"; os.makedirs(d, exist_ok=True); us = [(i / (n - 1) if n > 1 else .5) for i in range(n)]
            for i, u in enumerate(us):
                p = f"{d}/{i:02d}.exr"
                if os.path.exists(p): continue
                try: os.close(os.open(p + ".lock", os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                t = s.t0 + u * (s.t1 - s.t0) * .9999; c = [q for q in MO.things(id, t) if q["k"] == k][0]; key = (s.set, tuple(sun_), k, str(c.get("tilt")))
                if key != last: stage(s.set, sun_, k); root = make(k, c, s.set); root.rotation_mode = "XYZ"; last = key
                root.location = (c["x"], c["y"], c["z"]); root.rotation_euler = tuple(math.radians(c[q]) for q in "pra"); q = s.key_cam(u, W, H)
                cycles(q.W, q.H, spp, bounces=5, diffuse=2, glossy=4, trans=3); bpy.context.scene.cycles.adaptive_threshold = .06; o = set_cam(q.key()); o.data.clip_end = 30000; o.data.clip_start = .03; t0 = time.time(); plate(p + ".part", transparent=True); os.replace(p + ".part", p)
                json.dump(dict(u=u, cam=MO.own_cam(c, q).key()), open(p[:-4] + ".json", "w")); print("LAY", id, k, i, round(time.time() - t0, 1), time.strftime("%H:%M:%S"), flush=True)
            if all(os.path.exists(f"{d}/{i:02d}.json") for i in range(n)): json.dump(n, open(d + "/done", "w"))
    print("LAYDONE", flush=True)


if __name__ == "__main__": main()
