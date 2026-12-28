"""Puts the flat 2D cartoon characters into a rendered 3D plate: scale, occlusion, cast shadows,
floor reflection, window light falling across them, rim light, haze in front, focus."""
import math
import sys

import cv2
import numpy as np

sys.path.insert(0, "/home/claude/jet/art")
sys.path.insert(0, "/home/claude/jet/comp")
import look
from ink import Art

HR = 0.272   # head radius in metres


class Card:
    """One painted character standing at a world point."""

    def __init__(self, cam, painter, foot_y, pos, hr=HR, flip=False, tilt=0.0, lift=0.0, blur=0.0):
        self.pos = np.asarray(pos, float)
        self.hr = hr
        W, H = cam.W, cam.H
        px, py, z = cam.project(self.pos + np.array([0, 0, lift]))
        self.z = float(z)
        s = hr * cam.fpx / self.z
        self.s, self.px, self.py = s, float(px), float(py)
        cx, cy = self.px / s, self.py / s - foot_y
        a = Art(W / s, H / s, cx, cy, s)
        if flip or tilt:
            with a.at(0, foot_y, tilt, -1 if flip else 1, 1):
                with a.at(0, -foot_y):
                    painter(a)
        else:
            painter(a)
        self.foot_y = foot_y
        im = a.premul().astype(np.float32) / 255.0
        self.rgb, self.a = im[..., :3], im[..., 3]
        self.blur = blur
        ys, xs = np.nonzero(self.a > 0.004)
        if len(xs) == 0:
            self.box = None
            return
        m = 90
        self.box = (max(0, xs.min() - m), max(0, ys.min() - m), min(W, xs.max() + m), min(H, ys.max() + m))


def world(cam, z):
    return cam.loc.astype(np.float32) + z[..., None] * cam.rays()


class Stage:
    def __init__(self, cam, L, z):
        self.cam, self.L, self.z = cam, L.copy(), z
        self.P = None
        self.cards = []

    def add(self, card):
        self.cards.append(card)
        return card

    def shadows(self, sun, lit, amb=0.42, col=(0.62, 0.55, 0.62), softness=0.012, ao=0.55):
        """Trace every plate pixel back toward the sun; where the ray crosses a character card it is in shade."""
        cam = self.cam
        if self.P is None:
            self.P = world(cam, self.z)
        P = self.P
        sc = 2
        Ps = P[::sc, ::sc]
        tot = np.zeros(Ps.shape[:2], np.float32)
        aot = np.zeros(Ps.shape[:2], np.float32)
        for c in self.cards:
            if c.box is None:
                continue
            f = cam.f.copy(); f[2] = 0; f /= np.linalg.norm(f)
            D = Ps - c.pos.astype(np.float32)
            dn = float(np.dot(sun, f))
            dist = D @ f.astype(np.float32)
            if abs(dn) > 1e-3:
                t = dist / dn                       # P - t*sun lies on the card plane
                ok = (t > 0.0) & (t < 9.0)
                Q = Ps - t[..., None] * sun.astype(np.float32)
                x, y, z = cam.project(Q)
                a = cv2.GaussianBlur(c.a, (0, 0), max(0.8, c.s * 0.03))
                a2 = cv2.GaussianBlur(c.a, (0, 0), max(1.0, c.s * 0.16))
                x, y = x.astype(np.float32), y.astype(np.float32)
                m = cv2.remap(a, x, y, cv2.INTER_LINEAR, borderValue=0)
                m2 = cv2.remap(a2, x, y, cv2.INTER_LINEAR, borderValue=0)
                k = np.clip(t / 5.0, 0, 1)
                tot = np.maximum(tot, np.where(ok, m * (1 - k) + m2 * k, 0))
            # contact shade: soft pool under the shoes
            r2 = ((D @ cam.r.astype(np.float32)) / 0.42) ** 2 + (dist / 0.20) ** 2 + (D[..., 2] / 0.10) ** 2
            aot = np.maximum(aot, np.exp(-r2 * 1.3))
            r3 = ((D @ cam.r.astype(np.float32)) / 0.95) ** 2 + (dist / 0.55) ** 2 + (D[..., 2] / 0.4) ** 2
            aot = np.maximum(aot, 0.42 * np.exp(-r3 * 1.3))
        H, W = self.z.shape
        up = lambda q: cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
        tot, aot = up(tot), up(aot)
        li = lit if lit is not None else np.ones_like(tot)
        k = tot * (li * (1 - amb) + (1 - li) * 0.10)
        shade = (1 - k)[..., None] + k[..., None] * np.array(col, np.float32) * amb
        self.L = self.L * shade * (1 - ao * aot)[..., None]
        return self

    def reflect(self, amt=0.30, rough=5.0, lit=None):
        """Mirror each character in the polished floor (plate pixels that are floor only)."""
        cam = self.cam
        if self.P is None:
            self.P = world(cam, self.z)
        H, W = self.z.shape
        flo = np.clip(1 - np.abs(self.P[..., 2]) / 0.02, 0, 1).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        for c in sorted(self.cards, key=lambda q: -q.z):
            if c.box is None:
                continue
            # vertical mirror about the foot line, true for an upright card
            fy = c.py
            src = 2 * fy - yy
            m = (yy > fy - 1) & (yy < fy + 6.5 * c.s)
            if not m.any():
                continue
            y0, y1 = int(max(0, fy - 1)), int(min(H, fy + 6.5 * c.s))
            if y1 <= y0:
                continue
            x0, x1 = c.box[0], c.box[2]
            a = cv2.remap(c.a, xx[y0:y1, x0:x1], src[y0:y1, x0:x1], cv2.INTER_LINEAR, borderValue=0)
            rgb = cv2.remap(c.rgb, xx[y0:y1, x0:x1], src[y0:y1, x0:x1], cv2.INTER_LINEAR, borderValue=0)
            d = np.clip((yy[y0:y1, x0:x1] - fy) / (6.0 * c.s), 0, 1)
            a, rgb = look.blur(a, rough), look.blur(rgb, rough)
            k = (amt * (1 - d) ** 1.4 * flo[y0:y1, x0:x1])[..., None]
            reg = self.L[y0:y1, x0:x1]
            lin = np.power(np.clip(rgb, 0, 1), 2.2) * 0.85      # rgb is premultiplied
            self.L[y0:y1, x0:x1] = reg * (1 - k * a[..., None]) + lin * k
        return self


def shade_card(c, cam, sun, X0, wins, base=(1.0, 0.985, 0.965), dark=0.80, sunc=(1.10, 1.03, 0.90), rim=0.55, rimc=(1.0, 0.86, 0.60), side=-1, lit_fn=None):
    """Colour a character for its place in the room. Returns premultiplied rgb, alpha (display space)."""
    x0, y0, x1, y1 = c.box
    a = c.a[y0:y1, x0:x1]
    rgb = c.rgb[y0:y1, x0:x1]
    h, w = a.shape
    k = 4
    xs = (np.arange(x0, x1, k) + 0.5); ys = (np.arange(y0, y1, k) + 0.5)
    XX, YY = np.meshgrid(xs, ys)
    P = cam.loc.astype(np.float32) + c.z * cam.rays(xs=XX, ys=YY)
    if lit_fn is not None:
        li = lit_fn(P)
    elif sun is None:
        li = np.full(P.shape[:2], 0.5, np.float32)
    else:
        li = look.sunlit(P, sun, X0, wins, soft=0.16)
    li = cv2.GaussianBlur(li.astype(np.float32), (0, 0), 1.2)
    li = cv2.resize(li, (w, h), interpolation=cv2.INTER_LINEAR)
    # broad modelling: a touch darker away from the light and toward the feet
    gx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    if side > 0:
        gx = 1 - gx
    gy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    mod = 1.0 - 0.10 * gx - 0.10 * np.clip(gy - 0.45, 0, 1)
    b, s = np.array(base, np.float32) * dark, np.array(sunc, np.float32)
    g = (b + (s - b) * li[..., None]) * mod[..., None]
    out = np.clip(rgb * g, 0, 1)
    if rim > 0:
        d = max(2.0, c.s * 0.085)
        M = np.float32([[1, 0, -side * d], [0, 1, d * 0.35]])
        sh = cv2.warpAffine(a, M, (w, h), borderValue=0)
        e = np.clip(a - sh, 0, 1)
        e = cv2.GaussianBlur(e, (0, 0), d * 0.30) * a
        e = (e * rim * (0.45 + 0.75 * li))[..., None]
        out = out + (a[..., None] - out) * np.clip(e, 0, 1) * np.array(rimc, np.float32)
    fr = getattr(c, "fire", None)
    if fr is not None:
        # coloured light from a blast: a little on everything, most on the edge that faces it
        E, u = fr
        m = float(E.max())
        if m > 0.01:
            hue = E / m
            k = 1 - math.exp(-m)
            out = out * (1 + 0.30 * k * (hue - 0.45))
            d = max(2.0, c.s * 0.13)
            sh = cv2.warpAffine(a, np.float32([[1, 0, -u[0] * d], [0, 1, -u[1] * d]]), (w, h), borderValue=0)
            e = cv2.GaussianBlur(np.clip(a - sh, 0, 1), (0, 0), d * 0.35) * a
            out = out + (a[..., None] - out) * np.clip(e * 1.15 * k, 0, 1)[..., None] * (0.25 + 0.75 * hue)
    return np.clip(out, 0, 1), a


def comp_cards(D, stage, sun, X0, wins, haze=None, order=None, soft=0.06, **kw):
    """Alpha-over every character, far to near, hiding pixels that sit behind plate geometry."""
    cam, z = stage.cam, stage.z
    for c in sorted(stage.cards, key=lambda q: -q.z):
        if c.box is None:
            continue
        k = dict(kw); k.update(getattr(c, "kw", {}))
        rgb, a = shade_card(c, cam, sun, X0, wins, **k)
        x0, y0, x1, y1 = c.box
        vis = np.clip((z[y0:y1, x0:x1] - (c.z - getattr(c, "front", 0.25))) / soft, 0, 1)
        if getattr(c, "front", 0.25) < 0.10:                               # sits behind a window: round off the steps of the depth picture
            vis = np.clip((cv2.GaussianBlur(vis, (0, 0), 2.4 * z.shape[1] / 1080) - 0.5) * 2.6 + 0.5, 0, 1)
        vis = cv2.GaussianBlur(vis, (0, 0), 0.7)
        if c.blur > 0:
            rgb, a = look.blur(rgb, c.blur), look.blur(a, c.blur)
        vis = vis[..., None]
        D[y0:y1, x0:x1] = D[y0:y1, x0:x1] * (1 - a[..., None] * vis) + rgb * vis
        if haze is not None:
            hz, hc = haze
            q = np.clip(hz(c.z)[y0:y1, x0:x1] * a * vis[..., 0], 0, 1)[..., None] * np.array(hc, np.float32)
            D[y0:y1, x0:x1] = 1 - (1 - D[y0:y1, x0:x1]) * (1 - q)
    return D


def motes(D, cam, z, sun, X0, wins, t=0.0, n=1500, seed=3, box=((-9, 9), (-6, 14), (0.2, 7)), amt=0.8, col=(1.0, 0.90, 0.70)):
    """Floating dust that only glows inside the light shafts."""
    r = np.random.default_rng(seed)
    P = np.stack([r.uniform(*box[0], n), r.uniform(*box[1], n), r.uniform(*box[2], n)], -1)
    ph = r.uniform(0, 6.28, (n, 3)); fr = r.uniform(0.15, 0.5, (n, 3))
    P = P + 0.25 * np.sin(ph + fr * t * 2.0) + np.array([0.10, -0.05, -0.03]) * t
    li = look.sunlit(P.astype(np.float32), sun, X0, wins, soft=0.10)
    x, y, d = cam.project(P)
    H, W = z.shape
    lay = np.zeros((H, W), np.float32)
    sz = r.uniform(0.35, 1.0, n)
    for i in np.nonzero((li > 0.3) & (d > 0.8) & (x > 4) & (x < W - 4) & (y > 4) & (y < H - 4))[0]:
        xi, yi = float(x[i]), float(y[i])
        if z[int(yi), int(xi)] < d[i]:
            continue
        rad = max(0.7, 0.0045 * sz[i] * cam.fpx / d[i])
        cv2.circle(lay, (int(xi * 8), int(yi * 8)), int(rad * 8), float(min(1.0, 0.25 + 1.2 / d[i]) * li[i]), -1, cv2.LINE_AA, 3)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.8) + 0.5 * cv2.GaussianBlur(lay, (0, 0), 3.0)
    q = np.clip(lay * amt, 0, 1)[..., None] * np.array(col, np.float32)
    return 1 - (1 - D) * (1 - q)


def vignette(D, amt=0.22, cy=0.5):
    H, W = D.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = ((xx / W - 0.5) / 0.72) ** 2 + ((yy / H - cy) / 0.72) ** 2
    return D * (1 - amt * np.clip(r - 0.12, 0, 1.6))[..., None]
