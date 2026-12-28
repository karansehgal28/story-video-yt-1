"""Height noise without the 3D program (same as train/land.py)."""
import cv2, numpy as np
_g = {}

def vnoise(x, y, f, seed, n=128):
    G = _g.get(seed)
    if G is None:
        g = np.random.default_rng(1000 + seed).random((n, n)).astype(np.float32)
        G = _g[seed] = np.pad(g, ((1, 3), (1, 3)), mode="wrap")
    X, Y = np.mod(np.asarray(x, np.float64) * f, n) + 1, np.mod(np.asarray(y, np.float64) * f, n) + 1
    sh = X.shape
    a, b = X.astype(np.float32).reshape(-1, 1), Y.astype(np.float32).reshape(-1, 1)
    out = np.empty(len(a), np.float32)
    for i in range(0, len(a), 30000):
        out[i:i + 30000] = cv2.remap(G, a[i:i + 30000], b[i:i + 30000], cv2.INTER_CUBIC)[:, 0]
    return out.reshape(sh) - 0.5


def fbm(x, y, f, seed, oct=4, gain=0.5):
    s, a = 0, 1.0
    for k in range(oct):
        s = s + a * vnoise(x + 13.7 * k, y - 7.1 * k, f, seed + k); a *= gain; f *= 2.03
    return s


