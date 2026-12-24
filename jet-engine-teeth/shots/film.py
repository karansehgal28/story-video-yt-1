"""Frame maker: moves the camera through the key plates, puts the 2D cast in, adds effects, grades, captions."""
import json
import math
import os
import sys
import time

import cv2
import numpy as np

for p in ("shots", "comp", "art"):
    sys.path.insert(0, "/home/claude/jet/" + p)
import defs
import fast
import look
import rig
import stage as SG
from cam import Cam
from stage import HR, Card, Stage
from warp import Keys, pack

W, H = 1080, 1920
PL = "/home/claude/jet/plates"
_keys = {}


def merge(L, z, C, zl):
    """Lay a separately rendered piece (premultiplied, with depth) into the plate."""
    a = np.clip(C[..., 3], 0, 1) * (zl < z + 0.02)
    return L * (1 - a[..., None]) + C[..., :3] * (a / np.maximum(C[..., 3], 1e-4))[..., None], np.where(a > 0.5, zl, z).astype(np.float32)


def ss(t, a, b):
    """0 before a, 1 after b, smooth between."""
    if b <= a:
        return float(t >= a)
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def out(t, a, b, p=3):
    """Fast start, soft landing."""
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return 1 - (1 - u) ** p


def back(t, a, b, s=1.7):
    """Overshoots a little before settling."""
    u = min(1.0, max(0.0, (t - a) / (b - a))) - 1
    return u * u * ((s + 1) * u + s) + 1


def pulse(t, a, w):
    """Quick up and down centred on a."""
    return math.exp(-((t - a) / w) ** 2)


def lerp(a, b, k):
    if isinstance(a, (tuple, list, np.ndarray)):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


def keys(id, sub="", alpha=False, off=None):
    k = (id, sub)
    if k not in _keys:
        d = f"{PL}/{id}{sub}"
        if sub and not os.path.isdir(d):
            d = f"/home/claude/jet/plates_pv/{id}{sub}"
        it = []
        sh = defs.S[id]
        if not sub and (not os.path.isdir(d) or len([q for q in os.listdir(d) if q.endswith(".json")]) < len(sh.keys)):
            # full plates not rendered yet: stand in with the small previews
            n = [q for q in range(4) if os.path.exists(f"/tmp/pv/{id}_{q}.exr")]
            for q in n:
                t = sh.t0 + (sh.t1 - sh.t0) * q / max(1, len(n) - 1)
                l, g, fl = sh.pose(t)
                e = look.load(f"/tmp/pv/{id}_{q}.exr")
                it.append((t, Cam(l, g, fl, 270, 480), e["rgb"], e["z"]))
            _keys[k] = Keys(it)
            print("preview plates for", id, flush=True)
            return _keys[k]
        for f in sorted(os.listdir(d)):
            if f.endswith(".exr") and os.path.exists(f"{d}/{f[:-4]}.json"):
                j = json.load(open(f"{d}/{f[:-4]}.json"))
                e = look.load(f"{d}/{f}")
                C = e["rgb"]
                if alpha:
                    C = np.concatenate([C, e["a"][..., None]], -1)
                    e["z"] = np.where(e["a"] > 0.5, e["z"], 1e9).astype(np.float32)
                it.append((j["t"], Cam(**j["cam"]), C, e["z"]) + ((off(j["t"]),) if off else ()))
        for q in list(_keys):
            if len(_keys) > int(os.environ.get("KEEP", "5")):
                _keys.pop(q)
        _keys[k] = Keys(it, alpha=alpha)
    return _keys[k]


# ------------------------------------------------------------------ light per set
def nrm(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


HALL_WIN = [(-9.0 + 6.0 * q, 1.95, 2.6, 9.4) for q in range(10)]
LIGHT = dict(
    hall=dict(ev=0.56, grade=(1.12, 1.28, 0.51), sun=nrm((0.80, -0.42, -0.42)), X0=-12.0, wins=HALL_WIN, fog=0.0012, fogc=(0.24, 0.304, 0.352), dof=3.0, amb=0.30, refl=0.26, card=dict(dark=0.91, base=(1.0, 0.985, 0.955))),
    cell=dict(ev=0.45, grade=(1.10, 1.30, 0.52), sun=nrm((0.60, 0.25, -0.76)), fog=0.004, fogc=(0.16, 0.22, 0.25), dof=3.2, amb=0.40, refl=0.34, shk=0.55,
              card=dict(base=(0.97, 0.985, 1.0), dark=0.80, sunc=(1.06, 1.00, 0.90), rim=0.45, rimc=(1.0, 0.84, 0.58))),
    runway=dict(ev=0.40, grade=(1.15, 1.45, 0.54), split=((0.72, 0.94, 1.40), 1.6), skyfog=0.05, wb=(0.86, 1.0, 1.26), sun=nrm((-0.55, -0.80, -0.235)), fog=0.0011, fogc=(0.95, 0.52, 0.30), dof=2.4, amb=0.45, refl=0.10, shk=1.0,
                card=dict(base=(1.0, 0.93, 0.88), dark=0.86, sunc=(1.10, 0.99, 0.84), rim=0.85, rimc=(1.0, 0.80, 0.48), side=1)),
    tower=dict(ev=0.55, grade=(1.15, 1.38, 0.53), split=((0.88, 0.98, 1.14), 1.6), sun=nrm((0.45, -0.85, -0.28)), fog=0.0, fogc=(0.5, 0.3, 0.2), dof=3.0, amb=0.5, refl=0.12, shk=0.35,
               card=dict(base=(1.0, 0.95, 0.90), dark=0.90, sunc=(1.08, 0.99, 0.86), rim=0.70, rimc=(1.0, 0.80, 0.50), side=-1)),
    cockpit=dict(ev=0.82, grade=(1.12, 1.22, 0.44), sun=None, fog=0.0, fogc=(0, 0, 0), dof=3.0, amb=0.5, refl=0.0, card=dict(dark=0.88, rim=0.4, side=-1)),
    assembly=dict(ev=0.36, grade=(1.15, 1.35, 0.55), sun=nrm((0.55, 0.62, -0.56)), fog=0.0016, fogc=(0.85, 0.80, 0.70), dof=1.6, amb=0.45, refl=0.30, shk=0.6, card=dict(dark=0.90, rim=0.35)),
    office=dict(ev=0.42, grade=(1.08, 1.22, 0.50), sun=None, fog=0.0, fogc=(0, 0, 0), dof=2.6, amb=0.5, refl=0.0, card=dict()),
    corridor=dict(ev=0.55, grade=(1.0, 1.25, 0.52), wb=(0.86, 1.0, 1.36), sun=nrm((0.55, 0.62, -0.42)), fog=0.0, fogc=(0, 0, 0), dof=2.0, amb=0.42, refl=0.10, shk=0.85,
                  card=dict(dark=0.92, sunc=(1.08, 1.0, 0.88), rim=0.5)),
    clouds=dict(ev=0.35, grade=(1.18, 1.38, 0.54), sun=nrm((-0.62, -0.72, -0.30)), fog=0.0, fogc=(0, 0, 0), dof=0.0, amb=0.5, refl=0.0, card=dict()),
)


class F:
    """Everything a shot's acting function needs for one frame."""

    def __init__(self, shot, t, w=W, h=H):
        self.s, self.t = shot, t
        self.u = (t - shot.t0) / (shot.t1 - shot.t0)
        self.W, self.H = w, h
        self.k = w / 1080.0
        self.shake = 0.0
        self.pan = 0.0                  # slides the framing sideways inside the plates' spare edge (pixels of 1080)
        self.cards = []
        self.lin, self.back, self.front, self.post = [], [], [], []
        self.gas = []
        self.fires = []                 # moving light from a blast: (points, colour, strength, softness in metres)
        self.focus = None
        self.evb = 0.0
        self.dofk = 1.0
        self.li = dict(LIGHT[shot.set])

    def camera(self, dt=0.0):
        c = self.s.camera(self.s.tw(self.t + dt), self.W, self.H, shake=self.shake, ts=self.t + dt)
        c.cx += self.pan * self.k
        return c

    @property
    def cam(self):
        if not hasattr(self, "_cam"):
            self._cam = self.camera()
        return self._cam

    def local(self, name, pos, P, hr=HR, flip=False, lift=0.0):
        """World point -> head units in a character's own drawing space."""
        c = self.cam
        px, py, z = c.project(np.asarray(pos, float) + [0, 0, lift])
        s = hr * c.fpx / float(z)
        qx, qy, _ = c.project(P)
        x = (float(qx) - float(px)) / s
        return (-x if flip else x), (float(qy) - float(py)) / s + rig.FOOT[name]

    def at(self, name, pos, xy, hr=HR, flip=False, lift=0.0):
        """Head units -> world point on the character's card plane."""
        c = self.cam
        px, py, z = c.project(np.asarray(pos, float) + [0, 0, lift])
        s = hr * c.fpx / float(z)
        x = float(px) + (-xy[0] if flip else xy[0]) * s
        y = float(py) + (xy[1] - rig.FOOT[name]) * s
        r = c.f + (x - c.cx) / c.fpx * c.r - (y - c.cy) / c.fpx * c.u
        return c.loc + float(z) * r

    def card(self, name, pos, flip=False, size=HR, tilt=0.0, lift=0.0, blur=0.0, zf=0.25, kw=None, **pose):
        pose.setdefault("t", self.t)
        p = rig.pose(name, **pose)
        self.cards.append(dict(name=name, pos=np.asarray(pos, float), flip=flip, size=size, tilt=tilt, lift=lift, blur=blur, front=zf, kw=kw or {}, painter=rig.painter(name, p), foot=rig.FOOT[name]))

    def draw(self, painter, foot, pos, **k):
        """Any other flat 2D thing (a hand, a falling file) standing in the 3D world."""
        q = dict(name="x", pos=np.asarray(pos, float), flip=False, size=HR, tilt=0.0, lift=0.0, blur=0.0, front=0.25, kw={}, painter=painter, foot=foot)
        if "zf" in k:
            q["front"] = k.pop("zf")
        q.update(k)
        self.cards.append(q)


def fire_at(p, fires):
    """Coloured light arriving at world points p (...,3)."""
    E = np.zeros(p.shape[:-1] + (3,), np.float32)
    for pts, col, I, r in fires:
        e = 0
        for b in pts:
            q = p - np.asarray(b, np.float32)
            e = e + 1.0 / ((q * q).sum(-1) + r * r)
        E += (e * (I / len(pts)))[..., None] * np.array(col, np.float32)
    return E


def firelight(L, P, fires):
    """The room brightens and takes the colour of the blast, falling off with real distance."""
    h, w = L.shape[:2]
    E = fire_at(P[::4, ::4].astype(np.float32), fires)
    return L * (1 + cv2.resize(E, (w, h), interpolation=cv2.INTER_LINEAR))


def frame(f, act, quality=1.0, grade=True):
    """One finished frame (float RGB 0..1, no captions)."""
    s, t = f.s, f.t
    act(f)
    cam = f.cam
    li = f.li
    if s.set == "clouds":
        import clouds
        L, z = clouds.plate(f)
    else:
        src = getattr(s, "plates", None)
        if src:
            q = defs.S[src]
            L, z = keys(src).frame(q.t0 + (t - s.t0) * (q.t1 - q.t0) / (s.t1 - s.t0), cam)
        else:
            L, z = keys(s.id).frame(s.tw(t), cam)
    for fn in getattr(f, "layers", []):
        L, z = fn(L, z)
    P = fast.world_of(cam, z)
    st = Stage(cam, L, z)
    st.P = P
    for c in f.cards:
        k = Card(cam, c["painter"], c["foot"], c["pos"], hr=c["size"], flip=c["flip"], tilt=c["tilt"], lift=c["lift"], blur=c["blur"])
        k.front, k.kw, k.noshadow = c["front"], c["kw"], c.get("noshadow", False)
        st.add(k)
    allc = st.cards
    st.cards = [c for c in allc if not c.noshadow]
    wins = li.get("wins")
    lit = None
    if st.cards:
        if wins:
            hz = look.sunlit(P[::2, ::2], li["sun"], li["X0"], wins, soft=0.10)
            lit = cv2.resize(hz, (cam.W, cam.H), interpolation=cv2.INTER_LINEAR)
        elif li["sun"] is not None:
            lit = np.full(z.shape, li.get("shk", 0.6), np.float32)
        if li["sun"] is not None:
            st.shadows(li["sun"], lit, amb=li["amb"])
        if li["refl"] > 0:
            st.reflect(li["refl"], 5.0 * f.k)
    st.cards = allc
    L = st.L.astype(np.float32)
    f.P = P
    if "wb" in li:
        L = L * np.array(li["wb"], np.float32)
    if f.fires:
        L = firelight(L, P, f.fires)
        for c, k in zip(f.cards, allc):
            b = np.asarray(c["pos"], float) + [0, 0, 0.75]
            m = np.mean([np.mean(np.asarray(q[0], float), 0) for q in f.fires], 0)
            x0, y0, _ = cam.project(b); x1, y1, _ = cam.project(m)
            d = np.array([float(x1 - x0), float(y1 - y0)]); d = d / (np.linalg.norm(d) + 1e-6)
            k.fire = (fire_at(b[None].astype(np.float32), f.fires)[0], d)
    # air
    if li["fog"] > 0:
        fg = 1 - np.exp(-li["fog"] * np.minimum(z, 400 if s.set == "runway" else 60))
        if "skyfog" in li:                    # the rendered sky already has its own air
            fg = np.where(z > 5e5, fg * li["skyfog"], fg).astype(np.float32)
        L = L * (1 - 0.4 * fg[..., None]) + fg[..., None] * np.array(li["fogc"], np.float32)
    bw = None
    if s.set == "hall":
        bw = [(HALL_WIN[i][0], 0.85, HALL_WIN[i][2], HALL_WIN[i][3]) for i in (2, 3, 4, 5)]
        sh = look.shafts(cam, z, li["sun"], li["X0"], bw, scale=0.125, n=48, maxd=42)
        L += sh[..., None] * np.array([1.0, 0.70, 0.36], np.float32) * 0.024
    for fn in f.lin:
        L = fn(L, z)
    foc = f.focus
    if foc is None:
        foc = float(np.median([c.z for c in allc])) if allc else float(np.median(z[H // 3:2 * H // 3:9, W // 4:3 * W // 4:9])) if z.shape == (H, W) else 6.0
    zd = z
    for a_, d_ in f.gas:                      # gas has no depth of its own: focus it where it is, not on the hills behind
        zd = np.where(a_ > 0.30, np.minimum(zd, d_), zd).astype(np.float32)
    L = fast.dof(L, zd, foc, li["dof"] * f.dofk * f.k, 9 * f.k)
    L = fast.bloom(L, 1.6, 0.08)
    D = fast.agx(L, li["ev"] + f.evb)
    if "grade" in li:                          # (saturation, contrast, pivot): only the set, the characters keep their own colours
        sa, co, pv = li["grade"]
        lum = (D @ np.array([0.30, 0.59, 0.11], np.float32))[..., None]
        D = np.clip(lum + (D - lum) * sa, 0, 1)
        D = np.clip(pv + (D - pv) * co, 0, 1) if co < 1 else D + (co - 1) * (D - pv) * 4 * D * (1 - D) * 1.2
        if "split" in li:                      # cool shadows against the warm light
            sh = np.clip(1 - lum * li["split"][1], 0, 1) ** 1.5
            D = D * (1 - sh) + D * np.array(li["split"][0], np.float32) * sh
        D = np.clip(D, 0, 1).astype(np.float32)
    for fn in f.back:
        D = fn(D, z)
    haze = None
    if bw is not None:
        cache = {}

        def hzf(d):
            key = round(d, 1)
            if key not in cache:
                cache[key] = look.shafts(cam, np.full((cam.H, cam.W), d, np.float32), li["sun"], li["X0"], bw, scale=0.0625, n=24) * 0.012
            return cache[key]
        haze = (hzf, (1.0, 0.80, 0.52))
    sun = li["sun"] if wins else None
    D = SG.comp_cards(D, st, sun, li.get("X0"), wins, haze=haze, **li["card"])
    zc = z.copy()
    for c in allc:
        if c.box is not None:
            x0, y0, x1, y1 = c.box
            q = zc[y0:y1, x0:x1]
            np.copyto(q, np.minimum(q, c.z), where=c.a[y0:y1, x0:x1] > 0.5)
    f.zc = zc
    if s.set == "hall":
        D = SG.motes(D, cam, zc, li["sun"], li["X0"], HALL_WIN, t=t, n=900, amt=0.55)
    for fn in f.front:
        D = fn(D, zc)
    a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30)
    D = fast.motion_blur(np.clip(D, 0, 1), zc, a, b, 0.45)
    for fn in f.post:
        D = fn(D, zc)
    if grade:
        D = SG.vignette(D, 0.18)
    return np.clip(D, 0, 1)


def save(D, path, q=94):
    cv2.imwrite(path, (np.clip(D, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
