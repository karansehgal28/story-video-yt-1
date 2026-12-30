"""Moving things as see-through layers: layers6.py <scale> <spp> <folder layers|layers_s> shot[@n] ...  -> <folder>/<shot>_<thing>/<i>.exr + .json {u, cam in the thing's own frame}
A few pictures per shot are enough: the film moves their pixels in 3D for the frames in between."""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/bnk", "/home/claude/jet/sub"]
import plan, motion7 as MO                                                # before the sets, which put other folders in front of the path
import sets7
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW, flo as FO, rocket as RK
OUT = "/home/claude/jet/bnk/" + A[3]


def hide(o): o.visible_camera = False; return o


def stage(set_, sun_):
    """Light and the big surfaces around, unseen by the lens."""
    reset(); TW._B.clear()
    if set_ == "deep":
        import deep as D5
        D5.neutral(); return hide(box((80, 80, .2), (0, 0, -.12), mat=surf("lmud", "#ecd6a6", .9), bevel=0))
    if set_ == "edge": world_gradient("#0a1a34", "#05070f", "#3a86c0", 1.0); sun(Vector(sun_).normalized(), 5.5, "#fff4e0", .5); return area((0, -2, -14), (0, 0, 0), 26, 5200, "#8ccaf2")
    if set_ == "coast": hide(box((300, 60, .2), (0, 32, -.2), mat=surf("lq", "#dcc79a", .9), bevel=0)); hide(box((900, 900, .2), (0, -455, -1.4), mat=surf("lsea", "#1793ad", .15), bevel=0))
    if set_ == "ship": hide(box((46, 28, .2), (0, 0, -.1), mat=surf("ldeck", "#4c545e", .6), bevel=0)); hide(box((900, 900, .2), (0, 0, -3.7), mat=surf("lsea", "#1793ad", .15), bevel=0))
    if set_ == "air": hide(box((9000, 9000, 1), (0, 0, -1500), mat=surf("lfar", "#7fb0b0", .8), bevel=0))
    FO.sky(.95); sun(Vector(sun_).normalized(), 5.0, "#ffe9c6", .8)


def make(k, c, set_):
    if k == "hF": return RK.his(True, True, "flat", "fold")
    if k == "hT": return RK.his(True, False, "none_", "fold")
    if k == "hS": return RK.his(False, True, "open", "fold", c.get("tilt", (0, 0, 0, 0)))
    if k == "hB": return RK.his(False, True, "none", "fold")
    if k == "hL": return RK.his(False, True, "open", "open")
    if k == "sS": return RK.smooth(False, True, "fold")
    if k == "sL": return RK.smooth(False, True, "open")
    if k == "sF": return RK.smooth(True, True, "fold")
    if k == "rd":
        import car7; return car7.roadster()
    if k[0] == "w": return RK.group("waf", lambda: RK.waffle())


def main():
    sc, spp = float(A[1]), int(A[2]); last = None
    for a in A[4:]:
        id = a.split("@")[0]; s = plan.S[id]; n, k0 = MO.KEY[id]; n = int(a.split("@")[1]) if "@" in a else n; W, H = int(round(540 * sc * k0)) * 2, int(round(960 * sc * k0)) * 2; sun_ = s.o.get("sun", tuple(FO.SUN_L))
        for k in MO.M[id]:
            d = f"{OUT}/{id}_{k}"; os.makedirs(d, exist_ok=True); us = [(i / (n - 1) if n > 1 else .5) for i in range(n)]
            for i, u in enumerate(us):
                p = f"{d}/{i:02d}.exr"
                if os.path.exists(p): continue
                try: os.close(os.open(p + ".lock", os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                t = s.t0 + u * (s.t1 - s.t0) * .9999; c = [q for q in MO.things(id, t) if q["k"] == k][0]; key = (s.set, tuple(sun_), k, str(c.get("tilt")))
                if key != last: stage(s.set, sun_); root = make(k, c, s.set); root.rotation_mode = "XYZ"; last = key
                root.location = (c["x"], c["y"], c["z"]); root.rotation_euler = tuple(math.radians(c[q]) for q in "pra"); q = s.key_cam(u, W, H)
                cycles(q.W, q.H, spp, bounces=5, diffuse=2, glossy=4, trans=3); bpy.context.scene.cycles.adaptive_threshold = .06; o = set_cam(q.key()); o.data.clip_end = 3000; o.data.clip_start = .03; t0 = time.time(); plate(p + ".part", transparent=True); os.replace(p + ".part", p)
                json.dump(dict(u=u, cam=MO.own_cam(c, q).key()), open(p[:-4] + ".json", "w")); print("LAY", id, k, i, round(time.time() - t0, 1), time.strftime("%H:%M:%S"), flush=True)
            if all(os.path.exists(f"{d}/{i:02d}.json") for i in range(n)): json.dump(n, open(d + "/done", "w"))
    print("LAYDONE", flush=True)


if __name__ == "__main__": main()
