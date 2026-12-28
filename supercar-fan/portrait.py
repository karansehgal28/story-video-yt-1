"""Paints the mayor's portrait (with all his hair) for his living room -> tex/s_mayor.png"""
import sys; sys.path[:0] = ["/home/claude/jet/car"]
import cv2, numpy as np, skia
import cast5 as C5, rig
from ink import *
W, H = 860, 1100; s = 235.0; a = Art(W / s, H / s, W / 2 / s, 2.55, s, "#2f4a3e"); a.rad(rrect(-3, -4, 6, 9, 0), (-.4, -.6), 3.2, ["#7f9c78", "#4a6a54", "#1f342c"], [0, .5, 1])
rig.painter("mayor", rig.pose("mayor", mouth="smile", lid=.35, look=.3, t=.1))(a)
im = np.frombuffer(a.surf.makeImageSnapshot().tobytes(), np.uint8).reshape(H, W, 4)[..., :3].astype(np.float32); g = np.random.default_rng(1).normal(0, 5, (H // 3 + 1, W // 3 + 1, 1)).astype(np.float32); im = im + cv2.resize(g, (W, H))[..., None]; cv2.imwrite("/home/claude/jet/car/tex/s_mayor.png", np.clip(im, 0, 255).astype(np.uint8))
