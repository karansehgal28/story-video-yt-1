"""Finished frames with their words as samples for the page: pics.py [shot ...] (all finished ones when none is named)"""
import os, sys; sys.path.insert(0, "/home/claude/jet/bridge")
import cv2, numpy as np, plan, glob
from captions6 import Captions
U = {"01": .35, "02": .55, "03": .8, "04": .9, "05": .6, "06": .7, "08": .75, "09": .6, "10": .85, "11": .4, "12": .75, "13": .8, "14": .9, "15": .6, "16": .7, "17": .62, "18": .55, "19": .75, "21": .7, "21b": .85, "22": .5, "24": .6, "25": .8, "26": .7, "27": .6, "31b": .7, "34": .8, "35": .6, "36": .5, "37": .4, "38": .7, "38b": .4, "39": .5, "41": .6, "43": .6, "44": .62, "46": .7, "46c": .6, "47": .75, "48": .8, "49": .4, "50": .7}
cap = Captions(); O = "/home/claude/jet/bridge/page/pics/"; n = 0
for k, s in enumerate(plan.ORDER):
    if sys.argv[1:] and s.id not in sys.argv[1:]: continue
    i = int((s.t0 + U.get(s.id, .6) * (s.t1 - s.t0)) * 30); p = f"/home/claude/jet/bridge/frames/{i:05d}.png"
    if not os.path.exists(p): continue
    im = np.ascontiguousarray(cap.put(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB), i)); im = cv2.resize(im, (720, 1280), interpolation=cv2.INTER_AREA); cv2.imwrite(f"{O}{k + 1:02d}_{s.id}.jpg", im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88]); n += 1; print(f"{k + 1:02d}_{s.id}", end=" ")
print("\n", n, "samples")
