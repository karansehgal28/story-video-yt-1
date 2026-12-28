"""Finished pictures without words, cuts included. make4.py <first> <last+1> <out dir> [scale] [every] [jpg]  (skips frames that exist)"""
import math, os, sys, time

if __name__ == "__main__": os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/car")
import cv2
import numpy as np
import film4 as M, act4, act4b, motion, plan

FPS = plan.FPS
N = int(round(plan.END * FPS))
D, W_, P_ = "dissolve", "whip", "push"
# how the cut INTO a picture is softened: (kind, frames, direction). Pictures that are not listed start with a hard cut.
TR = {"02": (D, 4), "03": (P_, 5), "04": (W_, 7, 1), "06": (W_, 6, -1), "08": (P_, 4), "09": (W_, 7, 1), "10": (D, 5), "11": (P_, 5), "12": (D, 4), "13": (W_, 7, -1), "14": (D, 4), "15": (P_, 5), "16": (D, 4), "17": (W_, 7, 1),
      "18": (D, 4), "19": (D, 5), "20": (D, 6), "21": (D, 4), "22": (W_, 6, 1), "23": (W_, 7, -1), "23b": (D, 4), "24": (P_, 5), "26": (W_, 5, 1), "27": (D, 5), "28": (D, 4), "29": (P_, 5), "30": (P_, 4), "31": (W_, 6, 1),
      "32": (W_, 7, -1), "33": (P_, 4), "35": (D, 7), "36": (P_, 5), "37": (D, 5), "38": (W_, 7, 1), "39": (W_, 7, -1), "39b": (D, 4), "41": (P_, 4), "42": (W_, 6, 1), "43": (D, 4), "44": (W_, 6, 1), "45": (P_, 4), "46b": (D, 4), "47": (W_, 5, 1)}


def one(s, t, w, h, strict=True):
    return M.frame(M.F(s, t, w, h, strict), act4.ACT[s.id])


def smear(P, px):
    """Sideways blur like a very fast pan."""
    n = int(abs(px))
    if n < 2: return P
    n |= 1; q = cv2.copyMakeBorder(P.astype(np.float32), 0, 0, n, n, cv2.BORDER_REFLECT); return cv2.blur(q, (n, 1))[:, n:-n]


def zoom(P, k, cx=0.5, cy=0.46, blur=0.0):
    h, w = P.shape[:2]; o = 0; m = 5 if blur > 0 else 1
    for i in range(m):
        s = k * (1 + blur * (i / max(1, m - 1) - 0.5)); o = o + cv2.warpAffine(P.astype(np.float32), np.float32([[s, 0, cx * w * (1 - s)], [0, s, cy * h * (1 - s)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o / m


def seam(i):
    """(picture before, picture after, kind, progress 0..1) if frame i lies in a softened cut."""
    t = i / FPS
    for A, B in zip(plan.ORDER, plan.ORDER[1:]):
        if B.id in TR:
            kind, n = TR[B.id][:2]; a = B.t0 - n / 2 / FPS; b = B.t0 + n / 2 / FPS
            if a <= t < b - 1e-6: return A, B, kind, (t - a + 0.5 / FPS) / (b - a)
    return None


def need(i):
    q = seam(i); return [q[0].id, q[1].id] if q else [plan.at(i / FPS).id]


def picture(i, w=1080, h=1920, strict=True):
    t = i / FPS; q = seam(i)
    if q is None: return one(plan.at(t), t, w, h, strict)
    A, B, kind, u = q; e = 1e-3; pa = lambda: one(A, min(t, B.t0 - e), w, h, strict); pb = lambda: one(B, max(t, B.t0), w, h, strict)
    if kind == D:
        k = u * u * (3 - 2 * u); return pa() * (1 - k) + pb() * k
    if kind == W_:
        L = (0.55 * math.sin(math.pi * u) ** 1.2 + 0.03) * w; k = min(1.0, max(0.0, (u - 0.5) / 0.22 + 0.5)); q = 0
        if k < 1: q = q + smear(pa(), L) * (1 - k)
        if k > 0: q = q + smear(pb(), L) * k
        return q
    k = min(1.0, max(0.0, (u - 0.5) / 0.5 + 0.5)); k = k * k * (3 - 2 * k); q = 0
    if k < 1: q = q + zoom(pa(), 1 + 0.55 * u ** 2.2, blur=0.16 * u) * (1 - k)
    if k > 0: v = 1 - u; q = q + zoom(pb(), 1 + 0.10 * v ** 2, blur=0.06 * v) * k
    return q


def grain(P, i):
    """A hair of noise so that soft skies never show steps."""
    h, w = P.shape[:2]; r = np.random.default_rng(i); g = cv2.resize(r.normal(0, 1.0, (h // 2, w // 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR) * 0.8 + r.normal(0, 0.7, (h, w)).astype(np.float32)
    return np.clip(np.clip(P, 0, 1) * 255 + g[..., None] * 1.5 + 0.5, 0, 255).astype(np.uint8)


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
