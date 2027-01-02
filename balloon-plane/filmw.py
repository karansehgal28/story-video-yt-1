"""Frame maker of the balloon plane film: moves the lens through the key plates, puts the ship, the bridges and the car in, lays clear water over all of it (water.py), then the flat 2D cast, haze, effects and colour.
Everything that has not changed since the supercar film comes from car/film4.py."""
import copy, json, math, os, sys
sys.path.insert(0, "/home/claude/jet/wing")
import plan, motionw as MO
sys.path[1:1] = ["/home/claude/jet/" + p for p in ("car", "art", "comp", "shots")]; sys.path.append("/home/claude/jet/sub")
import cv2
import numpy as np
import skia
import film4 as B
import fast, look, rig
from dims import *
import stage as SG
from cam import Cam
from stage import Card, Stage
from warp import Keys
from film4 import HR, INC, OUTC, W, H, FPS, back, f32, homog, inn, lerp, nrm, out, pollen, pulse, save, ss, through_glass, velocity, _vblur, shaft

T6 = "/home/claude/jet/wing/"
B.T4 = T6
PV = os.environ.get("SMALL")
SH = nrm((.60, .58, -.52))
COOL = dict(base=(.84, .90, .97), dark=0.97, sunc=(1.03, 1.0, .95), rim=0.55, rimc=(0.90, 0.96, 1.05), side=1)
LIGHT = dict(
    base=dict(ev=0.16, sat=1.16, con=0.17, sun=SH, dof=1.1, amb=0.30, refl=0.05, shc=(0.50, 0.55, 0.66), card=OUTC),
    town=dict(ev=0.06, sat=1.20, con=0.19, sun=nrm((.62, .44, -.56)), dof=1.1, amb=0.30, refl=0.0, shc=(0.52, 0.60, 0.78), card=OUTC),
    sky=dict(ev=0.16, sat=1.18, con=0.16, sun=None, dof=0.0, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=COOL),
    pit=dict(ev=0.22, sat=1.14, con=0.17, sun=None, dof=0.7, amb=0.0, refl=0.0, shc=(0.5, 0.5, 0.55), card=INC),
)
FOG = np.array((.50, .60, .75), f32)


def vis(s): return (s.var or "").split(".")


def haze(L, z, cam, s, a=None):
    """Blue distance; inside the cloud everything fades into the fog."""
    if s.set == "pit": return L
    R = cam.rays(); rn = np.linalg.norm(R, axis=-1); d = np.minimum(z, 60000.0) * rn; sky = z > 5.5e4; A = 1.0 if a is None else a[..., None]
    if "in" in vis(s):
        el = R[..., 2] / rn; c = FOG * (1 + .34 * np.clip(el + .15, -.6, .8))[..., None]; q = np.where(sky, 1.0, 1 - np.exp(-np.maximum(0, d - 14) / 70.0))[..., None]; return (L * (1 - q) + c * q * A).astype(f32)
    el = R[..., 2] / rn; d0, D0, top = ((60, 2600.0, .55) if s.set != "sky" else (500, 7500.0, .80)); q = np.where(sky, 0, np.minimum(top, 1 - np.exp(-np.maximum(0, d - d0) / D0))); col = np.array((.60, .76, .98), f32) * .82; warm = np.array((1.0, .93, .82), f32) * .92; k = np.clip(1 - np.abs(el) / .16, 0, 1)[..., None] * .40; L = L * (1 - q[..., None]) + (col * (1 - k) + warm * k) * q[..., None] * A
    if a is not None: return L.astype(f32)
    w = np.where(sky, np.clip(1 - np.abs(el) / .26, 0, 1) ** 2 * (.24 if s.set != "sky" else .75), 0)[..., None]; return (L * (1 - w) + np.array((1.0, .94, .86), f32) * .90 * w).astype(f32)


_nz = []


def _tex():
    if not _nz:
        r = np.random.default_rng(5)
        def one(k):                                      # one lattice, stretched to 1024 and truly endless: column 1024 is column 0 again
            q = (np.arange(1025, dtype=f32) + .5) * k / 1024 + 2.5; return cv2.remap(np.pad(r.random((k, k)).astype(f32), 3, mode="wrap"), *np.meshgrid(q, q), cv2.INTER_CUBIC)
        def N(): return sum(one(k) * s for k, s in ((8, .40), (17, .27), (37, .17), (80, .10), (170, .06))) - .5
        _nz.extend([N(), N()])
    return _nz


def teal(L, z):
    """Warm lamps turn his turquoise plane dark green: inside the hangar greens go back to turquoise."""
    r, g, b = L[..., 0], L[..., 1], L[..., 2]; m = np.clip((g - 1.12 * r) / (.25 * g + 1e-4), 0, 1) * np.clip((1.35 * g - b) / (.3 * g + 1e-4), 0, 1) * (z < 45); m = cv2.GaussianBlur(m.astype(f32), (0, 0), 1.2)[..., None]; T_ = np.stack([r * .85, g * 1.28, np.maximum(b, g * 1.02) * 1.34], -1); return (L * (1 - m) + T_ * m).astype(f32)


def cloudify(L, z, cam, s):
    """The clouds are heaps of balls: their pixels are stirred a little, so that they get soft, torn edges. Inside the cloud all is blurred."""
    k = L.shape[1] / 1152.0
    if "in" in vis(s):                                   # bright where the sun must be, deep blue below, and soft lumps between
        B_ = cv2.GaussianBlur(cv2.GaussianBlur(L, (0, 0), 34 * k), (0, 0), 34 * k); m0 = B_.mean((0, 1)); B_ = m0 + (B_ - m0) * 1.7; hh, ww = z.shape; yy, xx = np.mgrid[0:hh, 0:ww].astype(f32); gx, gy = xx / ww, yy / hh; A, N2 = _tex(); u = cv2.resize(cv2.GaussianBlur(A, (0, 0), 14), (ww, hh), interpolation=cv2.INTER_CUBIC); glow = np.exp(-(((gx - .80) / .75) ** 2 + ((gy - .02) / .50) ** 2)); low = np.clip((gy - .35) / .65, 0, 1); G_ = (1 + .55 * u)[..., None] * (1 + glow[..., None] * np.array([.75, .58, .36], f32)) * (1 - low[..., None] * np.array([.62, .44, .20], f32)); return np.maximum(B_ * G_, 0).astype(f32)
    if s.set != "sky" and "storm" not in vis(s): return L
    lim = 650 if s.set == "sky" else 2000; near = 0 if s.set == "sky" else 420; m = ((z < lim) & (z > near)).astype(f32)
    if m.sum() < 50: return L
    A, B_ = _tex(); R = cam.rays(); rn = np.linalg.norm(R, axis=-1); sg_ = 1.0 if cam.f[1] >= 0 else -1.0; az, el = (np.arctan2(sg_ * R[..., 0], sg_ * R[..., 1]) + (0 if sg_ > 0 else 2.0)).astype(f32), (R[..., 2] / rn).astype(f32); u, v = (az * 1100) % 1024, (el * 1100) % 1024; n1, n2 = (cv2.remap(t, u, v, cv2.INTER_LINEAR) for t in (A, B_)); hh, ww = z.shape; yy, xx = np.mgrid[0:hh, 0:ww].astype(f32); amp = 105 * k if s.set == "sky" else 40 * k; M_ = cv2.GaussianBlur(m, (0, 0), 7 * k); mx, my = xx + n1 * amp, yy + n2 * amp; C = cv2.remap(cv2.GaussianBlur(np.ascontiguousarray(L), (0, 0), 3.2 * k), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); mm = cv2.remap(m, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); mm = np.clip(cv2.GaussianBlur(mm, (0, 0), 2.2 * k) * 1.25 - .1, 0, 1) * np.clip(M_ * 1.6, 0, 1)
    fill = L.copy(); hole = (m > .5) & (mm < .99)
    if hole.any():                                       # what shows where the torn edge gives way: the sky next to it
        w = (1 - cv2.dilate(m, np.ones((5, 5), np.uint8))).astype(f32); sg = 30 * k; W_ = cv2.GaussianBlur(w, (0, 0), sg) + 1e-4; F_ = cv2.GaussianBlur(L * w[..., None], (0, 0), sg) / W_[..., None]; fill = np.where(m[..., None] > .5, F_, L)
    C = C * (1 + .25 * n2[..., None]); return (fill * (1 - mm[..., None]) + C * mm[..., None]).astype(f32)


# ------------------------------------------------------------------ plates
_keys = {}


def keys(id):
    s = plan.S[id]
    if id not in _keys:
        d = f"{T6}plates/{id}"; it = []; have = [i for i in range(len(s.keys)) if os.path.exists(f"{d}/{i:02d}.json")]
        if PV and len(have) < len(s.keys): d = f"{T6}plates_s/{id}"; have = [i for i in range(20) if os.path.exists(f"{d}/{i:02d}.json")]
        if not (have and (PV or len(have) == len(s.keys))): raise FileNotFoundError("plates of " + id)
        for i in have:
            j = json.load(open(f"{d}/{i:02d}.json")); c = Cam(**j["cam"]); b = f"{d}/{i:02d}.npz"
            if not os.path.exists(b): e = look.load(f"{d}/{i:02d}.exr"); R_ = np.ascontiguousarray(e["rgb"].astype(f32)); R_ = teal(R_, e["z"]) if s.set == "base" else R_; C = cloudify(np.ascontiguousarray(haze(R_, e["z"], c, s), f32), e["z"], c, s) if "in" in vis(s) else haze(cloudify(R_, e["z"], c, s), e["z"], c, s); tmp = b + ".%d.tmp.npz" % os.getpid(); np.savez(tmp, C=np.minimum(C, 6e4).astype(np.float16), z=(np.full(e["z"].shape, 400.0, f32) if "in" in vis(s) else e["z"].astype(f32))); os.replace(tmp, b)
            q = np.load(b); it.append((j["u"], c, q["C"].astype(f32), q["z"]))
        while len(_keys) >= int(os.environ.get("KEEP", "2")): _keys.pop(next(iter(_keys)))
        _keys[id] = Keys(it)
    return _keys[id]


# ------------------------------------------------------------------ moving machines
_lk = {}


def layer(id, k):
    if (id, k) not in _lk:
        d = f"{T6}layers/{id}_{k}"; it = []
        if PV and not os.path.exists(d + "/done"): d = f"{T6}layers_s/{id}_{k}"
        if not PV and not os.path.exists(d + "/done"): raise FileNotFoundError(d)
        for n in sorted(x[:-5] for x in os.listdir(d) if x.endswith(".json")) if os.path.isdir(d) else []:
            j = json.load(open(f"{d}/{n}.json")); e = look.load(f"{d}/{n}.exr"); a = np.clip(e["a"], 0, 1); it.append((j["u"], Cam(**j["cam"]), np.concatenate([e["rgb"], a[..., None]], -1).astype(f32), np.where(a > .4, through_glass(np.where(a > .4, e["z"], 0).astype(f32)), 1e6).astype(f32)))
        while len(_lk) >= 3 * int(os.environ.get("KEEP", "2")): _lk.pop(next(iter(_lk)))
        _lk[id, k] = Keys(it, alpha=True, close=4) if it else None
    return _lk[id, k]


def thing_pic(f, c):
    """(premultiplied colour + alpha, depth) of one moving thing in this frame."""
    s = f.s; K = layer(s.id, c["k"])
    if K is None: return None
    q = K.k[0]["cam"]; u = f.uu(); ck = s.key_cam(min(1, max(0, u)), int(round(q.W / plan.OV / 2)) * 2, int(round(q.H / plan.OV / 2)) * 2); ck = Cam(ck.loc, ck.target, ck.lens, q.W, q.H, 0.0); cl = MO.own_cam(c, ck); C, z = K.frame(min(1, max(0, u)), cl); C = np.ascontiguousarray(C); z = np.where(C[..., 3] > .4, z, 1e6).astype(f32); h, w = z.shape
    v = MO.vel(s.id, c["k"], f.t) - f.vcam()
    if np.linalg.norm(v) > .6 and f.blur > 0: zs = _far(z, w, h); vx, vy = velocity(ck, zs, v, f.trs * f.blur, 300 * w / 1080); C = _vblur(np.ascontiguousarray(C, f32), vx, vy, 30)
    else: zs = z
    M = homog(f.cam, ck, f.W, f.H); C = cv2.warpPerspective(C, M, (f.W, f.H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); z2 = cv2.warpPerspective(np.where(zs < 1e5, zs, 1e6).astype(f32), M, (f.W, f.H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP, borderValue=1e6); return C, z2


def _far(z, w, h):
    """Depth that reaches a little beyond the outline, so that the outline smears with the thing."""
    r = int(12 * w / 540) | 1; zs = cv2.erode(z, np.ones((r, r), np.uint8)); zs = np.where(z < 1e5, z, zs); zd = cv2.erode(cv2.resize(zs, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST), np.ones((13, 13), np.uint8)); zs = np.where(zs < 1e5, zs, cv2.resize(zd, (w, h), interpolation=cv2.INTER_NEAREST)); return np.where(zs < 1e5, zs, 1e6).astype(f32)


# ------------------------------------------------------------------ one frame
class F(B.F):
    def __init__(self, s, t, w=W, h=H, strict=False):
        B.LIGHT.setdefault(s.set, LIGHT[s.set]); super().__init__(s, t, w, h, strict); self.li = dict(LIGHT[s.set]); self.mb = .45; self.blur = 1.0; self.hidden = set(); self.shk = 1.0; self.mbg = 0.0; self.wet = []
        if "sun" in s.o: self.li["sun"] = nrm(s.o["sun"])
        self.seaname = "clear"; self.rings = []; self.wat = {}

    def thing(self, k): return [c for c in MO.things(self.s.id, self.t) + MO.still(self.s.id) if c["k"] == k][0]
    def on(self, k, P): return MO.world(self.thing(k), P)


def soften(D, zb, reg, k, we=None):
    """Outlines that were cut per pixel (a thing behind the quay, something under water) get a soft edge instead of stairs."""
    q = np.log(np.minimum(zb, 1e5)); e = np.zeros(zb.shape, np.uint8); dx = np.abs(q[:, 1:] - q[:, :-1]) > .012; dy = np.abs(q[1:] - q[:-1]) > .012; e[:, 1:] |= dx; e[:, :-1] |= dx; e[1:] |= dy; e[:-1] |= dy
    e = e * (cv2.dilate(reg, np.ones((5, 5), np.uint8)) > 0)
    if we is not None: e = np.maximum(e, we)
    m = cv2.GaussianBlur(e.astype(f32), (0, 0), .75 * k + .1); m = np.clip(m * 1.35, 0, 1)[..., None]; B_ = cv2.GaussianBlur(D, (0, 0), 1.0 * k + .1); return (D * (1 - m) + B_ * m).astype(f32)


def frame(f, act):
    s, t = f.s, f.t; act(f); cam, li = f.cam, f.li; h, w = f.H, f.W; f.cards = [c for c in f.cards if (c["pos"] - cam.loc) @ cam.f > .15 and c["size"] > .002]
    L, z = keys(f.usez or s.id).frame(f.u, cam); L = np.ascontiguousarray(L, f32); z = np.ascontiguousarray(z, f32)
    if f.mbg > 0: a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); L = np.ascontiguousarray(fast.motion_blur(np.ascontiguousarray(np.minimum(L, 6.0), f32), np.ascontiguousarray(z, f32), a, b, f.mbg), f32)
    for fn in f.under: L, z = fn(L, z)
    P = fast.world_of(cam, z); f.masks = {}; reg = np.zeros(z.shape, np.uint8)
    for c in sorted([c for c in MO.things(s.id, t) if c["k"] not in f.hidden], key=lambda c: -float(np.linalg.norm(MO.pos(c) - cam.loc))):
        q = thing_pic(f, c)
        if q is None: continue
        C, tz = q; C = np.concatenate([haze(C[..., :3], tz, cam, s, C[..., 3]), C[..., 3:]], -1); a = np.clip(C[..., 3], 0, 1) * np.clip((z - tz) / .10 + .6, 0, 1); L = L * (1 - a[..., None]) + C[..., :3] * np.where(C[..., 3] > 1e-3, a / np.maximum(C[..., 3], 1e-3), 0)[..., None]; reg |= (C[..., 3] > .05); z = np.where(a > .5, np.minimum(tz, z), z).astype(f32); P = fast.world_of(cam, z); f.masks[c["k"]] = a
    f.P, f.z = P, z; st = Stage(cam, L, z); st.P = P
    for c in f.cards:
        k = Card(cam, c["painter"], c["foot"], c["pos"], hr=c["size"], flip=c["flip"], tilt=c["tilt"], lift=c["lift"], blur=c["blur"]); k.front, k.kw, k.noshadow, k.contact = c["front"], c["kw"], c.get("noshadow", False), c["contact"]; st.add(k)
    allc = st.cards; st.cards = [c for c in allc if not c.noshadow]
    if st.cards and li["sun"] is not None: lit = np.clip((cv2.GaussianBlur(L.max(-1), (0, 0), 2.0) - 0.05) / 0.16, 0, 1); st.shadows(li["sun"], lit, amb=li["amb"], col=li["shc"])
    elif st.cards: st.shadows(np.array([0.10, 0.16, -1.0]), None, amb=li["amb"], col=li["shc"])
    if li["refl"] > 0: st.reflect(li["refl"], 5.0 * f.k)
    st.cards = allc; L = st.L.astype(f32)
    for fn in f.wet: L, z = fn(L, z)
    zb = z; we = None
    for fn in f.lin: L = fn(L, z)
    foc = f.focus if f.focus is not None else (float(np.median([c.z for c in allc])) if allc else 8.0)
    if li["dof"] * f.dofk > 0: L = fast.dof(np.ascontiguousarray(L, f32), z, foc, li["dof"] * f.dofk * f.k, 9 * f.k)
    L = fast.bloom(np.ascontiguousarray(L, f32), 1.5, 0.09); D = fast.agx(L, li["ev"] + f.evb); g = (D @ np.array([0.30, 0.59, 0.11], f32))[..., None]; D = np.clip(g + (D - g) * li["sat"], 0, 1); D = np.clip(D + li["con"] * (D - 0.47) * 4 * D * (1 - D), 0, 1).astype(f32)
    if reg.any(): D = soften(D, zb, reg, f.k, we)
    for fn in f.back: D = fn(D, z)
    yy, xx = np.mgrid[0:h, 0:w].astype(f32)
    for c in allc:
        if getattr(c, "contact", False) and c.box is not None:
            x0, x1, y0, y1 = (int(np.clip(q, 0, m)) for q, m in ((c.px - 2.4 * c.s, w), (c.px + 2.4 * c.s, w), (c.py - 0.7 * c.s, h), (c.py + 0.7 * c.s, h)))
            if x1 > x0 and y1 > y0: X_, Y_ = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]; D[y0:y1, x0:x1] *= (1 - 0.46 * np.clip((z[y0:y1, x0:x1] - c.z + max(.5, .15 * c.z)) / .15, 0, 1) * np.exp(-1.15 * (((X_ - c.px) / (0.86 * c.s)) ** 2 + ((Y_ - c.py - 0.02 * c.s) / (0.146 * c.s)) ** 2) ** 1.25))[..., None]
    D = SG.comp_cards(D, st, None, None, None, soft=.035, **li["card"]); zc = z.copy()
    for c in allc:
        if c.box is not None: x0, y0, x1, y1 = c.box; q = zc[y0:y1, x0:x1]; np.copyto(q, np.minimum(q, c.z), where=(c.a[y0:y1, x0:x1] > 0.5) & (q > c.z - c.front))
    f.zc = zc; f.allc = allc
    if s.set == "base" and "his" in vis(s): D = pollen(D, cam, zc, t, .5)
    for fn in f.front: D = fn(D, zc)
    if f.mb > 0:
        a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); V_ = np.array(s.o.get("fly", (0, 0, 0)), float)
        if "fly" in s.o: a, b = copy.copy(a), copy.copy(b); a.loc = a.loc + V_ * .5 / 30; b.loc = b.loc - V_ * .5 / 30
        D = fast.motion_blur(np.ascontiguousarray(np.clip(D, 0, 1), f32), np.ascontiguousarray(zc, f32), a, b, f.mb)
    for fn in f.post: D = fn(D, zc)
    return np.clip(SG.vignette(D, 0.13), 0, 1)
