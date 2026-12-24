import sys, json, time
sys.path.insert(0, '/home/claude/jet/comp'); sys.path.insert(0, '/home/claude/jet/art')
import cv2, numpy as np
import look, cast
from cam import Cam
from stage import *
src, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
V = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
G = dict(shaft=0.024, fog=0.0012, hw=0.85, dof=2.0, ev=0.56, wins=[2, 3, 4, 5], bloom=0.08); G.update(V)
e = look.load(src)
k = json.load(open('/home/claude/jet/comp/cast_cam.json')); k.update(W=W, H=H); cam = Cam(**k)
S = W / 2400
SUN = np.array([0.80, -0.42, -0.42]); SUN /= np.linalg.norm(SUN)
X0 = -12.0
WIN = [(-9.0 + 6.0 * q, 1.95, 2.6, 9.4) for q in range(10)]
L, z = e['rgb'], e['z']
if L.shape[1] != W:
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC); z = cv2.resize(z, (W, H), interpolation=cv2.INTER_NEAREST)
st = Stage(cam, L, z)
spots = dict(beard=(-2.02, -2.98, 0.44), bun=(-0.66, -2.98, 0.44), pilot=(2.0, -2.98, 0.44), laugher=(-1.30, -3.80, 0), boss=(1.24, -3.75, 0), hero=(0.10, -3.95, 0))
for n, (x, y, zz) in spots.items():
    fn, *_ = cast.CAST[n]
    m = cast.paint(n, 40)[1]
    st.add(Card(cam, fn, m['foot'], (x, y, zz)))
P = world(cam, z); st.P = P
lit = look.sunlit(P, SUN, X0, WIN, soft=0.10)
st.shadows(SUN, lit, amb=0.30)
st.reflect(0.26, 9 * S)
L = st.L
# haze and shafts
BW = [(WIN[i][0], G['hw'], WIN[i][2], WIN[i][3]) for i in G['wins']]
sh = look.shafts(cam, z, SUN, X0, BW, scale=0.25, n=72, maxd=42)
fog = 1 - np.exp(-G['fog'] * np.minimum(z, 60))
L = look.dof(L, z, 6.0, G['dof'] * S, 5 * S)
L = L * (1 - 0.4 * fog[..., None]) + fog[..., None] * np.array([0.30, 0.38, 0.44], np.float32) * 0.8
L = L + sh[..., None] * np.array([1.0, 0.70, 0.36], np.float32) * G['shaft']
L = look.bloom(L, 1.6, G['bloom'])
D = look.agx(L, G['ev'])
cache = {}
def hz(d):
    key = round(d, 1)
    if key not in cache:
        cache[key] = look.shafts(cam, np.full_like(z, d), SUN, X0, BW, scale=0.125, n=32) * G['shaft'] * 0.5
    return cache[key]
D = comp_cards(D, st, SUN, X0, WIN, haze=(hz, (1.0, 0.80, 0.52)))
D = motes(D, cam, z, SUN, X0, WIN, n=2600, amt=0.55)
D = vignette(D, 0.20)
cv2.imwrite(out, (np.clip(D, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
