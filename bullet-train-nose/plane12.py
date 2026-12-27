"""The airliner that loses the race in picture 12: one see-through picture, seen by that picture's camera."""
import math, os, sys, time
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from mathutils import Vector
from kit3d import *
import plan, jet3d as J, set_valley as SV
sys.path[:0] = ["/home/claude/jet/comp"]
from cam import Cam
sc, spp = float(A[1]), int(A[2]); CAB = (300.0, 520.0); D = 27.0
reset(); SV.world_tex(SV.sky(), 0.95); sun(SV.SUN, 4.6, "#ffedc8", 0.9)
g = surf("lg", "#a3a49c", 0.95, dirt=0.3, var=0.2); o = box((600, 600, 0.2), (0, 0, -0.6), mat=g, bevel=0); o.visible_camera = False
old = set(bpy.data.objects); b = J.jetliner("livery_red.png", False, "band", gear_down=False, detail=False, name="race"); obs = [q for q in bpy.data.objects if q.type == "MESH" and q not in old]
print("BAG", type(b), [k for k in dir(b) if not k.startswith("_")][:20], len(obs), flush=True)
P = np.array([[*(q.matrix_world @ Vector(c))] for q in obs for c in q.bound_box]); print("BOX", P.min(0).round(2), P.max(0).round(2), flush=True)
l, gz, fl = plan.S["12"].pose(0.5); W, H = int(1080 * sc / 2) * 2, int(1920 * sc / 2) * 2; c = Cam(l, gz, fl, W, H); d = c.f + (CAB[0] * sc - c.cx) / c.fpx * c.r - (CAB[1] * sc - c.cy) / c.fpx * c.u; T = c.loc + D * d
cab = np.array([-1.75, P[:, 1].max() - 4.3, J.ZC + 0.75]) if hasattr(J, "ZC") else np.array([-1.75, P[:, 1].max() - 4.3, 4.0]); off = T - cab; print("CAB", cab, "OFF", off.round(2), flush=True)
b.put(tuple(off), (0, 0, 0))
cycles(W, H, spp, bounces=4, diffuse=2, glossy=3, trans=2); bpy.context.scene.cycles.adaptive_threshold = 0.05; q = set_cam(c.key()); q.data.clip_end = 3000; t = time.time(); plate("/tmp/plane.exr", transparent=True); print("PLANE", round(time.time() - t, 1), flush=True)
import look
e = look.load("/tmp/plane.exr"); a = np.clip(e["a"], 0, 1); C = np.concatenate([e["rgb"], a[..., None]], -1).astype(np.float16); np.savez("/home/claude/jet/train/tex/plane.npz", C=C, cab=np.array(CAB), sc=sc)
import cv2
cv2.imwrite("/tmp/plane.jpg", (np.clip((C[..., :3].astype(float) + (1 - a[..., None]) * 0.5) ** (1 / 2.2), 0, 1)[..., ::-1] * 255).astype(np.uint8))
