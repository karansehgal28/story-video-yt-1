"""Measures of the rockets that the film needs without loading the 3D program (same numbers as rocket.py).  Rocket frame: axis = +z, z = 0 where the engines are bolted on."""
import numpy as np
R, L1, ZW = 1.15, 15.0, 13.75                     # radius, length of the lower part, height of the waffles' hinges
LW, WW, TW_ = 1.75, 1.50, .34                     # waffle: length outwards, width, thickness
AZ = (45.0, 135.0, 225.0, 315.0)                  # directions of the four waffles
HUB = R + .20                                     # hinge distance from the axis
NOSE = 3.9                                        # length of the nose part
TOP = L1 + NOSE                                   # tip of the nose
LEG_R, LEG_Z = 3.75, -1.62                        # where the feet stand when the legs are open
BELL = -.95
