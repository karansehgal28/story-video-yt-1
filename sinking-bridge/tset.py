"""Quick look at sets with the cameras of the plan: tset.py <out.jpg> shot[:u] ...   (360 x 640, bare)"""
import sys, time; A = sys.argv; sys.argv = A[:1]; sys.path.insert(0, "/home/claude/jet/bridge")
import plan, setsb
import cv2, numpy as np
I = []
for a in A[2:]:
    i, u = (a.split(":") + [".5"])[:2]; t = time.time(); p = "/home/claude/jet/bridge/pv/t_%s.png" % i; setsb.render(plan.S[i], float(u), 360, 640, 6, p, still=True, thr=.12); im = cv2.imread(p); im = cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA); cv2.putText(im, a, (6, 24), 0, .7, (0, 0, 0), 4); cv2.putText(im, a, (6, 24), 0, .7, (255, 255, 255), 2); I.append(im); print(a, "%.1f" % (time.time() - t), flush=True); cv2.imwrite(A[1], np.hstack(I))
