"""Water on test plates."""
import sys, time, os; A = sys.argv; sys.argv = A[:1]; os.environ["NUMBA_NUM_THREADS"] = "4"; sys.path[:0] = ["/home/claude/jet/bridge", "/home/claude/jet/comp"]
import json, cv2, numpy as np, look, fast, water as WT
from cam import Cam
I = []
for k in A[2:]:
    p = "/home/claude/jet/bridge/plates_s/%s/00" % k; c = Cam(**json.load(open(p + ".json"))["cam"]); e = look.load(p + ".exr"); L, z = e["rgb"].astype(np.float32), e["z"].astype(np.float32); t = time.time(); L, z = WT.water(L, z, c, 3.0); t1 = time.time(); D = fast.agx(fast.bloom(np.ascontiguousarray(L), 1.5, .09), .30); g = (D @ np.array([.3, .59, .11], np.float32))[..., None]; D = np.clip(g + (D - g) * 1.16, 0, 1); I.append((D[..., ::-1] * 255).astype(np.uint8)); print(k, L.shape, "%.2f" % (t1 - t))
cv2.imwrite(A[1], np.hstack([cv2.resize(i, (480, 853)) for i in I]))
