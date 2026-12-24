"""Contact sheet with captions. sheet.py <frames dir> <out.jpg> <first> <last> <step> [columns] [tile width] [words 0/1]"""
import os, sys
sys.path.insert(0, "/home/claude/jet/shots")
import cv2, numpy as np
from captions import Captions
d, out, a, b, st = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
col = int(sys.argv[6]) if len(sys.argv) > 6 else 10
tw = int(sys.argv[7]) if len(sys.argv) > 7 else 200
wd = len(sys.argv) > 8 and sys.argv[8] == "1"
cap = Captions(); T = []
for i in range(a, b, st):
    p = f"{d}/{i:05d}.png"
    im = cv2.imread(p) if os.path.exists(p) else np.zeros((1920, 1080, 3), np.uint8)
    if wd and im.shape[0] == 1920:
        im = cap.put(im[..., ::-1].copy(), i)[..., ::-1]
    im = cv2.resize(im, (tw, tw * 16 // 9), interpolation=cv2.INTER_AREA).copy()
    cv2.putText(im, "%.2f" % (i / 30), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(im, "%.2f" % (i / 30), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
    T.append(im)
while len(T) % col:
    T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.concatenate([np.concatenate(T[k:k + col], 1) for k in range(0, len(T), col)], 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
