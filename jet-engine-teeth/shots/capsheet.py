"""Small pictures with their captions, straight from the scene code. capsheet.py out.jpg t1,t2,... [scale] [tile width]"""
import os, sys
sys.path.insert(0, "/home/claude/jet/shots")
import cv2, numpy as np
import act, defs, film
from captions import Captions
if os.environ.get('HK'):
    film.PL = '/tmp/hk'
c = Captions(); o = []
ts = [float(q) for q in sys.argv[2].split(",")]; sc = float(sys.argv[3]) if len(sys.argv) > 3 else 0.42; tw = int(sys.argv[4]) if len(sys.argv) > 4 else 330
w, h = int(round(540 * sc)) * 2, int(round(960 * sc)) * 2
for t in ts:
    s = defs.at(t); P = film.frame(film.F(s, t, w, h), act.ACT[s.id])
    im = cv2.resize((np.clip(P, 0, 1) * 255 + 0.5).astype(np.uint8), (1080, 1920), interpolation=cv2.INTER_CUBIC)
    im = c.put(im.copy(), int(t * 30 + 1e-6))[..., ::-1]
    im = cv2.resize(im, (tw, tw * 16 // 9), interpolation=cv2.INTER_AREA).copy()
    cv2.putText(im, "%s %.2f" % (s.id, t), (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(im, "%s %.2f" % (s.id, t), (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    o.append(im)
cv2.imwrite(sys.argv[1], np.concatenate(o, 1), [cv2.IMWRITE_JPEG_QUALITY, 90])
