"""One sheet of finished frames: look.py <out.jpg> <columns> shot:u,u,u shot:u ..."""
import sys, os, cv2, numpy as np
sys.path.insert(0, "/home/claude/jet/bridge"); import plan
out, c = sys.argv[1], int(sys.argv[2]); I = []; W = 2000 // c
for a in sys.argv[3:]:
    id, us = a.split(":"); s = plan.S[id]
    for u in us.split(","):
        p = f"/home/claude/jet/bridge/frames/{int((s.t0 + (s.t1 - s.t0) * float(u)) * 30):05d}.png"
        if os.path.exists(p): I.append(cv2.resize(cv2.imread(p), (W, W * 16 // 9), interpolation=cv2.INTER_AREA))
        else: print("missing", id, u)
while len(I) % c: I.append(I[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]))
