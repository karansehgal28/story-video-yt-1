"""Sample pictures for the page: samples.py <width> shot:u ...  -> page/pics/<nn>_<shot>.jpg"""
import sys, os; A = sys.argv; sys.argv = A[:1]; os.environ.setdefault("SMALL", "1"); os.environ.setdefault("NUMBA_NUM_THREADS", "1"); sys.path.insert(0, "/home/claude/jet/bridge")
import film8 as M, plan
from act8 import ACT
import cv2, numpy as np
cv2.setNumThreads(1); w = int(A[1]); h = w * 16 // 9 // 2 * 2
for a in A[2:]:
    i, u = a.split(":"); s = plan.S[i]; t = s.t0 + float(u) * (s.t1 - s.t0); D = M.frame(M.F(s, t, w, h), ACT[i]); n = [q.id for q in plan.ORDER].index(i) + 1; cv2.imwrite("/home/claude/jet/bridge/page/pics/%02d_%s.jpg" % (n, i), (np.clip(D, 0, 1)[..., ::-1] * 255).astype(np.uint8), [1, 88]); print(a, flush=True)
