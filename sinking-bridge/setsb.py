"""Any picture of the plan as a plate: render(shot, u, W, H, spp, path).  One set is built once per process and kept."""
import importlib, os, sys
import plan
sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
from kit3d import *
import kit3d as K
import town as TW
LAST = [None, None, None]
MOD = dict(town=("gtown", "build"), deep=("gtown", "build"), cut=("gtown", "build"), door=("gtown", "door"))
def build(name, quick=False):
    m = MOD[name]
    if LAST[0] == m: return LAST[2]
    reset(); TW._B.clear(); pick, q = getattr(importlib.import_module(m[0]), m[1])(quick); LAST[:] = [m, pick, q]; return q
def render(s, u, W, H, spp, path, quick=False, thr=None, still=False):
    q = build(s.set, quick); LAST[1](s.var or ""); c = s.key_cam(u, W, H); LAST[1].aim(s.o.get("sun", LAST[1].sun0))
    cycles(c.W, c.H, spp or q["spp"], bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"], trans=4); bpy.context.scene.cycles.adaptive_threshold = thr or q["thr"]
    o = set_cam(c.key()); o.data.clip_end = 60000; o.data.clip_start = s.o.get("clip", .05)
    if still: K.render(path); return c
    plate(path + ".part"); os.replace(path + ".part", path); return c
