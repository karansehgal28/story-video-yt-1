"""Full-size single frames: one4.py <outdir> shot:u ... (finished look with captions if captions4 is there)."""
import sys, os, time; A = sys.argv; sys.argv = A[:1]; os.environ.setdefault("NUMBA_NUM_THREADS", "2"); sys.path.insert(0, "/home/claude/jet/car")
import cv2, numpy as np
cv2.setNumThreads(2)
import film4 as M, act4, plan
try:
    import act4b
except ImportError: pass
os.makedirs(A[1], exist_ok=True)
for a in A[2:]:
    i, u = (a.split(":") + ["0.5"])[:2]; s = plan.S[i]; t0 = time.time(); f = M.F(s, s.t0 + float(u) * (s.t1 - s.t0), 1080, 1920); D = M.frame(f, act4.ACT[i]); p = f"{A[1]}/{i}_{int(float(u) * 100):02d}.png"; cv2.imwrite(p, (np.clip(D, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 3]); print(a, round(time.time() - t0, 1), flush=True)
