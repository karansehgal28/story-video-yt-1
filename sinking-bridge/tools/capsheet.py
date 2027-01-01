"""Finished frames with the words on them, one per picture: capsheet.py out.jpg cols width u shot ..."""
import sys, os; sys.path.insert(0,"/home/claude/jet/bridge")
import cv2, numpy as np, plan
from captions6 import Captions
out, cols, w, u = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]); ids = sys.argv[5:] or [s.id for s in plan.ORDER]
cap = Captions(); T = []
for id in ids:
    s = plan.S[id]; i = int((s.t0 + u * (s.t1 - s.t0)) * 30); p = f"/home/claude/jet/bridge/frames/{i:05d}.png"
    if not os.path.exists(p): continue
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); im = np.ascontiguousarray(cap.put(im, i)); im = cv2.resize(im, (w, w * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(im, id, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 0), 2, cv2.LINE_AA); T.append(im)
while len(T) % cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.concatenate([np.concatenate(T[k:k + cols], 1) for k in range(0, len(T), cols)], 0)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); print(len(T))
