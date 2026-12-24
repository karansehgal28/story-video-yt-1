"""Small vector-ink drawing kit on top of Skia.

Everything is drawn in "head units" (head radius = 1), y pointing down, with the
centre of the head at (0, 0). Outlines are brush-like: heavier on the lower
right, lighter on the upper left, so shapes feel drawn rather than stroked.
"""
import math
from contextlib import contextmanager

import numpy as np
import skia

INK = "#17131f"
FONTS = "/home/claude/jet/fonts/"
_faces = {}


def col(h, a=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return skia.Color(r, g, b, max(0, min(255, int(round(255 * a)))))


def mix(h1, h2, t):
    a = [int(h1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def smooth(pts, closed=True, k=0.38):
    """Smooth path through points. A point written (x, y, 'c') is a hard corner."""
    n = len(pts)
    P = [(float(p[0]), float(p[1])) for p in pts]
    K = [len(p) > 2 for p in pts]

    def tangent(i):
        a = P[(i - 1) % n] if (closed or i > 0) else P[i]
        b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        return dx / L, dy / L

    path = skia.Path()
    path.moveTo(*P[0])
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        p, q = P[i], P[j]
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        u = ((q[0] - p[0]) / (L or 1), (q[1] - p[1]) / (L or 1))
        t0 = u if K[i] else tangent(i)
        t1 = u if K[j] else tangent(j)
        path.cubicTo(p[0] + t0[0] * L * k, p[1] + t0[1] * L * k,
                     q[0] - t1[0] * L * k, q[1] - t1[1] * L * k, q[0], q[1])
    if closed:
        path.close()
    return path


def poly(pts, closed=True):
    p = skia.Path()
    p.moveTo(*pts[0][:2])
    for q in pts[1:]:
        p.lineTo(*q[:2])
    if closed:
        p.close()
    return p


def oval(cx, cy, rx, ry=None, rot=0.0, sq=2.0, wob=0.0, seed=0, n=48):
    """Hand-made oval: sq > 2 squares it off a little, wob makes it uneven."""
    ry = rx if ry is None else ry
    pts = []
    cr, sr = math.cos(rot), math.sin(rot)
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        r = (abs(c) ** sq + abs(s) ** sq) ** (-1.0 / sq)
        r *= 1 + wob * (0.6 * math.sin(2 * a + seed) + 0.4 * math.sin(3 * a + 1.7 * seed))
        x, y = rx * r * c, ry * r * s
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return smooth(pts)


def rrect(x, y, w, h, r):
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    return p


def op_and(a, b):
    return skia.Op(a, b, skia.PathOp.kIntersect_PathOp)


def op_or(a, b):
    return skia.Op(a, b, skia.PathOp.kUnion_PathOp)


def op_sub(a, b):
    return skia.Op(a, b, skia.PathOp.kDifference_PathOp)


def xf(path, rot=0.0, sx=1.0, sy=None, dx=0.0, dy=0.0):
    m = skia.Matrix()
    m.setScale(sx, sx if sy is None else sy)
    m.postRotate(rot)
    m.postTranslate(dx, dy)
    q = skia.Path()
    path.transform(m, q)
    return q


class Art:
    def __init__(self, w, h, ox, oy, s=200, bg=None):
        self.s = s
        self.W, self.H = int(round(w * s)), int(round(h * s))
        self.surf = skia.Surface(self.W, self.H)
        self.c = self.surf.getCanvas()
        self.c.clear(col(bg) if bg else skia.ColorTRANSPARENT)
        self.c.scale(s, s)
        self.c.translate(ox, oy)
        self.w_u, self.h_u, self.ox, self.oy = w, h, ox, oy

    # ---- paint -----------------------------------------------------------
    def _paint(self, color=None, a=1.0, blur=0.0, shader=None, mode=None):
        p = skia.Paint(AntiAlias=True)
        if shader is not None:
            p.setShader(shader)
            p.setAlphaf(a)
        else:
            p.setColor(col(color, a))
        if blur:
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        if mode is not None:
            p.setBlendMode(mode)
        return p

    def fill(self, path, color, a=1.0, blur=0.0, mode=None):
        self.c.drawPath(path, self._paint(color, a, blur, mode=mode))

    def lin(self, path, p0, p1, colors, pos=None, a=1.0):
        sh = skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)],
                                            [col(*c) if isinstance(c, tuple) else col(c) for c in colors], pos)
        self.c.drawPath(path, self._paint(shader=sh, a=a))

    def rad(self, path, ctr, r, colors, pos=None, a=1.0):
        sh = skia.GradientShader.MakeRadial(skia.Point(*ctr), r,
                                            [col(*c) if isinstance(c, tuple) else col(c) for c in colors], pos)
        self.c.drawPath(path, self._paint(shader=sh, a=a))

    @contextmanager
    def clip(self, path):
        self.c.save()
        self.c.clipPath(path, skia.ClipOp.kIntersect, True)
        try:
            yield
        finally:
            self.c.restore()

    @contextmanager
    def at(self, x=0.0, y=0.0, rot=0.0, sx=1.0, sy=None):
        self.c.save()
        self.c.translate(x, y)
        if rot:
            self.c.rotate(rot)
        self.c.scale(sx, sx if sy is None else sy)
        try:
            yield
        finally:
            self.c.restore()

    def inner(self, path, color, a=0.35, dx=0.14, dy=0.10, blur=0.08):
        """Soft shade that hugs the inside edge on the (dx, dy) side."""
        with self.clip(path):
            b = path.getBounds()
            big = skia.Path()
            big.addRect(skia.Rect.MakeLTRB(b.left() - 3, b.top() - 3, b.right() + 3, b.bottom() + 3))
            q = skia.Path(path)
            q.offset(-dx, -dy)
            big.addPath(q)
            big.setFillType(skia.PathFillType.kEvenOdd)
            self.c.drawPath(big, self._paint(color, a, blur))

    # ---- ink -------------------------------------------------------------
    def ink(self, path, w=0.06, color=INK, a=1.0, bias=0.42, taper=None, swell=0.0, dirn=(0.6, 0.8)):
        """Brush line along every contour of the path, drawn as one solid shape."""
        out = skia.Path()
        out.setFillType(skia.PathFillType.kWinding)
        meas = skia.PathMeasure(path, False)
        while True:
            L = meas.getLength()
            if L > 1e-4:
                closed = meas.isClosed()
                n = max(6, int(L / 0.018))
                P, T = [], []
                for i in range(n + 1):
                    p, t = meas.getPosTan(L * i / n)
                    P.append((p.x(), p.y()))
                    T.append((t.x(), t.y()))
                area = 0.0
                if closed:
                    for i in range(n):
                        area += P[i][0] * P[i + 1][1] - P[i + 1][0] * P[i][1]
                sgn = 1.0 if area > 0 else -1.0
                R = []
                for i in range(n + 1):
                    f = 1.0
                    if closed:
                        nx, ny = T[i][1] * sgn, -T[i][0] * sgn
                        f = 1 + bias * (nx * dirn[0] + ny * dirn[1])
                    u = i / n
                    if swell:
                        f *= 1 + swell * math.sin(math.pi * u)
                    if taper and not closed:
                        a0, a1 = taper
                        if a0:
                            f *= min(1.0, 0.18 + 0.82 * min(1.0, u / a0) ** 0.8)
                        if a1:
                            f *= min(1.0, 0.18 + 0.82 * min(1.0, (1 - u) / a1) ** 0.8)
                    R.append(max(0.004, 0.5 * w * f))
                for i in range(n + 1):
                    out.addCircle(P[i][0], P[i][1], R[i])
                    if i < n:
                        nx0, ny0 = -T[i][1] * R[i], T[i][0] * R[i]
                        nx1, ny1 = -T[i + 1][1] * R[i + 1], T[i + 1][0] * R[i + 1]
                        q = skia.Path()
                        q.moveTo(P[i][0] - nx0, P[i][1] - ny0)
                        q.lineTo(P[i + 1][0] - nx1, P[i + 1][1] - ny1)
                        q.lineTo(P[i + 1][0] + nx1, P[i + 1][1] + ny1)
                        q.lineTo(P[i][0] + nx0, P[i][1] + ny0)
                        q.close()
                        out.addPath(q)
            if not meas.nextContour():
                break
        # the union is only needed when the ink is see-through; a winding fill already covers overlaps once
        self.c.drawPath(out, self._paint(color, a))

    def line(self, pts, w=0.05, color=INK, a=1.0, taper=(0.25, 0.25), swell=0.0, closed=False):
        self.ink(smooth(pts, closed=closed), w, color, a, taper=taper, swell=swell)

    def dash(self, path, w=0.018, color="#ffffff", a=0.8, on=0.06, off=0.045):
        p = self._paint(color, a)
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setPathEffect(skia.DashPathEffect.Make([on, off], 0))
        self.c.drawPath(path, p)

    def shape(self, path, color, w=0.055, shade=None, sa=0.35, sdx=0.12, sdy=0.08, sblur=0.07,
              lite=None, la=0.35):
        """Fill, soft inner shade, soft inner light, then the ink outline."""
        self.fill(path, color)
        if shade:
            self.inner(path, shade, sa, sdx, sdy, sblur)
        if lite:
            self.inner(path, lite, la, -sdx * 0.8, -sdy * 0.8, sblur)
        if w:
            self.ink(path, w)

    def text(self, s, x, y, size, color, font="bebas-neue-latin-400-normal.ttf", a=1.0, center=True, sx=1.0):
        if font not in _faces:
            _faces[font] = skia.Typeface.MakeFromFile(FONTS + font)
        # draw at a large size and scale down: tiny font sizes hint badly
        K = 64.0
        f = skia.Font(_faces[font], K)
        f.setSubpixel(True)
        f.setHinting(skia.FontHinting.kNone)
        wid = f.measureText(s)
        self.c.save()
        self.c.translate(x, y)
        self.c.scale(size / K * sx, size / K)
        self.c.drawString(s, -wid / 2 if center else 0, 0, f, self._paint(color, a))
        self.c.restore()
        return wid * size / K * sx

    # ---- output ----------------------------------------------------------
    def rgba(self):
        im = self.surf.makeImageSnapshot()
        return im.toarray(colorType=skia.kRGBA_8888_ColorType)

    def premul(self):
        im = self.surf.makeImageSnapshot()
        return im.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)

    def save(self, path):
        self.surf.makeImageSnapshot().save(path, skia.kPNG)
