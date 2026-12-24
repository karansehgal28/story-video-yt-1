"""Quick look at framings: small, noisy, denoised. preview.py <set> <n per shot> [shot ids]"""
import sys, time, os, json
sys.path.insert(0, "/home/claude/jet/shots"); sys.path.insert(0, "/home/claude/jet/world")
import defs, scene
from kit3d import *
name, n = sys.argv[1], int(sys.argv[2])
ids = sys.argv[3].split(",") if len(sys.argv) > 3 else [s.id for s in defs.ORDER if s.set == name]
W, H = 540, 960
os.makedirs("/tmp/pvb", exist_ok=True)
pick = None; last = None
for id in ids:
    s = defs.S[id]
    if pick is None or (name == "tower" and last != s.var):
        pick, q = scene.build(name, s.var); last = s.var
        cycles(W, H, 6, bounces=4, diffuse=2, glossy=2)
        bpy.context.scene.cycles.adaptive_threshold = 0.1
    pick(s.var)
    for i in range(n):
        t = s.t0 + (s.t1 - s.t0) * (i / (n - 1) if n > 1 else 0.5)
        l, g, f = s.pose(t)
        set_cam(dict(loc=scene.to_world(name, l, s.var), target=scene.to_world(name, g, s.var), lens=f))
        a = time.time(); plate(f"/tmp/pvb/{id}_{i}.exr"); print("RENDER", id, i, round(time.time() - a, 1), flush=True)
