"""Frame maker of the bridge film: moves the lens through the key plates, puts the ship, the bridges and the car in, lays clear water over all of it (water.py), then the flat 2D cast, haze, effects and colour.
Everything that has not changed since the supercar film comes from car/film4.py."""
import json, math, os, sys
sys.path.insert(0, "/home/claude/jet/bridge")
import plan, motion8 as MO
sys.path[1:1] = ["/home/claude/jet/" + p for p in ("car", "art", "comp", "shots")]; sys.path.append("/home/claude/jet/sub")
import cv2
import numpy as np
import skia
import film4 as B
import fast, look, rig
import water as WT
from dims import *
import stage as SG
from cam import Cam
from stage import Card, Stage
from warp import Keys
from film4 import HR, INC, OUTC, W, H, FPS, back, f32, homog, inn, lerp, nrm, out, pollen, pulse, save, ss, through_glass, velocity, _vblur, shaft

T6 = "/home/claude/jet/bridge/"
B.T4 = T6
PV = os.environ.get("SMALL")
SH = nrm((-.44, .56, -.70))
DIM = dict(base=(.80, .86, .92), dark=0.95, sunc=(1.05, .98, .88), rim=0.75, rimc=(0.75, 0.90, 1.0), side=1)
LIGHT = dict(
    town=dict(ev=0.28, sat=1.17, con=0.17, sun=SH, dof=1.2, amb=0.27, refl=0.0, shc=(0.50, 0.55, 0.64), card=OUTC),
    door=dict(ev=0.26, sat=1.15, con=0.17, sun=nrm((-.52, .60, -.62)), dof=1.0, amb=0.30, refl=0.0, shc=(0.50, 0.55, 0.64), card=OUTC),
    cut=dict(ev=0.28, sat=1.18, con=0.17, sun=None, dof=0.0, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=OUTC),
    deep=dict(ev=0.30, sat=1.22, con=0.30, sun=None, dof=0.0, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=DIM),
)
WATER = ("town", "cut", "deep")


def haze(L, z, cam, s, a=None):
    """Blue distance and a pale glow near the horizon."""
    if s.set not in ("town", "cut"): return L
    R = cam.rays(); rn = np.linalg.norm(R, axis=-1); d = np.minimum(z, 60000.0) * rn; sky = z > 5.5e4; el = R[..., 2] / rn; q = np.where(sky, 0, np.minimum(.50, 1 - np.exp(-np.maximum(0, d - 110) / 2300.0))); col = np.array((.62, .82, .98), f32) * .86; warm = np.array((1.0, .95, .88), f32) * .90; k = np.clip(1 - np.abs(el) / .16, 0, 1)[..., None] * .35; A = 1.0 if a is None else a[..., None]; L = L * (1 - q[..., None]) + (col * (1 - k) + warm * k) * q[..., None] * A
    if a is not None: return L.astype(f32)
    w = np.where(sky, np.clip(1 - el / .30, 0, 1) ** 2 * .22, 0)[..., None]; return (L * (1 - w) + np.array((.96, .95, .93), f32) * .90 * w).astype(f32)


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
            if not os.path.exists(b): e = look.load(f"{d}/{i:02d}.exr"); C = haze(e["rgb"], e["z"], c, s); tmp = b + ".%d.tmp.npz" % os.getpid(); np.savez(tmp, C=np.minimum(C, 6e4).astype(np.float16), z=e["z"].astype(f32)); os.replace(tmp, b)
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
    s, t = f.s, f.t; act(f); cam, li = f.cam, f.li; h, w = f.H, f.W; f.cards = [c for c in f.cards if (c["pos"] - cam.loc) @ cam.f > .15]
    L, z = keys(f.usez or s.id).frame(f.u, cam); L = np.ascontiguousarray(L, f32); z = np.ascontiguousarray(z, f32)
    if f.mbg > 0: a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); L = np.ascontiguousarray(fast.motion_blur(np.ascontiguousarray(np.minimum(L, 6.0), f32), np.ascontiguousarray(z, f32), a, b, f.mbg), f32)
    for fn in f.under: L, z = fn(L, z)
    P = fast.world_of(cam, z); f.masks = {}; reg = np.zeros(z.shape, np.uint8)
    for c in sorted([c for c in MO.things(s.id, t) if c["k"] not in f.hidden], key=lambda c: -float(np.linalg.norm(MO.pos(c) - cam.loc))):
        q = thing_pic(f, c)
        if q is None: continue
        C, tz = q; C = np.concatenate([haze(C[..., :3], tz, cam, s, C[..., 3]), C[..., 3:]], -1); a = np.clip(C[..., 3], 0, 1) * np.clip((z - tz) / .10 + .6, 0, 1); L = L * (1 - a[..., None]) + C[..., :3] * np.where(C[..., 3] > 1e-3, a / np.maximum(C[..., 3], 1e-3), 0)[..., None]; reg |= (C[..., 3] > .05); z = np.where(a > np.where(cam.loc[2] + np.minimum(tz, 1e5) * cam.rays()[..., 2] > -.02, .5, .93), np.minimum(tz, z), z).astype(f32); P = fast.world_of(cam, z); f.masks[c["k"]] = a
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
    if s.set in WATER:
        o = dict(sun=-nrm(s.o.get("sun", tuple(SH))), cut=CUT if s.set == "cut" else None, rings=f.rings); o.update(f.wat); L, z = WT.water(L, z, cam, t, **o); L = np.ascontiguousarray(L, f32); z = np.ascontiguousarray(z, f32); f.P = fast.world_of(cam, z); f.z = z; st.L = L; st.z = z; wm = (np.abs(z - zb) > 1e-4).astype(np.uint8); reg |= wm; we = cv2.morphologyEx(wm, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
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
    if s.set == "door": D = pollen(D, cam, zc, t, .35)
    for fn in f.front: D = fn(D, zc)
    if f.mb > 0: a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); D = fast.motion_blur(np.ascontiguousarray(np.clip(D, 0, 1), f32), np.ascontiguousarray(zc, f32), a, b, f.mb)
    for fn in f.post: D = fn(D, zc)
    return np.clip(SG.vignette(D, 0.13), 0, 1)
