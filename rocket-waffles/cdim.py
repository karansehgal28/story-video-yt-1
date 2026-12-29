"""Places on the beach, without loading the 3D program."""
import numpy as np
SEA = -1.3
DINER = (-17.2, -5.2, 4.2, 10.4)                  # x from, x to, y front, y back
TERR = (-18.0, -4.2, -2.4, 4.2)                   # terrace: x from, x to, y sea side, y house side
TABLE = (-10.9, -.35)                             # the boss's table
BOARD = (-5.35, -1.2, 0)
PIER = (6.0, 9.8, -21.0)
NEWS = (16.4, 5.6)
PAD = (150.0, 40.0)
SHIP, SHIPA = (4.0, -165.0), 8.0


def ground(x, y):
    """Height of the sand."""
    y = np.asarray(y, float); u = np.clip((2.0 - y) / 16.0, 0, 2); return -.10 - 1.55 * u ** 1.25
