"""What everybody does in the supercar film, pictures 01 to 26 (workshop and town). The race is in act4b.py."""
import math, sys
sys.path[:0] = ["/home/claude/jet/" + q for q in ("car", "shots", "art", "comp")]
sys.path.append("/home/claude/jet/train")
import cv2, numpy as np, skia
import film4 as M
from film4 import HR, SG, back, f32, inn, lerp, nrm, out, pulse, ss
import vfx as X
import rig, cast3 as C3, cast4 as C, cast5 as C5, fx4 as FX
from rig import capsule, cloth, mug, union
from ink import INK, col, mix, oval, poly, rrect, smooth, op_sub, op_or
import plan, motion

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
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", M.T4 + "voice/vo.wav", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); h = 160; e = np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, np.ones(4) / 4, "same"); _vo = np.clip(e / np.percentile(e, 97), 0, 1) ** 0.7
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
    if (id, u) not in _gp: _gp[(id, u)] = _cam(id, u)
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


def bird(f, pos, hr=0.15, flip=False, tilt=0.0, zf=0.6, blur=0.0, **k):
    f.draw(lambda a: C3.bird(a, f.t), 1.0, pos, size=hr, flip=flip, tilt=tilt, zf=zf, blur=blur, noshadow=k.get("noshadow", False))


def turn(a, x, y, ang, fn):
    with a.at(x, y, ang): fn(a)


COF, COFD, COFL = "#b9753f", "#4a2412", "#f3cf9c"


def tear(x, y, r, dx, dy, L):
    """Drop with its tail behind it: head at x, y, flying along dx, dy (unit), L long."""
    nx, ny = -dy, dx; return smooth([(x + dx * r, y + dy * r), (x + nx * r * .9, y + ny * r * .9), (x - dx * L * .55 + nx * r * .34, y - dy * L * .55 + ny * r * .34), (x - dx * L, y - dy * L, "c"), (x - dx * L * .55 - nx * r * .34, y - dy * L * .55 - ny * r * .34), (x - nx * r * .9, y - ny * r * .9)])


def gush(f, A, B, u0, u1, w0, w1, seed=0, sag=0.10, drops=14, col=(COF, COFD, COFL), where="front", strands=5):
    """A gush of liquid between two world points, in the drawn style: a bundle of strands from u0 to u1 of the way, drops flying round and ahead of it."""
    if u1 - u0 < .02: return
    A, B = np.asarray(A, float), np.asarray(B, float); r = np.random.default_rng(seed); t = f.t; ph, ws, os_, le = r.uniform(0, 6.28, strands), r.uniform(.30, .52, strands), np.linspace(-.62, .62, strands), r.uniform(.78, 1.0, strands)

    def fn(D, z):
        n = 34; l = X.Lay(f.cam); k = f.k; body = []; hi = []
        def line(u): P = A + (B - A) * u[:, None] - np.array([0, 0, sag])[None] * (4 * u * (1 - u))[:, None]; x, y, d = f.cam.project(P); d = np.maximum(d, .10); w = (w0 + (w1 - w0) * u) * f.cam.fpx / d; tx, ty = np.gradient(x), np.gradient(y); m = np.hypot(tx, ty) + 1e-6; return x, y, d, w, -ty / m, tx / m, tx / m, ty / m
        for i in range(strands):
            u = np.linspace(u0, u0 + (u1 - u0) * le[i], n); x, y, d, w, nx, ny, tx, ty = line(u); q = np.linspace(0, 1, n); o = w * .5 * (os_[i] * (.45 + .55 * q) + .16 * np.sin(9 * q - 21 * t + ph[i])); h = w * ws[i] * .5 * np.minimum(1, (1 - q) * 5) ** .7 * np.minimum(1, q * 7 + (.35 if u0 < .02 else 0)) * (1 + .20 * np.sin(23 * q - 30 * t + ph[i])); cx, cy = x + nx * o, y + ny * o; ok = np.isfinite(cx); body.append(smooth([(float(a), float(b)) for a, b in zip(cx + nx * h, cy + ny * h)] + [(float(a), float(b)) for a, b in zip((cx - nx * h)[::-1], (cy - ny * h)[::-1])])); hi.append((smooth([(float(a), float(b)) for a, b in zip((cx + nx * h * .30)[3:-5], (cy + ny * h * .30)[3:-5])], closed=False), float(np.median(h)) * .36))
        u = u0 + (u1 - u0) * r.uniform(.25, 1.10, max(2, drops)); u = np.sort(u); x, y, d, w, nx, ny, tx, ty = line(np.maximum(u, .001)); o = r.uniform(.40, .95, len(u)) * r.choice([-1, 1], len(u)) * w; s_ = w * r.uniform(.035, .11, len(u)) + 1.5 * k
        for i in range(drops):
            if d[i] > .75: body.append(tear(float(x[i] + nx[i] * o[i]), float(y[i] + ny[i] * o[i]), float(s_[i]), float(tx[i]), float(ty[i]), float(s_[i]) * 4.0))
        ink = min(8 * k, max(1.6, .012 * f.cam.fpx / float(np.median(d)))); p = union(body); l.c.drawPath(p, X.paint(X.rgb(col[1]), 1, ink * 2)); l.c.drawPath(p, X.paint(X.rgb(col[0]), .96))
        for q, w_ in hi[::2]: l.c.drawPath(q, X.paint(X.rgb(col[2]), .62, max(1.0, w_ * .55)))
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    getattr(f, where).append(fn)


def spit(f, A, t0, t1, n, seed, v=6.2, spread=.30, size=(.010, .030), col=(COF, COFD, COFL)):
    """Drops that fly from a mouth straight at the lens and past it."""
    A = np.asarray(A, float); r = np.random.default_rng(seed); b = np.sort(r.uniform(t0, t1, n)); D_ = nrm(f.cam.loc - A) + r.normal(0, spread, (n, 3)) * [1, .5, 1]; V = D_ * (v * r.uniform(.7, 1.25, (n, 1))); S = r.uniform(*size, n)

    def fn(D, z):
        ag = f.q - b; l = X.Lay(f.cam); k = f.k; I = []
        P = A + V * np.maximum(ag, 0)[:, None] + np.array([0, 0, -4.0]) * np.maximum(ag, 0)[:, None] ** 2; Q = A + V * np.maximum(ag - .022, 0)[:, None] + np.array([0, 0, -4.0]) * np.maximum(ag - .022, 0)[:, None] ** 2; x, y, d = f.cam.project(P); x0, y0, d0 = f.cam.project(Q)
        for i in np.argsort(-d):
            if ag[i] <= 0 or d[i] < .32 or d0[i] < .32: continue
            q = math.hypot(x[i] - x0[i], y[i] - y0[i]) + 1e-6; s_ = float(S[i] * f.cam.fpx / d[i]); I.append(tear(float(x[i]), float(y[i]), s_, float((x[i] - x0[i]) / q), float((y[i] - y0[i]) / q), max(2.2 * s_, min(5 * s_, q * 1.6))))
        if not I: return D
        for p in I: l.c.drawPath(p, X.paint(X.rgb(col[1]), 1, 5 * k))
        for p in I: l.c.drawPath(p, X.paint(X.rgb(col[0]), 1))
        rgb, a = l.arr(); return X.alpha_over(D, rgb, a)
    f.front.append(fn)


def splats(f, L, col=COF, a=.86):
    """Coffee on the lens: (x, y, r, seconds since it hit) in pixels of 1080. It bursts outwards and then runs down the glass."""
    def fn(D, z):
        l = X.Lay(f.cam); k = f.k
        for i, (x, y, r_, q) in enumerate(L):
            if r_ <= 0 or q <= 0: continue
            R = np.random.default_rng(50 + i); e = 1 - (1 - min(1, q / .10)) ** 2; parts = [oval(x * k, y * k, r_ * .80 * e * k, r_ * .74 * e * k, wob=.05, seed=i)]
            for j in range(8): b = 2 * math.pi * (j + .7 * R.random()) / 8; ro = r_ * R.uniform(.95, 1.55) * e; parts.append(tear((x + ro * math.cos(b)) * k, (y + ro * math.sin(b)) * k, r_ * R.uniform(.09, .20) * k, math.cos(b), math.sin(b), ro * .80 * k)); rs = ro * R.uniform(1.25, 1.6); parts.append(oval((x + rs * math.cos(b + .2)) * k, (y + rs * math.sin(b + .2)) * k, r_ * .07 * k, r_ * .07 * k))
            for j in range(3): xx = x + r_ * (-.45 + .42 * j); L_ = r_ * (.5 + 3.2 * R.uniform(.4, 1) * min(1, q / .7)); parts.append(capsule(xx * k, y * k, xx * k, (y + L_) * k, r_ * .10 * k, r_ * .135 * k))
            p = union(parts); l.c.drawPath(p, X.paint(X.rgb(COFD), .85, 6 * k)); l.c.drawPath(p, X.paint(X.rgb(col), a)); l.c.drawPath(smooth([((x - .40 * r_) * k, (y - .05 * r_) * k), ((x - .28 * r_) * k, (y - .34 * r_) * k), ((x + .05 * r_) * k, (y - .44 * r_) * k)], closed=False), X.paint(X.rgb("#fff0d6"), .85 * e, r_ * .09 * k))
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.post.append(fn)


def drench(k=1.0):
    """Coffee all over him (drawn over the finished figure)."""
    def fn(a, p):
        if k <= 0: return
        with a.at(p["hx"], p["hy"]):
            q = smooth([(-1.05, 0.05), (-1.02, -0.62), (-0.45, -1.04), (0.45, -1.02), (1.02, -0.58), (1.06, 0.10), (0.90, 0.52), (0.78, 0.02), (0.60, -0.20), (0.46, 0.30), (0.30, -0.24), (0.02, -0.34), (-0.18, -0.02), (-0.38, -0.30), (-0.62, -0.12), (-0.72, 0.62), (-0.90, 0.20)]); a.shape(q, COF, 0.050 * k, shade=COFD, sa=0.5 * k, sdx=0.08, sdy=0.08, sblur=0.06, lite=COFL, la=0.8 * k, ) if k > .98 else a.fill(q, COF, k)
        for i, (x, y, L) in enumerate(((-.80, 1.35, .7), (-.30, 1.62, .5), (.30, 1.45, .9), (.78, 1.40, .6))): s = smooth([(x - .15, y), (x + .13, y - .02), (x + .10, y + L * .7), (x + .02, y + L), (x - .08, y + L * .7)]); a.fill(s, COF, .92 * k); a.ink(s, .036, a=k)
        if k > .9: u = (p["t"] * 1.6) % 1.0; a.shape(oval(.62, .75 + 1.3 * u * u, .055, .075), COF, .026)
    return fn


def fluff(a, k=1.0, t=0.0):
    """Blow-dried: his few hairs as one enormous cloud."""
    if k <= 0: return
    with a.at(0, -.70, 0, k, k): p = C5.curls(0, -.62, 1.22, .88, 15, .36, 5, t, 1.0); a.shape(p, "#5b566c", .066, shade="#26222f", sa=.65, sdx=.14, sdy=.13, sblur=.11, lite="#a6a1bd", la=.8); [a.line([(x - r, y + .2 * r), (x - .3 * r, y - .8 * r), (x + .7 * r, y - .3 * r), (x + .3 * r, y + .5 * r)], .036, "#26222f", .75, taper=(.3, .4)) for x, y, r in ((-.75, -.9, .2), (.7, -.7, .2), (.05, -1.1, .22), (-.2, -.35, .16), (1.05, -.25, .16), (-1.05, -.3, .16))]


def hat_card(f, pos, size=HR, tilt=0.0, zf=.3):
    f.draw(lambda a: rig.layer(a, "b_hat", rig.B_hat), -.9, pos, size=size, tilt=tilt, zf=zf, noshadow=True)


# ------------------------------------------------------------------ workshop
HOLE = np.array([0.0, -2.10, M.FZ])                                          # middle of the round hole in the tail
AX, RX, UX, NX = np.array([1.0, 0, 0]), M.HOLE_R, np.array([0, 0, 1.0]), np.array([0, -1.0, 0])


def rimpt(deg, r=RX, y=-2.16): a = math.radians(deg); return np.array([r * math.cos(a), y, HOLE[2] + r * math.sin(a)])


def tool(f, name, pos, P, fn, L, side="r", flip=False, lift=0.0, hr=HR, off=0.0, **k):
    """Pose bits for a hand that holds a tool whose far end touches world point P: the hand sits L head units before it, coming from the shoulder."""
    x, y = f.local(name, pos, P, hr=hr, flip=flip, lift=lift); S = (0.55 if side == "r" else -0.55, 1.2); a = math.atan2(y - S[1], x - S[0]) + math.radians(off); H = (x - L * math.cos(a), y - L * math.sin(a)); d = math.degrees(a)

    def pr(a_, rot, sd):
        with a_.at(0, 0, d): fn(a_)
    return {"h" + side: H, "p" + side: pr, "r" + side: d - 90, "s" + side: "fist"}


_sp1 = X.Sparks([(-0.19, 1.45, 330, lambda t: rimpt(150 - 62 * min(1, max(0, t) / 1.4)), (-0.5, -0.9, 0.35), 0.45, 3.4)], seed=5)


@act("01")
def s01(f):
    t = f.t; ang = 150 - 62 * min(1, t / 1.4); Q = rimpt(ang); st = 0.30 * math.sin(2 * math.pi * 5.2 * t); pos = np.array([.98, -2.62, 0]); x, y = f.local("hero", pos, Q); j = abs(math.cos(2 * math.pi * 5.2 * t))
    k = dict(lean=-9 + 2.2 * st, ht=-7 + 3 * st, mouth="grin", lid=0.12, lid2=0.10, look=-0.8, looky=0.5, browA=0.4, front="l")
    k.update(tool(f, "hero", pos, Q, lambda a: C5.padsaw(a, 2.45), 2.05 + st, "l"))
    f.card("hero", pos, zf=.5, **k); bird(f, (-.62, -1.86, 1.02), .115, flip=False, tilt=3 * math.sin(40 * t))
    from act4b import after_crash
    after_crash(f, -(plan.S["50"].t1 - plan.S["50"].t0) + .27)                       # the last picture's tiles still come down
    f.front.append(lambda D, z: X.screen(D, _sp1.draw(f.cam, z, t, w=0.012), 0.9, 14, (1, 0.72, 0.38))); light(f, lambda: X.flash(f.cam, Q, 0.42, (1.0, 0.72, 0.35), 0.40 + 0.25 * j)); M.shaft(f, 1.0); f.focus = 4.2


@act("02")
def s02(f):
    """The round piece drops out and rolls away past the bird."""
    q = f.q; a = min(1.0, q / .20); R_ = M.HOLE_R - .005; z = lerp(M.FZ, R_, a * a); r = max(0.0, q - .16); s = 2.9 * r + 1.2 * r * r; b = .07 * abs(math.sin(9 * r)) * math.exp(-5 * r) if q > .20 else 0
    P = np.array([-.30 * s, -2.28 - .50 * s, z - R_ + b]); f.draw(lambda a_: C5.disc(a_, -math.degrees(s / R_) - 20), 1.0, P, size=R_, zf=.2, contact=q > .2)
    pos = np.array([.78, -2.70, 0]); f.card("hero", pos, zf=.5, lean=-5, ht=-8 + 4 * ss(f.t, f.s.t0 + .2, f.s.t0 + .6), mouth="smirk", lid=.3, look=-.9, looky=.7, hl=(-.95, 2.0), sl="open", hr=(1.45, .35), pr=lambda a_, rot, sd: turn(a_, 0, 0, -62, lambda b_: C5.padsaw(b_, 2.45)), rr=-150)
    hop = .16 * max(0, math.sin(math.pi * min(1, max(0, (q - .42) / .30)))); bird(f, (-1.05, -3.75, hop), .15, flip=q < .5, tilt=wob(q, 5, 3))
    if q > .18: FX.ring(f, (0, -2.28, .03), (0, 0, 1), .08, .45, f.s.t0 + .18, .6, n=26, size=(.05, .16), alpha=.5)
    M.shaft(f, .8); f.focus = 4.0


@act("03")
def s03(f):
    """In goes the fan: a push, a click, and it starts to turn."""
    c = f.car("a"); q = f.q; k = ss(q, .05, .62); go = ss(q, .74, 1.02); pos = np.array([.55, -3.05 + .62 * k, 0]); h = [f.local("hero", pos, (x, M.FY - .19 + c["y"], M.FZ + z)) for x, z in ((-.27, .06), (.29, -.02))]; click = pulse(q, .64, .06)
    hl, hr = (tuple(lerp(np.array(a, float), np.array(b), go)) for a, b in zip(h, ((-1.50, 1.02), (.80, 2.12)))); pos[0] += .22 * go                      # it fits: he steps aside and presents it
    f.card("hero", pos, zf=.9, lean=-10 + 13 * k, hl=hl, hr=hr, sl="open", sr="open" if go < .5 else "fist", rl=lerp(-120, -100, go), rr=lerp(-70, 0, go), mouth="grit" if q < .62 else "grin", lid=.25 + .3 * click, look=-.5, looky=.2, sq=.04 * click, lift=.05 * math.sin(math.pi * go), walk=q * 2.2 if q < .55 else None)
    f.shake = .7 * click; s = max(0.0, q - .85); f.fanang = 900 * s * s; f.fanblur = min(160, 2 * 900 * s / 48)
    if .60 < q < 1.0: light(f, lambda: X.flash(f.cam, HOLE + [0, -.1, 0], .9, (1, .9, .7), .55 * math.exp(-9 * (q - .62)) if q > .62 else 0))
    if q > .62: f.front.append(rays(f, *px(f, HOLE)[:2], 165, 260, 16, "#fff4c8", .85 * math.exp(-7 * (q - .62)), 9, 3))
    M.shaft(f, .8); f.focus = 4.0


SHOPFAN = M.fan_of(0, 0, 0)


def shopfan(f, speed=1300.0, t0=0.0, blur=None):
    """The fan of the car that stands in the workshop."""
    f.fans.append((SHOPFAN, speed * (f.t - t0), blur if blur is not None else min(170, speed / 48)))


@act("04")
def s04(f):
    """The boss strolls in with his coffee, and stops dead."""
    q = f.q; k = out(q, 0, .72, 1.6); pos = lerp(np.array([-4.15, -3.80, 0]), gp("04", 545, 1660), k); see = ss(q, .62, .78); hop = .10 * max(0, math.sin(math.pi * min(1, max(0, (q - .66) / .22))))
    f.card("boss", pos, lift=hop, zf=.5, walk=None if q > .70 else q * 2.3, face=1, lean=lerp(4, -6, see), browA=0.0, mouth="grin" if q < .64 else "o", open=ss(q, .64, .8), eyes="happy" if q < .64 else "wide", look=lerp(.3, .9, see), looky=.2 * see, hl=(-1.45, 1.95), hr=(1.55, 1.10 + .10 * see), pr=mug(.2 + 1.2 * see, f.t, 1.0, .9 * ss(q, .70, .82)), sr="none", sq=.05 * pulse(q, .92, .06), browL=.14 * see, browR=.14 * see, hat=1 + .25 * pulse(q, .74, .08))
    f.focus = 5.0


@act("05")
def s05(f):
    """Straight into the lens: that was his best coffee."""
    q = f.q; pos = np.array([-.55, -5.25, 0]); sp = ss(q, .24, .32) * (1 - ss(q, .92, 1.08)); pf = ss(q, .05, .20) * (1 - ss(q, .24, .32))
    f.card("boss", pos, zf=.6, eyes="wide", mouth="o" if q > .22 else "flat", open=.55 + .6 * sp, look=.35, lid=.2, browL=.16, browR=.16, browA=.1, lean=-7 * pf + 7 * sp, sq=.05 * pf - .02 * sp, hy=-.05 * pf, hl=(-1.45, 1.3), sl="open", hr=(1.55, 1.15 + .15 * sp), pr=mug(.3 + 1.6 * sp, f.t, .6, 0.0), sr="none", hat=1 + .25 * sp + .05 * math.sin(30 * q) * sp)
    A = f.at("boss", pos, (.0, .56)); B = lerp(A, f.cam.loc, .34); gush(f, A, np.array(B) - [0, 0, .06], ss(q, .82, 1.0), min(1.0, max(0.0, (q - .24) / .12)), .05, .26, 3, .01, 0, strands=6); spit(f, A, .24, .88, 130, 6)
    splats(f, [(x, y, r_, q - t0) for x, y, r_, t0 in ((250, 500, 92, .44), (840, 690, 120, .49), (420, 1120, 135, .56), (900, 280, 70, .62), (120, 860, 62, .68), (700, 1420, 100, .75))])
    f.shake = .5 * sp; f.focus = 2.5


@act("06")
def s06(f):
    """The fan returns it."""
    q = f.q; hit = ss(q, .62, .70); sl = out(q, .62, 1.35, 2.2); pos = np.array([0, -4.15 - .42 * sl, 0]); F_ = np.array([0, M.FY - .18, M.FZ]); fh = .5
    over = drench(1.0) if q > .66 else None; k = dict(hat=1.0, eyes="wide", mouth="o", open=.7) if q < .64 else dict(hat=0.0, hair=.95 + .05 * math.sin(40 * q), eyes="shut" if q < 1.25 else "drop", mouth="grit" if q < 1.25 else "flat", lid=.5)
    f.card("boss", pos, zf=.6, over=over, look=-.9, lean=lerp(-4, 13, hit) - 6 * ss(q, 1.3, 1.6), browA=.2, hl=(-1.7, lerp(1.5, .4, hit)) if q < 1.3 else (-1.4, 2.3), sl="open", hr=(lerp(1.45, 1.75, hit), lerp(1.3, .7, hit)), pr=mug(1.5 * hit, f.t, 0.0, 0.0), sr="none", sq=.05 * pulse(q, .66, .05), flush=.0 + .6 * ss(q, 1.45, 1.8), **k)
    A = f.at("boss", pos, (-.25, .45)); gush(f, A, F_, min(1, q / .30), min(1.0, .55 + q / .30), .05, .26, 4, .02, 18)                                # the last of his coffee flies into the fan
    if q > .40: gush(f, F_, A + [0, .0, .05], ss(q, 1.10, 1.34), ss(q, .42, .64) ** 1.3, .34, .46, 8, .03, 40, strands=8)
    if .60 < q < 1.4:
        for i in range(3): spray(A, (0, -3.6, 2.4 - i), M.plan.S["06"].t0 + .62 + .16 * i, 26, 11 + i, (.35, .75), (.02, .055), (COF, COFL, COFD), 9, 1.7)(f)
    if q > .62: hq = q - .62; hat_card(f, pos + [0, -.5 - 3.6 * hq, 1.62 + 2.0 * hq - 3.4 * hq * hq], tilt=520 * hq)
    f.fans.append((SHOPFAN, 1500 * q, 60)); wind_lines(f, 620, 1250, 16, .55 * ss(q, .3, .5), 4, 3400, dirn=1); f.shake = .9 * pulse(q, .68, .10); f.focus = 4.3


@act("07")
def s07(f):
    """Dripping, he wants to know what that is supposed to be."""
    v = loud(f.t); q = f.q; shopfan(f, 1500)
    f.card("boss", (-.70, -4.45, 0), zf=.6, over=drench(1.0), hat=0.0, hair=.45 + .10 * math.sin(23 * q), flush=.85, browA=1.0, mouth="yell", open=.25 + .75 * v, lid=.25, look=.7, hr=(1.95, .85 + .08 * math.sin(20 * q)), sr="point", rr=-14, hl=(-1.35, 2.2), lean=5 + 2 * v, hy=-.05 * v, steam=.8, vein=1.0)
    f.card("hero", (.70, -4.25, 0), zf=.6, lean=6 - 2 * v, ht=5, mouth="smile", lid=.36 + .4 * blink(q, .8), look=-.6, hl=(-.95, 2.1), hr=(1.30, 2.0), browL=.08)
    f.shake = .35 * v; f.focus = 4.0


@act("08")
def s08(f):
    """The fan dries him: a few hairs become a cloud."""
    v = loud(f.t); q = f.q; k = back(q, .42, .66, 2.4) if q > .42 else 0.0; dr = 1 - ss(q, .05, .42); shopfan(f, 1500)
    pos = (-.42, -4.35, 0); f.card("boss", pos, zf=.6, over=lambda a, p: (drench(dr)(a, p) if dr > .02 else None, turn(a, p["hx"], p["hy"], 2.5 * math.sin(14 * q), lambda b: fluff(b, k, f.t))), hat=0.0, hair=.9 if k < .1 else 0.0, flush=.55, browA=.9, mouth="yell" if q < .78 else "flat", open=.2 + .7 * v, lid=.3 if q < .8 else .55, eyes="drop", look=.0 if q < .75 else .15, looky=0 if q < .75 else -.9, hl=(-1.35, 2.3), hr=(1.35, 2.3), lean=-2, vein=1.0 if q < .7 else 0)
    if q > .42: f.front.append(rays(f, *px(f, f.at("boss", pos, (0, -.9)))[:2], 330, 430, 20, "#fff4c8", .9 * math.exp(-6 * (q - .42)), 10, 2))
    FX.streaks(f, (0, -2.45, .80), (0, -9, .9), 26, 4, f.s.t0 - 1, .4, .012, .05, "#ffffff", .55, .6, .5); f.focus = 2.7


@act("09")
def s09(f):
    """He shows it off like a salesman."""
    q = f.q; shopfan(f, 420); s = math.sin(2 * math.pi * 1.5 * q)
    f.card("hero", (1.16, -3.45, 0), zf=.6, lean=-6 + 2 * s, ht=-6 + 3 * s, mouth="smile", lid=.30 + .5 * blink(q, .5), look=-.5 if q < .75 else .5, hl=(-1.75, .85 + .10 * s), sl="open", rl=-172, hr=(1.10, 2.15), browL=.10 * ss(q, .6, .8), browR=.10)
    bird(f, (-.05, -2.02, 1.005), .13, flip=False, tilt=wob(q, 1.5, 5))
    glint(f, (.72, -2.0, .92), .32, math.sin(math.pi * min(1, max(0, (q - .35) / .4))), 30 * q); glint(f, (-.80, -1.7, .95), .36, math.sin(math.pi * min(1, max(0, (q - .85) / .4))), 30 * q); f.focus = 4.2


LIFT = 17.5


@act("10")
def s10(f):
    """So light that she lifts it with one hand, and stirs her espresso."""
    q = f.q; u = .045 * math.sin(2 * math.pi * .9 * q); f.fans.append((M.fan_of(0, 0, 0, lift=LIFT), 260 * q, 5)); P = np.array([-.62, -2.12, 1.24]); pos = np.array([-1.18, -2.62, 0]); h = f.local("bun", pos, P)
    f.card("bun", pos, zf=.6, plans=False, hr=h, sr="open", rr=-88, lean=-2, ht=4 + 3 * math.sin(2 * math.pi * .7 * q), lid=.30 + .5 * blink(q, .9), look=-.4, hl=(-1.25, 1.30 + u), pl=lambda a, rot, sd: turn(a, -.06, -.06, 0, lambda b: b.c.scale(-.62, .62) or mug(.05, f.t, .8, 0.0)(b, 0, 1)), sl="none")
    f.card("hero", (.74, -2.95, 0), zf=.5, hr=(.95, 2.05), hl=(-1.45, .45 + .06 * math.sin(9 * q)), sl="open", rl=-130, mouth="grin", lid=.2, look=-.7, looky=-.5, ht=-7, lean=4)
    f.draw(lambda a: feather(a), .0, (-.35 + .25 * math.sin(2.3 * q), -2.9, 2.05 - .40 * q), size=.17, tilt=35 * math.sin(2.3 * q), noshadow=True); M.shaft(f, .55); f.focus = 4.0


def feather(a):
    p = smooth([(-1.2, .30, "c"), (-.5, -.10), (.3, -.36), (1.05, -.30, "c"), (.55, .10), (-.2, .28)]); a.shape(p, "#ffffff", .070, shade="#8fa0c8", sa=.6, sdx=.08, sdy=.09, sblur=.08); a.line([(-1.4, .36), (-.4, .08), (.9, -.26)], .05, "#8fa0c8")
    for x in (-.5, -.1, .3): a.line([(x, .10 - .12 * x), (x + .18, -.22 - .10 * x)], .035, "#8fa0c8")


GX, GY, GZ = 3.5, -5.7, .94
STEEL = ("steel", "brass", "copper")


@act("11")
def s11(f):
    """Tiny screws in headbands, running for their lives."""
    q = f.q; bz = GZ + .062
    for i, (dx, dy, c, ph) in enumerate(((-.030, .02, "steel", 0.0), (.036, -.14, "brass", .45))):
        f.draw(lambda a, c=c, ph=ph, i=i: C5.screw(a, f.t + i, run=3.4 * q + ph, col_=c, sweat_=(q * 1.3 + .4 * i) % 1.0, m="grit", band=("#e2483a", "#2f78c8")[i]), 3.0, (GX - .28 + dx, GY + dy, bz + .012 * abs(math.sin(2 * math.pi * 3.4 * q + ph))), size=.040, zf=.05, noshadow=True, tilt=7)
    for i, (x, y, c) in enumerate(((560, 1530, "copper"), (755, 1600, "steel"), (950, 1530, "brass"))):
        P = gp("11", x, y, GZ); u = abs(math.sin(math.pi * 3.2 * q + .9 * i)); f.draw(lambda a, c=c, u=u, i=i: C5.screw(a, f.t + i, col_=c, arms={-1: (-.95, 1.2 - 1.9 * u), 1: (.95, 1.2 - 1.9 * u)}, m="grin" if i == 1 else "grit", band=("#3f9a35", "#e2483a", "#8e5bc0")[i], eye="happy" if i == 1 else "drop"), 3.0, P + [0, 0, .035 * u], size=sz("11", P, 62), zf=.05, noshadow=True)
    f.focus = 1.25; f.dofk = .5


@act("12")
def s12(f):
    """And one that had pizza."""
    q = f.q; P = (GX + .30, GY - .05, GZ + .040); bz = 1 + .04 * math.sin(26 * q) * math.exp(-3 * q)
    f.draw(lambda a: turn(a, 0, 3.0, 0, lambda b: (b.c.scale(1 / bz, bz), b.c.translate(0, -3.0), C5.screw(b, f.t, fat=1.0, col_="brass", eye="wide" if q < .55 else "drop", lid=.35, m="worry", sweat_=(q * 1.1) % 1.0, arms={-1: (-1.35, .75), 1: (1.35, .75)}, band="#e2483a"))), 3.0, P, size=.050, zf=.05, noshadow=True)
    f.draw(lambda a: C5.screw(a, f.t, col_="steel", m="flat", lid=.5, arms={1: (1.05, .95 + .08 * math.sin(22 * q))}, band="#2f78c8"), 3.0, (GX + .055, GY - .12, GZ), size=.040, zf=.05, noshadow=True, tilt=5 * math.sin(10 * q))
    f.card("bun", (3.98, -4.55, 0), zf=.5, plans=False, ht=9 * math.sin(2 * math.pi * 1.9 * q), lid=.5, look=-.5, hl=(-.35, 1.85), hr=(.35, 1.70), front="lr"); f.focus = 1.2; f.dofk = .55


@act("13")
def s13(f):
    """Three wise old engineers, and him with his bubble gum."""
    q = f.q; shopfan(f, 420); pop = 1.28; r = .14 + .62 * ss(q, .10, pop) if q < pop else 0.0; gum = q >= pop; Y = -4.75
    f.card("bun", (-1.04, Y + .18, 0), zf=.5, lid=.5, look=.8 if q > .4 else 0, ht=wob(q, .7, 2)); f.card("laugher", (-.45, Y - .05, 0), zf=.5, ht=3 + wob(q, 1.1, 2))

    def stuck(a, p):
        with a.at(p["hx"], p["hy"]):
            k = back(q, pop, pop + .12); b = smooth([(-.62, 1.15), (-.25, .92), (.30, .98), (.70, 1.20), (.52, 1.62), (.30, 1.50), (.10, 2.05), (-.12, 1.58), (-.40, 1.72)]); b = xf_scale(b, k, 0, 1.4); a.shape(b, "#ff8fc0", .056, shade="#c23a7c", sa=.6, sdx=.08, sdy=.08, sblur=.06, lite="#ffe0ef", la=.8)
    f.card("beard", (.19, Y - .02, 0), zf=.5, over=stuck if gum else None, lid=.42 if not gum else .15, look=.7 if q < pop else 0.0, ht=wob(q, .8, 2) + (6 * math.exp(-6 * (q - pop)) * math.sin(40 * (q - pop)) if gum else 0), mouth="o" if gum else "flat", open=.5)
    pos = np.array([.87, Y - .16, 0]); f.card("hero", pos, zf=.5, size=.285, lean=-4, ht=-5, mouth="o" if not gum else "smirk", open=.15, lid=.30 if not gum else .5, look=-.7, looky=0, hl=(-.95, 2.1), hr=(1.0, 2.1), over=(lambda a, p: turn(a, p["hx"] + .02, p["hy"] + .50, 0, lambda b: (b.c.scale(-1, 1), C.bubble(b, r)))) if not gum else None)
    if gum: x, y, _ = px(f, f.at("hero", pos, (-.75, .5), hr=.285)); f.front.append(rays(f, x, y, 60, 150, 14, "#ff8fc0", .95 * math.exp(-9 * (q - pop)), 11, 4)); confetti(f, f.at("hero", pos, (-.75, .5), hr=.285), f.s.t0 + pop, 26, 1.8, 4, .4, .045, ("#ff8fc0", "#ffb3d6"))
    f.focus = 4.2


def xf_scale(p, k, cx, cy):
    m = skia.Matrix(); m.setScale(max(.01, k), max(.01, k), cx, cy); o = skia.Path(p); o.transform(m); return o


@act("14")
def s14(f):
    """The needle jumps, and the screws faint."""
    q = f.q; f.fans.append((M.fan_of(0, 0, 0, sink=-.12), 420 * q, 9)); C_ = np.array([-1.92, -3.33, 1.72]); v = .18 + .74 * (1 - math.exp(-9 * max(0, q - .22)) * math.cos(26 * max(0, q - .22))) if q > .22 else .18
    a_ = math.radians(135 + 270 * v); tip = C_ + .43 * np.array([math.cos(a_), 0, -math.sin(a_)]); tail = C_ - .10 * np.array([math.cos(a_), 0, -math.sin(a_)]); x0, y0, _ = px(f, tail); x1, y1, d = px(f, tip); xc, yc, _ = px(f, C_); w = .030 * f.cam.fpx / d / f.k
    f.front.insert(0, ink_lines(f, [([(x0, y0), (x1, y1)], w * 1.9, "#1a1210", 1), ([(x0, y0), (x1, y1)], w, "#e2281c", 1), ([(xc, yc), (xc + .1, yc)], w * 3.0, "#1a1210", 1), ([(xc, yc), (xc + .1, yc)], w * 1.9, "#e9b949", 1)]))
    f.card("hero", (-.98, -3.60, 0), zf=.5, hl=(-.95, 2.1), hr=(.62, 1.02), sr="open", rr=-150, front="r", mouth="o" if q < 1.0 else "smirk", open=.2, lid=.35, look=-.9, looky=-.2, lean=3, ht=5, sweat=(q * .9) % 1.0)
    for i, (x, y, c) in enumerate(((-1.34, -4.95, "steel"), (-.92, -5.05, "copper"), (-.50, -4.95, "brass"))):
        t1 = .62 + .16 * i; k = inn(q, t1, t1 + .26, 2.2); k = k if k < 1 else 1 - .06 * abs(math.sin(16 * (q - t1 - .26))) * math.exp(-8 * (q - t1 - .26)); f.draw(lambda a, c=c, k=k, i=i, t1=t1: C5.screw(a, f.t + i, col_=c, eye="wide", faint=1.0 if q > t1 + .10 else 0, m="o", arms={-1: (-.95, .3), 1: (.95, .3)} if k < .1 else {-1: (-1.0, .2), 1: (1.0, .2)}, band=("#e2483a", "#2f78c8", "#3f9a35")[i]), 3.0, (x, y, .02), size=.098, zf=.3, tilt=84 * k)
        if q > t1 + .24: FX.ring(f, (x + .22, y, .03), (0, 0, 1), .05, .30, f.s.t0 + t1 + .24, .45, n=14, size=(.03, .09), alpha=.45, seed=i)
    f.focus = 4.0; f.shake = .5 * pulse(q, .30, .08)


@act("15")
def s15(f):
    """The boss pulls with his feet against the car. The blade doesn't care."""
    q = f.q; w = math.sin(2 * math.pi * 4.6 * q); f.fans.append((SHOPFAN, 3 * w, 2)); pos = np.array([-.05, -2.42, .36]); tl = 52 + 3 * w
    p = rig.pose("boss", t=f.t, hat=1 + .12 * abs(w), flush=.95, vein=1.0, steam=.7, mouth="grit", eyes="squint", browA=1.3, hl=(-2.20, 3.62), hr=(-1.62, 3.98), sl="fist", sr="fist", rl=122, rr=122, front="lr", ht=-6 + 5 * w, sweat=(q * 1.3) % 1.0, legfn=C.bent({-1: ((-1.15, 3.35), (-.45, 4.15)), 1: ((.35, 3.75), (.35, 4.30))}, turn=(30, 30)))
    f.draw(lambda a: rig.boss(a, p), 4.4, pos, zf=.9, tilt=tl, size=HR)
    ph = rig.pose("hero", t=f.t, legfn=C.bent({-1: ((-.62, 3.02), (-.55 + .06 * w, 3.95)), 1: ((.62, 3.02), (.72 - .06 * w, 3.90))}), hl=(-.10, 1.95), hr=(.30, 1.80), front="lr", ht=8 * math.sin(2 * math.pi * 2.0 * q), eyes="shut" if q < .62 else "drop", mouth="flat" if q < .62 else "smirk", look=.7, looky=.5, lid=.4)
    f.draw(lambda a: rig.hero(a, ph), 2.95, (.02, -1.62, .99), zf=.25, size=HR, noshadow=True)
    f.shake = .15 * abs(w); f.focus = 4.6


@act("16")
def s16(f):
    """He polishes a blade as if it were a trophy."""
    q = f.q; s = math.sin(2 * math.pi * 2.6 * q); P = HOLE + [.115 + .025 * s, -.10, .095 + .03 * s]; pos = np.array([.80, -2.72, 0]); h = f.local("hero", pos, P)
    f.card("hero", pos, zf=.6, lean=-12, ht=-12 + 2 * s, hx=-.05, mouth="smile", eyes="happy" if q > .35 else "drop", lid=.3, look=-.8, looky=.6, hl=h, sl="fist", pl=cloth, rl=-150 + 12 * s, hr=(1.05, 2.1), front="l")
    for i, (dx, dz, a) in enumerate(((-.13, .12, .15), (.02, -.17, .45), (-.17, -.07, .70))): glint(f, HOLE + [dx, -.10, dz], .26, math.sin(math.pi * min(1, max(0, (q - a) / .32))), 40 * q + 30 * i)
    f.focus = 3.1


def big_wing(a, L=6.6):
    """The giant wing on its way in, seen from the front: long yellow board, red end plates, two black feet.  About 2 L wide, middle at the origin."""
    b = smooth([(-L, -.42, "c"), (0, -.62), (L, -.42, "c"), (L, .22, "c"), (0, .36), (-L, .22, "c")]); a.shape(b, "#ffc02a", .10, shade="#a85c06", sa=.6, sdx=.06, sdy=.24, sblur=.16, lite="#fff3b8", la=.9); a.line([(-L + .3, -.18), (0, -.36), (L - .3, -.18)], .10, "#fff6d0", .9)
    for s in (-1, 1): a.shape(smooth([(s * (L - .18), -1.20, "c"), (s * (L + .22), -1.20, "c"), (s * (L + .24), 1.30, "c"), (s * (L - .16), 1.30, "c")]), "#c01c16", .10, shade="#5c0606", sa=.6); a.shape(smooth([(s * 1.9 - .20, .30, "c"), (s * 1.9 + .20, .30, "c"), (s * 1.9 + .34, 1.45, "c"), (s * 1.9 - .34, 1.45, "c")]), "#22242c", .08)


@act("17")
def s17(f):
    """Their wing is wider than the door."""
    q = f.q; b1, b2 = pulse(q, .36, .045), pulse(q, .80, .045); X_ = -7.05
    if q < .95: d = .30 * abs(math.sin(math.pi * min(1, max(0, q - .36) / .44))) if q > .36 else .9 * (1 - q / .36) ** .8; tl = 0.0; x = X_ - .22 - d
    else: k = ss(q, .95, 1.20); tl = 64 * k; x = X_ - .3 + 1.7 * ss(q, 1.18, 1.62)
    P = np.array([x, -3.7, 1.55]); f.draw(lambda a: big_wing(a), 0.0, P, size=.335, zf=99, tilt=tl, noshadow=True, plane=((1, 0, 0), x))
    wk = q * 2.4; f.card("beard", (x - .22, -4.35, 0), zf=.05, hl=(-.75, .10), hr=(.95, .10), sl="open", sr="open", rl=-90, rr=-90, front="lr", lean=6 * b1 + 6 * b2, walk=wk if (q < .34 or q > 1.18) else None, look=.4, noshadow=False); f.card("laugher", (x - .22, -3.05, 0), zf=.05, hl=(-.9, -.55), hr=(.9, -.55), sl="open", sr="open", rl=-90, rr=-90, walk=wk + .3 if (q < .34 or q > 1.18) else None, ht=8 * b1 + 8 * b2)
    for tb, sd in ((.36, 1), (.80, 2)):
        if q > tb: [FX.ring(f, (X_ + .05, -3.7 + s * 1.72, 1.55), (1, 0, 0), .05, .7, f.s.t0 + tb, .55, n=22, size=(.06, .24), alpha=.6, seed=sd + s) for s in (-1, 1)]; [f.front.append(rays(f, *px(f, (X_ + .05, -3.7 + s * 1.70, 1.55))[:2], 40, 130, 12, "#fff4c8", .95 * math.exp(-8 * (q - tb)), 9, sd + s)) for s in (-1, 1)]
    f.shake = 1.1 * (b1 + b2); f.focus = 5.0


WING = np.array([0, -2.10, 1.62])


@act("18")
def s18(f):
    """They bolt it on, wipe it, and find it beautiful."""
    q = f.q; s = math.sin(2 * math.pi * 3.0 * q)
    pb = (-1.62, -2.35, 0); P = WING + [-.80 + .20 * s, -.14, .06]; h = f.local("beard", pb, P); f.card("beard", pb, zf=.5, hr=h, sr="fist", pr=cloth, rr=-40 + 8 * s, hl=(-.7, 2.5), look=.7, ht=6, lean=5, front=True)
    pn = (1.52, -2.55, 0); P = WING + [.98, -.12, -.30]; h = f.local("bun", pn, P); f.card("bun", pn, zf=.5, plans=False, hl=h, sl="fist", rl=-90, pl=lambda a, rot, sd: turn(a, 0, 0, 186 + 14 * s, lambda b: C.wrench(b, 1.7)), look=-.4, hr=(.70, 2.1), ht=-6, lean=-3)
    f.card("laugher", (.10, -3.35, 0), zf=.5, ht=3 * s, hl=(-1.30, .10 + .12 * s), hr=(1.30, .10 - .12 * s), sl="open", sr="open"); [glint(f, WING + [dx, -.16, .05], .5, math.sin(math.pi * min(1, max(0, (q - t0) / .40))), 40 * q) for dx, t0 in ((.55, .15), (-.35, .52))]; f.focus = 4.6


@act("19")
def s19(f):
    """Smile. This is how it's always been done."""
    q = f.q; fl = .50; k = ss(q, .05, .3)
    for n, x, y, kw in (("beard", -.92, -4.10, dict(hr=(.62, 1.35), sr="fist", rr=-90, lid=.35)), ("bun", .92, -4.05, dict(lid=.35, hl=(-.95, 1.15), sl="open", rl=-100)), ("laugher", .0, -4.50, dict(hl=(-1.1, 2.15), hr=(1.1, 2.15), sr="open"))): f.card(n, (x, y, 0), zf=.5, ht=(0 if q > .4 else wob(q, 2.5, 3, x)), **kw)
    f.focus = 4.0
    if q > fl:
        g = math.exp(-5.5 * (q - fl)); f.evb += .15

        def photo(D, z):
            h, w = D.shape[:2]; e = ss(q, fl + .02, fl + .16); y = (D @ np.array([.30, .59, .11], f32))[..., None]; S = np.clip((y * 1.05 + .02) * np.array((1.06, .93, .72), f32), 0, 1); D2 = D * (1 - .92 * e) + S * .92 * e; s_ = lerp(1.0, .86, e); mx, my = int(w * (1 - s_) / 2), int(h * (1 - s_) / 2)
            if mx > 1:
                r = cv2.resize(D2, (w - 2 * mx, h - 2 * my), interpolation=cv2.INTER_AREA); O = np.full_like(D2, 0); O[:] = np.array((.965, .945, .89), f32); O[my:h - my, mx:w - mx] = r; D2 = O
            return D2 * (1 - g) + g * np.array((1.0, .98, .93), f32)
        f.post.append(photo)


# ------------------------------------------------------------------ the town
def papers(f, P, V, t0, n, seed, size=.17, sp=1.6, up=1.2, box=(1.2, 1.2, .3), g=1.6, drag=.9, cols=("#ffffff", "#fff6dc", "#ffe0d8")):
    """Menus and napkins in the wind."""
    q = f.t - t0
    if q <= 0: return
    r = np.random.default_rng(seed); V0 = np.asarray(V, float) + r.normal(0, sp, (n, 3)) * [1, 1, .6] + [0, 0, up]; S = np.asarray(P, float) + r.uniform(-1, 1, (n, 3)) * box + V0 * (1 - math.exp(-drag * q)) / drag + np.array([0, 0, -g / 2]) * q * q; S += .16 * np.sin(r.uniform(0, 6, (n, 3)) + r.uniform(3, 8, (n, 3)) * q); ph, fr = r.uniform(0, 6.28, (n, 3)), r.uniform(3, 10, (n, 3)); z_ = size * r.uniform(.7, 1.3, n); kd = r.integers(3, size=n)

    def fn(D, z):
        l = X.Lay(f.cam); x, y, d, v = X.vis(f.cam, z, S, .15)
        for i in np.argsort(-d):
            if not v[i] or d[i] < .5: continue
            s = float(z_[i] * f.cam.fpx / d[i]); c = l.c; c.save(); c.translate(float(x[i]), float(y[i])); c.rotate(math.degrees(ph[i, 0] + fr[i, 0] * q * .5)); a = math.cos(ph[i, 1] + fr[i, 1] * q); c.scale(1, abs(a) * .9 + .1); c.skew(.25 * math.sin(ph[i, 2] + fr[i, 2] * q), 0); w, h = s, s * (1.35 if kd[i] else 1.0); p = smooth([(-w / 2, -h / 2, "c"), (0, -h / 2 + .06 * h * math.sin(9 * q + i)), (w / 2, -h / 2, "c"), (w / 2, h / 2, "c"), (0, h / 2 + .06 * h * math.sin(9 * q + i)), (-w / 2, h / 2, "c")]); c.drawPath(p, X.paint(X.rgb("#1a1016"), 1, max(1.5, .10 * s))); c.drawPath(p, X.paint(X.rgb(cols[i % len(cols)] if a > 0 else "#d9d2dc"), 1))
            if kd[i] and a > 0:
                c.drawRect(skia.Rect.MakeXYWH(-w * .36, -h * .38, w * .72, h * .13), X.paint(X.rgb("#d62f38"), 1))
                for k in range(4): c.drawRect(skia.Rect.MakeXYWH(-w * .34, -h * .14 + k * h * .12, w * (.68 - .12 * (k % 2)), h * .035), X.paint(X.rgb("#7a6a74"), 1))
            c.restore()
        rgb, al = l.arr(); return X.alpha_over(D, rgb, al)
    f.front.append(fn)


def person(f, kind, P, size=HR, zf=.4, **k):
    """A guest: sitting (default) or standing."""
    st = k.get("stand", False); f.draw(lambda a: C5.guest(a, kind, f.t + kind, **k), 4.72 if st else 3.6, P, size=size, zf=zf, contact=st)


def hearts_over(k=1.0, xs=(-.33, .33), y=-.04):
    def fn(a, p):
        if k > 0:
            with a.at(p["hx"], p["hy"] + .6, p["ht"]):
                for x in xs:
                    with a.at(x, y - .6, 0, k, k): h = C5.heart_path(.36); a.shape(h, "#f0303c", .052, shade="#8f0c1c", sa=.5, sdx=.05, sdy=.05, sblur=.05, lite="#ffb0b0", la=.9)
    return fn


@act("20")
def s20(f):
    """Every head follows the red car, with hearts in the eyes."""
    q = f.q; cy = -11.5 + 17.5 * q; k_ = lambda y: ss(cy - y, -2.6, .8); pop = lambda y: back(cy - y, .2, 2.6, 2.6) if cy - y > .2 else 0.0
    for kind, x, y, st in ((1, -2.62, -2.75, True), (0, -3.55, 2.4, True), (4, -2.95, 1.35, True), (2, -3.9, -1.2, True)):
        k = k_(y); person(f, kind, (x, y, .12), stand=True, turn=lerp(-1.1, 1.25, k), tilt=lerp(-5, 11, k), hearts=pop(y), m="smile" if k < .5 else "grin", hands={-1: (-.75, 2.3), 1: (.70, 2.2)} if k < .5 else {-1: (-.42, 1.72), 1: (.40, 1.66)})
    y = -.55; k = k_(y); f.card("mayor", (-2.35, y, .12), zf=.4, look=lerp(-1, 1.1, k), hx=lerp(-.06, .12, k), ht=lerp(-4, 9, k), lean=6 * k, mouth="smile" if k < .5 else "grin", hr=(lerp(1.1, .35, k), lerp(2.4, 1.75, k)), hl=(lerp(-1.1, -.42, k), lerp(2.4, 1.85, k)), front="lr", over=hearts_over(pop(y)), wave=k)
    y = 3.6; k = k_(y); f.card("barber", (-2.60, y, .12), zf=.4, look=lerp(-1, 1.1, k), ht=lerp(-4, 9, k), over=hearts_over(pop(y)), mouth="smile")
    if cy > -6: FX.streaks(f, (.55, cy - 2.6, .5), (0, 3, .2), 26, 5, f.s.t0 + .30, .5, .02, .07, "#fff3da", .55, .8, (.9, .8, .4))
    f.focus = 6.0; f.dofk = .6


@act("21")
def s21(f):
    """His car passes the same tables. Nothing stays on them."""
    q = f.q; cy = -15 + 25 * q; T0 = f.s.t0; g = lambda y: ss(q, (y + 15.6) / 25, (y + 15.6) / 25 + .10)
    for kind, tx, ty, sd in ((0, -4.3, -2.4, 1), (4, -6.0, -.6, -1), (1, -4.2, .9, 1), (2, -6.1, 2.6, 1), (5, -4.3, 4.3, -1)):
        k = g(ty); y = ty - .78; hold = {-1: (-1.15, -.55 + .1 * math.sin(30 * q)), 1: (1.15, -.60 + .1 * math.cos(30 * q))}; person(f, kind, (tx - .05 * sd, y, .57), size=HR, zf=.35, turn=.5 * sd * (1 - k) + .2, hat=(1.0 + 3.2 * max(0, q - (ty + 15.6) / 25) * 6 if k > 0 and q - (ty + 15.6) / 25 < .30 else (1.0 if k <= 0 else 0.0)) if kind in (2, 5) else 0.0, shock=k, m="grin" if k < .4 else "o", tilt=lerp(0, 9 * math.sin(34 * q + kind), k), hands=hold if k > .4 else {-1: (-.8, 2.05), 1: (.8, 2.05)})
    k = g(3.2); mp = np.array([-1.25, 4.2, 0]); f.card("mayor", mp, size=HR * 1.22, zf=.15, up=k, ht=-8 * k + 3 * k * math.sin(40 * q), eyes="drop" if k < .3 else "wide", mouth="smile" if k < .3 else "yell", open=.5, lean=-9 * k, look=-.8, hl=(-1.0, -.55) if k > .4 else (-1.12, 2.4), hr=(1.0, -.6) if k > .4 else (1.12, 2.4), sl="open", sr="open", front="lr")
    for i, (x, y) in enumerate(((-4.3, -2.4), (-4.2, .9), (-4.3, 4.3), (-6.0, 1.0))): papers(f, (x, y, 1.0), (.8, 6.5, 1.4), T0 + (y + 15.6) / 25, 11, 20 + i, .19)
    FX.leaves(f, (-1.0, cy - 3, .6), (-1.6, 7, 1.6), T0 + .42, 46, 8, 2.2, 1.6, .09, box=1.6, cols=("#f04f8a", "#ff8ab8", "#6fae2e", "#9fcf3a")); wind_lines(f, 500, 1500, 22, .7 * ss(q, .45, .65), 6, 3000, dirn=1, slope=.06); f.fanang = 2100 * q; f.fanblur = 120; f.focus = 7.5; f.dofk = .5; f.shake = .5 * ss(q, .5, .6) * (1 - ss(q, .8, .97))


GULL = np.array([5.35, 2.30, 1.40])


@act("22")
def s22(f):
    """The mayor's hair crosses the bay and finds a new owner."""
    q = f.q; land = .98; k = min(1.0, q / land); S0 = f.s; A = np.array([.40, -2.60, 1.78]); G = GULL + [-.10, 0, .92]; e = k ** .92; P = A + (G - A) * e + np.array([0, 0, 1.15 * 4 * e * (1 - e) * .62]); sq = pulse(q, land + .06, .07)
    if q < .62: f.card("mayor", (.36, -2.66, 0), zf=.3, hairdo="bald", look=1.1, looky=-.8, eyes="wide", mouth="yell", open=.75, hl=(-.75, -.6), hr=(1.10, -.75 + .1 * math.sin(25 * q)), sl="open", sr="open", rr=-75, front="lr", lean=5, ht=6)
    f.draw(lambda a: C5.gull(a, f.t, hair=1.0 if q >= land else 0.0, eye=0.0 if q < land + .2 else .45, m=.8 * pulse(q, land + .10, .10), squash=sq), 1.0, GULL, size=.36, zf=.3, noshadow=True)
    if q < land:
        f.draw(lambda a: C5.wig(a, "brown", f.t, .35 + .2 * math.sin(16 * q), 1.0), -.9, P, size=lerp(.31, .235, e), tilt=-30 * math.sin(5.2 * q) * (1 - e) + 6, zf=.3, noshadow=True)
        for i in range(3): h = P - (G - A) * .07 * (i + 1); FX.streaks(f, h, (G - A) * .8, 3, 40 + i, S0.t0 - 1, .4, .014, .10, "#ffffff", .7, .3, (.12, .12, .22))
    else: x, y, _ = px(f, GULL + [-.1, 0, .75]); f.front.append(rays(f, x, y, 150, 215, 14, "#fff4c8", .9 * math.exp(-7 * (q - land)), 8, 3)); glint(f, GULL + [.02, 0, 1.22], .34, math.sin(math.pi * min(1, max(0, (q - land - .30) / .40))), 50 * q)
    f.focus = 7.5; f.dofk = .5


SIGNP = dict(x=.35, y=-2.02, z=1.15, w=1.20, h=.72)


def dryer_sign(f, dz=0.0, rot=0.0, dx=0.0):
    """HAIR DRYER 1 EURO, standing on the ring of the fan."""
    s = SIGNP; c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot)); p = lambda u, v: (s["x"] + dx + u * c - v * n, s["y"], s["z"] + dz + u * n + v * c); w, h = s["w"] / 2, s["h"]
    if dz == 0 and dx == 0:
        def posts(D, z):
            l = X.Lay(f.cam)
            for u in (-.30, .30):
                x, y, d = f.cam.project(np.array([[s["x"] + u, s["y"] + .02, .98], [s["x"] + u, s["y"] + .02, s["z"] + .06]])); wd = .035 * f.cam.fpx / float(d[0])
                for w_, c in ((1.8, "#1a1016"), (1.0, "#c9d3df")): l.c.drawLine(float(x[0]), float(y[0]), float(x[1]), float(y[1]), X.paint(X.rgb(c), 1, wd * w_))
            rgb, a = l.arr(); m = (z > float(d.mean()) - .12).astype(f32); return X.alpha_over(D, rgb * m[..., None], a * m)
        f.front.append(posts)
    f.front.append(FX.quad(f, "s_dryer", p(-w, h), p(w, h), p(-w, 0), p(w, 0)))


TOWNFAN = M.fan_of(.35, 0, 0)


@act("23")
def s23(f):
    """The barber knows an opportunity when he sees one."""
    q = f.q; k = back(q, .16, .50, 1.6); f.fans.append((TOWNFAN, 200 * q, 4)); st = 1 - min(1, k); pos = np.array([-.90, -2.95, 0]); h = f.local("barber", pos, (SIGNP["x"] - .50, SIGNP["y"] - .05, SIGNP["z"] + .10 - .55 * st))
    f.card("hero", (1.52, -2.75, 0), zf=.4, mouth="flat" if q < .8 else "worry", lid=.2, eyes="drop" if q < .62 else "wide", look=-.8, looky=-.3, hr=(.62, -.55 + .06 * math.sin(22 * q)), sr="open", rr=-120, front="r", hl=(-.95, 2.1), ht=-5)
    dryer_sign(f, dz=-.55 * st if st > .002 else 0.0, dx=-.30 * st, rot=9 * st + (5 * math.exp(-7 * (q - .5)) * math.sin(30 * (q - .5)) if q > .5 else 0))
    f.card("barber", pos, zf=.6, hr=h if q < .72 else (1.35, .55), sr="open" if q < .72 else "thumb", rr=-60 if q < .72 else 0, hl=(-.92, 2.2) if q > .6 else (-1.3, .8), look=.7, mouth="grin", eyes="drop" if q < .66 else "happy", lean=4, ht=5)
    if q > .5: x, y, _ = px(f, (SIGNP["x"], SIGNP["y"], SIGNP["z"] + .36)); f.front.append(rays(f, x, y, 300, 390, 18, "#fff4c8", .9 * math.exp(-6 * (q - .5)), 9, 3))
    f.focus = 5.0; f.dofk = .5


@act("23b")
def s23b(f):
    """The mayor has found a replacement. It's lunch."""
    q = f.q; f.fans.append((TOWNFAN, 200 * q, 4)); dryer_sign(f); pos = np.array([lerp(-2.75, -1.95, q / f.d), lerp(-.55, -.85, q / f.d), 0])
    f.card("mayor", pos, zf=.4, hairdo="spaghetti", walk=q * 1.7, face=1, mouth="flat", lid=.42, look=.6 if q < .45 else 0.0, ht=-4, hl=(-1.1, 2.4), hr=(1.1, 2.4), lean=-3)
    person(f, 1, (-3.75, .85, .12), stand=True, turn=.8, m="grin", tilt=8, hands={-1: (-.45, 1.75), 1: (.42, 1.70)}); person(f, 4, (-3.25, 2.1, .12), stand=True, turn=.6, m="grin", tilt=-5); f.focus = 5.2; f.dofk = .5


@act("24")
def s24(f):
    """Open for business. The queue is short."""
    q = f.q; f.fans.append((TOWNFAN, 260 * q, 5)); dryer_sign(f); w = math.sin(2 * math.pi * 3.2 * q); pos = np.array([-.70, -3.95, 0]); wipe = q < .85; h = f.local("hero", pos, (.10 + .10 * w, -3.45, .66))
    towel_ = lambda a, rot, sd: a.shape(smooth([(-.20, -.10, "c"), (.22, -.12, "c"), (.30, .55), (.26, 1.15, "c"), (-.24, 1.10, "c"), (-.28, .5)]), "#ffffff", .046, shade="#8fa0c8", sa=.5, sdx=.08, sdy=.06, sblur=.06)
    f.card("hero", pos, zf=.6, mouth="smile", lid=.3 + .5 * blink(q, 1.1), look=.7 if q < 1.35 else -.7, hr=h if wipe else (1.75, 1.05), sr="fist" if wipe else "open", pr=cloth if wipe else None, rr=60 + 10 * w if wipe else -5, hl=(-1.12, 1.55), rl=170, pl=towel_, lean=9 if wipe else -4, ht=6 if wipe else -5, front="r")
    bird(f, (SIGNP["x"] + .38, SIGNP["y"], SIGNP["z"] + SIGNP["h"] + .005), .12, flip=True, tilt=wob(q, 1.0, 5)); u = q / f.d; bx = lerp(2.2, -2.4, u); f.draw(lambda a: tumble(a, f.t), .95, (bx, -2.95, .10 * abs(math.sin(7 * q))), size=.17, tilt=-520 * u, zf=.3, contact=True)
    f.focus = 4.6; f.dofk = .5


def tumble(a, t=0.0):
    """Tumbleweed made of cut-off hair."""
    r = np.random.default_rng(3)
    for i in range(15):
        b = r.uniform(0, 6.28); rr = r.uniform(.45, .95); P = [(rr * math.cos(b + .5 * j) * (1 - .05 * j), rr * math.sin(b + .5 * j) * (1 - .04 * j)) for j in range(8)]; a.line(P, .10, "#1a1016", taper=(.2, .2)); a.line(P, .055, ("#8a5a36", "#b9824c", "#5a3526")[i % 3], taper=(.2, .2))


STOOLT = np.array([.15, -3.45, .60])


@act("25")
def s25(f):
    """His one and only customer."""
    q = f.q; f.fans.append((TOWNFAN, 200 * q, 4)); dryer_sign(f); sh = .012 * math.sin(2 * math.pi * 13 * q)
    f.draw(lambda a: C5.poodle(a, "wet", f.t, tilt=3 * math.sin(2 * math.pi * 1.2 * q), lk=-.3), 4.15, STOOLT + [sh, 0, 0], size=.215, zf=.3, noshadow=True)
    f.card("hero", gp("25", 850, 1420), zf=.4, look=-.8, looky=.1, mouth="o" if q < .3 else "smirk", open=.2, lid=.25, hl=(-1.35, .85), sl="open", rl=-150, hr=(.95, 2.1), ht=-6); f.focus = 3.6; f.dofk = .7


@act("26")
def s26(f):
    """Whoosh."""
    q = f.q; pop = .13; f.fans.append((TOWNFAN, 2200 * q, 150)); dryer_sign(f); k = back(q, pop, pop + .16, 3.0) if q > pop else 0
    if q < pop: f.draw(lambda a: C5.poodle(a, "wet", f.t, tilt=8 * math.sin(60 * q)), 4.15, STOOLT, size=.215, zf=.3, noshadow=True)
    else: f.draw(lambda a: C5.poodle(a, "fluffy", f.t, m="smile", eye="wide" if q < .34 else "happy", puff=.55 + .45 * k, tilt=3 * math.sin(9 * q)), 4.15, STOOLT + [0, 0, .10 * max(0, math.sin(math.pi * min(1, (q - pop) / .22)))], size=.275 * (.6 + .4 * k), zf=.3, noshadow=True)
    f.card("hero", (-1.05, -2.75, 0), zf=.4, look=.8, mouth="grin", lid=.2, hr=(1.35, .60), sr="thumb", rr=0, hl=(-.95, 2.1), ht=-6)
    x, y, _ = px(f, STOOLT + [0, 0, .75]); wind_lines(f, 560, 1420, 20, .75 * (1 - ss(q, .3, .5)), 9, 3600, dirn=-1); f.front.append(rays(f, x, y, 330, 450, 22, "#fff4c8", .95 * math.exp(-6 * max(0, q - pop)) * (q > pop), 11, 5)); f.shake = .8 * pulse(q, .15, .07); f.focus = 4.0; f.dofk = .6
