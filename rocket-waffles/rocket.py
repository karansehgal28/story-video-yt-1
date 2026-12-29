"""The rockets and the ship.   Rocket frame: axis +z, engines at z = 0, waffles near the top of the lower part (see rdim.py)."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/rkt", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
from car3d import lathe
from rdim import *

T6 = "/home/claude/jet/rkt/tex/"


def mats():
    return dict(white=surf("rwhi", "#f7f5ee", .24, coat=.9, dirt=.07, dirt_col="#8a7a66", var=.02, scale=.3), org=surf("rorg", "#f0651c", .28, coat=.8, dirt=.06, var=.03), blk=surf("rblk", "#22252b", .42, coat=.3, dirt=.10, var=.05), steel=surf("rste", "#c3cad2", .28, metal=1.0, dirt=.14, var=.05, scratch=.2), dark=surf("rdar", "#2c3038", .45, metal=.6, dirt=.12), chrome=surf("rchr", "#eef2f6", .055, metal=1.0, dirt=.02, var=.01), red=surf("rred", "#d8261c", .25, coat=.8, dirt=.05, var=.03),
                waf=surf("rwaf", "#e79a35", .27, metal=1.0, dirt=.16, dirt_col="#7a3c10", var=.07, scale=.9, scratch=.15), wafl=surf("rwafl", "#ffc566", .20, metal=1.0, dirt=.05, var=.04), bell=surf("rbel", "#8d8f96", .30, metal=1.0, dirt=.30, dirt_col="#3a2a20", var=.12), hot=surf("rhot", "#c98a52", .32, metal=1.0, dirt=.2, var=.1), glass=surf("rgls", "#16222c", .05, coat=1.0, dirt=.02, var=.02), seat=surf("rseat", "#a8432a", .5, coat=.2, dirt=.1), inn=surf("rinn", "#dfe6ea", .5, dirt=.10, var=.05))


def group(name, fn):
    a = set(bpy.data.objects); fn(); e = bpy.data.objects.new(name, None); link(e)
    for o in bpy.data.objects:
        if o not in a and o is not e and o.parent is None: o.parent = e
    return e


def bar(p, q, w, h, mat, bevel=.010):
    """Straight wall between two points of the waffle's plane: w thick, h deep along z."""
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = float(np.hypot(d[0], d[1])); c = (p + q) / 2; return box((L, w, h), (c[0], c[1], 0), (0, 0, math.degrees(math.atan2(d[1], d[0]))), mat, bevel, 2, "wb")


def waffle(M=None):
    """One metal waffle: hinge at the origin, sticks out along +y, wide along x, thick along z (the way the wind goes through it)."""
    M = M or mats(); w, y0, y1, t = WW / 2, .20, .20 + LW - .20, TW_; c = .22; m = M["waf"]
    P = [(-w, y0), (w, y0), (w, y1 - c), (w - c * .30, y1 - c * .30), (w - c, y1), (-w + c, y1), (-w + c * .30, y1 - c * .30), (-w, y1 - c)]
    for a, b in zip(P, P[1:] + P[:1]): bar(a, b, .085, t, m, .022)
    for p in P: cyl(.043, t, (p[0], p[1], 0), mat=m, n=16, bevel=.015)
    for i in range(1, 4): x = -w + 2 * w * i / 4; bar((x, y0), (x, y1), .058, t * .84, m, .014)
    for j in range(1, 5): y = y0 + (y1 - y0) * j / 5; bar((-w, y), (w, y), .058, t * .84, m, .014)
    # bright worn upper rims
    for a, b in zip(P, P[1:] + P[:1]):
        for s in (-1, 1): p, q = np.array(a), np.array(b); d = q - p; L = float(np.hypot(*d)); c_ = (p + q) / 2; box((L, .046, .012), (c_[0], c_[1], s * t / 2), (0, 0, math.degrees(math.atan2(d[1], d[0]))), M["wafl"], .004, 1, "rimw")
    # hinge: shaft, two cheeks, motor drum
    cyl(.115, .62, (0, .02, 0), (0, 90, 0), M["steel"], n=28, bevel=.02); [box((.09, .34, .26), (s * .27, .10, 0), mat=M["steel"], bevel=.02) for s in (-1, 1)]; cyl(.15, .20, (0, .06, 0), (90, 0, 0), M["dark"], n=28, bevel=.02); [cyl(.032, .03, (s * .27 + s * .05, .12, z), (0, 90, 0), M["wafl"], n=6, bevel=.004) for s in (-1, 1) for z in (-.07, .07)]


def put_waffles(M, tilt=(0, 0, 0, 0), fold=0.0, only=None):
    """Hangs the four waffles on the hull; fold 0 = open, 1 = flat against it."""
    out = []
    for i, az in enumerate(AZ):
        if only is not None and i not in only: continue
        e = group("fin%d" % i, lambda: waffle(M)); a = math.radians(az); e.rotation_mode = "XYZ"; r = HUB - .10 * fold; e.location = (-r * math.sin(a), r * math.cos(a), ZW); e.rotation_euler = (math.radians(-90 * fold), math.radians(tilt[i]), a); out.append(e)
        # block on the hull
        o = box((.72, .30, .60), ((R + .02) * -math.sin(a), (R + .02) * math.cos(a), ZW), (0, 0, az), M["blk"], .05, 3); out.append(o)
    return out


def bells(M, hot=False):
    m = M["hot"] if hot else M["bell"]; P = [(0.02, .16), (-.14, .13), (-.24, .125), (-.40, .20), (-.62, .285), (-.92, .345), (-.95, .350), (-.92, .325), (-.62, .262), (-.36, .175), (-.24, .08)]
    for k in range(7):
        a = 2 * math.pi * k / 6; r = 0 if k == 6 else .70; o = lathe(P, m, "z", 40, name="bell", smooth=50); o.location = (r * math.cos(a), r * math.sin(a), 0)
        for z, rr in ((-.42, .215), (-.66, .30), (-.90, .35)): o = lathe([(z - .012, rr - .004), (z, rr + .010), (z + .012, rr - .004)], M["steel"], "z", 40, name="br"); o.location = (r * math.cos(a), r * math.sin(a), 0)
    cyl(R - .06, .06, (0, 0, -.02), mat=M["dark"], n=72)


def legs(M, open_=True, col="blk"):
    for k in range(4):
        def one():
            if open_:
                p, q = np.array([0, R + .02, .55]), np.array([0, LEG_R - .10, LEG_Z + .16]); d = q - p; n = 7; V, F = [], []
                nr = np.array([0, d[2], -d[1]]) / np.linalg.norm(d); nr = -nr if nr[2] < 0 else nr
                for i in range(n):
                    u = i / (n - 1); w = .52 * (1 - u) + .20 * u; c = p + d * u; b = .10 * math.sin(math.pi * u); V += [tuple(c + np.array([s * w, 0, 0]) + nr * h) for s, h in ((-1, 0), (-.55, .13 + b), (.55, .13 + b), (1, 0), (.55, -.05), (-.55, -.05))]
                for i in range(n - 1): a = 6 * i; F += [(a + j, a + (j + 1) % 6, a + 6 + (j + 1) % 6, a + 6 + j) for j in range(6)]
                F += [tuple(range(5, -1, -1)), tuple(range(6 * n - 6, 6 * n))]; mesh("leg", V, F, M[col], smooth=40)
                a, b = np.array([0, R - .02, 4.7]), q + [0, -.05, .10]; m1, m2 = a + (b - a) * .42, a + (b - a) * .72; rod(tuple(a), tuple(m1), .13, M["steel"], n=24); rod(tuple(a), tuple(m2), .095, M["steel"], n=24); rod(tuple(m2 - (b - a) * .04), tuple(b), .062, M["chrome"], n=20); cyl(.34, .10, (0, LEG_R, LEG_Z + .05), mat=M["dark"], n=36, bevel=.03); ball(.13, (0, LEG_R - .05, LEG_Z + .18), M["steel"], seg=20)
            else:
                V, F = [], []; n = 9
                for i in range(n):
                    u = i / (n - 1); z = .35 + 4.6 * u; w = .52 * (1 - u) + .20 * u; h = .13 * (1 - .4 * u)
                    for s, hh in ((-1, -.02), (-.6, h), (.6, h), (1, -.02)): V.append((s * w, math.sqrt(R * R - (s * w) ** 2) + hh + .01, z))
                for i in range(n - 1): a = 4 * i; F += [(a + j, a + 4 + j, a + 5 + j, a + 1 + j) for j in range(3)]
                F += [(0, 1, 2, 3), tuple(4 * n - 1 - j for j in range(4))]; mesh("leg", V, F, M[col], smooth=40); box((.30, .16, .18), (0, R + .10, 5.0), mat=M["steel"], bevel=.03)
        e = group("lg%d" % k, one); e.rotation_euler = (0, 0, math.pi / 2 * k)


def ring(M, m, z, h, r=R, out=.030, n=96):
    return lathe([(z - h / 2, r - .05), (z - h / 2, r + out), (z - h / 2 + .02, r + out + .012), (z + h / 2 - .02, r + out + .012), (z + h / 2, r + out), (z + h / 2, r - .05)], M[m], "z", n, name="ring", smooth=35)


def rivets(M, z, n=44, r=R, m="steel"):
    [cyl(.020, .022, ((r + .012) * math.cos(a), (r + .012) * math.sin(a), z), (0, 90, math.degrees(a)), M[m], n=8, name="rv") for a in 2 * math.pi * np.arange(n) / n]


def his(nose=True, body=True, waf="open", leg="fold", tilt=(0, 0, 0, 0), only=None):
    """The one with the waffles.  waf: open | flat | none ; leg: fold | open"""
    M = mats()
    def go():
        if body:
            C = [(.0, R - .08), (.02, R), (1.5, R), (1.5001, R), (10.6, R), (10.6001, R), (11.6, R), (11.6001, R), (12.85, R), (12.8501, R), (L1 - .02, R), (L1, R - .04), (L1, R - .16), (L1 - .8, R - .16)]
            lathe(C, M["white"], "z", 128, name="hull", smooth=40, mats_=[M["white"], M["org"], M["blk"]], mi=lambda i, j: 2 if i < 3 else 1 if i in (5, 6) else 2 if i >= 9 else 0); cyl(R - .15, .04, (0, 0, L1 - .7), mat=M["dark"], n=64); ball(.42, (0, 0, L1 - .72), M["steel"], seg=32, scale=(1, 1, .5))
            for z, m, h in ((1.5, "steel", .07), (5.9, "steel", .045), (8.3, "steel", .045), (10.6, "steel", .06), (11.6, "steel", .06), (12.85, "steel", .08)): ring(M, m, z, h, out=.012)
            for z in (1.72, 12.62, 6.1): rivets(M, z)
            for a in (22, 202): beam(((R + .05) * math.cos(math.radians(a)), (R + .05) * math.sin(math.radians(a)), 1.6), ((R + .05) * math.cos(math.radians(a)), (R + .05) * math.sin(math.radians(a)), 12.7), .20, .11, M["white"], .03, roll=0)
            for a in (0, 90, 180, 270): q = math.radians(a); [cyl(.075, .05, ((R + .01) * math.cos(q + d), (R + .01) * math.sin(q + d), 14.45), (0, 90, a + math.degrees(d)), M["steel"], n=20, r2=.05, bevel=.008) for d in (-.10, .10)]
            bells(M); legs(M, leg == "open")
        if nose:
            C = curve_pts([(L1 + .02, R + .0), (L1 + .22, R + .02), (L1 + .55, R + .13), (L1 + .9, R + .15), (L1 + 1.6, R + .13), (L1 + 2.4, R - .12), (L1 + 3.1, R - .48), (L1 + 3.6, .30), (L1 + 3.84, .10), (L1 + NOSE, .0)], 5)
            lathe(C, M["white"], "z", 128, name="nose", smooth=55, mats_=[M["white"], M["org"]], mi=lambda i, j: 1 if C[i][0] > L1 + 2.85 or L1 + .95 < C[i][0] < L1 + 1.25 else 0); ring(M, "steel", L1 + .02, .07, out=.012)
        if waf[:4] != "none": put_waffles(M, tilt, 1.0 if waf == "flat" else 0.0, only)
        elif body: [box((.72, .30, .60), ((R + .02) * -math.sin(math.radians(az)), (R + .02) * math.cos(math.radians(az)), ZW), (0, 0, az), M["blk"], .05, 3) for az in AZ]
    return group("his", go)


def smooth(nose=True, body=True, leg="fold"):
    """The one of the others: a mirror from top to bottom."""
    M = mats()
    def go():
        if body:
            C = [(.0, R - .08), (.02, R), (.9, R), (.9001, R), (12.2, R), (12.2001, R), (12.75, R), (12.7501, R), (L1 - .04, R), (L1, R - .05), (L1, R - .16), (L1 - .8, R - .16)]
            lathe(C, M["chrome"], "z", 160, name="hull", smooth=40, mats_=[M["chrome"], M["red"]], mi=lambda i, j: 1 if i < 3 or i in (5, 6) else 0); cyl(R - .15, .04, (0, 0, L1 - .7), mat=M["dark"], n=64); ball(.42, (0, 0, L1 - .72), M["steel"], seg=32, scale=(1, 1, .5))
            for z in (.9, 5.4, 9.0, 12.2, 12.75): ring(M, "steel", z, .035, out=.004)
            bells(M, True); legs(M, leg == "open", "red")
        if nose:
            C = curve_pts([(L1 + .02, R), (L1 + .6, R), (L1 + 1.5, R - .06), (L1 + 2.4, R - .28), (L1 + 3.1, R - .62), (L1 + 3.6, .24), (L1 + 3.84, .08), (L1 + NOSE, .0)], 5); lathe(C, M["chrome"], "z", 160, name="nose", smooth=60, mats_=[M["chrome"], M["red"]], mi=lambda i, j: 1 if C[i][0] > L1 + 2.9 else 0); ring(M, "steel", L1 + .02, .035, out=.004)
    return group("smooth", go)


def ship(sign=True):
    """The landing ship: flat deck (z = 0) with its painted circle, sea level at z = -3.6; long along x."""
    m = dict(deck=surf("shd", "#4c545e", .62, dirt=.30, dirt_col="#22262c", var=.14, scale=.16, scratch=.2), hull=surf("shh", "#23303f", .5, coat=.2, dirt=.25, var=.08), red=surf("shr", "#a82a1e", .6, dirt=.25), wall=surf("shw", "#e9ecee", .5, dirt=.25, drips=.2, var=.05), yel=surf("shy", "#ffc41f", .45, dirt=.15, coat=.2), steel=surf("shs", "#b8c0c8", .35, metal=1.0, dirt=.15))
    def go():
        X, Y = 23.0, 14.0; top = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
        box((2 * X, 2 * Y, .5), (0, 0, -.25), mat=m["deck"], bevel=.05); box((2 * X - .6, 2 * Y - .6, 3.4), (0, 0, -2.0), mat=m["hull"], bevel=.10); box((2 * X - .5, 2 * Y - .5, .9), (0, 0, -3.6), mat=m["red"], bevel=.05)
        quad(21.0, 21.0, (0, 0, .012), (-90, 0, 0), picture("sh_circle", T6 + "circle.png", .5, coat=.15, alpha=True))
        for s in (-1, 1):
            box((2 * X, .30, .40), (0, s * (Y - .15), .20), mat=m["yel"], bevel=.04)
            for k in range(23): box((.5, .31, .41), (-X + 1 + 2 * k, s * (Y - .15), .20), mat=surf("shk", "#1d1d22", .5, dirt=.15), bevel=.04)
            # wings with little engines that keep it in place
            for q in (-1, 1): box((2.6, 2.4, 1.5), (q * (X - 1.5), s * (Y + .5), -.10), mat=m["wall"], bevel=.10); cyl(.34, 1.1, (q * (X - 1.5), s * (Y + .5), 1.15), mat=m["steel"], n=24, bevel=.04); cyl(.46, .12, (q * (X - 1.5), s * (Y + .5), 1.72), mat=m["yel"], n=28, bevel=.02)
        for q in (-1, 1):
            box((3.0, 15.0, 3.6), (q * (X - 2.0), 0, 1.8), mat=m["wall"], bevel=.10)
            for k in range(7): box((.05, 1.5, 2.6), (q * (X - 2.0) - q * 1.53, -6 + 2 * k, 1.8), mat=m["hull"], bevel=.03)
            box((3.1, 15.1, .22), (q * (X - 2.0), 0, 3.66), mat=m["yel"], bevel=.03); rod((q * (X - 1.6), 5.6, 3.7), (q * (X - 1.6), 5.6, 7.6), .10, m["steel"]); ball(.50, (q * (X - 1.6), -4.5, 4.35), m["wall"], seg=28); rod((q * (X - 1.6), -4.5, 3.7), (q * (X - 1.6), -4.5, 4.1), .16, m["steel"])
        if sign:
            for y, r in ((-Y - .02, 0),): quad(17.0, 2.9, (0, y - .30, -1.95), (0, 0, r), picture("sh_name", T6 + "landhere.png", .4, coat=.3, alpha=True))
            quad(17.0, 2.9, (0, Y + .32, -1.95), (0, 0, 180), picture("sh_name", T6 + "landhere.png", .4, coat=.3, alpha=True))
    return group("ship", go)


if __name__ == "__main__":
    import time
    A = sys.argv[1:]; W = A[0] if A else "his"
    reset(); world_gradient("#dcecf6", "#5fa6e4", "#c8b89a", 1.1); sun((.5, .5, -.72), 4.5, "#ffe9c6", .8)
    box((200, 200, .2), (0, 0, -1.8), mat=surf("gr", "#c9b48c", .8), bevel=0)
    if W == "his": e = his(True, True, "open", "open"); C = (( -9, -15, 6.5), (0, 0, 9.6), 24)
    if W == "waf": e = his(True, True, "open", "open"); C = ((-3.0, -4.6, 14.6), (0, 0, 13.9), 30)
    if W == "sm": e = smooth(True, True, "open"); C = ((-9, -15, 6.5), (0, 0, 9.6), 24)
    if W == "eng": e = his(False, True, "open", "open"); C = ((-4.5, -7.0, -.6), (0, 0, 2.0), 26)
    if W == "ship": e = ship(); h = his(False, True, "open", "open"); h.location = (0, 0, -LEG_Z); C = ((-26, -44, 14), (0, 0, 5), 26)
    cycles(432, 768, 16, 5, 3, 4, 4); bpy.context.scene.cycles.adaptive_threshold = .08; set_cam(dict(loc=C[0], target=C[1], lens=C[2], roll=0)); t = time.time(); render("/home/claude/jet/rkt/pv/r_%s.png" % W); print(W, "%.1f" % (time.time() - t), flush=True)
