"""Finished pictures without words, cuts included. make7.py <first> <last+1> <out dir> [scale] [every] [jpg]  (skips frames that exist)"""
import math, os, sys, time
if __name__ == "__main__": os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/bnk")
import cv2, numpy as np
import film7 as M, act7, motion7 as motion, plan
FPS = plan.FPS; N = int(round(plan.END * FPS)); D, W_, P_ = "dissolve", "whip", "push"
# how the cut INTO a picture is softened: (kind, frames, direction). Pictures that are not listed start with a hard cut.
TR = {"02": (P_, 4), "03": (W_, 6, 1), "04": (D, 5), "05": (P_, 5), "05b": (W_, 6, 1), "06": (P_, 5), "07": (W_, 6, -1), "08": (P_, 4), "09": (W_, 6, 1), "10": (P_, 5), "11": (D, 4), "12": (W_, 6, 1), "12b": (W_, 5, 1), "13": (P_, 4), "14": (W_, 5, -1), "15": (W_, 6, -1), "16": (D, 4), "17": (P_, 4), "18": (W_, 6, 1), "19": (P_, 3), "19b": (W_, 6, -1),
      "20": (P_, 4), "21": (W_, 7, 1), "22": (D, 4), "22b": (P_, 4), "23": (W_, 5, 1), "24": (D, 5), "25": (P_, 5), "26": (D, 5), "27": (P_, 4), "28": (W_, 6, 1), "28b": (P_, 4), "29": (W_, 7, 1), "30": (D, 4), "31": (D, 5), "32": (P_, 4), "32b": (P_, 4), "33": (D, 5), "34": (P_, 5), "35": (W_, 6, 1),
      "36": (P_, 4), "37": (W_, 5, 1), "38": (P_, 4), "39": (W_, 7, 1), "40": (W_, 6, -1), "41": (P_, 4), "42": (D, 4), "43b": (P_, 5), "44": (D, 5), "45": (W_, 6, 1), "46": (D, 5), "47": (P_, 4), "48": (D, 4)}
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
