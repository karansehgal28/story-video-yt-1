"""Measures of the machines that the film needs without loading the 3D program (same numbers as craft.py)."""
import numpy as np
HZ, R0 = 1.98, 1.15
WR, WW, WX, WY = .52, .36, 1.16, (1.55, -1.55)
DOME = (np.array([0, 2.25, HZ]), 1.10)
LAMPS = [np.array([s * .80, 2.36, HZ + .98]) for s in (-1, 1)]
PORT = [np.array([s * 1.13, y, HZ + .30]) for s in (-1, 1) for y in (-.15, .55, 1.22)]
BZ, BR = 1.45, 1.42
BLAMP = np.array([0, 6.6, 1.0])
BWIN = [np.array([s * 1.25, 4.7, 1.95]) for s in (-1, 1)]
