"""Finished pictures without words, cuts included. make5.py <first> <last+1> <out dir> [scale] [every] [jpg]  (skips frames that exist)"""
import math, os, sys, time
if __name__ == "__main__": os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/sub")
import cv2, numpy as np
import film5 as M, act5, motion5 as motion, plan
FPS = plan.FPS; N = int(round(plan.END * FPS)); D, W_, P_ = "dissolve", "whip", "push"
# how the cut INTO a picture is softened: (kind, frames, direction). Pictures that are not listed start with a hard cut.
TR = {"02": (D, 4), "03": (P_, 5), "03b": (D, 4), "04": (W_, 7, 1), "05": (P_, 5), "06": (W_, 6, -1), "07": (P_, 4), "08": (W_, 7, 1), "08b": (P_, 5), "09": (D, 6), "11": (D, 5), "12": (P_, 5), "13": (W_, 7, -1), "14": (W_, 6, 1), "15": (W_, 6, -1), "16": (P_, 4), "17": (W_, 7, 1), "18": (D, 4), "19": (D, 6), "20": (D, 5), "21": (W_, 6, 1),
      "22": (D, 4), "23a": (W_, 6, 1), "23": (P_, 4), "24": (D, 5), "25": (W_, 6, -1), "26": (D, 4), "27": (P_, 5), "28": (D, 6), "29": (D, 4), "30": (D, 5), "31": (W_, 6, 1), "32": (P_, 4), "33": (D, 4), "34": (W_, 6, -1), "34b": (W_, 6, 1), "35": (D, 7), "36": (P_, 5), "37": (D, 4), "38": (W_, 7, 1), "39": (P_, 5), "40": (D, 4),
      "41": (W_, 6, -1), "42": (P_, 4), "43": (W_, 6, 1), "44": (D, 5), "44b": (D, 4), "46": (W_, 5, 1), "47": (P_, 4), "48": (D, 4), "49b": (W_, 5, 1), "50": (W_, 5, -1)}
import types
sys.path.append("/home/claude/jet/car")
_src = open("/home/claude/jet/car/make4.py").read(); _a = _src.index("def smear("); _b = _src.index("def seam("); _c = _src.index("def grain("); _d = _src.index('if __name__ == "__main__":\n    cv2.setNumThreads')
exec(_src[_a:_b]); exec(_src[_b:_d])


def one(s, t, w, h, strict=True): return M.frame(M.F(s, t, w, h, strict), act5.ACT[s.id])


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
