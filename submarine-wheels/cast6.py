"""New drawings of the submarine film: whale, sailor, policeman, villagers' phones, whistle, box, ticket, money, comb, soap."""
import math, sys
sys.path[:0] = ["/home/claude/jet/art", "/home/claude/jet/comp", "/home/claude/jet/car"]
sys.path.append("/home/claude/jet/train")
import skia
import rig
import cast4 as C
import cast5 as C5
from ink import *
from rig import GLOVE, SKIN, SKIN_SH, capsule, layer, layer_boot, limb, mouth, union
BEB, OSW, SLABF = "bebas-neue-latin-400-normal.ttf", None, None


# ------------------------------------------------------------------ whistle
def whistle(a, s=1.0, col="#e2382c"):
    """Referee's whistle, mouthpiece to the left at the origin."""
    with a.at(0, 0, 0, s, s):
        p = op_or(rrect(0.0, -0.10, 0.52, 0.20, 0.03), oval(0.62, 0.06, 0.24, 0.24)); a.shape(p, col, 0.046, shade="#6d0f12", sa=0.6, sdx=0.05, sdy=0.05, sblur=0.04, lite="#ffb0a0", la=0.9); a.fill(oval(0.62, 0.06, 0.10), "#2b1014"); a.fill(oval(0.64, 0.08, 0.055), "#f4c84a"); a.fill(rrect(0.26, -0.11, 0.13, 0.07, 0.01), "#2b1014"); a.ink(oval(0.90, 0.10, 0.065), 0.034)


def tootle(a, k, t, s=1.0):
    """Shrill sound: short strokes and a note, k 0..1."""
    if k <= 0: return
    for i, (d, l) in enumerate(((-58, .62), (-36, .80), (-14, .88), (8, .74), (30, .58))):
        j = 1 + .22 * math.sin(47 * t + 2.1 * i); q = math.radians(d); r0, r1 = .30, .30 + l * k * j; a.line([(s * r0 * math.cos(q), r0 * math.sin(q)), (s * r1 * math.cos(q), r1 * math.sin(q))], 0.085, INK, taper=(.2, .5)); a.line([(s * (r0 + .02) * math.cos(q), (r0 + .02) * math.sin(q)), (s * (r1 - .04) * math.cos(q), (r1 - .04) * math.sin(q))], 0.045, "#fff27a", taper=(.2, .5))


def note(a, k=1.0, col="#fff27a"):
    """A music note."""
    for w, c in ((.20, INK), (.10, col)): a.line([(0.17, 0.0), (0.17, -0.72), (0.46, -0.56)], w * .8, c, k, taper=None); a.fill(oval(0.02, 0.02, .19 + (w - .1) * .5, .14 + (w - .1) * .5, -20), c, k)


def gulp(a, u):
    """The whistle travels down inside him, 0 = throat .. 1 = belly: a bulge with the whistle's outline."""
    y = 1.02 + 1.35 * u; r = .33 + .10 * math.sin(math.pi * min(1, u * 1.2)); o = oval(-.05, y, r * 1.05, r); a.fill(o, "#ffffff", .26, blur=.05); a.inner(o, "#000000", .35, .05, .06, .07); a.ink(o, .040, taper=(.4, .4))
    with a.at(-.36 * r / .33 - .03, y - .02, 12 * math.sin(8 * u), .66, .66): whistle(a)


# ------------------------------------------------------------------ paper, phones, boxes
def label(a, no, en, x, y, h, c1="#1c1c22", c2="#b01a12", k=.62):
    a.text(no, x, y, h, c1); a.text(en, x, y + h * k * 1.12, h * k, c2)


def phone(a, scr="home", t=0.0, w=.62, h=1.12, im=None, back_=False):
    """Phone, middle at the origin."""
    o = rrect(-w / 2, -h / 2, w, h, .11); a.shape(o, "#2a2f3c", .054, shade="#0c0e14", sa=.5, lite="#8a93a8", la=.7)
    if back_: a.fill(rrect(-w / 2 + .06, -h / 2 + .06, .20, .26, .05), "#11141c"); a.fill(oval(-w / 2 + .16, -h / 2 + .13, .05), "#5b6a86"); a.fill(oval(-w / 2 + .16, -h / 2 + .25, .05), "#5b6a86"); return
    s = rrect(-w / 2 + .05, -h / 2 + .07, w - .10, h - .14, .06)
    if im is not None:
        with a.clip(s): r = max((w - .1) / im.width(), (h - .14) / im.height()); a.c.save(); a.c.scale(r, r); a.c.drawImage(im, -im.width() / 2, -im.height() / 2, skia.SamplingOptions(skia.CubicResampler.Mitchell())); a.c.restore()
        return
    if scr == "off": a.lin(s, (0, -h / 2), (0, h / 2), ["#3a4660", "#161c2a"]); a.line([(-w * .3, h * .10), (w * .22, -h * .34)], .05, "#ffffff", .18, taper=(.3, .3)); return
    if scr == "load":
        a.lin(s, (0, -h / 2), (0, h / 2), ["#dbe9f6", "#a9c3dc"])
        for i in range(8): q = i * math.pi / 4; k = ((i / 8 - t * 1.1) % 1.0); a.fill(oval(.15 * math.cos(q), .15 * math.sin(q), .035), "#27456b", .2 + .8 * (1 - k))
        return
    if scr == "ping":
        a.lin(s, (0, -h / 2), (0, h / 2), ["#c9ffd9", "#4fd487"])
        for i, r in enumerate((.075, .15, .225)): a.line([(r * math.cos(math.radians(d)), .06 + r * math.sin(math.radians(d))) for d in range(-140, -35, 13)], .052, "#0f5a34", taper=None)
        a.fill(oval(0, .07, .038), "#0f5a34"); a.shape(rrect(-w / 2 + .09, .18, w - .18, .15, .05), "#ffffff", .018); a.fill(rrect(-w / 2 + .13, .225, w * .45, .05, .02), "#7fa890"); return
    a.lin(s, (0, -h / 2), (0, h / 2), ["#8fd0ff", "#3a7ad8"])


def held(scr="home", rot=0.0, back_=False, w=.62, h=1.12, up=.42, im=None):
    """Prop for a hand: the phone stands in it."""
    def f(a, r_, sd):
        with a.at(0, 0, rot):
            with a.at(0, -up): phone(a, scr, _t[0], w, h, im, back_)
    return f


_t = [0.0]


def box(a, words=None, k=1.0, wob=0.0):
    """Empty cardboard box seen a little from above, bottom middle at the origin, 3.2 wide."""
    F, B, w, h = "#d9a464", "#a5743c", 1.6, 1.9
    a.shape(smooth([(-w, -h, "c"), (-1.28, -h - .52, "c"), (1.28, -h - .52, "c"), (w, -h, "c")]), "#8a5a2c", .062, shade="#4a2c12", sa=.6)
    for s in (-1, 1): a.shape(smooth([(s * w, -h, "c"), (s * 1.28, -h - .52, "c"), (s * (2.02 + wob), -h - .40, "c"), (s * (2.34 + wob), -h + .12, "c")]), "#e6b87c", .056, shade=B, sa=.5)
    a.shape(smooth([(-1.28, -h - .52, "c"), (1.28, -h - .52, "c"), (1.42, -h - 1.05, "c"), (-1.42, -h - 1.05, "c")]), "#cf9a5a", .056, shade=B, sa=.5)
    a.shape(rrect(-w, -h, 2 * w, h, .05), F, .066, shade=B, sa=.55, sdx=.12, sdy=.12, sblur=.12, lite="#f6d6a4", la=.8); a.shape(smooth([(-w, -h, "c"), (w, -h, "c"), (1.72, -h + .46, "c"), (-1.72, -h + .46, "c")]), "#e9bd84", .056, shade=B, sa=.4); a.fill(rrect(-.17, -h, .34, .44, .0), "#f3e2b8", .75)
    if words:
        for i, (s, y, hh, c) in enumerate(words):
            n = max(1, int(round(len(s) * min(1, max(0, k * len(words) - i))))); q = s[:n] if k * len(words) > i else ""
            if q: a.text(q, 0, y, hh, c, font="permanent-marker-latin-400-normal.ttf")


def ticket(a, rot, side=1):
    """Parking fine; held at its lower corner."""
    with a.at(0, 0, rot):
        with a.at(0, -.62):
            a.shape(smooth([(-.98, -.62, "c"), (.98, -.66, "c"), (1.0, .60, "c"), (.4, .56), (-.3, .64), (-.98, .58, "c")]), "#ffe25a", .056, shade="#c08a10", sa=.4, lite="#fff8c8", la=.8); label(a, "PARKERINGSBOT", "PARKING TICKET", 0, -.12, .37); a.line([(-.7, .40), (.2, .40)], .034, "#6a5a2a", .7, taper=None)


def money(a, n=3, t=0.0):
    """A fan of notes."""
    for i in range(n):
        with a.at(0, 0, -26 + 52 * i / max(1, n - 1)): a.shape(rrect(-.25, -1.12, .50, 1.0, .04), ("#8fd08a", "#a6dba0", "#7cc47a")[i % 3], .046, shade="#2f6a34", sa=.4); a.ink(oval(0, -.62, .13, .17), .03, "#2f6a34"); a.text("100", 0, -.88, .19, "#1f5a28")


def comb(a): a.shape(rrect(-.12, -.10, 1.05, .16, .05), "#3a2430", .044, lite="#9a7a8a", la=.7); [a.line([(-.02 + .10 * i, .04), (-.02 + .10 * i, .26)], .034, "#3a2430", taper=None) for i in range(9)]


def brush(a, L=1.5, wet="#c81e14"):
    """Paint brush, bristles to the right."""
    a.shape(capsule(-.25, 0, L - .55, 0, .075, .09), "#d8a05a", .048, shade="#7a4a1c", sa=.5); a.shape(rrect(L - .56, -.15, .24, .30, .02), "#c4ccd6", .046, shade="#6a7484", sa=.5); a.shape(smooth([(L - .32, -.17, "c"), (L - .02, -.15), (L + .16, 0), (L - .02, .15), (L - .32, .17, "c")]), wet, .050, shade="#6d0f12", sa=.5, lite="#ff9a80", la=.8)


def bucket(a, col="#c81e14"):
    a.shape(smooth([(-.62, 0, "c"), (.62, 0, "c"), (.50, 1.1, "c"), (-.50, 1.1, "c")]), "#c9d2dc", .058, shade="#6a7484", sa=.6, sdx=.12, lite="#ffffff", la=.8); o = oval(0, 0, .62, .17); a.shape(o, col, .050, shade="#6d0f12", sa=.5); a.shape(smooth([(-.62, .02, "c"), (-.40, .10), (-.42, .46), (-.50, .52), (-.56, .40)]), col, .040); a.line([(-.62, 0), (-.5, -.62), (0, -.86), (.5, -.62), (.62, 0)], .050, taper=None)


def soap(a, rot=0.0):
    with a.at(0, 0, rot):
        a.shape(rrect(-1.0, -.56, 2.0, 1.12, .50), "#ff9ac4", .070, shade="#b8447c", sa=.6, sdx=.14, sdy=.12, sblur=.12, lite="#ffe6f2", la=.95); a.ink(rrect(-.72, -.33, 1.44, .66, .30), .034, "#d0608f"); a.text("SÅPE", 0, .02, .40, "#c03c78"); a.text("SOAP", 0, .24, .20, "#d0608f"); a.line([(-.72, -.36), (-.30, -.45), (.2, -.46)], .070, "#ffffff", .9, taper=(.3, .3))


def bub(a, x, y, r):
    o = oval(x, y, r); a.fill(o, "#d8f6ff", .30); a.ink(o, min(.05, .16 * r + .010), "#e8fbff", .95); a.fill(oval(x - .36 * r, y - .38 * r, .22 * r, .15 * r, -40), "#ffffff", .95)


# ------------------------------------------------------------------ whale
def whale(a, t=0.0, look=0.0, m="flat"):
    """Smooth whale, nose to the left, 10 long; middle at the origin."""
    fl = .16 * math.sin(2.1 * t); TOP, D, L = "#3f6f9c", "#173350", "#9fd0ee"
    tail = smooth([(3.6, -.30), (4.7, -.55 + fl), (5.35, -1.15 + 1.6 * fl), (5.95, -1.55 + 2 * fl, "c"), (5.75, -.80 + 1.8 * fl), (5.95, -.05 + 1.8 * fl, "c"), (5.2, -.15 + 1.4 * fl), (4.5, .22 + fl), (3.6, .55)]); a.shape(tail, TOP, .085, shade=D, sa=.6, sdx=.10, sdy=.16, sblur=.12, lite=L, la=.5)
    b = smooth([(-4.75, .10), (-4.35, -1.05), (-2.9, -1.62), (-.6, -1.72), (1.8, -1.30), (3.6, -.55), (4.5, -.18), (4.4, .22), (3.2, .85), (1.0, 1.42), (-1.6, 1.55), (-3.7, 1.18), (-4.6, .70)]); a.shape(b, TOP, .090, shade=D, sa=.65, sdx=.10, sdy=.34, sblur=.28, lite=L, la=.7)
    with a.clip(b):
        be = smooth([(-5.0, .52), (-3.2, .62), (-1.2, .74), (.8, .82), (2.4, .98), (1.2, 2.2), (-3.0, 2.4), (-5.2, 1.6)]); a.fill(be, "#eef6fb"); a.inner(be, "#8fb0c8", .7, .05, .30, .25); [a.line([(-4.7 + .1 * i, .80 + .15 * i), (-2.4, .92 + .16 * i), (.2 + .3 * i, 1.02 + .13 * i)], .030, "#8fb0c8", .9) for i in range(5)]
    a.line([(-4.72, .42), (-3.5, .60), (-2.35, .50), (-2.05, .30)], .070, taper=(.1, .3)); rig.eye(a, -1.95 + .04 * look, -.06, .12, .165, lid=.40 + .6 * max(0, 1 - abs((t * .55) % 1 - .5) / .04) * 0, tilt=0, skin=TOP, low=0, w=.055, ext=1.7)
    f = smooth([(-.9, .85), (-.2, .80), (.55, 1.65 + fl), (.70, 2.45 + 1.4 * fl), (.1, 2.35 + 1.4 * fl), (-.55, 1.60)]); a.shape(f, "#355f88", .070, shade=D, sa=.6)


# ------------------------------------------------------------------ people of the island
def sailor(a, t=0.0, turn=0.0, hands=None, m="flat", lid=.45, tilt=0.0, walk=None, sweat_=0.0):
    """The one who lost the bet: striped shirt, round cap; feet at 4.9."""
    ph = walk
    for s, off in ((-1, 0.0), (1, .5)):
        if ph is None: fx, fy = s * .36, 4.62
        else: u = (ph + off) % 1.0; fx, fy = s * .10 + turn * (.62 * (1 - 4 * u) if u < .5 else .62 * (-1 + 2 * (.5 - .5 * math.cos(math.pi * (u - .5) * 2)))), 4.62 - (0 if u < .5 else .30 * math.sin(math.pi * (u - .5) * 2))
        a.shape(capsule(s * .32, 3.1, (s * .34 + fx) / 2, 3.95, .26, .24), "#22407a", .052, shade="#0f1f44", sa=.5); a.shape(capsule((s * .34 + fx) / 2, 3.95, fx, fy - .28, .24, .25), "#22407a", .052, shade="#0f1f44", sa=.5); layer_boot(a, "sail", fx, fy, s if ph is None else turn, "#2a2433", "#120e18", None, .92, shine=True)
    b = smooth([(0, .90), (.46, .94), (.80, 1.25), (.82, 2.2), (.72, 3.35, "c"), (-.72, 3.35, "c"), (-.82, 2.2), (-.80, 1.25), (-.46, .94)]); a.shape(b, "#fbfbf8", .062, shade="#9aa6c4", sa=.6, sdx=.12, sdy=.10, sblur=.09)
    with a.clip(b): [a.line([(-1.0, y), (0, y + .07), (1.0, y)], .13, "#2f5fb0", taper=None) for y in (1.55, 1.92, 2.29, 2.66, 3.03)]
    a.ink(b, .062); a.shape(smooth([(-.52, .90, "c"), (0, 1.55, "c"), (.52, .90, "c"), (.78, 1.28), (0, 1.95, "c"), (-.78, 1.28)]), "#22407a", .044); H = hands or {}
    for s in (-1, 1):
        S_ = (s * .66, 1.30); E = H.get(s, (s * .92, 2.62)); K = ((S_[0] + E[0]) / 2 + s * .34, (S_[1] + E[1]) / 2 + .22); limb(a, [S_, K, E], .155); a.shape(capsule(S_[0], S_[1], S_[0] + (K[0] - S_[0]) * .85, S_[1] + (K[1] - S_[1]) * .85, .25, .23), "#fbfbf8", .050, shade="#9aa6c4", sa=.5); rig.fist(a, E[0], E[1], math.degrees(math.atan2(E[1] - K[1], E[0] - K[0])), s, .95)
    with a.at(0, .6, tilt):
        with a.at(.10 * turn, -.6):
            C.head(a); x0 = .12 * turn
            for s in (-1, 1): a.shape(smooth([(s * 1.0, .02, "c"), (s * 1.06, -.42), (s * .86, -.60), (s * .84, -.20)]), "#c9702c", .05)
            for s in (-1, 1): rig.eye(a, s * .36 + x0, -.04, .11, .155, lid=lid, tilt=s * -8, skin=SKIN, low=0, w=.055, ext=1.7); a.line([(s * .20 + x0, -.36 - .02), (s * .56 + x0, -.30 + .04)], .075, "#a8541c", taper=(.2, .2))
            a.fill(oval(.0 + x0 * 1.3, .18, .13, .10), "#ff9a80"); a.ink(oval(.0 + x0 * 1.3, .18, .13, .10), .036)
            for s in (-1, 1):
                for k in range(3): a.fill(oval(s * (.52 + .10 * (k % 2)) + x0, .18 + .09 * k, .026), "#c9702c", .8)
            if m == "frown": a.line([(-.24 + x0, .58), (x0, .47), (.24 + x0, .58)], .060, taper=(.25, .25))
            else: mouth(a, m, x0, .50, .5, .85, t)
            c = smooth([(-1.02, -.52, "c"), (-1.10, -.80), (-1.24, -1.18), (0, -1.46), (1.24, -1.18), (1.10, -.80), (1.02, -.52, "c"), (0, -.66)]); a.shape(c, "#ffffff", .060, shade="#9aa6c4", sa=.6, sdx=.08, sdy=.12, sblur=.08); bd = smooth([(-1.04, -.50, "c"), (-1.08, -.80, "c"), (0, -.96), (1.08, -.80, "c"), (1.04, -.50, "c"), (0, -.64)]); a.shape(bd, "#22407a", .050); a.shape(oval(0, -1.42, .20, .16), "#e2382c", .044, lite="#ffb0a0", la=.8)
            if sweat_: rig.sweat(a, .98, -.1, sweat_)


def police(a, t=0.0, turn=0.0, hands=None, props=None, m="flat", look=0.0, lid=.35, tilt=0.0):
    """Norwegian policeman: dark uniform, white cap with a black peak, moustache; feet at 4.9."""
    for s in (-1, 1): a.shape(capsule(s * .36, 3.2, s * .38, 4.35, .28, .26), "#1d2740", .054, shade="#0a0f1e", sa=.5); layer_boot(a, "pol", s * .40, 4.62, s, "#17131f", "#0c0a10", None, .96, shine=True)
    b = smooth([(0, .90), (.50, .94), (.90, 1.25), (1.02, 2.3), (.90, 3.55, "c"), (-.90, 3.55, "c"), (-1.02, 2.3), (-.90, 1.25), (-.50, .94)]); a.shape(b, "#26365c", .064, shade="#0c1430", sa=.6, sdx=.13, sdy=.11, sblur=.10, lite="#7f96d0", la=.6)
    with a.clip(b):
        a.fill(rrect(-1.2, 1.86, 2.4, .30, 0), "#f2f4f6")
        for i in range(12): a.fill(rrect(-1.2 + .2 * i, 1.86 + .15 * (i % 2), .2, .15, 0), "#17131f")
    a.ink(b, .064); a.text("POLITI", .02, 2.60, .40, "#ffffff"); a.text("POLICE", .02, 2.86, .22, "#cfe0ff"); a.shape(rrect(-.93, 3.12, 1.86, .22, .03), "#17131f", .04); a.shape(rrect(-.14, 3.09, .28, .28, .04), "#f4c84a", .04); a.shape(smooth([(-.36, .90, "c"), (0, 1.42, "c"), (.36, .90, "c")]), "#cfe0ff", .04); a.shape(smooth([(-.10, 1.02, "c"), (.10, 1.02, "c"), (.12, 1.72), (0, 1.84, "c"), (-.12, 1.72)]), "#17131f", .03); H = hands or {}
    for s in (-1, 1):
        S_ = (s * .74, 1.32); E = H.get(s, (s * 1.02, 2.70)); K = ((S_[0] + E[0]) / 2 + s * .34, (S_[1] + E[1]) / 2 + .24); limb(a, [S_, K, E], .155); a.shape(capsule(S_[0], S_[1], S_[0] + (K[0] - S_[0]) * .92, S_[1] + (K[1] - S_[1]) * .92, .27, .24), "#26365c", .052, shade="#0c1430", sa=.5)
        if props and s in props:
            with a.at(E[0], E[1]): props[s](a)
        rig.fist(a, E[0], E[1], math.degrees(math.atan2(E[1] - K[1], E[0] - K[0])), s, .98)
    with a.at(0, .6, tilt):
        with a.at(.10 * turn, -.6):
            C.head(a); x0 = .14 * turn
            for s in (-1, 1): rig.eye(a, s * .36 + x0 + .08 * look, -.02, .11, .155, lid=lid, tilt=s * -9, skin=SKIN, low=.6, w=.055, ext=1.7); a.line([(s * .16 + x0, -.27), (s * .62 + x0, -.32)], .11, "#5a3a22", taper=(.15, .3))
            a.fill(oval(x0 * 1.3, .20, .16, .13), "#ffb49c"); a.ink(oval(x0 * 1.3, .20, .16, .13), .038)
            a.shape(smooth([(-.62 + x0, .52), (-.30 + x0, .30), (x0, .38), (.30 + x0, .30), (.62 + x0, .52), (.30 + x0, .54), (x0, .48), (-.30 + x0, .54)]), "#5a3a22", .046, lite="#b07a4a", la=.6)
            if m != "none": mouth(a, m, x0, .68, .5, .6, t)
            a.shape(smooth([(-1.10, -.62, "c"), (-1.36, -1.10), (-.9, -1.52), (0, -1.66), (.9, -1.52), (1.36, -1.10), (1.10, -.62, "c")]), "#f6f8fb", .064, shade="#9aa6c4", sa=.6, sdx=.10, sdy=.12, sblur=.09); a.shape(smooth([(-1.08, -.46, "c"), (-1.12, -.80, "c"), (0, -.98), (1.12, -.80, "c"), (1.08, -.46, "c"), (0, -.62)]), "#26365c", .050); a.shape(smooth([(-.86, -.56, "c"), (0, -.72), (.86, -.56, "c"), (.72, -.30), (0, -.24), (-.72, -.30)]), "#17131f", .050, lite="#7a86a8", la=.9); a.shape(oval(0, -.98, .17, .19), "#f4c84a", .040, lite="#fff3c0", la=.9)


def islander(a, kind, t, hands=None, turn=0.0, m=None, shock=0.0, props=None, tilt=0.0, wool=True):
    """Villager with a knitted hat; props = {side: painter(a)} in the hands; feet at 4.9."""
    C5.guest(a, kind, t, turn, hands, m, tilt, shock, stand=True); H = hands or {}
    for s, fn in (props or {}).items():
        with a.at(*H[s]): fn(a)
        S_ = (s * .66, 1.30); E = H[s]; K = ((S_[0] + E[0]) / 2 + s * .34, (S_[1] + E[1]) / 2 + .22); rig.fist(a, E[0], E[1], math.degrees(math.atan2(E[1] - K[1], E[0] - K[0])), s, .95)
    if wool and kind % 6 != 5:
        with a.at(0, .6, tilt):
            with a.at(.10 * turn, -.6): c1, c2 = (("#d8382c", "#ffffff"), ("#2f6fb0", "#ffe08a"), ("#3f8a4a", "#ffffff"), ("#f0a02c", "#7a2f22"), ("#7a4fb0", "#ffd0e4"))[kind % 6]; c = smooth([(-1.06, -.36, "c"), (-1.04, -.92), (-.60, -1.40), (0, -1.54), (.60, -1.40), (1.04, -.92), (1.06, -.36, "c"), (0, -.52)]); a.shape(c, c1, .060, shade="#1a1020", sa=.35, lite="#ffffff", la=.5); [a.line([(-1.0, -.86), (-.5, -1.02), (0, -1.07), (.5, -1.02), (1.0, -.86)], .09, c2, taper=None)]; a.shape(smooth([(-1.12, -.26, "c"), (-1.10, -.56, "c"), (0, -.72), (1.10, -.56, "c"), (1.12, -.26, "c"), (0, -.42)]), c2, .050, shade="#8a7a8a", sa=.4); a.shape(oval(0, -1.58, .24, .22, wob=.05), c2, .048, shade="#8a7a8a", sa=.5)


if __name__ == "__main__":
    import numpy as np, cv2, time
    def sheet(fn, w=6.5, h=8.0, oy=2.0): A = Art(w, h, w / 2, oy, 60, "#8fb4c8"); fn(A); q = A.premul(); return q[..., :3]
    L = [lambda a: sailor(a, 0.3, .5, m="frown", sweat_=.4), lambda a: sailor(a, .3, 1.0, walk=.3), lambda a: police(a, .2, hands={1: (1.2, 1.9), -1: (-1.0, 1.7)}, props={1: lambda b: ticket(b, 8)}), lambda a: islander(a, 0, .2, {1: (.7, -1.2)}, props={1: lambda b: held("load")(b, 0, 1)}), lambda a: islander(a, 1, .2, {1: (.9, 1.6)}, props={1: lambda b: held("ping")(b, 0, 1)}, m="o", shock=1), lambda a: islander(a, 4, .2), lambda a: islander(a, 5, .2)]
    M_ = [lambda a: a.c.scale(.55, .55) or whale(a, .3), lambda a: a.c.translate(0, 3) or box(a, [("SPARKET", -.85, .74, "#17131f"), ("FIRED", -.22, .54, "#b01a12")]), lambda a: soap(a, -8), lambda a: whistle(a, 2.5) or a.c.translate(-1.5, 2) or tootle(a, 1, .3), lambda a: bucket(a) or a.c.translate(-1, 2) or brush(a), lambda a: money(a) or a.c.translate(0, 2) or comb(a), lambda a: rig.boss(a, rig.pose("boss", eyes="wide", mouth="o", open=.2)) or gulp(a, .4)]
    im = np.vstack([np.hstack([sheet(f) for f in L]), np.hstack([sheet(f) for f in M_])]); cv2.imwrite("pv/cast6.jpg", im[..., ::-1])
