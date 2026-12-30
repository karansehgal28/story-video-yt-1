"""strip.py out.jpg first last : four small pictures of every shot, cuts and words included"""
import os, sys; sys.path.insert(0, "/home/claude/jet/bnk")
import cv2, numpy as np, make7 as M, plan
from captions7 import Captions
O = plan.ORDER[int(sys.argv[2]):int(sys.argv[3])]; T = []
for s in O:
    n0, n1 = int(np.ceil(s.t0 * 30 - 1e-6)), int(np.ceil(s.t1 * 30 - 1e-6)); r = []
    for n in (n0 + 1, n0 + (n1 - n0) * 35 // 100, n0 + (n1 - n0) * 62 // 100, n1 - 3):
        im = M.picture(n, 270, 480, strict=False); im = np.ascontiguousarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); cv2.putText(im, f"{s.id} {n}", (4, 14), 0, .45, (255, 255, 0), 1, cv2.LINE_AA); r.append(im)
    T.append(np.hstack(r))
while len(T) % 2: T.append(np.zeros_like(T[0]))
g = np.zeros((480, 10, 3), np.uint8); cv2.imwrite(sys.argv[1], np.vstack([np.hstack([T[i], g, T[i + 1]]) for i in range(0, len(T), 2)])[..., ::-1], [1, 88])
