"""Test pictures: still7.py <width> <out.jpg> <cols> shot:u ...      (BARE=1: without the acting)"""
import sys, os, time; A = sys.argv; sys.argv = A[:1]; os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "2")); os.environ.setdefault("SMALL", "1"); sys.path.insert(0, "/home/claude/jet/bnk")
import film7 as M, plan
import cv2, numpy as np
cv2.setNumThreads(int(os.environ.get("TH", "2")))
if os.environ.get("BARE"): ACT = {}
else: from act7 import ACT
w = int(A[1]); h = w * 16 // 9 // 2 * 2; I = []
for a in A[4:]:
    i, u = (a.split(":") + ["0.5"])[:2]; s = plan.S[i]; t = s.t0 + float(u) * (s.t1 - s.t0); t0 = time.time()
    try: D = M.frame(M.F(s, t, w, h), ACT.get(i, lambda f: None))
    except Exception:
        import traceback; traceback.print_exc(); D = np.zeros((h, w, 3))
    D = (np.clip(D, 0, 1) * 255).astype(np.uint8).copy()
    if os.environ.get("CAP"):
        from captions7 import Captions
        CAPT = globals().setdefault("_CP", None) or Captions(); globals()["_CP"] = CAPT; b = cv2.resize(D, (1080, 1920)); D = cv2.resize(np.ascontiguousarray(CAPT.put(b, int(t * plan.FPS))), (w, h), interpolation=cv2.INTER_AREA)
    D = D[..., ::-1].copy(); cv2.putText(D, a, (8, 26), 0, .75, (0, 0, 0), 4); cv2.putText(D, a, (8, 26), 0, .75, (255, 255, 255), 2); I.append(D); print(a, round(time.time() - t0, 2), flush=True)
c = int(A[3])
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(A[2], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
