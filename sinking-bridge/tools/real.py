"""Finished frames, words on, for the samples page: real.py [shot:u ...]  -> page/pics/<nn>_<shot>.jpg   (all pictures that have the frame; default moment .6)"""
import os, sys; sys.path.insert(0, "/home/claude/jet/bridge")
import cv2, plan
from captions8 import Captions
U = dict(a.split(":") for a in sys.argv[1:]); C = Captions(); n = 0; R = "/home/claude/jet/bridge/"
for k, s in enumerate(plan.ORDER):
    i = int((s.t0 + float(U.get(s.id, .6)) * (s.t1 - s.t0)) * 30); p = f"{R}frames/{i:05d}.png"
    if not os.path.exists(p): continue
    im = C.put(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB), i); cv2.imwrite(f"{R}page/pics/{k + 1:02d}_{s.id}.jpg", cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), (720, 1280), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88]); n += 1
print(n, "pictures")
