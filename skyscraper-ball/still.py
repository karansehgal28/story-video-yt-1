"""Puts the cast into the ball room plate: still.py <plate.exr> <W> <H> <out.jpg> [caption]"""
import json, math, sys
sys.path[:0] = ["/home/claude/jet/ball", "/home/claude/jet/comp", "/home/claude/jet/art", "/home/claude/jet/shots"]
import cv2, numpy as np
import look, rig, stage as SG
from cam import Cam
from stage import Card, Stage, HR
import cast2
from ink import *

src, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
CAP = sys.argv[5] if len(sys.argv) > 5 else ""
BSEED = int(sys.argv[6]) if len(sys.argv) > 6 else 3
cam = Cam(**json.load(open("/home/claude/jet/ball/cam.json")), W=W, H=H)
k = W / 1080.0
e = look.load(src)
L, z = e["rgb"], e["z"]
if L.shape[1] != W:
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST)
L = np.maximum(L, 0)
P = SG.world(cam, z)
BC = np.array([0.0, 2.4, 5.30])
A0 = (0.10, -1.62)
TILT = 3.0


def local(name, pos, Q, hr=HR, tilt=TILT):
    """World point -> head units in a character's own (tilted) drawing space."""
    px, py, zz = cam.project(np.asarray(pos, float))
    s = hr * cam.fpx / float(zz)
    qx, qy, _ = cam.project(np.asarray(Q, float))
    dx, dy = (float(qx) - float(px)) / s, (float(qy) - float(py)) / s
    a = math.radians(-tilt)
    dx, dy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return dx, dy + rig.FOOT[name]


def chain_at(h):
    u = (h - 0.26) / (2.98 - 0.26)
    return (A0[0] + 0.02 * u, A0[1] + (BC[1] - 1.55 - A0[1]) * u, h)


cast2.party_boss()
HP, BP = (-0.84, -2.20, 0), (0.80, -1.98, 0)
jaw = local("hero", HP, chain_at(0.60))
print("jaw in hero units", jaw)
s_ = 0.98
piv = (jaw[0] - 0.52 * s_, jaw[1] + 0.05)
hp = rig.pose("hero", mouth="smirk", look=1.0, lid=0.36, lid2=0.36, browR=0.14, browA=0.25, lean=2.0, ht=2)
hf, hfoot, _ = cast2.hero_cut(hp, 0.95, piv=piv, rot=-5.0, s=s_)
bh = local("boss", BP, chain_at(1.30))
print("chain in boss units", bh)
bp = rig.pose("boss", mouth="yell", open=1.0, eyes="wide", browA=1.0, look=-1.0, looky=0.25, flush=0.9, steam=1.0, vein=1.0, t=0.32, lean=-7, ht=-4, hl=(bh[0] + 0.40, bh[1]), sl="fist", hr=(1.72, 0.10), sr="open", rr=-62, front="l")

st = Stage(cam, L, z); st.P = P


def add(fn, foot, pos, tilt=TILT, **kw):
    c = Card(cam, fn, foot, pos, tilt=tilt)
    c.kw = kw; st.add(c)
    return c


# guests at the back
g1 = rig.pose("bun", lid=0.30, look=-1, hr=(0.98, 1.02), sr="fist", plans=False)
g2 = rig.pose("beard", mouth="o", open=1.0, lid=0.0, look=-1, ht=-8, lean=-6)
g3 = rig.pose("laugher", ht=-6)
add(rig.painter("beard", g2), rig.FOOT["beard"], (-2.75, 3.0, 0), tilt=6)
add(rig.painter("bun", g1), rig.FOOT["bun"], (-0.62, 5.6, 0), tilt=5)
ch = add(hf, hfoot, HP)
cb = add(rig.painter("boss", bp), rig.FOOT["boss"], BP)

flash = np.array([0.80, -0.50, -0.42]); flash /= np.linalg.norm(flash)
st.shadows(flash, np.full(z.shape, 0.62, np.float32), amb=0.42, col=(0.62, 0.60, 0.74))
st.reflect(0.34, 5 * k)
L = st.L.astype(np.float32)

# air: a little blue haze with distance indoors, storm outside
inside = np.clip((15.0 - z) / 1.5, 0, 1)[..., None]
fg = (1 - np.exp(-0.014 * np.minimum(z, 22)))[..., None]
L = L * (1 - 0.35 * fg) + fg * np.array([0.12, 0.17, 0.32], np.float32) * 0.55
# beams from the ball: light catching the air where the mirrors throw it
bx, by, bz = cam.project(BC)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
th = np.arctan2(yy - float(by), xx - float(bx)); rr = np.hypot(yy - float(by), xx - float(bx)) / (cam.fpx * 2.75 / float(bz))
rg = np.random.default_rng(12)
beam = np.zeros((H, W), np.float32)
for _ in range(26):
    a, w, q = rg.uniform(-math.pi, math.pi), rg.uniform(0.008, 0.022), rg.uniform(0.35, 1.0)
    d = np.abs((th - a + math.pi) % (2 * math.pi) - math.pi)
    beam += q * np.exp(-(d / w) ** 2)
beam *= np.clip((rr - 1.0) / 0.10, 0, 1) * np.exp(-(rr - 1.0) * 1.1)
beam *= np.clip((z - 5.0) / 3.0, 0, 1)
L += beam[..., None] * np.array([1.0, 0.78, 0.42], np.float32) * 0.16
# lightning light in the air on the left
gl = np.exp(-(((xx / W - 0.03) / 0.30) ** 2 + ((yy / H - 0.50) / 0.20) ** 2))
L += gl[..., None] * np.array([0.32, 0.44, 0.85], np.float32) * 0.30
L = look.dof(L, z, 5.2, 1.5 * k, 5 * k)
L = look.bloom(L, 1.5, 0.11)
D = look.agx(L, 0.62)
lum = (D @ np.array([0.30, 0.59, 0.11], np.float32))[..., None]
D = np.clip(lum + (D - lum) * 1.14, 0, 1)
D = np.clip(D + 0.22 * (D - 0.46) * 4 * D * (1 - D), 0, 1).astype(np.float32)

# rain outside, falling straight while the tower leans
rain = np.zeros((H, W), np.float32)
n = 900
for _ in range(n):
    x, y, l = rg.uniform(-0.1, 1.1) * W, rg.uniform(-0.1, 1.0) * H, rg.uniform(24, 70) * k
    a = math.radians(90 + 14 + rg.normal(0, 1.2))
    cv2.line(rain, (int(x * 8), int(y * 8)), (int((x + l * math.cos(a)) * 8), int((y + l * math.sin(a)) * 8)), float(rg.uniform(0.25, 1.0)), max(1, int(round(1.3 * k))), cv2.LINE_AA, 3)
rain *= (z > 16)
D = 1 - (1 - D) * (1 - rain[..., None] * np.array([0.30, 0.36, 0.46], np.float32))

def bolt2(p, q, seed, w=5.0, rough=0.20, fork=2):
    """Midpoint-displaced lightning in screen fractions."""
    r_ = np.random.default_rng(seed)
    lay = np.zeros((H, W), np.float32)
    asp = np.array([W, H], float)

    def path(p, q, n, rg_):
        pts = [np.array(p, float) * asp, np.array(q, float) * asp]
        for _ in range(n):
            o = [pts[0]]
            for a, b in zip(pts, pts[1:]):
                d = b - a; m = (a + b) / 2 + np.array([-d[1], d[0]]) * r_.uniform(-rg_, rg_)
                o += [m, b]
            pts = o
        return pts

    def run(p, q, w, n, f):
        pts = path(p, q, n, rough)
        m = len(pts) - 1
        for i in range(m):
            cv2.line(lay, tuple(int(v * 8) for v in pts[i]), tuple(int(v * 8) for v in pts[i + 1]), 1.0, max(1, int(round(w * k * (1 - 0.55 * i / m)))), cv2.LINE_AA, 3)
        if f:
            for u in r_.uniform(0.15, 0.75, 4 if f > 1 else 2):
                i = int(u * m); L_ = np.linalg.norm(pts[-1] - pts[0]) * r_.uniform(0.22, 0.42)
                d = pts[-1] - pts[0]; th_ = math.atan2(d[1], d[0]) + r_.choice((-1, 1)) * r_.uniform(0.45, 0.85)
                run(pts[i] / asp, (pts[i] + L_ * np.array([math.cos(th_), math.sin(th_)])) / asp, w * 0.42, n - 1, f - 1)
    run(p, q, w, 5, fork)
    return lay
sky = (z > 1500).astype(np.float32)
out_ = (z > 16).astype(np.float32)
BL = bolt2((0.215, 0.33), (0.095, 0.63), BSEED, 9.0) + bolt2((1.01, 0.24), (0.90, 0.53), 6, 6.0)
BL = np.clip(BL, 0, 1)
core = cv2.GaussianBlur(BL, (0, 0), 0.8 * k) * out_
hal = (cv2.GaussianBlur(BL, (0, 0), 9 * k) * 3.2 + cv2.GaussianBlur(BL, (0, 0), 34 * k) * 5.0)
hal = np.clip(hal, 0, 1.6) * (0.25 + 0.75 * cv2.GaussianBlur(out_, (0, 0), 6 * k))
D = 1 - (1 - D) * (1 - np.clip(hal[..., None] * np.array([0.30, 0.40, 0.75], np.float32), 0, 1))
D = np.maximum(D, core[..., None] * np.array([0.94, 0.97, 1.0], np.float32))

# characters: warm room light, cold flash on the window side, gold from the ball above
for c in (ch, cb):
    c.fire = (np.array([0.62, 0.40, 0.14], np.float32), (0.10, -1.0))
D = SG.comp_cards(D, st, None, None, None, base=(1.0, 0.965, 0.93), dark=0.97, sunc=(1.0, 0.965, 0.93), rim=0.95, rimc=(0.66, 0.80, 1.0), side=-1)

# disco spots sliding over the people
rs = np.random.default_rng(5)
for c, m in ():
    x0, y0, x1, y1 = c.box
    lay = np.zeros((H, W), np.float32)
    for _ in range(m):
        x, y = rs.uniform(x0 + 90, x1 - 90), rs.uniform(y0 + 90, y1 - 90)
        r = rs.uniform(0.10, 0.17) * c.s
        cv2.ellipse(lay, (int(x), int(y)), (int(r), int(r * 1.25)), rs.uniform(-30, 30), 0, 360, 1.0, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 2.2 * k) * c.a
    D = 1 - (1 - D) * (1 - lay[..., None] * np.array([0.34, 0.27, 0.14], np.float32))

# glints on the mirrors
lumi = L.max(-1)
mask = (np.abs(np.linalg.norm(P - BC, axis=-1) - 2.77) < 0.10)
sm = cv2.GaussianBlur(np.where(mask, lumi, 0), (0, 0), 2 * k)
pk = (sm == cv2.dilate(sm, np.ones((int(70 * k) | 1,) * 2))) & (sm > 2.2)
ys, xs = np.nonzero(pk)
gl = np.zeros((H, W), np.float32)
for x, y in list(zip(xs, ys))[:9]:
    q = min(1.0, float(sm[y, x]) / 5) * rs.uniform(0.6, 1.0)
    for a, l in ((8, 74), (98, 74), (53, 30), (143, 30)):
        for sg in (-1, 1):
            t = math.radians(a)
            for u in np.linspace(0, 1, 26):
                px, py = x + sg * l * k * u * math.cos(t), y + sg * l * k * u * math.sin(t)
                cv2.circle(gl, (int(px * 8), int(py * 8)), int(max(0.6, 3.0 * k * (1 - u) ** 1.6) * 8), float(q * (1 - u) ** 1.2), -1, cv2.LINE_AA, 3)
gl = gl + 0.8 * cv2.GaussianBlur(gl, (0, 0), 7 * k)
D = 1 - (1 - D) * (1 - np.clip(gl, 0, 1)[..., None] * np.array([1.0, 0.95, 0.80], np.float32))

D = SG.vignette(D, 0.16)
im = (np.clip(D, 0, 1) * 255 + 0.5).astype(np.uint8)
if CAP:
    import captions
    rgb, a, y = captions.picture(CAP)
    F = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_CUBIC) if W != 1080 else im
    h = rgb.shape[0]
    F[y:y + h] = np.clip(F[y:y + h] * (1 - a) + rgb + 0.5, 0, 255).astype(np.uint8)
    im = F
cv2.imwrite(out, im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94])
