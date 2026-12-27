"""Ground heights of the valley and the outline of both trains as plain tables, so the frame makers don't need Blender."""
import sys; sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import numpy as np
import land, train3d, round3d
X, Y = np.arange(-30, 16, 0.1), np.arange(-142, 6, 0.1); xx, yy = np.meshgrid(X, Y); Z = land.height(xx.ravel(), yy.ravel()).reshape(xx.shape).astype(np.float32)
s = np.linspace(0, 27, 541); L = np.stack([np.broadcast_to(q, s.shape) for q in train3d.section(s)]); R = np.stack([np.broadcast_to(q, s.shape) for q in round3d.section(s)])
np.savez("/home/claude/jet/train/tables.npz", X=X, Y=Y, Z=Z, s=s, long=L.astype(np.float32), round=R.astype(np.float32)); print(Z.shape, L.shape, R[:, 200])
