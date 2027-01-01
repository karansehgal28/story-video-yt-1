"""Sheet of small frames: strip.py <out.jpg> <cols> <first> <last+1> [width]"""
import sys, cv2, numpy as np, os
sys.path.insert(0, "/home/claude/jet/bridge"); import plan
o, c, a, b = sys.argv[1], *map(int, sys.argv[2:5]); w = int(sys.argv[5]) if len(sys.argv) > 5 else 250; I = []
for i in range(a, b, 6):
    p = f"/home/claude/jet/bridge/mv/{i:05d}.jpg"; D = cv2.resize(cv2.imread(p), (w, w * 16 // 9), interpolation=cv2.INTER_AREA) if os.path.exists(p) else np.zeros((w * 16 // 9, w, 3), np.uint8); s = [q.id for q in plan.ORDER if q.t0 <= (i + .5) / 30][-1]
    cv2.putText(D, f"{s} {i}", (5, 18), 0, .55, (0, 0, 0), 3); cv2.putText(D, f"{s} {i}", (5, 18), 0, .55, (255, 255, 255), 1); I.append(D)
while len(I) % c: I.append(I[0] * 0)
cv2.imwrite(o, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
