"""Set: the shipyard's hall.  A ship (half size) stands on blocks along y, her nose toward the lens (-y), under a hole shaped like the boss in his trousers; the big gate at the back looks out on the fjord.
build() -> pick(variant), quality.   Variants: body (nose not on yet) | ship (complete) ; '+' behind it: the roof is still whole.   nose() builds the nose alone, for the crane."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/ship", "/home/claude/jet/rkt", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy, bmesh, cv2
import mathutils.geometry as MG
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import town as TW
import shop4 as S4
import shop5 as S5
import flo as FO
import hangar as HG
import ships as SH
from sdim import *
from ydim import *

T7 = "/home/claude/jet/ship/tex/"
XL, XR, YB, YF = -11.5, 11.5, 15.0, -16.5
RY, RZ, BZ, FZ_ = -4.0, 13.2, 8.4, 9.6
SL = math.hypot(YB - RY, RZ - BZ); DY, DZ = (YB - RY) / SL, -(RZ - BZ) / SL
HX, HV = -1.6, 4.2
SUNI = Vector((-.10, -.50, -.86)).normalized()
GATE = (0.0, 11.0, 7.2)


def hole_shape():
    """The boss with both arms up, a newspaper in one hand: x right, y up, metres."""
    return [(0.00, 1.42), (0.30, 1.40), (0.46, 1.20), (0.47, 0.96), (0.38, 0.74), (0.34, 0.60, "c"), (0.62, 0.72), (0.84, 1.06), (0.94, 1.40), (0.80, 1.50, "c"), (0.80, 2.10, "c"), (1.62, 2.10, "c"), (1.62, 1.50, "c"), (1.28, 1.46), (1.26, 1.20), (1.12, 0.78), (0.92, 0.34), (0.74, 0.02), (0.68, -0.34), (0.78, -0.66), (0.98, -0.96), (1.26, -1.00), (1.32, -1.18), (1.14, -1.30), (0.78, -1.26), (0.52, -0.90), (0.22, -0.58, "c"),
            (-0.22, -0.58, "c"), (-0.52, -0.90), (-0.78, -1.26), (-1.14, -1.30), (-1.32, -1.18), (-1.26, -1.00), (-0.98, -0.96), (-0.80, -0.66), (-0.66, -0.34), (-0.72, -0.08), (-0.88, 0.40), (-1.14, 0.86), (-1.28, 1.26), (-1.24, 1.58), (-1.04, 1.62), (-0.92, 1.40), (-0.84, 1.04), (-0.62, 0.72), (-0.28, 0.62, "c"), (-0.36, 0.74), (-0.47, 0.96), (-0.46, 1.20), (-0.30, 1.40)]


def outline():
    import shop; shop.hole_shape = hole_shape; return shop.outline(jag=.022, n=300) * 1.45


def split(root, y=CUT):
    """Cuts a finished ship in two at y (ship frame): returns (body objects, nose objects), all as plain meshes under new empties."""
    dg = bpy.context.evaluated_depsgraph_get(); B, N = [], []; eb, en = (bpy.data.objects.new(n, None) for n in ("body", "nose")); [bpy.context.scene.collection.objects.link(e) for e in (eb, en)]; cache = {}
    for o in list(root.children):
        if o.type not in ("MESH", "CURVE"): continue
        ev = o.evaluated_get(dg); bb = [o.matrix_world @ Vector(c) for c in ev.bound_box]; ys = [v.y for v in bb]
        if max(ys) <= y: o.parent = eb; continue
        if min(ys) >= y: o.parent = en; continue
        me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
        for side, e in ((1, eb), (-1, en)):
            m2 = me.copy(); m2.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y, 0), plane_no=(0, side, 0), clear_outer=True); bm.to_mesh(m2); bm.free(); q = bpy.data.objects.new(o.name, m2); bpy.context.scene.collection.objects.link(q); q.parent = e
        bpy.data.objects.remove(o)
    return eb, en


def ribs_at(e, y, face, M):
    """What one sees where the ship is open: frames, decks and pipes in red primer."""
    pr = surf("primer", "#b5482c", .7, dirt=.3, var=.15); dk = surf("inside", "#3a2420", .9, dirt=.2); zs = np.linspace(-4.1, 13.0, 50); hw = np.array([float(half("x", y, z)) for z in zs]); a = set(bpy.data.objects)
    V = [(-w, y - face * .9, z) for w, z in zip(hw, zs)] + [(w, y - face * .9, z) for w, z in zip(hw, zs)]; n = len(zs); mesh("dark", V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n + i, n + i + 1, i + 1, i) for i in range(n - 1)], dk)
    for s in (-1, 1): tube([(s * (w - .16), y - face * .05, z) for w, z in zip(hw, zs)][::2], .16, pr, res=2, u=2)
    for z in (-2.2, .2, 2.4, 4.9, 7.4, 10.3): w = float(half("x", y, z)) - .1; box((2 * w, .9, .16), (0, y - face * .45, z), mat=pr, bevel=.02)
    for x in (-3.6, -1.2, 1.2, 3.6): box((.16, .8, 12.4), (x, y - face * .45, 4.1), mat=pr, bevel=.02)
    for x, z in ((-2.4, 1.2), (.4, 3.5), (2.5, 6.0), (-.6, 8.7)): cyl(.22, 1.0, (x, y - face * .3, z), (90, 0, 0), M["steel"], n=20)
    for o in bpy.data.objects:
        if o not in a: o.parent = e


def boat(cargo=False):
    r = SH.his(cargo, pole=False); bpy.context.view_layer.update(); return r


def halves():
    r = boat(); M = SH.mats(); b, n = split(r); ribs_at(b, CUT, 1, M); ribs_at(n, CUT, -1, M); return b, n


def lay(e, z=SZ, y=SY, x=0.0):
    e.rotation_mode = "XYZ"; e.scale = (SC,) * 3; e.location = (x, y, z); e.rotation_euler = (0, 0, math.pi)


def nose():
    """The nose alone, in the ship's frame; the other half goes."""
    b, n = halves()
    for o in list(b.children) + [b]: bpy.data.objects.remove(o)
    M = SH.mats(); a = set(bpy.data.objects)
    for s in (-1, 1): rod((s * 2.2, 11.2, 13.1), (0, 13.0, 19.0), .06, M["dark"]); rod((s * 1.6, 13.9, 13.1), (0, 13.0, 19.0), .06, M["dark"])
    box((1.3, .9, 1.3), (0, 13.0, 19.6), mat=M["yel"], bevel=.12); tube([(0, 13.0, 19.1), (.32, 13.0, 18.8), (0, 13.0, 18.5), (-.25, 13.0, 18.7)], .12, M["steel"], res=3, u=4); [rod((q, 13.0, 20.2), (q, 13.0, 40.0), .05, M["dark"]) for q in (-.35, .35)]
    for o in bpy.data.objects:
        if o not in a: o.parent = n
    return n


def build(quick=False):
    for k, v in dict(XL=XL, XR=XR, YB=YB, YF=YF, RY=RY, RZ=RZ, BZ=BZ, FZ_=FZ_, SL=SL, DY=DY, DZ=DZ, HX=HX, HV=HV, outline=outline).items(): setattr(HG, k, v)
    m = HG.mats(); m.update(wall=S5.planks("y_wall", "#b4432c", "#c85a3c", .34, "s", .6, .05, .25), floor=surf("yfl", "#b9bab4", .22, coat=.4, dirt=.30, dirt_col="#5a5148", var=.07, scale=.16, scratch=.25), org=surf("yblu", "#1f5a86", .42, coat=.3, dirt=.14), blue=surf("ywain", "#1f5a86", .45, coat=.3, dirt=.15)); G = {}
    box((XR - XL + .8, YB - YF + .8, .2), (0, (YB + YF) / 2, -.10), mat=m["floor"], bevel=0); hs = lambda y: RZ + (BZ - RZ) * (y - RY) / (YB - RY) if y > RY else RZ + (FZ_ - RZ) * (y - RY) / (YF - RY); gx, gw, gt = GATE
    for a, b, z0, z1 in ((XL - .3, gx - gw / 2, 0, BZ + .2), (gx + gw / 2, XR + .3, 0, BZ + .2), (gx - gw / 2, gx + gw / 2, gt, BZ + .2)): box((b - a, .24, z1 - z0), ((a + b) / 2, YB + .12, (z0 + z1) / 2), mat=m["wall"], bevel=0)
    for s in (-1, 1): box((.30, .44, gt + .1), (gx + s * (gw / 2 + .06), YB, gt / 2), mat=m["org"], bevel=.03)
    box((gw + .4, .48, .38), (gx, YB, gt + .12), mat=m["org"], bevel=.03)
    for x, s in ((XL - .15, 1), (XR + .15, -1)):
        S4.arch_wall(m, "y", x, YF - .3, YB + .3, hs, [], m["wall"])
        for c, w in ((-12.4, 4.0), (-6.2, 4.0), (0, 4.0), (6.2, 4.0), (12.0, 3.4)):
            a, b = 4.6, 7.8 if abs(c) < 13 else 7.0; quad(w, b - a, (x + s * .17, c, (a + b) / 2), (0, 0, 90 if s > 0 else -90), glow("hwin", "#dff1ff", 1.9)); [box((.06, w + .16, .10), (x + s * .19, c, z), mat=m["beam"], bevel=.01) for z in (a, b, (a + b) / 2)]; [box((.06, .08, b - a), (x + s * .19, c + q * w, (a + b) / 2), mat=m["beam"], bevel=.01) for q in (-.5, -.17, .17, .5)]
        box((.05, YB - YF, 1.25), (x + s * .17, (YB + YF) / 2, .62), mat=m["blue"], bevel=0); box((.09, YB - YF, .08), (x + s * .18, (YB + YF) / 2, 1.27), mat=m["beam"], bevel=.01)
        for y in (-15.0, -9.3, -3.1, 3.1, 9.2, 14.2): ibeam((x + s * .30, y, 0), (x + s * .30, y, hs(y) - .2), .28, .28, m["beam"], .03)
    box((XR - XL + .6, .3, FZ_ + .3), (0, YF - .15, FZ_ / 2), mat=m["wall"], bevel=0)
    HG.roof(m, G)
    # crane: a yellow bridge across the hall
    for s in (-1, 1): ibeam((s * 10.6, YF, 9.0), (s * 10.6, YB, 8.0), .34, .5, m["yel"], .04)
    # what one sees through the gate
    box((26, 7, .3), (0, YB + 3.6, -.17), mat=S5.planks("n_quay", "#9a8468", "#b39c7c", .28, "x", .7, .05, .3), bevel=.02); x = np.concatenate([np.linspace(-900, -70, 30), np.linspace(-60, 60, 110), np.linspace(70, 900, 30)]); y = np.concatenate([np.linspace(YB + 6.6, 60, 90), np.linspace(66, 2600, 50)]); X, Y = np.meshgrid(x, y); from land import grid; grid("sea", np.stack([X, Y, np.full_like(X, -1.3)], -1), TW.sea_mat("nsea", "#0c4a66", "#14708c", "#2f9aa8"), attrs=dict(near=np.zeros_like(X)))
    S5.ridges(((95, -190, 90, 26, 3, ("#4a6a4c", "#5d7f58", "#8a9a86"), 60), (380, -560, 420, 175, 8, ("#5f7486", "#dfe9f2", "#ffffff"), 300), (900, -900, 1100, 420, 5, ("#6f8aa4", "#eef4fa", "#ffffff"), 700)))
    for i, (a, s, c) in enumerate(((-26, 1.0, "red"), (-15, 1.15, "yel"), (-5, .95, "red"), (5, 1.1, "wht"), (14, 1.0, "red"), (24, 1.1, "yel"))): S5.hut(c, 100 + i).put((a, 78 + 3 * math.sin(i * 2.1), -.6), (0, 0, 8 * math.sin(i * 1.7)), s)
    # blocks under the ship, lines on the floor, scaffold
    for y_ in np.arange(-5.2, 11, 2.7):
        for s in (-1, 1): box((.9, .55, .34), (s * 1.0, y_, .17), mat=m["wood"], bevel=.02); box((.7, .45, .30), (s * 1.0, y_, .48), mat=m["wood"], bevel=.02)
    for x in (-4.3, 4.3): box((.13, 30, .006), (x, -1, .003), mat=m["yel"], bevel=0)
    for s in (-1, 1):
        for y0 in (1.0, 6.0):
            for z in (2.1, 4.2): box((1.1, 4.8, .07), (s * 4.0, y0 + 2.4, z), mat=m["wood"], bevel=.01); [rod((s * 4.5, y0, z + h), (s * 4.5, y0 + 4.8, z + h), .03, m["yel"]) for h in (.55, 1.05)]
            for y_ in (y0, y0 + 2.4, y0 + 4.8): [rod((s * x, y_, 0), (s * x, y_, 5.3), .035, m["steel"]) for x in (3.5, 4.5)]
    P_ = lambda n, w, h, loc, rot, **k: quad(w, h, loc, rot, picture(n, T7 + n + ".png", .4, **k))
    P_("n_yard", 5.4, 1.6, (XL + .24, -9.3 + 3.1, 3.3), (0, 0, 90), alpha=True, coat=.3); P_("n_yard", 5.4, 1.6, (XR - .24, -6.2, 3.3), (0, 0, -90), alpha=True, coat=.3); P_("n_yard", 6.2, 1.83, (0, YB - .1, gt + .0), (0, 0, 0), alpha=True, coat=.3) if False else None
    B1 = PR.bench(2.4); [B1.put((s * 10.8, y, 0), (0, 0, 90 if s < 0 else -90)) for s, y in ((1, -11.6), (1, -.4), (-1, 9.6), (-1, -1.0))]; [PR.shelf(2.4, 2.6, k).put((s * 10.8, y, 0), (0, 0, 90 if s < 0 else -90)) for k, (s, y) in enumerate(((1, 6.6), (-1, 12.6), (1, -14.6), (-1, 4.2)))]
    [PR.shelf(2.4, 2.6, 4 + k).put((x, YF + .45, 0), (0, 0, 180)) for k, x in enumerate((-9.2, -5.6, 5.4, 9.0))]; PR.locker(4, "teal").put((0, YF + .35, 0), (0, 0, 180)); PR.tool_chest("redm").put((-5.6, -4.4, 0), (0, 0, 64)); PR.tool_chest("teal").put((6.0, -2.4, 0), (0, 0, -80)); PR.extinguisher().put((XR - .42, -3.7, .9), (0, 0, -90)); PR.step_ladder(1.25).put((5.6, .6, 0), (0, 0, -70)); PR.gas_bottles().put((9.8, 10.4, 0), (0, 0, -60))
    for x, y, c in ((-10.2, -13, "redm"), (10.4, -8.6, "blue"), (10.5, -7.8, "yel"), (-7.0, 13.8, "blue"), (7.6, 13.6, "redm"), (8.4, 13.7, "yel")): PR.drum(c).put((x, y, 0), (0, 0, 33 * x))
    C = PR.crate(); [C.put((x, y, z), (0, 0, a)) for x, y, z, a in ((7.6, 9.4, 0, 8), (7.7, 9.45, .6, -10), (-7.6, 10.4, 0, 5), (-10.6, -7.4, 0, 90), (-10.6, -7.3, .6, 78), (6.2, 5.0, 0, 20))]; L = PR.pendant(); [L.put((x, y, 7.4)) for x, y in ((-6.0, -5.0), (6.0, -5.0), (-6.0, 3.6), (6.0, 3.6), (-6.0, -12), (6.0, -12), (-6.0, 10.4), (6.0, 10.4))]
    # the little stove on which an egg is fried
    box((.62, .55, .80), (6.1, -6.4, .40), mat=m["wood"], bevel=.02); cyl(.20, .12, (6.1, -6.4, .86), mat=m["steel"], n=28, bevel=.02); cyl(.13, .03, (6.1, -6.4, .925), mat=glow("ring", "#ff7a2a", 5.0), n=24)

    def add(key, fn):
        a = set(bpy.data.objects); fn(); G[key] = [o for o in bpy.data.objects if o not in a]
    add("ship", lambda: lay(boat()))
    def bd():
        b, n = halves()
        for o in list(n.children) + [n]: bpy.data.objects.remove(o)
        lay(b)
    add("body", bd)
    # light
    FO.sky(); sun(SUNI, 9.0, "#ffe9c2", .6); area((-6.0, -14.4, 8.0), (-1.0, -6.2, 1.6), 5.0, 900, "#fff1de"); area((6.4, -13.6, 8.0), (1, -6.0, 1.6), 4.4, 620, "#ffeeda"); area((-10.0, -2.0, 7.0), (-3.0, -1.0, 2.4), 4.0, 520, "#eef6ff"); area((10.0, 1.0, 7.0), (3.0, 0, 2.4), 4.0, 520, "#eef6ff"); area((0, YB + 1.2, 4.4), (0, 0, 2.6), 8.0, 800, "#e8f4ff"); area((0, -9.0, 9.0), (0, -4, 3), 6.0, 420, "#fff4e4")

    def pick(v):
        whole = v.endswith("+"); v = v.rstrip("+").split(".")
        for k, o in G.items():
            on = (k == "roofwhole") == whole if k in ("roofhole", "roofwhole") else k in v
            for e in o: e.hide_render = not on
    return pick, dict(bounces=6, diffuse=4, glossy=4, thr=.05, spp=11)


def save_hole():
    P = outline(); setattr(HG, "RY", RY); D = [(HX - a, RY + DY * (HV - b), RZ + DZ * (HV - b)) for a, b in P]; np.save(T7 + "hole.npy", np.array(D)); c = (HX, RY + DY * HV, RZ + DZ * HV); open("/home/claude/jet/ship/hdim.py", "w").write('"""Middle of the hole in the shipyard\'s roof."""\nHOLE = (%.3f, %.3f, %.3f)\n' % c)


if __name__ == "__main__": save_hole()
