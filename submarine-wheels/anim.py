"""Contact sheets of a folder of small frames: anim.py <dir> <out prefix> [cols] [per sheet] [width]"""
import glob, sys
import cv2, numpy as np
d, o = sys.argv[1:3]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 14; n = int(sys.argv[4]) if len(sys.argv) > 4 else 84; w = int(sys.argv[5]) if len(sys.argv) > 5 else 150
F = sorted(glob.glob(d + "/*.jpg") + glob.glob(d + "/*.png"))
for s in range(0, len(F), n):
    I = []
    for p in F[s:s + n]:
        im = cv2.resize(cv2.imread(p), (w, w * 16 // 9), interpolation=cv2.INTER_AREA); t = p.split("/")[-1][:5]; cv2.putText(im, t, (4, 14), 0, .42, (0, 0, 0), 3); cv2.putText(im, t, (4, 14), 0, .42, (255, 255, 255), 1); I.append(im)
    while len(I) % c: I.append(np.zeros_like(I[0]))
    cv2.imwrite(f"{o}{s // n}.jpg", np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 88])
print(len(F))
