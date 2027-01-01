"""Finished pictures without words, cuts included. make8.py <first> <last+1> <out dir> [scale] [every] [jpg]  (skips frames that exist)"""
import math, os, sys, time
if __name__ == "__main__": os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/bridge")
import cv2, numpy as np
import film8 as M, act8, motion8 as motion, plan, act8b
FPS = plan.FPS; N = int(round(plan.END * FPS)); D, W_, P_ = "dissolve", "whip", "push"
# how the cut INTO a picture is softened: (kind, frames, direction). Pictures that are not listed start with a hard cut.
TR = {"02": (D, 3), "03": (W_, 6, 1), "05": (D, 6), "05b": (P_, 4), "06": (W_, 6, 1), "07": (D, 6), "08": (P_, 4), "09": (W_, 6, -1), "10": (D, 4), "11": (W_, 6, 1), "12": (D, 5), "13": (W_, 6, -1), "14": (P_, 4),
      "15": (D, 7), "17": (D, 4), "18": (W_, 6, 1), "18b": (P_, 4), "19b": (W_, 5, -1), "20": (D, 7), "21": (P_, 4), "22": (D, 7), "22b": (D, 5), "23": (D, 4), "24": (P_, 3), "26": (D, 6), "27": (D, 5), "27b": (D, 6),
      "28": (W_, 6, -1), "28b": (D, 5), "29": (W_, 6, 1), "30": (P_, 4), "31": (D, 7), "32": (P_, 4), "33": (W_, 5, -1), "34": (W_, 4, 1), "35": (D, 3), "36": (W_, 4, 1), "37": (D, 3)}
import types
sys.path.append("/home/claude/jet/car")
_src = open("/home/claude/jet/car/make4.py").read(); _a = _src.index("def smear("); _b = _src.index("def seam("); _c = _src.index("def grain("); _d = _src.index('if __name__ == "__main__":\n    cv2.setNumThreads')
exec(_src[_a:_b]); exec(_src[_b:_d])


def one(s, t, w, h, strict=True): return M.frame(M.F(s, t, w, h, strict), act8.ACT[s.id])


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
