"""Moving things as see-through layers: layers6.py <scale> <spp> <folder layers|layers_s> shot[@n] ...  -> <folder>/<shot>_<thing>/<i>.exr + .json {u, cam in the thing's own frame}
A few pictures per shot are enough: the film moves their pixels in 3D for the frames in between."""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/ship", "/home/claude/jet/sub"]
import plan, motion7 as MO                                                # before the sets, which put other folders in front of the path
import sets7
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW, ships as SH, ocean as OC, harbor as HB, set_valley as SV
OUT = "/home/claude/jet/ship/" + A[3]


def hide(o): o.visible_camera = False; return o


def env(name, k):
    """The painted sky as light: upper half = clouds, lower half = water."""
    import cv2
    p = "/home/claude/jet/ship/tex/env_%s.hdr" % name
    if not os.path.exists(p):
        S = OC.sky(name)[0]; h, w = 512, 2048; el = (.5 - (np.arange(h) + .5) / h) * math.pi; I = np.zeros((h, w, 3), np.float32); v = np.sqrt(np.clip(el / (math.pi / 2), 0, 1)) * (S.shape[0] - 1); up = el > 0; I[up] = S[v[up].astype(int)]; d = np.array(OC.SEAS[name]["deep"]) * 2.2 + .05 * S[0].mean(0); I[~up] = d; I = I[:, ::-1]; cv2.imwrite(p + ".tmp.hdr", I[..., ::-1].astype(np.float32)); os.replace(p + ".tmp.hdr", p)
    w = bpy.data.worlds.new("env"); bpy.context.scene.world = w; w.use_nodes = True; N = w.node_tree; bg = N.nodes["Background"]; e = N.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(p); N.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = k


def stage(set_, sun_):
    """Light around, unseen by the lens."""
    reset(); TW._B.clear()
    if set_ == "yard":
        import yard; world_gradient("#cfd6da", "#e8e2d4", "#a8a49a", .85); sun(yard.SUNI, 1.2, "#ffe9c2", 1.5); area((-6.0, -14.4, 8.0), (-1.0, -6.2, 1.6), 5.0, 900, "#fff1de"); area((6.4, -13.6, 8.0), (1, -6.0, 1.6), 4.4, 620, "#ffeeda"); return area((0, -9.0, 9.0), (0, -4, 3), 6.0, 420, "#fff4e4")
    if set_ == "port": HB.sky(); sun(Vector(sun_).normalized(), 5.0, "#ffe9c6", .8); return hide(box((900, 900, .2), (0, -455, -1.4), mat=surf("lsea", "#14506a", .15), bevel=0))
    env(set_, dict(storm=2.7, grey=1.15, clear=1.15)[set_]); d = -Vector(tuple(OC.SUN)); c, k = dict(storm=("#ffe2b0", 2.6), grey=("#ffeccc", 1.8), clear=("#ffd9a0", 4.2))[set_]; sun(d, k, c, 2.5)


def make(k, c, set_):
    if k == "n": return SH.normal()
    if k == "x": return SH.his()
    if k == "xe": return SH.his(False)
    if k in ("rg", "rw"):
        import oil; return oil.rig(k == "rw")
    if k == "ns":
        import yard; e = yard.nose(); yard.lay(e); o = bpy.data.objects.new("hang", None); bpy.context.scene.collection.objects.link(o); e.parent = o; return o


def main():
    sc, spp = float(A[1]), int(A[2]); last = None
    for a in A[4:]:
        id = a.split("@")[0]; s = plan.S[id]; n, k0 = MO.KEY[id]; n = int(a.split("@")[1]) if "@" in a else n; W, H = int(round(540 * sc * k0)) * 2, int(round(960 * sc * k0)) * 2; sun_ = s.o.get("sun", tuple(HB.SUNH))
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
