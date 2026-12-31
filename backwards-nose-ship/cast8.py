"""New drawings of the ship film: toilet rolls, scissors, newspaper, frying pan, the men of the rig, the captain and his crew, the man who dives flat."""
import math, sys
sys.path[:0] = ["/home/claude/jet/art", "/home/claude/jet/comp", "/home/claude/jet/car"]
sys.path += ["/home/claude/jet/train", "/home/claude/jet/sub", "/home/claude/jet/rkt"]
from ink import *
import rig, cast as C0
from rig import SKIN, SKIN_SH, capsule, layer_boot, limb, mouth
import cast4 as C, cast5 as C5, cast7 as C7
from cast7 import _arms
NAVY, NAVYD = "#243a6b", "#0c1636"


def tp(a, tilt=.5, r=.72, h=1.25):
    """A toilet roll, middle at the origin; tilt = how round its end looks (0 = from the side, 1 = from the end)."""
    e = r * max(.12, tilt); H = h * math.sqrt(max(0, 1 - tilt * tilt * .9)) / 2; b = op_or(op_or(rrect(-r, -H, 2 * r, 2 * H, .01), oval(0, H, r, e)), oval(0, -H, r, e)); a.shape(b, "#fdfcf7", .070, shade="#a9b4c6", sa=.6, sdx=.13, sdy=.05, sblur=.08); a.shape(oval(0, -H, r, e), "#ffffff", .055); a.shape(oval(0, -H, r * .36, e * .38), "#b88a58", .045); a.fill(oval(0, -H + .02, r * .22, e * .24), "#4a3018")


def core(a, s=1.0):
    """What is left of a roll: the cardboard tube, one torn scrap of paper on it."""
    with a.at(0, 0, 0, s, s):
        b = op_or(rrect(-.62, -.24, 1.24, .48, .02), oval(.62, 0, .10, .24)); a.shape(b, "#c89a62", .055, shade="#7a5228", sa=.55, sdx=.02, sdy=.12, sblur=.06, lite="#f0d0a0", la=.6); a.shape(oval(.62, 0, .10, .24), "#7a5228", .045); [a.line([(-.55 + .30 * i, -.23), (-.35 + .30 * i, .23)], .022, "#8a6234", taper=None) for i in range(4)]; a.shape(poly([(-.30, .20), (.12, .20), (.10, .46), (.02, .40), (-.06, .50), (-.16, .41), (-.26, .47)]), "#fdfcf7", .034)


def scissors(a, op=1.0, s=1.0):
    """Point up, held at the rings; op 0 shut .. 1 wide open."""
    with a.at(0, 0, 0, s, s):
        for d in (-1, 1):
            with a.at(0, -.62, d * 20 * op):
                a.shape(poly([(-.10 * d, .12), (.12 * d, .06), (.10 * d, -.70), (-.02 * d, -1.38)]), "#e4ebf2", .050, shade="#7f8fa6", sa=.55, lite="#ffffff", la=.8); r = op_sub(oval(-.26 * d, .86, .27, .34), oval(-.26 * d, .86, .14, .20)); a.shape(op_or(r, poly([(-.12 * d, .02), (.09 * d, .02), (-.08 * d, .62), (-.26 * d, .56)])), "#e2382c", .050, shade="#8a1410", sa=.5, lite="#ffa090", la=.7)
        a.shape(oval(0, -.62, .075, .075), "#c9d1dc", .034)


def pan(a, egg=True, s=1.0):
    """Frying pan from a little above, held by its handle at the origin; the pan lies to the left."""
    with a.at(0, 0, 0, s, s):
        a.shape(rrect(-1.2, -.10, 1.5, .20, .09), "#3a3440", .050, lite="#8a8494", la=.7); a.shape(op_or(oval(-2.05, .16, .98, .34), rrect(-3.03, -.02, 1.96, .18, .01)), "#3b3f4a", .058, shade="#14151c", sa=.6); a.shape(oval(-2.05, -.02, .98, .30), "#5a606e", .052); a.fill(oval(-2.05, .02, .84, .23), "#2a2c36")


def egg(a, s=1.0, t=0.0):
    """A fried egg, seen from a little above."""
    with a.at(0, 0, 0, s, s): w = .03 * math.sin(9 * t); a.shape(smooth([(-.74, .02), (-.50, -.17 - w), (-.12, -.15), (.22, -.22 + w), (.66, -.10), (.72, .08), (.38, .17 + w), (-.02, .14), (-.40, .20)]), "#ffffff", .046, shade="#c9cfda", sa=.5); a.shape(oval(.02, -.06, .26, .17), "#ffb51e", .040, shade="#d9780a", sa=.5, lite="#fff0a0", la=.9)


def paper(a, w=3.4, h=2.5, back_=True, gap=0.0):
    """A newspaper held open: the outside pages; two hands hold its edges."""
    for s in (-1, 1): p = poly([(0, -h / 2 + .10), (s * w / 2, -h / 2), (s * w / 2, h / 2), (0, h / 2 + .10)]); a.shape(p, "#f3efe2" if s > 0 else "#fbf8ee", .055, shade="#b9b09a", sa=.5)
    x = w * .25; a.text("HAVNEPOSTEN", x, -h / 2 + .42, .32, "#1c1c22"); a.text("THE HARBOUR POST", x, -h / 2 + .60, .15, "#b01a12"); a.line([(.12, -h / 2 + .68), (w / 2 - .12, -h / 2 + .64)], .03, INK, taper=None); a.text("SKIPET VENDTE!", x, -h / 2 + .98, .27, "#1c1c22"); a.text("SHIP TURNED BACK!", x, -h / 2 + 1.18, .165, "#b01a12")
    with a.at(x, -h / 2 + 1.62): a.shape(rrect(-w * .20, -.32, w * .40, .66, .02), "#a9cfe0", .034); a.shape(poly([(-.42, -.02), (.10, -.02), (.20, -.20), (.34, .10), (.24, .20), (-.40, .20)]), "#d8402c", .030); a.line([(-w * .19, .22), (-.3, .18), (0, .24), (.3, .18), (w * .19, .22)], .04, "#ffffff", taper=None)
    for i in range(3): a.line([(x - w * .19, h / 2 - .34 + .12 * i), (x + w * .19, h / 2 - .35 + .12 * i)], .030, "#8f897c", taper=None)
    a.shape(rrect(-x - w * .19, -h / 2 + .24, w * .38, .74, .02), "#ffd23f", .034); a.text("NESTEN SLUTT", -x, -h / 2 + .56, .25, "#1c1c22"); a.text("ALMOST SOLD OUT", -x, -h / 2 + .74, .15, "#b01a12")
    with a.at(-x + .02, -h / 2 + 1.50, 0, .40, .40): tp(a, .45)
    for i in range(5): a.line([(-x - w * .19, h / 2 - .60 + .12 * i), (-x + w * (.19 if i < 4 else .02), h / 2 - .59 + .12 * i)], .030, "#8f897c", taper=None)
    a.line([(0, -h / 2 + .10), (0, h / 2 + .10)], .036, INK, taper=None)


def pockets(a, y=2.02, w=.86, col="#f47c20", dark="#a8480a", tag=True, s=1.0, hem=2.80):
    """The seat of a pair of trousers, worn in front: two back pockets and the leather patch."""
    for q in (-1, 1):
        with a.at(q * w * .50, y, q * 2, s, s): p = smooth([(-.31, -.05, "c"), (.31, -.05, "c"), (.30, .40, "c"), (0, .60, "c"), (-.30, .40, "c")]); a.shape(p, col, .050, shade=dark, sa=.45, lite="#ffffff", la=.25); a.line([(-.24, .16), (0, .30), (.24, .16)], .030, "#ffe9c0", taper=None); a.line([(-.25, .05), (.25, .05)], .024, "#ffe9c0", taper=None)
    a.line([(0, y - .10), (.01, hem)], .030, INK, taper=(.2, .2))
    if tag: a.shape(rrect(-.36, y - .42, .72, .30, .04), "#d9a066", .042, shade="#8a5a2c", sa=.4); a.text("BAK", 0, y - .245, .15, "#3a1e0a"); a.text("BACK", 0, y - .145, .105, "#8a1a10")


# ------------------------------------------------------------------ people
ST = dict(
    r0=dict(c="#f4722b", d="#a33a0a", w=1.16, hat="hard", hc="#ffffff", beard="full", hair="#c4562a", hi="#f0a070"),
    r1=dict(c="#f4722b", d="#a33a0a", w=1.02, hat="hard", hc="#ffd23f", beard="mo", hair="#2b2430", hi="#6a6078"),
    r2=dict(c="#f4722b", d="#a33a0a", w=1.24, hat="hard", hc="#3f8fe0", beard="long", hair="#e8b84a", hi="#fff0b0"),
    r3=dict(c="#f4722b", d="#a33a0a", w=.98, hat="hard", hc="#ffffff", beard="stub", hair="#5a3a22", hi="#a07850"),
    r4=dict(c="#f4722b", d="#a33a0a", w=1.12, hat="hard", hc="#e2382c", beard="full", hair="#2b2430", hi="#6a6078"),
    r5=dict(c="#f4722b", d="#a33a0a", w=1.20, hat="hard", hc="#ffd23f", beard="mo", hair="#b9bcc8", hi="#ffffff"),
    cap=dict(c=NAVY, d=NAVYD, w=1.10, hat="cap", hc="#fbfbf8", beard="huge", hair="#f6f7fa", hi="#ffffff", coat=True),
    m0=dict(c="#3f66a8", d="#1a2f5c", w=.90, hat="wool", hc="#c8322a", beard="stub", hair="#5a3a22", hi="#a07850"),
    m1=dict(c="#2f7f6a", d="#123f34", w=1.05, hat="wool", hc="#f0b93a", beard="full", hair="#2b2430", hi="#6a6078"),
    m2=dict(c="#8a4f9e", d="#40204e", w=.82, hat="wool", hc="#2f7fc8", beard="none", hair="#c9702c", hi="#f0b070"),
)


def _beard(a, st, x0, op=0.0):
    b, h, hi = st["beard"], st["hair"], st["hi"]
    if b == "none": return
    if b == "stub":
        with a.clip(oval(0, .02, 1.02, .98)): a.fill(smooth([(-1.1, .34, "c"), (-.5, .30), (x0, .42), (.5, .30), (1.1, .34, "c"), (.8, 1.1), (0, 1.2), (-.8, 1.1)]), h, .30)
        return
    if b in ("full", "long", "huge"):
        L = dict(full=1.42, long=2.10, huge=2.45)[b]; w = dict(full=.92, long=.86, huge=1.10)[b]; n = 7; bot = [(w * (1 - 2 * i / n) * (.92 if i % 2 else 1.0) * (1 - .28 * (1 - abs(1 - 2 * i / n))), lerp_(.95, L, 1 - abs(1 - 2 * i / n) ** 1.6) - (.16 if i % 2 else 0), "c" if i % 2 == 0 else None) for i in range(n + 1)]
        bot = [p[:2] if p[2] is None else p for p in bot]; q = smooth([(-1.02, -.05, "c"), (-.70, .30), (-.30 + x0, .30), (x0, .36), (.30 + x0, .30), (.70, .30), (1.02, -.05, "c"), (1.02, .55)] + bot + [(-1.02, .55)]); a.shape(q, h, .058, shade="#1a1420" if h == "#2b2430" else mix(h, "#2a1a30", .5), sa=.5, sdx=.14, sdy=.10, sblur=.09, lite=hi, la=.6); [a.line([(k * w * .5, .75), (k * w * .42, lerp_(.95, L, .72))], .030, mix(h, "#2a1a30", .45), taper=(.3, .3)) for k in (-1, -.2, .6)]
    m = smooth([(-.62 + x0, .56), (-.34 + x0, .28), (x0, .36), (.34 + x0, .28), (.62 + x0, .56), (.30 + x0, .56), (x0, .48), (-.30 + x0, .56)]); a.shape(m, h if b == "mo" else mix(h, "#ffffff", .18), .046, shade=mix(h, "#1a1020", .5), sa=.4, lite=hi, la=.6)


def lerp_(a, b, u): return a + (b - a) * u


def _hat(a, st, up=0.0, yaw=0.0):
    c = st["hc"]
    with a.at(0, -up):
        if st["hat"] == "hard":
            a.shape(smooth([(-1.06, -.46, "c"), (-1.02, -.98), (-.56, -1.40), (0, -1.50), (.56, -1.40), (1.02, -.98), (1.06, -.46, "c")]), c, .062, shade=mix(c, "#3a3a6a", .5), sa=.55, sdx=.12, sdy=.12, sblur=.09, lite="#ffffff", la=.7); a.shape(smooth([(-.16, -1.44, "c"), (.16, -1.44, "c"), (.20, -.50, "c"), (-.20, -.50, "c")]), mix(c, "#ffffff", .25), .040); a.shape(smooth([(-1.26, -.34), (-1.10, -.56), (0, -.66), (1.10, -.56), (1.26, -.34), (.9, -.36), (0, -.44), (-.9, -.36)]), c, .056, shade=mix(c, "#3a3a6a", .5), sa=.4)
        elif st["hat"] == "wool":
            a.shape(smooth([(-1.05, -.48, "c"), (-1.0, -1.02), (-.46, -1.44), (.10, -1.50), (.60, -1.36), (1.0, -1.0), (1.05, -.48, "c")]), c, .060, shade=mix(c, "#1a1030", .5), sa=.5, sdx=.12, sdy=.12, sblur=.09, lite="#ffffff", la=.4); a.shape(rrect(-1.10, -.76, 2.20, .40, .16), mix(c, "#ffffff", .18), .054, shade=mix(c, "#1a1030", .4), sa=.4); [a.line([(-.9 + .3 * i, -.72), (-.9 + .3 * i, -.42)], .026, mix(c, "#1a1030", .35), taper=None) for i in range(7)]
        else:
            a.shape(smooth([(-1.08, -.62, "c"), (-1.42, -1.10), (-.95, -1.52), (0, -1.66), (.95, -1.52), (1.42, -1.10), (1.08, -.62, "c")]), c, .064, shade="#9aa6c4", sa=.6, sdx=.10, sdy=.12, sblur=.09); a.shape(smooth([(-1.08, -.44, "c"), (-1.12, -.82, "c"), (0, -1.0), (1.12, -.82, "c"), (1.08, -.44, "c"), (0, -.60)]), NAVY, .050); a.line([(-1.04, -.56), (0, -.72), (1.04, -.56)], .07, "#f4c84a", taper=None); a.shape(smooth([(-.90, -.54, "c"), (0, -.70), (.90, -.54, "c"), (.76, -.26), (0, -.18), (-.76, -.26)]), "#17131f", .050, lite="#7a86a8", la=.9)
            a.shape(oval(0, -1.04, .20, .22), "#f4c84a", .040, lite="#fff3c0", la=.9); a.line([(0, -1.16), (0, -.92)], .040, INK, taper=None); a.line([(-.09, -.98), (0, -.90), (.09, -.98)], .036, INK, taper=None)


def man(a, kind="r0", t=0.0, turn=0.0, hands=None, props=None, m="flat", eyes="drop", lid=.40, look=0.0, looky=0.0, op=.6, tilt=0.0, knees=0.0, walk=None, face=1, sweat_=0.0, hat=0.0, front=(), feet=True, brow=0.0, hx=0.0, hy=0.0, flush=0.0):
    """A grown man of the sea; feet at 5.0.  knees: 1 = squeezed together, he really has to go."""
    st = ST[kind]; w, c, d = st["w"], st["c"], st["d"]; lc = c if kind[0] == "r" else "#26304e"; ld = d if kind[0] == "r" else "#0e1428"; ph = walk
    if feet:
        for s, off in ((-1, 0.0), (1, .5)):
            if ph is None: fx, fy = s * lerp_(.52, .34, knees), 4.72
            else: u = (ph + off) % 1.0; fx, fy = s * .14 + face * (.62 * (1 - 4 * u) if u < .5 else .62 * (-1 + 2 * (.5 - .5 * math.cos(math.pi * (u - .5) * 2)))), 4.72 - (0 if u < .5 else .30 * math.sin(math.pi * (u - .5) * 2))
            kx = lerp_((s * .46 + fx) / 2, s * .16, knees); [a.shape(capsule(*q, .33, .30), lc, .054, shade=ld, sa=.5) for q in ((s * .46, 3.2, kx, 3.98), (kx, 3.98, fx, fy - .30))]
            if kind[0] == "r": a.shape(capsule(lerp_(kx, fx, .45) - .27, lerp_(3.98, fy, .42), lerp_(kx, fx, .45) + .27, lerp_(3.98, fy, .42), .075), "#e9eef2", .030)
            layer_boot(a, "man" + kind[0], fx, fy, s if ph is None else face, "#33303c" if kind[0] == "r" else "#2a2433", "#120e18", None, 1.02, shine=True)
    b = smooth([(0, .88), (.56, .92), (w * .92, 1.28), (w, 2.4), (w * .90, 3.45, "c"), (-w * .90, 3.45, "c"), (-w, 2.4), (-w * .92, 1.28), (-.56, .92)]); a.shape(b, c, .064, shade=d, sa=.6, sdx=.14, sdy=.11, sblur=.10, lite="#ffffff", la=.35)
    with a.clip(b):
        if kind[0] == "r": [(a.fill(rrect(-1.4, y, 2.8, .26, 0), "#e9eef2"), a.line([(-1.4, y), (1.4, y)], .03, INK, taper=None), a.line([(-1.4, y + .26), (1.4, y + .26)], .03, INK, taper=None)) for y in (1.98, 2.78)]
        if st.get("coat"): a.line([(0, 1.0), (0, 3.5)], .034, INK, taper=None); [a.shape(oval(s * .30, 1.95 + .42 * i, .085, .085), "#f4c84a", .030, lite="#fff3c0", la=.9) for s in (-1, 1) for i in range(4)]
        if kind[0] == "m": a.fill(rrect(-1.2, 3.18, 2.4, .3, 0), d, .6)
    a.ink(b, .064)
    if kind[0] == "r": a.line([(0, 1.0), (0, 3.45)], .036, INK, taper=None)
    if kind[0] == "m": a.shape(rrect(-.46, .84, .92, .30, .13), mix(c, "#ffffff", .15), .046)
    H = dict(hands or {}); back_ = [s for s in (-1, 1) if s not in front]
    def arms(L):
        for s in L:
            _arms(a, H, c, d, S0=(w * .82, 1.36), props=props, w=.29, only=s, k=.86)
            if st.get("coat"): E = H.get(s, (s * .95, 2.55)); S_ = (s * w * .82, 1.36); K = ((S_[0] + E[0]) / 2 + s * .34, (S_[1] + E[1]) / 2 + .22); [a.line([(lerp_(S_[0], K[0], q) - .20 * (K[1] - S_[1]) / 1.2, lerp_(S_[1], K[1], q) + .20 * (K[0] - S_[0]) / 1.2), (lerp_(S_[0], K[0], q) + .20 * (K[1] - S_[1]) / 1.2, lerp_(S_[1], K[1], q) - .20 * (K[0] - S_[0]) / 1.2)], .05, "#f4c84a", taper=None) for q in (.66, .80)]
    arms(back_)
    with a.at(hx, hy + .6, tilt):
        with a.at(.12 * turn, -.6):
            C.head(a); x0 = .16 * turn
            if flush: a.fill(oval(0, .02, 1.0, .96), "#e8402c", .55 * flush)
            if st["hat"] != "cap" and st["beard"] != "huge": [a.shape(smooth([(s * 1.0, .02, "c"), (s * 1.06, -.40), (s * .88, -.58), (s * .84, -.18)]), st["hair"], .05) for s in (-1, 1)]
            for s in (-1, 1):
                ex, ey = s * .36 + x0 + .10 * look, -.04 + .07 * looky
                if eyes == "wide": rig.eye_wide(a, ex, ey - .03, .27, .085, look, looky)
                elif eyes == "happy": a.line([(ex - .19, ey + .06), (ex, ey - .12), (ex + .19, ey + .06)], .075, taper=(.15, .15))
                elif eyes == "shut": a.line([(ex - .18, ey - .01), (ex, ey + .07), (ex + .18, ey - .01)], .066, taper=(.2, .2))
                else: rig.eye(a, ex, ey, .11, .155, lid=lid, tilt=s * -8, skin=SKIN, low=0, w=.055, ext=1.7)
                a.line([(s * .18 + x0, -.33 - brow + (.06 if brow < 0 else 0)), (s * .58 + x0, -.38 - .5 * brow)], .12, mix(st["hair"], "#2a1a20", .15), taper=(.15, .3))
            _beard(a, st, x0, op)
            if st["beard"] in ("none", "stub"): mouth(a, m, x0, .52, op, .85, t)
            elif m in ("o", "yell", "grin"): mouth(a, m, x0, .72, op, .62, t)
            a.shape(oval(x0 * 1.3, .17, .17, .14), "#ffab90", .040, lite="#ffe0d0", la=.8); _hat(a, st, hat)
            if sweat_: rig.sweat(a, 1.0, -.1, sweat_)
    arms(front)


def flat_man(a, t=0.0, k=0.0, flop=0.0):
    """The man who dives flat, from the side: head on the right, belly down.  k = arms and legs waving, flop 1 = he lies there."""
    s = math.sin(14 * t) * (1 - flop); BL = "#ffd9c4"
    for d in (-1, 1): limb(a, [(-1.7, .02 + .10 * d), (-2.6, .10 + .22 * d + .18 * s * d), (-3.5, .02 + .34 * d - .30 * s * d - .3 * (1 - flop))], .24, BL) if False else (a.shape(capsule(-1.6, .05 + .12 * d, -2.55, .06 + .24 * d + .16 * s * d, .25, .21), BL, .054, shade="#d79a80", sa=.5), a.shape(capsule(-2.55, .06 + .24 * d + .16 * s * d, -3.45, .02 + .34 * d - .24 * s * d, .20, .16), BL, .054, shade="#d79a80", sa=.5), a.shape(smooth([(-3.35, -.16 + .34 * d - .24 * s * d), (-3.75, -.34 + .34 * d - .24 * s * d), (-3.95, .02 + .34 * d - .24 * s * d), (-3.55, .20 + .34 * d - .24 * s * d)]), BL, .050, shade="#d79a80", sa=.4))
    b = smooth([(1.25, -.44), (.2, -.62), (-1.0, -.56), (-1.85, -.36, "c"), (-1.85, .36, "c"), (-1.0, .62 - .1 * flop), (.0, 1.02 - .45 * flop), (.9, .86 - .40 * flop), (1.35, .30)]); a.shape(b, BL, .064, shade="#d79a80", sa=.6, sdx=.08, sdy=.16, sblur=.10, lite="#ffffff", la=.6); tr = smooth([(-.55, -.62, "c"), (-1.9, -.40, "c"), (-1.95, .42, "c"), (-.62, .80 - .2 * flop, "c"), (-.72, .1)])
    with a.clip(b): a.fill(tr, "#2f8fd0"); [a.fill(rrect(-2.0 + .36 * i, -1, .18, 2.4, 0), "#fbfbf8") for i in range(5) if -2.0 + .36 * i < -.62]
    a.line([(-.56, -.60), (-.72, .1), (-.62, .84 - .25 * flop)], .056, INK, taper=None); a.ink(b, .064)
    if flop: a.fill(oval(.2, .46, .9, .22), "#ff5a48", .45 * flop)
    [(a.shape(capsule(1.0, -.12 + .1 * d, 1.75, -1.0 * d + .22 * s * d, .24, .19), BL, .054, shade="#d79a80", sa=.5), rig.fist(a, 2.2, -1.55 * d + .5 * s * d, -50 * d, d, 1.05) if False else a.shape(capsule(1.75, -1.0 * d + .22 * s * d, 2.45, -1.62 * d + .45 * s * d, .19, .17), BL, .054, shade="#d79a80", sa=.5), a.shape(oval(2.58, -1.76 * d + .48 * s * d, .24, .22), BL, .05)) for d in (-1, 1)]
    with a.at(2.15, -.18, 6 * s):
        C.head(a); [rig.eye_wide(a, q * .36 + .10, -.10, .30, .085, .3, .9) for q in (-1, 1)] if not flop else [a.line([(q * .36 - .16, -.06), (q * .36 + .16, -.06)], .07, taper=(.2, .2)) for q in (-1, 1)]; mouth(a, "yell" if not flop else "flat", .10, .52, 1.0, .9, t); a.shape(smooth([(-1.05, -.40, "c"), (-1.0, -1.0), (0, -1.20), (1.0, -1.0), (1.05, -.40, "c"), (0, -.56)]), "#e2382c", .056, shade="#8a1410", sa=.5, lite="#ffb0a0", la=.6); a.line([(-1.0, -.62), (0, -.78), (1.0, -.62)], .09, "#ffffff", taper=None)


if __name__ == "__main__":
    import cv2, numpy as np
    def sheet(fn, w=6.5, h=8.0, oy=2.0): A = Art(w, h, w / 2, oy, 50, "#8fb4c8"); fn(A); q = A.premul(); return q[..., :3]
    T = 1.3; g = [lambda a: man(a, "r0", T, m="flat"), lambda a: man(a, "r1", T, turn=.6, knees=1, sweat_=.6, lid=.5), lambda a: man(a, "r2", T, eyes="wide", m="o"), lambda a: man(a, "r3", T, m="frown"), lambda a: man(a, "r4", T, eyes="happy", m="grin", hands={-1: (-1.5, .1), 1: (1.5, .1)}), lambda a: man(a, "r5", T, walk=.3), lambda a: man(a, "cap", T, hands={1: (.95, -.55)}), lambda a: man(a, "m0", T, m="grin", eyes="happy"), lambda a: man(a, "m1", T), lambda a: man(a, "m2", T, m="grin"),
         lambda a: (a.c.translate(0, 1.5), a.c.scale(.75, .75), flat_man(a, T)), lambda a: (a.c.translate(0, 2), paper(a)), lambda a: (a.c.translate(0, 2), scissors(a, 1), a.c.translate(1.8, 0), scissors(a, 0), a.c.translate(-3.6, 1.5), core(a)), lambda a: (a.c.translate(1.5, 2), pan(a), a.c.translate(-2, -.8), egg(a)), lambda a: (rig.painter("hero", rig.pose("hero", looky=1))(a), pockets(a)), lambda a: (rig.painter("boss", rig.pose("boss"))(a), pockets(a, 2.55, .95, "#4a5270", "#1c2236", True, .95, 3.0))]
    I = [sheet(q) for q in g]; cv2.imwrite("pv/cast8.jpg", np.vstack([np.hstack(I[:8]), np.hstack(I[8:])]), [1, 92])
