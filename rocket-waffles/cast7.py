"""New drawings of the rocket film: blue teeth, pen, waffles (to eat and of metal), fork, the bill, calculator, toy rocket, syrup man, waitress, newsreader, fisherman, people at the beach."""
import inspect, math, sys
sys.path[:0] = ["/home/claude/jet/art", "/home/claude/jet/comp", "/home/claude/jet/car"]
sys.path += ["/home/claude/jet/train", "/home/claude/jet/sub"]
import skia
import rig
import cast4 as C
import cast5 as C5
from ink import *
from rig import GLOVE, SKIN, SKIN_SH, capsule, layer, layer_boot, limb, union

# ------------------------------------------------------------------ the boss's teeth: blue once he has bitten his pen
rig.TEETH = "#ffffff"
if not hasattr(rig, "_old_mouth"):
    rig._old_mouth, rig._old_face = rig.mouth, rig.boss_face; exec(compile(inspect.getsource(rig.mouth).replace('"#ffffff"', 'TEETH'), "rig_mouth7", "exec"), rig.__dict__)

    def _bf(a, p):
        k = p.get("ink", 0); rig.TEETH = "#5a80ff" if k else "#ffffff"; rig._old_face(a, p); rig.TEETH = "#ffffff"
        if k:
            for x, y, r in ((.34, 1.00, .075), (.44, 1.07, .035), (-.50, .98, .050)): a.fill(oval(x, y, r, r * .85), "#2f50d8", .95)
            a.line([(.33, 1.02), (.345, 1.02 + .20 * k)], .070, "#2f50d8", taper=(.1, .5))
    rig.boss_face = _bf
mouth = rig.mouth
BLUE = "#2f55d6"


def pen(a, part=0):
    """Blue pen along +x, middle at the origin.  part 0 = whole, -1 = back half, 1 = front half with the tip."""
    x0, x1 = (-.62 if part <= 0 else .03), (.62 if part >= 0 else -.03); b = rrect(x0, -.075, x1 - x0, .15, .035); a.shape(b, BLUE, .046, shade="#14246a", sa=.6, sdx=.01, sdy=.05, sblur=.03, lite="#b8c8ff", la=.9)
    if part >= 0: t = poly([(.60, -.07), (.80, -.018), (.80, .018), (.60, .07)]); a.shape(t, "#f0d27a", .036)
    if part <= 0: a.shape(rrect(-.70, -.085, .12, .17, .03), "#e8edf6", .036); a.line([(-.60, -.12), (-.18, -.12)], .045, "#e8edf6", taper=None)
    if part: s = -part; x = .03 if part > 0 else -.03; a.fill(poly([(x, -.08), (x + s * .07, -.03), (x + s * .01, .01), (x + s * .08, .05), (x, .08)]), "#14246a")


def ink_splash(a, u, n=9):
    """Blue drops that fly out of his mouth."""
    for i in range(n): q = math.radians(-160 + 200 * i / (n - 1) + 9 * math.sin(5 * i)); d = (.25 + .95 * u * (.7 + .3 * math.sin(3 * i))); r = .10 * (1 - .6 * u) * (.7 + .4 * math.sin(7 * i + 1)); x, y = d * math.cos(q), d * math.sin(q) + .9 * u * u; a.fill(oval(x, y, r * 1.35 + .02, r * 1.35 + .02), "#101a4a"); a.fill(oval(x, y, r, r), BLUE); a.fill(oval(x - .3 * r, y - .3 * r, r * .3), "#c8d6ff")


# ------------------------------------------------------------------ waffles
def grid_holes(w, h, nx, ny, rim, bar_):
    cw, ch = (w - 2 * rim - (nx - 1) * bar_) / nx, (h - 2 * rim - (ny - 1) * bar_) / ny
    return [rrect(-w / 2 + rim + i * (cw + bar_), -h / 2 + rim + j * (ch + bar_), cw, ch, min(cw, ch) * .16) for i in range(nx) for j in range(ny)], cw, ch


def food(a, w=1.0, h=None, bite=0, syrup=0.0, nx=4, ny=4):
    """A real waffle seen from the front; w x h head units, middle at the origin."""
    h = h or w; o = rrect(-w / 2, -h / 2, w, h, .15 * w); H, cw, ch = grid_holes(w, h, nx, ny, .10 * w, .055 * w)
    if bite: o = op_sub(o, union([oval(w / 2 - .02 + .02 * k, -h / 2 + .10 * h + .15 * h * k, .13 * w) for k in range(3)]))
    a.lin(o, (-w / 2, -h / 2), (w / 2, h / 2), ["#ffd27a", "#f0a63c", "#c9741c"], [0, .5, 1])
    with a.clip(o):
        for q in H: a.fill(q, "#b8651a"); a.fill(xf(q, dx=.030 * w, dy=.034 * w), "#e0923a")
        if syrup > 0: s = smooth([(-.36 * w, -.30 * h), (0, -.40 * h), (.34 * w, -.26 * h), (.36 * w, .10 * h), (.24 * w, .12 * h), (.22 * w, (.12 + .30 * syrup) * h), (.12 * w, (.12 + .30 * syrup) * h), (.08 * w, .16 * h), (-.10 * w, .20 * h), (-.14 * w, (.18 + .22 * syrup) * h), (-.24 * w, (.18 + .22 * syrup) * h), (-.30 * w, .06 * h)]); a.fill(s, "#8a3a0c", .80); a.line([(-.20 * w, -.26 * h), (.12 * w, -.30 * h)], .05 * w, "#ffd9a0", .8, taper=(.3, .3))
    a.ink(o, .060)


def metal(a, w=1.0, h=1.16, arm_=True, lw=.055):
    """The metal waffle, flat to us: you can look through it."""
    o = smooth([(-w / 2, h / 2, "c"), (-w / 2, -h / 2 + .16 * w, "c"), (-w / 2 + .16 * w, -h / 2, "c"), (w / 2 - .16 * w, -h / 2, "c"), (w / 2, -h / 2 + .16 * w, "c"), (w / 2, h / 2, "c")]); H, cw, ch = grid_holes(w, h, 4, 5, .085 * w, .050 * w); fr = o
    for q in H: fr = op_sub(fr, q)
    if arm_: a.shape(rrect(-.20 * w, h / 2 - .02, .40 * w, .22 * w, .03), "#aeb8c4", lw, shade="#5a6472", sa=.6, lite="#ffffff", la=.7)
    for q in H: a.ink(q, lw * .8)
    a.lin(fr, (-w / 2, -h / 2), (w / 2, h / 2), ["#ffe08a", "#f0a63a", "#b8661a"], [0, .45, 1])
    for q in H: a.ink(q, lw * .42)
    a.ink(o, lw)


def fork(a, L=1.5):
    """Handle along +y down from the hand, tines up."""
    a.line([(0, .25), (0, -.62)], .17, INK, taper=None); a.line([(0, .24), (0, -.60)], .085, "#dfe6ee", taper=None); b = smooth([(-.21, -1.22, "c"), (-.20, -.86), (0, -.62), (.20, -.86), (.21, -1.22, "c")], closed=False); a.ink(b, .16, INK, bias=0); [a.line([(x, -1.24), (x, -.84)], .135, INK, taper=None) for x in (-.21, -.07, .07, .21)]; a.ink(b, .070, "#eef3f8", bias=0); a.fill(oval(0, -.78, .13, .12), "#eef3f8"); [a.line([(x, -1.22), (x, -.84)], .055, "#eef3f8", taper=None) for x in (-.21, -.07, .07, .21)]


def knife(a):
    b = smooth([(-.10, -.10, "c"), (-.11, -1.10), (-.02, -1.32, "c"), (.12, -1.10), (.12, -.10, "c")]); a.shape(b, "#e6edf4", .050, shade="#8a97a8", sa=.6, sdx=.05, sdy=.02, sblur=.03, lite="#ffffff"); a.shape(rrect(-.11, -.16, .23, .52, .06), "#3a2b34", .048)


def banana(a, L=2.2, r=.34):
    """Standing upright like a rocket."""
    b = smooth([(-.05, -L / 2, "c"), (.10, -L / 2, "c"), (.17, -L / 2 + .28), (r + .06, -.35), (r + .02, .35), (.10, L / 2 - .10), (-.10, L / 2, "c"), (-.24, L / 2 - .14), (-r + .12, .35), (-r + .10, -.30), (-.13, -L / 2 + .30)]); a.shape(b, "#ffd93a", .060, shade="#c98a12", sa=.6, sdx=.12, sdy=.04, sblur=.07, lite="#fff6b8", la=.9); a.fill(rrect(-.07, -L / 2 - .06, .18, .16, .03), "#6a4a1c"); a.line([(.06, -L / 2 + .36), (.15, -.1), (.08, L / 2 - .32)], .030, "#c98a12", taper=(.3, .3)); a.fill(oval(-.12, L / 2 - .07, .09, .07), "#5a3a16")


def dish(a, plate_=True, syrup=0.0, gone=0, s=1.0):
    """THE ROCKET as served: a banana with four waffles, seen from above.  gone = how many waffles are eaten."""
    if plate_:
        o = oval(0, .05, 2.05, 1.95); a.shape(o, "#ffffff", .066, shade="#a8b4cc", sa=.6, sdx=.12, sdy=.16, sblur=.12); a.ink(oval(0, .05, 1.62, 1.54), .030, "#c0cadc")
    P = [(-.92, -.50, -24), (.92, -.50, 24), (-.80, .62, 24), (.80, .62, -24)]
    for i, (x, y, q) in enumerate(P):
        if i >= 4 - gone: continue
        with a.at(x, y, q): food(a, .92, .92, syrup=syrup)
    with a.at(0, .02): banana(a, 2.7, .36)


# ------------------------------------------------------------------ money things
def roll(a, r=.42, t=0.0):
    """End of the bill, still rolled up."""
    a.shape(oval(0, 0, r), "#fffaf0", .056, shade="#c8b99a", sa=.6, sdx=.08, sdy=.10, sblur=.07); P = [((.05 + r * .86 * i / 40) * math.cos(i * .42 + t), (.05 + r * .86 * i / 40) * math.sin(i * .42 + t)) for i in range(40)]; a.line(P, .036, "#8a7a5c", taper=None)


def bill(a, w=1.5, h=2.2, fold=True):
    a.shape(rrect(-w / 2, -h / 2, w, h, .04), "#fffaf0", .056, shade="#d8c8a4", sa=.5, sdx=.08, sdy=.10, sblur=.08); a.text("BILL", 0, -h / 2 + .50, .42, "#b01a12"); a.text("1 ROCKET", 0, -h / 2 + 1.02, .32, "#1c1c22"); [a.line([(-w * .36, y), (w * (.36 if k % 2 else .20), y)], .045, "#b8ab90", taper=None) for k, y in enumerate((-h / 2 + 1.25, -h / 2 + 1.43, -h / 2 + 1.61))]; a.text("PAY!", 0, h / 2 - .16, .34, "#b01a12")


def calc(a, s="612 YEARS", k=1.0):
    """Big pocket calculator, middle at the origin."""
    b = rrect(-1.25, -1.55, 2.5, 3.1, .22); a.shape(b, "#39465e", .070, shade="#141a28", sa=.6, sdx=.10, sdy=.12, sblur=.10, lite="#8fa4cc", la=.7); sc = rrect(-1.05, -1.32, 2.1, .84, .10); a.lin(sc, (0, -1.3), (0, -.5), ["#c9e6b4", "#a4cc8c"]); a.ink(sc, .050)
    n, _, u = s.partition(" "); a.text(n, -.36, -.68, .74, "#1c2a18"); a.text(u, .60, -.70, .33, "#1c2a18")
    for j in range(4):
        for i in range(4): c = "#f0651c" if i == 3 else "#e8edf4"; a.shape(rrect(-1.05 + .545 * i, -.24 + .43 * j, .46, .33, .07), c, .036, shade="#7a8498", sa=.5, sdx=.03, sdy=.05, sblur=.03)


def magnifier(a, r=.62):
    a.line([(r * .72, r * .72), (r * 1.7, r * 1.7)], .27, INK, taper=None); a.line([(r * .78, r * .78), (r * 1.66, r * 1.66)], .17, "#a8502a", taper=None); a.fill(oval(0, 0, r), "#dff4ff", .30); a.ink(oval(0, 0, r), .17, INK, bias=0); a.ink(oval(0, 0, r), .090, "#d9e0e8", bias=0); a.line([(-r * .55, -r * .25), (-r * .28, -r * .55)], .07, "#ffffff", .9, taper=(.3, .3))


def toy(a, L=1.5, waf=False, col="#eef2f6"):
    """Toy rocket, feet at y = 0, tip up."""
    for s in (-1, 1): a.shape(poly([(s * .20, -.42), (s * .52, 0), (s * .36, 0), (s * .18, -.20)]), "#d8261c", .044)
    b = smooth([(-.25, -.12, "c"), (-.26, -L * .66), (0, -L, "c"), (.26, -L * .66), (.25, -.12, "c")]); a.shape(b, col, .054, shade="#7f8da4", sa=.6, sdx=.09, sdy=.03, sblur=.05, lite="#ffffff")
    with a.clip(b): a.fill(rrect(-.4, -L - .1, .8, .12 + L * .22, 0), "#d8261c"); a.fill(rrect(-.4, -.50, .8, .10, 0), "#d8261c")
    a.ink(b, .054); a.shape(oval(0, -L * .52, .10), "#7fc4e4", .036)
    if waf:
        for s in (-1, 1):
            with a.at(s * .48, -L * .62): food(a, .40, .40, nx=3, ny=3)


def toy_ship(a, w=2.4):
    h = smooth([(-w / 2, 0, "c"), (w / 2, 0, "c"), (w / 2 - .22, .42, "c"), (-w / 2 + .22, .42, "c")]); a.shape(h, "#2b3a50", .056, shade="#0f1622", sa=.5, lite="#8fa4cc", la=.6); a.shape(rrect(-w / 2 - .04, -.09, w + .08, .15, .04), "#ffc41f", .046); a.text("SHIP", 0, .35, .26, "#ffffff")


def plane(a, col="#fffaf0"):
    """Paper plane flying to the right; made of the bill."""
    a.shape(poly([(1.0, 0), (-.9, -.52), (-.62, -.02)]), col, .048, shade="#d8c8a4", sa=.4); a.shape(poly([(1.0, 0), (-.62, -.02), (-.70, .34)]), "#e2d4b2", .048); a.shape(poly([(1.0, 0), (-.70, .34), (-.95, .16)]), col, .048); a.line([(-.62, -.22), (-.10, -.12)], .05, "#b01a12", taper=None); a.line([(-.52, -.12), (.05, -.05)], .035, "#8a7a5c", taper=None)


# ------------------------------------------------------------------ people
def _arms(a, H, col, dark, S0=(.66, 1.30), props=None, front=(), w=.24, glove=True, only=None, k=.75):
    for s in (-1, 1):
        if only is not None and s != only: continue
        S_ = (s * S0[0], S0[1]); E = H.get(s, (s * .95, 2.55)); K = ((S_[0] + E[0]) / 2 + s * .34, (S_[1] + E[1]) / 2 + .22); limb(a, [S_, K, E], .155); a.shape(capsule(S_[0], S_[1], S_[0] + (K[0] - S_[0]) * k, S_[1] + (K[1] - S_[1]) * k, w + .01, w), col, .050, shade=dark, sa=.5)
        if props and s in props:
            with a.at(*E): props[s](a)
        rig.fist(a, E[0], E[1], math.degrees(math.atan2(E[1] - K[1], E[0] - K[0])), s, .95)


def syrupman(a, t=0.0, turn=0.0, hands=None, props=None, lid=.42, m="flat", tilt=0.0, walk=None):
    """The one customer: serious, brown suit, maple leaf on his hat; feet at 4.9."""
    for s in (-1, 1):
        fx = s * .36 + (0 if walk is None else .45 * math.sin(2 * math.pi * walk + (0 if s > 0 else math.pi))); fy = 4.62 - (0 if walk is None else .20 * max(0, math.cos(2 * math.pi * walk + (0 if s > 0 else math.pi)))); a.shape(capsule(s * .32, 3.1, fx, fy - .26, .26, .23), "#6a4326", .052, shade="#3a2212", sa=.5); layer_boot(a, "syr", fx, fy, s if walk is None else (turn or 1), "#2a1a12", "#120a06", None, .94, shine=True)
    b = smooth([(0, .90), (.50, .94), (.90, 1.25), (.96, 2.3), (.88, 3.45, "c"), (-.88, 3.45, "c"), (-.96, 2.3), (-.90, 1.25), (-.50, .94)]); a.shape(b, "#8a5a32", .064, shade="#4a2c14", sa=.6, sdx=.13, sdy=.11, sblur=.10, lite="#d8a878", la=.6); a.shape(poly([(-.34, .90), (.34, .90), (0, 2.05)]), "#fffaf0", .040); a.shape(poly([(-.10, 1.02), (.10, 1.02), (.13, 1.75), (0, 1.95), (-.13, 1.75)]), "#d8541c", .034)
    for s in (-1, 1): a.shape(poly([(s * .34, .88), (s * .66, 1.10), (s * .05, 2.16)]), "#7a4c28", .042)
    a.line([(0, 2.16), (0, 3.42)], .036, taper=None); [a.fill(oval(.12, y, .05), "#3a2212") for y in (2.45, 2.85)]; _arms(a, hands or {}, "#8a5a32", "#4a2c14", (.74, 1.32), props, k=.92, w=.25)
    with a.at(0, .6, tilt):
        with a.at(.10 * turn, -.6):
            C.head(a); x0 = .14 * turn
            for s in (-1, 1): a.shape(smooth([(s * .99, .16, "c"), (s * 1.05, -.40), (s * .86, -.60), (s * .82, -.14)]), "#5a4634", .05); rig.eye(a, s * .36 + x0, -.02, .11, .155, lid=lid, tilt=0, skin=SKIN, low=.3, w=.055, ext=1.7); a.line([(s * .16 + x0, -.30), (s * .60 + x0, -.31)], .10, "#5a4634", taper=(.15, .3))
            mouth(a, m, x0, .52, .5, .8, t); a.fill(oval(x0 * 1.3, .20, .11, .09), "#ffc9b4"); a.ink(oval(x0 * 1.3, .20, .11, .09), .034)
            a.shape(smooth([(-.92, -.60, "c"), (-.84, -1.42), (-.3, -1.58), (0, -1.46), (.3, -1.58), (.84, -1.42), (.92, -.60, "c")]), "#8a5a32", .060, shade="#4a2c14", sa=.6, sdx=.10, sdy=.10, sblur=.08); a.shape(rrect(-.90, -.86, 1.80, .26, .02), "#d8541c", .044); a.shape(smooth([(-1.42, -.54), (0, -.72), (1.42, -.54), (1.2, -.40), (0, -.52), (-1.2, -.40)]), "#7a4c28", .054)
            with a.at(.55, -.95, 10): leaf_(a, .28)


def leaf_(a, r, c="#e8641c"): P = [(0, -1), (.18, -.62), (.42, -.74), (.36, -.32), (.72, -.44), (.66, -.22), (.98, -.10), (.70, .14), (.78, .34), (.36, .32), (.08, .36), (.06, .74), (-.06, .74), (-.08, .36), (-.36, .32), (-.78, .34), (-.70, .14), (-.98, -.10), (-.66, -.22), (-.72, -.44), (-.36, -.32), (-.42, -.74), (-.18, -.62)]; a.shape(poly([(x * r, y * r) for x, y in P]), c, .036)


HAIR, HAIRD = "#b8482a", "#6a2212"


def _fem(a, t, turn, m, lid, happy=0.0, tears=0.0, hair=HAIR, hd=HAIRD, op=None):
    C.head(a); x0 = .13 * turn
    for s in (-1, 1):
        if happy > .5: a.line([(s * .52 + x0, -.02), (s * .36 + x0, -.16), (s * .20 + x0, -.02)], .062)
        else: rig.eye(a, s * .36 + x0, -.05, .115, .165, lid=lid, tilt=s * -6, skin=SKIN, low=0, w=.055, ext=1.7); [a.line([(s * (.46 + .05 * q) + x0, -.18 + .05 * q), (s * (.58 + .06 * q) + x0, -.27 + .06 * q)], .040, taper=(.1, .5)) for q in (0, 1)]
        a.fill(oval(s * .60 + x0, .22, .19, .12), "#ff7a6a", .42, blur=.05); a.line([(s * .20 + x0, -.38 - .05 * happy), (s * .54 + x0, -.38 - .02 * happy)], .055, hd, taper=(.2, .2))
        if tears: a.shape(oval(s * .66 + x0, .06 + .16 * ((t * 2 + .5 * s) % 1), .07, .10), "#9fe0ff", .030)
    if m: mouth(a, m, x0, .44, op if op is not None else .55 + .45 * math.sin(11 * t), .95, t, tongue="#ff5a78")


def waitress(a, t=0.0, turn=0.0, hands=None, props=None, m="smile", lid=.18, tilt=0.0, stand=True, walk=None, front=()):
    """Diner uniform, feet at 4.9."""
    for s in (-1, 1): fx = s * .32 + (0 if walk is None else .42 * math.sin(2 * math.pi * walk + (0 if s > 0 else math.pi))); limb(a, [(s * .30, 3.2), ((s * .32 + fx) / 2 + .02, 3.95), (fx, 4.62)], .15); layer_boot(a, "wai", fx, 4.62, s, "#fbfbf8", "#9aa6c4", None, .84)
    b = smooth([(0, .90), (.42, .94), (.70, 1.22), (.62, 2.1), (.98, 3.55, "c"), (0, 3.68), (-.98, 3.55, "c"), (-.62, 2.1), (-.70, 1.22), (-.42, .94)]); a.shape(b, "#7ad0c4", .062, shade="#2f7f78", sa=.6, sdx=.12, sdy=.10, sblur=.09, lite="#e8fffa", la=.6); a.shape(smooth([(-.44, 1.5, "c"), (.44, 1.5, "c"), (.42, 2.1), (.66, 3.30, "c"), (0, 3.42), (-.66, 3.30, "c"), (-.42, 2.1)]), "#ffffff", .046, shade="#b0bcd4", sa=.4)
    for s in (-1, 1): a.shape(poly([(0, 1.22), (s * .46, .90), (s * .58, 1.22)]), "#ffffff", .040)
    a.shape(rrect(-.62, 2.06, 1.24, .16, .03), "#e2483a", .036); H = hands or {}; back_ = [s for s in (-1, 1) if s not in front]
    for s in back_: _arms(a, H, "#7ad0c4", "#2f7f78", (.58, 1.28), props, only=s, k=.55)
    with a.at(0, .6, tilt):
        with a.at(.10 * turn, -.6):
            a.shape(oval(-.05 - .2 * turn, -1.18, .46, .40), HAIR, .056, shade=HAIRD, sa=.6, lite="#ff9a7a", la=.6); a.shape(smooth([(-1.10, .30), (-1.16, -.55), (-.5, -1.20), (.5, -1.20), (1.16, -.55), (1.10, .30), (.86, .55), (-.86, .55)]), HAIR, .058, shade=HAIRD, sa=.6); _fem(a, t, turn, m, lid); a.shape(smooth([(-1.03, -.02, "c"), (-.96, -.74), (-.35, -1.12), (.42, -1.10), (.96, -.72), (1.03, -.02, "c"), (.78, -.44), (.20, -.66), (-.42, -.52), (-.80, -.36)]), HAIR, .054, shade=HAIRD, sa=.5, lite="#ff9a7a", la=.6); a.shape(smooth([(-.55, -.92, "c"), (-.48, -1.24), (0, -1.36), (.48, -1.24), (.55, -.92, "c"), (0, -1.02)]), "#ffffff", .046, shade="#b0bcd4", sa=.4); [a.shape(oval(s * 1.02, .26, .075), "#e2483a", .030) for s in (-1, 1)]
    for s in front: _arms(a, H, "#7ad0c4", "#2f7f78", (.58, 1.28), props, only=s, k=.55)


def reader(a, t=0.0, laugh=1.0, turn=0.0, tilt=0.0):
    """Newsreader who can't finish her sentence; desk edge at y = 2.6."""
    b = smooth([(0, .90), (.46, .94), (.84, 1.25), (.92, 2.7, "c"), (-.92, 2.7, "c"), (-.84, 1.25), (-.46, .94)]); a.shape(b, "#e2483a", .062, shade="#8a1c14", sa=.6, sdx=.12, sdy=.10, sblur=.09, lite="#ffb0a0", la=.6); a.shape(poly([(-.32, .90), (.32, .90), (0, 1.9)]), "#fffaf0", .040); [a.shape(poly([(s * .32, .88), (s * .62, 1.06), (s * .04, 2.0)]), "#c8382c", .042) for s in (-1, 1)]; H = {-1: (-.62, 2.30), 1: (.55, 1.62 - .10 * abs(math.sin(9 * t)))}
    _arms(a, H, "#e2483a", "#8a1c14", (.66, 1.30), k=.9)
    with a.at(0, .6, tilt):
        with a.at(.10 * turn, -.6): a.shape(smooth([(-1.16, .62), (-1.30, -.30), (-.72, -1.22), (.60, -1.26), (1.30, -.32), (1.18, .62), (.84, .74), (-.84, .74)]), "#f2c14a", .058, shade="#a8701c", sa=.6, lite="#fff0b0", la=.7); _fem(a, t, turn, "yell", .2, 1.0, 1.0, "#f2c14a", "#a8701c", .45 + .45 * abs(math.sin(9 * t))); a.shape(smooth([(-1.03, .05, "c"), (-1.0, -.74), (-.3, -1.16), (.5, -1.12), (1.0, -.66), (1.04, .10, "c"), (.86, -.36), (.52, -.66), (-.10, -.48), (-.70, -.60), (-.88, -.30)]), "#f2c14a", .054, shade="#a8701c", sa=.5, lite="#fff0b0", la=.8)


def fisher(a, t=0.0, turn=0.0, hands=None, props=None, m="o", shock=0.0, tilt=0.0):
    """Old man with a bucket hat and a vest; feet at 4.9."""
    C5.guest(a, 2, t, turn, hands, m, tilt, shock, stand=True); a.shape(poly([(-.80, 1.10), (-.34, .96), (-.24, 3.3), (-.80, 3.3)]), "#8a9a5a", .046, shade="#4a5a2a", sa=.5); a.shape(poly([(.80, 1.10), (.34, .96), (.24, 3.3), (.80, 3.3)]), "#8a9a5a", .046, shade="#4a5a2a", sa=.5); H = hands or {}
    for s, fn in (props or {}).items():
        with a.at(*H[s]): fn(a)
    if hands: _arms(a, H, "#f2b63c", "#a8660f", k=.75)
    with a.at(0, .6, tilt):
        with a.at(.10 * turn, -.6): a.shape(smooth([(-.92, -.50, "c"), (-.80, -1.20), (0, -1.36), (.80, -1.20), (.92, -.50, "c")]), "#d8c48a", .056, shade="#8a7440", sa=.5); a.shape(smooth([(-1.36, -.26), (-.92, -.62), (0, -.72), (.92, -.62), (1.36, -.26), (.9, -.36), (0, -.46), (-.9, -.36)]), "#d8c48a", .054, shade="#8a7440", sa=.5)


def behind(a, kind=0, t=0.0, hands=None, tilt=0.0, hat=False, long=False):
    """Somebody at the beach from behind, looking up; feet at 4.9. long: the bald man of C5.guest(2), who turns round: long shirt, brown boots."""
    c, d = C5.SHIRTS[kind % 6]; HC = ("#2b2430", "#6b4a2e", "#8d8a99", "#3a2a22", "#b5542a", "#3b3a52")[kind % 6]; sh = ("#3f66b8", "#f4f0e4", "#e2483a", "#2f7f86", "#5a78d8", "#c98a42")[kind % 6]
    for s in (-1, 1): limb(a, [(s * .34, 3.5 - .3 * long), (s * .36, 4.0 - .1 * long), (s * .36, 4.62)], .16); layer_boot(a, "guest%d" % (kind % 3) if long else "beh%d" % (kind % 3), s * .36, 4.62, s, ("#5f3a26", "#2a2433", "#7a2f22")[kind % 3] if long else ("#c98a42", "#2a2433", "#f4f0e4")[kind % 3], "#1a1016" if long else "#5a3a1c", None, .90 if long else .80)
    if not long: a.shape(smooth([(-.80, 3.0, "c"), (.80, 3.0, "c"), (.86, 3.86, "c"), (.08, 3.86, "c"), (0, 3.5, "c"), (-.08, 3.86, "c"), (-.86, 3.86, "c")]), sh, .052, shade="#1a1a2a", sa=.35)
    y_ = 3.6 if long else 3.2; b = smooth([(0, .90), (.46, .94), (.78, 1.25), (.84, 2.2), (.80, y_, "c"), (-.80, y_, "c"), (-.84, 2.2), (-.78, 1.25), (-.46, .94)]); a.shape(b, c, .062, shade=d, sa=.6, sdx=.12, sdy=.10, sblur=.09, lite="#ffffff", la=.35); H = hands or {}
    with a.at(0, .6, tilt):
        with a.at(0, -.6):
            [a.shape(oval(s * 1.0, .10, .14, .20), SKIN, .046) for s in (-1, 1)]; C.head(a)
            if hat: C5.straw_hat(a) if False else (a.shape(oval(0, -.30, 1.42, 1.06), "#ecc878", .056, shade="#a87a30", sa=.5), a.shape(oval(0, -.42, .84, .66), "#f6dc98", .046), a.ink(oval(0, -.40, .88, .70), .07, "#e2483a", bias=0))
            elif long: a.shape(smooth([(-1.05, .34, "c"), (-1.09, -.30), (-.98, -.52), (-.62, -.16), (0, -.02), (.62, -.16), (.98, -.52), (1.09, -.30), (1.05, .34, "c"), (.6, .68), (0, .76), (-.6, .68)]), HC, .056, shade="#0a0a14", sa=.35, lite="#ffffff", la=.35)
            else: a.shape(smooth([(-1.04, .30, "c"), (-1.08, -.50), (-.5, -1.18), (.5, -1.18), (1.08, -.50), (1.04, .30, "c"), (.6, .66), (0, .74), (-.6, .66)]), HC, .056, shade="#0a0a14", sa=.35, lite="#ffffff", la=.35)
    _arms(a, H, c, d)


if __name__ == "__main__":
    import numpy as np, cv2
    def sheet(fn, w=6.5, h=8.0, oy=2.0): A = Art(w, h, w / 2, oy, 60, "#8fb4c8"); fn(A); q = A.premul(); return q[..., :3]
    at_ = lambda f, y=2.0, s=1.0: (lambda a: (a.c.translate(0, y), a.c.scale(s, s), f(a)))
    B = lambda **k: (lambda a: rig.painter("boss", rig.pose("boss", ink=1, **k))(a))
    L = [B(mouth="yell", open=.7, flush=.6), B(mouth="grin"), lambda a: syrupman(a, .2, .4, {1: (1.2, 1.6)}), lambda a: waitress(a, .2, .5, {1: (1.2, 1.5)}), lambda a: reader(a, .3), lambda a: fisher(a, .2, -.6, {1: (.7, 1.9)}, shock=1), lambda a: behind(a, 1, .2, {1: (.8, -1.0)}), lambda a: behind(a, 4, hat=True)]
    M_ = [at_(dish, 2, 1.4), at_(lambda a: food(a, 2, 2, syrup=1)), at_(lambda a: metal(a, 2.2, 2.55)), at_(lambda a: (fork(a), a.c.translate(1, 0), knife(a), a.c.translate(-2.2, .8), pen(a), a.c.translate(0, .6), pen(a, -1), a.c.translate(.4, 0), pen(a, 1)), 1.5), at_(calc), at_(lambda a: (toy(a), a.c.translate(0, .2), toy_ship(a), a.c.translate(0, 1.6), plane(a)), 1.5), at_(bill), at_(magnifier, 2, 1.4)]
    im = np.vstack([np.hstack([sheet(f) for f in L]), np.hstack([sheet(f) for f in M_])]); cv2.imwrite("/home/claude/jet/rkt/pv/cast7.jpg", im[..., ::-1])
