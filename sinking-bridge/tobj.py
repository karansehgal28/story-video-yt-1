"""Test pictures of the ship and the car."""
import sys; A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world", "/home/claude/jet/shots"]
import time, cv2, numpy as np
from kit3d import *
import gtown as GT, tallship as TS, carb as CB
I = []
for k in A[1:]:
    reset(); import town as TW; TW._B.clear(); GT.sky(); t = time.time()
    if k[0] == "s": TS.ship(k == "sb"); c = dict(loc=(70, 95, 12), target=(0, 2, 33), lens=27, roll=0); sun((-.5, -.5, -.7), 5, "#ffeccc", .7)
    elif k == "sr": pass
    else: CB.car(k == "kh"); box((20, 20, .1), (0, 0, -.05), mat=surf("gg", "#8a8f96", .7)); c = dict(loc=(4.4, 7.0, 4.6), target=(0, -.1, .8), lens=40, roll=0); sun((-.5, -.5, -.7), 5, "#ffeccc", .7)
    cycles(540, 800 if k[0] == "s" else 540, 10, 5, 3, 3, 4); bpy.context.scene.cycles.adaptive_threshold = .1; set_cam(c).data.clip_end = 30000; p = "/home/claude/jet/bridge/pv/o_%s.png" % k; render(p); im = cv2.imread(p); I.append(im if k[0] == "s" else cv2.copyMakeBorder(im, 0, 260, 0, 0, 0)); print(k, "%.1f" % (time.time() - t), flush=True)
cv2.imwrite("/home/claude/jet/bridge/pv/obj.jpg", np.hstack(I))
