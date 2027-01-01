"""New drawings of the bridge film: the people of the harbour town (office men, waiter, woman, tall man, basketball player), snorkel, telescope, briefcase, tape measure, coffee, lever."""
import math, sys
sys.path[:0] = ["/home/claude/jet/art", "/home/claude/jet/comp", "/home/claude/jet/car"]
sys.path += ["/home/claude/jet/train", "/home/claude/jet/sub", "/home/claude/jet/rkt", "/home/claude/jet/ship"]
from ink import *
import rig, cast as C0
from rig import SKIN, SKIN_SH, capsule, layer_boot, limb, mouth
import cast4 as C, cast5 as C5, cast7 as C7, cast8 as C8
from cast8 import lerp_, _beard

ST = dict(
    s0=dict(c="#3c4a78", d="#151d3c", leg="#323f68", w=.98, top="suit", tie="#e2382c", hair="slick", hc="#2b2430", hi="#7a7090", beard="none", glasses=True),
    s1=dict(c="#6a5644", d="#2e2016", leg="#58473a", w=1.16, top="suit", tie="#f0b93a", hair="ring", hc="#8a8494", hi="#ffffff", beard="mo"),
    s2=dict(c="#4a6a66", d="#1a302e", leg="#3c5854", w=.86, top="suit", tie="#7a4fb0", hair="curly", hc="#a5542a", hi="#f0a070", beard="none"),
    s3=dict(c="#555864", d="#20222c", leg="#474a56", w=1.04, top="suit", tie="#2f8fd0", hair="slick", hc="#5a3a22", hi="#b08050", beard="stub"),
    wa=dict(c="#fbfbf8", d="#9aa6c4", leg="#26242e", w=.92, top="vest", tie="bow", hair="slick", hc="#241f2c", hi="#7a7090", beard="mo"),
    w0=dict(c="#f4c02c", d="#a8660f", leg=None, w=.80, top="dress", tie=None, hair="long", hc="#3a241c", hi="#a06a48", beard="none"),
    w1=dict(c="#e2487a", d="#8a1c44", leg=None, w=.80, top="dress", tie=None, hair="bun", hc="#a5401c", hi="#f0a070", beard="none"),
    w2=dict(c="#2f9fb0", d="#125058", leg=None, w=.84, top="dress", tie=None, hair="long", hc="#d89a3c", hi="#fff0b0", beard="none"),
    tl=dict(c="#3f8a5a", d="#164028", leg="#3a4060", w=.84, top="shirt", tie=None, hair="slick", hc="#6b4a2e", hi="#b08858", beard="none", hat="fedora"),
    bb=dict(c="#e8501c", d="#8a260a", leg="#e8501c", w=.98, top="jersey", tie=None, hair="afro", hc="#2a1c1c", hi="#7a5a50", beard="none"),
    p0=dict(c="#ffffff", d="#8fa6c8", leg="#2f5fa8", w=.94, top="stripe", tie=None, hair="slick", hc="#2b2430", hi="#7a7090", beard="full"),
    p1=dict(c="#d8402c", d="#7a140c", leg="#e8dcc0", w=1.08, top="shirt", tie=None, hair="ring", hc="#b9bcc8", hi="#ffffff", beard="mo"),
    p2=dict(c="#7ac0e8", d="#2f6a9a", leg="#4a4a5a", w=.90, top="shirt", tie=None, hair="curly", hc="#2b2430", hi="#7a7090", beard="stub"),
)


def _hair_back(a, st):
    c, hi = st["hc"], st["hi"]
    if st["hair"] == "long": a.shape(smooth([(-1.12, -.2), (-.95, -.95), (0, -1.28), (.95, -.95), (1.12, -.2), (1.24, .7), (1.02, 1.42, "c"), (.3, 1.25), (-.3, 1.25), (-1.02, 1.42, "c"), (-1.24, .7)]), c, .06, shade="#120a14", sa=.4, lite=hi, la=.5)
    if st["hair"] == "bun": a.shape(oval(0, -1.38, .50, .44), c, .058, shade="#120a14", sa=.4, lite=hi, la=.6)
    if st["hair"] == "afro": a.shape(oval(0, -.50, 1.38, 1.12, wob=.03, seed=4), c, .062, shade="#080408", sa=.5, lite=hi, la=.5)


def _hair_front(a, st, t=0.0, wet=0.0):
    k, c, hi = st["hair"], st["hc"], st["hi"]; kw = dict(shade="#120a14", sa=.35, lite=hi, la=.6)
    if k == "slick": a.shape(smooth([(-1.04, .02, "c"), (-1.08, -.55), (-.72, -1.12), (.05, -1.30), (.78, -1.08), (1.06, -.52), (1.04, .02, "c"), (.90, -.40), (.62, -.68), (-.20, -.74), (-.70, -.52), (-.90, -.34)]), c, .056, **kw)
    elif k == "ring": [a.shape(smooth([(s * 1.0, .18, "c"), (s * 1.16, -.20), (s * 1.02, -.62), (s * .86, -.30)]), c, .050, **kw) for s in (-1, 1)]; a.line([(-.25, -.98), (.05, -1.06), (.35, -.98)], .05, c, taper=(.3, .3))
    elif k == "curly": a.shape(union_([oval(x, y, r, r) for x, y, r in ((-.86, -.52, .34), (-.56, -.92, .38), (-.08, -1.08, .42), (.44, -.98, .38), (.84, -.58, .34), (.98, -.20, .22), (-1.0, -.18, .22))]), c, .056, **kw)
    elif k == "long": a.shape(smooth([(-1.05, .30, "c"), (-1.08, -.55), (-.60, -1.14), (.10, -1.24), (.78, -1.02), (1.08, -.45), (1.05, .30, "c"), (.88, -.25), (.40, -.66), (-.25, -.78), (-.78, -.35)]), c, .056, **kw)
    elif k == "bun": a.shape(smooth([(-1.04, .05, "c"), (-1.06, -.55), (-.60, -1.12), (0, -1.22), (.60, -1.12), (1.06, -.55), (1.04, .05, "c"), (.72, -.58), (.02, -.86), (-.72, -.58)]), c, .056, **kw)
    elif k == "afro": a.shape(smooth([(-1.02, -.18, "c"), (-.84, -.62), (0, -.78), (.84, -.62), (1.02, -.18, "c"), (1.1, -.5), (.8, -1.0), (0, -1.2), (-.8, -1.0), (-1.1, -.5)]), c, .0); a.shape(smooth([(-1.06, -.28, "c"), (0, -.58), (1.06, -.28, "c"), (1.04, -.62, "c"), (0, -.90), (-1.04, -.62, "c")]), "#ffffff", .050, shade="#b0bcd4", sa=.4)


def union_(P):
    q = P[0]
    for p in P[1:]: q = op_or(q, p)
    return q


def fedora(a, up=0.0, rot=0.0, c="#8a6a44", d="#3e2a16"):
    with a.at(0, -.52 - up, rot):
        a.shape(smooth([(-.86, .06, "c"), (-.80, -.62), (-.34, -.92), (0, -.78), (.34, -.92), (.80, -.62), (.86, .06, "c")]), c, .058, shade=d, sa=.5, lite="#f0d8b0", la=.5); a.shape(smooth([(-.88, .04, "c"), (-.85, -.28, "c"), (0, -.36), (.85, -.28, "c"), (.88, .04, "c")]), "#2b2430", .040); a.shape(smooth([(-1.50, .02), (-.9, -.12), (0, -.02), (.9, -.12), (1.50, .02), (.9, .22), (0, .28), (-.9, .22)]), c, .056, shade=d, sa=.45, lite="#f0d8b0", la=.4)


def cit(a, kind="s0", t=0.0, turn=0.0, hands=None, props=None, m="flat", eyes="drop", lid=.30, look=0.0, looky=0.0, op=.6, tilt=0.0, walk=None, face=1, sweat_=0.0, front=(), feet=True, brow=0.0, hx=0.0, hy=0.0, L=0.0, hatup=0.0, hatrot=0.0, sil=0.0, legs=None, bump=0.0):
    """Somebody of the town; feet at 5.0 + L (L = extra length of leg)."""
    st = ST[kind]; w, c, d = st["w"], st["c"], st["d"]; ph = walk; lc = st["leg"]; top = st["top"]; bare = top in ("dress",); HY = 3.2
    if feet:
        for i, (s, off) in enumerate(((-1, 0.0), (1, .5))):
            if legs: fx, fy = legs[i]; fy += L
            elif ph is None: fx, fy = s * .46, 4.72 + L
            else: u = (ph + off) % 1.0; fx, fy = s * .14 + face * ((.62 + .12 * L) * (1 - 4 * u) if u < .5 else (.62 + .12 * L) * (-1 + 2 * (.5 - .5 * math.cos(math.pi * (u - .5) * 2)))), 4.72 + L - (0 if u < .5 else .30 * math.sin(math.pi * (u - .5) * 2))
            kx, ky = (s * .40 + fx) / 2 + (0 if ph is None and not legs else face * .16), (HY + fy - .30) / 2
            if bare or top == "jersey": [a.shape(capsule(*q, .17, .15), SKIN, .050, shade=SKIN_SH, sa=.5) for q in ((s * .36, HY, kx, ky), (kx, ky, fx, fy - .22))]
            else: [a.shape(capsule(*q, .31, .27), lc, .054, shade=mix(lc, "#05060c", .55), sa=.5) for q in ((s * .42, HY, kx, ky), (kx, ky, fx, fy - .30))]
            layer_boot(a, "cit" + kind, fx, fy, s if ph is None else face, "#ffffff" if top == "jersey" else "#8a3a24" if bare else "#2a2433", "#8a8fa8" if top == "jersey" else "#120e18", None, 1.10 if top == "jersey" else .80 if bare else 1.0, shine=top != "jersey")
            if top == "jersey": a.shape(capsule(lerp_(kx, fx, .55), lerp_(ky, fy, .62), lerp_(kx, fx, .72), lerp_(ky, fy, .80), .17, .17), "#ffffff", .036)
        if top == "jersey": a.shape(smooth([(-.92, 2.9, "c"), (.92, 2.9, "c"), (1.04, 4.05 + .25 * L, "c"), (.08, 4.0 + .25 * L, "c"), (0, 3.6), (-.08, 4.0 + .25 * L, "c"), (-1.04, 4.05 + .25 * L, "c")]), c, .056, shade=d, sa=.5)
    if top == "dress": b = smooth([(0, .88), (.40, .92), (w * .92, 1.24), (w * .74, 2.15), (w * 1.35, 3.72, "c"), (0, 3.86), (-w * 1.35, 3.72, "c"), (-w * .74, 2.15), (-w * .92, 1.24), (-.40, .92)])
    else: b = smooth([(0, .88), (.56, .92), (w * .92, 1.28), (w, 2.4), (w * .92, 3.45, "c"), (-w * .92, 3.45, "c"), (-w, 2.4), (-w * .92, 1.28), (-.56, .92)])
    a.shape(b, c, .064, shade=d, sa=.6, sdx=.14, sdy=.11, sblur=.10, lite="#ffffff", la=.35)
    with a.clip(b):
        if top == "suit":
            a.fill(poly([(-.34, .8), (.34, .8), (0, 2.15)]), "#ffffff"); a.shape(poly([(-.10, .98), (.10, .98), (.16, 1.75), (0, 2.0), (-.16, 1.75)]), st["tie"], .034); [a.shape(poly([(s * .30, .82), (s * .66, 1.12), (s * .50, 1.42), (s * .58, 1.52), (0, 2.18)]), mix(c, "#ffffff", .12), .042, shade=d, sa=.4) for s in (-1, 1)]; a.line([(0, 2.16), (.02, 3.5)], .036, INK, taper=None); [a.fill(oval(.13, y, .05, .05), INK) for y in (2.45, 2.85)]
        if top == "vest": a.shape(poly([(-1.3, .8), (-.42, .8), (-.02, 2.0), (-.02, 3.0), (-1.3, 3.0)]), "#26242e", .044); a.shape(poly([(1.3, .8), (.42, .8), (.02, 2.0), (.02, 3.0), (1.3, 3.0)]), "#26242e", .044); a.fill(rrect(-1.4, 2.9, 2.8, 1.2, 0), "#fbfbf8"); a.line([(-1.2, 2.92), (1.2, 2.92)], .04, INK, taper=None); [a.fill(oval(.0, y, .045, .045), "#f4c84a") for y in (2.25, 2.6)]
        if top == "jersey": [a.fill(rrect(s * w - .12, .8, .24, 3.0, 0), "#ffffff") for s in (-1, 1)]; a.text("7", 0, 2.75, 1.25, "#ffffff"); a.fill(oval(0, .86, .40, .30), SKIN)
        if top == "stripe": [a.fill(rrect(-1.4, 1.0 + .40 * i, 2.8, .18, 0), "#2468c0") for i in range(7)]
        if top == "dress": a.fill(oval(0, .86, .42, .34), SKIN); [a.fill(oval(x, y, .10, .10), "#ffffff") for x, y in ((-.5, 1.7), (.3, 1.5), (-.1, 2.1), (.45, 2.3), (-.6, 2.6), (.1, 2.75), (.75, 2.95), (-.25, 3.2), (-.9, 3.3), (.45, 3.45))]; a.line([(-w, 2.18), (0, 2.28), (w, 2.18)], .10, "#ffffff", taper=None)
        if top == "shirt": a.line([(0, 1.1), (.01, 3.5)], .034, INK, taper=None); [a.fill(oval(.08, y, .045, .045), "#ffffff") for y in (1.6, 2.1, 2.6, 3.1)]
    a.ink(b, .064)
    if st["tie"] == "bow": [a.shape(poly([(0, 1.02), (s * .34, .86), (s * .34, 1.20)]), "#1c1a24", .034) for s in (-1, 1)]
    H = dict(hands or {}); back_ = [s for s in (-1, 1) if s not in front]; sc, sd = (SKIN, SKIN_SH) if top in ("jersey",) else (c, d)
    def arms(L_):
        for s in L_: C7._arms(a, H, sc, sd, S0=(w * .82, 1.36), props=props, w=.18 if top == "jersey" else .22 if top == "dress" else .27, only=s, k=.50 if top == "dress" else .86)
    arms(back_)
    with a.at(hx, hy + .6, tilt):
        with a.at(.12 * turn, -.6):
            _hair_back(a, st); C.head(a); x0 = .16 * turn; h = mix(st["hc"], "#2a1a20", .15)
            for s in (-1, 1):
                ex, ey = s * .36 + x0 + .10 * look, -.04 + .07 * looky
                if eyes == "wide": rig.eye_wide(a, ex, ey - .03, .27, .085, look, looky)
                elif eyes == "happy": a.line([(ex - .19, ey + .06), (ex, ey - .12), (ex + .19, ey + .06)], .075, taper=(.15, .15))
                elif eyes == "shut": a.line([(ex - .18, ey - .01), (ex, ey + .07), (ex + .18, ey - .01)], .066, taper=(.2, .2))
                elif eyes == "x": [a.line([(ex - .15, ey - .13 * q), (ex + .15, ey + .13 * q)], .075, taper=(.2, .2)) for q in (-1, 1)]
                else: rig.eye(a, ex, ey, .11, .155, lid=lid, tilt=s * -8, skin=SKIN, low=0, w=.055, ext=1.7)
                a.line([(s * .18 + x0, -.33 - brow + (.06 if brow < 0 else 0)), (s * .58 + x0, -.38 - .5 * brow)], .10 if bare else .12, h, taper=(.15, .3))
                if st.get("glasses"): a.ink(oval(ex - .10 * look, -.03, .30, .27), .050)
                if bare and eyes == "drop": [a.line([(ex + s * .14, ey - .08), (ex + s * (.28 + .03 * i), ey - .20 + .09 * i)], .040, INK, taper=(.1, .5)) for i in (0, 1)]
            if st.get("glasses"): a.line([(x0 - .07, -.05), (x0 + .07, -.05)], .045, INK, taper=None)
            _beard(a, dict(beard=st["beard"], hair=st["hc"], hi=st["hi"]), x0, op)
            if st["beard"] in ("none", "stub"): mouth(a, m, x0, .52, op, .85, t)
            elif m in ("o", "yell", "grin", "talk"): mouth(a, m, x0, .72, op, .62, t)
            if bare and m == "smile": a.line([(x0 - .16, .50), (x0, .47), (x0 + .16, .50)], .05, "#d8402c", taper=None)
            a.shape(oval(x0 * 1.3, .17, .13 if bare else .17, .11 if bare else .14), "#ffab90", .040, lite="#ffe0d0", la=.8); _hair_front(a, st, t)
            if st.get("hat") == "fedora": fedora(a, hatup, hatrot)
            if bump > 0: a.shape(smooth([(-.28 + x0, -.50, "c"), (-.22 + x0, -.50 - .55 * bump), (x0, -.50 - .80 * bump), (.22 + x0, -.50 - .55 * bump), (.28 + x0, -.50, "c")]), "#ff6a5a", .050, shade="#b0202a", sa=.5, lite="#ffd0c8", la=.8)
            if sweat_: rig.sweat(a, 1.0, -.1, sweat_)
    arms(front)


# ------------------------------------------------------------------ things
def snorkel(a, s=1.0):
    """Diving mask with its tube, held by the strap at the origin."""
    with a.at(0, 0, 0, s, s):
        a.line([(-.95, .05), (-.5, -.16), (0, -.12), (.5, -.16), (.95, .05)], .13, INK, taper=None); a.line([(-.95, .05), (-.5, -.16), (0, -.12), (.5, -.16), (.95, .05)], .07, "#3a4258", taper=None)
        m = smooth([(-1.0, .18), (-.9, -.16), (0, -.24), (.9, -.16), (1.0, .18), (.82, .78), (.34, .92), (0, .62), (-.34, .92), (-.82, .78)]); a.shape(m, "#ff8a1c", .066, shade="#a8400a", sa=.5, lite="#ffe0a0", la=.7)
        g = smooth([(-.82, .20), (-.74, -.02), (0, -.08), (.74, -.02), (.82, .20), (.68, .64), (.34, .74), (0, .46), (-.34, .74), (-.68, .64)]); a.lin(g, (0, -.1), (0, .8), ["#eafcff", "#8fd8f0", "#4aa8d8"], [0, .5, 1]); a.ink(g, .046); a.line([(-.52, .10), (-.30, .46)], .09, "#ffffff", taper=(.2, .2)); a.line([(-.30, .06), (-.14, .32)], .05, "#ffffff", taper=(.2, .2))
        P = [(.10, 1.36), (.60, 1.42), (1.06, 1.18), (1.20, .6), (1.20, -.4), (1.14, -1.32)]; a.line(P, .30, INK, taper=None); a.line(P, .19, "#21b3c4", taper=None); a.line([(x - .03, y) for x, y in P], .05, "#c8f6ff", taper=None); a.line([(1.145, -1.42), (1.155, -1.02)], .30, INK, taper=None); a.line([(1.145, -1.40), (1.155, -1.04)], .20, "#ff4a2c", taper=None); a.shape(smooth([(-.10, 1.20), (.20, 1.18), (.24, 1.54), (-.10, 1.52)]), "#2b2638", .046, lite="#8a84a0", la=.6)


def telescope(a, L=2.6):
    """Brass telescope from the eye at the origin out to -x."""
    for x0, x1, r in ((0, -.9, .17), (-.8, -1.75, .22), (-1.65, -L, .28)): a.shape(rrect(x1, -r, x0 - x1, 2 * r, .03), "#e0a52c", .054, shade="#7a4a0c", sa=.55, lite="#fff3b0", la=.9); a.shape(rrect(x1 - .02, -r - .05, .17, 2 * r + .10, .03), "#8a4a1c", .044, lite="#f0b070", la=.6)
    a.shape(rrect(-.06, -.21, .18, .42, .04), "#2b2638", .044); a.shape(oval(-L - .02, 0, .08, .26), "#bfeaff", .044)


def briefcase(a, c="#7a4524", d="#3a1c0a", s=1.0):
    """Hangs from its handle at the origin."""
    with a.at(0, 0, 0, s, s): a.line([(-.24, .22), (-.22, .02), (0, -.04), (.22, .02), (.24, .22)], .13, INK, taper=None); a.line([(-.24, .22), (-.22, .02), (0, -.04), (.22, .02), (.24, .22)], .06, "#d8a050", taper=None); a.shape(rrect(-.82, .20, 1.64, 1.08, .12), c, .060, shade=d, sa=.55, lite="#f0b080", la=.5); a.line([(-.80, .58), (.80, .58)], .036, INK, taper=None); [a.shape(rrect(x - .10, .50, .20, .20, .03), "#f4c84a", .032) for x in (-.45, .45)]


def watch(a): a.shape(rrect(-.17, -.20, .34, .40, .05), "#3a2a22", .036); a.shape(oval(0, 0, .22, .22), "#ffffff", .046, lite="#ffffff", la=.9); a.line([(0, 0), (0, -.13)], .036, INK, taper=None); a.line([(0, 0), (.10, .04)], .036, "#e2382c", taper=None)


def tape(a, out_=3.0, s=1.0):
    """Yellow tape measure: case at the origin, tape hanging straight down."""
    with a.at(0, 0, 0, s, s):
        b = rrect(-.13, .1, .26, out_, .0); a.shape(b, "#ffe23f", .040, shade="#c08a0a", sa=.4)
        with a.clip(b): [a.line([(-.13, .1 + .14 * i), (-.13 + (.20 if i % 5 == 0 else .10), .1 + .14 * i)], .028, INK, taper=None) for i in range(int(out_ / .14) + 1)]
        a.shape(rrect(-.18, out_ + .06, .36, .10, .02), "#c9d1dc", .034); a.shape(oval(0, -.10, .42, .42), "#e2382c", .056, shade="#8a1410", sa=.5, lite="#ffb0a0", la=.7); a.shape(oval(0, -.10, .17, .17), "#ffffff", .036)


def briki(a):
    """Greek coffee pot with its long handle, the handle at the origin, spout to the left."""
    a.shape(rrect(-1.25, -.10, 1.35, .15, .06), "#8a5a2c", .044, lite="#e0b070", la=.5); b = smooth([(-2.14, -.42, "c"), (-1.22, -.34, "c"), (-1.36, .02), (-1.18, .52, "c"), (-2.10, .52, "c"), (-1.94, .02)]); a.shape(b, "#d98a3c", .054, shade="#7a3a10", sa=.55, lite="#ffe0a8", la=.9); a.shape(poly([(-2.34, -.48), (-1.98, -.42), (-2.06, -.16)]), "#d98a3c", .044)


def cup(a, full=1.0, s=1.0):
    """Little white coffee cup on a saucer; saucer's middle at the origin."""
    with a.at(0, 0, 0, s, s): a.shape(oval(0, .02, 1.05, .24), "#ffffff", .050, shade="#9aa6cc", sa=.5); a.ink(oval(.66, -.48, .24, .22), .13); a.ink(oval(.66, -.48, .24, .22), .06, "#ffffff"); b = smooth([(-.56, -.86, "c"), (.56, -.86, "c"), (.50, -.35), (.24, -.02, "c"), (-.24, -.02, "c"), (-.50, -.35)]); a.shape(b, "#ffffff", .050, shade="#9aa6cc", sa=.5, sdx=.12); a.line([(-.54, -.66), (0, -.60), (.54, -.66)], .07, "#2468c0", taper=None); a.shape(oval(0, -.86, .56, .15), "#ffffff", .042); a.fill(oval(0, -.84 - .03 * full, .48, .11), "#5a2c12"); a.fill(oval(-.1, -.86 - .03 * full, .26, .045), "#c98a4a")


def lever(a, L=5.0):
    """The big lever: from the hinge at the origin straight up."""
    a.shape(poly([(-.15, .1), (.15, .1), (.10, -L), (-.10, -L)]), "#c9d3de", .056, shade="#5a6a80", sa=.55, lite="#ffffff", la=.9); a.shape(rrect(-.24, -.30, .48, .62, .10), "#8a98aa", .05, shade="#3a4658", sa=.5); [a.shape(rrect(-.155, -L + .55 + .34 * i, .31, .17, .03), "#f4c84a" if i % 2 == 0 else "#26242e", .03) for i in range(4)]; a.shape(oval(0, -L, .40, .40), "#e2241c", .062, shade="#7a0c0a", sa=.55, lite="#ffc0b0", la=.9); a.fill(oval(-.13, -L - .14, .10, .07, rot=-30), "#ffffff", .9)


def bosshat(a): rig.layer(a, "b_hat", rig.B_hat)


def star(a, r=.34, c="#ff6a3c"):
    P = []
    for i in range(10): q = math.pi * i / 5 - math.pi / 2; k = r if i % 2 == 0 else r * .46; P.append((k * math.cos(q), k * math.sin(q)))
    a.shape(smooth(P, k=.2), c, .044, shade="#a82a0c", sa=.5, lite="#ffd0a0", la=.7); [a.fill(oval(.5 * r * math.cos(math.pi * 2 * i / 5 - math.pi / 2), .5 * r * math.sin(math.pi * 2 * i / 5 - math.pi / 2), .03, .03), "#ffe0c0") for i in range(5)]


def weed(a, L=1.5, t=0.0):
    for i, x in enumerate((-.10, .05, .18)): P = [(x + .10 * math.sin(3 * y + i + 5 * t) * y, y * L) for y in (0, .25, .5, .75, 1.0)]; a.line(P, .17, INK, taper=(0, .6)); a.line(P, .10, ("#2f9a4a", "#4fb83a", "#1f7a4a")[i], taper=(0, .6))


def drops(a, t, pts, seed=0, L=2.2, v=5.2):
    """Water that keeps falling off somebody: pts = where it leaves him."""
    import random
    r = random.Random(seed)
    for x, y in pts:
        for j in range(3):
            ph = (t * (1.3 + .5 * r.random()) + r.random()) % 1.0; Y = y + L * ph * ph * 1.6 + .12; s = .085 * (1 - .3 * ph); al = min(1, (1 - ph) * 4)
            if Y > 5.0: continue
            p = smooth([(x, Y - 2.6 * s, "c"), (x + s, Y), (x, Y + s), (x - s, Y)]); a.fill(p, "#bfeaff", al); a.ink(p, .030, "#2a7fb0", al)
        w_ = .05 * math.sin(7 * t + x); g = smooth([(x, y - .07, "c"), (x + .062, y + .09 + w_ * .5), (x, y + .19 + w_), (x - .062, y + .09 + w_ * .5)]); a.fill(g, "#d8f4ff"); a.ink(g, .026, "#2a7fb0")


if __name__ == "__main__":
    import cv2, numpy as np
    def sheet(fn, w=6.2, h=8.4, oy=2.2): A = Art(w, h, w / 2, oy, 46, "#8fb4c8"); fn(A); return A.premul()[..., :3]
    T = 1.3; g = [(lambda k: (lambda a: cit(a, k, T, m=("flat", "smile", "o", "grin")[hash(k) % 4])))(k) for k in ("s0", "s1", "s2", "s3", "wa", "w0", "w1", "w2")] + [lambda a: cit(a, "tl", T, L=.0, m="smile"), lambda a: cit(a, "bb", T, m="grin", hands={-1: (-1.25, 2.2)}), lambda a: cit(a, "p0", T, m="grin"), lambda a: cit(a, "p1", T, m="o", eyes="wide"), lambda a: cit(a, "p2", T, m="smile"),
      lambda a: (a.c.translate(0, 1.5), snorkel(a, 1.4)), lambda a: (a.c.translate(1.5, 0), telescope(a), a.c.translate(-1, 1.5), briefcase(a), a.c.translate(-1.5, 2), cup(a), a.c.translate(2.5, 0), briki(a)), lambda a: (a.c.translate(0, 5), lever(a))]
    g += [lambda a: rig.painter("boss", rig.pose("boss", hat=1))(a), lambda a: rig.painter("boss", rig.pose("boss"))(a), lambda a: rig.painter("hero", rig.pose("hero"))(a), lambda a: rig.painter("beard", rig.pose("beard"))(a), lambda a: rig.painter("bun", rig.pose("bun"))(a), lambda a: rig.painter("laugher", rig.pose("laugher"))(a), lambda a: (a.c.translate(0, 2), tape(a), a.c.translate(1.5, 0), star(a, .5), a.c.translate(-3, 0), weed(a), a.c.translate(0, -2), watch(a)), lambda a: (rig.painter("boss", rig.pose("boss", hat=0))(a), drops(a, T, [(-1, 1.9), (1.9, 1.3), (.3, 3.5)]))]
    I = [sheet(q) for q in g]; cv2.imwrite("/home/claude/jet/bridge/pv/cast9.jpg", np.vstack([np.hstack(I[i:i + 8]) for i in range(0, 24, 8)]), [1, 90])
