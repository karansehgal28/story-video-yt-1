"""Finished pictures without words, cuts included. make8.py <first> <last+1> <out dir> [scale] [every] [jpg]  (skips frames that exist)"""
import math, os, sys, time
if __name__ == "__main__": os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/wing")
import cv2, numpy as np
import filmw as M, actw, motionw as motion, plan, actw2
FPS = plan.FPS; N = int(round(plan.END * FPS)); D, W_, P_ = "dissolve", "whip", "push"
# how the cut INTO a picture is softened: (kind, frames, direction). Pictures that are not listed start with a hard cut.
TR = {"02": (D, 4), "03": (W_, 6, 1), "04": (D, 7), "05": (D, 6), "06": (W_, 6, 1), "07": (W_, 6, -1), "08": (D, 6), "09": (P_, 4), "10": (D, 7), "11": (P_, 4), "12": (D, 6), "13": (P_, 4), "13b": (W_, 6, 1), "14": (D, 7), "15": (P_, 4),
      "16": (W_, 5, 1), "17": (D, 5), "18": (P_, 4), "19": (W_, 5, -1), "20": (W_, 4, 1), "21": (D, 6), "22": (P_, 4), "23": (D, 6), "24": (D, 5), "25": (W_, 5, 1), "26": (D, 3), "27": (D, 6), "28": (W_, 5, 1), "29": (D, 5),
      "31": (D, 5), "32": (W_, 6, -1), "33": (W_, 5, 1), "34": (D, 4), "35": (D, 7), "36": (P_, 4), "37": (W_, 6, 1), "38": (P_, 4), "39": (D, 6), "41": (D, 4)}
import types
sys.path.append("/home/claude/jet/car")
_src = open("/home/claude/jet/car/make4.py").read(); _a = _src.index("def smear("); _b = _src.index("def seam("); _c = _src.index("def grain("); _d = _src.index('if __name__ == "__main__":\n    cv2.setNumThreads')
exec(_src[_a:_b]); exec(_src[_b:_d])


def one(s, t, w, h, strict=True): return M.frame(M.F(s, t, w, h, strict), actw.ACT[s.id])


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
