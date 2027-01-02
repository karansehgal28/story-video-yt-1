import sys, time, math
A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/wing"]
import planew as PW
from kit3d import *
import kit3d as K, cv2, numpy as np
V = dict(a=(dict(kind="his", gear=True, infl=.0), (7.5, 9.5, 3.4), (1.2, .3, 1.7), 40), b=(dict(kind="his", infl=1.0, blades=False), (8.6, 6.6, 3.2), (3.4, .6, 1.5), 40), c=(dict(kind="boss", gear=True), (-8.5, 8.5, 3.2), (-.8, 0, 1.8), 36), d=(dict(kind="boss", ice_=1.0, over=.5, bodyice=1.0, blades=False), (-7.5, 9.5, 3.6), (-1.0, 0, 1.8), 36), e=(dict(kind="boss", ice_=1.6, over=1.0), (-6.4, 4.4, 2.5), (-3.2, .6, 1.6), 30), f=(dict(kind="his", infl=0.0, ice_=.5), (5.4, 4.0, 2.1), (3.2, .9, 1.45), 30))
I = []
for k in A[1].split(","):
    t = time.time(); reset(); kw, loc, tgt, lens = V[k]; PW.plane(**kw); box((200, 200, .2), (0, 0, -.1 if kw.get("gear") else -30), mat=surf("sn", "#eef4fa", .8), bevel=0); sun(Vector((-.55, -.5, -.55)), 4.5, "#ffe2b8", 1.0); world_gradient("#dfeaf6", "#5f9fe0", "#aebfd2", 1.0); cycles(560, 760, 24, bounces=5); camera(loc, tgt, lens, sensor=36); p = f"/home/claude/jet/wing/pv/p_{k}.png"; K.render(p); I.append(cv2.imread(p)); print(k, round(time.time() - t, 1), flush=True)
cv2.imwrite("/home/claude/jet/wing/pv/plane.jpg", np.hstack(I))
