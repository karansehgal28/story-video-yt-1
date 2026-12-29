"""The little open car of the picture with the hand in the wind.  Nose = +y, z = 0 where the wheels stand."""
import math, sys
sys.path[:0] = ["/home/claude/jet/world"]
import numpy as np
from kit3d import *
import kit3d as K
import rocket as RK
WY1, WY0, WR_, TX = 1.28, -1.22, .33, .72


def roadster():
    red = surf("rdred", "#e8452c", .22, coat=1.0, dirt=.05, var=.03); cream = surf("rdcream", "#fbf1da", .35, coat=.5, dirt=.05); ch = surf("rdchr", "#e8edf2", .10, metal=1.0, dirt=.02); lea = surf("rdlea", "#f3e2c0", .5, coat=.2, dirt=.08); dk = surf("rddk", "#241f26", .6, dirt=.1); rub = surf("rdrub", "#1b1a1d", .7, dirt=.15); wh = surf("rdwh", "#f7f4ec", .5, dirt=.06); lamp = surf("rdlamp", "#fff6da", .1, coat=1.0, dirt=0); tail = surf("rdtail", "#b0140c", .2, coat=1.0, dirt=0)

    def shape(rows, mat, name):
        R = []; t = np.linspace(0, 2 * math.pi, 56, endpoint=False)
        for y, hw, z0, z1, n in rows: c, s = np.cos(t), np.sin(t); R.append(np.stack([np.sign(c) * np.abs(c) ** (2 / n) * hw, np.full_like(t, y), (z0 + z1) / 2 + np.sign(s) * np.abs(s) ** (2 / n) * (z1 - z0) / 2], 1))
        a = [[tuple(R[0].mean(0))] * 56]; b = [[tuple(R[-1].mean(0))] * 56]; return rows_mesh(np.concatenate([np.array(a), np.array(R), np.array(b)]), name, [mat], smooth=50, flip=False)

    def go():
        shape([(2.02, .30, .42, .66, 2.4), (1.98, .50, .34, .74, 2.6), (1.80, .68, .28, .84, 3), (1.30, .80, .25, .92, 3.6), (.72, .83, .24, .96, 4.2), (.52, .84, .24, .95, 5), (.40, .84, .24, .86, 6), (.0, .85, .24, .84, 6), (-.70, .85, .24, .85, 6), (-.86, .84, .24, .95, 5), (-1.3, .80, .26, .96, 3.8), (-1.75, .68, .32, .88, 3), (-1.98, .48, .40, .78, 2.5), (-2.03, .30, .46, .70, 2.4)], red, "rd")
        for s in (-1, 1):
            for y, L in ((WY1, .62), (WY0, .66)):                          # fenders
                q = np.linspace(-1, 1, 15); shape([(y + L * v, .02 + .17 * math.sqrt(max(0, 1 - v * v)), .30 + .10 * abs(v), .36 + .42 * math.sqrt(max(0, 1 - v * v)), 3) for v in q[::-1]], red, "fen").location.x = s * .74
                cyl(.40, .20, (s * .83, y, WR_), (0, 90, 0), dk, n=44)
                o = RK.lathe([(-.10, .20), (-.11, .27), (-.09, WR_ - .02), (-.05, WR_), (.05, WR_), (.09, WR_ - .02), (.11, .27), (.10, .20)], rub, "x", 56, smooth=60); o.location = (s * .86, y, WR_)
                o = RK.lathe([(.0, .275), (.02, .272), (.03, .20), (.02, .195)], wh, "x", 56, smooth=60); o.location = (s * .955, y, WR_); o.scale = (s, 1, 1); o = RK.lathe([(-.02, .20), (.035, .19), (.03, .15), (.05, .10), (.075, .05), (.08, .0)], ch, "x", 56, smooth=60); o.location = (s * .945, y, WR_); o.scale = (s, 1, 1)
            box((.03, 2.9, .035), (s * .865, .02, .55), mat=ch, bevel=.012); rod((s * .87, -.55, .74), (s * .87, -.72, .74), .018, ch); box((.012, .012, .50), (s * .853, .48, .58), mat=dk, bevel=0); box((.012, .012, .50), (s * .853, -.80, .58), mat=dk, bevel=0)
            ball(.135, (s * .56, 1.86, .74), ch, scale=(1, .75, 1)); ball(.115, (s * .56, 1.93, .74), lamp, scale=(1, .6, 1)); ball(.085, (s * .56, -1.90, .72), tail, scale=(1, .7, 1)); rod((s * .74, .56, .95), (s * .90, .58, 1.04), .012, ch); ball(.075, (s * .92, .56, 1.05), ch, scale=(1, .5, .8))
            box((.10, 1.18, .07), (s * .775, -.14, .865), mat=lea, bevel=.03, seg=3)
        box((1.42, 1.14, .02), (0, -.14, .855), mat=dk, bevel=0); [box((.60, .20, .52), (s * .36, -.60, .96), (-10, 0, 0), lea, .08, 4) for s in (-1, 1)]; box((1.46, .10, .10), (0, .44, .90), mat=dk, bevel=.04)
        W_ = [(-.68, .58, .93), (.68, .58, .93), (.62, .36, 1.32), (-.62, .36, 1.32)]; tube([(-.70, .58, .92), (-.63, .36, 1.32), (.63, .36, 1.32), (.70, .58, .92)], .022, ch); mesh("wsg", W_, [(0, 1, 2, 3)], surf("rdglass", "#dff2f8", .03, coat=1.0, dirt=0, spec=.8)) if False else None
        for y, z in ((2.06, .40), (-2.06, .44)): box((1.36, .09, .12), (0, y, z), mat=ch, bevel=.04, seg=3)
        [box((.44 - .05 * abs(k), .03, .022), (0, 2.03, .56 + .05 * k), mat=ch, bevel=.008) for k in range(-1, 2)]
    return RK.group("roadster", go)


if __name__ == "__main__":
    reset(); world_gradient("#dcecf6", "#5fa6e4", "#c8b89a", 1.1); sun((.5, .5, -.72), 4.5, "#ffe9c6", .8); box((60, 60, .2), (0, 0, -.1), mat=surf("gr", "#8a8a90", .8), bevel=0); e = roadster(); e.rotation_euler = (0, 0, math.radians(-90))
    cycles(720, 480, 16, 5, 3, 4, 4); set_cam(dict(loc=(-.6, 5.6, 1.45), target=(0, 0, .8), lens=36, roll=0)); render("/home/claude/jet/rkt/pv/car.png")
