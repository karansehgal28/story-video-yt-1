"""Measures shared by the sets, the moving planes and the acting. Plane: nose = +y, wheels on z = 0."""
import numpy as np
X0, X1 = .55, 6.7                            # wing from the body to the tip
FZ, FR = 1.95, .98                           # middle and radius of the body
ENG = 2.45                                   # engines left and right
SEAT = (.38, 2.15, 2.12)                     # where a pilot sits (middle of the seat, height of the shoulders)
SEG = [(1.02, 1.95), (3.02, 4.14), (4.24, 5.36), (5.46, 6.46)]      # balloons along the front edge, one side
def chord(x): x = np.abs(x); return (2.45 - .17 * (x - .8)) * np.sqrt(np.clip(1 - np.clip((x - 6.2) / .55, 0, 1) ** 2.4, .02, 1))
def yle(x): x = np.abs(x); return 1.15 - .10 * (x - .8) - .55 * np.clip((x - 6.2) / .5, 0, 1.1) ** 2.4
def zw(x): return 1.36 + .05 * (np.abs(x) - .8)
def half(c, t=.19): c = np.clip(c, 0, 1); return 5 * t * (.2969 * np.sqrt(c) - .1260 * c - .3516 * c ** 2 + .2843 * c ** 3 - .1036 * c ** 4)
def wp(x, u, h=0.0):
    """Point on the wing: u = -1 rear top ... 0 front edge ... 1 rear below, h = metres outwards."""
    x, u, h = np.broadcast_arrays(np.asarray(x, float), np.asarray(u, float), np.asarray(h, float)); c, e = chord(x), 1e-3
    def q(v): a = np.abs(v); return -a * a * c, -np.sign(v) * half(a * a) * c * np.where(v > 0, .72, 1.1)
    y, z = q(u); ya, za = q(u - e); yb, zb = q(u + e); ty, tz = yb - ya, zb - za; n = np.hypot(ty, tz) + 1e-12; ny, nz = -tz / n, ty / n; s = np.where(u == 0, 1, 1)
    return np.stack([x, yle(x) + y + np.abs(ny) * 0 + -ny * h * -1 * s, zw(x) + z + nz * h * s], -1)
BASEX, BASEY = 15.5, 12.0                    # where the boss's plane stands outside
TUB = (6.50, 4.30)                            # hot water for his feet
HOLE = (6.50, 2.75)                           # the boss-shaped hole in the roof, above it
RX, RZ = 11.5, 6.0                           # hangar: half width, height
def roof(x): return RZ * np.sqrt(np.clip(1 - (np.asarray(x, float) / RX) ** 2, 0, 1)) ** .9
