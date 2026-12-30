"""sample.py out.jpg cols width shot:u ...  finished pictures (full quality) side by side, with words"""
import os, sys; sys.path.insert(0, "/home/claude/jet/bnk")
import cv2, numpy as np, make7 as M, plan
from captions7 import Captions
cap = Captions(); I = []; w = int(sys.argv[3]); S = {s.id: s for s in plan.ORDER}
for q in sys.argv[4:]:
    a, u = q.split(":"); s = S[a]; n = int((s.t0 + float(u) * (s.t1 - s.t0)) * plan.FPS); im = np.ascontiguousarray(M.grain(M.picture(n), n)); cap.put(im, n); I.append(cv2.resize(im, (w, w * 16 // 9), interpolation=cv2.INTER_AREA)); print(q, n, flush=True)
c = int(sys.argv[2]); I += [np.full_like(I[0], 255)] * (-len(I) % c); g = np.full((I[0].shape[0], 14, 3), 255, np.uint8); R = [np.hstack(sum([[x, g] for x in I[k:k + c]], [])[:-1]) for k in range(0, len(I), c)]; G = np.full((14, R[0].shape[1], 3), 255, np.uint8); cv2.imwrite(sys.argv[1], np.vstack(sum([[r, G] for r in R], [])[:-1])[..., ::-1], [1, 93])
