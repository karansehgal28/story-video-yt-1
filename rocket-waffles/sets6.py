"""Any picture of the plan as a plate: render(shot, u, W, H, spp, path).  One set is built once per process and kept."""
import importlib, os, sys
import plan                                                              # first: the sets put other folders in front of the path
sys.path[:0] = ["/home/claude/jet/rkt", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import town as TW
LAST = [None, None, None]
MOD = dict(hangar=("hangar", "build"), coast=("coast", "build"), ship=("other", "ship"), ctrl=("other", "ctrl"), air=("other", "air"), edge=("other", "edge"), deep=("other", "deep"), tv=("other", "tv"))
SPP = dict(hangar=11, coast=14, ship=13, ctrl=14, air=13, edge=12, deep=12, tv=14)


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
