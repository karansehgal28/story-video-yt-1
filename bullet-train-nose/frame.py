"""Finishes one frame: frame.py <shot> <plate.exr> <W> <H> <out.jpg>. Mist and distance haze, the flat 2D cast, sun shafts, colour."""
import math, sys
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/comp", "/home/claude/jet/art", "/home/claude/jet/world"]
import cv2, numpy as np
import look, rig, stage as SG
from cam import Cam
from stage import Card, Stage, HR
from ink import *
import cast3 as C3
import land
from set_valley import SHOTS, SUN, sky as make_sky

name, src, W, H, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
S = SHOTS[name]; cam = Cam(**S["cam"], W=W, H=H); k = W / 1080.0
sun = np.array(SUN, float)
e = look.load(src); L, z = e["rgb"], e["z"]
if L.shape[1] != W:
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST)
L = np.maximum(L, 0).astype(np.float32); sky = z > 1e7
zc = np.minimum(z, 60000.0)
if name == "wide":
    # this view gets its own cloud pattern: blue around Mount Fuji, clouds behind the near peaks
    im = cv2.imread(make_sky("/home/claude/jet/train/tex/sky_wide.hdr", seed=7), cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32); h, w = im.shape[:2]
    r = cam.rays(); r = r / np.linalg.norm(r, axis=-1, keepdims=True)
    q = cv2.remap(im, ((np.arctan2(r[..., 0], r[..., 1]) / (2 * math.pi) + 0.5) * w - 0.5).astype(np.float32), ((0.5 - np.arcsin(r[..., 2]) / math.pi) * h - 0.5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    g = q.mean(-1, keepdims=True); q = np.maximum(g + (q - g) * 1.45, 0) * 1.12
    L = np.where(sky[..., None], q, L).astype(np.float32)
P = SG.world(cam, zc); st = Stage(cam, L, z); st.P = P
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H
G = lambda x, y: float(land.height(x, y))
c3 = lambda h: np.array(h, np.float32)


def add(fn, foot, pos, **kw):
    fr = kw.pop("front", 0.25)
    c = Card(cam, fn, foot, pos, **{q: kw.pop(q) for q in ("hr", "flip", "tilt", "lift", "blur") if q in kw}); c.kw = kw; c.front = fr; st.add(c); return c


def noise(fx, fy, seed, oct=5):
    """Soft cloud noise over the picture, 0..1, made small and enlarged."""
    r = np.random.default_rng(seed); h, w = H // 4, W // 4; n = np.zeros((h, w), np.float32); a = t = 1.0; t = 0
    for o in range(oct):
        g = r.random((max(2, int(fy * 2 ** o)) + 3, max(2, int(fx * 2 ** o)) + 3)).astype(np.float32)
        n += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= 0.55
    n = cv2.resize(n / t, (W, H), interpolation=cv2.INTER_CUBIC); lo, hi = np.percentile(n[::8, ::8], (3, 97)); return np.clip((n - lo) / (hi - lo), 0, 1)


# ------------------------------------------------------------------ the cast
def lookout(p):
    """Boss staring through binoculars, in the wrong direction."""
    def f(a):
        rig.boss(a, p)
        with rig.body_xf(a, p, 4.60, 2.9):
            with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
                with a.at(-0.07, -0.57, 0, 1.06, 1.06):
                    rig._binoc_up(a)
    return f


cards = {}
if name == "nose":
    x, y = -13.75, -29.0
    cards["hero"] = add(rig.painter("hero", rig.pose("hero", mouth="grin", look=1.0, lid=0.34, lid2=0.34, browR=0.16, lean=-2, ht=3, hr=(2.18, 0.72), sr="open", rr=-58)), rig.FOOT["hero"], (x, y, G(x, y) + 0.10), hr=0.31, front=0.16)
    cards["bird"] = add(lambda a: C3.bird(a), 1.0, (x + 0.03, y + 0.02, G(x, y) + 0.10 + 0.31 * 6.02), hr=0.150, front=0.3)
elif name == "exit":
    x, y = -4.02, -13.5
    p = rig.pose("boss", mouth="scowl", lid=0.40, browA=1.0, look=0.0, ht=-4, lean=-3, hl=(-0.80, 0.34), hr=(0.66, 0.34), sl="fist", sr="fist", front="lr")
    cards["boss"] = add(lookout(p), rig.FOOT["boss"], (x, y, G(x, y) + 0.03), hr=0.31, front=0.2)
    x, y = -3.62, -17.7
    def sleeper(a):
        C3.cat(a); C3.zzz(a, 0.30, -0.95, 1.15)
    cards["cat"] = add(sleeper, 1.03, (x, y, G(x, y) + 0.07), hr=0.225, front=0.5)
    cards["bird"] = add(lambda a: C3.bird(a), 1.0, (0.0, -12.30, 1.70), hr=0.185, front=0.6)
elif name == "ear":
    p = rig.pose("boss", mouth="grin", lid=0.55, browA=0.0, look=1.0, lean=22, ht=6, hr=(1.55, 0.02), sr="open", rr=-88, hl=(-0.95, 2.30), sl="fist", front="r")
    cards["boss"] = add(rig.painter("boss", p), rig.FOOT["boss"], (-1.38, -1.7, -0.22), hr=0.345, front=0.3)
    cards["bun"] = add(C3.with_muffs("bun", rig.pose("bun", lid=0.42, look=0.9, plans=False), ("#ffd34d", "#a3650c", "#fff3c0")), rig.FOOT["bun"], (-2.08, -4.7, -0.30), hr=0.285, front=0.4)
    cards["beard"] = add(C3.with_muffs("beard", rig.pose("beard", lid=0.44, look=-0.9)), rig.FOOT["beard"], (1.36, -3.5, -0.24), hr=0.315, front=0.4)
    cards["cat"] = add(lambda a: C3.cat(a, muffs=True), 1.03, (-1.66, -6.0, -0.26), hr=0.200, front=0.5)
elif name == "wide":
    f, r_, u_ = cam.f, cam.r, cam.u; q = cam.loc + 9.0 * f + 9.0 * ((0.795 - 0.5) * W / cam.fpx * r_ - (0.765 - 0.5) * H / cam.fpx * u_)
    cards["bird"] = add(lambda a: C3.bird_fly(a), 0.0, q, hr=0.36, flip=True, tilt=-24, front=2.0)

lum = L.max(-1)
lit = np.clip((cv2.GaussianBlur(lum, (0, 0), 2.0) - 0.05) / 0.16, 0, 1)
if cards and name != "wide":
    st.shadows(sun, lit, amb=0.27, col=(0.50, 0.58, 0.66))
L = st.L.astype(np.float32)

# ------------------------------------------------------------------ air
warm, cool = c3((1.00, 0.93, 0.80)), c3((0.60, 0.76, 0.94))
# outlines against the open sky take the depth of the nearest neighbour, all others their own depth
k3 = np.ones((3, 3), np.uint8)
zo = zc if name == "wide" else cv2.morphologyEx(zc, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))        # thin gaps between stones count as near
zh = np.where(cv2.dilate((zo > 5.9e4).astype(np.uint8), k3) > 0, cv2.erode(zo, k3), zo); sky = zh > 5.9e4
T, A = np.ones((H, W, 1), np.float32), np.zeros((H, W, 3), np.float32)      # what is left of the view, and the light of the mist


def veil(q, col):
    global T, A
    T = T * (1 - q); A = A * (1 - q) + col * q


R = cam.rays(); rn = np.linalg.norm(R, axis=-1); d = zh * rn
hole = np.clip((P[..., 1] - 0.95) / 1.2, 0, 1) * (np.abs(P[..., 0]) < 3.6) * (P[..., 2] < 7.1) * (zc < 200)
cs = np.clip((R @ (-sun).astype(np.float32)) / rn, -1, 1)
tint = (cool + (warm - cool) * np.clip(0.35 + 0.75 * cs, 0, 1)[..., None])
D1 = dict(wide=2300.0, nose=520.0, exit=420.0, ear=340.0)[name]
f1 = 1 - np.exp(-np.maximum(0, d - (60 if name == "wide" else 9)) / D1)
f1 = np.where(sky, 0, np.minimum(f1, np.where(d > 5000, 0.58, 0.80) if name == "wide" else 0.55)) * (1 - 0.94 * hole)
f1 = f1[..., None]
amp = dict(wide=0.80, nose=0.72, exit=0.60, ear=0.42)[name]
veil(f1, tint * amp)
if name == "wide":
    # mist lying in the valley and between the ranges, in banks at different distances
    el = np.degrees(np.arcsin(np.clip(R[..., 2] / rn, -1, 1)))
    for D_, e0, e1, wd_, a_, sd in ((9000, 3.1, 0.9, 2.3, 0.80, 1), (2050, 3.6, 0.8, 2.2, 0.85, 2), (1080, 2.0, 0.6, 1.9, 0.80, 3), (560, -0.6, 0.8, 1.7, 0.80, 4), (270, -2.9, 1.0, 1.25, 0.62, 5)):
        n = noise(3.0, 13, 40 + sd); lift = (noise(2.2, 2, 60 + sd, 3) - 0.5) * 2.6
        b = np.exp(-(((el - e0 - lift) / np.where(el > e0 + lift, wd_ * 0.85, wd_ * 1.5)) ** 2)) * np.clip(0.16 + 1.25 * n, 0, 1) ** 1.3
        m = np.clip((d - D_) / (0.10 * D_), 0, 1); q = np.clip(a_ * b, 0, 0.92) * m
        q = (q * (~sky if D_ < 5000 else np.where(el < e0 + 1.5, 1, 0)))[..., None]
        veil(q, c3((1.0, 0.965, 0.91)) * 0.92)
else:
    hz = np.exp(-np.maximum(0, P[..., 2] - 4) / 14.0) * np.clip((d - 26) / 60, 0, 1) * (0.25 + 0.9 * noise(3, 9, 12))
    q = (np.where(sky, 0, hz) * 0.30 * (1 - hole))[..., None]; veil(q, c3((1.0, 0.96, 0.86)) * 0.80)
# soften the mist along outlines, so treetops keep clean edges in front of the hazy hills
rim = (cv2.dilate(zh, k3) > 1.12 * cv2.erode(zh, k3))[..., None]
T = np.where(rim, cv2.GaussianBlur(T, (0, 0), 0.8).reshape(H, W, 1), T); A = np.where(rim, cv2.GaussianBlur(A, (0, 0), 0.8), A)
L = (L * T + A).astype(np.float32)

# sun shafts slanting through the trees
if name in ("nose", "exit", "ear"):
    ang = math.radians(dict(nose=34, exit=38, ear=42)[name]); h, w = H // 4, W // 4
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32); t = (xs * math.sin(ang) - ys * math.cos(ang)) / w * 1.0 + 3
    r = np.random.default_rng(7); g = r.random(400).astype(np.float32); g = np.convolve(g, np.hanning(7) / np.hanning(7).sum(), "same"); g2 = np.convolve(r.random(400), np.hanning(25) / np.hanning(25).sum(), "same")
    s = np.interp(t.ravel() * 62, np.arange(400), g).reshape(h, w) * 0.6 + np.interp(t.ravel() * 22, np.arange(400), g2).reshape(h, w) * 0.9
    s = np.clip((s - 0.76) / 0.34, 0, 1).astype(np.float32); s = cv2.GaussianBlur(s, (0, 0), 2.2 * k)
    fall = np.clip(1.15 - 1.25 * ys / h - 0.45 * xs / w, 0, 1); dep = cv2.resize(np.clip((np.minimum(d, 200) - 14) / 34, 0, 1).astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    s = cv2.resize(s * fall * cv2.GaussianBlur(dep, (0, 0), 1.0), (W, H), interpolation=cv2.INTER_LINEAR)
    s = s * np.where(sky, 0.22, 1) * (1 - 0.9 * hole)
    L += s[..., None] * (c3((1.0, 0.90, 0.46)) * dict(nose=0.11, exit=0.085, ear=0.07)[name] + L * 0.70)

if name == "ear":
    # squeezed air racing toward the mouth: an orange glow deep in the tunnel and its light on the walls
    px, py, pz = cam.project(np.array([0.0, 60.0, 2.6])); tun = np.clip((P[..., 1] - 0.9) / 1.0, 0, 1) * (np.abs(P[..., 0]) < 3.5) * (P[..., 2] < 7.0)
    rr = np.hypot((xx - float(px)) / (150 * k), (yy - float(py)) / (170 * k))
    th = np.arctan2(yy - float(py), xx - float(px))
    r_ = np.random.default_rng(3); ph, fq, am = r_.uniform(0, 6.28, 9), r_.integers(5, 34, 9), r_.uniform(0.3, 1, 9)
    ray = sum(a_ * np.sin(f_ * th + p_ + 1.6 * np.log(rr + 0.2)) for a_, f_, p_ in zip(am, fq, ph)) / 3.2
    gl = np.exp(-rr * 1.9) * 1.5 + np.exp(-(rr / 0.30) ** 2) * 4.0 + np.clip(ray, 0, 1) * np.exp(-rr * 0.95) * 0.42
    L += (gl * tun)[..., None] * c3((1.0, 0.40, 0.07))
    out_ = np.clip(1 - np.abs(P[..., 1] + 0.2) / 2.2, 0, 1) * np.clip(1.25 - np.hypot(P[..., 0], P[..., 2] - 2.4) / 5.4, 0, 1)
    L += (L * 0.55 * out_[..., None] + 0.020 * out_[..., None]) * c3((1.0, 0.42, 0.10)) * 1.2

foc, stg = dict(wide=(300, 0.0), nose=(9, 1.0), exit=(9.0, 1.4), ear=(8.0, 1.1))[name]
L = look.dof(L, zc, foc, stg * k, 4.5 * k)
L = look.bloom(L, 1.25, 0.12)
D = look.agx(L, dict(wide=0.10, nose=0.18, exit=0.22, ear=0.42)[name])
g = (D @ c3((0.30, 0.59, 0.11)))[..., None]
D = np.clip(g + (D - g) * 1.20, 0, 1); D = np.clip(D + 0.20 * (D - 0.47) * 4 * D * (1 - D), 0, 1)
D = np.clip(D * c3((1.015, 1.0, 0.975)), 0, 1).astype(np.float32)

if cards:
    # soft contact shade where people and the cat touch the ground
    for q, c in cards.items():
        if q == "bird":
            continue
        hw, am = (1.62, 0.62) if q == "cat" else (0.86, 0.50)
        x0 = c.px + (0.02 if q != "cat" else -0.05) * c.s
        D *= (1 - am * np.exp(-1.15 * (((xx - x0) / (hw * c.s)) ** 2 + ((yy - c.py - 0.02 * c.s) / (0.17 * hw * c.s)) ** 2) ** 1.25))[..., None]
    if name == "ear":
        cards["boss"].fire = (c3((0.62, 0.27, 0.05)), (0.9, -0.1))
    D = SG.comp_cards(D, st, None, None, None, base=(1.0, 0.985, 0.955), dark=0.97, sunc=(1.03, 1.0, 0.94), rim=0.85, rimc=(1.0, 0.92, 0.68), side=-1)

# pollen and seeds drifting in the light
r = np.random.default_rng(9); lay = np.zeros((H, W), np.float32)
for _ in range(dict(wide=0, nose=130, exit=110, ear=90)[name]):
    x, y, q = r.uniform(0, W), r.uniform(0, H * 0.92), r.random()
    cv2.circle(lay, (int(x * 8), int(y * 8)), int((0.9 + 2.1 * q ** 3) * k * 8), float(0.25 + 0.55 * r.random()), -1, cv2.LINE_AA, 3)
lay = cv2.GaussianBlur(lay, (0, 0), 0.8 * k) + 0.6 * cv2.GaussianBlur(lay, (0, 0), 3.5 * k)
D = 1 - (1 - D) * (1 - np.clip(lay, 0, 1)[..., None] * c3((0.60, 0.54, 0.34)))
D = SG.vignette(D, 0.14)
im = (np.clip(D, 0, 1) * 255 + 0.5).astype(np.uint8)
cv2.imwrite(out, im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
print(name, "ok", {q: (round(c.px), round(c.py), round(c.s)) for q, c in cards.items()})
