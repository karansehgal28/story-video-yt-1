"""The two roads over the canal.  his() and boss(): one empty each, origin = middle of the road's surface, the canal is crossed along x."""
import math, sys
sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/car", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
from dims import *


def _wrap(fn):
    a = set(bpy.data.objects); fn(); e = bpy.data.objects.new("rt", None); bpy.context.scene.collection.objects.link(e)
    for o in bpy.data.objects:
        if o not in a and o is not e and o.parent is None: o.parent = e
    return e


def _rail(M, L, y, post, bar, h=1.05, step=1.55):
    n = int(2 * L / step); xs = np.linspace(-L + .12, L - .12, n + 1)
    for x in xs: box((.13, .13, h), (x, y, h / 2), mat=post, bevel=.02); ball(.085, (x, y, h + .05), post, seg=12)
    for z, r in ((h - .06, .045), (h * .64, .026), (h * .36, .026)): rod((-L + .1, y, z), (L - .1, y, z), r, bar, n=10)


def his():
    """The bridge that sinks: nothing above the road, only a white railing."""
    import gtown as GT; M = GT.mats(); teal = surf("b_teal", "#18a0a8", .36, coat=.4, dirt=.10, var=.05); rd = surf("b_road", "#4c5058", .62, dirt=.18, var=.10, scale=.6, scratch=.2); wp = M["wp"]; yl = M["yel"]; L, H = EL, EH

    def go():
        box((2 * L, 2 * H, .24), (0, 0, -.12), mat=rd, bevel=.02)
        for s in (-1, 1): box((2 * L, .95, .16), (0, s * (H - .48), .08), mat=M["cap"], bevel=.03); box((2 * L, .16, .20), (0, s * (H - 1.02), .10), mat=yl, bevel=.03); _rail(M, L, s * (H - .14), M["blu"], wp); box((2 * L, .16, ET - .1), (0, s * (H - .05), -.10 - (ET - .1) / 2), mat=teal, bevel=.02); box((2 * L, .30, .14), (0, s * (H - .05), -ET + .02), mat=teal, bevel=.02); [box((.12, .10, ET - .25), (x, s * (H + .05), -.12 - (ET - .2) / 2), mat=teal, bevel=.01) for x in np.linspace(-L + .3, L - .3, 13)]
        for x in np.arange(-L + 1.3, L - 1, 2.6): box((1.4, .17, .012), (x, 0, .006), mat=wp, bevel=0)
        for s in (-1, 1): box((.5, 2 * H, .05), (s * (L - .25), 0, .012), mat=yl, bevel=0); [box((.5, .32, .056), (s * (L - .25), y, .012), mat=M["dark"], bevel=0) for y in np.arange(-H + 1.3, H - 1, .9)]
        for x in np.linspace(-L + .5, L - .5, 9): box((.18, 2 * H - .3, ET - .3), (x, 0, -.2 - (ET - .3) / 2), mat=teal, bevel=.01)
        for s in (-1, 1): box((.5, 1.0, .5), (s * (L + .02), 5.0, -.5), mat=teal, bevel=.05) if False else None
    return _wrap(go)


def boss():
    """The bridge that lifts: red, with arches of steel over the road's edges."""
    import gtown as GT; M = GT.mats(); rd = surf("b_road", "#4c5058", .62, dirt=.18, var=.10, scale=.6, scratch=.2); R_ = M["redp"]; L, H = TX - 1.0, BH

    def go():
        box((2 * L, 2 * H, .24), (0, 0, -.12), mat=rd, bevel=.02)
        for s in (-1, 1):
            box((2 * L, .8, .14), (0, s * (H - .4), .07), mat=M["cap"], bevel=.03); box((2 * L, .20, 1.5), (0, s * H, -.85), mat=R_, bevel=.02); box((2 * L, .46, .14), (0, s * H, -1.6), mat=R_, bevel=.02); box((2 * L, .40, .14), (0, s * H, -.06), mat=R_, bevel=.02); [box((.12, .34, 1.4), (x, s * (H + .05), -.85), mat=R_, bevel=.01) for x in np.linspace(-L + .3, L - .3, 15)]; _rail(M, L, s * (H - .08), R_, M["wp"])
        for x in np.arange(-L + 1.3, L - 1, 2.6): box((1.4, .17, .012), (x, 0, .006), mat=M["wp"], bevel=0)
        for x in np.linspace(-L + .5, L - .5, 10): box((.20, 2 * H, 1.1), (x, 0, -.8), mat=R_, bevel=.01)
        for s in (-1, 1): box((.7, 2 * TY + 1.2, .8), (s * (L - .1), 0, -.9), mat=R_, bevel=.04); [cyl(.28, .5, (s * (L + .35), q * (TY + .3), -.5), (90, 0, 0), M["steel"], n=24, bevel=.03) for q in (-1, 1)]; [rod((s * (TX - .25), q * TY, -.5), (s * (TX - .25), q * TY, .5), .05, M["dark"]) for q in (-1, 1)]
    return _wrap(go)
