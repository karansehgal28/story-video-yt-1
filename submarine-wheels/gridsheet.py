"""Bare pictures with a pixel grid (1080 x 1920 numbers), to place the cast."""
import os, sys; A = sys.argv; sys.argv = A[:1]; os.environ.setdefault("SMALL", "1"); os.environ["NUMBA_NUM_THREADS"] = "2"
import film5 as M, plan, cv2, numpy as np
cv2.setNumThreads(2); w, h = 270, 480; I = []
for i in A[3:]:
    s = plan.S[i]; t = (s.t0 + s.t1) / 2
    try: D = M.frame(M.F(s, t, w, h), lambda f: None)
    except Exception as e: print(i, e); D = np.zeros((h, w, 3))
    D = (np.clip(D, 0, 1)[..., ::-1] * 255).astype(np.uint8).copy()
    for q in range(1, 5): D[:, q * 54] = D[:, q * 54] // 2 + 90
    for q in range(1, 10): D[q * 48] = D[q * 48] // 2 + 90; cv2.putText(D, str(q * 192), (1, q * 48 - 2), 0, .28, (255, 255, 255), 1)
    cv2.putText(D, i, (200, 18), 0, .6, (0, 0, 0), 3); cv2.putText(D, i, (200, 18), 0, .6, (0, 255, 255), 1); I.append(D)
c = int(A[2])
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(A[1], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 90])
