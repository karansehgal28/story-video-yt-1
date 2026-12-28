"""Quick look at finished frames: look.py out.jpg cols width i i i ..."""
import sys, cv2, numpy as np
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [cv2.resize(cv2.imread(f"/home/claude/jet/sub/frames/{int(i):05d}.png"), (w, w * 16 // 9), interpolation=cv2.INTER_AREA) for i in sys.argv[4:]]
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 90])
