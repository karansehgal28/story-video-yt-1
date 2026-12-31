"""Any picture of the plan as a plate: render(shot, u, W, H, spp, path).  One set is built once per process and kept."""
import importlib, os, sys
import plan                                                              # first: the sets put other folders in front of the path
sys.path[:0] = ["/home/claude/jet/ship", "/home/claude/jet/rkt", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW
LAST = [None, None, None]
MOD = dict(yard=("yard", "build"), port=("port", "build"), rdeck=("oil", "deck"), bridge=("rooms7", "bridge"), loo=("rooms7", "loo"), hall=("rooms7", "hall"), pool=("rooms7", "pool"))
SPP = dict(yard=11, port=13, rdeck=13, bridge=14, loo=14, hall=14, pool=13)


def build(name, quick=False):
    if LAST[0] == name: return LAST[2]
    reset(); TW._B.clear(); m, fn = MOD[name]; pick, q = getattr(importlib.import_module(m), fn)(quick); LAST[:] = [name, pick, q]; return q


def render(s, u, W, H, spp, path, quick=False, thr=None, still=False):
    q = build(s.set, quick); LAST[1](s.var or ""); c = s.key_cam(u, W, H)
    if hasattr(LAST[1], "aim"): LAST[1].aim(s.o.get("sun", LAST[1].sun0))
    cycles(c.W, c.H, spp or SPP[s.set], bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"], trans=4); bpy.context.scene.cycles.adaptive_threshold = thr or q["thr"]
    o = set_cam(c.key()); o.data.clip_end = 60000; o.data.clip_start = .05
    if still: K.render(path); return c
    plate(path + ".part"); os.replace(path + ".part", path); return c
