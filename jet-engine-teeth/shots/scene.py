"""Builds each set once, with every variant in place; pick(var) shows the pieces a framing needs."""
import math
import sys

sys.path.insert(0, "/home/claude/jet/world")
import bpy
import engine3d as E
import props3d as PR
import set_hall as H
import set_runway as R
import sets_more as S
from kit3d import *

HERO_POS, HERO_ROT = (0.0, 1.6), -20.0


def show(objs, on):
    for o in objs:
        o.hide_render = not on
        if o.type == "EMPTY":
            o.instance_type = "COLLECTION" if on else "NONE"


def stool(h=0.9):
    """Rolling work platform with two steps on its right side, no rails in the way."""
    p = PR.P()
    b = Bag("stool", link=False)
    with b:
        Y = p["yel"]
        box((0.86, 0.66, 0.06), (0, 0, h - 0.03), mat=p["steel"], bevel=0.010)
        for sx in (-1, 1):
            for sy in (-1, 1):
                beam((sx * 0.38, sy * 0.28, h - 0.05), (sx * 0.44, sy * 0.32, 0.10), 0.055, 0.055, Y, 0.006)
                cyl(0.065, 0.05, (sx * 0.44, sy * 0.32, 0.065), (90, 0, 0), p["rub"], 24, bevel=0.01)
        for sy in (-1, 1):
            beam((-0.42, sy * 0.30, 0.34), (0.42, sy * 0.30, 0.34), 0.045, 0.045, Y, 0.005)
            beam((-0.41, sy * 0.30, 0.34), (0.38, sy * 0.28, h - 0.12), 0.035, 0.035, Y, 0.005)
            beam((0.40, sy * 0.26, h - 0.05), (0.98, sy * 0.28, 0.05), 0.05, 0.09, Y, 0.006)
        for k in (1, 2):
            box((0.22, 0.52, 0.035), (0.42 + 0.19 * (3 - k) * 0.98, 0, h * k / 3), mat=p["steel"], bevel=0.006)
        quad(0.80, 0.09, (0, -0.335, h - 0.115), (0, 0, 0), picture("hazard", "hazard.png", 0.5, wear=0.35))
        box((0.82, 0.02, 0.10), (0, -0.322, h - 0.115), mat=Y, bevel=0.004)
    return b


def board(png, w, h, z, stand="easel", name="board"):
    p = PR.P()
    b = Bag(name, link=False)
    with b:
        quad(w, h, (0, -0.035, z), (0, 0, 0), picture(name, png, 0.45, coat=0.2, wear=0.03))
        fr = p["wood"] if stand == "easel" else p["dteal"]
        box((w + 0.10, 0.05, h + 0.10), (0, 0, z), mat=fr, bevel=0.012)
        if stand == "easel":
            for sx in (-1, 1):
                beam((sx * w * 0.40, 0.04, z + h / 2 + 0.12), (sx * w * 0.56, -0.02, 0.0), 0.05, 0.05, p["wood"], 0.006)
            beam((0, 0.06, z + h / 2 + 0.08), (0, 0.75, 0.0), 0.05, 0.05, p["wood"], 0.006)
            box((w * 1.12, 0.12, 0.05), (0, -0.04, z - h / 2 - 0.07), mat=p["wood"], bevel=0.008)
        else:
            for sx in (-1, 1):
                box((0.08, 0.08, z + h / 2 + 0.05), (sx * (w / 2 + 0.09), 0, (z + h / 2 + 0.05) / 2), mat=p["yel"], bevel=0.008)
                box((0.10, 0.90, 0.07), (sx * (w / 2 + 0.09), 0, 0.10), mat=p["yel"], bevel=0.008)
                for sy in (-0.38, 0.38):
                    cyl(0.06, 0.05, (sx * (w / 2 + 0.09), sy, 0.06), (0, 90, 0), p["rub"], 20, bevel=0.01)
            for k in range(9):
                ball(0.028, ((k - 4) * w / 8.6, -0.045, z + h / 2 + 0.13), glow("bulbs", "#ffd27a", 14), seg=12)
            box((w + 0.12, 0.10, 0.09), (0, 0.02, z + h / 2 + 0.13), mat=p["redm"], bevel=0.02)
    return b


def hall():
    H.build(hero=False)
    p = PR.P()
    lt = picture("logoT", "logo_teal.png", 0.35, alpha=True)
    lg = [(14, 33, 0.55, 2.15, lt, False), (166, 147, 0.55, 2.15, lt, True)]
    G = {}
    G["A"] = [E.full_engine(True, "teal", name="heroA", logo=lg, cut=(11.25, 213.75)).put((*HERO_POS, 0), (0, 0, HERO_ROT))]
    G["B"] = [E.full_engine(True, "teal", name="heroB", logo=lg, cut=(-11.25, 213.75)).put((*HERO_POS, 0), (0, 0, HERO_ROT))]
    G["T"] = [E.full_engine(True, "teal", name="heroT", logo=lg).put((*HERO_POS, 0), (0, 0, HERO_ROT))]
    G["stool"] = [stool(0.90).put((1.36, -0.92, 0), (0, 0, 0))]
    G["easel"] = [board("poster.png", 1.16, 1.58, 1.62, "easel", "posterb").put((2.72, -0.35, 0), (0, 0, -9)), PR.bin_(0.29, 0.62).put((1.98, -1.80, 0))]
    G["orders"] = [board("orders.png", 1.62, 2.16, 1.98, "roll", "ordersb").put((-1.88, -1.15, 0), (0, 0, 10))]
    H.lights(sun_e=34, fill=1.25, front=1.5, pend=1.6)
    V = dict(cut=("B", "stool"), cutA=("A", "stool"), teeth=("T",), easel=("T", "easel"), orders=("T", "orders"))

    def pick(v):
        for k, o in G.items():
            show(o, k in V[v])
    return pick, dict(bounces=5, diffuse=3, glossy=3, thr=0.03, ev=0.56)


def cell():
    G = {}
    import types
    out = {}
    # both engines live in the same room; the unused one is hidden
    S.test_cell(False)
    sc = bpy.context.scene.collection.objects
    smooth = [o for o in sc if o.instance_collection and o.instance_collection.name.startswith("tce")]
    plateS = [o for o in sc if o.name.startswith("quad") and abs(o.location.z - 6.95) < 0.01]
    lt = picture("logoT", "logo_teal.png", 0.35, alpha=True)
    t = E.engine(True, "teal", True, "tct", 0.0, [(14, 33, 0.55, 2.15, lt, False), (166, 147, 0.55, 2.15, lt, True)], glowc="#ffc27a", glows=3.0).put((0, 5.0, 3.0))
    q = quad(3.6, 0.86, (0, 3.32, 6.95), (-6, 0, 0), picture("plateT", "plate_teeth.png", 0.5, wear=0.05))
    print("cell", len(smooth), len(plateS))

    def pick(v):
        show(smooth + plateS, v == "smooth"); show([t, q], v == "teeth")
    return pick, dict(bounces=5, diffuse=3, glossy=3, thr=0.04, ev=0.45)


def runway():
    p, M = R.build()
    R.meter_stand(p, 14.35, -3.4, 3, r=0.46, h=1.62, side=-1)
    R.lights()
    return (lambda v: None), dict(bounces=4, diffuse=2, glossy=3, thr=0.05, ev=0.3)


TOWER = dict(teal=((-37.0, -13.0, 3.3), -57.0), red=((9.0, 41.0, 3.3), -57.0))


class Indoors:
    """Lamps made inside this block belong to the room, so they move with it."""
    def __init__(self, bag):
        self.b = bag

    def __enter__(self):
        self.old = {o.name for o in bpy.data.objects if o.type == "LIGHT"}

    def __exit__(self, *a):
        sc = bpy.context.scene.collection.objects
        for o in list(bpy.data.objects):
            if o.type == "LIGHT" and o.name not in self.old:
                if o.name in sc:
                    sc.unlink(o)
                if o.name not in self.b.c.objects:
                    self.b.c.objects.link(o)


def cab_lights():
    S.nog(area((-1.9, -3.9, 2.8), (0, 1, 1.2), (2.4, 1.6), 150, "#ffd9ae")); S.nog(area((3.0, -2.8, 2.5), (0, 1, 1.1), (1.4, 1.8), 60, "#a8d6ff"))
    S.nog(area((0, 0.4, 3.02), (0, 0.6, 0), (3.2, 1.6), 55, "#ffd2a0"))


def tower(var):
    """The cab looks along its own +y, straight at the near engine of one of the two jets."""
    R.build(signs=False, tw=False)
    b = Bag("cab", link=False)
    with b, Indoors(b):
        S.tower_cab()
        cab_lights()
    b.put(TOWER[var][0], (0, 0, TOWER[var][1]))
    R.lights()
    return (lambda v: None), dict(bounces=5, diffuse=3, glossy=3, thr=0.05, ev=0.45)


def only(objs, on):
    """Everything still lights the scene, but the lens sees just the chosen objects."""
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE", "EMPTY"):
            o.visible_camera = (o in objs) if on else True


def cockpit(v):
    S.cockpit(0.0)
    lev = [o for o in bpy.data.objects if o.get("lever")]
    noc = [o for o in bpy.data.objects if not o.visible_camera]

    def pick(v):
        lay = v == "lever"
        for o in bpy.data.objects:
            if o.type not in ("LIGHT", "CAMERA") and o not in noc:
                o.visible_camera = lay == bool(o.get("lever"))
    return pick, dict(bounces=4, diffuse=3, glossy=3, thr=0.03, ev=0.4)


def tower_desk():
    """Just the loose things on the desk, lit like the cab."""
    b = Bag("things", link=False)
    with b, Indoors(b):
        S.desk_things()
        cab_lights()
    b.put(TOWER["red"][0], (0, 0, TOWER["red"][1]))
    R.lights()
    return (lambda v: None), dict(bounces=4, diffuse=2, glossy=2, thr=0.05, ev=0.45)


def simple(fn, **k):
    fn()
    q = dict(bounces=5, diffuse=3, glossy=3, thr=0.04, ev=0.4)
    q.update(k)
    return (lambda v: None), q


def build(name, var=None):
    reset()
    if name == "hall":
        return hall()
    if name == "cell":
        return cell()
    if name == "runway":
        return runway()
    if name == "tower":
        return tower(var)
    if name == "cockpit":
        return cockpit(var)
    if name == "crane":
        return simple(S.assembly_engine)
    if name == "airliner":
        return simple(S.cloud_jet)
    if name == "desk":
        return tower_desk()
    if name == "assembly":
        return simple(S.assembly, ev=0.35)
    if name == "office":
        return simple(S.office, ev=0.4)
    if name == "corridor":
        return simple(S.corridor, ev=0.4)
    raise KeyError(name)


def to_world(name, P, var=None):
    """Tower shots are written in room coordinates; everything else already is in world space."""
    if name not in ("tower", "desk"):
        return P
    (x, y, z), r = TOWER[var]
    c, k = math.cos(math.radians(r)), math.sin(math.radians(r))
    return (x + P[0] * c - P[1] * k, y + P[0] * k + P[1] * c, z + P[2])
