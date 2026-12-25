"""Finds sudden jumps: motion between neighbouring pictures that is far from the motion just before and after. jumps.py <frames dir> [first last+1]"""
import os, sys
sys.path.insert(0, "/home/claude/jet/shots")
import cv2, numpy as np
import make
import timemap
d = sys.argv[1]
a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, make.N)
cv2.setNumThreads(1)
g = {}
def small(i):
    p = f"{d}/{i:05d}.png"
    if not os.path.exists(p):
        return None
    if i not in g:
        g[i] = cv2.GaussianBlur(cv2.resize(cv2.imread(p), (216, 384), interpolation=cv2.INTER_AREA), (0, 0), 1.0).astype(np.float32)
        g.pop(i - 4, None)
    return g[i]
D = {}
for i in range(a + 1, b):
    p, q = small(i - 1), small(i)
    if p is not None and q is not None:
        D[i] = float(np.abs(p - q).mean())
cut = {int(round(timemap.new(T) * 30)): v for T, v in make.TR.items()}
for i in sorted(D):
    near = [abs(i - c) <= max(1, v[1] // 2 + 1) for c, v in cut.items()]
    if any(near):
        continue
    v = [D[j] for j in (i - 3, i - 2, i - 1, i + 1, i + 2, i + 3) if j in D]
    if v and D[i] > 2.0 and D[i] > 2.1 * (np.median(v) + 0.4):
        print("frame %d (%.2f s) moves %.1f, neighbours %.1f" % (i, i / 30, D[i], np.median(v)))
print("checked", len(D))
