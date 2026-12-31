"""Sizes of the two ships, shared by the 3D and the 2D code.  Ship frame: +y = bow, +x = starboard, z = 0 at the water line."""
import math
import numpy as np
BOW, AFT, HB, KEEL, DECK = 23.0, 23.0, 5.4, -4.2, 2.4             # half lengths, half width, keel, cargo deck
FC = 6.2                                                       # foredeck of the normal ship


def stem(kind, z):
    """How far forward the nose reaches at height z: the normal one leans forward, his leans back."""
    z = np.asarray(z, float)
    if kind == "x": return np.where(z > 1, 23.2 - 7.9 * np.clip((z - 1) / 12, 0, 1.4) ** 1.30, 23.2 - 1.9 * np.clip((1 - z) / 5.2, 0, 1) ** 2)
    return np.where(z > 0, 19.6 + 6.6 * np.clip(z / 7.2, 0, 1.3) ** 1.25, 19.6 - 4.6 * np.clip(-z / 4.2, 0, 1) ** 1.8)


def top(kind, y):
    """Upper edge of the hull along the ship."""
    y = np.asarray(y, float); s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((y - a) / (b - a), 0, 1))
    if kind == "x": return 3.5 + 6.9 * s(-1.0, 6.5)
    return 3.5 + 3.5 * s(.5, 5.0) + 1.1 * np.clip((y - 8) / 17, 0, 1) ** 1.6


def half(kind, y, z):
    """Half width of the hull."""
    y, z = np.asarray(y, float), np.asarray(z, float); q = stem(kind, z) - y; bil = np.where(z < -1.2, (1 - np.clip((-1.2 - z) / 3.05, 0, 1) ** 2.6) ** .42, 1.0); aft = 1 - .10 * np.clip((-14 - y) / 9, 0, 1) ** 2 * (1 + 1.2 * np.clip(-z / 4, 0, 1))
    if kind == "x": E = 12.5 - 2.2 * np.clip(z / 12, 0, 1); f = np.sin(np.pi / 2 * np.clip(q / E, 0, 1) ** .62)
    else: k = np.clip(z / 7, 0, 1); E = 15.5 - 5.0 * k; f = np.sin(np.pi / 2 * np.clip(q / E, 0, 1) ** (1.0 - .28 * k))
    return HB * f * bil * aft


def heap(x, y):
    """Height of the mountain of rolls above the cargo deck."""
    u = np.clip(np.abs(np.asarray(x, float)) / 4.6, 0, 1); v = np.clip(np.abs(np.asarray(y, float) + 10.4) / 11.2, 0, 1); return 5.6 * (1 - u ** 2.0) ** .75 * (1 - v ** 2.6) ** .7 * (1 + .12 * np.sin(1.1 * np.asarray(y, float)) * np.cos(.9 * np.asarray(x, float) + 1))
