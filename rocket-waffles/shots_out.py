"""Single pictures for samples: shots_out.py <width> <folder> shot:u ..."""
import os, sys; A = sys.argv; sys.argv = A[:1]; os.environ.setdefault("NUMBA_NUM_THREADS", "2"); os.environ["SMALL"] = "1"; sys.path.insert(0, "/home/claude/jet/rkt")
import film6 as M, plan, cv2, numpy as np
from act6 import ACT
w = int(A[1]); h = w * 16 // 9; os.makedirs(A[2], exist_ok=True)
for a in A[3:]: i, u = a.split(":"); s = plan.S[i]; D = M.frame(M.F(s, s.t0 + float(u) * (s.t1 - s.t0), w, h), ACT[i]); cv2.imwrite(f"{A[2]}/{plan.ORDER.index(s) + 1:02d}_{i}.jpg", (np.clip(D, 0, 1)[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
