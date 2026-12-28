"""sheet.py out.jpg cols width img...  -> contact sheet"""
import sys, cv2, numpy as np
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [cv2.imread(p) for p in sys.argv[4:]]; I = [i for i in I if i is not None]; I = [cv2.resize(i, (w, round(i.shape[0] * w / i.shape[1])), interpolation=cv2.INTER_AREA) for i in I]; h = max(i.shape[0] for i in I)
I = [np.pad(i, ((0, h - i.shape[0]), (0, 0), (0, 0))) for i in I]; I += [np.zeros_like(I[0])] * (-len(I) % c); cv2.imwrite(o, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 88])
