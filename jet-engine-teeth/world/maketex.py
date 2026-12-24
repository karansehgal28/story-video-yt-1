"""Tileable surface textures made from filtered noise (no downloads)."""
import numpy as np, math, os
from PIL import Image
OUT = "/home/claude/jet/tex/"
rng = np.random.default_rng(7)

def fbm(n, beta, seed, lo=1, hi=None, aniso=(1, 1)):
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.standard_normal((n, n)))
    ky = np.fft.fftfreq(n)[:, None] * n * aniso[1]
    kx = np.fft.fftfreq(n)[None, :] * n * aniso[0]
    k = np.sqrt(kx * kx + ky * ky); k[0, 0] = 1
    a = k ** (-beta)
    a[k < lo] = 0
    if hi: a[k > hi] *= np.exp(-((k[k > hi] - hi) / (0.35 * hi)) ** 2)
    a[0, 0] = 0
    x = np.fft.ifft2(f * a).real
    x -= x.mean(); x /= x.std()
    return x

def norm01(x, s=2.2): return np.clip(0.5 + x / (2 * s), 0, 1)
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def save(name, img):
    img = np.clip(img, 0, 1)
    Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(OUT + name + ".png")

def normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * strength
    n = np.stack([-dx, -dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5

def scratches(n, count, seed, lmin, lmax, wid=1.0, ang=None):
    import skia
    r = np.random.default_rng(seed)
    s = skia.Surface(n, n); c = s.getCanvas(); c.clear(skia.ColorBLACK)
    for _ in range(count):
        x, y = r.uniform(0, n, 2); a = r.uniform(0, 2 * math.pi) if ang is None else ang + r.normal(0, 0.12)
        L = r.uniform(lmin, lmax) * n; v = r.uniform(0.15, 1.0) ** 1.6
        bend = r.normal(0, 0.12) * L
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                p = skia.Path(); p.moveTo(x + ox, y + oy)
                mx, my = x + ox + math.cos(a) * L / 2 - math.sin(a) * bend, y + oy + math.sin(a) * L / 2 + math.cos(a) * bend
                p.quadTo(mx, my, x + ox + math.cos(a) * L, y + oy + math.sin(a) * L)
                g = int(255 * v)
                c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(g, g, g, 255), Style=skia.Paint.kStroke_Style, StrokeWidth=wid * r.uniform(0.5, 1.4),
                                         BlendMode=skia.BlendMode.kPlus))
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255

N = 2048
# --- polished concrete: clouds, aggregate, stains, hairline cracks, scuffs
cloud = fbm(N, 1.7, 1); mid = fbm(N, 1.2, 2, lo=8); fine = fbm(N, 0.5, 3, lo=60)
scr = scratches(N, 420, 4, 0.02, 0.22, 1.3)
st = norm01(fbm(N, 1.9, 5, lo=2)); stain = smooth(0.62, 0.80, st) * 0.55 + smooth(0.70, 0.86, norm01(fbm(N, 1.6, 6, lo=4))) * 0.35
ridge = np.abs(fbm(N, 1.6, 8, lo=3)); crack = np.exp(-(ridge / 0.012) ** 2) * smooth(0.45, 0.8, norm01(fbm(N, 1.8, 9, lo=2)))
alb = 0.60 + 0.055 * cloud + 0.035 * mid + 0.020 * fine - 0.16 * stain - 0.22 * crack + 0.04 * scr
save("concrete_a", np.repeat(alb[..., None], 3, 2))
rough = 0.42 + 0.07 * cloud * -1 + 0.05 * mid + 0.20 * scr + 0.10 * norm01(fine) - 0.14 * stain
save("concrete_r", rough)
save("concrete_n", normal(0.35 * mid + 0.25 * fine - 3.0 * crack - 0.6 * scr, 0.10))
# --- general grunge mask (0 clean .. 1 dirty) and wear scratches
g = norm01(0.6 * fbm(N, 1.5, 11, lo=2) + 0.4 * fbm(N, 0.9, 12, lo=20))
save("grunge", smooth(0.45, 0.85, g))
drip = fbm(N, 1.3, 13, lo=2, aniso=(1, 0.10)); save("drips", smooth(0.55, 0.92, norm01(drip)))
save("scratch", np.clip(scratches(N, 900, 14, 0.01, 0.12, 1.1), 0, 1))
save("orange", normal(fbm(1024, 0.35, 15, lo=40, hi=150), 0.05))
# --- brushed metal: long streaks for roughness + faint colour
br = fbm(N, 0.45, 16, lo=2, aniso=(0.02, 1.0)); br2 = fbm(N, 0.9, 17, lo=2, aniso=(0.05, 1.0))
save("brushed", norm01(0.7 * br + 0.5 * br2))
# --- plaster / painted wall
save("plaster_n", normal(fbm(N, 1.1, 18, lo=12), 0.10))
# --- asphalt: dark aggregate with tar seams
ag = fbm(N, 0.1, 19, lo=150, hi=420); cl = fbm(N, 1.7, 20)
asp = 0.40 + 0.09 * ag + 0.06 * cl + 0.05 * fbm(N, 1.1, 21, lo=8)
save("asphalt_a", np.repeat(asp[..., None], 3, 2)); save("asphalt_n", normal(ag * 0.8, 0.22))
save("asphalt_r", 0.62 + 0.10 * norm01(cl) - 0.35 * smooth(0.60, 0.78, norm01(fbm(N, 1.9, 22, lo=2))) + 0.05 * ag)
# --- grass colour variation
save("grass_v", norm01(0.7 * fbm(N, 1.4, 23, lo=2) + 0.5 * fbm(N, 0.6, 24, lo=60)))
# --- wood planks grain (along x)
wg = fbm(N, 1.0, 25, lo=2, aniso=(0.06, 1.0)); save("wood", norm01(wg + 0.35 * fbm(N, 0.7, 26, lo=30, aniso=(0.03, 1.0))))
# --- cork
ck = norm01(0.5 * fbm(1024, 0.4, 27, lo=30, hi=160) + 0.6 * fbm(1024, 1.2, 28, lo=8)); save("cork", ck)
print(os.listdir(OUT))
