"""Contact sheets of a folder of small frames: sheet.py <folder> <out prefix> <width> <cols> <per sheet>"""
import cv2, glob, numpy as np, sys
sys.path.insert(0, '/home/claude/jet/bridge'); import plan
F = sorted(glob.glob(sys.argv[1] + '/*.jpg') + glob.glob(sys.argv[1] + '/*.png')); w, c, n = map(int, sys.argv[3:6]); T = []
for p in F:
    i = int(p[-9:-4]); im = cv2.resize(cv2.imread(p), (w, w * 16 // 9), interpolation=cv2.INTER_AREA); cv2.putText(im, plan.at(i / 30).id, (3, 14), 0, .42, (0, 255, 255), 1, cv2.LINE_AA); T.append(im)
for k in range(0, len(T), n):
    q = T[k:k + n]
    while len(q) % c: q.append(q[0] * 0)
    cv2.imwrite(f'{sys.argv[2]}{k // n}.jpg', np.vstack([np.hstack(q[j:j + c]) for j in range(0, len(q), c)]), [1, 86])
print(len(T))
