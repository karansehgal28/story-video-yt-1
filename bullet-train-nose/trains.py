"""Moving trains as see-through layers: trains.py <scale> <spp> shot[:step | :from:step:from:step ...] ...  -> layers/<shot>/<frame>.exr
One picture every few frames (and always the last one) is enough: film3 moves its pixels in 3D for the frames in between.
The scenery is there but the lens doesn't see it: it only throws its shade and its colours on the train."""
import json, math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
import moves, plan, land, train3d, round3d
import set_valley as SV
OUT = os.environ.get("LAY", "/home/claude/jet/train/layers"); FPS = plan.FPS


def hide(o):
    o.visible_camera = False; return o


def stage(kind):
    """kind: open (valley), hill (valley with the tunnel), cut, tea, turned"""
    reset(); g = surf("lg", "#a59b88", 0.95, dirt=0.3, var=0.2); gr = surf("lgr", "#8f9a72", 0.95, dirt=0.2, var=0.3, scale=0.4); st = surf("lst", "#77705f", 0.9, dirt=0.3)
    along = kind in ("cut", "tea"); dim = lambda a, b, h: (b, a, h) if along else (a, b, h)
    z0 = 0.95 if kind == "tea" else 0.0; y0 = 14.8 if kind == "tea" else 0.0
    hide(box(dim(5.2, 600, 0.2), (0, y0, z0 - 0.45), mat=g, bevel=0)); hide(box(dim(400, 600, 0.2), (0, y0, z0 - 0.62), mat=gr, bevel=0))
    if kind == "hill":                                                  # tube and hillside so that the train gets dark inside
        P = np.array(SV.arch(n=30)); Y = np.array([0.0, 2, 6, 14, 30, 60, 120]); G = np.zeros((len(Y), len(P), 3))
        for i, y in enumerate(Y): G[i, :, 0], G[i, :, 1], G[i, :, 2] = P[:, 0], y, P[:, 1]
        hide(land.grid("tube", G, st)); hide(box((20, 0.6, 14), (0, 120, 5), mat=st, bevel=0))
        for x in (-43.35, 43.35): hide(box((80, 0.8, 40), (x, 0.5, 19), mat=gr, bevel=0))
        hide(box((6.8, 0.8, 33), (0, 0.5, 6.9 + 16.5), mat=gr, bevel=0)); hide(box((80, 120, 1), (0, 60.5, 8.4), mat=gr, bevel=0))
    if kind == "cut":
        c = SV.HA - SV.R0; prof = [(0.0, SV.HA)] + [(SV.R0 * math.cos(t), c + SV.R0 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 20)] + [(SV.R0, 0.0), (SV.R0, -0.62), (0.0, -0.62)]; X = np.linspace(-34, 34, 10); G = np.zeros((10, len(prof), 3))
        for j, (y, z) in enumerate(prof): G[:, j, 0], G[:, j, 1], G[:, j, 2] = X, y, z
        hide(land.grid("clin", G, surf("cl", "#5b5249", 0.9, dirt=0.3), flip=True)); hide(box((68, 40, 9), (0, 20.05, SV.HA + 4.6), mat=st, bevel=0))
    if kind == "tea":
        SV.world_tex(SV.sky(), 1.0); sun(Vector((0.62, 0.42, -0.62)).normalized(), 5.0, "#ffe9bd", 0.9)
    elif kind == "cut":
        SV.world_tex(SV.sky(), 0.95); sun(Vector((0.52, 0.62, -0.59)).normalized(), 4.4, "#ffedc8", 0.9)
    else:
        SV.world_tex(SV.sky(), 0.95); sun(SV.SUN, 4.6, "#ffedc8", 0.9)


KIND = {"09": "open", "10": "hill", "11": "open", "12": "open", "21": "open", "23a": "open", "25": "hill", "26": "hill", "27": "hill", "28": "tea", "29": "open", "30": "hill", "31": "hill", "32": "open", "33": "cut", "34": "cut", "35": "hill", "36": "cut", "37": "cut", "39": "hill", "40": "hill"}


def train(kind, cars, dbl):
    R = moves.shape(kind); root = bpy.data.objects.new("tr", None); link(root)
    if not dbl:
        a = R.build(tip=0, heading=1, cars=cars); a.parent = root
    else:
        a = R.build(tip=0, heading=1, cars=2); a.parent = root
        L = (moves.LONG if kind == "long" else 25.0 * 4 + 0.55 * 3); b = R.build(tip=-L, heading=-1, cars=2, lights_on=False); b.parent = root
    return root


def main():
    sc, spp = float(A[1]), int(A[2]); last = None
    for a in A[3:]:
        q = a.split(":"); id = q[0]; s = plan.S[id]; n0, n1 = int(math.ceil(s.t0 * FPS - 1e-6)), int(math.ceil(s.t1 * FPS - 1e-6)) - 1
        st = [(0, int(q[1]))] if len(q) == 2 else [(int(q[k]), int(q[k + 1])) for k in range(1, len(q) - 1, 2)] or [(0, 1)]                 # shot:step or shot:from:step:from:step ...
        todo = sorted({n for k, (a0, d) in enumerate(st) for n in range(n0 + a0, (n0 + st[k + 1][0] if k + 1 < len(st) else n1 + 1), d)} | {n1}); os.makedirs(f"{OUT}/{id}", exist_ok=True); every = todo
        todo = [n for n in todo if not os.path.exists(f"{OUT}/{id}/{n:04d}.exr")]
        if not todo: json.dump(every, open(f"{OUT}/{id}/done", "w")); continue
        k = (KIND[id], *moves.M[id][0:1], *moves.M[id][3:5])
        if k != last:
            stage(KIND[id]); root = train(moves.M[id][0], moves.M[id][3], moves.M[id][4]); last = k
        W, H = int(round(1080 * sc / 2)) * 2, int(round(1920 * sc / 2)) * 2
        for n in todo:
            t = n / FPS; (_, tip, yaw, _, _), = moves.T(id, t); root.location = tip; root.rotation_euler = (0, 0, math.radians(yaw)); c = s.key_cam((t - s.t0) / (s.t1 - s.t0), W, H)
            cycles(c.W, c.H, spp, bounces=4, diffuse=2, glossy=3, trans=1); bpy.context.scene.cycles.adaptive_threshold = 0.06
            o = set_cam(c.key()); o.data.clip_end = 3000; o.data.clip_start = 0.05; p = f"{OUT}/{id}/{n:04d}.exr"; a0 = time.time(); plate(p + ".part", transparent=True); os.replace(p + ".part", p); json.dump(dict(t=t, cam=c.key()), open(p[:-4] + ".json", "w"))
            print("LAY", id, n, round(time.time() - a0, 2), flush=True)
        json.dump(every, open(f"{OUT}/{id}/done", "w"))


main()
