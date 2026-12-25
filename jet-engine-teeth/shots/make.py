"""Finished pictures without words. make.py <first> <last+1> <out dir> [scale] [every]  (skips frames that exist)"""
import math
import os
import sys
import time

if __name__ == "__main__":
    os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/shots")
import cv2
import numpy as np

import act
import defs
import film
import timemap

FPS = 30
N = int(round(timemap.END * FPS))
# how each cut is softened: (kind, frames, direction)
D, W_, C = "dissolve", "whip", "cut"
TR = {2.85: (D, 5), 3.90: (W_, 8, 1), 6.70: (D, 7), 9.00: (D, 6), 9.95: ("push", 8), 11.15: (D, 7), 13.12: (D, 5), 14.50: ("push", 6), 15.95: (W_, 7, -1), 17.25: (D, 4), 19.35: (D, 6), 21.35: (W_, 8, 1),
      23.95: (D, 6), 25.70: (D, 7), 28.00: (W_, 8, 1), 29.75: (D, 6), 32.35: (D, 6), 34.35: (D, 9), 35.55: (D, 6), 37.15: (D, 5), 38.80: (C, 0), 39.55: (C, 0), 40.35: (C, 0), 41.00: (C, 0), 42.25: (D, 5),
      43.70: ("push", 5), 45.05: (W_, 7, 1), 46.25: (D, 6), 48.45: (D, 8), 50.50: (D, 6), 52.15: (C, 0), 52.62: (C, 0), 53.10: (W_, 6, -1), 54.45: (D, 6), 56.00: (D, 6), 57.25: (W_, 8, 1), 58.80: (D, 4),
      59.75: (D, 5), 61.35: (D, 5)}


def one(s, t, w, h):
    return film.frame(film.F(s, t, w, h), act.ACT[s.id])


def smear(P, px):
    """Sideways blur like a very fast pan."""
    n = int(abs(px))
    if n < 2:
        return P
    n |= 1
    pad = n
    q = cv2.copyMakeBorder(P.astype(np.float32), 0, 0, pad, pad, cv2.BORDER_REFLECT)
    q = cv2.blur(q, (n, 1))
    return q[:, pad:-pad]


def zoom(P, k, cx=0.5, cy=0.46, blur=0.0):
    h, w = P.shape[:2]
    o = 0
    m = 5 if blur > 0 else 1
    for i in range(m):
        s = k * (1 + blur * (i / max(1, m - 1) - 0.5))
        M = np.float32([[s, 0, cx * w * (1 - s)], [0, s, cy * h * (1 - s)]])
        o = o + cv2.warpAffine(P.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o / m


def picture(i, w=1080, h=1920):
    t = timemap.old(i / FPS)
    for T, tr in TR.items():
        kind, n = tr[0], tr[1]
        if kind == C or n == 0:
            continue
        a, b = T - n / 2 / FPS, T + n / 2 / FPS
        if a <= t < b - 1e-6:
            u = (t - a + 0.5 / FPS) / (b - a)
            j = [k for k, s in enumerate(defs.ORDER) if abs(s.t0 - T) < 1e-6][0]
            A, B = defs.ORDER[j - 1], defs.ORDER[j]
            if kind == D:
                k = u * u * (3 - 2 * u)
                return one(A, t, w, h) * (1 - k) + one(B, t, w, h) * k
            if kind == W_:
                L = (0.55 * math.sin(math.pi * u) ** 1.2 + 0.03) * w
                k = min(1.0, max(0.0, (u - 0.5) / 0.22 + 0.5))
                q = 0
                if k < 1:
                    q = q + smear(one(A, min(t, T - 1e-3), w, h), L) * (1 - k)
                if k > 0:
                    q = q + smear(one(B, max(t, T), w, h), L) * k
                return q
            if kind == "push":
                k = min(1.0, max(0.0, (u - 0.5) / 0.5 + 0.5)); k = k * k * (3 - 2 * k)
                q = 0
                if k < 1:
                    q = q + zoom(one(A, min(t, T - 1e-3), w, h), 1 + 0.55 * u ** 2.2, blur=0.16 * u) * (1 - k)
                if k > 0:
                    v = 1 - u
                    q = q + zoom(one(B, max(t, T), w, h), 1 + 0.10 * v ** 2, blur=0.06 * v) * k
                return q
    return one(defs.at(t), t, w, h)


if __name__ == "__main__":
    cv2.setNumThreads(int(os.environ.get("TH", "1")))
    a, b, d = int(sys.argv[1]), min(N, int(sys.argv[2])), sys.argv[3]
    sc = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    st = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    w, h = int(round(540 * sc)) * 2, int(round(960 * sc)) * 2
    os.makedirs(d, exist_ok=True)
    for i in range(a, b, st):
        p = f"{d}/{i:05d}.png"
        if os.path.exists(p):
            continue
        q = time.time()
        P = np.clip(picture(i, w, h), 0, 1)
        # a hair of noise so soft skies never show steps
        r = np.random.default_rng(i)
        g = cv2.resize(r.normal(0, 1.0, (h // 2, w // 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR) * 0.8 + r.normal(0, 0.7, (h, w)).astype(np.float32)
        P = P * 255 + g[..., None] * 1.5
        cv2.imwrite(p + ".part.png", np.clip(P[..., ::-1] + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        os.replace(p + ".part.png", p)
        print(i, "%.2fs" % (time.time() - q), flush=True)
