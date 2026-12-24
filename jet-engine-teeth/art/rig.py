"""Animatable versions of the cast. The approved drawings in cast.py are sliced into parts
(body, sleeves, head, hat ...), recorded once as Skia pictures and replayed under a pose.

A pose is a plain dict; see POSE for every control and its default.
"""
import math
import textwrap

import numpy as np
import skia

import cast
from cast import (GLOVE, INK, SKIN, SKIN_SH, boot, brow, button, capsule, eye, fist, head, limb, point_hand, spectacles_glint, thumb_down)
from ink import Art, col, mix, op_and, op_or, op_sub, oval, poly, rrect, smooth, xf

_src = open("/home/claude/jet/art/cast.py").read().split("\n")
_pics = {}


def capsule(x0, y0, x1, y1, r0, r1=None):
    """Finger shape drawn as one outline (joining two circles and a box sometimes loses the box)."""
    r1 = r0 if r1 is None else r1
    L = math.hypot(x1 - x0, y1 - y0) or 1e-6
    a = math.atan2(y1 - y0, x1 - x0)
    b = math.acos(max(-1.0, min(1.0, (r0 - r1) / L)))
    n = 40
    pts = [(x1 + r1 * math.cos(a - b + 2 * b * i / n), y1 + r1 * math.sin(a - b + 2 * b * i / n)) for i in range(n + 1)]
    pts += [(x0 + r0 * math.cos(a + b + (2 * math.pi - 2 * b) * i / n), y0 + r0 * math.sin(a + b + (2 * math.pi - 2 * b) * i / n)) for i in range(n + 1)]
    return poly(pts)


cast.capsule = capsule


def union(parts):
    o = skia.OpBuilder()
    for q in parts:
        o.add(q, skia.PathOp.kUnion_PathOp)
    return o.resolve()


class Rec(Art):
    """Art canvas that records instead of drawing."""

    def __init__(self):
        self.rec = skia.PictureRecorder()
        self.c = self.rec.beginRecording(skia.Rect.MakeLTRB(-14, -14, 14, 14))
        self.s = 1.0

    def done(self):
        return self.rec.finishRecordingAsPicture()


def layer(a, key, fn, *args):
    k = (key,) + tuple(args)
    if k not in _pics:
        r = Rec()
        fn(r, *args)
        _pics[k] = r.done()
    a.c.drawPicture(_pics[k])


def part(l0, l1, pre=(), args=(), sub=()):
    """Compile lines l0..l1 (1-based, inclusive) of cast.py into a painter."""
    body = [_src[i - 1] for i in pre] + _src[l0 - 1:l1]
    t = textwrap.dedent("\n".join(body))
    for a, b in sub:
        assert a in t, a
        t = t.replace(a, b)
    code = "def f(a%s):\n%s\n" % ("".join(", " + q for q in args), textwrap.indent(t, "    "))
    ns = {}
    exec(compile(code, "part%d" % l0, "exec"), cast.__dict__ | {}, ns)
    f = ns["f"]
    f.__globals__.update(cast.__dict__)
    return f


# ------------------------------------------------------------------ parts lifted from the approved drawings
H_body = part(156, 212, (147,))
H_sleeve = part(216, 226, (147,), ("s",), (("        if s > 0:\n            limb(a, [(0.55, 1.18), (1.22, 1.88), (1.36, 1.20)])\n", ""),)) if False else None
H_headbase = part(248, 263, sub=(("(-0.62, -1.14), (0, -1.24), (0.62, -1.14)", "(-0.62, -1.00), (0, -1.06), (0.62, -1.00)"),))
H_goggles = part(265, 281)
H_marks = part(289, 295)
B_body = part(308, 353, (301,))
B_hat = part(423, 442)
B_side = part(396, 398)
B_mo = part(410, 415)
B_vein = part(417, 421)
E_body = part(454, 483, (448,))
E_clip = part(492, 500, (), (), ())
E_head = part(508, 545, (), ("lid", "dx"), (("lid=0.42", "lid=lid"), ("eye(a, x + 0.055,", "eye(a, x + 0.055 + dx,")))
L_body = part(558, 586, (551,))
L_head = part(599, 643)
U_body = part(656, 690, (649,))
U_blue = part(694, 702)
U_head = part(711, 757, (), ("lid", "dx"), (("lid=0.46", "lid=lid"), ("eye(a, x, 0.06,", "eye(a, x + dx, 0.06,")))
P_case = part(766, 782)
P_body = part(787, 813, (763, 764))
P_head = part(838, 891, (763, 764))


# ------------------------------------------------------------------ pose
POSE = dict(
    hl=None, hr=None,            # hand targets in head units (None = the approved stance)
    bl="auto", br="auto",        # elbow side: +1 out, -1 down
    sl="fist", sr="fist",        # hand shapes: fist point open thumb none
    rl=None, rr=None,            # hand angle override (deg)
    pl=None, pr=None,            # prop painters: fn(a) drawn in the hand frame, under the fingers
    hx=0.0, hy=0.0, ht=0.0,      # head offset and tilt
    lean=0.0, sq=0.0,            # body lean (deg), squash (+ = shorter and wider)
    look=0.0, looky=0.0,         # eye shift
    lid=0.40, lid2=None,         # eyelids 0 open .. 1 shut
    eyes="drop",                 # drop wide shut happy
    browL=0.0, browR=0.0, browA=0.0,   # raise left/right, anger tilt
    mouth="smirk", open=0.0,     # shape, and how far a talking mouth is open
    flush=0.0, steam=0.0, sweat=0.0, vein=0.0,
    walk=None, face=1,           # walk phase in cycles; face = direction the feet travel
    gog=0.0,                     # hero: 0 goggles on the forehead .. 1 over the eyes
    hat=1.0, muffs=0.0, hair=0.0,   # boss: hat lift (0 = off), earmuff position, hair blown back 0..1
    t=0.0,                       # seconds, for little loops
)


def P(**k):
    p = dict(POSE)
    p.update(k)
    return p


def ik(S, H, L1, L2, bend):
    dx, dy = H[0] - S[0], H[1] - S[1]
    d = math.hypot(dx, dy) or 1e-6
    if d > (L1 + L2) * 0.985:
        k = d / ((L1 + L2) * 0.985)
        L1, L2 = L1 * k, L2 * k
    if d < abs(L1 - L2) * 1.05:
        d = abs(L1 - L2) * 1.05
    c = max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))
    a = math.atan2(dy, dx) + bend * math.acos(c)
    return (S[0] + L1 * math.cos(a), S[1] + L1 * math.sin(a))


def open_hand(a, x, y, rot=0.0, flip=1, s=1.0, color=GLOVE):
    """Flat open palm, fingers along +x."""
    with a.at(x, y, rot, s, s * flip):
        p = union([capsule(0.10, -0.02, 0.24, 0.0, 0.205, 0.19)]
                  + [capsule(q[0], q[1], q[2], q[3], q[4], q[4] * 0.92) for q in
                     ((0.24, -0.135, 0.56, -0.20, 0.066), (0.26, -0.035, 0.64, -0.055, 0.069), (0.26, 0.065, 0.60, 0.085, 0.066), (0.22, 0.150, 0.50, 0.215, 0.058), (0.04, -0.14, 0.18, -0.37, 0.070, 0.062 / 0.92))])
        a.shape(p, color, 0.050, shade="#a99fc0", sa=0.45, sdx=0.05, sdy=0.05, sblur=0.04)


def hand(a, shape, x, y, rot, flip, s):
    if shape == "fist":
        fist(a, x, y, rot, flip, s)
    elif shape == "point":
        point_hand(a, x, y, rot, flip, s)
    elif shape == "open":
        open_hand(a, x, y, rot, flip, s)
    elif shape == "thumb":
        thumb_down(a, x, y, flip, s)


def arm(a, p, side, S, E0, H0, sleeve, w=0.155, hs=1.0, rot0=0.0, flip0=1, draw="all"):
    """One arm: black limb, rotated sleeve, glove and whatever it holds."""
    k = "l" if side < 0 else "r"
    H = p["h" + k]
    L1 = math.hypot(E0[0] - S[0], E0[1] - S[1])
    L2 = math.hypot(H0[0] - E0[0], H0[1] - E0[1])
    if H is None:
        H, E = H0, E0
        rot = rot0
    else:
        # hand on the hip: elbow points out; hand raised: elbow hangs down, clear of the face
        b = p["b" + k]
        if b == "auto":
            b = max(-1.0, min(1.0, (H[1] - S[1] - 0.30) / 0.30))
        # rubber-hose arm: shorter when folded, so the elbow never sticks out like a stub
        q = math.hypot(H[0] - S[0], H[1] - S[1]) / (L1 + L2)
        q = min(1.0, 0.62 + 0.50 * q) * p.get("rub", 1.0)        # rub > 1 lets a raised arm curve outward
        E = ik(S, H, L1 * q, L2 * q, -side * b)
        rot = math.degrees(math.atan2(H[1] - E[1], H[0] - E[0]))
    if p["r" + k] is not None:
        rot = p["r" + k]
    if draw in ("all", "limb"):
        limb(a, [S, E, H], w)
    if draw in ("all", "sleeve"):
        d = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0]) - math.atan2(E0[1] - S[1], E0[0] - S[0]))
        with a.at(S[0], S[1], d):
            with a.at(-S[0], -S[1]):
                sleeve(side)
    if draw in ("all", "hand"):
        pr = p["p" + k]
        fl = flip0 if p["h" + k] is None else (1 if side > 0 else -1)
        if pr:
            with a.at(H[0], H[1]):
                pr(a, rot, side)
        shape = p["s" + k]
        if shape != "none":
            c = 0.10
            hx, hy = H[0] - c * math.cos(math.radians(rot)) * hs, H[1] - c * math.sin(math.radians(rot)) * hs
            hand(a, shape, hx, hy, rot, fl, hs)
        pf = p.get("f" + k)
        if pf:
            with a.at(H[0], H[1]):
                pf(a, rot, side)
    return H, E


def legs(a, p, hipx, hipy, footx, ankle, w, bootfn, swing=0.62, liftmax=0.34):
    """Two legs. Standing uses the approved foot spots; walking swings them."""
    ph = p["walk"]
    L = []
    if ph is None:
        for s, fx in ((-1, footx[0]), (1, footx[1])):
            L.append((s, fx, ankle, s, 0.0))
    else:
        for s, off in ((-1, 0.0), (1, 0.5)):
            u = (ph + off) % 1.0
            if u < 0.5:                                # on the ground, sliding back
                x, y = 1 - 4 * u, 0.0
            else:                                      # swinging forward
                v = (u - 0.5) * 2
                x, y = -1 + 2 * (0.5 - 0.5 * math.cos(math.pi * v)), math.sin(math.pi * v)
            L.append((s, (footx[0] + footx[1]) / 2 + s * 0.12 + p["face"] * swing * x, ankle - liftmax * y, p["face"], y))
    for s, fx, fy, d, lift in L:
        kx = (s * hipx + fx) / 2 + (0.10 * s if ph is None else p["face"] * (0.12 + 0.30 * lift))
        limb(a, [(s * hipx, hipy), (kx, (hipy + fy) / 2), (fx, fy - 0.06)], w)
        with a.at(fx, fy, -18 * lift * d):
            with a.at(-fx, -fy):
                bootfn(fx, fy, d)


# ------------------------------------------------------------------ faces
def eye_wide(a, x, y, r=0.27, pup=0.085, lx=0.0, ly=0.0, w=0.058):
    o = oval(x, y, r * 0.94, r, sq=2.1)
    a.fill(o, "#ffffff")
    a.inner(o, SKIN_SH, 0.5, 0.05, 0.05, 0.05)
    a.ink(o, w)
    q = oval(x + lx * r * 0.55, y + ly * r * 0.5, pup, pup * 1.12)
    a.fill(q, INK)
    a.fill(oval(x + lx * r * 0.55 - pup * 0.3, y + ly * r * 0.5 - pup * 0.35, pup * 0.32), "#ffffff")


def eyes(a, p, xs, y, rx, ry, tilts, skin=SKIN, low=0.0, w=0.062, ext=1.75, wide=0.27, by=0.0):
    k = p["eyes"]
    dx, dy = 0.10 * p["look"], 0.07 * p["looky"]
    l2 = p["lid"] if p["lid2"] is None else p["lid2"]
    for i, x in enumerate(xs):
        if k == "wide":
            eye_wide(a, x + dx * 0.3, y - 0.02 + dy * 0.3, wide, wide * 0.30, p["look"], p["looky"])
        elif k == "happy":
            a.line([(x - 0.21, y + 0.06), (x, y - 0.13), (x + 0.21, y + 0.06)], 0.075, taper=(0.15, 0.15))
        elif k == "shut":
            a.line([(x - 0.19, y - 0.01), (x, y + 0.075), (x + 0.19, y - 0.01)], 0.068, taper=(0.2, 0.2))
        elif k == "squint":
            s = -1 if i == 0 else 1
            a.line([(x + s * 0.17, y - 0.14), (x - s * 0.10, y), (x + s * 0.17, y + 0.12)], 0.070, taper=(0.2, 0.2))
        else:
            eye(a, x + dx, y + dy, rx, ry, lid=(p["lid"], l2)[i], tilt=tilts[i], skin=skin, low=low, w=w, ext=ext)


def tooth_lines(a, cx, y0, y1, xs):
    for x in xs:
        a.line([(cx + x, y0), (cx + x, y1)], 0.016, "#8a7d95", taper=None)


def mouth(a, kind, cx, cy, v=0.0, s=1.0, t=0.0, tongue="#ee6a6f"):
    """Mouth shapes shared by the cast; v = openness for talking mouths."""
    with a.at(cx, cy, 0, s, s):
        if kind == "smirk":
            a.line([(-0.36, 0.02), (-0.04, 0.105), (0.28, 0.02), (0.46, -0.17)], 0.066, taper=(0.45, 0.12))
            a.line([(0.395, -0.225), (0.50, -0.19), (0.565, -0.105)], 0.038, taper=(0.3, 0.3))
        elif kind == "smile":
            a.line([(-0.46, -0.09), (-0.24, 0.10), (0.06, 0.15), (0.34, 0.08), (0.52, -0.11)], 0.066, taper=(0.12, 0.12))
            a.line([(-0.55, -0.06), (-0.485, -0.115), (-0.40, -0.145)], 0.036, taper=(0.3, 0.3))
            a.line([(0.46, -0.165), (0.545, -0.135), (0.61, -0.08)], 0.036, taper=(0.3, 0.3))
        elif kind == "flat":
            a.line([(-0.30, 0.02), (0.02, 0.0), (0.32, 0.02)], 0.062, taper=(0.2, 0.2))
        elif kind == "frown":
            a.line([(-0.33, 0.10), (0.0, -0.04), (0.33, 0.10)], 0.062, taper=(0.25, 0.25))
        elif kind == "worry":
            q = [(-0.42 + 0.07 * i, 0.03 + 0.045 * math.sin(i * 1.55 + 9 * t)) for i in range(13)]
            a.line(q, 0.058, taper=(0.15, 0.15))
        elif kind == "o":
            r = 0.10 + 0.12 * v
            o = oval(0, 0.02, r * 0.86, r * 1.1)
            a.fill(o, "#4a1226"); a.ink(o, 0.052)
        elif kind == "grin":
            w0 = 0.54
            m = smooth([(-w0, -0.10, "c"), (-0.2, -0.03), (0.2, -0.03), (w0, -0.10, "c"), (0.42, 0.16), (0.15, 0.30), (-0.15, 0.30), (-0.42, 0.16)])
            a.fill(m, "#ffffff")
            with a.clip(m):
                tooth_lines(a, 0, -0.2, 0.4, (-0.40, -0.27, -0.135, 0.0, 0.135, 0.27, 0.40))
                a.line([(-0.5, 0.095), (0, 0.135), (0.5, 0.095)], 0.020, "#8a7d95", taper=None)
            a.inner(m, SKIN_SH, 0.5, 0.05, 0.05, 0.05)
            a.ink(m, 0.056)
            for sg in (-1, 1):
                a.line([(sg * (w0 - 0.045), -0.175), (sg * (w0 + 0.045), -0.11), (sg * (w0 + 0.055), -0.03)], 0.038, taper=(0.3, 0.3))
        elif kind == "grit":
            m = smooth([(-0.42, -0.08), (-0.2, -0.11), (0.2, -0.11), (0.42, -0.08), (0.45, 0.05), (0.40, 0.17), (0.2, 0.19), (-0.2, 0.19), (-0.40, 0.17), (-0.45, 0.05)])
            a.fill(m, "#ffffff")
            with a.clip(m):
                tooth_lines(a, 0, -0.2, 0.3, (-0.30, -0.15, 0.0, 0.15, 0.30))
                a.line([(-0.5, 0.04), (0, 0.045), (0.5, 0.04)], 0.022, "#8a7d95", taper=None)
            a.ink(m, 0.056)
        elif kind in ("talk", "yell"):
            big = kind == "yell"
            hw = (0.40 if big else 0.30) + 0.05 * v
            h = (0.18 if big else 0.05) + (0.52 if big else 0.30) * v
            top = -0.06 - 0.10 * v * (1.2 if big else 1)
            m = smooth([(-hw, top + 0.04), (-hw * 0.45, top - 0.03), (hw * 0.45, top - 0.03), (hw, top + 0.04), (hw * 0.92, top + h * 0.62), (hw * 0.42, top + h), (-hw * 0.42, top + h),
                        (-hw * 0.92, top + h * 0.62)])
            a.fill(m, "#4a1226")
            with a.clip(m):
                a.fill(oval(0.02, top + h + 0.02, hw * 0.68, h * 0.42), tongue)
                a.fill(rrect(-hw * 0.80, top - 0.08, hw * 1.6, 0.08 + min(0.13, h * 0.30), 0.03), "#ffffff")
                if big:
                    a.fill(rrect(-hw * 0.62, top + h - 0.075, hw * 1.24, 0.14, 0.03), "#ffffff")
                    tooth_lines(a, 0, top - 0.1, top + 0.13, (-0.24, -0.12, 0.0, 0.12, 0.24))
            a.ink(m, 0.054)


def sweat(a, x, y, k, s=1.0):
    """Bead of sweat sliding down; k 0..1."""
    if k <= 0:
        return
    q = min(1.0, k * 5)
    yy = y + 0.55 * max(0.0, k - 0.15)
    with a.at(x, yy, 0, s * q, s * q):
        d = smooth([(0, -0.24, "c"), (0.115, -0.02), (0.085, 0.10), (0, 0.13), (-0.085, 0.10), (-0.115, -0.02)])
        a.shape(d, "#7fd6ff", 0.036, shade="#2f7fc0", sa=0.5, sdx=0.04, sdy=0.03, sblur=0.03, lite="#ffffff", la=0.95)


def steam(a, x, y, d, t, k):
    """Puffs of steam shooting out of an ear."""
    if k <= 0:
        return
    for i in range(5):
        u = (t * 1.9 + i / 5.0) % 1.0
        r = (0.09 + 0.26 * u) * (0.6 + 0.4 * k)
        px, py = x + d * (0.10 + 1.05 * u * k), y - 0.55 * u ** 1.5 * k + 0.05 * math.sin(9 * u + i)
        al = min(1.0, 8 * u) * (1 - max(0.0, (u - 0.62) / 0.38)) * min(1.0, 1.6 * k)
        c = op_or(oval(px, py, r, r * 0.92, wob=0.10, seed=i), op_or(oval(px + r * 0.55 * d, py - r * 0.25, r * 0.62, r * 0.58), oval(px - r * 0.45 * d, py + r * 0.12, r * 0.55, r * 0.52)))
        a.ink(c, 0.075, INK, 0.9 * al)
        a.fill(c, "#ffffff", al)
        a.inner(c, "#b7b2dc", 0.75 * al, 0.05 * d, 0.07, 0.06)


# ------------------------------------------------------------------ props
def snips(open_=0.0):
    def f(a, rot, side):
        def draw(b):
            for s in (-1, 1):
                with b.at(0, 0, s * (6 + 9 * open_)):
                    h = smooth([(s * 0.03, -0.04), (s * 0.16, 0.20), (s * 0.19, 0.60), (s * 0.15, 0.98)], closed=False)
                    b.ink(h, 0.215, INK, bias=0)
                    b.ink(h, 0.135, "#dc2f35", bias=0)
                    b.ink(xf(h, dx=-0.030), 0.034, "#ff9d8f", 0.9, bias=0, taper=(0.3, 0.3))
            for s in (1, -1):
                with b.at(0, 0, s * -(1 + 14 * open_), s, 1):
                    bl = smooth([(-0.07, 0.10), (-0.15, -0.12), (-0.21, -0.48), (-0.15, -0.86), (-0.015, -1.10, "c"), (0.02, -0.60), (0.035, -0.10), (0.03, 0.10)])
                    b.lin(bl, (-0.22, 0), (0.04, 0), ["#8fa3b8", "#f4f9ff", "#b7c7d8"], [0, 0.55, 1])
                    b.line([(-0.015, -1.05), (-0.055, -0.62), (-0.035, -0.12)], 0.022, "#6d8096", 0.8)
                    b.ink(bl, 0.046)
            button(b, 0, 0.0, 0.085, "#c9d3df")
        with a.at(0, 0, rot + 90):
            with a.at(0.02, -0.80):
                layer(a, "snips", lambda b, o: draw(b), round(open_, 2))
    return f


def bar_prop(name, painter, angle=0.0, dx=0.0, dy=0.0, s=1.0):
    """Prop painted with its handle at the origin pointing along +x; rides the hand angle."""
    def f(a, rot, side):
        with a.at(0, 0, rot + angle, s, s):
            with a.at(dx, dy):
                layer(a, name, painter)
    return f


def _file(a):
    h = smooth([(-0.42, -0.07), (-0.10, -0.095), (0.16, -0.075), (0.20, 0.0), (0.16, 0.075), (-0.10, 0.095), (-0.42, 0.07), (-0.47, 0)])
    bl = poly([(0.18, -0.055), (0.34, -0.085), (1.62, -0.075), (1.80, 0.0), (1.62, 0.075), (0.34, 0.085), (0.18, 0.055)])
    a.lin(bl, (0, -0.09), (0, 0.09), ["#f2f6fb", "#a9b6c4", "#6d7a8a"], [0, 0.45, 1])
    with a.clip(bl):
        for i in range(32):
            x = 0.36 + i * 0.042
            a.line([(x, -0.09), (x + 0.07, 0.09)], 0.011, "#4c5866", 0.85, taper=None)
    a.ink(bl, 0.044)
    a.shape(h, "#e8a33c", 0.050, shade="#8a4a08", sa=0.6, sdx=0.03, sdy=0.05, sblur=0.04, lite="#ffe6b0", la=0.8)
    a.shape(rrect(0.13, -0.075, 0.085, 0.15, 0.02), "#c9d3df", 0.030)


def _knife(a):
    """Bread knife with a saw-tooth edge: the twin of the engine's zigzag rim."""
    h = smooth([(-0.58, -0.085, "c"), (-0.2, -0.115), (0.10, -0.095, "c"), (0.10, 0.105, "c"), (-0.18, 0.115), (-0.40, 0.135), (-0.60, 0.10)])
    pts = [(0.10, -0.115, "c"), (1.95, -0.125, "c"), (2.22, 0.02, "c")]
    n = 11
    x1, x0 = 2.18, 0.20
    for i in range(n):
        xa = x1 - (x1 - x0) * i / n
        xb = x1 - (x1 - x0) * (i + 0.5) / n
        pts += [(xa, 0.075, "c"), (xb, 0.215, "c")]
    pts += [(0.20, 0.075, "c"), (0.10, 0.075, "c")]
    bl = smooth(pts)
    a.lin(bl, (0, -0.12), (0, 0.22), ["#ffffff", "#dfe8f2", "#93a5b8"], [0, 0.5, 1])
    with a.clip(bl):
        a.line([(0.15, 0.02), (2.15, 0.02)], 0.022, "#8fa0b2", 0.9, taper=None)
        a.fill(poly([(0.5, -0.2), (0.75, -0.2), (0.6, 0.3), (0.35, 0.3)]), "#ffffff", 0.7)
    a.ink(bl, 0.044)
    a.shape(h, "#9a5a2c", 0.050, shade="#42200c", sa=0.6, sdx=0.05, sdy=0.05, sblur=0.04, lite="#e2a66c", la=0.6)
    for x in (-0.42, -0.18, 0.0):
        button(a, x, 0.005, 0.032, "#e8c06a")


def _mug(a):
    hd = smooth([(0.24, -0.18), (0.50, -0.20), (0.55, 0.02), (0.44, 0.20), (0.24, 0.17)], closed=False)
    a.ink(hd, 0.165, INK, bias=0)
    a.ink(hd, 0.085, "#fdfdfd", bias=0)
    mug = smooth([(-0.295, -0.34, "c"), (0.295, -0.34, "c"), (0.27, 0.25), (0.19, 0.35), (-0.19, 0.35), (-0.27, 0.25)])
    a.shape(mug, "#ffffff", 0.050, shade="#8894bd", sa=0.65, sdx=0.11, sdy=0.03, sblur=0.06)
    with a.clip(mug):
        a.fill(poly([(-0.4, -0.36), (0.4, -0.36), (0.4, -0.245), (-0.4, -0.245)]), "#d8323a")
    a.ink(mug, 0.050)
    rim = oval(0, -0.34, 0.297, 0.083)
    a.shape(rim, "#fff6f0", 0.040)
    a.fill(oval(0, -0.332, 0.245, 0.055), "#5a2d17")
    a.fill(oval(-0.06, -0.342, 0.10, 0.018), "#a8683f", 0.9)
    a.text("BOSS", -0.012, 0.150, 0.290, INK)


def _mughand(a):
    a.shape(smooth([(-0.20, -0.20), (0.02, -0.27), (0.20, -0.16), (0.24, 0.06), (0.17, 0.25), (-0.03, 0.30), (-0.19, 0.22), (-0.23, 0.02)]),
            GLOVE, 0.052, shade="#a99fc0", sa=0.5, sdx=0.06, sdy=0.05, sblur=0.04)
    for y in (-0.115, 0.005, 0.125):
        a.shape(capsule(-0.17, y, -0.01, y + 0.008, 0.066, 0.064), GLOVE, 0.040)
    a.shape(capsule(-0.22, -0.235, 0.02, -0.215, 0.066, 0.070), GLOVE, 0.042)


def mug(shake=0.0, t=0.0, steam_=1.0, spill=0.0):
    """Coffee mug and the hand through its handle; use hand shape 'none'."""
    def f(a, rot, side):
        j = shake * 0.05
        ox, oy = j * math.sin(71 * t), j * math.cos(83 * t)
        with a.at(ox, oy, shake * 5 * math.sin(64 * t), side, 1):
            with a.at(-0.52, -0.03):
                if side < 0:
                    # keep the word readable when the hand is mirrored
                    with a.at(0, 0, 0, 1, 1):
                        layer(a, "mugM", lambda b: _mug_m(b))
                else:
                    layer(a, "mug", _mug)
                if steam_ > 0:
                    for i, (x, h, al) in enumerate(((-0.08, 0.55, 0.9), (0.11, 0.42, 0.75))):
                        w = 0.05 * math.sin(3.1 * t + i * 2)
                        q = smooth([(x, -0.46), (x - 0.10 + w, -0.46 - h * 0.3), (x + 0.07 - w, -0.46 - h * 0.62), (x - 0.03 + w, -0.46 - h)], closed=False)
                        a.ink(q, 0.085, "#ffffff", al * steam_, bias=0, taper=(0.5, 0.7))
                if spill > 0:
                    for i in range(6):
                        u = (t * 2.7 + i * 0.173) % 1.0
                        x, y = -0.2 + 0.08 * i + 0.25 * (i - 2.5) / 2.5 * u, -0.42 - 0.9 * u + 1.3 * u * u
                        o = oval(x, y, 0.045 * (1 - 0.4 * u))
                        a.fill(o, "#6a3a1c", spill); a.ink(o, 0.022, INK, spill)
            layer(a, "mughand", _mughand)
    return f


def _mug_m(a):
    with a.at(0, 0, 0, 1, 1):
        hd = smooth([(0.24, -0.18), (0.50, -0.20), (0.55, 0.02), (0.44, 0.20), (0.24, 0.17)], closed=False)
        a.ink(hd, 0.165, INK, bias=0)
        a.ink(hd, 0.085, "#fdfdfd", bias=0)
        m = smooth([(-0.295, -0.34, "c"), (0.295, -0.34, "c"), (0.27, 0.25), (0.19, 0.35), (-0.19, 0.35), (-0.27, 0.25)])
        a.shape(m, "#ffffff", 0.050, shade="#8894bd", sa=0.65, sdx=0.11, sdy=0.03, sblur=0.06)
        with a.clip(m):
            a.fill(poly([(-0.4, -0.36), (0.4, -0.36), (0.4, -0.245), (-0.4, -0.245)]), "#d8323a")
        a.ink(m, 0.050)
        rim = oval(0, -0.34, 0.297, 0.083)
        a.shape(rim, "#fff6f0", 0.040)
        a.fill(oval(0, -0.332, 0.245, 0.055), "#5a2d17")
    with a.at(0, 0, 0, -1, 1):
        a.text("BOSS", 0.012, 0.150, 0.290, INK)


def _cloth(a):
    r = smooth([(-0.34, -0.16), (0.02, -0.26), (0.36, -0.14), (0.44, 0.10), (0.26, 0.24, "c"), (0.10, 0.17), (-0.06, 0.30, "c"), (-0.20, 0.19), (-0.42, 0.26, "c"), (-0.42, 0.02)])
    a.shape(r, "#e23b3b", 0.046, shade="#6d0f1e", sa=0.55, sdx=0.07, sdy=0.06, sblur=0.05, lite="#ff9f8a", la=0.6)
    for x, y in ((-0.18, 0.0), (0.02, -0.10), (0.20, 0.02), (0.05, 0.10), (-0.30, 0.10)):
        a.fill(oval(x, y, 0.028), "#fff1e6")


def cloth(a, rot, side):
    with a.at(0.10 * math.cos(math.radians(rot)), 0.10 * math.sin(math.radians(rot))):
        layer(a, "cloth", _cloth)


def _clip(a):
    with a.at(0, 0, 0):
        E_clip(a)


def clipboard(a, rot, side):
    with a.at(0.56, -0.22, -7):
        layer(a, "clip", _clip)


def _binoc(a):
    for s in (-1, 1):
        b = smooth([(s * 0.06, -0.20, "c"), (s * 0.34, -0.23, "c"), (s * 0.42, 0.30, "c"), (s * 0.06, 0.28, "c")])
        a.shape(b, "#2b2f3a", 0.052, shade="#0c0d14", sa=0.6, sdx=0.07, sdy=0.02, sblur=0.05, lite="#6f7a90", la=0.6)
        o = oval(s * 0.235, 0.30, 0.215, 0.10)
        a.shape(o, "#8a94a8", 0.042)
        a.lin(oval(s * 0.235, 0.30, 0.165, 0.070), (0, 0.23), (0, 0.37), ["#123a6a", "#59c6ee"], None)
    a.shape(rrect(-0.09, -0.06, 0.18, 0.20, 0.04), "#e0a93b", 0.036)


def _binoc_up(a):
    """Seen from the front, pressed to the eyes."""
    a.shape(rrect(-0.20, -0.10, 0.40, 0.20, 0.06), "#2b2f3a", 0.045)
    for s in (-1, 1):
        o = oval(s * 0.33, 0, 0.30, 0.31, sq=2.2)
        a.shape(o, "#343a48", 0.056, shade="#0c0d14", sa=0.6, sdx=0.08, sdy=0.06, sblur=0.06, lite="#7d889e", la=0.7)
        g = oval(s * 0.33, 0, 0.215, 0.22, sq=2.2)
        a.lin(g, (0, -0.22), (0, 0.22), ["#0f2f5c", "#2f86b8", "#ffc069"], [0, 0.55, 1])
        with a.clip(g):
            a.fill(poly([(s * 0.33 - 0.17, 0.24), (s * 0.33 - 0.02, -0.24), (s * 0.33 + 0.07, -0.24), (s * 0.33 - 0.08, 0.24)]), "#ffffff", 0.75)
        a.ink(g, 0.036)


# ------------------------------------------------------------------ 1. hero
_H_sl = None


def _h_sleeve(a, s):
    sl = smooth([(s * 0.36, 0.93), (s * 0.60, 1.00), (s * 0.80, 1.28), (s * 0.70, 1.46, "c"), (s * 0.50, 1.40, "c"), (s * 0.44, 1.20)])
    a.fill(sl, "#fbf1da")
    with a.clip(sl):
        for i in range(4):
            a.line([(s * (0.34 + i * 0.12), 1.08 + i * 0.13), (s * (0.54 + i * 0.10), 1.00 + i * 0.12), (s * (0.80 + i * 0.10), 1.10 + i * 0.12)], 0.075, "#1f9aa3", taper=None)
    a.inner(sl, "#5a3b6e", 0.45, 0.07, 0.05, 0.05)
    a.ink(sl, 0.050)


def hero_face(a, p):
    HR_ = "#4a2a22"
    g = p["gog"]
    eyes(a, p, (-0.33, 0.37), 0.11, 0.115, 0.175, (3, -4))
    if g < 0.6:
        up = -0.10 if p["eyes"] == "wide" else 0.0
        an = p["browA"]
        brow(a, -0.16, -0.155 + up - p["browL"] + an * 0.10, -0.58, -0.135 + up - p["browL"] - an * 0.08, 0.125, 0.035, HR_)
        brow(a, 0.19, -0.215 + up - p["browR"] + an * 0.14, 0.62, -0.245 + up - p["browR"] - an * 0.08, 0.125, 0.10, HR_)
    mouth(a, p["mouth"], 0.10, 0.48, p["open"], 1.0, p["t"])
    layer(a, "h_marks", H_marks)


def hero(a, p):
    t = p["t"]
    legs(a, p, 0.27, 2.55, (-0.36, 0.62), 4.28, 0.165, lambda x, y, d: layer_boot(a, "hero", x, y, d, "#96592f"))
    with body_xf(a, p, 4.74, 2.6):
        slv = lambda s: layer(a, "h_sl", _h_sleeve, s)
        if p["hl"] is None:
            arm(a, p, -1, (-0.46, 1.16), (-1.16, 1.72), (-0.63, 2.17), slv, 0.155, 0.92, 40, 1, "limb")
        layer(a, "h_body", H_body)
        front = p.get("front", "")
        if "l" not in front:
            if p["hl"] is None:
                arm(a, p, -1, (-0.46, 1.16), (-1.16, 1.72), (-0.63, 2.17), slv, 0.155, 0.92, 40, 1, "sleeve")
                arm(a, p, -1, (-0.46, 1.16), (-1.16, 1.72), (-0.63, 2.17), slv, 0.155, 0.92, 40, 1, "hand")
            else:
                arm(a, p, -1, (-0.52, 1.17), (-1.16, 1.72), (-0.60, 2.20), slv, 0.155, 0.95, 40, 1)
        if "r" not in front:
            arm(a, p, 1, (0.55, 1.18), (1.22, 1.88), (1.38, 1.24), slv, 0.155, 1.02, -78, 1)
        with a.at(p["hx"], p["hy"] + 0.55, p["ht"]):
            with a.at(0, -0.55):
                layer(a, "h_head", H_headbase)
                g = p["gog"]
                if g < 0.5:
                    with a.at(0, -0.0 + 0.0):
                        layer(a, "h_gog", H_goggles)
                    hero_face(a, p)
                else:
                    hero_face(a, p)
                    with a.at(0, 0.82 * g):
                        layer(a, "h_gog", H_goggles)
                sweat(a, 0.86, -0.20, p["sweat"])
        if "l" in front:
            arm(a, p, -1, (-0.52, 1.17), (-1.16, 1.72), (-0.60, 2.20), slv, 0.155, 0.95, 40, 1)
        if "r" in front:
            arm(a, p, 1, (0.55, 1.18), (1.22, 1.88), (1.38, 1.24), slv, 0.155, 1.02, -78, 1)


def layer_boot(a, key, x, y, d, *args, **kw):
    with a.at(x, y):
        layer(a, "boot_" + key, lambda b, dd: boot(b, 0, 0, dd, *args, **kw), d)


from contextlib import contextmanager


@contextmanager
def body_xf(a, p, foot, pivot):
    """Lean, squash and walking bob for everything above the hips."""
    bob = 0.0
    if p["walk"] is not None:
        bob = -0.10 * abs(math.sin(2 * math.pi * p["walk"])) + 0.05
    sx, sy = 1 + 0.5 * p["sq"], 1 - p["sq"]
    a.c.save()
    a.c.translate(0, pivot + bob)
    a.c.rotate(p["lean"])
    a.c.scale(sx, sy)
    a.c.translate(0, -pivot)
    try:
        yield
    finally:
        a.c.restore()


# ------------------------------------------------------------------ 2. boss
def _b_sleeve(a, s):
    WH, WS = "#f6f8ff", "#8d9ac6"
    sl = smooth([(s * 0.66, 0.96), (s * 0.94, 1.06), (s * 1.20, 1.42), (s * 1.30, 1.56, "c"), (s * 1.05, 1.80, "c"), (s * 0.90, 1.62), (s * 0.74, 1.30)])
    a.shape(sl, WH, 0.052, shade=WS, sa=0.7, sdx=0.08, sdy=0.07, sblur=0.06)
    cu = smooth([(s * 1.20, 1.395, "c"), (s * 1.355, 1.565, "c"), (s * 1.085, 1.86, "c"), (s * 0.945, 1.675, "c")])
    a.shape(cu, "#ffffff", 0.046, shade=WS, sa=0.6, sdx=0.06, sdy=0.05, sblur=0.04)


B_HD = [(0, -1.02), (0.62, -0.88), (0.98, -0.42), (1.08, 0.10), (1.07, 0.52), (0.82, 0.90), (0.38, 1.05), (0, 1.075),
        (-0.38, 1.05), (-0.82, 0.90), (-1.07, 0.52), (-1.08, 0.10), (-0.98, -0.42), (-0.62, -0.88)]


def _b_head(a, fl):
    hd = smooth(B_HD)
    B_side(a)
    r = 1.08
    red = lambda c, k: mix(c, "#f0281c", k * fl)
    a.rad(hd, (-0.34 * r, -0.42 * r), 1.75 * r, [red("#ffffff", 0.55), red(SKIN, 0.80), red("#efe6e6", 0.95)], [0, 0.45, 1])
    a.inner(hd, mix(SKIN_SH, "#7a0a18", fl), 0.62, 0.17 * r, 0.15 * r, 0.12 * r)
    with a.clip(hd):
        k = 0.35 + 0.45 * fl
        a.lin(hd, (0, 1.075), (0, -1.02), [("#ff5a3c", k), ("#ff5a3c", 0.10 + 0.4 * fl), ("#ff5a3c", 0.25 * fl)], [0, 0.55, 1])
    a.ink(hd, 0.068)
    a.line([(-0.36, 0.905), (0, 0.955), (0.36, 0.905)], 0.030, mix("#a5809a", "#7a1020", fl), 0.9)


def boss_hair(a, k, t):
    """Comb-over: a few long strands. k 0 lying flat .. 1 blasted straight back (to the right)."""
    HC = "#4a4657"
    for i in range(7):
        x0 = -0.62 + i * 0.20
        y0 = -0.86 - 0.10 * math.cos((i - 3) * 0.5) - 0.02
        fl = 0.05 * math.sin(31 * t + i * 1.7) * k
        rest = [(x0, y0), (x0 + 0.26, y0 - 0.16), (x0 + 0.62, y0 - 0.02 + 0.05 * i)]
        blow = [(x0, y0), (x0 + 0.75, y0 - 0.20 + fl + 0.02 * i), (x0 + 1.75 + 0.10 * (i % 3), y0 - 0.30 + 0.07 * i + 3 * fl)]
        q = [(r[0] + (b[0] - r[0]) * k, r[1] + (b[1] - r[1]) * k) for r, b in zip(rest, blow)]
        a.line(q, 0.105, INK, taper=(0.0, 0.85))
        a.line(q, 0.055, HC, taper=(0.0, 0.85))


def _muff(a, s):
    c = smooth([(s * 0.96, -0.30), (s * 1.24, -0.36), (s * 1.42, -0.12), (s * 1.42, 0.28), (s * 1.24, 0.50), (s * 0.96, 0.46), (s * 0.90, 0.08)])
    a.shape(c, "#e23b3b", 0.056, shade="#6d0f1e", sa=0.6, sdx=0.09, sdy=0.07, sblur=0.06, lite="#ffb0a0", la=0.8)
    a.shape(smooth([(s * 0.92, -0.26), (s * 1.03, -0.30), (s * 1.05, 0.08), (s * 1.03, 0.45), (s * 0.92, 0.42), (s * 0.89, 0.08)]), "#2b2638", 0.040)


def _muff_band(a):
    b = smooth([(-1.20, -0.30), (-1.28, -1.05), (-0.75, -1.72), (0, -1.90), (0.75, -1.72), (1.28, -1.05), (1.20, -0.30)], closed=False)
    a.ink(b, 0.20, INK, bias=0)
    a.ink(b, 0.11, "#2f3646", bias=0)
    a.ink(xf(b, dy=-0.02), 0.030, "#8b97ad", 0.9, bias=0, taper=(0.3, 0.3))


def boss_face(a, p):
    fl = p["flush"]
    sk = mix(mix(SKIN, "#ffb9a6", 0.18), "#f0453a", fl)
    # eyes
    if p["eyes"] == "drop":
        eyes(a, p, (-0.44, 0.26), 0.05, 0.118, 0.165, (11, -11), skin=sk, low=1.0)
    else:
        eyes(a, p, (-0.42, 0.28), 0.03, 0.118, 0.165, (0, 0), skin=sk, wide=0.29)
    up = -0.20 if p["eyes"] == "wide" else 0.0
    an = p["browA"]
    brow(a, -0.20, -0.045 + up - p["browL"] - 0.18 * (1 - an) * (1 if an < 1 else 0), -0.80, -0.265 + up - p["browL"] + 0.10 * (1 - an), 0.205, 0.035, "#3a3644")
    brow(a, 0.03, -0.045 + up - p["browR"] - 0.18 * (1 - an) * (1 if an < 1 else 0), 0.62, -0.265 + up - p["browR"] + 0.10 * (1 - an), 0.205, 0.035, "#3a3644")
    if an > 0.6:
        a.line([(-0.125, -0.24), (-0.095, -0.13), (-0.115, -0.03)], 0.034, taper=(0.4, 0.3))
        a.line([(-0.015, -0.25), (-0.045, -0.14), (-0.025, -0.05)], 0.034, taper=(0.4, 0.3))
    k = p["mouth"]
    my = -0.10 * p["open"] if k in ("yell", "talk") else (-0.05 if k in ("grin",) else 0.0)
    if k in ("yell", "talk"):
        mouth(a, k, -0.09, 0.66, p["open"], 1.0, p["t"])
    elif k == "grin":
        mouth(a, "grin", -0.09, 0.66, 0, 1.02)
    elif k == "scowl":
        a.line([(-0.33, 0.785), (-0.09, 0.725), (0.15, 0.785)], 0.058, taper=(0.3, 0.3))
    elif k == "wobble":
        mouth(a, "worry", -0.09, 0.80, 0, 0.9, p["t"])
    else:
        mouth(a, k, -0.09, 0.78, p["open"], 0.8, p["t"])
    tw = p.get("mo", 0.0)          # moustache blown or bristling
    with a.at(-0.09, 0.45 + my, 0, 1 + 0.10 * tw, 1 - 0.05 * tw):
        with a.at(0.09, -0.45):
            layer(a, "b_mo", B_mo)
    if p["vein"] > 0:
        with a.at(0.70, -0.13, 12):
            s = 1 + 0.25 * math.sin(18 * p["t"]) * p["vein"]
            with a.at(0, 0, 0, s, s):
                a.line([(-0.09, -0.02), (-0.02, -0.03), (0.01, -0.10)], 0.040, "#d9322f", taper=(0.2, 0.2))
                a.line([(0.10, -0.01), (0.04, 0.0), (0.03, 0.09)], 0.040, "#d9322f", taper=(0.2, 0.2))
                a.line([(-0.06, 0.07), (-0.01, 0.045), (-0.02, 0.02)], 0.040, "#d9322f", taper=(0.2, 0.2))


def boss(a, p):
    legs(a, p, 0.40, 2.95, (-0.46, 0.46), 4.14, 0.175, lambda x, y, d: layer_boot(a, "boss", x, y, d, "#2a2433", "#120e18", None, 1.0, shine=True), liftmax=0.26)
    with body_xf(a, p, 4.60, 2.9):
        slv = lambda s: layer(a, "b_sl", _b_sleeve, s)
        front = p.get("front", "")
        if p["hl"] is None:
            arm(a, p, -1, (-0.82, 1.30), (-1.66, 1.86), (-1.10, 2.35), slv, 0.165, 1.0, 32, 1, "limb")
        layer(a, "b_body", B_body)
        L = lambda: arm(a, p, -1, (-0.86, 1.34), (-1.66, 1.86), (-1.10, 2.35), slv, 0.165, 1.0, 32, 1, *(() if p["hl"] is not None else ("sleeve",)))
        R = lambda: arm(a, p, 1, (0.88, 1.36), (1.86, 2.02), (2.10, 1.04), slv, 0.165, 1.0, -90, 1)
        if "l" not in front:
            L()
            if p["hl"] is None:
                arm(a, p, -1, (-0.86, 1.34), (-1.66, 1.86), (-1.10, 2.35), slv, 0.165, 1.0, 32, 1, "hand")
        if "r" not in front:
            R()
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
            with a.at(0, -0.6):
                if p["steam"] > 0:
                    for s in (-1, 1):
                        steam(a, s * 1.12, -0.12, s, p["t"] + 0.13 * s, p["steam"])
                if p["muffs"] > 0 and p["hat"] <= 0:
                    pass
                layer(a, "b_head", _b_head, round(p["flush"], 2))
                if p["hat"] <= 0:
                    boss_hair(a, p["hair"], p["t"])
                boss_face(a, p)
                if p["hat"] > 0:
                    with a.at(0, -(p["hat"] - 1)):
                        layer(a, "b_hat", B_hat)
                m = p["muffs"]
                if m > 0:
                    # m = 1 on the ears, falling to 0.01 = lifted clear off the head
                    dy = -(1 - m) * 1.9
                    sp = 1 + 0.10 * (1 - m)
                    with a.at(0, dy, 0, sp, 1):
                        layer(a, "b_band", _muff_band)
                        layer(a, "b_muff", _muff, -1)
                        layer(a, "b_muff", _muff, 1)
                sweat(a, 0.95, -0.10, p["sweat"])
        if "l" in front:
            L()
        if "r" in front:
            R()


# ------------------------------------------------------------------ 3. tall engineer
def _e_sleeve(a, s):
    CO, CO_D, CO_L = "#b07a3c", "#5d3516", "#eab86f"
    sl = smooth([(s * 0.40, 0.99), (s * 0.63, 1.06), (s * 0.86, 1.50), (s * 0.98, 1.80, "c"), (s * 0.74, 1.90, "c"), (s * 0.56, 1.52)])
    a.shape(sl, CO, 0.050, shade=CO_D, sa=0.6, sdx=0.07, sdy=0.05, sblur=0.05, lite=CO_L, la=0.5)


def beard(a, p):
    legs(a, p, 0.30, 3.2, (-0.32, 0.34), 4.80, 0.16, lambda x, y, d: layer_boot(a, "beard", x, y, d, "#5f3a26", "#241720", None, 0.96, shine=True))
    with body_xf(a, p, 5.24, 3.3):
        layer(a, "e_body", E_body)
        slv = lambda s: layer(a, "e_sl", _e_sleeve, s)
        def arms():
            arm(a, p, -1, (-0.55, 1.34), (-1.12, 2.10), (-0.66, 2.52), slv, 0.155, 0.92, 4, 1, "limb")
            arm(a, p, 1, (0.56, 1.34), (1.22, 2.12), (0.90, 2.02), slv, 0.155, 0.92, 200, -1, "limb")
            for s in (-1, 1):
                arm(a, p, s, (s * 0.56, 1.34), ((-1.12, 2.10) if s < 0 else (1.22, 2.12)), ((-0.66, 2.52) if s < 0 else (0.90, 2.02)), slv, 0.155, 0.92, 4 if s < 0 else 200, 1 if s < 0 else -1, "sleeve")
            for s in (-1, 1):
                arm(a, p, s, (s * 0.56, 1.34), ((-1.12, 2.10) if s < 0 else (1.22, 2.12)), ((-0.66, 2.52) if s < 0 else (0.90, 2.02)), slv, 0.155, 0.92, 4 if s < 0 else 200, 1 if s < 0 else -1, "hand")
        if not p.get("front"):
            arms()
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
            with a.at(0, -0.6):
                layer(a, "e_head", E_head, round(p["lid"], 2), round(0.06 * p["look"], 2))
                if p["mouth"] == "o":
                    mouth(a, "o", 0, 0.66, p["open"], 1.0)
        if p.get("front"):
            arms()


# ------------------------------------------------------------------ 4. round engineer
def _l_sleeve(a, s):
    BL, BL_D, BL_L = "#2f78c8", "#123768", "#8cc6ff"
    sl = smooth([(s * 0.58, 0.95), (s * 0.84, 1.02), (s * 1.14, 1.32), (s * 1.24, 1.44, "c"), (s * 1.06, 1.70, "c"), (s * 0.88, 1.56), (s * 0.70, 1.30)])
    a.shape(sl, BL, 0.052, shade=BL_D, sa=0.55, sdx=0.08, sdy=0.06, sblur=0.06, lite=BL_L, la=0.5)
    cu = smooth([(s * 1.13, 1.29, "c"), (s * 1.28, 1.43, "c"), (s * 1.08, 1.745, "c"), (s * 0.95, 1.60, "c")])
    a.shape(cu, "#dcecff", 0.042, shade="#7f9cc8", sa=0.6, sdx=0.05, sdy=0.04, sblur=0.03)


def laugher(a, p):
    legs(a, p, 0.36, 2.6, (-0.44, 0.46), 3.64, 0.17, lambda x, y, d: layer_boot(a, "laugher", x, y, d, "#6b4a35", "#241720", "#f0d9b0", 1.0, cap="#b9c4d2"))
    with body_xf(a, p, 4.10, 2.6):
        slv = lambda s: layer(a, "l_sl", _l_sleeve, s)
        if p["hl"] is None:
            arm(a, p, -1, (-0.74, 1.30), (-1.46, 1.70), (-0.60, 2.05), slv, 0.165, 0.98, 12, 1, "limb")
        layer(a, "l_body", L_body)
        if p["hl"] is None:
            arm(a, p, -1, (-0.74, 1.30), (-1.46, 1.70), (-0.60, 2.05), slv, 0.165, 0.98, 12, 1, "sleeve")
            arm(a, p, -1, (-0.74, 1.30), (-1.46, 1.70), (-0.60, 2.05), slv, 0.165, 0.98, 12, 1, "hand")
        else:
            arm(a, p, -1, (-0.76, 1.30), (-1.46, 1.70), (-0.60, 2.05), slv, 0.165, 0.98, 12, 1)
        q = dict(p)
        if p["hr"] is None and p["sr"] == "fist" and p["pr"] is None:
            q["sr"] = "point"
        arm(a, q, 1, (0.76, 1.30), (1.34, 1.62), (1.84, 1.14), slv, 0.165, 1.05, -34, 1)
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"] - 7):
            with a.at(0, -0.6):
                layer(a, "l_head", L_head)


# ------------------------------------------------------------------ 5. engineer with the bun
def _u_sleeve(a, s):
    TE, TE_D, TE_L = "#7b4fb0", "#371a63", "#c9a4f5"
    sl = smooth([(s * 0.36, 0.97), (s * 0.57, 1.04), (s * 0.80, 1.28), (s * 0.90, 1.44, "c"), (s * 0.70, 1.62, "c"), (s * 0.52, 1.44)])
    a.shape(sl, TE, 0.048, shade=TE_D, sa=0.55, sdx=0.07, sdy=0.05, sblur=0.05, lite=TE_L, la=0.5)


def bun(a, p):
    legs(a, p, 0.26, 2.9, (-0.28, 0.46), 4.32, 0.15, lambda x, y, d: layer_boot(a, "bun", x, y, d, "#c43d4b", "#2b1622", None, 0.88, shine=True))
    with body_xf(a, p, 4.72, 3.0):
        slv = lambda s: layer(a, "u_sl", _u_sleeve, s)
        if p["hr"] is None:
            arm(a, p, 1, (0.46, 1.22), (1.08, 1.76), (0.67, 2.11), slv, 0.145, 0.86, 138, -1, "limb")
        layer(a, "u_body", U_body)
        if p.get("plans", True):
            with a.at(-0.86, 1.62, -64):
                layer(a, "u_blue", U_blue)
        if p["hl"] is None:
            arm(a, p, -1, (-0.48, 1.24), (-1.04, 1.56), (-0.73, 1.99), slv, 0.145, 0.86, 48, 1)
        else:
            arm(a, p, -1, (-0.50, 1.24), (-1.04, 1.70), (-0.73, 2.10), slv, 0.145, 0.86, 48, 1)
        if p["hr"] is None:
            arm(a, p, 1, (0.46, 1.22), (1.08, 1.76), (0.67, 2.11), slv, 0.145, 0.86, 138, -1, "sleeve")
            arm(a, p, 1, (0.46, 1.22), (1.08, 1.76), (0.67, 2.11), slv, 0.145, 0.86, 138, -1, "hand")
        else:
            arm(a, p, 1, (0.50, 1.24), (1.08, 1.76), (0.67, 2.11), slv, 0.145, 0.86, 138, -1)
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
            with a.at(0, -0.6):
                layer(a, "u_head", U_head, round(p["lid"], 2), round(0.07 * p["look"], 2))


# ------------------------------------------------------------------ 6. pilot
def _p_sleeve(a, s):
    NV, NV_D, NV_L = "#23386e", "#0b1433", "#6f8fd6"
    GO = "#f2bd3f"
    sl = smooth([(s * 0.44, 0.95), (s * 0.70, 1.02), (s * 0.92, 1.36), (s * 1.00, 1.54, "c"), (s * 0.78, 1.70, "c"), (s * 0.62, 1.44)])
    a.shape(sl, NV, 0.050, shade=NV_D, sa=0.6, sdx=0.07, sdy=0.05, sblur=0.05, lite=NV_L, la=0.45)


def _p_board(a, s):
    GO = "#f2bd3f"
    with a.at(s * 0.585, 0.965, s * 24):
        a.shape(rrect(-0.21, -0.075, 0.42, 0.15, 0.03), "#141d3d", 0.034)
        for i in range(4):
            a.fill(rrect(-0.165 + i * 0.088, -0.062, 0.050, 0.124, 0.006), GO)


def _p_cuff(a):
    NV, NV_D = "#23386e", "#0b1433"
    GO = "#f2bd3f"
    cf = rrect(-0.20, -0.125, 0.25, 0.25, 0.04)
    a.shape(cf, NV, 0.040, shade=NV_D, sa=0.5, sdx=0.04, sdy=0.04, sblur=0.03)
    for i in range(3):
        a.fill(rrect(-0.155 + i * 0.066, -0.118, 0.034, 0.236, 0.004), GO)
    a.shape(rrect(0.035, -0.11, 0.055, 0.22, 0.02), "#ffffff", 0.026)


def pilot(a, p):
    if p.get("case", True):
        layer(a, "p_case", lambda b: _pcase(b))
    legs(a, p, 0.25, 2.7, (-0.34, 0.36), 4.52, 0.16, lambda x, y, d: layer_boot(a, "pilot", x, y, d, "#241f33", "#0f0c16", None, 0.96, shine=True))
    with body_xf(a, p, 4.96, 2.8):
        layer(a, "p_body", P_body)
        slv = lambda s: (layer(a, "p_sl", _p_sleeve, s))
        spec = {-1: ((-0.58, 1.26), (-1.18, 1.98), (-1.16, 1.42)), 1: ((0.58, 1.26), (1.12, 1.66), (1.26, 2.08))}
        for s in (-1, 1):
            S, E0, H0 = spec[s]
            q = dict(p)
            k = "l" if s < 0 else "r"
            H, E = arm(a, q, s, S, E0, H0, slv, 0.155, 0.98, -88 if s < 0 else 66, 1, "limb")
            arm(a, q, s, S, E0, H0, slv, 0.155, 0.98, -88 if s < 0 else 66, 1, "sleeve")
            layer(a, "p_board", _p_board, s)
            r = math.degrees(math.atan2(H[1] - E[1], H[0] - E[0]))
            with a.at(H[0] - 0.02 * math.cos(math.radians(r)), H[1] - 0.02 * math.sin(math.radians(r)), r):
                layer(a, "p_cuff", _p_cuff)
            if s < 0 and p["hl"] is None:
                thumb_down(a, H[0], H[1] - 0.32, 1, 1.08)
            else:
                if q["s" + k] == "thumb":
                    thumb_down(a, H[0], H[1] - 0.30, 1, 1.08)
                else:
                    arm(a, q, s, S, E0, H0, slv, 0.155, 0.98, -88 if s < 0 else 66, 1, "hand")
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"], p.get("hsx", 1.0), 1):
            with a.at(0, -0.6):
                layer(a, "p_head", P_head)


def _pcase(a):
    with a.at(1.30, 3.36, 0):
        P_case(a)


FOOT = dict(beard=5.2416, bun=4.7248, laugher=4.10, hero=4.74, boss=4.60, pilot=4.9616)
DRAW = dict(beard=beard, bun=bun, laugher=laugher, hero=hero, boss=boss, pilot=pilot)
BASE = dict(hero=dict(lid=0.44, lid2=0.38, mouth="smirk"), boss=dict(lid=0.45, mouth="scowl", browA=1.0, vein=0.0), beard=dict(lid=0.42), bun=dict(lid=0.46), laugher={}, pilot={})


def pose(name, **k):
    p = P(**BASE[name])
    p.update(k)
    return p


def painter(name, p):
    return lambda a: DRAW[name](a, p)
