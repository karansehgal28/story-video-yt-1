"""Pinhole camera shared by the 3D renderer and the 2D compositor."""
import math

import numpy as np


def _n(v):
    return v / (np.linalg.norm(v) + 1e-12)


class Cam:
    """loc/target in metres (z up); lens in mm on a 36 mm sensor fitted to the longer image side."""

    def __init__(self, loc, target, lens=35, W=1080, H=1920, roll=0.0):
        self.loc = np.asarray(loc, float)
        self.target = np.asarray(target, float)
        self.lens, self.W, self.H, self.roll = float(lens), W, H, float(roll)
        f = _n(self.target - self.loc)
        r = _n(np.cross(f, [0, 0, 1.0]))
        u = np.cross(r, f)
        # Blender applies the roll about its local z axis, which points away from the view direction
        a = math.radians(self.roll)
        r, u = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a)
        self.f, self.r, self.u = f, r, u
        self.fpx = self.lens / 36.0 * max(W, H)
        self.cx, self.cy = W / 2.0, H / 2.0

    def project(self, P):
        """World points (...,3) -> px x, px y, depth."""
        d = np.asarray(P, float) - self.loc
        x, y, z = d @ self.r, d @ self.u, d @ self.f
        zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
        return self.cx + self.fpx * x / zz, self.cy - self.fpx * y / zz, z

    def rays(self, scale=1.0, xs=None, ys=None):
        """Per-pixel direction with unit depth (so world = loc + depth * ray)."""
        if xs is None:
            w, h = int(round(self.W * scale)), int(round(self.H * scale))
            xs = (np.arange(w) + 0.5) / w * self.W
            ys = (np.arange(h) + 0.5) / h * self.H
            xs, ys = np.meshgrid(xs, ys)
        a = ((xs - self.cx) / self.fpx)[..., None].astype(np.float32)
        b = (-(ys - self.cy) / self.fpx)[..., None].astype(np.float32)
        return self.f.astype(np.float32) + a * self.r.astype(np.float32) + b * self.u.astype(np.float32)

    def px_per_m(self, P):
        return self.fpx / max(1e-3, float((np.asarray(P, float) - self.loc) @ self.f))

    def key(self):
        return dict(loc=list(map(float, self.loc)), target=list(map(float, self.target)), lens=self.lens, roll=self.roll, W=self.W, H=self.H)
