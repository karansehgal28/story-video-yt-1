"""New drawings of the supercar film: poodle, mayor, barber, café guests, seagull, training screws, the hand made of wind, and small props."""
import math, sys
sys.path[:0] = ["/home/claude/jet/art", "/home/claude/jet/comp"]
sys.path.append("/home/claude/jet/train")
import skia
import rig
from ink import *
from rig import (GLOVE, SKIN, SKIN_SH, arm, body_xf, brow, capsule, eyes, layer, layer_boot, legs, limb, mouth, steam, sweat, union)


# ------------------------------------------------------------------ hair that travels
def wig(a, kind="brown", t=0.0, up=0.0, wave=0.0):
    """Hair of the mayor, worn on a head of radius 1 at the origin.  up = lifted by the wind 0..1."""
    C = dict(brown=("#5a3526", "#24110d", "#b9764c"), ginger=("#e0701f", "#7d2f08", "#ffc06a"))[kind]
    L = lambda x, y: (x + 0.10 * up * math.sin(17 * t + 2.0 * x), y - up * (0.25 + 0.55 * max(0.0, -y - 0.3)) + 0.06 * wave * math.sin(9 * t + 3 * x))
    P = [(-1.10, 0.10, "c"), (-1.32, -0.35), (-1.30, -0.95), (-0.85, -1.50), (-0.15, -1.72), (0.35, -2.02), (0.95, -1.88), (1.42, -1.42), (1.46, -0.85), (1.30, -0.30), (1.10, 0.10, "c"), (0.98, -0.30), (0.86, -0.62), (0.45, -0.72), (0.0, -0.58), (-0.45, -0.70), (-0.84, -0.60), (-0.98, -0.28)]
    p = smooth([(*L(q[0], q[1]), *q[2:]) for q in P]); a.shape(p, C[0], 0.066, shade=C[1], sa=0.7, sdx=0.16, sdy=0.14, sblur=0.12, lite=C[2], la=0.75)
    with a.clip(p):
        for q in ([(-1.05, -0.35), (-0.95, -1.0), (-0.35, -1.42), (0.5, -1.62), (1.05, -1.40)], [(-0.80, -0.62), (-0.55, -1.02), (0.05, -1.22), (0.75, -1.25), (1.22, -0.85)], [(-0.30, -0.70), (0.10, -0.95), (0.70, -0.95), (1.10, -0.50)]):
            a.line([L(*w) for w in q], 0.050, C[1], 0.75, taper=(0.3, 0.4))
        a.line([L(*w) for w in ((-0.70, -1.22), (-0.10, -1.50), (0.40, -1.74), (0.85, -1.66))], 0.075, C[2], 0.9, taper=(0.4, 0.4))


def spaghetti(a, t=0.0):
    """A plate of spaghetti worn as hair, with sauce, a meatball and basil."""
    b = smooth([(-1.14, 0.05), (-1.28, -0.55), (-0.90, -1.20), (-0.15, -1.52), (0.60, -1.42), (1.18, -0.95), (1.28, -0.35), (1.10, 0.10), (0.80, -0.35), (0.25, -0.60), (-0.35, -0.55), (-0.85, -0.25)]); a.shape(b, "#ffd766", 0.066, shade="#c07a12", sa=0.65, sdx=0.12, sdy=0.12, sblur=0.10, lite="#fff6c4", la=0.8)
    with a.clip(b):
        for i in range(11):
            x = -1.2 + 0.24 * i; a.line([(x, 0.2), (x - 0.16, -0.5), (x + 0.22, -0.95), (x - 0.05, -1.6)], 0.036, "#c98518", 0.85, taper=None)
    for i, (x, L) in enumerate(((-1.10, 0.95), (-0.92, 0.62), (1.05, 1.05), (0.88, 0.70), (-1.22, 0.55), (1.20, 0.62))):
        w = 0.07 * math.sin(5 * t + i); q = smooth([(x, -0.30), (x * 1.06 + w, L * 0.45), (x * 1.02 - w, L)], closed=False); a.ink(q, 0.17, INK, bias=0); a.ink(q, 0.095, "#ffd766", bias=0)
    s = smooth([(-0.62, -1.18), (-0.20, -1.58), (0.40, -1.56), (0.86, -1.18), (0.70, -0.86), (0.42, -1.02), (0.22, -0.70), (-0.05, -1.0), (-0.36, -0.84)]); a.shape(s, "#e2371f", 0.056, shade="#7d0f0a", sa=0.6, sdx=0.08, sdy=0.08, sblur=0.06, lite="#ff9a72", la=0.8)
    m = oval(0.12, -1.62, 0.30, 0.27); a.shape(m, "#8d4a26", 0.056, shade="#3f1a0a", sa=0.6, sdx=0.07, sdy=0.07, sblur=0.05, lite="#d98f5a", la=0.7)
    for r_ in (-28, 24):
        with a.at(0.36, -1.80, r_): a.shape(smooth([(0, 0.05, "c"), (0.16, -0.12), (0.38, 0.0, "c"), (0.16, 0.12)]), "#3f9a35", 0.040)


# ------------------------------------------------------------------ people of the town
def _face(a, p, brows="#3b2a2a", mo=None, my=0.52, x0=0.0):
    eyes(a, p, (x0 - 0.33, x0 + 0.33), -0.04, 0.105, 0.165, (3, -3))
    up = -0.12 if p["eyes"] == "wide" else 0.0; an = p["browA"]
    for s, b in ((-1, p["browL"]), (1, p["browR"])): brow(a, x0 + s * 0.17, -0.30 + up - b + an * 0.10, x0 + s * 0.60, -0.30 + up - b - an * 0.08, 0.115, 0.05, brows)
    a.shape(oval(x0 + 0.02, 0.20, 0.155, 0.125), "#ffb9a0", 0.044, shade="#e07a68", sa=0.5, sdx=0.04, sdy=0.04, sblur=0.04)
    for s in (-1, 1): a.fill(oval(x0 + s * 0.68, 0.24, 0.19, 0.13), "#ff7a6a", 0.38, blur=0.05)
    mouth(a, p["mouth"], x0 + 0.02, my + (0.10 if mo else 0), p["open"], 0.86, p["t"])
    if mo:
        for s in (-1, 1): a.shape(smooth([(x0, 0.34, "c"), (x0 + s * 0.30, 0.30), (x0 + s * 0.62, 0.42), (x0 + s * 0.84, 0.24, "c"), (x0 + s * 0.72, 0.56), (x0 + s * 0.32, 0.56), (x0, 0.46, "c")]), mo, 0.048, shade="#0c0608", sa=0.4, sdx=0.04, sdy=0.05, sblur=0.04)


def _round_head(a, flush=0.0):
    h = oval(0, 0, 1.0); a.rad(h, (-0.35, -0.42), 1.75, ["#ffffff", mix(SKIN, "#f0563c", 0.6 * flush), "#efe6e6"], [0, 0.45, 1]); a.inner(h, SKIN_SH, 0.55, 0.16, 0.14, 0.12); a.ink(h, 0.066)


def _m_sleeve(a, s):
    sl = smooth([(s * 0.66, 0.96), (s * 0.94, 1.06), (s * 1.20, 1.42), (s * 1.30, 1.56, "c"), (s * 1.05, 1.80, "c"), (s * 0.90, 1.62), (s * 0.74, 1.30)]); a.shape(sl, "#27407f", 0.052, shade="#0f1a40", sa=0.6, sdx=0.08, sdy=0.07, sblur=0.06, lite="#6f8fd8", la=0.6)
    a.shape(smooth([(s * 1.20, 1.395, "c"), (s * 1.355, 1.565, "c"), (s * 1.085, 1.86, "c"), (s * 0.945, 1.675, "c")]), "#ffffff", 0.042, shade="#93a0c4", sa=0.5, sdx=0.05, sdy=0.04, sblur=0.03)


def _m_body(a):
    b = smooth([(0, 0.92), (0.55, 0.95), (0.92, 1.25), (1.10, 1.90), (1.12, 2.55), (0.92, 3.02), (0, 3.12), (-0.92, 3.02), (-1.12, 2.55), (-1.10, 1.90), (-0.92, 1.25), (-0.55, 0.95)]); a.shape(b, "#27407f", 0.066, shade="#0f1a40", sa=0.6, sdx=0.16, sdy=0.12, sblur=0.10, lite="#6f8fd8", la=0.5)
    with a.clip(b):
        a.shape(smooth([(-0.46, 0.80, "c"), (0.46, 0.80, "c"), (0.10, 2.10, "c"), (-0.10, 2.10, "c")]), "#ffffff", 0.044); a.shape(smooth([(-0.12, 0.98, "c"), (0.12, 0.98, "c"), (0.17, 1.72), (0.0, 1.98, "c"), (-0.17, 1.72)]), "#b51f2e", 0.040)
        for i, c in enumerate(("#23924a", "#ffffff", "#d62f38")):                       # the sash of an Italian mayor
            o = 0.235 * i; a.fill(poly([(0.62 + o, 0.80), (0.86 + o, 0.80), (-1.02 + o, 3.22), (-1.26 + o, 3.22)]), c)
        a.line([(0.62, 0.80), (-1.26, 3.22)], 0.044, taper=None); a.line([(1.33, 0.80), (-0.55, 3.22)], 0.044, taper=None)
        for y in (2.32, 2.66): a.shape(oval(0.42, y, 0.07), "#e9b949", 0.028)
    a.ink(b, 0.066)


def mayor(a, p):
    """Mayor with his sash.  hairdo = brown | ginger | spaghetti | bald | none;  up = hair lifting off."""
    legs(a, p, 0.40, 2.95, (-0.44, 0.44), 4.22, 0.17, lambda x, y, d: layer_boot(a, "mayor", x, y, d, "#2a2433", "#120e18", None, 0.96, shine=True), liftmax=0.26)
    with body_xf(a, p, 4.68, 2.9):
        sl = lambda s: layer(a, "m_sl", _m_sleeve, s); front = p.get("front", ""); layer(a, "m_body", _m_body)
        L = lambda: arm(a, p, -1, (-0.86, 1.34), (-1.62, 1.90), (-1.12, 2.42), sl, 0.160, 1.0, 32, 1); R = lambda: arm(a, p, 1, (0.86, 1.34), (1.62, 1.90), (1.12, 2.42), sl, 0.160, 1.0, 148, -1)
        if "l" not in front: L()
        if "r" not in front: R()
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
            with a.at(0, -0.6):
                h = p.get("hairdo", "brown")
                for s in (-1, 1): a.shape(oval(s * 1.02, 0.10, 0.19, 0.25), SKIN, 0.052, shade="#d8948c", sa=0.5)
                if p["steam"] > 0: [steam(a, s * 1.12, -0.12, s, p["t"] + 0.13 * s, p["steam"]) for s in (-1, 1)]
                _round_head(a, p["flush"])
                if h == "bald":
                    a.fill(oval(-0.30, -0.66, 0.26, 0.13, -24), "#ffffff", 0.95)
                    for i in (-1, 0, 1): a.line([(0.10 * i, -0.98), (0.16 * i + 0.06 * math.sin(9 * p["t"] + i), -1.22), (0.26 * i, -1.36)], 0.036, "#5a3526", taper=(0, 0.6))
                _face(a, p, "#5a3526", "#5a3526")
                if h in ("brown", "ginger"): wig(a, h, p["t"], p.get("up", 0.0), p.get("wave", 0.0))
                if h == "spaghetti": spaghetti(a, p["t"])
                sweat(a, 0.95, -0.10, p["sweat"])
        if "l" in front: L()
        if "r" in front: R()


def _b_sl(a, s):
    a.shape(smooth([(s * 0.50, 0.96), (s * 0.80, 1.06), (s * 1.06, 1.42), (s * 1.16, 1.56, "c"), (s * 0.92, 1.80, "c"), (s * 0.78, 1.62), (s * 0.62, 1.30)]), "#f6f8ff", 0.052, shade="#8d9ac6", sa=0.7, sdx=0.08, sdy=0.07, sblur=0.06)


def _barber_body(a):
    b = smooth([(0, 0.90), (0.46, 0.94), (0.72, 1.20), (0.76, 1.95), (0.80, 2.70), (0.90, 3.38, "c"), (0, 3.46), (-0.90, 3.38, "c"), (-0.80, 2.70), (-0.76, 1.95), (-0.72, 1.20), (-0.46, 0.94)]); a.shape(b, "#f6f8ff", 0.064, shade="#8d9ac6", sa=0.7, sdx=0.14, sdy=0.10, sblur=0.09)
    a.line([(0.34, 0.98), (0.40, 1.9), (0.44, 3.40)], 0.036)
    for y in (1.35, 1.80, 2.25, 2.70): a.shape(oval(0.24, y, 0.062), "#d62f38", 0.026)
    a.shape(rrect(-0.60, 2.30, 0.56, 0.50, 0.08), "#e8eefc", 0.040)
    for x, c in ((-0.50, "#d62f38"), (-0.34, "#2f78c8"), (-0.18, "#3b2a2a")): a.shape(rrect(x - 0.05, 1.98, 0.10, 0.36, 0.03), c, 0.030)
    a.shape(smooth([(-0.42, 0.86), (0, 1.10), (0.42, 0.86), (0.34, 1.14), (0, 1.26), (-0.34, 1.14)]), "#d62f38", 0.040)


def barber(a, p):
    legs(a, p, 0.30, 3.2, (-0.34, 0.36), 4.60, 0.155, lambda x, y, d: layer_boot(a, "barber", x, y, d, "#7a2f22", "#3a120c", None, 0.94, shine=True))
    with body_xf(a, p, 5.04, 3.2):
        sl = lambda s: layer(a, "ba_sl", _b_sl, s); front = p.get("front", ""); layer(a, "ba_body", _barber_body)
        L = lambda: arm(a, p, -1, (-0.62, 1.32), (-1.30, 1.95), (-0.90, 2.50), sl, 0.150, 0.95, 32, 1); R = lambda: arm(a, p, 1, (0.62, 1.32), (1.30, 1.95), (0.90, 2.50), sl, 0.150, 0.95, 148, -1)
        if "l" not in front: L()
        if "r" not in front: R()
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
            with a.at(0, -0.6):
                for s in (-1, 1): a.shape(oval(s * 1.02, 0.10, 0.19, 0.25), SKIN, 0.052, shade="#d8948c", sa=0.5)
                _round_head(a); _face(a, p, "#17141c", "#17141c")
                a.shape(smooth([(-1.05, 0.02, "c"), (-1.02, -0.62), (-0.55, -1.12), (0.0, -1.20), (0.55, -1.12), (1.02, -0.62), (1.05, 0.02, "c"), (0.84, -0.42), (0.40, -0.62), (0.0, -0.86, "c"), (-0.40, -0.62), (-0.84, -0.42)]), "#17141c", 0.060, shade="#000000", sa=0.4, lite="#7f86b8", la=0.9)
        if "l" in front: L()
        if "r" in front: R()


SHIRTS = (("#ff7a3c", "#a8360c"), ("#2f9e8a", "#0f4a44"), ("#f2b63c", "#a8660f"), ("#5a78d8", "#24347c"), ("#e0507a", "#7f1c3c"), ("#7fae3a", "#3a5a12"))


def guest(a, kind=0, t=0.0, turn=0.0, hands=None, m=None, tilt=0.0, shock=0.0, hat=0.0, stand=False, hearts=0.0):
    """Somebody of the town: head at the origin, seat at y about 3.6 (or standing, feet at 4.9).  hands = {side: (x, y)}; turn = looks to the side."""
    import cast4 as C
    if stand:
        for s in (-1, 1): limb(a, [(s * 0.34, 3.2), (s * 0.36, 3.9), (s * 0.36, 4.62)], 0.16); layer_boot(a, "guest%d" % (kind % 3), s * 0.36, 4.62, s, ("#5f3a26", "#2a2433", "#7a2f22")[kind % 3], "#1a1016", None, 0.90)
    c, d = SHIRTS[kind % 6]; b = smooth([(0, 0.90), (0.46, 0.94), (0.78, 1.25), (0.84, 2.2), (0.80, 3.6, "c"), (-0.80, 3.6, "c"), (-0.84, 2.2), (-0.78, 1.25), (-0.46, 0.94)]); a.shape(b, c, 0.062, shade=d, sa=0.6, sdx=0.12, sdy=0.10, sblur=0.09, lite="#ffffff", la=0.35)
    a.shape(smooth([(-0.36, 0.90, "c"), (0, 1.42, "c"), (0.36, 0.90, "c")]), SKIN, 0.040)
    H = hands or {}
    for s in (-1, 1):
        S_ = (s * 0.66, 1.30); E = H.get(s, (s * 0.95, 2.55)); K = ((S_[0] + E[0]) / 2 + s * 0.34, (S_[1] + E[1]) / 2 + 0.22); limb(a, [S_, K, E], 0.155); a.shape(capsule(S_[0], S_[1], S_[0] + (K[0] - S_[0]) * 0.75, S_[1] + (K[1] - S_[1]) * 0.75, 0.25, 0.23), c, 0.050, shade=d, sa=0.5); rig.fist(a, E[0], E[1], math.degrees(math.atan2(E[1] - K[1], E[0] - K[0])), s, 0.95)
    with a.at(0, 0.6, tilt):
        with a.at(0.10 * turn, -0.6):
            C.face(a, kind, 0.0, t, look=1.6 * turn, m=m, blink=0.0)
            if shock > 0:
                for s in (-1, 1): rig.eye_wide(a, s * 0.36 + 0.06 * turn, -0.10, 0.27 * shock + 0.05, 0.085, turn, 0)
            if hearts > 0:
                for s in (-1, 1):
                    with a.at(s * 0.37 + 0.10 * turn, -0.10, 0, hearts, hearts): q = heart_path(0.34); a.shape(q, "#f0303c", 0.050, shade="#8f0c1c", sa=0.5, sdx=0.05, sdy=0.05, sblur=0.05, lite="#ffb0b0", la=0.9)
            if hat > 0:
                with a.at(0, -0.62 - 1.2 * (hat - 1), 8 * (hat - 1)): straw_hat(a)


# ------------------------------------------------------------------ poodle
PK, PKD, PKL, PKS = "#f9a6c8", "#b04a7c", "#ffe3f0", "#ffd3e4"


def curls(cx, cy, rx, ry, n, r, seed=0, t=0.0, puff=0.0):
    """Cloud of curls as one outline."""
    import random
    q = random.Random(seed); P = [oval(cx, cy, rx, ry)]
    for i in range(n):
        b = 2 * math.pi * i / n; w = 1 + 0.05 * math.sin(6 * t + 2.4 * i) * puff; P.append(oval(cx + rx * math.cos(b) * w, cy + ry * math.sin(b) * w, r * q.uniform(0.86, 1.14)))
    return union(P)


def fur(a, p, w=0.062, seed=0, dots=None):
    a.shape(p, PK, w, shade=PKD, sa=0.62, sdx=0.14, sdy=0.13, sblur=0.11, lite=PKL, la=0.85)
    for x, y, r in dots or ():
        a.line([(x - r, y + 0.2 * r), (x - 0.3 * r, y - 0.8 * r), (x + 0.7 * r, y - 0.3 * r), (x + 0.3 * r, y + 0.5 * r)], 0.034, PKD, 0.75, taper=(0.3, 0.4))


def _snout(a, m, v, t, look=0.0, eye="drop", lid=0.2, bow=True, glasses=False, squash=0.0):
    """Face of the poodle, seen from the front; muzzle below, eyes above."""
    mz = smooth([(-0.52, 0.16), (-0.30, -0.12), (0, -0.20), (0.30, -0.12), (0.52, 0.16), (0.46, 0.52), (0, 0.68), (-0.46, 0.52)]); a.shape(mz, PKS, 0.052, shade="#d98bb0", sa=0.55, sdx=0.08, sdy=0.09, sblur=0.07, lite="#ffffff", la=0.6)
    if m == "yum": a.fill(smooth([(-0.16, 0.44), (0.0, 0.36), (0.18, 0.44), (0.14, 0.74), (0.0, 0.84), (-0.12, 0.74)]), "#f0606a"); a.ink(smooth([(-0.16, 0.44), (0.0, 0.36), (0.18, 0.44), (0.14, 0.74), (0.0, 0.84), (-0.12, 0.74)]), 0.040)
    if m == "sad": a.line([(-0.24, 0.52), (0.0, 0.40), (0.24, 0.52)], 0.050, taper=(0.3, 0.3))
    elif m == "o": o = oval(0, 0.44, 0.15 + 0.08 * v, 0.17 + 0.10 * v); a.fill(o, "#4a1226"); a.ink(o, 0.044)
    elif m == "chew": a.line([(-0.26, 0.42 + 0.05 * math.sin(14 * t)), (0.0, 0.50), (0.28, 0.40 - 0.05 * math.sin(14 * t))], 0.050, taper=(0.3, 0.3))
    else: a.line([(-0.30, 0.34), (-0.16, 0.46), (0.0, 0.34), (0.16, 0.46), (0.30, 0.34)], 0.050, taper=(0.3, 0.3))
    a.shape(smooth([(-0.19, -0.04), (0, -0.10), (0.19, -0.04), (0.10, 0.12), (0, 0.16), (-0.10, 0.12)]), "#2a1a26", 0.040, lite="#a08aa0", la=0.9)
    for s in (-1, 1):
        x, y = s * 0.36, -0.36
        if eye == "happy": a.line([(x - 0.17, y + 0.05), (x, y - 0.12), (x + 0.17, y + 0.05)], 0.066, taper=(0.15, 0.15))
        elif eye == "shut": a.line([(x - 0.17, y - 0.02), (x, y + 0.06), (x + 0.17, y - 0.02)], 0.060, taper=(0.2, 0.2))
        elif eye == "wide": rig.eye_wide(a, x, y, 0.24, 0.075, look, 0)
        else: rig.eye(a, x + 0.06 * look, y, 0.105, 0.165, lid=lid, tilt=3 * -s, skin=PK, low=0, w=0.055, ext=1.7)
        for q in (0, 1): a.line([(x + s * 0.14, y - 0.10 + 0.08 * q), (x + s * 0.30, y - 0.22 + 0.10 * q)], 0.040, taper=(0, 0.6))
    if glasses:
        for s in (-1, 1): a.shape(smooth([(s * 0.08, -0.52, "c"), (s * 0.66, -0.58, "c"), (s * 0.70, -0.30), (s * 0.44, -0.14), (s * 0.14, -0.22)]), "#241a30", 0.046, lite="#8fa0ff", la=0.9)
        a.line([(-0.10, -0.46), (0.10, -0.46)], 0.06, taper=None)


def bow(a, x, y, s=1.0, c="#3fb6e8", d="#14607f"):
    with a.at(x, y, -8, s, s):
        for q in (-1, 1): a.shape(smooth([(0, 0, "c"), (q * 0.42, -0.30), (q * 0.50, 0.04), (q * 0.40, 0.28)]), c, 0.046, shade=d, sa=0.6, sdx=0.05, sdy=0.05, sblur=0.04, lite="#d8f6ff", la=0.7)
        a.shape(oval(0, 0, 0.12, 0.13), c, 0.040, shade=d)


def poodle(a, look="car", t=0.0, m="smile", v=0.0, eye="drop", ears=0.0, paws=None, lk=0.0, tilt=0.0, napkin=False, glasses=False, puff=1.0, lid=0.2):
    """The one customer.  look = wet | fluffy | car (upper body only).  Head middle at the origin, feet at y = 4.2.  ears: -1 pulled down by the air, 1 flying up."""
    if look == "wet":
        for s in (-1, 1):                                                                  # hind legs folded, front legs straight
            a.shape(smooth([(s * 0.35, 2.7), (s * 0.95, 2.9), (s * 1.10, 3.6), (s * 0.95, 4.10, "c"), (s * 0.40, 4.10, "c")]), PK, 0.056, shade=PKD, sa=0.6); a.shape(capsule(s * 0.26, 2.0, s * 0.30, 3.95, 0.17, 0.15), PK, 0.054, shade=PKD, sa=0.55); a.shape(oval(s * 0.32, 4.05, 0.26, 0.15), PKS, 0.050)
        a.shape(smooth([(-0.42, 0.90), (0.42, 0.90), (0.60, 1.7), (0.66, 2.8), (0.40, 3.3), (-0.40, 3.3), (-0.66, 2.8), (-0.60, 1.7)]), PK, 0.060, shade=PKD, sa=0.65, sdx=0.14, sdy=0.10, sblur=0.10)
        for i, (x, y, L) in enumerate(((-0.52, 1.5, 0.9), (0.50, 1.6, 0.8), (-0.60, 2.3, 0.9), (0.60, 2.4, 0.9), (-0.2, 2.6, 0.9), (0.22, 2.7, 0.8), (0.0, 1.5, 1.0))): a.shape(smooth([(x - 0.15, y, "c"), (x + 0.15, y, "c"), (x + 0.10, y + L * 0.6), (x + 0.02 + 0.03 * math.sin(4 * t + i), y + L, "c"), (x - 0.10, y + L * 0.6)]), PK, 0.040, shade=PKD, sa=0.5)
        with a.at(0, 0.4, tilt):
            with a.at(0, -0.4):
                for s in (-1, 1): w = 0.05 * math.sin(3 * t + s); a.shape(smooth([(s * 0.55, -0.55), (s * 1.02, -0.35), (s * 1.16 + w, 0.6), (s * 1.12 + w, 1.55), (s * 0.94 + w, 1.95, "c"), (s * 0.80, 1.3), (s * 0.62, 0.4)]), PK, 0.056, shade=PKD, sa=0.6)
                a.shape(smooth([(0, -0.92), (0.55, -0.80), (0.82, -0.25), (0.72, 0.35), (0, 0.80), (-0.72, 0.35), (-0.82, -0.25), (-0.55, -0.80)]), PK, 0.060, shade=PKD, sa=0.6, sdx=0.14, sdy=0.12, sblur=0.10); _snout(a, "sad", v, t, lk, "drop", 0.42)
                for i, (x, L, b) in enumerate(((-0.70, 1.15, -0.25), (-0.44, 0.52, -0.05), (-0.12, 1.05, 0.02), (0.16, 0.95, -0.04), (0.44, 0.50, 0.05), (0.70, 1.15, 0.25))): a.shape(smooth([(x - 0.17, -0.86, "c"), (x + 0.17, -0.86, "c"), (x + b * 0.6 + 0.12, -0.86 + L * 0.6), (x + b + 0.03 * math.sin(4 * t + i), -0.86 + L, "c"), (x + b * 0.6 - 0.12, -0.86 + L * 0.6)]), PK, 0.040, shade=PKD, sa=0.5, lite=PKL, la=0.7)
        for i in range(7):                                                                 # drops
            u = (t * 1.5 + i * 0.37) % 1.0; x = (-1.1, -0.75, -0.4, 0.05, 0.45, 0.8, 1.12)[i]; y = 1.0 + (0.5, 1.9, 2.3, 2.6, 2.4, 1.8, 0.7)[i] + 2.2 * u * u
            if y < 4.1: a.shape(smooth([(x, y - 0.16, "c"), (x + 0.07, y), (x, y + 0.08), (x - 0.07, y)]), "#8fdcff", 0.028, lite="#ffffff", la=0.9)
        return
    if look == "fluffy":
        P_ = 1.0 * puff
        for s in (-1, 1): a.shape(capsule(s * 0.55, 3.2, s * 0.58, 4.0, 0.17, 0.15), PKS, 0.050, shade="#d98bb0"); a.shape(oval(s * 0.62, 4.06, 0.30, 0.16), PKS, 0.050)
        fur(a, curls(0, 1.35, 2.05 * P_, 1.95 * P_, 17, 0.46 * P_, 4, t, 1.0), 0.066, dots=[(-1.45, 0.6, 0.22), (1.50, 0.9, 0.22), (-1.2, 2.3, 0.24), (1.15, 2.5, 0.24), (-0.3, 2.9, 0.2), (0.5, -0.2, 0.2), (-0.9, -0.1, 0.2), (1.75, 1.8, 0.18), (-1.8, 1.6, 0.18)])
        with a.at(0, 1.15, tilt):
            _snout(a, m, v, t, lk, eye, lid); bow(a, 0.0, -1.32, 1.15)
        return
    # in the car: shoulders, collar, ears with balls of curls
    a.shape(capsule(0, 0.4, 0, 1.7, 0.34, 0.42), PK, 0.056, shade=PKD, sa=0.6); fur(a, curls(0, 2.0, 0.78, 0.80, 11, 0.26, 7, t, 0.4), 0.058, dots=[(-0.4, 1.9, 0.16), (0.42, 2.2, 0.16)])
    for s in (-1, 1):
        if paws and s in paws: E = paws[s]; a.shape(capsule(s * 0.62, 1.7, E[0], E[1], 0.20, 0.17), PK, 0.052, shade=PKD, sa=0.55); a.shape(oval(E[0], E[1], 0.24, 0.21), PKS, 0.050)
    a.shape(smooth([(-0.52, 0.98), (0, 1.16), (0.52, 0.98), (0.50, 1.20), (0, 1.40), (-0.50, 1.20)]), "#d62f38", 0.046); a.shape(oval(0, 1.42, 0.15), "#ffcf4a", 0.040, shade="#a3650c", lite="#fff4c0", la=0.8)
    if napkin: a.shape(smooth([(-0.60, 1.05, "c"), (0.60, 1.05, "c"), (0.62, 1.7), (0.05, 2.55, "c"), (-0.62, 1.7)]), "#ffffff", 0.050, shade="#9aa6cc", sa=0.5, sdx=0.10, sdy=0.08, sblur=0.08); [a.line([(-0.55 + 0.22 * i, 1.10), (-0.5 + 0.2 * i, 1.95 - 0.12 * abs(i - 2.4))], 0.05, "#e2483a", 0.8, taper=None) for i in range(6)]
    with a.at(0, 0.7, tilt):
        with a.at(0, -0.7):
            for s in (-1, 1):
                e = max(-1.0, min(1.0, ears)); w = 0.05 * math.sin(11 * t + 2 * s); b = math.radians(80 - 105 * max(0, e)) if e >= 0 else math.radians(80 + 6 * -e); L = 1.15 + 0.45 * max(0, -e); x0, y0 = s * 0.66, -0.35; x1, y1 = x0 + s * L * math.cos(b) + w, y0 + L * math.sin(b); a.shape(capsule(x0, y0, x1, y1, 0.26, 0.22), PK, 0.054, shade=PKD, sa=0.6); fur(a, curls(x1, y1 + 0.1, 0.30, 0.34 + 0.15 * max(0, -e), 8, 0.19, 11 + s, t, 0.6), 0.054, dots=[(x1, y1 + 0.1, 0.14)])
            a.shape(smooth([(0, -0.92), (0.55, -0.80), (0.82, -0.25), (0.72, 0.35), (0, 0.80), (-0.72, 0.35), (-0.82, -0.25), (-0.55, -0.80)]), PK, 0.060, shade=PKD, sa=0.6, sdx=0.14, sdy=0.12, sblur=0.10, lite=PKL, la=0.7); _snout(a, m, v, t, lk, eye, lid, glasses=glasses)
            k = 1 - 0.42 * max(0, -ears); fur(a, curls(0, -1.28 * k - 0.02, 0.62 + 0.18 * max(0, -ears), 0.52 * k, 11, 0.27, 3, t, 0.6), 0.058, dots=[(-0.25, -1.3 * k, 0.18), (0.3, -1.15 * k, 0.16)]); bow(a, 0.62, -0.92, 0.62)


def fork_leaf(a, rot=-60.0, L=1.5):
    """Fork with one leaf of salad on it, handle at the origin."""
    with a.at(0, 0, rot):
        a.line([(-0.35, 0), (L * 0.72, 0)], 0.17, INK, taper=None); a.line([(-0.33, 0), (L * 0.72, 0)], 0.095, "#d8e2ee", taper=None)
        a.shape(smooth([(L * 0.66, -0.10, "c"), (L * 0.82, -0.17), (L * 1.20, -0.15, "c"), (L * 1.20, 0.15, "c"), (L * 0.82, 0.17), (L * 0.66, 0.10, "c")]), "#e8eef6", 0.040, shade="#8d9bad")
        with a.at(L * 1.10, 0, 60): a.shape(smooth([(0.10, 0.42, "c"), (-0.42, 0.18), (-0.36, -0.10), (-0.56, -0.38), (-0.20, -0.62), (0.05, -0.92), (0.34, -0.60), (0.62, -0.34), (0.42, -0.06), (0.46, 0.20)]), "#8ccc3a", 0.052, shade="#3d7a14", sa=0.55, sdx=0.08, sdy=0.07, sblur=0.06, lite="#e4ff9a", la=0.8); a.line([(0.08, 0.38), (0.04, -0.2), (0.05, -0.72)], 0.040, "#e8ffc0", taper=(0, 0.5)); [a.line([(0.04, y), (0.04 + s * 0.26, y - 0.18)], 0.026, "#e8ffc0", taper=(0, 0.5)) for y in (0.12, -0.18, -0.42) for s in (-1, 1)]


# ------------------------------------------------------------------ seagull
def gull(a, t=0.0, hair=0.0, eye=0.3, wing=0.0, m=0.0, squash=0.0):
    """Seagull standing on a post, looks to the left; feet at (0, 1).  hair 0..1 = the mayor's hair has landed."""
    for x in (-0.12, 0.14): a.line([(x, 0.50), (x, 0.92)], 0.085, taper=None); a.line([(x, 0.50), (x, 0.92)], 0.046, "#ff9a2e", taper=None); a.shape(smooth([(x + 0.06, 0.88, "c"), (x - 0.30, 0.98, "c"), (x - 0.10, 1.03), (x + 0.12, 1.0, "c")]), "#ff9a2e", 0.036)
    a.shape(smooth([(0.60, 0.10), (1.42, 0.42, "c"), (1.30, 0.58, "c"), (0.56, 0.48)]), "#3a3f52", 0.050)
    b = smooth([(-0.44, -0.30), (0.10, -0.42), (0.72, -0.10), (1.02, 0.34), (0.55, 0.62), (-0.10, 0.66), (-0.56, 0.36), (-0.62, -0.02)]); a.shape(b, "#ffffff", 0.062, shade="#8fa0c8", sa=0.55, sdx=0.10, sdy=0.11, sblur=0.09)
    if wing > 0:
        for s, c in ((0.18, "#98a6c4"), (0.0, "#b6c2da")):
            u = wing * (0.8 + 0.25 * math.sin(19 * t)); a.shape(smooth([(-0.05 + s, -0.18), (0.30 + s, -0.75 * u - 0.2), (0.95 + s, -1.55 * u), (1.55 + s, -1.75 * u, "c"), (1.25 + s, -1.0 * u), (0.75 + s, 0.05)]), c, 0.056, shade="#5a688c", sa=0.5)
    else: a.shape(smooth([(-0.10, -0.12), (0.52, -0.14), (1.10, 0.24), (1.34, 0.46, "c"), (0.62, 0.42), (0.06, 0.28)]), "#b6c2da", 0.054, shade="#5a688c", sa=0.55, sdx=0.07, sdy=0.07, sblur=0.06)
    with a.at(0, 0, 0, 1, 1 - 0.12 * squash):
        n = smooth([(-0.66, -0.06), (-0.62, -0.55), (-0.86, -0.88), (-0.66, -1.32), (-0.20, -1.40), (0.10, -1.08), (0.06, -0.62), (0.06, -0.22), (-0.24, 0.10)]); a.shape(n, "#ffffff", 0.060, shade="#8fa0c8", sa=0.5, sdx=0.10, sdy=0.06, sblur=0.08)
        a.shape(smooth([(-0.80, -1.02, "c"), (-1.30, -0.98), (-1.62, -0.82), (-1.58, -0.62, "c"), (-1.36, -0.74), (-0.78, -0.70, "c")]), "#ffb02e", 0.052, shade="#c25c08", sa=0.5, sdx=0.02, sdy=0.06, sblur=0.04, lite="#fff0a8", la=0.8); a.line([(-0.78, -0.82), (-1.20, -0.80 + 0.03 * m), (-1.48, -0.72)], 0.032)
        if m > 0: a.shape(smooth([(-0.80, -0.74, "c"), (-1.30, -0.64 + 0.18 * m), (-1.22, -0.56 + 0.20 * m), (-0.76, -0.58, "c")]), "#ffb02e", 0.044)
        o = oval(-0.46, -1.04, 0.17, 0.19); a.fill(o, "#ffffff"); a.ink(o, 0.044); a.fill(oval(-0.52, -1.03, 0.080), INK); a.fill(oval(-0.545, -1.065, 0.026), "#ffffff")
        if eye > 0: a.shape(op_and(o, poly([(-0.8, -1.4), (0, -1.4), (0, -1.23 + 0.36 * eye), (-0.8, -1.23 + 0.36 * eye)])), "#dfe6f4", 0.036)
        if hair > 0:
            with a.at(-0.30, -1.02 - 1.2 * (1 - hair), 10 * (1 - hair), 0.62, 0.62): wig(a, "brown", t, 0.4 * (1 - hair))


def gull_fly(a, t=0.0, hair=True):
    """Seagull gliding to the left with its new hair."""
    fl = math.sin(9 * t)
    a.shape(smooth([(0.10, -0.05), (0.40, -0.70 - 0.5 * fl), (1.20, -1.30 - 0.9 * fl), (1.75, -1.25 - 1.2 * fl, "c"), (1.20, -0.55 - 0.3 * fl), (0.75, 0.05)]), "#98a6c4", 0.056, shade="#5a688c", sa=0.5)
    b = smooth([(-0.80, -0.30), (-0.20, -0.36), (0.80, -0.12), (1.55, 0.10, "c"), (1.45, 0.30, "c"), (0.60, 0.36), (-0.30, 0.32), (-0.85, 0.05)]); a.shape(b, "#ffffff", 0.060, shade="#8fa0c8", sa=0.55, sdx=0.10, sdy=0.10, sblur=0.08)
    a.shape(smooth([(-0.30, -0.08), (-0.55, -0.80 - 0.5 * fl), (-0.10, -1.50 - 1.0 * fl), (0.35, -1.75 - 1.2 * fl, "c"), (0.38, -0.85 - 0.4 * fl), (0.45, 0.02)]), "#b6c2da", 0.058, shade="#5a688c", sa=0.55)
    with a.at(-1.10, -0.35):
        h = oval(0, 0, 0.48, 0.44); a.shape(h, "#ffffff", 0.058, shade="#8fa0c8", sa=0.5, sdx=0.08, sdy=0.08, sblur=0.06); a.shape(smooth([(-0.38, -0.12, "c"), (-0.95, -0.02), (-1.15, 0.16, "c"), (-0.90, 0.16), (-0.36, 0.20, "c")]), "#ffb02e", 0.050, shade="#c25c08", sa=0.5)
        a.fill(oval(-0.16, -0.06, 0.09, 0.11), INK); a.fill(oval(-0.19, -0.10, 0.03), "#ffffff")
        if hair:
            with a.at(0.06, -0.02, 6, 0.56, 0.56): wig(a, "brown", t, 0.25)


# ------------------------------------------------------------------ screws on a diet
def screw(a, t=0.0, run=None, fat=0.0, m="grit", col_="steel", sweat_=0.0, arms=None, eye="drop", lid=0.2, faint=0.0, band="#e2483a"):
    """A small screw with a face: wide head on top, threaded body, stick arms and legs.  Feet at y = 3.0, head middle at the origin."""
    C = dict(steel=("#c4d0de", "#5a6a80", "#ffffff"), brass=("#f0c050", "#8f5c0c", "#fff4c0"), copper=("#f09a62", "#8a3c14", "#ffe0c4"))[col_]; W_ = 0.52 + 0.62 * fat
    ph = run if run is not None else 0.0
    for s in (-1, 1):
        if run is None: f_ = (s * (0.34 + 0.3 * fat), 2.90); k = (s * (0.36 + 0.34 * fat), 2.55)
        else: b = 2 * math.pi * ph + (0 if s < 0 else math.pi); f_ = (0.62 * math.cos(b), 2.88 - 0.42 * max(0, math.sin(b))); k = (0.34 + 0.28 * math.cos(b), 2.48 - 0.12 * max(0, math.sin(b)))
        limb(a, [(s * 0.20, 2.10), k, f_], 0.115); a.shape(smooth([(f_[0] - 0.16, f_[1] + 0.12, "c"), (f_[0] - 0.16, f_[1] - 0.10), (f_[0] + 0.10, f_[1] - 0.12), (f_[0] + 0.38, f_[1] + 0.04), (f_[0] + 0.38, f_[1] + 0.12, "c")]), "#ffffff", 0.046, shade="#8fa0c8"); a.line([(f_[0] - 0.10, f_[1] + 0.02), (f_[0] + 0.20, f_[1] + 0.0)], 0.05, band, taper=None)
    n = 5; L, R = [], []
    for i in range(n):                                                                     # the thread
        y0 = 0.62 + 1.66 * i / n; q = 1.66 / n; g = 1 - 0.10 * i / n; b = math.sin(math.pi * (i + 0.7) / (n + 0.2)) * 0.34 * fat
        R += [((W_ - 0.10) * g + b, y0 + 0.02), (W_ * g + 0.10 + b, y0 + q * 0.55)]; L += [(-(W_ - 0.10) * g - b, y0 + 0.02), (-W_ * g - 0.10 - b, y0 + q * 0.55)]
    bd = smooth([(-W_ * 0.8, 0.5, "c"), (W_ * 0.8, 0.5, "c")] + R + [(0.26 + 0.3 * fat, 2.32), (-0.26 - 0.3 * fat, 2.32)] + L[::-1]); a.shape(bd, C[0], 0.058, shade=C[1], sa=0.65, sdx=0.14, sdy=0.05, sblur=0.08, lite=C[2], la=0.9)
    with a.clip(bd):
        for i in range(n + 1): y = 0.66 + 1.66 * i / n; a.line([(-1.4, y + 0.10), (0, y + 0.02), (1.4, y - 0.14)], 0.052, C[1], 0.9, taper=None)
    for s in (-1, 1):
        E = (arms or {}).get(s)
        if E is None: E = (s * (W_ + 0.42), 1.62) if run is None else (0.62 * math.cos(2 * math.pi * ph + (math.pi if s < 0 else 0)) + 0.05, 1.30 - 0.20 * math.sin(2 * math.pi * ph + (math.pi if s < 0 else 0)))
        S_ = (s * (W_ - 0.06), 0.98); K = ((S_[0] + E[0]) / 2 + s * 0.16, max(S_[1], E[1]) + 0.18) if E[1] > 0.6 else ((S_[0] + E[0]) / 2 + s * 0.22, (S_[1] + E[1]) / 2 + 0.05); limb(a, [S_, K, E], 0.105); a.shape(oval(E[0], E[1], 0.17, 0.16), "#ffffff", 0.046, shade="#a99fc0")
    h = smooth([(-1.02, 0.62, "c"), (-1.06, 0.20), (-0.88, -0.46), (-0.34, -0.78), (0.34, -0.78), (0.88, -0.46), (1.06, 0.20), (1.02, 0.62, "c")]); h = op_sub(h, rrect(-0.15, -1.0, 0.30, 0.42, 0.02)); a.shape(h, C[0], 0.064, shade=C[1], sa=0.6, sdx=0.16, sdy=0.12, sblur=0.10, lite=C[2], la=0.95)
    if band:
        b_ = op_and(h, poly([(-1.2, -0.36), (1.2, -0.36), (1.2, -0.12), (-1.2, -0.12)])); a.shape(b_, band, 0.046, shade="#7d1712")
    for s in (-1, 1):
        x, y = s * 0.36, 0.12
        if faint > 0: a.line([(x - 0.11, y - 0.10), (x + 0.11, y + 0.10)], 0.056, taper=None); a.line([(x + 0.11, y - 0.10), (x - 0.11, y + 0.10)], 0.056, taper=None)
        elif eye == "wide": rig.eye_wide(a, x, y, 0.23, 0.07, 0, 0)
        elif eye == "happy": a.line([(x - 0.15, y + 0.05), (x, y - 0.10), (x + 0.15, y + 0.05)], 0.058, taper=(0.15, 0.15))
        else: rig.eye(a, x, y, 0.10, 0.15, lid=lid, tilt=3 * -s, skin=C[0], low=0, w=0.052, ext=1.6)
    for s in (-1, 1): a.fill(oval(s * 0.70, 0.36, 0.15, 0.09), "#ff7a6a", 0.45, blur=0.04)
    mouth(a, m, 0.0, 0.42, 0.5 + 0.4 * math.sin(11 * t), 0.62, t); sweat(a, 0.86, -0.30, sweat_, 0.8)


# ------------------------------------------------------------------ the wind has a hand
def _glass(a, p, t, w=0.10, k=1.0):
    a.fill(p, "#bfeaff", 0.40 * k); a.inner(p, "#ffffff", 0.85 * k, -0.26, -0.20, 0.22); a.inner(p, "#3f9fe0", 0.60 * k, 0.24, 0.22, 0.20); a.ink(p, w * 1.6, "#2f86c8", 0.45 * k, bias=0); a.ink(p, w, "#ffffff", 0.98 * k, bias=0)


def _swirl(a, x, y, r, t, k=1.0, d=1):
    P = [(x + r * (1 - i / 26) * math.cos(d * (i * 0.42 + 5 * t)), y + r * (1 - i / 26) * math.sin(d * (i * 0.42 + 5 * t))) for i in range(22)]; a.line(P, 0.070, "#ffffff", 0.85 * k, taper=(0.4, 0.4))


def wind_grip(a, t=0.0, press=0.0, k=1.0):
    """Hand of air that holds the wing down: the fingers bend over the edge, the arm fades into the sky.  The wing's edge = y 0, about 7 wide."""
    ar = smooth([(-1.35, -2.2), (-1.65, -4.6), (-1.3, -8.6), (1.5, -8.6), (1.75, -4.6), (1.40, -2.2)])
    bk = smooth([(-2.35, -0.55), (-2.45, -1.75), (-1.55, -2.75), (0, -3.0), (1.65, -2.75), (2.45, -1.75), (2.35, -0.55), (0, -0.25)])
    th = capsule(-2.2, -1.5, -3.45, 0.10 + 0.15 * press, 0.50, 0.42); F_ = [capsule(x, -0.9, x * 1.10, 0.95 + 0.18 * press - 0.10 * abs(i - 1.5), 0.50, 0.44) for i, x in enumerate((-1.72, -0.58, 0.58, 1.72))]
    _glass(a, union([ar, bk, th] + F_), t, 0.115, k)
    for i, x in enumerate((-1.14, 0.0, 1.14)): a.line([(x, -0.95), (x * 1.06, 0.55)], 0.095, "#ffffff", 0.95 * k, taper=(0.5, 0.1))
    for i, x in enumerate((-1.72, -0.58, 0.58, 1.72)): a.shape(oval(x * 1.09, 0.92 + 0.18 * press - 0.10 * abs(i - 1.5), 0.24, 0.20), "#ffffff", 0.0); a.line([(x - 0.24, -0.75), (x, -0.88), (x + 0.24, -0.75)], 0.07, "#ffffff", 0.8 * k)
    _swirl(a, 0.1, -1.75, 0.85, t, k); _swirl(a, -0.2, -4.4, 0.95, t + .3, k, -1); _swirl(a, 0.3, -6.6, 0.8, t + .7, k)
    for s in (-1, 1): a.line([(s * 1.05, -8.2), (s * 1.25, -5.4), (s * 0.95, -3.4)], 0.08, "#ffffff", 0.6 * k, taper=(0.6, 0.4))


def wind_wave(a, t=0.0, k=1.0, rot=0.0):
    """The same hand, open, saying goodbye.  Wrist at the origin, fingers up."""
    with a.at(0, 0, rot):
        F_ = [capsule(x, -2.3, x * 1.75, y, 0.46, 0.40) for x, y in ((-1.25, -4.5), (-0.42, -5.1), (0.45, -5.0), (1.28, -4.3))]; p = union([smooth([(-0.9, 2.6), (-0.95, 0.4), (-1.75, -1.0), (-1.70, -2.4), (0, -2.9), (1.70, -2.4), (1.80, -1.0), (0.95, 0.4), (1.0, 2.6)]), capsule(-1.4, -0.9, -3.0, -2.35, 0.50, 0.40)] + F_)
        _glass(a, p, t, 0.115, k); _swirl(a, 0.0, -1.35, 0.95, t, k)


# ------------------------------------------------------------------ props
def disc(a, th=0.0):
    """The round piece he sawed out of the car (radius 1): white paint, bare metal edge, tooth marks."""
    with a.at(0, 0, th):
        o = oval(0, 0, 1.0); a.lin(o, (-0.7, -0.8), (0.7, 0.8), ["#ffffff", "#eef2f8", "#aab6c8"], [0, 0.5, 1]); a.ink(o, 0.18, "#8d9bad", bias=0)
        for i in range(30): b = 2 * math.pi * i / 30; a.line([(0.90 * math.cos(b), 0.90 * math.sin(b)), (1.02 * math.cos(b + 0.05), 1.02 * math.sin(b + 0.05))], 0.05, "#f7fbff", 0.9, taper=None)
        a.ink(o, 0.075); a.line([(-0.62, -0.30), (-0.30, -0.64), (0.10, -0.74)], 0.09, "#ffffff", taper=(0.4, 0.4))
        for x, y in ((-0.45, 0.42), (0.52, 0.30)): a.shape(oval(x, y, 0.07), "#8d9bad", 0.030)


def padsaw(a, L=2.3):
    """Hand saw for tight holes: handle at the origin, narrow blade along +x."""
    P = [(0.30, -0.16, "c"), (L, -0.03, "c"), (L, 0.05, "c")]; n = 17
    for i in range(n): x = L - (L - 0.40) * (i + 0.5) / n; w = 0.10 + 0.16 * (1 - (x - 0.3) / (L - 0.3)); P += [(x, w + 0.07, "c"), (x - (L - 0.40) / n * 0.5, w - 0.02, "c")]
    b = smooth(P + [(0.30, 0.22, "c")]); a.lin(b, (0, -0.2), (0, 0.3), ["#ffffff", "#c9d4e0", "#8d9bad"], [0, 0.5, 1]); a.ink(b, 0.046)
    h = op_sub(smooth([(-0.62, -0.40), (0.05, -0.36), (0.40, -0.26), (0.40, 0.26), (0.05, 0.42), (-0.58, 0.44), (-0.74, 0.0)]), oval(-0.24, 0.02, 0.24, 0.17)); a.shape(h, "#e2683a", 0.056, shade="#7d2410", sa=0.6, sdx=0.06, sdy=0.06, sblur=0.05, lite="#ffc49a", la=0.8)


def trousers(a, t=0.0):
    """Brown trousers on their own way."""
    w = 0.16 * math.sin(16 * t); p = smooth([(-0.72, -0.10, "c"), (0.72, -0.10, "c"), (0.92 + w, 1.0), (1.05 + 1.6 * w, 1.95, "c"), (0.52 + 1.5 * w, 2.05, "c"), (0.10, 0.62), (-0.30 + w, 2.05, "c"), (-0.88 + 1.4 * w, 1.95, "c"), (-0.85, 1.0)]); a.shape(p, "#6b5a72", 0.060, shade="#2f2438", sa=0.6, sdx=0.10, sdy=0.08, sblur=0.08, lite="#b9a4c4", la=0.6)
    a.shape(rrect(-0.74, -0.26, 1.48, 0.24, 0.05), "#4a2f1c", 0.046); a.shape(rrect(-0.15, -0.30, 0.30, 0.32, 0.05), "#ffcf4a", 0.040)
    for s in (-1, 1): a.line([(s * 0.5, -0.20), (s * 0.62 + w, -0.95), (s * 0.35 + 2 * w, -1.5)], 0.13, taper=None); a.line([(s * 0.5, -0.20), (s * 0.62 + w, -0.95), (s * 0.35 + 2 * w, -1.5)], 0.07, "#d62f38", taper=None)


def heart_path(r): return smooth([(0, r, "c"), (-r, -0.05 * r), (-0.55 * r, -0.75 * r), (0, -0.30 * r, "c"), (0.55 * r, -0.75 * r), (r, -0.05 * r)])


def straw_hat(a):
    """Boater with a red ribbon, brim middle at the origin."""
    b = smooth([(-1.55, 0.0), (-0.9, -0.22), (0.9, -0.22), (1.55, 0.0), (0.9, 0.22), (-0.9, 0.22)]); a.shape(b, "#ffdf8f", 0.056, shade="#b5782a", sa=0.55, sdx=0.05, sdy=0.09, sblur=0.06); c = smooth([(-0.80, -0.08, "c"), (-0.76, -0.72, "c"), (0.0, -0.84), (0.76, -0.72, "c"), (0.80, -0.08, "c"), (0, 0.06)]); a.shape(c, "#ffe7a8", 0.056, shade="#b5782a", sa=0.55, sdx=0.12, sdy=0.05, sblur=0.08)
    r_ = smooth([(-0.80, -0.08, "c"), (-0.785, -0.36, "c"), (0, -0.24), (0.785, -0.36, "c"), (0.80, -0.08, "c"), (0, 0.06)]); a.shape(r_, "#d62f38", 0.044)


def heart(a, x, y, r, c="#e2303c"):
    a.fill(smooth([(x, y + r, "c"), (x - r, y - 0.05 * r), (x - 0.55 * r, y - 0.75 * r), (x, y - 0.30 * r, "c"), (x + 0.55 * r, y - 0.75 * r), (x + r, y - 0.05 * r)]), c)


def heart_shorts(a, p, hipx, hipy, ankle, w, bootfn):
    """Legs without trousers: wide white shorts full of hearts, bare shins, sock holders."""
    for s in (-1, 1):
        x = s * 0.36; a.shape(capsule(x, 3.7, x, 4.62, 0.135, 0.12), "#ffd9c4", 0.050, shade="#d8948c", sa=0.5); a.shape(rrect(x - 0.17, 4.28, 0.34, 0.40, 0.05), "#ffffff", 0.044); a.line([(x - 0.16, 4.36), (x + 0.16, 4.36)], 0.06, "#2f78c8", taper=None); bootfn(x, ankle, s)
    q = smooth([(-0.62, 3.0, "c"), (0.62, 3.0, "c"), (0.80, 4.00, "c"), (0.10, 4.04, "c"), (0.0, 3.66), (-0.10, 4.04, "c"), (-0.80, 4.00, "c")]); a.shape(q, "#ffffff", 0.056, shade="#9aa6cc", sa=0.5, sdx=0.10, sdy=0.06, sblur=0.07)
    with a.clip(q): [heart(a, x, y, 0.12) for x, y in ((-0.45, 3.30), (-0.10, 3.45), (0.30, 3.28), (-0.55, 3.75), (-0.25, 3.85), (0.32, 3.70), (0.62, 3.52), (0.58, 3.92))]


def flag(a, t=0.0, rot=-70.0, L=2.2, go="#2fa84a"):
    """Start flag on a stick, held at the origin."""
    with a.at(0, 0, rot):
        a.line([(-0.4, 0), (L, 0)], 0.15, taper=None); a.line([(-0.38, 0), (L - 0.03, 0)], 0.085, "#c98f4e", taper=None)
        q = lambda u, v: (L * 0.42 + L * 0.56 * u + 0.12 * v * math.sin(13 * t + 4 * v), 0.04 + 1.6 * v + 0.10 * math.sin(11 * t + 5 * v + 2 * u) * v)
        p = poly([q(i / 8, 0) for i in range(9)] + [q(1, i / 10) for i in range(11)] + [q(1 - i / 8, 1) for i in range(9)] + [q(0, 1 - i / 10) for i in range(11)]); a.fill(p, "#ffffff")
        with a.clip(p):
            for i in range(4):
                for j in range(5):
                    if (i + j) % 2: a.fill(poly([q(i / 4, j / 5), q((i + 1) / 4, j / 5), q((i + 1) / 4, (j + 1) / 5), q(i / 4, (j + 1) / 5)]), "#1c1a24")
        a.ink(p, 0.050)


def cup(a, full=1.0):
    """Paper cup of coffee, seen from the side, middle at the origin."""
    b = smooth([(-0.30, -0.36, "c"), (0.30, -0.36, "c"), (0.22, 0.36, "c"), (-0.22, 0.36, "c")]); a.shape(b, "#ffffff", 0.046, shade="#9aa6cc", sa=0.5, sdx=0.08, sdy=0.03, sblur=0.05); a.shape(smooth([(-0.28, -0.10, "c"), (0.28, -0.10, "c"), (0.245, 0.18, "c"), (-0.245, 0.18, "c")]), "#d98a3c", 0.036); a.shape(oval(0, -0.36, 0.31, 0.09), "#6b3a1a" if full > 0 else "#e8ecf6", 0.040)


rig.FOOT.update(mayor=4.68, barber=5.04)
rig.DRAW.update(mayor=mayor, barber=barber)
rig.BASE.update(mayor=dict(lid=0.36, mouth="smile"), barber=dict(lid=0.36, mouth="smile"))


if __name__ == "__main__":                                                                 # model sheet: python cast5.py out.jpg
    import cv2, numpy as np
    from ink import Art
    S = []
    T = [("mayor", lambda a: rig.painter("mayor", rig.pose("mayor", t=.2))(a), 4.68, 1.0), ("spaghetti", lambda a: rig.painter("mayor", rig.pose("mayor", hairdo="spaghetti", t=.3, mouth="frown", hl=(-.9, .9), sl="open"))(a), 4.68, 1.0), ("bald", lambda a: rig.painter("mayor", rig.pose("mayor", hairdo="bald", eyes="wide", mouth="o", open=1, hl=(-1.3, -.6), hr=(1.3, -.6), sl="open", sr="open"))(a), 4.68, 1.0), ("ginger", lambda a: rig.painter("mayor", rig.pose("mayor", hairdo="ginger", up=.7, eyes="wide", mouth="yell", open=.7))(a), 4.68, 1.0), ("barber", lambda a: rig.painter("barber", rig.pose("barber", hr=(1.6, .3), sr="open"))(a), 5.04, 1.0),
         ("wet", lambda a: poodle(a, "wet", .2), 4.2, 1.1), ("fluffy", lambda a: poodle(a, "fluffy", .2, eye="happy"), 4.2, 0.95), ("car", lambda a: poodle(a, "car", .2, m="chew", napkin=True, paws={1: (1.5, .9)}), 3.0, 1.2), ("down", lambda a: poodle(a, "car", .2, m="o", eye="wide", ears=-1), 3.0, 1.2), ("cool", lambda a: poodle(a, "car", .2, m="yum", glasses=True, ears=.8), 3.0, 1.2),
         ("gull", lambda a: gull(a, .1), 1.0, 2.0), ("gull hair", lambda a: gull(a, .1, hair=1.0), 1.0, 2.0), ("gull fly", lambda a: gull_fly(a, .1), 1.4, 1.7), ("screw", lambda a: screw(a, .1, run=.1, sweat_=.5), 3.0, 1.4), ("fat", lambda a: screw(a, .1, fat=1.0, col_="brass", eye="wide", m="worry"), 3.0, 1.4),
         ("faint", lambda a: screw(a, .1, faint=1, m="o"), 3.0, 1.4), ("disc", lambda a: disc(a), 1.2, 1.8), ("saw", lambda a: padsaw(a), 1.0, 1.4), ("guest", lambda a: guest(a, 1, .2, turn=1), 3.6, 1.1), ("guest2", lambda a: guest(a, 4, .2, shock=1, m="o"), 3.6, 1.1),
         ("grip", lambda a: wind_grip(a, .2), 2.2, 0.55), ("wave", lambda a: wind_wave(a, .2, rot=12), 2.6, 0.62), ("trousers", lambda a: trousers(a, .1), 2.2, 1.4), ("flag", lambda a: flag(a, .1), .6, 1.1), ("shorts", lambda a: rig.painter("beard", rig.pose("beard", legfn=heart_shorts))(a), 5.24, 0.9), ("fork", lambda a: fork_leaf(a), .8, 1.7), ("cup", lambda a: cup(a), .8, 1.8)]
    W_, H_, k = 300, 420, 58
    for n, fn, ft, sc in T:
        q = k * sc; a = Art(W_ / q, H_ / q, W_ / 2 / q, (H_ - 30) / q - ft, q, "#96b2c4"); fn(a); im = np.frombuffer(a.surf.makeImageSnapshot().tobytes(), np.uint8).reshape(H_, W_, 4)[..., :3].copy(); cv2.putText(im, n, (6, 18), 0, .55, (0, 0, 0), 1, cv2.LINE_AA); S.append(im)
    while len(S) % 9: S.append(np.zeros_like(S[0]))
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(S[i:i + 9]) for i in range(0, len(S), 9)]))
