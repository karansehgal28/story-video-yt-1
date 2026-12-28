"""Clean sample sheet for Karan: sample.py out.jpg cols width shot:u ..."""
import sys, os; A = sys.argv; sys.argv = A[:1]; os.environ.setdefault("NUMBA_NUM_THREADS", "2"); os.environ.setdefault("SMALL", "1")
import film5 as M, plan, act5, cv2, numpy as np
cv2.setNumThreads(2); c, w = int(A[2]), int(A[3]); h = w * 16 // 9 // 2 * 2; I = []
for a in A[4:]:
    i, u = (a.split(":") + ["0.5"])[:2]; s = plan.S[i]; D = M.frame(M.F(s, s.t0 + float(u) * (s.t1 - s.t0), w, h), act5.ACT[i]); I.append(cv2.copyMakeBorder((np.clip(D, 0, 1)[..., ::-1] * 255).astype(np.uint8), 5, 5, 5, 5, cv2.BORDER_CONSTANT, value=(20, 20, 20)))
cv2.imwrite(A[1], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [cv2.IMWRITE_JPEG_QUALITY, 91])
