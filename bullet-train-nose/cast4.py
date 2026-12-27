"""More drawings for the train film: riding legs, tools, grandma, crowd faces, the puppet, newspaper, fossil and mole."""
import math, sys
for q in ("art", "comp", "shots", "train"): sys.path.insert(0, "/home/claude/jet/" + q)
import skia
import rig
from ink import *
from rig import capsule, limb, layer, body_xf, eyes, mouth, brow, SKIN, SKIN_SH, GLOVE
import cast3 as C3

JP = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
_legs = rig.legs


def _legs2(a, p, hipx, hipy, footx, ankle, w, bootfn, **k):
    fn = p.get("legfn")
    if fn: return fn(a, p, hipx, hipy, ankle, w, bootfn)
    return _legs(a, p, hipx, hipy, footx, ankle, w, bootfn, **k)


rig.legs = _legs2


def bent(pts, only=None, turn=(0, 0)):
    """Legs with given knees and feet: pts = {-1: (knee, foot), 1: (knee, foot)} in head units."""
    def f(a, p, hipx, hipy, ankle, w, bootfn):
        for i, s in enumerate((-1, 1)):
            if s not in pts or (only and s != only): continue
            K, E = pts[s]; limb(a, [(s * hipx, hipy), K, (E[0], E[1] - 0.06)], w)
            with a.at(E[0], E[1], turn[i]):
                with a.at(-E[0], -E[1]): bootfn(E[0], E[1], s)
    return f


NOLEGS = lambda a, p, hipx, hipy, ankle, w, bootfn: None


def wrench(a, L=2.6, col="#d8402c"):
    """Big open spanner: jaw at the origin around the nut, handle along +x."""
    h = smooth([(0.30, -0.15), (0.9, -0.12), (L - 0.35, -0.17), (L, -0.20), (L + 0.17, 0.0), (L, 0.20), (L - 0.35, 0.17), (0.9, 0.12), (0.30, 0.15)])
    a.lin(h, (0, -0.2), (0, 0.2), ["#f2f6fb", "#b8c4d2", "#7f8da0"], [0, 0.5, 1]); a.ink(h, 0.060)
    g = smooth([(1.15, -0.165), (L - 0.05, -0.215), (L + 0.06, 0.0), (L - 0.05, 0.215), (1.15, 0.165)]); a.shape(g, col, 0.056, shade="#6d0f12", sa=0.6, sdx=0.02, sdy=0.09, sblur=0.05, lite="#ff9a80", la=0.8)
    j = op_sub(oval(0.02, 0, 0.44, 0.42), smooth([(-0.60, -0.17, "c"), (0.13, -0.17, "c"), (0.20, 0.0, "c"), (0.13, 0.17, "c"), (-0.60, 0.17, "c")]))
    a.lin(j, (-0.2, -0.4), (0.2, 0.4), ["#ffffff", "#c3cedb", "#8795a8"], [0, 0.45, 1]); a.ink(j, 0.062)


def cone_nose(a, x, y, L=0.95, r=0.15, rot=0.0):
    """Paper nose with a string, worn over the real one."""
    with a.at(x, y, rot):
        c = smooth([(0, -r, "c"), (L, 0.0, "c"), (0, r, "c"), (0.06, 0.0)]); a.shape(c, "#f4c987", 0.046, shade="#a8641f", sa=0.6, sdx=0.02, sdy=0.07, sblur=0.04, lite="#fff2cf", la=0.8)
        for k in (0.30, 0.55): a.line([(L * k, -r * (1 - k) * 0.96), (L * k + 0.03, 0), (L * k, r * (1 - k) * 0.96)], 0.020, "#9a5d22")


def head(a, skin=SKIN, r=1.0):
    h = oval(0, 0, r); a.rad(h, (-0.35 * r, -0.42 * r), 1.75 * r, ["#ffffff", skin, "#efe6e6"], [0, 0.45, 1]); a.inner(h, SKIN_SH, 0.55, 0.16 * r, 0.14 * r, 0.12 * r); a.ink(h, 0.066)


def face(a, kind=0, press=0.0, t=0.0, look=0.0, m=None, blink=0.0, nose=False):
    """A passenger's head. press squashes cheeks and mouth against the window."""
    HC = ("#2b2430", "#6b4a2e", "#8d8a99", "#3a2a22", "#b5542a", "#3b3a52")[kind % 6]
    with a.at(0, 0, 0, 1 + 0.10 * press, 1 - 0.05 * press):
        if kind % 6 == 1: a.shape(smooth([(-1.12, 0.35), (-1.18, -0.6), (-0.5, -1.22), (0.5, -1.22), (1.18, -0.6), (1.12, 0.35), (0.9, 0.75), (-0.9, 0.75)]), HC, 0.06)
        if kind % 6 == 4:
            for s in (-1, 1): a.shape(oval(s * 1.12, -0.35, 0.34, 0.40), HC, 0.06)
        head(a)
        if kind % 6 in (0, 3): a.shape(smooth([(-1.02, -0.18, "c"), (-0.96, -0.75), (-0.45, -1.12), (0.3, -1.14), (0.90, -0.78), (1.02, -0.18, "c"), (0.72, -0.56), (0.35, -0.42), (0.0, -0.62), (-0.36, -0.42), (-0.72, -0.58)]), HC, 0.056)
        elif kind % 6 == 1: a.shape(smooth([(-1.0, 0.05, "c"), (-0.95, -0.72), (-0.3, -1.12), (0.4, -1.10), (0.96, -0.70), (1.0, 0.05, "c"), (0.80, -0.36), (0.1, -0.60), (-0.62, -0.42)]), HC, 0.056)
        elif kind % 6 == 2:
            for s in (-1, 1): a.shape(smooth([(s * 0.99, 0.10, "c"), (s * 1.08, -0.35), (s * 0.80, -0.62), (s * 0.84, -0.22)]), HC, 0.05)
        elif kind % 6 == 4: a.shape(smooth([(-1.0, -0.12, "c"), (-0.90, -0.80), (-0.2, -1.13), (0.55, -1.05), (0.98, -0.40), (1.0, -0.12, "c"), (0.5, -0.62), (0.0, -0.50), (-0.52, -0.62)]), HC, 0.056)
        elif kind % 6 == 5: a.shape(smooth([(-1.06, -0.42, "c"), (-0.86, -1.0), (0, -1.32), (0.86, -1.0), (1.06, -0.42, "c"), (1.42, -0.34, "c"), (0.8, -0.44), (-0.4, -0.50)]), "#3f66b8", 0.056, shade="#1d2f66")
        for s in (-1, 1):
            if press > 0.4 and kind % 2: a.line([(s * 0.52, -0.10), (s * 0.36, -0.02), (s * 0.20, -0.10)], 0.062)
            else:
                k = 1 - blink; o = oval(s * 0.36 + 0.05 * look, -0.08, 0.10, 0.145 * max(0.12, k)); a.fill(o, INK); a.fill(oval(s * 0.36 + 0.05 * look + 0.03, -0.13, 0.034), "#ffffff", k)
        for s in (-1, 1): a.fill(oval(s * 0.62, 0.22, 0.20, 0.13), "#ff7a6a", 0.35 + 0.25 * press, blur=0.05)
        if press > 0:
            o = oval(0.0, 0.46, 0.26 + 0.10 * press, 0.19 + 0.04 * math.sin(7 * t + kind)); a.fill(o, "#7a2438"); a.fill(oval(0, 0.52, 0.17, 0.10), "#ee6a6f"); a.ink(o, 0.052); a.fill(oval(0, 0.14, 0.17, 0.12), "#ffd9cf"); a.ink(oval(0, 0.14, 0.17, 0.12), 0.040)
        else: mouth(a, m or ("smile", "grin", "smile", "talk", "grin", "smile")[kind % 6], 0.0, 0.42, 0.5 + 0.4 * math.sin(9 * t + kind), 0.9, t)
        if nose: cone_nose(a, 0.02, 0.16, 1.15, 0.17, -8)


def suitcase(a, w, h, col, dk, lt="#ffffff"):
    a.shape(rrect(-w * 0.18, -h / 2 - 0.20, w * 0.36, 0.26, 0.10), "#3a2f35", 0.045); a.shape(rrect(-w / 2, -h / 2, w, h, 0.12), col, 0.060, shade=dk, sa=0.6, sdx=0.10, sdy=0.10, sblur=0.07, lite=lt, la=0.35)
    for s in (-1, 1): a.fill(rrect(s * w * 0.30 - 0.045, -h / 2 + 0.03, 0.09, h - 0.06, 0.03), dk, 0.8); a.shape(rrect(s * w * 0.30 - 0.07, -0.06, 0.14, 0.12, 0.03), "#e9b949", 0.028)


def grandma(a, t=0.0, m="smile", v=0.0, look=0.0, blow=0.0, hands=None, shock=0.0, hat=1.0):
    """Tiny lady in a kimono with a cane. Feet at y = 4.05."""
    KI, KD, KL = "#8e5bc0", "#4a2475", "#c79bf0"
    for s in (-1, 1): limb(a, [(s * 0.30, 3.3), (s * 0.30, 3.6), (s * 0.30, 3.86)], 0.15); a.shape(rrect(s * 0.30 - 0.30, 3.84, 0.60, 0.20, 0.08), "#c23a34", 0.050)
    lean = 6 + 8 * blow
    with a.at(0, 3.5, lean):
        with a.at(0, -3.5):
            bd = smooth([(-0.55, 1.02), (0.55, 1.02), (0.98, 1.75), (1.02, 2.7), (0.84, 3.62, "c"), (-0.84, 3.62, "c"), (-1.02, 2.7), (-0.98, 1.75)]); a.shape(bd, KI, 0.064, shade=KD, sa=0.6, sdx=0.16, sdy=0.12, sblur=0.10, lite=KL, la=0.6)
            with a.clip(bd):
                for i, (x, y) in enumerate(((-0.55, 1.55), (0.62, 1.95), (-0.72, 3.05), (0.05, 3.25), (0.70, 3.10), (-0.2, 1.75))):
                    for q in range(5): b = 2 * math.pi * q / 5 + i; a.fill(oval(x + 0.11 * math.cos(b), y + 0.11 * math.sin(b), 0.075), "#ffd9ec")
                    a.fill(oval(x, y, 0.05), "#ffcf4a")
            a.shape(smooth([(-1.03, 2.12), (0, 2.22), (1.03, 2.12), (1.04, 2.62), (0, 2.72), (-1.04, 2.62)]), "#f2b63c", 0.056, shade="#a8660f", sa=0.5, sdx=0.08, sdy=0.08, sblur=0.05); a.line([(-1.0, 2.40), (0, 2.49), (1.0, 2.40)], 0.07, "#d23f3a", taper=None)
            for s in (-1, 1): a.line([(s * 0.42, 1.0), (0.02 * s, 1.62)], 0.13, "#ffffff", taper=None); a.line([(s * 0.30, 0.98), (0.0, 1.50)], 0.03, KD, taper=None)
            H = hands or {}
            for s in (-1, 1):
                E = H.get(s, (s * 1.05, 2.25)); sl = smooth([(s * 0.62, 1.25), (s * 0.98, 1.45), (E[0] + s * 0.10, E[1] - 0.10), (E[0] - s * 0.05, E[1] + 0.42), (s * 0.55, 2.0)]); a.shape(sl, KI, 0.056, shade=KD, sa=0.5, sdx=0.07, sdy=0.08, sblur=0.06, lite=KL, la=0.5); a.shape(oval(E[0] + s * 0.10, E[1] + 0.03, 0.20), "#ffffff", 0.05)
            with a.at(0, 0.62, -3 + 6 * blow):
                with a.at(0, -0.62):
                    a.shape(oval(-0.05 + 0.2 * blow, -1.18 - 0.02, 0.42, 0.36), "#d9d6e2", 0.060, shade="#8f8ba3"); a.line([(-0.55, -1.32), (0.45, -1.06)], 0.05, "#d23f3a", taper=None)
                    head(a)
                    a.shape(smooth([(-1.04, 0.02, "c"), (-0.98, -0.66), (-0.45, -1.08), (0.4, -1.08), (0.98, -0.66), (1.04, 0.02, "c"), (0.76, -0.44), (0.0, -0.74), (-0.76, -0.44)]), "#d9d6e2", 0.058, shade="#8f8ba3", sa=0.5)
                    for s in (-1, 1):
                        r = 0.27 + 0.05 * shock; g = oval(s * 0.38, 0.02, r); a.fill(g, "#e9f6ff", 0.85); a.fill(oval(s * 0.38 + 0.08 * look, 0.03, 0.085 + 0.01 * shock), INK); a.ink(g, 0.052, "#8a5a1e"); a.line([(s * 0.20, -0.38 - 0.10 * shock), (s * 0.55, -0.34 - 0.10 * shock)], 0.05, "#a9a5b8")
                    a.line([(-0.12, 0.0), (0.12, 0.0)], 0.045, "#8a5a1e", taper=None); a.fill(oval(-0.62, 0.36, 0.17, 0.11), "#ff7a6a", 0.4, blur=0.04); a.fill(oval(0.62, 0.36, 0.17, 0.11), "#ff7a6a", 0.4, blur=0.04)
                    mouth(a, m, 0.0, 0.52, v, 0.75, t)
                    for s in (-1, 1): a.line([(s * 0.78, 0.20), (s * 0.88, 0.26)], 0.024, "#b99aa8")


def saw(a, L=4.4):
    """Two-metre lumber saw, handle at the origin, blade along +x with big teeth below."""
    n = 26; P = [(0.35, -0.42, "c"), (L * 0.5, -0.60), (L, -0.30, "c"), (L, 0.05, "c")]
    for i in range(n): x = L - (L - 0.45) * (i + 0.5) / n; P += [(x, 0.42 - 0.10 * abs(x / L - 0.5), "c"), (x - (L - 0.45) / n * 0.5, 0.16, "c")]
    b = smooth(P + [(0.35, 0.30, "c")]); a.lin(b, (0, -0.6), (0, 0.45), ["#ffffff", "#c9d4e0", "#8d9bad"], [0, 0.5, 1]); a.ink(b, 0.055); a.line([(0.6, -0.30), (L * 0.5, -0.44), (L - 0.2, -0.20)], 0.03, "#ffffff", 0.9)
    h = op_sub(smooth([(-0.62, -0.46), (0.10, -0.52), (0.46, -0.40), (0.42, 0.34), (0.05, 0.50), (-0.60, 0.44), (-0.74, 0.0)]), oval(-0.24, 0.0, 0.25, 0.20)); a.shape(h, "#c8803a", 0.060, shade="#6b3a10", sa=0.6, sdx=0.08, sdy=0.08, sblur=0.05, lite="#ffd29a", la=0.7)
    for x, y in ((0.18, -0.24), (0.18, 0.18)): a.shape(oval(x, y, 0.05), "#f3d27a", 0.022)


def sandwich(a, cut=0.0):
    """Tall sandwich, about 1.7 wide, centred on the origin; cut opens it in the middle."""
    for s in (-1, 1):
        with a.at(s * 0.16 * cut, 0.02 * cut, s * 5 * cut):
            with a.clip(rrect(0 if s > 0 else -1.4, -1.2, 1.4, 2.4, 0.0)) if cut > 0 else a.at():
                for pts, c, dk in (([(-0.86, 0.40), (0.86, 0.40), (0.88, 0.62), (0.7, 0.74), (-0.7, 0.74), (-0.88, 0.62)], "#e9b36a", "#a8662a"), ([(-0.95, 0.28), (-0.5, 0.42), (0, 0.30), (0.5, 0.42), (0.95, 0.28), (0.8, 0.16), (-0.8, 0.16)], "#64b536", "#2c6a16"), ([(-0.84, 0.05), (0.84, 0.05), (0.84, 0.24), (-0.84, 0.24)], "#f7736a", "#a82c2c"), ([(-0.92, -0.08), (0.92, -0.08), (0.95, 0.06), (0.3, 0.10), (0.1, 0.26), (-0.1, 0.10), (-0.95, 0.06)], "#ffc93a", "#b87c0c"), ([(-0.88, -0.08), (-0.86, -0.42), (-0.45, -0.66), (0.45, -0.66), (0.86, -0.42), (0.88, -0.08)], "#f1c07a", "#ad6c2c")):
                    a.shape(smooth(pts), c, 0.055, shade=dk, sa=0.5, sdx=0.05, sdy=0.07, sblur=0.05)
        if cut <= 0: break


def puppet(a, L=0.6, t=0.0, k=1.0):
    """The boss's idea of him: a little wooden puppet with strings and a growing nose. Head at the origin, feet about y = 3.4."""
    W, WD, WL = "#eebc7a", "#8f5420", "#ffe9bf"
    for x, y in ((-1.05, 1.55), (1.05, 1.35), (0.0, -1.35)): a.line([(x, y), (x * 0.6, -4.6)], 0.030, "#6d5a4a", 0.9, taper=None)
    for s in (-1, 1):
        a.shape(capsule(s * 0.28, 2.20, s * 0.36, 2.78, 0.13), W, 0.050, shade=WD); a.shape(oval(s * 0.36, 2.80, 0.10), "#ffcf4a", 0.036); a.shape(capsule(s * 0.36, 2.84, s * 0.34, 3.24, 0.12), W, 0.050, shade=WD); a.shape(smooth([(s * 0.18, 3.20), (s * 0.72, 3.24), (s * 0.78, 3.46), (s * 0.16, 3.46)]), "#3a2f55", 0.050)
        w = 0.16 * math.sin(9 * t + s); a.shape(capsule(s * 0.50, 1.18, s * 0.86, 1.52 + w, 0.12), W, 0.050, shade=WD); a.shape(oval(s * 0.86, 1.52 + w, 0.095), "#ffcf4a", 0.034); a.shape(capsule(s * 0.86, 1.52 + w, s * 1.05, 1.30 + w, 0.11), W, 0.050, shade=WD); a.shape(oval(s * 1.08, 1.22 + w, 0.17), "#ffffff", 0.046)
    a.shape(smooth([(-0.50, 1.02), (0.50, 1.02), (0.58, 1.70), (0.52, 2.28), (-0.52, 2.28), (-0.58, 1.70)]), "#2f9e6a", 0.060, shade="#125036", sa=0.6, lite="#8df0c0", la=0.5)
    for y in (1.35, 1.70): a.shape(oval(0, y, 0.075), "#ffcf4a", 0.034)
    a.shape(smooth([(-0.55, 0.92), (0, 1.12), (0.55, 0.92), (0.42, 1.30), (0, 1.20), (-0.42, 1.30)]), "#e2483a", 0.050)
    h = oval(0, 0, 0.98, 1.0); a.rad(h, (-0.35, -0.42), 1.8, [WL, W, "#c98a48"], [0, 0.5, 1]); a.inner(h, WD, 0.45, 0.15, 0.13, 0.10)
    with a.clip(h):
        for q in (-0.62, -0.30, 0.35, 0.70): a.line([(q * 1.0 - 0.05, -1.0), (q * 1.25, 0.0), (q - 0.02, 1.0)], 0.022, WD, 0.35)
    a.ink(h, 0.066)
    a.shape(smooth([(-0.94, -0.42, "c"), (-0.62, -1.02), (0.02, -1.62), (0.42, -1.86, "c"), (0.62, -1.02), (0.94, -0.42, "c"), (0, -0.62)]), "#e2483a", 0.060, shade="#7d1712", sa=0.6, lite="#ffa58f", la=0.6); a.shape(oval(0.44, -1.86, 0.17), "#ffffff", 0.05)
    for s in (-1, 1): a.shape(oval(s * 0.36, -0.10, 0.20, 0.24), "#ffffff", 0.050); a.fill(oval(s * 0.36 + 0.05, -0.07, 0.10, 0.12), INK); a.fill(oval(s * 0.36 + 0.08, -0.12, 0.035), "#ffffff"); a.fill(oval(s * 0.62, 0.28, 0.16, 0.11), "#ff6a5a", 0.6, blur=0.03)
    a.line([(-0.42, 0.46), (0.0, 0.64), (0.42, 0.46)], 0.055)
    for s in (-1, 1): a.line([(s * 0.30, 0.58), (s * 0.30, 0.94)], 0.035, WD, taper=None)
    n = smooth([(0.02, 0.05, "c"), (L * 0.9, 0.02), (L + 0.1, 0.12), (L, 0.24), (0.02, 0.27, "c")]); a.shape(n, W, 0.056, shade=WD, sa=0.6, sdx=0.02, sdy=0.07, sblur=0.04, lite=WL, la=0.8)


def bubble(a, r, x=0.0, y=0.0):
    o = oval(x + r, y, r, r * 0.95); a.fill(o, "#ff8fc0", 0.88); a.inner(o, "#c23a7c", 0.55, 0.12 * r, 0.12 * r, 0.12 * r + 0.01); a.fill(oval(x + 0.62 * r, y - 0.42 * r, 0.20 * r, 0.13 * r, -30), "#ffffff", 0.95); a.ink(o, 0.052)


def mole(a, t=0.0):
    """Mole looking out of the wall of earth, ear muffs on. Origin = chin line."""
    b = smooth([(-0.9, 0.5), (-0.95, -0.4), (-0.4, -1.05), (0.4, -1.05), (0.95, -0.4), (0.9, 0.5)]); a.shape(b, "#5b4a55", 0.066, shade="#2a1f2c", sa=0.6, sdx=0.12, sdy=0.10, sblur=0.10, lite="#a08a98", la=0.5)
    a.shape(oval(0, 0.02, 0.44, 0.30), "#f0c9b8", 0.050); a.shape(oval(0, -0.16, 0.17, 0.13), "#f0808c", 0.044)
    for s in (-1, 1): a.line([(s * 0.52, -0.42), (s * 0.38, -0.34), (s * 0.24, -0.42)], 0.050); a.shape(oval(s * 1.02, -0.28, 0.24, 0.32), "#ffd34d", 0.056, shade="#a3650c")
    bnd = smooth([(-1.02, -0.5), (-0.7, -1.25), (0, -1.45), (0.7, -1.25), (1.02, -0.5)], closed=False); a.ink(bnd, 0.17, INK, bias=0); a.ink(bnd, 0.09, "#2f3646", bias=0)
    for s in (-1, 1):
        a.shape(oval(s * 0.62, 0.52, 0.26, 0.17), "#f0c9b8", 0.050)
        for q in (-0.1, 0.0, 0.1): a.line([(s * 0.62 + q, 0.56), (s * 0.62 + q * 1.3, 0.72)], 0.04, "#ffffff", taper=None)


def fossil(a):
    """Dinosaur skeleton lying in the rock, about 9 wide, nose to the right."""
    C = "#efe3c4"; D = "#6a5a4c"
    sp = [(-4.4, 0.5), (-3.2, 0.1), (-1.8, -0.25), (-0.4, -0.45), (1.0, -0.45), (2.2, -0.75), (3.0, -1.15)]
    a.ink(smooth(sp, closed=False), 0.20, D, bias=0, taper=(0.6, 0.0)); a.ink(smooth(sp, closed=False), 0.12, C, bias=0, taper=(0.6, 0.0))
    import numpy as np
    P = np.array(sp); 
    for i in range(26):
        u = i / 25 * (len(P) - 1); k = min(int(u), len(P) - 2); q = P[k] + (P[k + 1] - P[k]) * (u - k); r = 0.07 + 0.08 * math.sin(math.pi * i / 25); a.shape(oval(q[0], q[1], r * 1.1, r * 1.7), C, 0.035)
    for i in range(8):
        x = -1.2 + 0.36 * i; h = 1.15 * math.sin(math.pi * (i + 1.5) / 10); a.line([(x, -0.36), (x + 0.30, 0.10 + 0.3 * h), (x + 0.05, 0.05 + h)], 0.13, D, taper=(0.1, 0.5)); a.line([(x, -0.36), (x + 0.30, 0.10 + 0.3 * h), (x + 0.05, 0.05 + h)], 0.075, C, taper=(0.1, 0.5))
    for x, f in ((-1.7, -1), (1.25, 1)):
        for K, E in (((x + 0.45 * f, 0.95), (x + 0.10 * f, 1.75)),): a.line([(x, -0.1), K, E], 0.24, D, taper=None); a.line([(x, -0.1), K, E], 0.15, C, taper=None); a.line([E, (E[0] + 0.40, E[1] + 0.12)], 0.14, C)
    s = smooth([(2.85, -1.55), (3.5, -1.72), (4.3, -1.36), (4.62, -1.02, "c"), (4.0, -0.92), (3.5, -0.78), (2.95, -0.80), (2.7, -1.15)]); a.shape(s, C, 0.060, shade="#a8926a", sa=0.5); a.shape(oval(3.35, -1.32, 0.17, 0.15), "#5a4636", 0.04); a.shape(oval(4.15, -1.22, 0.06), "#5a4636", 0.02)
    j = smooth([(3.0, -0.70), (3.7, -0.62), (4.45, -0.72, "c"), (4.2, -0.48), (3.4, -0.38), (2.95, -0.50)]); a.shape(j, C, 0.050, shade="#a8926a")
    for i in range(5): a.fill(smooth([(3.65 + 0.17 * i, -0.93, "c"), (3.73 + 0.17 * i, -0.78, "c"), (3.80 + 0.17 * i, -0.95, "c")]), "#ffffff")
