"""Finished pictures without words, cuts included. make6.py <first> <last+1> <out dir> [scale] [every] [jpg]  (skips frames that exist)"""
import math, os, sys, time
if __name__ == "__main__": os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/rkt")
import cv2, numpy as np
import film6 as M, act6, motion6 as motion, plan
FPS = plan.FPS; N = int(round(plan.END * FPS)); D, W_, P_ = "dissolve", "whip", "push"
# how the cut INTO a picture is softened: (kind, frames, direction). Pictures that are not listed start with a hard cut.
TR = {"02": (D, 4), "02b": (W_, 6, 1), "03": (P_, 5), "04": (P_, 4), "05": (W_, 6, 1), "06": (P_, 5), "07": (W_, 7, 1), "08": (P_, 5), "09": (W_, 6, 1), "10": (D, 5), "11": (D, 5), "12": (P_, 5), "13": (W_, 7, -1), "14": (W_, 6, -1), "15": (D, 4), "16": (W_, 6, 1), "17": (P_, 4), "18": (D, 5), "19": (W_, 6, -1), "20": (W_, 7, 1), "21": (W_, 7, -1), "21b": (P_, 4),
      "22": (D, 5), "23": (W_, 6, 1), "24": (P_, 5), "25": (D, 6), "26": (D, 6), "27": (D, 5), "28": (W_, 6, 1), "29": (P_, 4), "30": (W_, 6, -1), "31": (P_, 4), "31b": (W_, 6, 1), "32": (D, 6), "33": (P_, 5), "34": (D, 5), "35": (P_, 5), "36": (D, 4), "37": (W_, 6, 1), "38": (W_, 7, 1), "38b": (D, 4), "39": (W_, 6, 1),
      "41": (D, 5), "42": (P_, 5), "43": (W_, 6, 1), "44": (D, 5), "45": (P_, 5), "46": (W_, 6, -1), "46b": (P_, 4), "46c": (P_, 4), "47": (D, 4), "48": (P_, 4), "49": (W_, 5, 1), "50": (W_, 5, -1)}
import types
sys.path.append("/home/claude/jet/car")
_src = open("/home/claude/jet/car/make4.py").read(); _a = _src.index("def smear("); _b = _src.index("def seam("); _c = _src.index("def grain("); _d = _src.index('if __name__ == "__main__":\n    cv2.setNumThreads')
exec(_src[_a:_b]); exec(_src[_b:_d])


def one(s, t, w, h, strict=True): return M.frame(M.F(s, t, w, h, strict), act6.ACT[s.id])


if __name__ == "__main__":
    cv2.setNumThreads(int(os.environ.get("TH", "1"))); a, b, d = int(sys.argv[1]), min(N, int(sys.argv[2])), sys.argv[3]; sc = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; st = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    w, h = int(round(540 * sc)) * 2, int(round(960 * sc)) * 2; jpg = len(sys.argv) > 6; os.makedirs(d, exist_ok=True)
    for i in range(a, b, st):
        p = f"{d}/{i:05d}" + (".jpg" if jpg else ".png")
        if os.path.exists(p): continue
        q = time.time()
        try: I = grain(picture(i, w, h, strict=not jpg), i)
        except Exception as e: print(i, need(i), "FAILED", repr(e)[:300], flush=True); continue
        cv2.imwrite(p, I[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88] if jpg else [cv2.IMWRITE_PNG_COMPRESSION, 1]); print(i, need(i), "%.2fs" % (time.time() - q), flush=True)
