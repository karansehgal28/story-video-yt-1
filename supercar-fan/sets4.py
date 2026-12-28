"""Any picture of the plan as a plate: render(shot, u, W, H, spp, path).  One set is built once per process and kept."""
import os, sys
sys.path[:0] = ["/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import town as TW
LAST = [None, None, None]
MOD = dict(shop="shop4", town="set_town", cliff="cliff", cut="cutcar", under="undercar", room="room")
SPP = dict(shop=10, town=14, cliff=13, cut=18, under=14, room=14)


def build(name, quick=False):
    if LAST[0] == name: return LAST[2]
    reset(); TW._B.clear(); import importlib; pick, q = importlib.import_module(MOD[name]).build(quick); LAST[:] = [name, pick, q]; return q


def render(s, u, W, H, spp, path, quick=False, thr=None, still=False):
    q = build(s.set, quick); LAST[1](s.var); c = s.key_cam(u, W, H)
    if hasattr(LAST[1], "aim"): LAST[1].aim(s.o.get("sun", LAST[1].sun0))
    cycles(c.W, c.H, spp or SPP[s.set], bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"], trans=4); bpy.context.scene.cycles.adaptive_threshold = thr or q["thr"]
    o = set_cam(c.key()); o.data.clip_end = 30000; o.data.clip_start = .02 if s.id in ("11", "12", "30") else .05
    if still: globals()["render_"](path); return c
    plate(path + ".part"); os.replace(path + ".part", path); return c


from kit3d import render as render_
