"""Moving cars as see-through layers: cars4.py <scale> <spp> shot[@n] ...  -> layers/<shot>_<car>/<i>.exr + .json {u, cam in the car's own frame}
A few pictures per shot are enough: the film moves their pixels in 3D for the frames in between. The ground is there but the lens doesn't see it.
PATCH=w (or r) cars4.py ... only renders the front fenders of the sunken white (or red) car again and puts them beside the pictures (<i>.patch.exr + .patch.json)."""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/car"]
import plan, motion                                                       # before the sets, which put the train folder in front of the path
import sets4
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import car3d, cliff, set_town, town as TW
from cam import Cam
OUT = os.environ.get("OUTL", "/home/claude/jet/car/layers")


def hide(o): o.visible_camera = False; return o


def stage(set_, sun_):
    reset(); TW._B.clear()
    if set_ == "shop":
        hide(box((14, 17, .2), (0, -1.4, -.10), mat=surf("lgs", "#d8a88a", .5, dirt=.2, coat=.2), bevel=0)); hide(box((14, .2, 5), (0, 7, 2.5), mat=surf("lws", "#e8d0a0", .9), bevel=0)); hide(box((14, 17, .2), (0, -1.4, 6.4), mat=surf("lcs", "#a8703c", .9), bevel=0))
        world_gradient("#dcecf6", "#5fa6e4", "#a89878", 1.0); area((-3.4, -9.0, 4.6), (.2, -2.2, 1.0), 4.0, 330, "#fff0dc"); area((4.4, -8.4, 4.6), (0, -2.0, 1.0), 3.2, 190, "#ffe8cc"); area((-6.6, -3.7, 2.2), (0, -3.0, 1.0), 2.6, 150, "#e4f2ff"); return
    g = surf("lga", "#857f78" if set_ == "cliff" else "#a89a84", .85, dirt=.2, var=.1); hide(box((60, 900, .2), (0, 120, -.10), mat=g, bevel=0)); wall = surf("lwr", "#cdb78e" if set_ == "cliff" else "#e8b98a", .95)
    if set_ == "cliff": hide(box((3, 498, 13), (-9.5, -13, 6.5), mat=wall, bevel=0)); hide(cyl(17.0, 13, (-25, 240, 6.5), mat=wall, n=64, bevel=0))          # the rock follows the bend
    else: hide(box((3, 520, 13), (-11, 0, 6.5), mat=wall, bevel=0))
    TW.sky(.95); sun(Vector(sun_).normalized(), 5.2, "#ffe9c6", .8)


def spin(root, v, camber=0.0):
    """Wheels turn while the shutter is open. camber = degrees their tops lean in when the car is pressed down."""
    sc = bpy.context.scene; sc.render.use_motion_blur = abs(v) > .5; sc.render.motion_blur_shutter = .5; sc.frame_set(0)
    for n in root["wheels"]:
        e = bpy.data.objects[n]; e.animation_data_clear(); k_ = -math.copysign(math.radians(camber), e.location.x); e.rotation_euler = (0, k_, 0)
        if abs(v) > .5:
            r = e.location.z; e.keyframe_insert("rotation_euler", frame=0); e.rotation_euler = (-v / r / 30 * 10, k_, 0); e.keyframe_insert("rotation_euler", frame=10); ac = e.animation_data.action; fcs = ac.layers[0].strips[0].channelbags[0].fcurves if hasattr(ac, "layers") else ac.fcurves
            for fc in fcs:
                for k in fc.keyframe_points: k.interpolation = "LINEAR"
            for o in e.children: o.cycles.motion_steps = 4
    sc.frame_set(5)


def tuck(root):
    """The tyres exist only inside the wheel arches: when the body sinks over them they would come out through the paint of the fenders."""
    import body as B; up = bpy.data.objects[root["body"]]
    def cut(m, axle, r):
        k = m.copy(); t = k.node_tree; o = [n for n in t.nodes if n.type == "OUTPUT_MATERIAL"][0]; S = o.inputs[0].links[0].from_socket; N = lambda n: t.nodes.new(n); L = t.links.new
        def math_(op, a, b):
            n = N("ShaderNodeMath"); n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L(v, n.inputs[i])
            return n.outputs[0]
        g = N("ShaderNodeTexCoord"); g.object = up; x = N("ShaderNodeSeparateXYZ"); L(g.outputs["Object"], x.inputs[0]); a, b = math_("SUBTRACT", x.outputs[1], axle[0]), math_("SUBTRACT", x.outputs[2], axle[1]); f = math_("GREATER_THAN", math_("ADD", math_("MULTIPLY", a, a), math_("MULTIPLY", b, b)), (r - .004) ** 2)
        tr, mx = N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"); L(f, mx.inputs[0]); L(S, mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return k
    n_ = 0
    for w, axle, r in ((root["wheels"][:2], B.FA, B.FRA), (root["wheels"][2:], B.RA, B.RRA)):
        new = {}
        for n in w:
            for o in bpy.data.objects[n].children:
                for q in o.material_slots if o.type == "MESH" else ():
                    if q.material and q.material.name.split(".")[0] in ("crub", "cblk"): m = q.material.name; new[m] = new.get(m) or cut(q.material, axle, r); q.material = new[m]; n_ += 1
    assert n_ >= 4, n_


def fenders(c, q):
    """Pixels around the tops of both front tyres: x0, y0, x1, y1, or None when the lens doesn't see them."""
    P = np.array([(s * x, y, z) for s in (-1, 1) for x in (.58, 1.12) for y in (.90, 1.86) for z in (.44, .98)]); B = []
    for k in (0, 8):
        x, y, d = q.project(motion.world(c, P[k:k + 8]))
        if d.min() < .06: return 0, 0, q.W, q.H
        a = [max(0, int(x.min()) - 10), max(0, int(y.min()) - 10), min(q.W, int(x.max()) + 11), min(q.H, int(y.max()) + 11)]
        if a[2] - a[0] > 8 and a[3] - a[1] > 8: B.append(a)
    return None if not B else (min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B))


def main():
    patch = os.environ.get("PATCH")
    sc, spp = float(A[1]), int(A[2]); last = None
    for a in A[3:]:
        id = a.split("@")[0]; s = plan.S[id]; n, k0 = motion.KEY[id]; n = int(a.split("@")[1]) if "@" in a else n; W, H = int(round(540 * sc * k0)) * 2, int(round(960 * sc * k0)) * 2; sun_ = s.o.get("sun", TW.SUN if s.set == "town" else cliff.SUN5)
        for car in motion.M[id]:
            d = f"{OUT}/{id}_{car}"; os.makedirs(d, exist_ok=True); key = (s.set, tuple(sun_), car)
            for i in range(n):
                p = f"{d}/{i:02d}.exr"
                if patch: p = p[:-4] + ".patch.exr"
                if os.path.exists(p) or patch and car != patch: continue
                if key != last:
                    stage(s.set, sun_); root = car3d.white("fan") if car == "w" else car3d.red() if car == "r" else None; last = key
                    if car != "a": tuck(root)
                    if car == "a": root = bpy.data.objects.new("fan", None); link(root); b4 = set(bpy.data.objects); car3d.fan_ring(car3d.mats()); [setattr(o, "parent", root) for o in bpy.data.objects if o not in b4 and o.parent is None]
                u = i / (n - 1); t = s.t0 + u * (s.t1 - s.t0) * .9999; c = [q for q in motion.cars(id, t) if q["k"] == car][0]; root.location = (c["x"], c["y"], 0); root.rotation_euler = (0, 0, c["a"])
                if car != "a": up = bpy.data.objects[root["body"]]; up.location.z = -c["sink"]; up.rotation_euler = (math.radians(c["pitch"]), 0, 0); spin(root, c["v"], 8.0 * c["sink"] / motion.SINK if car == "w" else 0.0); [setattr(x.inputs["Strength"], "default_value", 24.0 if c["brake"] else 4.5) for x in K._mat["clampr"].node_tree.nodes if "Strength" in x.inputs]
                q = s.key_cam(u, W, H); r = bpy.context.scene.render; r.use_border = False
                if patch:
                    b = fenders(c, q) if c["sink"] > .02 or abs(c["pitch"]) > .2 else None
                    if b is None: continue
                    r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (b[0] + .01) / q.W, (b[2] + .01) / q.W, 1 - (b[3] - .01) / q.H, 1 - (b[1] - .01) / q.H
                cycles(q.W, q.H, spp, bounces=5, diffuse=2, glossy=4, trans=5); bpy.context.scene.cycles.adaptive_threshold = .06; o = set_cam(q.key()); o.data.clip_end = 3000; o.data.clip_start = .03; t0 = time.time(); plate(p + ".part", transparent=True); os.replace(p + ".part", p)
                if patch: json.dump(b, open(p[:-4] + ".json", "w")); print("PATCH", id, car, i, b, round(time.time() - t0, 1), time.strftime("%H:%M:%S"), flush=True); continue
                l, g = motion.local(c, q.loc), motion.local(c, q.target); json.dump(dict(u=u, cam=Cam(l, g, q.lens, q.W, q.H, 0.0).key(), sink=c["sink"]), open(p[:-4] + ".json", "w")); print("LAY", id, car, i, round(time.time() - t0, 1), time.strftime("%H:%M:%S"), flush=True)
            if not patch: json.dump(n, open(d + "/done", "w"))
    print("LAYDONE", flush=True)


main()
