"""Finished pictures without words, cuts included. make7.py <first> <last+1> <out dir> [scale] [every] [jpg]  (skips frames that exist)"""
import math, os, sys, time
if __name__ == "__main__": os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/ship")
import cv2, numpy as np
import film7 as M, act7, motion7 as motion, plan
FPS = plan.FPS; N = int(round(plan.END * FPS)); D, W_, P_ = "dissolve", "whip", "push"
# how the cut INTO a picture is softened: (kind, frames, direction). Pictures that are not listed start with a hard cut.
TR = {"02": (D, 3), "03": (W_, 6, 1), "03b": (P_, 4), "04": (D, 6), "04b": (P_, 5), "05": (W_, 6, -1), "06": (W_, 6, 1), "07": (D, 6), "08": (W_, 7, -1), "09": (W_, 6, -1), "10": (W_, 6, 1), "11": (D, 5), "11b": (P_, 5), "12": (W_, 6, 1), "13": (W_, 6, -1),
      "14": (D, 7), "15": (P_, 4), "16": (W_, 6, -1), "17": (D, 5), "17b": (P_, 5), "18": (D, 4), "19": (W_, 5, 1), "19b": (W_, 5, -1), "20": (D, 5), "21": (D, 7), "22": (D, 6), "22b": (P_, 4), "23": (D, 3), "24": (P_, 4), "25": (D, 5), "25b": (P_, 5), "26": (D, 6), "27": (D, 6),
      "28": (D, 6), "28b": (P_, 5), "29": (D, 6), "30": (P_, 5), "31": (W_, 5, 1), "31b": (W_, 5, -1), "32": (D, 4), "34": (W_, 5, -1)}
import types
sys.path.append("/home/claude/jet/car")
_src = open("/home/claude/jet/car/make4.py").read(); _a = _src.index("def smear("); _b = _src.index("def seam("); _c = _src.index("def grain("); _d = _src.index('if __name__ == "__main__":\n    cv2.setNumThreads')
exec(_src[_a:_b]); exec(_src[_b:_d])


def one(s, t, w, h, strict=True): return M.frame(M.F(s, t, w, h, strict), act7.ACT[s.id])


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
