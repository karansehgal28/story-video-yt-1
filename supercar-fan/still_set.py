"""Full-size look at a set without the cast: still_set.py shop|town|cliff view out.png spp"""
import sys; A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/car"]
import importlib; m = importlib.import_module({"shop": "shop4", "town": "set_town", "cliff": "cliff"}[A[1]]); from kit3d import *; import bpy
V = {"t23": ((-1.0, -7.4, 1.45), (.45, -1.0, 1.75), 30, "parked"), "s10": ((-3.4, -7.4, .95), (.1, -.8, 1.55), 27, "lift")}
reset(); pick, q = m.build(); l, t, f, v = V[A[2]]; pick(v); cycles(1080, 1920, int(A[4]), q["bounces"], q["diffuse"], q["glossy"], 4); bpy.context.scene.cycles.adaptive_threshold = .05; set_cam(dict(loc=l, target=t, lens=f, roll=0)).data.clip_end = 30000; render(A[3])
