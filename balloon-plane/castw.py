"""New drawings of the balloon plane film: townspeople in woolly hats and scarves, the mayor, blanket, ice block, party hat, coffee, icicle, pilot's cap."""
import math, sys
sys.path[:0] = ["/home/claude/jet/art", "/home/claude/jet/comp", "/home/claude/jet/car"]
sys.path += ["/home/claude/jet/train", "/home/claude/jet/sub", "/home/claude/jet/rkt", "/home/claude/jet/ship", "/home/claude/jet/bridge"]
import cv2, numpy as np, skia
from ink import *
import rig
from rig import capsule, mouth
import cast3 as C3, cast4 as C, cast7 as C7, cast9 as C9
import fast, look
SPR = "/home/claude/jet/wing/spr/"
_s = {}


def sprite(name, i=0):
    """A little rendered thing as a skia picture (display colours, see-through)."""
    k = (name, i)
    if k not in _s:
        e = look.load(f"{SPR}{name}_{i:02d}.exr"); a = np.clip(e["a"], 0, 1).astype(np.float32); D = np.clip(fast.agx(np.ascontiguousarray((e["rgb"] / np.maximum(a, 1e-3)[..., None]).astype(np.float32)), .28), 0, 1); g = (D @ np.array([.30, .59, .11], np.float32))[..., None]; D = np.clip(g + (D - g) * 1.22, 0, 1); D = np.clip(D + .16 * (D - .47) * 4 * D * (1 - D), 0, 1); _s[k] = (D, a)
    return _s[k]


_im = {}


def image(name, i=0, alpha=1.0):
    k = (name, i, alpha)
    if k not in _im:
        D, a = sprite(name, i); a = a * alpha; P = (np.dstack([D * a[..., None], a]) * 255 + .5).astype(np.uint8); _im[k] = skia.Image.fromarray(P.copy(order="C"), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()
    return _im[k]


def put(a, name, w, i=0, alpha=1.0, x=0.0, y=0.0):
    im = image(name, i, alpha); a.c.drawImageRect(im, skia.Rect.MakeXYWH(x - w / 2, y - w / 2, w, w), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))


# ------------------------------------------------------------------ winter clothes
WOOL = dict(s0=("#e2382c", "#fff3da", "#7a1020"), s1=("#2f8f6a", "#ffe08a", "#0f3f2c"), s2=("#ffb52e", "#c9402c", "#8a4a08"), s3=("#3f7fd0", "#ffffff", "#15306a"), wa=("#c9201c", "#ffffff", "#6a0c10"), w0=("#8a4fc0", "#ffd0f0", "#3a1a60"), w1=("#2fa0b0", "#fff3da", "#0f4a56"), w2=("#e2487a", "#ffe0ec", "#7a1438"), tl=("#e87a1c", "#fff3da", "#7a3408"), p0=("#1f6b4a", "#ffe08a", "#0c3020"), p1=("#f0b93a", "#7a2a18", "#8a5a08"), p2=("#d8402c", "#ffffff", "#6a140c"))


def hat(a, kind, snow=0.0, pom=0.0):
    """Woolly hat with a bobble, on a head at the origin."""
    c, l, d = WOOL.get(kind, WOOL["s0"]); b = smooth([(-1.06, -.36, "c"), (-1.04, -.95), (-.55, -1.48), (0, -1.60), (.55, -1.48), (1.04, -.95), (1.06, -.36, "c")]); a.shape(oval(.10 * pom, -1.78 + .05 * abs(pom), .36, .34, wob=.05, seed=3), l, .056, shade=d, sa=.35, lite="#ffffff", la=.7); a.shape(b, c, .060, shade=d, sa=.55, sdx=.12, sdy=.10, lite="#ffffff", la=.35)
    with a.clip(b):
        for i in range(9): x = -1.0 + .25 * i; a.line([(x, -.9), (x + .125, -1.06), (x + .25, -.9)], .085, l, taper=None)
        for i in range(9): x = -1.0 + .25 * i; a.fill(oval(x + .12, -1.28, .045, .045), l)
    a.ink(b, .060); r = rrect(-1.16, -.66, 2.32, .40, .18); a.shape(r, l, .056, shade=d, sa=.35); [a.line([(-1.0 + .22 * i, -.60), (-1.0 + .22 * i, -.32)], .030, d, .5, taper=None) for i in range(10)]
    if snow > 0: a.shape(smooth([(-.98, -1.02, "c"), (-.70, -1.30 - .35 * snow), (-.25, -1.62 - .75 * snow), (.10, -1.70 - .95 * snow), (.45, -1.50 - .60 * snow), (.85, -1.22 - .30 * snow), (1.0, -1.02, "c"), (.55, -1.10), (.1, -1.0), (-.45, -1.12)]), "#ffffff", .056, shade="#9fb6dc", sa=.55, sdx=.10, sdy=.10)


def scarf(a, kind, t=0.0, y=1.02, w=.86):
    c, l, d = WOOL.get(kind, WOOL["s0"]); s = .10 * math.sin(3 * t); tl = smooth([(.10, y + .1, "c"), (.62, y + .1, "c"), (.78 + s, y + 1.35, "c"), (.30 + s, y + 1.40, "c")]); a.shape(tl, c, .052, shade=d, sa=.5); a.line([(.20 + .8 * s, y + 1.02), (.74 + .8 * s, y + .98)], .13, l, taper=None); a.line([(.17 + .5 * s, y + .66), (.70 + .5 * s, y + .62)], .13, l, taper=None); a.ink(tl, .052)
    b = smooth([(-w, y - .14), (0, y + .10), (w, y - .14), (w * 1.06, y + .20), (0, y + .46), (-w * 1.06, y + .20)]); a.shape(b, c, .056, shade=d, sa=.5, lite="#ffffff", la=.3)
    with a.clip(b): [a.line([(x, y - .2), (x + .06, y + .55)], .15, l, taper=None) for x in (-.62, -.10, .46)]
    a.ink(b, .056)


def folk(a, kind="s0", t=0.0, snow=0.0, tilt=0.0, hx=0.0, hy=0.0, turn=0.0, hatted=True, hatup=0.0, pom=0.0, **k):
    """Somebody of the snow town."""
    C9.cit(a, kind, t, tilt=tilt, hx=hx, hy=hy, turn=turn, **k)
    if k.get("front") is None or True: scarf(a, kind, t)
    if hatted:
        with a.at(hx, hy + .6, tilt):
            with a.at(.10 * turn, -.6 - hatup): hat(a, kind, snow, pom)


def chain(a):
    """The mayor's golden chain."""
    a.line([(-.74, 1.15), (-.40, 2.0), (0, 2.34), (.40, 2.0), (.74, 1.15)], .17, INK, taper=None); a.line([(-.74, 1.15), (-.40, 2.0), (0, 2.34), (.40, 2.0), (.74, 1.15)], .095, "#ffc81e", taper=None); a.shape(oval(0, 2.52, .30, .30), "#ffc81e", .05, shade="#a8660f", sa=.5, lite="#fff0b0", la=.9); a.fill(oval(0, 2.52, .14, .14), "#e2382c")


def bowler(a, snow=0.0, flower=0.0, t=0.0, bee=0.0):
    """The mayor's top hat with snow on it, and what grows there in spring."""
    b = smooth([(-.78, -.55, "c"), (-.86, -1.75, "c"), (0, -1.90), (.86, -1.75, "c"), (.78, -.55, "c")]); a.shape(b, "#26242e", .060, shade="#08070c", sa=.6, lite="#8a8fb0", la=.6); a.fill(op_and(b, rrect(-1, -.98, 2, .30, 0)), "#c9201c"); a.ink(b, .060); a.shape(smooth([(-1.48, -.62), (0, -.78), (1.48, -.62), (1.40, -.36), (0, -.26), (-1.40, -.36)]), "#26242e", .058, shade="#08070c", sa=.5, lite="#8a8fb0", la=.5)
    if snow > 0: h = 1.0 * snow; a.shape(smooth([(-.92, -1.70, "c"), (-.80, -1.90 - .45 * h), (-.34, -2.02 - 1.05 * h), (.06, -2.06 - 1.30 * h), (.46, -2.0 - .85 * h), (.84, -1.88 - .40 * h), (.94, -1.70, "c"), (.4, -1.78), (-.1, -1.66), (-.5, -1.80)]), "#ffffff", .058, shade="#9fb6dc", sa=.55, sdx=.10, sdy=.10); [a.shape(smooth([(s * 1.44, -.58, "c"), (s * 1.30, -.84 - .10 * snow), (s * .92, -.86 - .10 * snow), (s * .84, -.66, "c")]), "#ffffff", .046, shade="#9fb6dc", sa=.5) for s in (-1, 1)]
    if flower > 0:
        y0 = -2.0 - 1.15 * snow; L = 1.35 * flower; sw = .12 * math.sin(5 * t); a.line([(0, y0 + .3), (.06 + sw * .4, y0 - L * .5), (sw, y0 - L)], .16, INK, taper=None); a.line([(0, y0 + .3), (.06 + sw * .4, y0 - L * .5), (sw, y0 - L)], .09, "#3fae3a", taper=None)
        if flower > .4: [a.shape(smooth([(.03, y0 - .1, "c"), (s * .34, y0 - .42), (s * .62, y0 - .40, "c"), (s * .36, y0 - .08)]), "#5cc84a", .042, shade="#1f6a24", sa=.5) for s in (-1, 1)]
        r = .42 * max(0, flower - .35) / .65
        if r > .02:
            with a.at(sw, y0 - L, 20 * math.sin(3 * t)): [a.shape(oval(r * 1.05 * math.cos(q), r * 1.05 * math.sin(q), r * .62, r * .62), "#ffd23f", .044, shade="#e08a10", sa=.4, lite="#ffffff", la=.6) for q in np.arange(6) * math.pi / 3]; a.shape(oval(0, 0, r * .55, r * .55), "#ff7a1e", .044)


# ------------------------------------------------------------------ the boss and the cold
def blanket(t=0.0, cup_=False, ice=.0, sh=0.0):
    """Wrapped round the boss up to his chin; drips, icicles on the moustache."""
    def o(a, p):
        j = .05 * math.sin(2 * math.pi * 9 * t) * sh; b = smooth([(-.98 + j, .98, "c"), (-1.55, 1.55), (-1.86, 2.9), (-2.02, 5.4, "c"), (2.02, 5.4, "c"), (1.86, 2.9), (1.55, 1.55), (.98 + j, .98, "c"), (.62, 1.24), (0, 1.36), (-.62, 1.24)]); a.shape(b, "#3f8fc9", .066, shade="#153e6e", sa=.6, sdx=.16, sdy=.12, lite="#ffffff", la=.35)
        with a.clip(b):
            [a.fill(rrect(-2.4, y, 4.8, .22, 0), "#fff3da") for y in (1.75, 2.75, 3.75, 4.75)]; [a.fill(rrect(x, .8, .20, 5, 0), "#e2382c") for x in (-1.5, -.75, .55, 1.3)]; a.line([(.12, 1.3), (.02, 2.6), (.16, 4.2), (.05, 5.4)], .10, "#153e6e", taper=(.2, 0)); a.line([(-1.2, 1.6), (-1.35, 3.0), (-1.3, 4.6)], .06, "#153e6e", .6, taper=(.4, .4)); a.line([(1.2, 1.7), (1.38, 3.1), (1.3, 4.5)], .06, "#153e6e", .6, taper=(.4, .4))
        a.ink(b, .066); c = smooth([(-1.12 + j, .84), (0, 1.16), (1.12 + j, .84), (1.20 + j, 1.18), (.5, 1.52), (0, 1.58), (-.5, 1.52), (-1.20 + j, 1.18)]); a.shape(c, "#5aa8dc", .060, shade="#153e6e", sa=.5, lite="#ffffff", la=.5)
        if ice > 0: icicles(a, ice, j)
        if cup_:
            a.shape(oval(.10, 1.98, .30, .27), "#ffffff", .05); a.shape(oval(1.02, 1.98, .30, .27), "#ffffff", .05)
            with a.at(.56, 2.02): iced(a, .82)
            [a.shape(oval(x, 2.05, .22, .24), "#ffffff", .05, shade="#b8c4de", sa=.5) for x in (.14, 1.0)]
    return o


def icicles(a, k=1.0, j=0.0):
    """On his moustache, his nose and his ears."""
    for x, y, L in ((-.66, .56, .46), (.68, .56, .54), (.03, .34, .24), (-1.0, .20, .34), (1.0, .20, .42)): a.shape(smooth([(x - .09 + j, y, "c"), (x + .09 + j, y, "c"), (x + .01 + j, y + L * k, "c")], k=.1), "#d8f2ff", .034, shade="#6fb8de", sa=.5, lite="#ffffff", la=.9)


def iced(a, s=1.0, straw=True):
    """Iced coffee: a tall glass with cubes and a straw. Bottom of the glass at (0, .9 s)."""
    with a.at(0, 0, 0, s, s):
        if straw: a.line([(.10, .6), (.42, -1.30), (.80, -1.42)], .17, INK, taper=None); a.line([(.10, .6), (.42, -1.30), (.80, -1.42)], .10, "#ff5a4a", taper=None); a.line([(.22, -.1), (.36, -.95)], .10, "#ffffff", taper=None)
        b = smooth([(-.48, -.80, "c"), (.48, -.80, "c"), (.36, .90, "c"), (-.36, .90, "c")], k=.08); a.shape(b, "#c9ecfb", .056, shade="#6fa8cc", sa=.4); l = op_and(b, rrect(-1, -.50, 2, 2, 0)); a.fill(l, "#8a4f2a"); a.fill(op_and(l, rrect(-1, .25, 2, 1, 0)), "#5a2c14"); [a.shape(rrect(x, y, .30, .28, .06), "#dff4ff", .034, "#ffffff") if False else a.shape(rrect(x, y, .30, .28, .06), "#e6f7ff", .034) for x, y in ((-.34, -.66), (.02, -.72), (-.14, -.36), (.12, -.30))]; a.line([(-.34, -.55), (-.27, .6)], .07, "#ffffff", .85); a.ink(b, .056)


def mug(a, s=1.0, c="#e2382c", full=1.0):
    """A big enamel cup; its middle at the origin."""
    with a.at(0, 0, 0, s, s): a.ink(oval(.52, .02, .28, .30), .17); a.ink(oval(.52, .02, .28, .30), .085, c); b = smooth([(-.46, -.52, "c"), (.46, -.52, "c"), (.42, .46), (.30, .54, "c"), (-.30, .54, "c"), (-.42, .46)], k=.15); a.shape(b, c, .056, shade="#4a0c10", sa=.45, lite="#ffffff", la=.7); a.shape(oval(0, -.52, .46, .13), "#5a2c14" if full > 0 else "#ffffff", .05)


def steamy(a, t, x=0.0, y=-.6, s=1.0, k=1.0):
    for i, dx in enumerate((-.24, .02, .28)): P = [(x + s * (dx + .13 * math.sin(4.5 * u + 5 * t + 1.7 * i)), y - s * (.15 + 1.05 * u)) for u in np.linspace(0, 1, 10)]; a.line(P, .15 * s, "#ffffff", .75 * k, taper=(.5, .6))


def party(a, t=0.0):
    """Pointed paper hat for the bird."""
    b = poly([(-.42, 0), (.42, 0), (.05, -1.15)]); a.shape(b, "#ff4f8a", .052, shade="#8a1440", sa=.4, lite="#ffffff", la=.6)
    with a.clip(b): [a.line([(-.6, -.22 - .36 * i), (.6, -.06 - .36 * i)], .12, "#ffe23f", taper=None) for i in range(3)]
    a.ink(b, .052); a.shape(oval(.05, -1.22, .17, .17, wob=.08, seed=2), "#3fd0ff", .046)


def blower(a, u, t=0.0):
    """Paper blower at a beak: rolled up at u = 0, straight out at 1. Points to the right."""
    L = .35 + 2.3 * u; a.shape(rrect(0, -.10, .42, .20, .05), "#ffe23f", .044); b = smooth([(.40, -.10, "c"), (.40 + L, -.15 + .05 * math.sin(40 * t), "c"), (.40 + L, .15 + .05 * math.sin(40 * t), "c"), (.40, .10, "c")], k=.05); a.shape(b, "#ff4f8a", .046)
    with a.clip(b): [a.fill(rrect(.55 + .5 * i, -.3, .22, .6, 0), "#3fd0ff") for i in range(7)]
    a.ink(b, .046); r = .36 * (1 - u) + .09; a.shape(oval(.40 + L, -r * .5, r, r), "#ff4f8a", .046); a.ink(oval(.40 + L, -r * .5, r * .45, r * .45), .04)


def goggles(a, up=1.0):
    """Pilot's leather cap with goggles pushed up, for the boss (head at the origin)."""
    b = smooth([(-1.20, .42, "c"), (-1.22, -.40), (-.82, -1.10), (0, -1.34), (.82, -1.10), (1.22, -.40), (1.20, .42, "c"), (.98, .40, "c"), (1.00, -.28), (.50, -.56), (0, -.60), (-.50, -.56), (-1.00, -.28), (-.98, .40, "c")]); a.shape(b, "#8a5230", .062, shade="#3a1c0c", sa=.6, lite="#e0a070", la=.6); a.line([(0, -1.32), (0, -.62)], .04, "#3a1c0c", .7)
    y = -.86; a.line([(-1.10, y + .10), (1.10, y + .10)], .22, INK, taper=None); a.line([(-1.10, y + .10), (1.10, y + .10)], .14, "#3a2a22", taper=None)
    for s in (-1, 1): g = oval(s * .42, y, .40, .32); a.shape(g, "#9fe0f4", .070, shade="#2f7a9a", sa=.5, lite="#ffffff", la=.9); a.ink(oval(s * .42, y, .43, .35), .05, "#ffc81e"); a.line([(s * .42 - .18, y + .10), (s * .42 + .04, y - .14)], .07, "#ffffff", .9)


def shawl(a, t, wind=1.0, c="#ffffff", d="#9aa6cc"):
    """White pilot's scarf that flies backwards."""
    P = [(.3 + .62 * i, 1.10 + .22 * math.sin(7 * t - 1.1 * i) * (i / 3) - .10 * i * wind) for i in range(6)]; a.line(P, .52, INK, taper=(0, .1)); a.line(P, .40, c, taper=(0, .1)); b = smooth([(-.92, .88), (0, 1.14), (.92, .88), (.98, 1.20), (0, 1.52), (-.98, 1.20)]); a.shape(b, c, .056, shade=d, sa=.5)


def icicle(a, L=2.4, cut=0.0, gap=0.0):
    """A long icicle, lying, its middle at the origin. cut: broken in the middle."""
    def half(s): return smooth([(0, -.20, "c"), (s * L * .30, -.17), (s * L * .5, -.06 if s > 0 else -.19, "c"), (s * L * .5, .06 if s > 0 else .19, "c"), (s * L * .30, .15), (0, .20, "c")], k=.15)
    for s in (-1, 1):
        with a.at(s * gap, .25 * gap * gap, s * 16 * min(1, gap)):
            a.shape(half(s), "#d4f0ff", .050, shade="#6fb4dc", sa=.55, lite="#ffffff", la=1.0); a.line([(s * .15, -.07), (s * L * .38, -.05)], .05, "#ffffff", .9)
            if cut > 0: a.shape(poly([(0, -.24), (s * .14, -.10), (s * .04, 0), (s * .16, .10), (0, .24)]), "#ffffff", .03)


def snore(a, r, x=.0, y=.62):
    """A bubble out of his nose."""
    if r > .03: a.shape(oval(x + r * .7, y + r * .5, r, r), "#d8f4ff", .040, lite="#ffffff", la=1.0); a.fill(oval(x + r * .45, y + r * .2, r * .22, r * .16), "#ffffff")


def frostbird(a, t, look_=0.0):
    """The kingfisher, frozen to the spot in a lump of ice: only his eye moves."""
    C3.bird(a, t); a.shape(oval(.20, -.70, .20), "#ffffff", .046); a.shape(oval(.20 + .09 * look_, -.68, .085), INK, 0.0); b = smooth([(-1.05, 1.10, "c"), (-1.12, .2), (-.92, -1.05), (-.30, -1.55), (.50, -1.48), (1.05, -1.05), (2.05, -.85), (2.12, -.30), (1.15, .05), (.98, .65), (1.05, 1.10, "c")]); a.fill(b, "#bfeaff", .48); a.fill(op_and(b, smooth([(-1.0, .9), (-.9, -.9), (-.3, -1.4), (-.55, -.3), (-.6, .8)])), "#ffffff", .5); a.ink(b, .050, "#5f9fc8"); [a.line(q, .06, "#ffffff", .95) for q in ([(.5, -1.25), (.85, -1.0)], [(1.35, -.72), (1.75, -.62)], [(.72, .2), (.66, .7)])]
    [(a.fill(q, "#dff4ff"), a.ink(q, .045, "#5f9fc8")) for q in (smooth([(x - .13, 1.04, "c"), (x + .13, 1.04, "c"), (x, 1.10 + L, "c")], k=.1) for x, L in ((-.7, .30), (-.2, .46), (.35, .34), (.8, .5)))]


def flakes(a, pts, r=.10): [a.line([(x + r * math.cos(q), y + r * math.sin(q)), (x - r * math.cos(q), y - r * math.sin(q))], .045, "#ffffff", taper=None) for x, y in pts for q in (0, 1.047, 2.094)]
