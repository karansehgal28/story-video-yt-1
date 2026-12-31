"""Frame maker of the ship film: draws the moving sea (ocean.py) or moves the lens through the key plates, puts the ships and the flat 2D cast in, adds haze, foam, spray, rain, effects and colour.
Everything that has not changed since the supercar film comes from car/film4.py."""
import json, math, os, sys
sys.path.insert(0, "/home/claude/jet/ship")
import plan, motion7 as MO
sys.path[1:1] = ["/home/claude/jet/" + p for p in ("car", "art", "comp", "shots")]; sys.path.append("/home/claude/jet/sub")
import cv2
import numpy as np
import skia
import film4 as B
import fast, look, rig
import ocean as OC
from sdim import half, stem
import stage as SG
from cam import Cam
from stage import Card, Stage
from warp import Keys
from film4 import HR, INC, OUTC, W, H, FPS, back, f32, homog, inn, lerp, nrm, out, pollen, pulse, save, ss, through_glass, velocity, _vblur, shaft

T6 = "/home/claude/jet/ship/"
B.T4 = T6
PV = os.environ.get("SMALL")
SH, SB = nrm((.46, .52, -.72)), nrm((-.50, -.46, -.73))
NIGHT = dict(base=(.80, .88, 1.06), dark=0.94, sunc=(.9, 1.0, 1.2), rim=0.75, rimc=(0.55, 0.85, 1.0), side=1)
WET = dict(base=(.86, .95, 1.02), dark=0.95, sunc=(1.0, 1.02, 1.05), rim=0.50, rimc=(0.55, 0.85, 1.0), side=1)
COOL = dict(base=(.90, .96, 1.04), dark=0.94, sunc=(1.0, 1.02, 1.08), rim=0.60, rimc=(0.55, 0.85, 1.0), side=1)
DIM = dict(base=(.80, .86, .92), dark=0.95, sunc=(1.05, .98, .88), rim=0.75, rimc=(0.75, 0.90, 1.0), side=1)
LIGHT = dict(
    yard=dict(ev=0.36, sat=1.12, con=0.16, sun=None, dof=1.5, amb=0.60, refl=0.14, shc=(0.52, 0.50, 0.50), card=INC),
    port=dict(ev=0.26, sat=1.16, con=0.17, sun=SH, dof=1.2, amb=0.27, refl=0.0, shc=(0.50, 0.55, 0.64), card=OUTC),
    rdeck=dict(ev=0.42, sat=1.12, con=0.16, sun=nrm((.45, .62, -.64)), dof=1.3, amb=0.35, refl=0.04, shc=(0.46, 0.52, 0.60), card=OUTC),
    bridge=dict(ev=0.62, sat=1.12, con=0.15, sun=None, dof=1.4, amb=0.55, refl=0.10, shc=(0.50, 0.42, 0.40), card=INC),
    hall=dict(ev=0.55, sat=1.12, con=0.15, sun=None, dof=1.2, amb=0.55, refl=0.14, shc=(0.50, 0.46, 0.44), card=INC),
    loo=dict(ev=0.50, sat=1.12, con=0.15, sun=None, dof=1.0, amb=0.55, refl=0.05, shc=(0.46, 0.50, 0.52), card=INC),
    pool=dict(ev=0.30, sat=1.14, con=0.15, sun=None, dof=1.2, amb=0.40, refl=0.20, shc=(0.50, 0.60, 0.66), card=OUTC),
    wrap=dict(ev=0.40, sat=1.12, con=0.16, sun=None, dof=1.0, amb=0.5, refl=0.0, shc=(0.60, 0.48, 0.42), card=INC),
    storm=dict(ev=0.42, sat=1.14, con=0.17, sun=None, dof=0.0, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=DIM),
    grey=dict(ev=0.22, sat=1.16, con=0.17, sun=None, dof=0.0, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=OUTC),
    clear=dict(ev=0.18, sat=1.18, con=0.17, sun=None, dof=0.0, amb=0.0, refl=0.0, shc=(0.5, 0.55, 0.6), card=OUTC),
)


SEA_ = ("storm", "grey", "clear")
WINDOW = dict(bridge="storm", loo="storm", rdeck="grey")                        # sets that look out on the moving sea, and the ship they are part of
DECKZ = 17.0


def haze(L, z, cam, s):
    """Blue distance and a pale glow near the horizon, for the harbour."""
    if s.set != "port": return L
    R = cam.rays(); rn = np.linalg.norm(R, axis=-1); d = np.minimum(z, 60000.0) * rn; sky = z > 5.5e4; el = R[..., 2] / rn; q = np.where(sky, 0, np.minimum(.50, 1 - np.exp(-np.maximum(0, d - 90) / 2600.0))); col = np.array((.60, .80, .96), f32) * .84; warm = np.array((1.0, .95, .88), f32) * .88; k = np.clip(1 - np.abs(el) / .16, 0, 1)[..., None] * .35; L = L * (1 - q[..., None]) + (col * (1 - k) + warm * k) * q[..., None]
    w = np.where(sky, np.clip(1 - el / .30, 0, 1) ** 2 * .30, 0)[..., None]; return (L * (1 - w) + np.array((.96, .95, .93), f32) * .88 * w).astype(f32)


def pose_of_room(id, q):
    """Where a room is in the world: the bridge and the toilet move with the boss's ship, the rig's deck stands still.  Returns (R, position)."""
    s = plan.S[id]
    if s.set == "rdeck": return np.eye(3), np.array([0.0, 0.0, DECKZ])
    n = MO.SEAT[id][0]; T = MO.clock(id, q); amp = 1.0 if n == "storm" else .8; h = OC.height(n, np.zeros(5), np.array([-15.0, -8, 0, 8, 15.0]), T); p = math.degrees(math.atan2((h[4] + h[3] - h[0] - h[1]) / 2, 23.0)) * amp; c = dict(x=0.0, y=0.0, z=0.0, a=0.0, p=p, r=2.2 * math.sin(1.25 * T)); R = MO.rot(c); base = np.array([0.0, 8.8, 11.6]) if s.set == "bridge" else np.array([2.0, 7.0, 7.0]); return R, R @ base + np.array([0, 0, float(h.mean()) * .8])


def outside(f):
    """The moving sea as seen from a room, in the room's own picture."""
    R, p = pose_of_room(f.s.id, f.t - f.s.t0); c = f.cam; o = Cam(p + R @ c.loc, p + R @ (c.loc + c.f), c.lens, f.W, f.H, 0.0); r = R @ c.r; o.roll = 0.0; o.f, o.r, o.u = R @ c.f, r, R @ c.u; o.fpx, o.cx, o.cy = c.fpx, c.cx, c.cy
    return ocean_pic(f, o)


def ocean_pic(f, cam, hulls=()):
    """Water and sky, two moments mixed for soft edges."""
    n = f.seaname; T = MO.clock(f.s.id, f.t - f.s.t0); k = 1.35 if not PV else 1.0; W_, H_ = int(round(f.W * k)), int(round(f.H * k)); L, z = OC.sea(cam, T, n, hulls, W_, H_, **f.seaopt)
    if k != 1.0: L = cv2.resize(np.minimum(L, 8.0), (f.W, f.H), interpolation=cv2.INTER_AREA); z = cv2.resize(z, (f.W, f.H), interpolation=cv2.INTER_NEAREST)
    return L, z


def hulls_of(f):
    """Foam round everything that stands or swims in the water."""
    o = []
    for c in MO.things(f.s.id, f.t):
        if c["k"] in ("n", "x", "xe"): v = np.linalg.norm(MO.vel(f.s.id, c["k"], f.t)[:2]); w = f.wake.get(c["k"], {}); m = dict(bow=float(stem("n" if c["k"] == "n" else "x", 0.0)), aft=23.0, hb=5.4, foam=min(1.0, .45 + .07 * v), bump=min(1.6, .12 * v), entry=14.0, wake=min(1.0, .12 * v)); m.update(w); o.append(OC.hull(c["x"], c["y"], c["a"], **m))
        elif c["k"][0] == "r": R = MO.rot(c); o += [OC.hull(*(R @ np.array([sx * 12.5, sy * 12.5, 0]) + MO.pos(c))[:2], 0.0, 2.8, 2.8, 2.8, .9, .25, 2.8, 0.0) for sx in (-1, 1) for sy in (-1, 1)]
    return o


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
        B.LIGHT.setdefault(s.set, LIGHT[s.set]); super().__init__(s, t, w, h, strict); self.li = dict(LIGHT[s.set]); self.mb = .45; self.blur = 1.0; self.hidden = set(); self.shk = 1.0; self.mbg = 0.0
        if "sun" in s.o: self.li["sun"] = nrm(s.o["sun"])
        self.seaname = MO.SEAT[s.id][0] if s.id in MO.SEAT else s.set if s.set in SEA_ else "grey"; self.seaopt = {}; self.wake = {}; self.rain = 1.0 if self.seaname in ("storm", "giant") else 0.0; self.wet = False; self.winlight = 1.6 if s.set in ('bridge',) else 1.0

    def thing(self, k): return [c for c in MO.things(self.s.id, self.t) + MO.still(self.s.id) if c["k"] == k][0]
    def on(self, k, P): return MO.world(self.thing(k), P)


def fogged(f, C, z):
    """The same mist on a ship as on the water round it."""
    if f.s.set not in SEA_: return C
    q = dict(OC.SEAS[f.seaname]); q.update(f.seaopt); R = f.cam.rays(); d = np.where(z < 1e5, z, 0) * np.linalg.norm(R, axis=-1); g = (1 - np.exp(-(d / q["far"]) ** q["fp"])).astype(f32); S = OC.sky(q["sky"])[1]; az = math.atan2(f.cam.f[1], f.cam.f[0]) / (2 * math.pi) + .5; h = S[14, int(az * S.shape[1]) % S.shape[1]]; C = C.copy(); C[..., :3] = C[..., :3] * (1 - g[..., None]) + h * C[..., 3:] * g[..., None]; return C


DRY = ("20",)


def frame(f, act):
    s, t = f.s, f.t; act(f); cam, li = f.cam, f.li; h, w = f.H, f.W; f.cards = [c for c in f.cards if (c["pos"] - cam.loc) @ cam.f > .15]
    if s.set in SEA_: L, z = ocean_pic(f, cam, hulls_of(f))
    elif s.set == "wrap": L, z = film_pic(s.id, f)
    else: L, z = keys(f.usez or s.id).frame(f.u, cam)
    L = np.ascontiguousarray(L, f32); z = np.ascontiguousarray(z, f32)
    if s.set in WINDOW:
        k = (z > 5e4).astype(f32)
        if k.max() > 0:
            Lo, zo = outside(f); k = cv2.GaussianBlur(cv2.dilate(k, np.ones((3, 3), np.uint8)), (0, 0), .7 * f.k + .3)[..., None]; L = np.ascontiguousarray(L * (1 - k) + Lo * f.winlight * k, f32); z = np.where(z > 5e4, np.maximum(zo, 60.0), z).astype(f32)
    if f.mbg > 0: a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); L = np.ascontiguousarray(fast.motion_blur(np.ascontiguousarray(np.minimum(L, 6.0), f32), np.ascontiguousarray(z, f32), a, b, f.mbg), f32)
    for fn in f.under: L, z = fn(L, z)
    P = fast.world_of(cam, z); f.masks = {}
    for c in sorted([c for c in MO.things(s.id, t) if c["k"] not in f.hidden], key=lambda c: -float(np.linalg.norm(MO.pos(c) - cam.loc))):
        q = thing_pic(f, c)
        if q is None: continue
        if s.id in DRY and c["k"] in ("n", "x", "xe"):          # no water inside the hull: the wave stands outside the rail
            kd = "n" if c["k"] == "n" else "x"; Q = (P - MO.pos(c)) @ MO.rot(c); z = np.where((np.abs(Q[..., 0]) < half(kd, Q[..., 1], 3.0) + .12) & (Q[..., 1] > -22.9), 1e6, z).astype(f32)
        C, tz = q; C = fogged(f, C, tz); a = np.clip(C[..., 3], 0, 1) * np.clip((z - tz) / .10 + .6, 0, 1); L = L * (1 - a[..., None]) + C[..., :3] * np.where(C[..., 3] > 1e-3, a / np.maximum(C[..., 3], 1e-3), 0)[..., None]; z = np.where(a > .5, np.minimum(tz, z), z).astype(f32); P = fast.world_of(cam, z); f.masks[c["k"]] = a
    f.P, f.z = P, z; st = Stage(cam, L, z); st.P = P
    for c in f.cards:
        k = Card(cam, c["painter"], c["foot"], c["pos"], hr=c["size"], flip=c["flip"], tilt=c["tilt"], lift=c["lift"], blur=c["blur"]); k.front, k.kw, k.noshadow, k.contact = c["front"], c["kw"], c.get("noshadow", False) or s.set in SEA_, c["contact"]; st.add(k)
    allc = st.cards; st.cards = [c for c in allc if not c.noshadow]
    if st.cards and li["sun"] is not None: lit = np.clip((cv2.GaussianBlur(L.max(-1), (0, 0), 2.0) - 0.05) / 0.16, 0, 1); st.shadows(li["sun"], lit, amb=li["amb"], col=li["shc"])
    elif st.cards: st.shadows(np.array([0.10, 0.16, -1.0]), None, amb=li["amb"], col=li["shc"])
    if li["refl"] > 0: st.reflect(li["refl"], 5.0 * f.k)
    st.cards = allc; L = st.L.astype(f32)
    for fn in f.lin: L = fn(L, z)
    foc = f.focus if f.focus is not None else (float(np.median([c.z for c in allc])) if allc else 8.0)
    if li["dof"] * f.dofk > 0: L = fast.dof(np.ascontiguousarray(L, f32), z, foc, li["dof"] * f.dofk * f.k, 9 * f.k)
    L = fast.bloom(np.ascontiguousarray(L, f32), 1.5, 0.09); D = fast.agx(L, li["ev"] + f.evb); g = (D @ np.array([0.30, 0.59, 0.11], f32))[..., None]; D = np.clip(g + (D - g) * li["sat"], 0, 1); D = np.clip(D + li["con"] * (D - 0.47) * 4 * D * (1 - D), 0, 1).astype(f32)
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
    if s.set == "yard": D = pollen(D, cam, zc, t, .40)
    for fn in f.front: D = fn(D, zc)
    if f.rain > 0 and s.set in SEA_: D = rainfall(D, f, zc)
    if f.mb > 0: a, b = f.camera(-0.5 / 30), f.camera(0.5 / 30); D = fast.motion_blur(np.ascontiguousarray(np.clip(D, 0, 1), f32), np.ascontiguousarray(zc, f32), a, b, f.mb)
    for fn in f.post: D = fn(D, zc)
    return np.clip(SG.vignette(D, 0.13), 0, 1)


def rainfall(D, f, z):
    """Slanting streaks at three distances."""
    h, w = D.shape[:2]; lay = np.zeros((h, w), np.uint8); k = f.k; T = f.t
    for j, (n, L_, th, sp, al) in enumerate(((150, 46, 1, 1500, 60), (90, 90, 2, 2300, 80), (26, 190, 3, 3600, 70))):
        r = np.random.default_rng(40 + j); x0, y0 = r.random(n), r.random(n); v = r.uniform(.8, 1.25, n)
        for i in range(n): y = ((y0[i] * 1.4 + T * sp * v[i] / 1920) % 1.4 - .2) * h; x = ((x0[i] * 1.3 - T * sp * v[i] * .30 / 1080 * 1.0) % 1.3 - .15) * w; l = L_ * k * v[i]; cv2.line(lay, (int(x * 8), int(y * 8)), (int((x - l * .30) * 8), int((y + l) * 8)), al, max(1, int(round(th * k * 1.2))), cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(lay.astype(f32) / 255, (0, 0), .8 * k + .2)[..., None] * f.rain; return D * (1 - a) + np.array((.86, .92, .95), f32) * a


_fp = {}


def film_pic(id, f):
    """A picture that was rendered frame by frame."""
    d = f"{T6}frames3d/{id}"; J = sorted(int(x[:-4]) for x in os.listdir(d) if x.endswith(".exr")) if os.path.isdir(d) else []
    if not J: raise FileNotFoundError(d)
    n = json.load(open(d + "/n.json")); i = min(J, key=lambda j: abs(j - f.uu() * (n - 1)))
    if (id, i) not in _fp:
        _fp.clear(); e = look.load(f"{d}/{i:03d}.exr"); _fp[id, i] = (e["rgb"].astype(f32), e["z"].astype(f32))
    L, z = _fp[id, i]; return cv2.resize(L, (f.W, f.H), interpolation=cv2.INTER_LINEAR), cv2.resize(z, (f.W, f.H), interpolation=cv2.INTER_NEAREST)
