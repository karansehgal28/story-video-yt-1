"""Set: the harbour (the one of the submarine film) with the two ships.   build() -> pick(variant), quality.   Variants (joined with '.'): both (side by side, ready to go) | boss (the normal one at the end of the pier) | his (the backwards one at the quay)."""
import math, sys
sys.path[:0] = ["/home/claude/jet/ship", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
import harbor as HB
import ships as SH, town as TW, shop5 as S5
from pdim import *
T7 = "/home/claude/jet/ship/tex/"


def put(e, x, y, deg, z=SEA): e.location = (x, y, z); e.rotation_euler = (0, 0, math.radians(deg))


def build(quick=False):
    boats = TW.boat; TW.boat = lambda *a: (lambda b: type("B", (), dict(put=staticmethod(lambda p, r=(0, 0, 0), s=1.0: b.put(p, r, s) if p[0] < -14 else None))))(boats(*a))
    pick0, q = HB.build(quick); TW.boat = boats; G = {}; m = S5.mats()

    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    add("both", lambda: (put(SH.normal(), *NB), put(SH.his(), *XB))); add("boss", lambda: put(SH.normal(), *NP)); add("his", lambda: put(SH.his(), *XQ))
    M = SH.mats()
    for x, y in ((-14.4, .75), (-21.0, .75), (-27.6, .75)): cyl(.17, .56, (x, y, .24), mat=M["dark"], n=24, bevel=.03); cyl(.25, .12, (x, y, .52), mat=M["dark"], n=24, bevel=.03)
    im = picture("n_start", T7 + "n_start.png", .4, coat=.3, alpha=True); [rod((x, -.2, 0), (x, -.2, 3.4), .05, m["beam"]) for x in (9.6, 12.0)]; quad(2.6, .97, (10.8, -.26, 2.9), (0, 0, 0), im)

    def pick(v):
        pick0(v); v = (v or "").split(".")
        for k, o in G.items():
            for e in o: e.hide_render = k not in v
        pick.sun0 = pick0.sun0
    pick.aim = pick0.aim; pick.sun0 = pick0.sun0; return pick, dict(q, spp=13)
