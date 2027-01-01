"""Shape of the tall ship, shared by the 3D and the 2D code.  Bow = +y, z = 0 water line."""
import numpy as np
AFT, BOWY, HBM, BSP = 30.0, 34.0, 5.3, 47.0
MASTS = ((20.0, 68.0), (4.5, 76.0), (-11.0, 72.0), (-24.0, 56.0))
KEEL, BREAK = -5.0, 32.4
def sheer(y): y = np.asarray(y, float); return 4.3 + 2.0 * np.clip((y - 4) / 30, 0, 1) ** 1.8 + 1.4 * np.clip((-8 - y) / 22, 0, 1) ** 1.6
def stem(z): z = np.asarray(z, float); return np.where(z > 0, 29.5 + 4.9 * np.clip(z / 6.3, 0, 1.2) ** 1.3, 29.5 - 5.0 * np.clip(-z / 5, 0, 1) ** 1.9)
def half(y, z):
    y, z = np.asarray(y, float), np.asarray(z, float); q = stem(z) - y; k = np.clip(z / 6, 0, 1); f = np.sin(np.pi / 2 * np.clip(q / (17 - 4 * k), 0, 1) ** (.95 - .2 * k)); b = np.where(z < 0, (1 - np.clip(-z / 5.02, 0, 1) ** 2.2) ** .55, 1.0 - .05 * k); aft = 1 - (.28 + .25 * np.clip(-z / 4, 0, 1)) * np.clip((-16 - y) / 14, 0, 1) ** 2; return HBM * f * b * aft
