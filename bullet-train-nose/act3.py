"""What everybody does in every picture of the train film."""
import math, sys
sys.path[:0] = ["/home/claude/jet/" + q for q in ("train", "shots", "art", "comp")]
import cv2, numpy as np, skia
import film3 as M
from film3 import G, HR, SG, back, f32, inn, lerp, nrm, out, pulse, sect, ss
import vfx as X
import rig, cast3 as C3, cast4 as C
from rig import capsule, cloth, mug
from ink import INK, col, mix, oval, poly, rrect, smooth, op_sub, op_or
import plan, moves

ACT = {}


def act(*ids):
    def d(fn):
        for i in ids: ACT[i] = fn
        return fn
    return d


def wob(t, f, a, p=0.0): return a * math.sin(2 * math.pi * f * t + p)
def blink(t, *at): return max([0.0] + [max(0.0, 1 - abs(t - q) / 0.07) for q in at])


_vo = None


def loud(t):
    """How open a talking mouth is, from the voice itself."""
    global _vo
    if _vo is None:
        import subprocess
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", M.T3 + "voice/vo.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); h = 160; e = np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, np.ones(4) / 4, "same"); _vo = np.clip(e / np.percentile(e, 97), 0, 1) ** 0.7
    return float(np.interp(t * 100, np.arange(len(_vo)), _vo))


# ------------------------------------------------------------------ helpers for overlays
def ink_lines(f, items, blur=0):
    """Strokes in frame pixels of a 1080-wide picture: (points, width, colour, alpha). Returns a drawing step."""
    def fn(D, z):
        l = X.Lay(f.cam); k = f.k
        for pts, w, c, a in items:
            p = skia.Path(); p.moveTo(pts[0][0] * k, pts[0][1] * k)
            for q in pts[1:]: p.lineTo(q[0] * k, q[1] * k)
            l.c.drawPath(p, X.paint(X.rgb(c), a, w * k, blur=blur * k))
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    return fn


def rays(f, cx, cy, r0, r1, n=18, c="#ffffff", a=0.8, w=10, seed=0, spin=0.0):
    """Comic burst lines around a point (pixels of 1080)."""
    r = np.random.default_rng(seed); L = []
    for i in range(n):
        th = 2 * math.pi * (i + 0.6 * r.random()) / n + spin; q0, q1 = r0 * r.uniform(0.9, 1.25), r1 * r.uniform(0.75, 1.1); L.append(([(cx + q0 * math.cos(th), cy + q0 * math.sin(th)), (cx + q1 * math.cos(th), cy + q1 * math.sin(th))], w * r.uniform(0.5, 1.2), c, a))
    return ink_lines(f, L)


def px(f, P):
    x, y, d = f.cam.project(np.asarray(P, float)); return float(x) / f.k, float(y) / f.k, float(d)


_gp = {}


def ray(id, x, y, u=0.5):
    if (id, u) not in _gp: _gp[(id, u)] = plan.S[id].camera(0, 1080, 1920, u=u) if False else _cam(id, u)
    c = _gp[(id, u)]; return c, c.f + (x - c.cx) / c.fpx * c.r - (y - c.cy) / c.fpx * c.u


def _cam(id, u):
    from cam import Cam
    l, g, f_ = plan.S[id].pose(u); return Cam(l, g, f_, 1080, 1920, 0.0)


def gp(id, x, y, z=0.0, u=0.5):
    """World spot at height z that is seen at pixel (x, y) of the 1080x1920 picture, half way through the shot."""
    c, d = ray(id, x, y, u); k = (z - c.loc[2]) / d[2]; return c.loc + k * d


def dp(id, x, y, dist, u=0.5):
    """World spot seen at pixel (x, y), at a camera distance."""
    c, d = ray(id, x, y, u); return c.loc + dist * d


def sz(id, P, px_, u=0.5):
    """Head size (m) that makes a head radius of px_ pixels at world spot P."""
    c = ray(id, 540, 960, u)[0]; return px_ * float(c.project(np.asarray(P, float))[2]) / c.fpx


def light(f, fn): f.back.append(lambda D, z: X.screen(D, fn()))


def glint(f, P, size, a, rot=0.0, color=(1, 1, 1)):
    if a > 0.01: f.front.append(lambda D, z: X.screen(D, X.glint(f.cam, P, size, a, rot, color), 0.5, 10))


def confetti(f, P, t0, n=70, sp=4.5, seed=3, up=3.6, size=0.05, cols=("#ff4d4d", "#ffd23f", "#3fa7ff", "#5fd35a", "#ff8ad0", "#ffffff")):
    """Paper bits thrown from a point."""
    q = f.t - t0
    if q <= 0: return
    r = np.random.default_rng(seed); V = r.normal(0, 1, (n, 3)) * np.array([1, 0.8, 0.7]) * sp * 0.45 + np.array([0, 0, up]); k = 1.9; S = np.asarray(P, float) + V * (1 - math.exp(-k * q)) / k + np.array([0, 0, -1.1]) * q * q; ph = r.uniform(0, 6.28, (n, 2)); fr = r.uniform(5, 13, (n, 2)); ci = r.integers(len(cols), size=n)

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, S, 0.1)
        for i in range(n):
            if not v[i]: continue
            s = size * f.cam.fpx / d[i]; l.c.save(); l.c.translate(float(x[i]), float(y[i])); l.c.rotate(math.degrees(ph[i, 0] + fr[i, 0] * q)); l.c.scale(1, abs(math.cos(ph[i, 1] + fr[i, 1] * q)) * 0.9 + 0.1); l.c.drawRect(skia.Rect.MakeXYWH(-s / 2, -s / 3, s, s * 0.66), X.paint(X.rgb(cols[ci[i]]), min(1, q * 20))); l.c.restore()
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.front.append(fn)


def wind_lines(f, y0, y1, n, a, seed=1, speed=2600, c="#ffffff", L=(200, 520), w=(2, 7), dirn=-1, slope=0.0):
    """Streaks of rushing air across the picture."""
    r = np.random.default_rng(seed); I = []
    for i in range(n):
        y = r.uniform(y0, y1); l_ = r.uniform(*L); v = speed * r.uniform(0.7, 1.3); span = 1080 + 2 * l_; x = (r.uniform(0, span) + dirn * v * f.t) % span - l_; I.append(([(x, y + slope * x), (x + l_, y + slope * (x + l_))], r.uniform(*w), c, a * r.uniform(0.4, 1)))
    f.front.append(ink_lines(f, I, blur=1.5))


def spray(P, v, t0, n, seed, life=(0.3, 0.7), sz=(0.02, 0.06), cols=("#8a5a36",), g=9.0, sp=1.0, stuck=None):
    """Particles thrown by something: returns a drawing step factory for film frames."""
    r = np.random.default_rng(seed); V = np.asarray(v, float) + r.normal(0, sp, (n, 3)); L = r.uniform(*life, n); S = r.uniform(*sz, n); ci = r.integers(len(cols), size=n); P0 = np.asarray(P, float)

    def add(f):
        q = f.t - t0
        if q <= 0 or q > life[1]: return
        A = P0 + V * q + np.array([0, 0, -g / 2]) * q * q; B = P0 + V * max(0, q - 0.02) + np.array([0, 0, -g / 2]) * max(0, q - 0.02) ** 2

        def fn(D, z):
            l = X.Lay(f.cam); x, y, d, v_ = X.vis(f.cam, z, A, 0.2); x0, y0, _ = f.cam.project(B)
            for i in range(n):
                if v_[i] and q < L[i]: l.c.drawLine(float(x0[i]), float(y0[i]), float(x[i]), float(y[i]), X.paint(X.rgb(cols[ci[i]]), min(1.0, 3 * (1 - q / L[i])), max(1.2, S[i] * f.cam.fpx / d[i])))
            rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
        f.front.append(fn)
    return add


def bird(f, pos, hr=0.15, flip=False, t=None, tilt=0.0, zf=0.6, blur=0.0, **k):
    f.draw(lambda a: C3.bird(a, f.t), 1.0, pos, size=hr, flip=flip, tilt=tilt, zf=zf, blur=blur, noshadow=k.get("noshadow", False))


# ------------------------------------------------------------------ workshop
TX, TIP = 2.0, -6.0                                         # the nose in the workshop: tip at y = -6, pointing to -y


def on_nose(s, dx=0.0): return np.array([TX + dx, TIP + s, sect("long", s)[1]])


BOLT = np.array([TX, TIP + 1.02, 1.50])


def turn(a, x, y, ang, fn):
    with a.at(x, y, ang): fn(a)


def rider(f, s=1.5, wr=None, size=HR, zf=1.6, far=True, sway=0.0, lift=0.0, foot=2.86, under=None, over=None, knee=None, **pose):
    """Hero astride the nose. wr = (bolt point, handle angle): both hands on the big wrench."""
    P = on_nose(s) + [0, 0, lift]; K = knee or {-1: ((-1.10, 2.86 + 0.05 * math.sin(f.t * 9)), (-1.30 + 0.10 * math.sin(f.t * 6), 3.86)), 1: ((1.02, 2.80), (1.24 + 0.08 * math.sin(f.t * 6 + 1), 3.72))}
    if wr is not None:
        c = f.cam; px_, py_, z = c.project(P); q = size * c.fpx / float(z); bx, by, _ = c.project(wr[0]); bx, by = (float(bx) - float(px_)) / q, (float(by) - float(py_)) / q + foot; a_ = math.radians(wr[1]); L = 2.55; e = lambda k: (bx + L * k * math.cos(a_), by + L * k * math.sin(a_)); pose.setdefault("hl", e(0.78)); pose.setdefault("hr", e(1.0)); pose.setdefault("sl", "fist"); pose.setdefault("sr", "fist"); pose.setdefault("front", "lr"); pose.setdefault("rl", wr[1] - 90); pose.setdefault("rr", wr[1] - 90); u0 = under

        def under2(a, p):
            if u0: u0(a, p)
        ov = over

        def over2(a, p):
            if ov: ov(a, p)
        old = dict(pose)

        def paintw(a, p):
            with a.at(bx, by, wr[1]): C.wrench(a, L)
        pose["pl"] = lambda a, rot, side: _in_body(a, pose_ref[0], paintw)
        over, under = over2, under2
    pose_ref = [None]; t = f.t; pose.setdefault("t", t)
    if far:
        p2 = rig.pose("hero", legfn=C.bent(K, only=1), t=t, lean=pose.get("lean", 0)); f.draw(lambda a: rig.legs(a, p2, 0.27, 2.55, (-0.36, 0.62), 4.28, 0.165, lambda x, y, d: rig.layer_boot(a, "hero", x, y, d, "#96592f")), foot, P + [0, 0.02, 0], size=size, zf=0.05, noshadow=True)
    p = rig.pose("hero", legfn=C.bent(K, only=-1 if far else None), **pose); pose_ref[0] = p

    def paint(a):
        if under: under(a, p)
        rig.hero(a, p)
        if over: over(a, p)
    return f.draw(paint, foot, P, size=size, zf=zf, tilt=sway)


def _in_body(a, p, fn):
    """Called inside a hand frame: go back to the character's own space (hands hang inside body_xf, so undo the hand offset only)."""
    H = p["hl"]
    with a.at(-H[0], -H[1]): fn(a, p)


_sp1 = X.Sparks([(a, a + 0.10, 420, lambda t: BOLT + [0, -0.05, 0.05], (-0.4, -0.7, 0.8), 0.55, 3.2) for a in (0.02, 0.52, 0.86)], seed=5)


@act("01")
def s01(f):
    t = f.t; ph = [(-0.30, 0.16), (0.30, 0.62), (0.77, 0.98)]; k = 0.0                       # three pulls on the wrench
    for a, b in ph:
        if t >= a: k = ss(t, a, b) if t < b + 0.05 else 1 - ss(t, b + 0.05, b + 0.14)
    ang = lerp(-78, -30, k); j = pulse(t, 0.14, 0.05) + pulse(t, 0.60, 0.05) + pulse(t, 0.95, 0.05)
    rider(f, 1.5, wr=(BOLT, ang), lean=lerp(-8, 13, k), ht=lerp(-6, 7, k) - 2 * j, mouth="grin" if j > 0.25 else "smirk", lid=0.20 + 0.3 * j, lid2=0.16 + 0.3 * j, browA=0.4, look=0.5, looky=0.4, sq=0.03 * j)
    s = 0.42; p = on_nose(s); bird(f, p + [0, 0, 0.0 + 0.05 * abs(math.sin(t * 9))], 0.145, flip=True, tilt=4 * math.sin(t * 9))
    f.front.append(lambda D, z: X.screen(D, _sp1.draw(f.cam, z, t, w=0.010), 0.9, 14, (1, 0.75, 0.42))); f.focus = 3.7; f.dofk = 0.8
    if j > 0.3: light(f, lambda: X.flash(f.cam, BOLT, 0.35, (1.0, 0.75, 0.4), 0.5 * j))


@act("02")
def s02(f):
    """A tape measure runs along the nose, passes the end of the bus, and keeps going."""
    q = f.q / f.d; e = 15.0 * min(1.0, 0.10 + 1.12 * q ** 0.8); S = np.linspace(0.0, max(0.3, e), 90); P = np.array([[TX - 0.02, TIP + s, sect("long", s)[1] + 0.03] for s in S]); BUS = 11.9

    def tape(D, z):
        x, y, d = f.cam.project(P); l = X.Lay(f.cam); w = 0.30 * f.cam.fpx / d
        pts = np.stack([x, y], 1); X.ribbon(l.c, pts + 0, w * 1.28, X.rgb("#241a10"), np.ones(len(S)), blend=skia.BlendMode.kSrcOver); X.ribbon(l.c, pts, w, X.rgb("#ffd21f"), np.ones(len(S)), blend=skia.BlendMode.kSrcOver)
        for s in np.arange(0.5, e, 0.5):
            i = int(np.searchsorted(S, s)); i = min(max(i, 1), len(S) - 2); dx, dy = pts[i + 1] - pts[i - 1]; n = math.hypot(dx, dy) + 1e-6; nx, ny = -dy / n, dx / n; k = w[i] * (0.5 if s % 1 == 0 else 0.28); l.c.drawLine(float(pts[i][0] + nx * w[i] * 0.5), float(pts[i][1] + ny * w[i] * 0.5), float(pts[i][0] + nx * (w[i] * 0.5 - k)), float(pts[i][1] + ny * (w[i] * 0.5 - k)), X.paint(X.rgb("#7a1a12" if s % 1 == 0 else "#241a10"), 1, max(1.5, w[i] * 0.09)))
        i = -1; l.c.drawCircle(float(x[i]), float(y[i]), float(w[i] * 0.95), X.paint(X.rgb("#241a10"), 1)); l.c.drawCircle(float(x[i]), float(y[i]), float(w[i] * 0.76), X.paint(X.rgb("#e2402c"), 1)); l.c.drawCircle(float(x[i]), float(y[i]), float(w[i] * 0.30), X.paint(X.rgb("#ffffff"), 1))
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.front.append(tape)
    # the hero runs along the nose with the tape, the old hands watch from beside the bus
    s = min(14.6, e); P0 = on_nose(s, 0.0); f.card("hero", P0 + [0, 0.02, 0.02], walk=f.t * 3.4, face=1, hr=(1.25, 0.5 + 0.1 * math.sin(f.t * 20)), sr="open", rr=-80, hl=(-0.85, 2.7), sl="fist", mouth="grin", lid=0.2, lid2=0.16, lean=5, size=0.40, zf=1.0)
    for n, x, y, h, fl in (("beard", -0.25, -7.6, 0.36, False), ("bun", -4.15, -7.2, 0.36, False)):
        f.card(n, (x, y, 0), size=h, look=0.9, ht=-7, eyes="wide", hl=(-0.62, 0.62) if n == "beard" else None, sl="open", rl=-60, flip=fl)
    f.card("boss", (-2.3, -9.6, 0), size=0.36, look=0.9, ht=-6, eyes="wide", browA=0.0, mouth="o", open=0.7, hl=(-0.9, 2.2), hr=(1.5, 1.5)) if False else None
    k = pulse(f.t, f.s.t0 + 0.62, 0.10); x, y, _ = px(f, (TX, TIP + BUS, 3.2)); f.dofk = 0.0; f.evb = 0.05


def bow(a, k=1.0):
    """Big gift bow, about 3 wide."""
    for s in (-1, 1):
        a.shape(smooth([(s * 0.10, 0.10), (s * 0.55, 0.75), (s * 0.95, 1.65 * k, "c"), (s * 0.62, 1.50 * k), (s * 0.38, 1.80 * k, "c"), (s * 0.02, 0.50)]), "#d8262c", 0.066, shade="#6d0b14", sa=0.6)
        a.shape(smooth([(s * 0.08, 0.0), (s * 0.55, -0.78), (s * 1.42, -0.92), (s * 1.62, -0.10), (s * 1.30, 0.55), (s * 0.55, 0.42)]), "#ef3038", 0.070, shade="#7d0d18", sa=0.6, sdx=0.10, sdy=0.12, sblur=0.10, lite="#ffa79a", la=0.7); a.shape(smooth([(s * 0.42, -0.02), (s * 0.82, -0.36), (s * 1.22, -0.20), (s * 1.02, 0.20), (s * 0.70, 0.18)]), "#8f0f1c", 0.044)
    a.shape(rrect(-0.30, -0.30, 0.60, 0.60, 0.18), "#ff4148", 0.066, shade="#7d0d18", sa=0.5, lite="#ffb3a6")


@act("03")
def s03(f):
    t = f.t; q = f.q; pop = back(q, 0.0, 0.22); P = np.array([TX, TIP + 1.02, 1.02])
    r = 0.44

    def ribbon3(D, z):
        """Red ribbon wound around the new nose."""
        l = X.Lay(f.cam)
        for s0 in (2.6, 5.6):
            w, tp, bt = sect("long", s0); th = np.linspace(-0.25 * math.pi, 1.25 * math.pi, 60); zc = bt + (tp - bt) * 0.47; Q = np.stack([TX + (w + 0.02) * np.cos(th), np.full(60, TIP + s0), np.where(np.sin(th) > 0, zc + (tp - zc + 0.02) * np.sin(th), zc + (zc - bt) * np.sin(th))], 1); x, y, d = f.cam.project(Q); X.ribbon(l.c, np.stack([x, y], 1), 0.30 * f.cam.fpx / d, X.rgb("#ef3038"), np.full(60, 1.0), blend=skia.BlendMode.kSrcOver)
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.draw(lambda a: bow(a, 1.0 + 0.1 * math.sin(t * 8)), 0.0, (TX, TIP + 0.55, 1.36), size=0.34 * pop, tilt=5 * math.sin(t * 5), zf=2.0, noshadow=True)
    k = back(q, 0.05, 0.35); f.card("hero", (0.62, -7.7, 0), hl=(-1.55, lerp(2.0, 0.55, k)), sl="open", rl=-150, hr=(1.75, lerp(2.0, 0.42, k)), sr="open", rr=-28, mouth="grin", lid=0.14, lid2=0.10, browL=0.14, browR=0.16, ht=4 * math.sin(t * 7), lean=-3, front="lr", lift=0.05 * abs(math.sin(t * 8)) * (q > 0.3))
    f.card("bun", (-1.55, -5.6, 0), look=0.9, eyes="wide", mouth="o", open=0.9, hl=(-0.70, 0.72), sl="open", rl=-70, ht=-4); f.card("beard", (-2.75, -5.0, 0), look=0.9, eyes="wide", ht=-5, mouth="o", open=0.9)
    bird(f, np.array([0.62, -7.68, 4.74 * HR + 0.985 * HR + 0.05 * abs(math.sin(t * 8)) * (q > 0.3)]), 0.14)
    confetti(f, (0.9, -8.6, 0.5), f.s.t0 + 0.08, 90, 5.0, up=4.6)
    for i, (s, t0) in enumerate(((3.0, 0.30), (7.0, 0.62), (1.4, 0.95), (9.5, 1.2))): glint(f, on_nose(s) + [-0.25, 0, -0.05], 0.75, 0.95 * pulse(q, t0, 0.09), 20 + 300 * q)
    f.focus = 5.2; f.dofk = 0.6


@act("04")
def s04(f):
    t, q = f.t, f.q; st = 0.50; k = min(1.0, q / st); A, B = gp("04", 70, 1500), gp("04", 330, 1520); p = lerp(A, B, 1 - (1 - k) ** 1.2); z_ = sz("04", B, 118); stop = ss(q, st, st + 0.06); j = pulse(q, st + 0.12, 0.07); see = ss(q, st + 0.20, st + 0.55)
    f.card("boss", p, size=z_, face=1, walk=None if stop > 0.5 else q * 2.9, pr=mug(0.2 + 1.5 * stop, t, 1.0, 0.95 * ss(q, st + 0.02, st + 0.10)), sr="none", hr=(1.55, 1.10 - 0.15 * j), hl=lerp((-1.35, 2.1 + 0.2 * math.sin(t * 16)), (-1.75, 1.45), stop), sl="fist" if stop < 0.5 else "open", eyes="drop" if stop < 0.5 else "wide", look=lerp(0.2, 1.0, stop), looky=lerp(0.1 * stop, -0.8, see),
           mouth="flat" if stop < 0.5 else "o", open=0.4 + 0.6 * see, browA=lerp(0.8, 0.0, stop), browL=0.14 * stop, browR=0.14 * stop, hat=1 + 0.35 * j, lift=0.10 * j, lean=3 * (1 - stop) - 6 * j - 4 * see, ht=-3 * stop - 11 * see)
    rider(f, 1.75, lean=-4, mouth="smile", lid=0.3, lid2=0.26, look=-1.0, looky=0.5, hr=(1.30, 0.30 + 0.06 * math.sin(t * 15)), rr=-90 + 22 * math.sin(t * 15), sr="open", front="r", ht=-6, far=False, knee={-1: ((-1.10, 2.80), (-1.20, 3.70)), 1: ((1.02, 2.80), (1.24, 3.72))}, zf=1.2)
    f.focus = 5.0; f.dofk = 0.8


@act("05")
def s05(f):
    t, q = f.t, f.q; k = inn(q, 0.15, 0.95, 1.3); st = ss(q, 0.75, 1.0); sh = 0.025 * k * math.sin(t * 95); boil = ss(q, 0.9, 1.05)
    f.card("boss", (-1.45 + sh, -5.0, 0.13), flush=k, steam=1.2 * st, vein=ss(q, 0.5, 0.7), eyes="wide" if q < 0.42 else "drop", lid=0.18 + 0.10 * math.sin(t * 40) * k, mouth="o" if q < 0.30 else "grit", open=0.6, browA=lerp(0.0, 1.35, ss(q, 0.3, 0.6)), hat=1 + 0.12 * boil * abs(math.sin(t * 38)) + 0.16 * boil, mo=1.2 * k, sq=0.02 * math.sin(t * 60) * k, ht=1.6 * math.sin(t * 57) * k, hl=(-1.5, 2.0), hr=(1.5, 2.0), sl="fist", sr="fist", lean=-2 * k, look=0.5 * (1 - k))
    if boil > 0:
        c = -1.45; items = []
        for i in range(12):
            u = (t * 1.7 + i / 12) % 1.0; r = np.random.default_rng(i); items.append(((c + (0.35 + 0.5 * u) * (1 if i % 2 else -1) * r.uniform(0.7, 1.1), -5.0, 1.62 + 0.75 * u), 0.10 + 0.22 * u, 0.75 * boil * (1 - u) * min(1, 6 * u), i, 200 * u))
        f.front.append(lambda D, z: X.dust(D, f.cam, z, items, (1, 1, 1), (0.80, 0.78, 0.88)))
    f.shake = 0.5 * k ** 2; f.li["card"] = dict(f.li["card"]); f.focus = 2.95; f.dofk = 1.4; f.evb = 0.0
    if k > 0.3: f.back.append(lambda D, z: np.clip(D * (1 + np.array([0.20, -0.10, -0.14], f32) * k), 0, 1))


@act("06")
def s06(f):
    t, q = f.t, f.q; v = loud(t); B = gp("06", 285, 1790); zb = sz("06", B, 170); hs = 0.95
    f.card("boss", B, size=zb, flush=0.95, vein=1, steam=0.35, mouth="yell", open=0.35 + 0.75 * v, browA=1.4, lid=0.2, look=1.0, looky=-0.5, ht=-9 - 4 * v, lean=10 + 5 * v, hr=(1.95, 0.55), sr="point", rr=-28, hl=(-1.3, 2.3), sl="fist", front="r", hat=1 + 0.20 * v, mo=1.5 * v, sq=-0.03 * v)
    rider(f, hs, lean=-15 - 5 * v, ht=-10 - 4 * v, mouth="flat", eyes="shut" if v > 0.75 else "drop", lid=0.55, lid2=0.55, look=-0.8, gog=0.0, hl=(-1.15, 2.35), hr=(1.25, 2.30), sl="fist", sr="fist", under=lambda a, p: blown(a, t, v, p), far=True)
    # the shout itself: rings of air from his mouth to the hero's face
    a, b = f.at("boss", B, (0.25, 0.45), hr=zb), on_nose(hs) + [0, 0, 0.75]; xa, ya, _ = px(f, a); xb, yb, _ = px(f, b); L = []; ang = math.atan2(yb - ya, xb - xa)
    for i in range(7):
        u = (t * 3.2 + i / 7) % 1; c = (xa + (xb - xa) * u, ya + (yb - ya) * u); r = 40 + 150 * u; th = np.linspace(-0.62, 0.62, 14) + ang; L.append(([(c[0] - r * 0.8 * math.cos(ang) + r * math.cos(h), c[1] - r * 0.8 * math.sin(ang) + r * math.sin(h)) for h in th], 7 * (1 - 0.4 * u), "#ffffff", 0.75 * v * math.sin(math.pi * u)))
    f.front.append(ink_lines(f, L, 1.0)); f.shake = 0.5 * v; f.focus = 4.3; f.dofk = 0.7
    r = np.random.default_rng(4); D_ = []
    for i in range(16):
        u = (t * 2.3 + r.random()) % 1; y = lerp(ya, yb, u) + (r.random() - 0.5) * 190 * u + 90 * u * u; x = lerp(xa, xb, u); D_.append(([(x, y), (x + 9 * math.cos(ang), y + 9 * math.sin(ang))], 7, "#d9f3ff", 0.85 * v * (1 - u)))
    f.front.append(ink_lines(f, D_))


def blown(a, t, v, p):
    """Hair streaming backwards in the shout."""
    with rig.body_xf(a, p, 4.74, 2.6):
        with a.at(p["hx"], p["hy"] + 0.55, p["ht"]):
            with a.at(0, -0.55):
                for i in range(8):
                    y = -1.02 + 0.17 * i; x0 = 0.42 + 0.075 * i; L = 1.05 + 0.25 * v + 0.14 * (i % 2); q = [(x0, y), (x0 + 0.45 * L, y - 0.05 + 0.05 * math.sin(40 * t + i)), (x0 + L, y - 0.10 + 0.13 * math.sin(36 * t + 1.7 * i))]; a.line(q, 0.27, INK, taper=(0.0, 0.8)); a.line(q, 0.15, "#6b3a24", taper=(0.0, 0.8))


@act("07")
def s07(f):
    t, q = f.t, f.q; v = loud(t); d = back(q, 0.0, 0.22); g = f.w(2, 5) + 0.10; n = 0.45 + 2.9 * back(t, g, g + 0.42, 1.2); sw = 7 * math.exp(-3 * q) * math.sin(q * 14)
    f.draw(lambda a: C.puppet(a, n, t), 3.46, (0.12, -6.15, 0.36 + 1.6 * (1 - d)), size=0.34, tilt=sw, zf=1.0)
    f.card("boss", (-1.12, -5.95, 0), flush=0.9, vein=1, steam=0.6, mouth="yell", open=0.35 + 0.75 * v, browA=1.4, lid=0.2, look=1.0, ht=-3 - 5 * v, lean=5 + 4 * v, hr=(1.75, 1.05), sr="point", rr=-8, hl=(-1.3, 2.3), sl="fist", hat=1 + 0.2 * v, mo=1.5 * v)
    P = f.at(3.46, (0.12, -6.15, 0.36), (n + 0.15, 0.14), hr=0.34); glint(f, P, 0.5, pulse(t, g + 0.40, 0.09), 30)
    f.shake = 0.35 * v; f.focus = 3.6; f.dofk = 0.8


@act("08")
def s08(f):
    t, q = f.t, f.q; k = back(q, 0.0, 0.30)
    c = rider(f, 1.75, look=0.0, ht=lerp(-9, 4, k) + 2 * math.sin(t * 5), lean=lerp(-5, 3, k), mouth="smirk" if q < 0.25 else "smile", lid=0.34 + 0.6 * blink(q, 0.85), lid2=0.26 + 0.6 * blink(q, 0.85), browR=0.16 * k, hr=(lerp(1.0, 1.30, k), lerp(2.0, 0.62 + 0.06 * math.sin(t * 9), k)), sr="point", rr=-80, hl=(-0.95, 2.45), sl="fist", front="r",
              knee={-1: ((-1.12, 2.80), (-1.36, 3.80)), 1: ((1.12, 2.80), (1.36, 3.80))}, far=False, zf=1.2)
    H = f.at(2.86, c["pos"], (0.05 + 0.02 * math.sin(t * 5), -0.98)); bird(f, H, 0.15, tilt=3 * math.sin(t * 5), zf=1.5, noshadow=True)
    # the boss stamps and shakes his fists beside the nose, and nobody listens
    p = abs(math.sin(t * 11.0)); B = gp("08", 168, 1500); zb = sz("08", B, 100); w_ = math.sin(t * 22)
    f.card("boss", B, size=zb, flush=0.9, steam=0.7, vein=1, mouth="yell", open=0.25 + 0.35 * abs(math.sin(t * 17)), browA=1.3, look=0.9, looky=-0.4, hl=(-1.15, 1.05 + 0.35 * w_), hr=(1.15, 1.05 - 0.35 * w_), sl="fist", sr="fist", rl=-90, rr=-90, lift=0.10 * p, sq=0.05 * (1 - p), ht=4 * w_, zf=0.35)
    f.focus = 3.4; f.dofk = 0.6


@act("13")
def s13(f):
    t, q = f.t, f.q; r = 0.62 * ss(q, 0.15, 1.45) + 0.03; popt = 1.52; n = lambda p: 2.5 * math.sin(t * 6 + p); G_ = lambda x, y: gp("13", x, y)
    A, B, C_ = G_(200, 1560), G_(560, 1500), G_(900, 1560); f.card("beard", A, size=sz("13", A, 158), look=0.7, looky=0.9, ht=9 + n(0), lean=8, lid=0.35, hl=(-0.95, 2.3)); f.card("bun", B, size=sz("13", B, 150), look=0.0, looky=1.0, ht=2 + n(1), lean=0, lid=0.35, lift=0.10); f.card("laugher", C_, size=sz("13", C_, 160), ht=-10 + 4 * math.sin(t * 13), lean=-7, lift=0.03 * abs(math.sin(t * 9)))
    on = q < popt; pop_ = pulse(q, popt + 0.03, 0.05)

    def gum(a, p):
        with a.at(p["hx"], p["hy"] + 0.55, p["ht"]):
            with a.at(0.10, -0.55 + 0.46):
                if on: C.bubble(a, r * (1 + 0.03 * math.sin(t * 22)), -0.02 - r * 0.5, 0.10 + 0.0)
                else:
                    a.shape(smooth([(-0.55, -0.35), (-0.2, -0.22), (0.1, -0.52), (0.32, -0.20), (0.66, -0.28), (0.46, 0.05), (0.60, 0.35), (0.18, 0.24), (-0.1, 0.50), (-0.28, 0.20), (-0.62, 0.25), (-0.42, -0.02)]), "#ff8fc0", 0.05, shade="#c23a7c", sa=0.5)
    H = G_(545, 1830); z_ = sz("13", H, 158); f.card("hero", H, size=z_, mouth="o" if on else "flat", open=0.2, eyes="drop" if on else "wide", lid=0.42, lid2=0.38, look=0.0, looky=-0.5, hl=(-0.72, 2.30), hr=(0.78, 2.30), sl="fist", sr="fist", over=gum, ht=2 * math.sin(t * 4))
    if pop_ > 0.05: x, y, _ = px(f, f.at("hero", H, (0.1, 0.4), hr=z_)); f.front.append(rays(f, x, y, 100, 110 + 190 * (1 - pop_ * 0.3), 16, "#ffd6ea", pop_, 11))
    f.focus = 3.0; f.dofk = 0.5


def scroll(a, L, t):
    """The plan in his hands, unrolled downward by L head units; it shows a nose that never ends."""
    W2 = 1.30; wv = lambda y: 0.05 * math.sin(5 * t + 1.3 * y); n = 24; ys = [L * i / n for i in range(n + 1)]
    p = smooth([(-W2 + wv(y), y) for y in ys] + [(W2 + wv(y), y) for y in reversed(ys)], k=0.2); a.shape(p, "#2559a8", 0.07, shade="#0c2550", sa=0.5, sdx=0.10, sdy=0.05, sblur=0.10, lite="#7fb0f5", la=0.5)
    with a.clip(p):
        for i in range(-3, 4): a.line([(0.4 * i + wv(y), y) for y in ys[::4]], 0.012, "#8fb9f0", 0.45, taper=None)
        for y in [0.4 * i for i in range(int(L / 0.4) + 1)]: a.line([(-W2, y), (W2, y)], 0.012, "#8fb9f0", 0.45, taper=None)
        w = lambda y: 0.78 * min(1.0, max(0.0, (y - 0.30) / 6.2)) ** 0.62
        a.line([(-w(y) + wv(y), y) for y in np.linspace(0.30, max(0.5, L), 24)], 0.050, "#ffffff", taper=(0.0, 0.0)); a.line([(w(y) + wv(y), y) for y in np.linspace(0.30, max(0.5, L), 24)], 0.050, "#ffffff", taper=(0.0, 0.0)); a.line([(wv(y), y) for y in np.linspace(0.5, max(0.6, L), 12)], 0.02, "#ffffff", 0.7, taper=None)
    a.shape(rrect(-W2 - 0.12, -0.17, 2 * W2 + 0.24, 0.28, 0.13), "#e9d9b4", 0.055, shade="#a88a52"); a.shape(rrect(-W2 - 0.10 + wv(L), L - 0.14, 2 * W2 + 0.20, 0.34, 0.16), "#cfe0f8", 0.055, shade="#5a7fb5")


@act("14a")
def s14a(f):
    t, q = f.t, f.q; L = 0.5 + 4.5 * out(q, 0.05, 0.62, 2.2); H = (-3.72, -5.35, 0.0); P = (-3.72, -5.42, 0.0)
    f.card("hero", H, hl=(-1.28, -0.35), hr=(1.38, -0.35), sl="fist", sr="fist", rl=-90, rr=-90, lift=0.0, mouth="grin", eyes="drop", lid=0.2, lid2=0.16, browL=0.15, browR=0.15, front="lr", hy=-0.35)
    f.draw(lambda a: scroll(a, L, t), rig.FOOT["hero"], P, size=HR, zf=0.4, noshadow=False) if False else None
    f.cards[-1]["painter"] = _with_scroll(f, L, t)
    A, B = gp("14a", 165, 1500), gp("14a", 925, 1530); f.card("bun", A, size=sz("14a", A, 128), look=0.8, looky=0.6, eyes="wide", ht=8, mouth="o", open=0.7); f.card("beard", B, size=sz("14a", B, 138), look=-0.8, looky=0.6, ht=-9, eyes="wide"); f.focus = 3.6; f.dofk = 0.8


def _with_scroll(f, L, t):
    k = 0.72 - 0.0; p = rig.pose("hero", t=t, hl=(-1.36, 0.92), hr=(1.42, 0.92), sl="fist", sr="fist", rl=-90, rr=-90, mouth="grin", lid=0.2, lid2=0.16, browL=0.15, browR=0.15, front="lr", ht=3 * math.sin(t * 8), hy=-0.05)

    def paint(a):
        p0 = dict(p, sl="none", sr="none"); rig.hero(a, dict(p0, front=""))
        with a.at(0.03, 1.05): scroll(a, min(L, 3.62), t)
        for s, H in ((-1, p["hl"]), (1, p["hr"])): rig.hand(a, "fist", H[0], H[1] + 0.05, -90, 1 if s > 0 else -1, 0.95)
    return paint


@act("15")
def s15(f):
    t, q = f.t, f.q; push = back(q, 0.05, 0.30); no = math.sin(q * 17) * ss(q, 0.22, 0.34)
    A, B, H = gp("15", 250, 1720), gp("15", 320, 1720), gp("15", 860, 1690); zb, zh = sz("15", B, 150), sz("15", H, 150)
    f.card("boss", lerp(A, B, push), size=zb, flush=0.75, vein=1, steam=0.5, mouth="yell" if q > 0.1 else "grit", open=0.25 + 0.25 * abs(math.sin(t * 16)), browA=1.3, look=1.0, lean=9 * push, ht=-3, hr=(1.55, 1.75), sr="fist", rr=-6, hl=(0.95, 2.05), sl="fist", rl=-6, front="lr", pr=lambda a, rot, side: turn(a, 0.15, 0.02, -7, C.saw))
    f.card("hero", H, size=zh, look=-0.5 + 0.4 * no, hx=0.07 * no, ht=9 * no, eyes="shut" if q > 0.2 else "drop", mouth="flat", lid=0.6, browR=0.1, lean=-4 * push, hl=(0.52, 1.92), hr=(-0.42, 1.76), sl="fist", sr="fist", rl=10, rr=190, bl=1, br=1, front="lr", flip=False, zf=1.0)
    bird(f, f.at("hero", H, (0.07 * no, -0.98), hr=zh), 0.14, flip=True, tilt=-9 * no, zf=1.2, noshadow=True); f.focus = 4.4; f.dofk = 0.7


@act("16")
def s16(f):
    t, q = f.t, f.q; st = math.sin(q * 15); s = 1.55; cut = ss(q, 0.60, 0.74); x0, y0 = -0.25, 2.02

    def lunch(a, p):
        a.shape(rrect(x0 - 1.75, y0 + 0.62, 3.5, 0.20, 0.08), "#b9824c", 0.055, shade="#6b3f1a")
        with a.at(x0, y0 + 0.02): C.sandwich(a, cut)
        k = min(1, q / 0.60); sx, sy = x0 + 1.72 + 0.50 * st, y0 - 0.62 + 0.62 * k
        if cut < 0.98:
            with a.at(sx, sy, -7): a.c.scale(-1, 1); C.saw(a, 4.0)
            rig.hand(a, "fist", sx + 0.12, sy - 0.02, -90, 1, 1.0)
    k = min(1, q / 0.60); hx, hy = x0 + 1.72 + 0.50 * st + 0.12, y0 - 0.62 + 0.62 * k - 0.02
    rider(f, s, mouth="smile" if cut < 0.5 else "grin", lid=0.45 - 0.2 * cut, lid2=0.4 - 0.2 * cut, look=-0.2, looky=0.8, ht=3 + 1.5 * st, lean=2, hr=(hx, hy) if cut < 0.98 else (1.45, 1.55), sr="none" if cut < 0.98 else "open", rr=-90 + 20 * math.sin(t * 16), hl=(-1.30, 2.35), sl="open", rl=60, over=lunch, front="lr", far=False, zf=1.5)
    bird(f, on_nose(0.62), 0.17, tilt=5 * math.sin(t * 10), zf=0.6)
    if cut < 0.5: P = f.at(2.86, on_nose(s), (x0, y0 - 0.1)); spray(P, (0.0, -0.4, 1.4), f.s.t0 + math.floor(q * 4.8) / 4.8, 12, int(q * 4.8), sz=(0.012, 0.026), cols=("#e9b36a", "#64b536", "#f7736a"), sp=0.7)(f)
    f.focus = 2.65; f.dofk = 1.0


@act("17a")
def s17a(f):
    t, q = f.t, f.q
    for i, (n, x, y, r) in enumerate((("beard", 500, 1590, 122), ("bun", 830, 1500, 108), ("laugher", 175, 1560, 116))):
        P = gp("17a", x, y); k = back(q, 0.02 + 0.10 * i, 0.26 + 0.10 * i); u = dict(lid=0.42, look=-0.3) if n != "laugher" else {}; f.card(n, P, size=sz("17a", P, r), lift=0.0, sq=0.25 * (1 - k), ht=3 * math.sin(t * 5 + i), **u)
    f.dofk = 0.4; f.focus = 5.0


@act("17b")
def s17b(f):
    t, q = f.t, f.q; r = 0.30; a1, a2 = t * 11, -t * 10
    for n, x, y, hp, c, a_, fl in (("bun", 190, 1690, 142, (420, 830), a1, False), ("laugher", 900, 1700, 150, (720, 900), a2, True)):
        pos = gp("17b", x, y); z_ = sz("17b", pos, hp); d = float(ray("17b", 0, 0)[0].project(pos)[2]); P = dp("17b", c[0] + 80 * math.cos(a_), c[1] + 60 * math.sin(a_), d); h = f.local(n, pos, P, z_, fl)
        f.card(n, pos, flip=fl, size=z_, hr=h, sr="fist", pr=cloth, front="r", lean=4, ht=2.5 * math.sin(a_), **(dict(look=0.8, looky=-0.4, plans=False) if n == "bun" else {}))
    for x, y, t0 in ((470, 720, 0.30), (640, 1010, 0.75), (560, 800, 1.18)): glint(f, dp("17b", x, y, 5.0), 0.9, pulse(q, t0, 0.10), 20 + 200 * q)
    f.focus = 4.2; f.dofk = 0.4


@act("18")
def s18(f):
    t, q = f.t, f.q; sw = ss(q, 0.48, 0.60); a_ = t * 13; pos = (3.05, -6.85, 0); sz = 0.36; P = np.array([2.35 + 0.30 * math.cos(a_), -6.35, 2.02 + 0.22 * math.sin(a_)]); h1 = f.local("beard", pos, P, sz); h2 = (0.48 + 0.32 * math.cos(a_), -0.98 + 0.16 * math.sin(a_)); h = lerp(h1, h2, sw)
    f.card("beard", pos, size=sz, hr=h, sr="fist", pr=cloth, front="r", br=1, look=-0.9 * (1 - sw), ht=4 * math.sin(a_) * sw, lid=0.62 if sw > 0.5 else 0.42, lean=-3)
    H = f.at("beard", pos, (-0.42, -0.72), hr=sz); glint(f, H + np.array([0, -0.1, 0]), 0.46, 1.0 * pulse(q, 0.98, 0.12) + 0.6 * pulse(q, 0.74, 0.05), 25 + 160 * q); glint(f, np.array([1.45, -6.3, 2.5]), 0.9, pulse(q, 0.22, 0.09), 60 * q)
    f.focus = 2.9; f.dofk = 0.9


def boss_flying(a, t):
    p = rig.pose("boss", t=t, eyes="wide", browA=0.0, mouth="yell", open=1.0, hl=(-1.75, 0.35), sl="open", rl=-140, hr=(1.95, 0.35), sr="open", rr=-40, hat=0, hair=1.0, flush=0.3, legfn=C.bent({-1: ((-0.95, 3.35), (-1.25, 4.05)), 1: ((0.95, 3.35), (1.30, 4.0))}, turn=(20, -20)), look=0.0, lean=0); rig.boss(a, p)


@act("47")
def s47(f):
    """Same view as the first picture: the wall is whole, and then it isn't."""
    q = f.q; hit = 0.26; H = np.array([5.1, -0.70, 2.42])
    if q >= hit: f.usez = "47h"
    e = f.t - plan.END; w = ss(e, -0.30, 0.16)                        # the first pull of picture 01 already starts here, so the film runs on into its first frame
    rider(f, 1.5, wr=(BOLT, lerp(-78, -30, w)), lean=lerp(-8, 13, w), ht=lerp(-6, 7, w), mouth="smirk", lid=0.20, lid2=0.16, browA=0.4, look=0.5, looky=0.4); bird(f, on_nose(0.42) + [0, 0, 0.05 * abs(math.sin(e * 9)) * w], 0.145, flip=True, tilt=4 * math.sin(e * 9) * w)
    k = q - hit
    if k >= 0:
        v = min(1.0, k / 0.36); hx, hy, hd = ray("47", 0, 0)[0].project(H); X0, X1, X2 = np.array([float(hx), float(hy)]), np.array([700.0, 60.0]), np.array([-800.0, 300.0]); e_ = (1 - v) ** 2 * X0 + 2 * v * (1 - v) * X1 + v * v * X2; P = dp("47", e_[0], e_[1], 1 / lerp(1 / float(hd), 1 / 2.6, v ** 1.4)); sp = 620 * k + 25
        f.draw(lambda a: boss_flying(a, f.t), 2.4, P, size=0.33, tilt=-sp, zf=2.0, noshadow=True); it = []; r = np.random.default_rng(8); fade = 1 - ss(k, 0.26, 0.43)
        for i in range(26):
            v = r.normal(0, 1, 3) * [0.5, 1.5, 1.2] + [-2.6, -0.3, 0.7]; e = (1 - math.exp(-3 * k)) / 3; it.append((H + v * e * 2.2, 0.25 + 1.3 * k ** 0.6 * r.uniform(0.6, 1.2), 0.8 * fade * math.exp(-2.0 * k), i, 40 * i + 90 * k))
        f.front.append(lambda D, z: X.dust(D, f.cam, z, it, (0.98, 0.90, 0.76), (0.60, 0.50, 0.42))); spray(H, (-5.0, -1.5, 1.6), f.s.t0 + hit, 70, 3, life=(0.5, 1.3), sz=(0.03, 0.11), cols=("#c9b48a", "#8a5a34", "#5b3a22", "#efe3c4"), sp=1.9)(f); f.shake = 1.6 * math.exp(-5 * k)
        light(f, lambda: X.flash(f.cam, H, 1.6, (1.0, 0.93, 0.75), 0.9 * math.exp(-9 * k)))
    f.focus = 4.2; f.dofk = 0.6
