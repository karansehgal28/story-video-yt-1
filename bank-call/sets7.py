"""Any picture of the plan as a plate: render(shot, u, W, H, spp, path).  One set is built once per process and kept."""
import importlib, os, sys
import plan                                                              # first: the sets put other folders in front of the path
sys.path[:0] = ["/home/claude/jet/bnk", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW
import props7 as P7
LAST = [None, None, None]
MOD = {**{k: ("more7", k) for k in "hall cut cash gem port cabin home law fbi porch court steps page".split()}, "mug": ("more7", "mug_"), "street": ("street7", "build"), "wire": ("wire7", "build")}


def build(name, quick=False):
    if LAST[0] == name: return LAST[2]
    reset(); P7.clear(); m, fn = MOD[name]; pick, q = getattr(importlib.import_module(m), fn)(quick); LAST[:] = [name, pick, q]; return q


def render(s, u, W, H, spp, path, quick=False, thr=None, still=False):
    q = build(s.set, quick); LAST[1](s.var or ""); c = s.key_cam(u, W, H)
    if hasattr(LAST[1], "aim"): LAST[1].aim(s.o.get("sun", LAST[1].sun0))
    cycles(c.W, c.H, spp or q["spp"], bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"], trans=q.get("trans", 4)); bpy.context.scene.cycles.adaptive_threshold = thr or q["thr"]
    o = set_cam(c.key()); o.data.clip_end = 60000; o.data.clip_start = .05
    if still: K.render(path); return c
    plate(path + ".part"); os.replace(path + ".part", path); return c
