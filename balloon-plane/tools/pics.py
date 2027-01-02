"""Finished frames with their words as samples for the page: pics.py [shot ...] (all finished ones when none is named)"""
import os, sys; sys.path.insert(0, "/home/claude/jet/wing")
import cv2, numpy as np, plan, glob
from captions9 import Captions
U = {"01": .25, "02": .5, "03": .4, "04": .5, "05": .5, "06": .5, "07": .75, "08": .6, "09": .5, "10": .7, "11": .8, "12": .6, "13": .5, "13b": .75, "14": .5, "15": .4, "16": .6, "17": .5, "18": .7, "19": .4, "20": .35, "21": .7, "22": .35, "23": .6, "24": .8, "25": .5, "26": .45, "27": .7, "28": .85, "29": .8, "30": .3, "31": .5, "32": .9, "33": .6, "34": .7, "35": .55, "36": .7, "37": .5, "38": .3, "39": .7, "40": .35, "41": .85, "42": .3}
cap = Captions(); O = "/home/claude/jet/wing/page/pics/"; n = 0
for k, s in enumerate(plan.ORDER):
    if sys.argv[1:] and s.id not in sys.argv[1:]: continue
    i = int((s.t0 + U.get(s.id, .6) * (s.t1 - s.t0)) * 30); p = f"/home/claude/jet/wing/frames/{i:05d}.png"
    if not os.path.exists(p): continue
    im = np.ascontiguousarray(cap.put(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB), i)); im = cv2.resize(im, (720, 1280), interpolation=cv2.INTER_AREA); cv2.imwrite(f"{O}{k + 1:02d}_{s.id}.jpg", im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88]); n += 1; print(f"{k + 1:02d}_{s.id}", end=" ")
print("\n", n, "samples")
