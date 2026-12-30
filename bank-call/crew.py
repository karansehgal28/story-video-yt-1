"""The new cast of the bank film, drawn with one figure engine: computer guy (powder-blue leisure suit, big curls, horseshoe moustache, amber glasses), four clerks, lawyer, two FBI agents, judge.
Head units: head radius about 1, middle of the head at (0, 0), y down, soles at y = 4.9.     fig(a, P(who, ...)) draws one person."""
import math, sys
from contextlib import contextmanager
sys.path[:0] = ["/home/claude/jet/art", "/home/claude/jet/comp", "/home/claude/jet/car"]
import numpy as np
import skia
import rig
from ink import INK, Art, col, mix, op_and, op_or, op_sub, oval, poly, rrect, smooth, xf
from rig import GLOVE, SKIN, SKIN_SH, capsule, ik, layer, union, sweat, steam
FOOT = 4.9
SF = "bebas-neue-latin-400-normal.ttf"

# ------------------------------------------------------------------ strokes
def _st(a, path, w, c, al=1.0, cap=skia.Paint.kRound_Cap):
    p = a._paint(c, al); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(cap); p.setStrokeJoin(skia.Paint.kRound_Join); a.c.drawPath(path, p)


def tube(a, pts, w, c, sh=None, lw=.050, li=None):
    """A soft round sleeve or hose along points."""
    p = smooth(pts, closed=False); _st(a, p, w + 2 * lw, INK); _st(a, p, w, c)
    if sh: q = skia.Path(p); q.offset(.16 * w, .18 * w); a.c.save(); a.c.clipPath(_wide(p, w), skia.ClipOp.kIntersect, True); _st(a, q, w * .72, sh, .0); r = skia.Path(p); r.offset(.36 * w, .30 * w); _st(a, r, w * .55, sh, .55); (_st(a, _off(p, -.24 * w, -.22 * w), w * .16, li, .7) if li else None); a.c.restore()


def _off(p, x, y): q = skia.Path(p); q.offset(x, y); return q
def _wide(p, w):
    q = skia.Paint(); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(w); q.setStrokeCap(skia.Paint.kRound_Cap); q.setStrokeJoin(skia.Paint.kRound_Join); o = skia.Path(); r = q.getFillPath(p, o); return o


def wedge(pts, ws):
    """Closed outline round a bent line whose width changes: pts and widths."""
    P = np.array(pts, float); n = 16; s = np.linspace(0, len(P) - 1, n); k = np.arange(len(P))
    if len(P) == 3: q = s / 2; X = ((1 - q) ** 2)[:, None] * P[0] + (2 * q * (1 - q))[:, None] * (2 * P[1] - .5 * P[0] - .5 * P[2]) + (q ** 2)[:, None] * P[2]
    else: X = np.stack([np.interp(s, k, P[:, 0]), np.interp(s, k, P[:, 1])], 1)
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); w = np.interp(s, k, ws)[:, None] / 2; A, B = X + N * w, X - N * w; return smooth([(*A[0], "c")] + [tuple(q) for q in A[1:-1]] + [(*A[-1], "c"), (*B[-1], "c")] + [tuple(q) for q in B[-2:0:-1]] + [(*B[0], "c")])


# ------------------------------------------------------------------ who is who
WHO = dict(
    hero=dict(sw=.60, hip=.30, suit="#a9d2f2", suitd="#4f86bd", suitl="#e2f3ff", leg="bell", pants="#a9d2f2", pantsd="#4f86bd", shoe="#7a3b1c", cuff="#ffffff", arm=.25, body="leisure"),
    bev=dict(sw=.56, hip=.26, suit="#e8508c", suitd="#8f1c55", suitl="#ffb3d0", leg="skirt", pants="#4a2a6a", pantsd="#251238", shoe="#e8508c", cuff=None, arm=.23, body="blouse"),
    chip=dict(sw=.60, hip=.28, suit="#f7f0dc", suitd="#a8906a", suitl="#ffffff", leg="bell", pants="#c86a28", pantsd="#6e3010", shoe="#5a3420", cuff=None, arm=.24, body="shirt", tie="#2e7d5a", short=True),
    dot=dict(sw=.58, hip=.27, suit="#b59ae0", suitd="#5e4296", suitl="#e8dcff", leg="skirt", pants="#6a6f80", pantsd="#34384a", shoe="#3a2a2a", cuff=None, arm=.24, body="cardigan"),
    hank=dict(sw=.74, hip=.34, suit="#ffffff", suitd="#8f9ac4", suitl="#ffffff", leg="straight", pants="#5a4636", pantsd="#2c2018", shoe="#2a1c18", cuff=None, arm=.26, body="braces", fat=.18),
    law=dict(sw=.60, hip=.27, suit="#27366e", suitd="#0d1436", suitl="#7f93d8", leg="straight", pants="#27366e", pantsd="#0d1436", shoe="#1c1418", cuff="#ffffff", arm=.24, body="suit3", tie="#c8a03a"),
    fedA=dict(sw=.72, hip=.30, suit="#2b2c38", suitd="#0a0a12", suitl="#767a94", leg="straight", pants="#2b2c38", pantsd="#0a0a12", shoe="#14121a", cuff="#ffffff", arm=.26, body="suit", tie="#14121a"),
    fedB=dict(sw=.70, hip=.31, suit="#2b2c38", suitd="#0a0a12", suitl="#767a94", leg="straight", pants="#2b2c38", pantsd="#0a0a12", shoe="#14121a", cuff="#ffffff", arm=.27, body="suit", tie="#8a1f1f", fat=.10),
    judge=dict(sw=.78, hip=.36, suit="#26222e", suitd="#08060c", suitl="#6f6a86", leg="straight", pants="#26222e", pantsd="#08060c", shoe="#14121a", cuff="#ffffff", arm=.34, body="robe", fat=.06),
)
POSE = dict(who="hero", hl=None, hr=None, bl="auto", br="auto", sl="fist", sr="fist", rl=None, rr=None, pl=None, pr=None, fl=None, fr=None, gl=1, gr=1, hx=0.0, hy=0.0, ht=0.0, lean=0.0, sq=0.0, turn=0.0, nod=0.0, look=0.0, looky=0.0,
            lid=.28, lid2=None, eyes="n", bl_=0.0, brL=0.0, brR=0.0, brA=0.0, mouth="smirk", open=0.0, talk=None, walk=None, march=None, feet=None, face=1, legs=True, footx=None, front="", back=False, flush=0.0, sweat=0.0, cheeks=0.0, puff=0.0, hair=0.0, mo=0.0, t=0.0, wear=None, tag=True, shades=True, over=None, headover=None, pj=False, hand=1.0, ears=1.0, bob=None)
def P(who, **k): p = dict(POSE); p["who"] = who; p.update(k); return p


# ------------------------------------------------------------------ hands
def hand(a, kind, x, y, rot, flip, s):
    if kind == "none": return
    if kind == "up":
        with a.at(x, y, 0, s * flip, -s): rig.thumb_down(a, 0, 0, 1, 1.0)
        return
    if kind == "hold":                                                      # fingers closed round something, thumb over it
        with a.at(x, y, rot, s, s * flip):
            a.shape(smooth([(-.16, -.20), (.06, -.27), (.24, -.18), (.28, .04), (.20, .24), (-.02, .29), (-.18, .20), (-.22, .0)]), GLOVE, .050, shade="#a99fc0", sa=.5, sdx=.06, sdy=.05, sblur=.04)
            for q in (-.13, -.01, .11): a.shape(capsule(.02, q, .22, q + .012, .062, .060), GLOVE, .036)
        return
    rig.hand(a, kind, x, y, rot, flip, s)


def arm(a, p, w, side, L=(1.02, 1.00)):
    k = "l" if side < 0 else "r"; S = (side * (w["sw"] - .02), 1.42); H = p["h" + k]; pj = p["pj"]; c, cd, cl = (("#7fb2e8", "#33609c", "#cfe6ff") if pj else (w["suit"], w["suitd"], w["suitl"]))
    if H is None: H = (side * (w["sw"] + .34), 2.92); E = (side * (w["sw"] + .30), 2.18)
    else:
        b = p["b" + k]; b = max(-1.0, min(1.0, (H[1] - S[1] - .30) / .30)) if b == "auto" else b; q = math.hypot(H[0] - S[0], H[1] - S[1]) / sum(L); q = max(min(1.0, .66 + .45 * q), q / .985); E = ik(S, H, L[0] * q, L[1] * q, -side * b)
    rot = math.degrees(math.atan2(H[1] - E[1], H[0] - E[0])) if p["r" + k] is None else p["r" + k]; aw = w["arm"]; d = np.array(H, float) - np.array(E, float); m = np.hypot(*d) + 1e-6; u = d / m; C = np.array(H, float) - u * .16
    if w.get("short") and not pj:
        tube(a, [E if False else S, E, tuple(C)], aw * .72, SKIN, SKIN_SH); mid = np.array(S) + (np.array(E, float) - np.array(S)) * .86; tube(a, [S, tuple(mid)], aw * 1.28, c, cd, li=cl)
    elif w["body"] == "robe" and not pj:
        o = wedge([S, E, tuple(C - u * .02)], [aw, aw * 1.25, aw * 2.0]); a.shape(o, c, .052, shade=cd, sa=.7, sdx=.07, sdy=.06, sblur=.06, lite=cl, la=.5)
    else:
        tube(a, [S, E, tuple(C)], aw, c, cd, li=cl)
        if w["cuff"] or pj: g = C + u * .03; tube(a, [tuple(g - u * .035), tuple(g + u * .035)], aw * 1.02, "#ffffff" if not pj else "#cfe6ff", None, .044)
    if p["p" + k]:
        with a.at(*H): p["p" + k](a, rot, side)
    sh = p["s" + k]; hs = p["hand"]; hand(a, sh, H[0] - .10 * math.cos(math.radians(rot)), H[1] - .10 * math.sin(math.radians(rot)), rot, (1 if side > 0 else -1) * p["g" + k], hs)
    if p["f" + k]:
        with a.at(*H): p["f" + k](a, rot, side)
    return H, E


# ------------------------------------------------------------------ legs
def shoe(a, x, y, d, c, plat=0.0):
    with a.at(x, y, 0, d, 1): o = smooth([(-.22, -.24, "c"), (.12, -.26), (.40, -.14), (.55, .02), (.52, .15, "c"), (-.22, .15, "c")]); a.shape(o, c, .050, shade=mix(c, "#000000", .55), sa=.6, sdx=.05, sdy=.06, sblur=.05, lite=mix(c, "#ffffff", .5), la=.6); a.fill(rrect(-.22, .08, .74, .075, .02), INK)


def legs(a, p, w):
    fx = p["footx"] or (-.38, .38); ph = p["walk"]; hy, ay, h = 2.72, 4.74, w["hip"]; Lg = []; c, cd = ("#7fb2e8", "#33609c") if p["pj"] else (w["pants"], w["pantsd"]); st = "straight" if p["pj"] else w["leg"]
    if p.get("march") is not None: Lg = [(s, s * .32, ay - .42 * max(0.0, math.sin(2 * math.pi * p["march"] + (0 if s > 0 else math.pi))), s, .5 * max(0.0, math.sin(2 * math.pi * p["march"] + (0 if s > 0 else math.pi)))) for s in (-1, 1)]
    elif p.get("feet"): Lg = [(s, q[0], q[1], q[2] if len(q) > 2 else s, 0.0) for s, q in zip((-1, 1), p["feet"])]
    elif ph is None: Lg = [(s, fx[i], ay, s if p["face"] == 1 else p["face"], 0.0) for i, s in enumerate((-1, 1))]
    else:
        for s, off in ((-1, 0.0), (1, .5)):
            u = (ph + off) % 1.0
            if u < .5: x, y = 1 - 4 * u, 0.0
            else: v = (u - .5) * 2; x, y = -1 + 2 * (.5 - .5 * math.cos(math.pi * v)), math.sin(math.pi * v)
            Lg.append((s, s * .20 + p["face"] * .58 * x, ay - .36 * y, p["face"], y))
    for s, X, Y, d, lift in Lg:
        k = ((s * h + X) / 2 + (.04 * s if ph is None else p["face"] * (.10 + .30 * lift)), (hy + Y) / 2 - .04); ang = -20 * lift * d
        with a.at(X, Y, ang): shoe(a, 0, 0, d, w["shoe"] if not p["pj"] else "#e8908a")
        if st == "skirt": tube(a, [(s * h * .8, hy), k, (X, Y - .16)], .20, SKIN, SKIN_SH)
        else: o = wedge([(s * h, hy - .25), k, (X + .02 * d, Y - (.04 if st == "bell" else .14))], [.56, .44 if st == "bell" else .46, .80 if st == "bell" else .46]); a.shape(o, c, .054, shade=cd, sa=.60, sdx=.09, sdy=.03, sblur=.07, lite=mix(c, "#ffffff", .5), la=.45); a.line([(s * h + .02, hy + .1), (k[0] + .02, k[1]), (X + .02, Y - .2)], .022, cd, .7)
    if st == "skirt": o = smooth([(-.50, 2.30, "c"), (.50, 2.30, "c"), (.62, 3.0), (.66, 3.62, "c"), (0, 3.70), (-.66, 3.62, "c"), (-.62, 3.0)]); a.shape(o, c, .054, shade=cd, sa=.6, sdx=.12, sdy=.05, sblur=.09, lite=mix(c, "#ffffff", .5), la=.4)


# ------------------------------------------------------------------ bodies
def _torso(w, fat=0.0, y1=2.86, x1=None): s = w["sw"]; x1 = x1 or s * .92; return smooth([(-.20, 1.00, "c"), (-s * .72, 1.12), (-s, 1.32), (-s * .98 - fat, 2.00), (-x1 - fat * .7, y1, "c"), (0, y1 + .06), (x1 + fat * .7, y1, "c"), (s * .98 + fat, 2.00), (s, 1.32), (s * .72, 1.12), (.20, 1.00, "c")])


def _tie(a, c, stripes=None, y1=2.35, w_=.17):
    k = smooth([(-.10, 1.12, "c"), (.10, 1.12, "c"), (.07, 1.30, "c"), (-.07, 1.30, "c")]); o = smooth([(-.065, 1.29, "c"), (.065, 1.29, "c"), (w_, y1 - .18, "c"), (0, y1, "c"), (-w_, y1 - .18, "c")]); a.fill(o, c)
    if stripes:
        with a.clip(o): [_st(a, poly([(-.4, 1.35 + .20 * i), (.4, 1.10 + .20 * i)], False), .070, stripes[i % len(stripes)]) for i in range(9)]
    a.inner(o, INK, .30, .04, .02, .03); a.ink(o, .040); a.shape(k, c, .040, shade=INK, sa=.3, sdx=.03, sdy=.02, sblur=.03)


def body(a, p, w):
    b = w["body"]; c, cd, cl = w["suit"], w["suitd"], w["suitl"]; fat = w.get("fat", 0.0); neck = rrect(-.20, .80, .40, .42, .08); a.shape(neck, SKIN, .046, shade=SKIN_SH, sa=.8, sdx=.05, sdy=-.10, sblur=.06)
    if p["pj"]:
        o = _torso(w, .02); a.shape(o, "#7fb2e8", .058, shade="#33609c", sa=.55, sdx=.13, sdy=.05, sblur=.10, lite="#dcedff", la=.6)
        with a.clip(o): [_st(a, poly([(x, .9), (x * 1.06, 3.0)], False), .040, "#e8f4ff", .9) for x in np.arange(-.75, .8, .25)]
        a.shape(smooth([(-.24, 1.00, "c"), (0, 1.36, "c"), (-.36, 1.42, "c"), (-.46, 1.12, "c")]), "#cfe6ff", .042); a.shape(smooth([(.24, 1.00, "c"), (0, 1.36, "c"), (.36, 1.42, "c"), (.46, 1.12, "c")]), "#cfe6ff", .042); [a.fill(oval(0, y, .045), "#ffffff") or a.ink(oval(0, y, .045), .022) for y in (1.62, 2.0, 2.38)]; return
    if b == "robe":
        o = smooth([(-.22, .98, "c"), (-.60, 1.08), (-.86, 1.40), (-1.02, 2.40), (-1.16, 4.55, "c"), (0, 4.66), (1.16, 4.55, "c"), (1.02, 2.40), (.86, 1.40), (.60, 1.08), (.22, .98, "c")]); a.shape(o, c, .060, shade=cd, sa=.7, sdx=.16, sdy=.05, sblur=.12, lite=cl, la=.55); [a.line([(x, 1.35), (x * 1.25, 2.8), (x * 1.5, 4.4)], .030, cd, .9) for x in (-.52, -.26, .30, .56)]; a.shape(smooth([(-.20, 1.00, "c"), (.20, 1.00, "c"), (.12, 1.22, "c"), (.20, 1.74, "c"), (0, 1.84, "c"), (-.20, 1.74, "c"), (-.12, 1.22, "c")]), "#ffffff", .044, shade="#8f9ac4", sa=.6, sdx=.05, sdy=.04, sblur=.04); a.line([(0, 1.16), (0, 1.78)], .022, "#8f9ac4"); return
    o = _torso(w, fat, 2.98 if b == "leisure" else 2.84)
    if b == "leisure":                                                      # open jacket, huge collar over the lapels, striped tie
        a.fill(o, "#fffdf6")
        with a.clip(o): a.inner(o, "#8f9ac4", .35, .1, .05, .08); a.fill(rrect(-.9, 2.52, 1.8, .7, 0), w["pants"]); a.fill(rrect(-.9, 2.44, 1.8, .15, 0), "#5a2c18"); a.shape(rrect(-.13, 2.42, .26, .20, .04), "#f2c14a", .034)
        _tie(a, "#b8461c", ["#f2a02c", "#5a1f12", "#ffe2a0"], 2.42, .20)
        for s in (-1, 1):
            j = op_and(o, smooth([(s * .20, .98, "c"), (s * .98, .98, "c"), (s * 1.05, 3.1, "c"), (s * .36, 3.1, "c"), (s * .30, 2.55), (s * .24, 1.85)])); a.shape(j, c, .052, shade=cd, sa=.60 if s > 0 else .35, sdx=.12, sdy=.05, sblur=.08, lite=cl, la=.7)
            la = smooth([(s * .17, 1.05, "c"), (s * .56, 1.08, "c"), (s * .68, 1.52, "c"), (s * .52, 1.60, "c"), (s * .57, 1.74, "c"), (s * .27, 2.30, "c")]); a.shape(la, mix(c, "#ffffff", .22), .044, shade=cd, sa=.45, sdx=.05, sdy=.05, sblur=.05); a.dash(smooth([(s * .24, 1.16), (s * .52, 1.16), (s * .61, 1.50)], False), .016, "#ffffff", .9)
            co = smooth([(s * .05, 1.02, "c"), (s * .27, .96, "c"), (s * .56, 1.36, "c"), (s * .20, 1.48, "c")]); a.shape(co, "#fffdf6", .044, shade="#a8906a", sa=.4, sdx=.04, sdy=.04, sblur=.04)
            pk = rrect(s * .56 - .17, 2.34, .34, .36, .04); a.shape(pk, mix(c, "#ffffff", .12), .038, shade=cd, sa=.4, sdx=.03, sdy=.03, sblur=.03); a.line([(s * .56 - .17, 2.44), (s * .56 + .17, 2.44)], .026)
        a.shape(oval(0, 1.13, .105, .095), "#b8461c", .036)
        if p["tag"] and not p["wear"]: _badge(a, "COMPUTER", "GUY")
        a.ink(o, .058); return
    a.shape(o, c, .058, shade=cd, sa=.60, sdx=.14, sdy=.05, sblur=.10, lite=cl, la=.6)
    if b == "blouse":                                                       # pink blouse with a pussy bow, pearls
        a.shape(rrect(-.52, 2.50, 1.04, .13, .03), "#4a2a6a", .036); [a.line([(x, 1.75), (x * .9, 2.4)], .024, cd, .8) for x in (-.36, .38)]
        for s in (-1, 1): a.shape(smooth([(0, 1.22), (s * .20, 1.06), (s * .44, 1.10), (s * .46, 1.36), (s * .24, 1.42), (0, 1.28)]), "#ffd6e6", .044, shade="#c8508a", sa=.5, sdx=.05, sdy=.05, sblur=.04); a.shape(smooth([(s * .03, 1.30, "c"), (s * .22, 1.98, "c"), (s * .04, 2.02, "c"), (-s * .01, 1.34, "c")]), "#ffd6e6", .040)
        a.shape(oval(0, 1.27, .10, .095), "#ffd6e6", .040); return
    if b == "cardigan":
        a.shape(smooth([(-.24, 1.00, "c"), (.24, 1.00, "c"), (.12, 2.10), (0, 2.45, "c"), (-.12, 2.10)]), "#fff4dc", .042, shade="#a8906a", sa=.4, sdx=.05, sdy=.03, sblur=.04); [a.line([(s * .24, 1.02), (s * .13, 2.05), (0, 2.46), (0, 2.84)], .060, cl) for s in (-1, 1)]; [a.shape(oval(.03, y, .050), "#fff4dc", .026) for y in (2.52, 2.70)]; q = [(-.24 + .06 * i, 1.10 + .34 * math.sin(math.pi * i / 8)) for i in range(9)]; [a.shape(oval(x, y, .045), "#ffffff", .020) for x, y in q]; return
    if b == "braces":
        a.line([(0, 1.35), (0, 2.8)], .024, cd); [a.shape(poly([(s * .42 - .06, 1.12), (s * .42 + .06, 1.12), (s * .52 + .06, 2.9), (s * .52 - .06, 2.9)]), "#d83a2c", .034, shade="#6a0f0c", sa=.5, sdx=.03, sdy=0, sblur=.03) for s in (-1, 1)]; [a.shape(rrect(s * .50 - .085, 2.42, .17, .15, .02), "#f2c14a", .026) for s in (-1, 1)]; [a.shape(smooth([(0, 1.17), (s * .28, 1.03, "c"), (s * .32, 1.33, "c")]), "#1c1a2a", .036) for s in (-1, 1)]; a.shape(oval(0, 1.18, .07), "#1c1a2a", .030); return
    if b == "shirt":
        for s in (-1, 1): a.shape(smooth([(s * .03, 1.05, "c"), (s * .24, .97, "c"), (s * .50, 1.30, "c"), (s * .18, 1.42, "c")]), c, .042, shade=cd, sa=.4, sdx=.04, sdy=.04, sblur=.04)
        _tie(a, w["tie"], ["#f2c14a", "#1c4a34"], 2.40, .19); a.shape(rrect(.26, 1.72, .30, .34, .03), c, .036, shade=cd, sa=.3, sdx=.03, sdy=.03, sblur=.03); [a.shape(rrect(.31 + .07 * i, 1.58, .045, .22, .015), q, .020) for i, q in enumerate(("#c8261c", "#2f55d6", "#1c1a2a"))]; return
    # suits
    v = smooth([(-.24, .99, "c"), (.24, .99, "c"), (.10, 1.90 if b == "suit" else 1.62), (0, 2.12 if b == "suit" else 1.75, "c"), (-.10, 1.90 if b == "suit" else 1.62)]); a.fill(v, "#ffffff"); a.inner(v, "#8f9ac4", .5, .05, .03, .04)
    with a.clip(op_or(v, rrect(-.02, 1.0, .04, .2, 0))): _tie(a, w["tie"], None if b == "suit" else ["#8a1f1f"], 2.3, .13)
    if b == "suit3": vv = smooth([(-.30, 1.36, "c"), (0, 1.86, "c"), (.30, 1.36, "c"), (.30, 2.66, "c"), (0, 2.80, "c"), (-.30, 2.66, "c")]); a.shape(vv, mix(c, "#ffffff", .16), .040, shade=cd, sa=.5, sdx=.05, sdy=.04, sblur=.05); [a.shape(oval(0, y, .036), "#f2c14a", .018) for y in (1.98, 2.18, 2.38, 2.58)]; a.line([(.02, 2.30), (.14, 2.42), (.27, 2.32)], .030, "#f2c14a")
    else: [a.shape(oval(.0, y, .042), cd, .018) for y in (2.24, 2.50)]
    for s in (-1, 1): a.shape(smooth([(s * .20, .98, "c"), (s * .44, 1.04, "c"), (s * .52, 1.36, "c"), (s * .40, 1.44, "c"), (s * .44, 1.56, "c"), (s * (.05 if b == "suit" else .26), 2.18, "c")]), mix(c, "#ffffff", .10), .044, shade=cd, sa=.5, sdx=.05, sdy=.05, sblur=.05)
    if b == "suit": a.shape(smooth([(.38, 1.62, "c"), (.62, 1.58, "c"), (.60, 1.70, "c"), (.39, 1.73, "c")]), "#ffffff", .026)
    a.ink(o, .058)


def _badge(a, s1, s2, x=.345, y=1.86, k=.98, c="#d8341c"):
    with a.at(x, y, 4, k): o = rrect(-.27, -.17, .54, .44, .04); a.shape(o, "#ffffff", .036, shade="#8f9ac4", sa=.4, sdx=.03, sdy=.03, sblur=.03); a.fill(rrect(-.27, -.17, .54, .12, .02), c); a.ink(o, .032); a.text(s1, 0, .075, .118, INK, SF); a.text(s2, 0, .222, .135, INK, SF)


# ------------------------------------------------------------------ faces
def eye(a, x, y, rx, ry, p, i, wide=False):
    """White eye with a black pupil, eyelid from above."""
    lk, ly = p["look"], p["looky"]; l = p["lid"] if i == 0 or p["lid2"] is None else p["lid2"]; k = p["eyes"]
    if k == "happy": a.line([(x - rx * 1.1, y + .05), (x, y - ry * .75), (x + rx * 1.1, y + .05)], .070, taper=(.15, .15)); return
    if k == "shut" or l > .93: a.line([(x - rx * 1.1, y - .01), (x, y + ry * .45), (x + rx * 1.1, y - .01)], .064, taper=(.2, .2)); return
    if k == "squint": s = -1 if i == 0 else 1; a.line([(x + s * rx, y - .13), (x - s * rx * .7, y), (x + s * rx, y + .11)], .066, taper=(.2, .2)); return
    if k == "wide": rx, ry, l = rx * 1.16, ry * 1.18, 0
    o = oval(x, y, rx, ry, sq=2.15); a.fill(o, "#ffffff"); a.inner(o, "#a99fc0", .35, .015, .035, .02); pr = (.125 if k != "wide" else .070) * (ry / .26); cx, cy = x + lk * rx * .52, y + ly * ry * .46 + (l * ry * .35 if k != "wide" else 0)
    with a.clip(o):
        a.fill(oval(cx, cy, pr, pr * 1.18), INK); a.fill(oval(cx - pr * .32, cy - pr * .42, pr * .36), "#ffffff")
        if l > .02: yb = y - ry + 2 * ry * l; L_ = smooth([(x - rx * 1.3, y - ry * 1.4, "c"), (x + rx * 1.3, y - ry * 1.4, "c"), (x + rx * 1.3, yb + .03, "c"), (x, yb - .04), (x - rx * 1.3, yb + .03, "c")]); a.fill(L_, mix(SKIN, SKIN_SH, .30)); a.line([(x - rx * 1.2, yb + .02), (x, yb - .045), (x + rx * 1.2, yb + .02)], .050, taper=None)
    a.ink(o, .056)


def brow(a, x0, y0, x1, y1, h, c, arch=.06):
    n = 9; A, B = [], []
    for i in range(n): u = i / (n - 1); x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - arch * math.sin(math.pi * u); t = h * (.35 + .65 * math.sin(math.pi * min(1, .25 + .75 * (1 - u)))) / 2; A.append((x, y - t)); B.append((x, y + t))
    a.shape(smooth(A + B[::-1]), c, .040)


def base(a, p, rx=.90, ry=1.0, jaw=.0, ears=True):
    f = p["flush"]; ck = p["cheeks"]; hd = smooth([(0, -ry), (rx * .66, -ry * .84), (rx * .97, -ry * .34), (rx * (1.0 + .13 * ck), ry * .22), (rx * (.84 + jaw + .30 * ck), ry * .66), (rx * .42, ry * .97), (0, ry * 1.03), (-rx * .42, ry * .97), (-rx * (.84 + jaw + .30 * ck), ry * .66), (-rx * (1.0 + .13 * ck), ry * .22), (-rx * .97, -ry * .34), (-rx * .66, -ry * .84)])
    if ears: [(a.shape(oval(s * (rx + .05) + .10 * p["turn"], .16, .155, .20), mix(SKIN, "#ff6a4a", .25 * f), .054, shade=SKIN_SH, sa=.7, sdx=.05 * s, sdy=.03, sblur=.04), a.line([(s * (rx + .02) + .10 * p["turn"], .09), (s * (rx + .10) + .10 * p["turn"], .15), (s * (rx + .03) + .10 * p["turn"], .23)], .026, "#a5809a")) for s in (-1, 1)]
    r_ = lambda c, k: mix(c, "#f0281c", k * f); a.rad(hd, (-.34, -.42), 1.75, [r_("#ffffff", .35), r_(SKIN, .60), r_("#efe6e6", .80)], [0, .45, 1]); a.inner(hd, mix(SKIN_SH, "#7a0a18", f), .60, .15, .13, .11)
    with a.clip(hd): [a.fill(oval(s * .56 + .16 * p["turn"], .40, .24, .15), "#ff7a5c", .30 + .40 * f + .25 * ck, .06) for s in (-1, 1)]
    a.ink(hd, .064); return hd


def nose(a, x, y, s=1.0, c=SKIN): a.shape(smooth([(x - .08 * s, y - .16 * s, "c"), (x + .03 * s, y - .10 * s), (x + .16 * s, y + .06 * s), (x + .08 * s, y + .17 * s), (x - .08 * s, y + .16 * s), (x - .15 * s, y + .06 * s), (x - .10 * s, y - .06 * s)]), c, .0); a.line([(x + .02 * s, y - .14 * s), (x + .15 * s, y + .05 * s), (x + .08 * s, y + .16 * s), (x - .10 * s, y + .15 * s)], .042, taper=(.4, .3))


def cloud(q):
    """Union of circles; the path library now and then loses one of them, so look and try again a hair bigger."""
    for k in range(12):
        o = union([oval(x, y, r * (1 + .0021 * k * (1 + .37 * i))) for i, (x, y, r) in enumerate(q)])
        if all(o.contains(float(x + dx * .7 * r), float(y + dy * .7 * r)) for x, y, r in q for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))): break
        MISS[0] += 1
    return o
MISS = [0]


def curls(a, pts, c, cd, cl, w=.056, sway=0.0, t=0.0, line=True):
    """A cloud of curls: one outline, then little spirals inside."""
    q = [(x + sway * math.sin(5 * t + 2.1 * i) * (abs(x) + .3), y + sway * .6 * math.cos(6 * t + 1.7 * i), r) for i, (x, y, r) in enumerate(pts)]; o = cloud(q); a.fill(o, c); a.inner(o, cd, .75, .12, .10, .09); a.inner(o, cl, .65, -.07, -.09, .05); a.ink(o, w)
    if line: [a.line([(x + r * .55 * math.cos(b + 1.3 * i), y + r * .55 * math.sin(b + 1.3 * i)) for b in np.linspace(0, 4.2, 7)], .024, cd, .9) for i, (x, y, r) in enumerate(q) if i % 2 == 0]; [a.line([(x + r * .62 * math.cos(b), y + r * .62 * math.sin(b)) for b in np.linspace(3.5, 4.8, 5)], .030, cl, .8) for i, (x, y, r) in enumerate(q) if i % 2]
    return o


def lens(a, x, y, w, h, s, top, bot, al, frame, fw=.040):
    """Big soft aviator lens; s = side."""
    o = smooth([(x - .50 * w, y - .42 * h), (x - s * .10 * w, y - .50 * h), (x + .50 * w, y - .42 * h), (x + (.50 if s > 0 else .44) * w, y + .12 * h), (x + s * .16 * w, y + .50 * h), (x - .26 * w, y + .44 * h if s > 0 else y + .40 * h), (x - (.44 if s > 0 else .50) * w, y + .08 * h)]); a.lin(o, (x, y - h / 2), (x, y + h / 2), [(top, al), (bot, al * .55)], None)
    with a.clip(o): a.fill(poly([(x - .30 * w, y + .6 * h), (x - .02 * w, y - .6 * h), (x + .14 * w, y - .6 * h), (x - .14 * w, y + .6 * h)]), "#ffffff", .22); a.fill(poly([(x + .0 * w, y + .6 * h), (x + .28 * w, y - .6 * h), (x + .33 * w, y - .6 * h), (x + .05 * w, y + .6 * h)]), "#ffffff", .22)
    a.ink(o, fw + .040, INK); a.ink(o, fw, frame, bias=.1); return o


def mouth(a, p, x, y, s=1.0):
    k = p["mouth"]; v = p["open"]
    if p["talk"] is not None: k, v = ("talk", p["talk"])
    if k == "none": return
    if k == "zip": a.line([(x - .30, y), (x + .30, y)], .055, taper=(.1, .1)); [a.line([(x - .24 + .08 * i, y - .055), (x - .24 + .08 * i, y + .055)], .030, taper=None) for i in range(7)]; return
    if k == "tight": a.line([(x - .20, y + .03), (x - .10, y - .02), (x, y + .02), (x + .10, y - .02), (x + .20, y + .03)], .066, taper=(.1, .1)); [a.line([(x + q * .29, y - .09), (x + q * .33, y + .01), (x + q * .28, y + .10)], .034, taper=(.3, .3)) for q in (-1, 1)]; return
    if k == "whistle": a.shape(oval(x, y, .085, .10), "#4a1226", .050); [a.line([(x + q * .17, y - .08), (x + q * .20, y), (x + q * .17, y + .08)], .030, taper=(.3, .3)) for q in (-1, 1)]; return
    rig.mouth(a, k, x, y, v, s, p["t"])


# -- heads: every one gets (a, p) and draws round (0, 0)
HB, HBD, HBL = "#4c2a1a", "#1e0d08", "#a8683f"
HC = [(-.78, .32, .27), (-.98, .02, .31), (-1.02, -.36, .34), (-.86, -.76, .36), (-.52, -1.06, .38), (-.08, -1.20, .40), (.38, -1.12, .39), (.76, -.84, .37), (.98, -.44, .34), (1.00, -.04, .31), (.80, .30, .27), (0, -.75, .60), (-.45, -.55, .50), (.45, -.55, .50)]
def h_hero(a, p):
    t = p["t"]; T = p["turn"]; sw = .006 + .03 * p["hair"]; dx = .15 * T; curls(a, HC, HB, HBD, HBL, .060, sw, t); base(a, p, .84, .99, .02)
    # fringe and sideburns
    f = [(-.66, -.62, .22), (-.40, -.74, .24), (-.10, -.80, .25), (.22, -.78, .25), (.52, -.68, .23), (.72, -.50, .17), (-.80, -.42, .17)]; curls(a, [(x + dx * .4, y + .02 * p["nod"], r) for x, y, r in f], HB, HBD, HBL, .050, sw * .6, t)
    [a.shape(smooth([(s * .84 + dx * .3, -.40, "c"), (s * .70 + dx * .3, -.34, "c"), (s * .66 + dx * .4, .10), (s * .62 + dx * .4, .42, "c"), (s * .80 + dx * .3, .34, "c"), (s * .87 + dx * .3, .0)]), HB, .044, shade=HBD, sa=.5, sdx=.04, sdy=.03, sblur=.03) for s in (-1, 1)]
    ex, ey = dx, -.02 + .05 * p["nod"]
    for i, x in enumerate((-.32, .34)): eye(a, x + ex, ey + .02, .165, .215, p, i)
    up = .08 if p["eyes"] == "wide" else 0; b = p["brA"]; brow(a, -.14 + ex, ey - .37 - up - p["brL"] + .10 * b, -.60 + ex, ey - .36 - up - p["brL"] - .06 * b, .115, HB); brow(a, .16 + ex, ey - .37 - up - p["brR"] + .10 * b, .62 + ex, ey - .36 - up - p["brR"] - .06 * b, .115, HB)
    m = p["mo"]; mx, my = dx * 1.1, .60 + .04 * p["nod"]
    if p["cheeks"] > .05: my = .60
    # horseshoe moustache: the mouth sits inside it
    jaw_ = (.10 * max(p["open"] if p["mouth"] in ("talk", "yell", "o") else 0, p["talk"] or 0)) + (.03 if p["mouth"] == "grin" else 0)
    mo = smooth([(mx, my - .245, "c"), (mx + .16, my - .285), (mx + .38, my - .18), (mx + .52, my + .02), (mx + .53, my + .30 + jaw_), (mx + .43, my + .40 + jaw_), (mx + .355, my + .30 + jaw_), (mx + .34, my + .06), (mx + .22, my - .07), (mx, my - .10), (mx - .22, my - .07), (mx - .34, my + .06), (mx - .355, my + .30 + jaw_), (mx - .43, my + .40 + jaw_), (mx - .53, my + .30 + jaw_), (mx - .52, my + .02), (mx - .38, my - .18), (mx - .16, my - .285)])
    with a.at(mx, my + .10, 0, .80): mouth(a, p, 0, 0)
    a.shape(mo, HB, .050, shade=HBD, sa=.6, sdx=.05, sdy=.05, sblur=.05, lite=HBL, la=.7); [a.line([(mx + s * q, my - .20 + .5 * abs(q - .1)), (mx + s * (q + .05), my - .06 + .7 * abs(q - .1))], .020, HBL, .8) for s in (-1, 1) for q in (.10, .20, .30)]; [a.line([(mx + s * .46, my + .08), (mx + s * .455, my + .28 + jaw_)], .020, HBL, .8) for s in (-1, 1)]
    nose(a, dx * 1.35 + .01, .245 + .05 * p["nod"], 1.05)
    if p["shades"]:
        gx, gy = ex * 1.12, ey + .03; L = lens(a, -.355 + gx, gy, .60, .62, -1, "#d8842a", "#ffd070", .42, "#e8b54a"); lens(a, .375 + gx, gy, .60, .62, 1, "#d8842a", "#ffd070", .42, "#e8b54a"); a.line([(-.075 + gx, gy - .12), (.01 + gx, gy - .16), (.095 + gx, gy - .12)], .060, taper=None); a.line([(-.075 + gx, gy - .12), (.01 + gx, gy - .16), (.095 + gx, gy - .12)], .028, "#e8b54a", taper=None); [a.line([(s * .66 + gx, gy - .14), (s * .84 + dx * .3, gy - .10)], .050, taper=None) for s in (-1, 1)]


def h_bev(a, p):
    dx = .15 * p["turn"]; H, HD, HL = "#e0572a", "#7a1f0c", "#ffb27a"; sw = .02 * p["hair"] * math.sin(9 * p["t"])
    with a.at(0, 0, 60 * sw): b = smooth([(-.96, .42), (-1.04, -.20), (-.98, -.80), (-.88, -1.35), (-.58, -1.88), (0, -2.10), (.58, -1.88), (.88, -1.35), (.98, -.80), (1.04, -.20), (.96, .42), (.60, .20), (-.60, .20)]); a.shape(b, H, .060, shade=HD, sa=.6, sdx=.18, sdy=.08, sblur=.13, lite=HL, la=.7); [a.line([(-.92 + .06 * i, -.42 - .33 * i), (-.2, -.72 - .36 * i), (.5, -.70 - .33 * i), (.92 - .07 * i, -.36 - .33 * i)], .034, HD, .85) for i in range(4)]; [a.line([(-.62 + .05 * i, -.76 - .33 * i), (-.2, -.86 - .35 * i), (.16, -.90 - .33 * i)], .046, HL, .9) for i in range(4)]
    base(a, p, .82, .95); fr = smooth([(-.86, .02, "c"), (-.92, -.50), (-.60, -.95), (0, -1.04), (.60, -.95), (.92, -.50), (.86, .02, "c"), (.74, -.36), (.40, -.60), (.02, -.66), (-.44, -.42), (-.72, -.30)]); a.shape(fr, H, .050, shade=HD, sa=.5, sdx=.08, sdy=.08, sblur=.08, lite=HL, la=.6); a.shape(smooth([(-.72, -.74, "c"), (0, -.98), (.72, -.74, "c"), (.76, -.90, "c"), (0, -1.14), (-.76, -.90, "c")]), "#ffd23f", .040)
    [a.shape(smooth([(s * .84, .10, "c"), (s * .98, .20), (s * 1.02, .46), (s * .86, .56), (s * .92, .34)]), H, .044) for s in (-1, 1)]; [a.shape(oval(s * .92 + dx * .3, .62, .085), "#ffd23f", .034) for s in (-1, 1)]
    for i, x in enumerate((-.32, .34)): eye(a, x + dx, .06, .16, .20, p, i); s = -1 if i == 0 else 1; (a.line([(x + dx + s * .15, -.05), (x + dx + s * .27, -.15)], .050, taper=(.1, .5)) if p["eyes"] != "x" else None)
    up = .08 if p["eyes"] == "wide" else 0; [brow(a, s * .20 + dx, -.27 - up - q + .10 * p["brA"], s * .56 + dx, -.32 - up - q - .05 * p["brA"], .055, HD) for s, q in ((-1, p["brL"]), (1, p["brR"]))]
    for s in (-1, 1): c = smooth([(s * .13 + dx, -.06), (s * .34 + dx, -.13), (s * .66 + dx, -.26, "c"), (s * .62 + dx, .10), (s * .42 + dx, .29), (s * .20 + dx, .22)]); a.fill(c, "#ffffff", .16); a.ink(c, .092); a.ink(c, .050, "#26c4b8", bias=.1); a.fill(oval(s * .58 + dx, -.17, .020), "#ffffff")
    a.line([(-.13 + dx, .02), (0 + dx, -.03), (.13 + dx, .02)], .060, taper=None); nose(a, dx * 1.35, .30, .75)
    if p["mouth"] in ("smirk", "smile", "flat", "frown") and p["talk"] is None: k = {"smirk": 1, "smile": 1, "flat": 0, "frown": -1}[p["mouth"]]; a.shape(smooth([(-.26 + dx, .60 - .05 * k, "c"), (-.08 + dx, .565), (0 + dx, .59), (.08 + dx, .565), (.26 + dx, .60 - .05 * k, "c"), (.10 + dx, .72 + .02 * k), (-.10 + dx, .72 + .02 * k)]), "#e02848", .040); a.line([(-.25 + dx, .60 - .05 * k), (0 + dx, .635 + .02 * k), (.25 + dx, .60 - .05 * k)], .034)
    else:
        with a.at(dx, .60, 0, .82): mouth(a, p, 0, 0)


def h_chip(a, p):
    dx = .15 * p["turn"]; H, HD, HL = "#c08a3a", "#5a3410", "#ffdc94"; bk = smooth([(-1.02, .58, "c"), (-1.12, -.10), (-1.0, -.78), (-.50, -1.22), (.10, -1.28), (.70, -1.08), (1.08, -.56), (1.10, .10), (1.02, .58, "c"), (.70, .40), (-.70, .40)]); a.shape(bk, H, .058, shade=HD, sa=.6, sdx=.14, sdy=.08, sblur=.11, lite=HL, la=.7); base(a, p, .84, .98)
    f = smooth([(-.90, .10, "c"), (-.98, -.50), (-.62, -1.02), (.02, -1.16), (.66, -1.0), (.96, -.52), (.90, .10, "c"), (.80, -.30), (.52, -.50, "c"), (.40, -.40), (.16, -.62, "c"), (.02, -.44), (-.22, -.66, "c"), (-.36, -.42), (-.60, -.52, "c"), (-.78, -.24)]); a.shape(f, H, .050, shade=HD, sa=.5, sdx=.08, sdy=.08, sblur=.07, lite=HL, la=.7)
    [a.shape(smooth([(s * .86, -.10, "c"), (s * .72, -.04, "c"), (s * .66, .30), (s * .44, .56), (s * .52, .74), (s * .74, .66), (s * .86, .34)]), H, .046, shade=HD, sa=.5, sdx=.04, sdy=.05, sblur=.04, lite=HL, la=.6) for s in (-1, 1)]
    for i, x in enumerate((-.31, .33)): eye(a, x + dx, .06, .165, .215, p, i)
    up = .08 if p["eyes"] == "wide" else 0; [brow(a, s * .16 + dx, -.27 - up - q + .10 * p["brA"], s * .54 + dx, -.27 - up - q - .06 * p["brA"], .085, HD) for s, q in ((-1, p["brL"]), (1, p["brR"]))]; nose(a, dx * 1.35, .32, .95)
    with a.at(dx, .62, 0, .84): mouth(a, p, 0, 0)
    a.line([(-.98, .10), (-1.00, -.60), (-.56, -1.20), (.06, -1.34), (.66, -1.18), (1.02, -.60), (1.00, .10)], .115, taper=None); a.line([(-.98, .10), (-1.00, -.60), (-.56, -1.20), (.06, -1.34), (.66, -1.18), (1.02, -.60), (1.00, .10)], .055, "#3a3a4a", taper=None); [a.shape(oval(s * 1.0, .16, .17, .25), "#2c2c3a", .050, shade="#0c0c14", sa=.6, sdx=.05, sdy=.05, sblur=.05, lite="#8a90b0", la=.6) for s in (-1, 1)]; a.line([(-1.02, .36), (-.86, .72), (-.40 + dx, .80)], .060, taper=None); a.shape(oval(-.36 + dx, .80, .085, .065), "#2c2c3a", .034)


def h_dot(a, p):
    dx = .15 * p["turn"]; H, HD, HL = "#c9c3dc", "#6f6690", "#ffffff"; C_ = [(-.86, .22, .25), (-1.0, -.12, .28), (-.98, -.50, .30), (-.76, -.84, .32), (-.40, -1.06, .32), (0, -1.14, .33), (.40, -1.06, .32), (.76, -.84, .32), (.98, -.50, .30), (1.0, -.12, .28), (.86, .22, .25), (0, -.6, .6)]; curls(a, C_, H, HD, HL, .056, .02 * p["hair"], p["t"]); base(a, p, .84, .94, .04); curls(a, [(-.62, -.56, .20), (-.34, -.70, .21), (0, -.75, .22), (.34, -.70, .21), (.62, -.56, .20)], H, HD, HL, .046, 0, 0)
    for i, x in enumerate((-.32, .34)): eye(a, x + dx, .06, .15, .185, p, i)
    [a.line([(s * .20 + dx, -.28 - q), (s * .40 + dx, -.33 - q), (s * .56 + dx, -.27 - q)], .044, HD, taper=(.2, .3)) for s, q in ((-1, p["brL"]), (1, p["brR"]))]
    for s in (-1, 1): c = oval(s * .335 + dx, .07, .27, .27); a.fill(c, "#ffffff", .18); a.ink(c, .074); a.ink(c, .034, "#e8b54a", bias=.1); a.line([(s * .60 + dx, .05), (s * .84, .02)], .040, taper=None)
    a.line([(-.07 + dx, .05), (0 + dx, .01), (.07 + dx, .05)], .046, taper=None); nose(a, dx * 1.35, .30, .80); [a.line([(s * .34 + dx, .44), (s * .42 + dx, .56), (s * .38 + dx, .68)], .024, "#a5809a", taper=(.3, .3)) for s in (-1, 1)]
    with a.at(dx, .62, 0, .70): mouth(a, p, 0, 0)


def h_hank(a, p):
    dx = .15 * p["turn"]; H = "#8a8494"; a.shape(smooth([(-.52, .86), (0, .98), (.52, .86), (.44, 1.18), (0, 1.26), (-.44, 1.18)]), SKIN, .050, shade=SKIN_SH, sa=.7, sdx=.05, sdy=.06, sblur=.06); base(a, p, .94, .98, .10); [a.shape(smooth([(s * .94, -.24, "c"), (s * 1.04, .02), (s * .98, .34), (s * .84, .42, "c"), (s * .86, .02)]), H, .044, shade="#4a4456", sa=.5, sdx=.03, sdy=.04, sblur=.04) for s in (-1, 1)]; [a.shape(oval(s * 1.02 + .1 * p["turn"], .16, .14, .19), SKIN, .050, shade=SKIN_SH, sa=.6, sdx=.04, sdy=.03, sblur=.04) for s in (-1, 1)]
    for i, x in enumerate((-.32, .34)): eye(a, x + dx, .10, .15, .185, p, i)
    [brow(a, s * .16 + dx, -.16 - q + .1 * p["brA"], s * .56 + dx, -.17 - q - .06 * p["brA"], .10, H) for s, q in ((-1, p["brL"]), (1, p["brR"]))]; nose(a, dx * 1.35, .36, 1.25, mix(SKIN, "#ff9a86", .35))
    with a.at(dx, .68, 0, .84): mouth(a, p, 0, 0)
    bd = smooth([(-.99, -.24, "c"), (-.90, -.62, "c"), (0, -.80), (.90, -.62, "c"), (.99, -.24, "c"), (0, -.44)]); a.shape(bd, "#3a3a4a", .046); v = smooth([(-1.0, -.30, "c"), (0, -.50), (1.0, -.30, "c"), (.92, -.02), (.50 + dx, .02), (0 + dx, -.02), (-.50 + dx, .02), (-.92, -.02)]); a.lin(v, (0, -.5), (0, .02), [("#1f9a5a", .93), ("#7af0a8", .78)]); a.ink(v, .050); a.line([(-.7, -.22), (-.2, -.32)], .040, "#ffffff", .8)


def h_law(a, p):
    dx = .15 * p["turn"]; H, HD, HL = "#b9bccc", "#5d6076", "#ffffff"; a.shape(smooth([(-.92, .28, "c"), (-1.0, -.30), (-.84, -.86), (-.30, -1.16), (.36, -1.14), (.88, -.82), (1.0, -.28), (.92, .28, "c"), (.6, .1), (-.6, .1)]), H, .058, shade=HD, sa=.6, sdx=.12, sdy=.08, sblur=.09); base(a, p, .80, 1.02); f = smooth([(-.86, -.06, "c"), (-.90, -.60), (-.54, -1.02), (.06, -1.12), (.62, -.96), (.90, -.56), (.86, -.06, "c"), (.74, -.46), (.30, -.70), (-.30, -.64), (-.62, -.40)]); a.shape(f, H, .050, shade=HD, sa=.5, sdx=.08, sdy=.07, sblur=.07, lite=HL, la=.8); [a.line([(-.60 + .16 * i, -.52 - .10 * i), (-.24 + .18 * i, -.86 - .03 * i), (.24 + .16 * i, -.90 + .06 * i)], .024, HD, .8) for i in range(4)]
    for i, x in enumerate((-.30, .32)): eye(a, x + dx, .00, .145, .185, p, i)
    [brow(a, s * .14 + dx, -.29 - q + .10 * p["brA"], s * .54 + dx, -.31 - q - .06 * p["brA"], .10, HD) for s, q in ((-1, p["brL"]), (1, p["brR"]))]; nose(a, dx * 1.4 + .01, .30, 1.15)
    for s in (-1, 1): c = smooth([(s * .10 + dx, .21, "c"), (s * .56 + dx, .19, "c"), (s * .54 + dx, .36), (s * .33 + dx, .45), (s * .13 + dx, .37)]); a.fill(c, "#ffffff", .30); a.ink(c, .068); a.ink(c, .030, "#e8b54a", bias=.1)
    a.line([(-.10 + dx, .22), (.10 + dx, .22)], .040, taper=None)
    with a.at(dx, .72, 0, .74): mouth(a, p, 0, 0)
    [a.line([(s * .40 + dx, .54), (s * .46 + dx, .70), (s * .42 + dx, .84)], .026, "#a5809a", taper=(.3, .3)) for s in (-1, 1)]


def _fed(H, HD, rx, jaw, y=0.0):
    def g(a, p):
        dx = .15 * p["turn"]; base(a, p, rx, .98, jaw); f = smooth([(-rx - .02, -.10, "c"), (-rx - .02, -.62), (-rx * .84, -1.06, "c"), (rx * .84, -1.06, "c"), (rx + .02, -.62), (rx + .02, -.10, "c"), (rx * .86, -.42), (rx * .66, -.60, "c"), (-rx * .66, -.60, "c"), (-rx * .86, -.42)]); a.shape(f, H, .054, shade=HD, sa=.6, sdx=.08, sdy=.07, sblur=.07, lite=mix(H, "#ffffff", .4), la=.6); [a.line([(x, -1.02), (x * .97, -.70)], .022, HD, .7) for x in np.arange(-rx * .7, rx * .75, .16)]
        [brow(a, s * .14 + dx, -.31 - q + .1 * p["brA"], s * .58 + dx, -.30 - q - .06 * p["brA"], .10, HD) for s, q in ((-1, p["brL"]), (1, p["brR"]))]
        if p["shades"]:
            for s in (-1, 1): c = smooth([(s * .07 + dx, -.16, "c"), (s * .68 + dx, -.18, "c"), (s * .66 + dx, .10), (s * .46 + dx, .24), (s * .18 + dx, .20), (s * .08 + dx, .02)]); a.lin(c, (0, -.2), (0, .25), ["#0a0a12", "#3a3f58"]); a.ink(c, .050); a.line([(s * .20 + dx + .04, .10), (s * .36 + dx + .04, -.10)], .044, "#ffffff", .85, taper=(.3, .3))
            a.line([(-.09 + dx, -.13), (.09 + dx, -.13)], .060, taper=None); [a.line([(s * .67 + dx, -.13), (s * rx, -.08)], .054, taper=None) for s in (-1, 1)]
        else: [eye(a, x + dx, .02, .15, .19, p, i) for i, x in enumerate((-.32, .34))]
        nose(a, dx * 1.35, .30, 1.1); a.line([(-.10, .88), (0, .92), (.10, .88)], .026, "#a5809a")
        with a.at(dx, .64, 0, .74): mouth(a, p, 0, 0)
        if p["ears"]: a.line([(rx + .06, .24), (rx + .14, .42), (rx + .04, .60), (rx + .12, .78), (rx - .10, .98)], .040, "#e8e4f0", taper=None)
    return g


def h_judge(a, p):
    dx = .15 * p["turn"]; H, HD, HL = "#f2efe6", "#9a94a8", "#ffffff"; C_ = [(-.98, .34, .24), (-1.08, .04, .27), (-1.04, -.30, .27), (-.88, -.58, .24), (.98, .34, .24), (1.08, .04, .27), (1.04, -.30, .27), (.88, -.58, .24)]; curls(a, C_[:4], H, HD, HL, .054, 0, 0); curls(a, C_[4:], H, HD, HL, .054, 0, 0); base(a, p, .90, 1.0, .08); [a.line([(-.3 + .0 * i, -.60 - .11 * i), (0, -.63 - .11 * i), (.34, -.60 - .11 * i)], .024, "#a5809a", taper=(.3, .3)) for i in range(2)]
    for i, x in enumerate((-.32, .34)): eye(a, x + dx, .04, .15, .185, p, i)
    [curls(a, [(s * (.18 + .13 * j) + dx, -.24 - q - .03 * j + .06 * p["brA"] * (1 - j), .105) for j in range(4)], H, HD, HL, .042, 0, 0, False) for s, q in ((-1, p["brL"]), (1, p["brR"]))]; nose(a, dx * 1.35, .32, 1.3, mix(SKIN, "#ff9a86", .30))
    with a.at(dx, .70, 0, .80): mouth(a, p, 0, 0)
    [a.line([(s * .46 + dx, .50), (s * .56 + dx, .66), (s * .52 + dx, .82)], .028, "#a5809a", taper=(.3, .3)) for s in (-1, 1)]


HEAD = dict(hero=h_hero, bev=h_bev, chip=h_chip, dot=h_dot, hank=h_hank, law=h_law, fedA=_fed("#5a3a24", "#26140a", .84, .08), fedB=_fed("#c8923e", "#6a400e", .94, .10), judge=h_judge)


@contextmanager
def lean_(a, p, piv=2.75):
    bob = 0.0 if p["walk"] is None else -.10 * abs(math.sin(2 * math.pi * p["walk"])) + .05; a.c.save(); a.c.translate(0, piv + bob); a.c.rotate(p["lean"]); a.c.scale(1 + .5 * p["sq"], 1 - p["sq"]); a.c.translate(0, -piv)
    try: yield
    finally: a.c.restore()


def fig(a, p):
    w = WHO[p["who"]]; fr = p["front"]
    if p["legs"]: legs(a, p, w)
    with lean_(a, p):
        if "L" in fr: arm(a, p, w, -1)                                       # behind the body
        if "R" in fr: arm(a, p, w, 1)
        body(a, p, w)
        if p["wear"]: p["wear"](a, p)
        if not ("l" in fr or "L" in fr): arm(a, p, w, -1)
        if not ("r" in fr or "R" in fr): arm(a, p, w, 1)
        with a.at(p["hx"], p["hy"] + .92, p["ht"]):
            with a.at(0, -.92):
                HEAD[p["who"]](a, p)
                if p["sweat"] > 0: sweat(a, .86, -.20, p["sweat"]); sweat(a, -.80, -.42, max(0, p["sweat"] - .25))
                if p["headover"]: p["headover"](a, p)
        if "l" in fr: arm(a, p, w, -1)
        if "r" in fr: arm(a, p, w, 1)
        if p["over"]: p["over"](a, p)


if __name__ == "__main__":
    W_ = [("hero", {}), ("hero", dict(hl=(-1.3, .9), sl="open", hr=(1.2, 2.2), sr="point", mouth="grin", eyes="wide", turn=-.6)), ("bev", dict(mouth="smile")), ("chip", dict(mouth="talk", open=.6)), ("dot", dict(mouth="smile", hr=(1.2, .6), sr="open")), ("hank", dict(mouth="flat")), ("law", dict(mouth="flat", hl=(-.2, 2.2), hr=(.3, 2.3))), ("fedA", dict(mouth="flat")), ("fedB", dict(mouth="frown")), ("judge", dict(mouth="frown", hr=(.9, 2.0), look=.4)), ("hero", dict(walk=.15, turn=.5, face=1)), ("hero", dict(pj=True, mouth="worry", hl=(-.9, .6), hr=(.9, .6), sl="open", sr="open"))]
    if len(sys.argv) > 1 and sys.argv[1] == "heads": S = Art(3.0 * 5, 3.6 * 2, 1.5, 2.3, 130, "#5fa39c"); n = 5; L = [("hero", {}), ("hero", dict(turn=.8, look=.7, mouth="grin", brL=.1)), ("hero", dict(mouth="tight", cheeks=1, flush=.6, eyes="wide", sweat=.5)), ("hero", dict(talk=.7)), ("hero", dict(eyes="happy", mouth="smile"))] + [(k, dict(mouth=q)) for k, q in (("bev", "talk"), ("chip", "smirk"), ("dot", "grin"), ("hank", "worry"), ("law", "frown"))]; dx, dy = 3.0, 3.6
    else: S = Art(3.3 * 6, 7.4 * 2, 1.65, 2.25, 90, "#5fa39c"); n = 6; L = W_; dx, dy = 3.3, 7.4
    for i, (k, q) in enumerate(L):
        with S.at(dx * (i % n), dy * (i // n)): fig(S, P(k, **q))
    S.save("/tmp/crew.png")
