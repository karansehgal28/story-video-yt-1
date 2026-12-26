"""Painted textures for the ball room: floor, city windows, storm sky, the engineer's sign."""
import sys, math
sys.path.insert(0, "/home/claude/jet/world"); sys.path.insert(0, "/home/claude/jet/art")
import numpy as np, cv2, skia
import signs
from signs import Sheet
OUT = "/home/claude/jet/ball/tex/"
signs.OUT = OUT
r = np.random.default_rng(7)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def noise(n, base, oct_=5, seed=0, stretch=1.0):
    q = np.random.default_rng(seed)
    o = np.zeros((n, n), np.float32); a = 1.0; s = 0
    for k in range(oct_):
        g = base * 2 ** k
        t = q.random((g, max(2, int(g * stretch)))).astype(np.float32)
        t = np.pad(t, ((0, 1), (0, 1)), mode="wrap")
        o += a * cv2.resize(t, (n, n), interpolation=cv2.INTER_CUBIC); s += a; a *= 0.55
    return o / s


def floor():
    n = 3072
    S = n / 20.0                       # pixels per metre, floor is 20 m across
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - n / 2) / S, (yy - n / 2) / S
    rr, th = np.hypot(x, y), np.arctan2(y, x)
    cream, dark, teal, gold = hexc("#f0e2c4"), hexc("#15262e"), hexc("#14606a"), hexc("#d9a441")
    v = noise(n, 4, 7, 3)[..., None]
    v2 = np.abs(noise(n, 6, 6, 9) - 0.5)[..., None]
    vein = np.clip(1 - v2 * 26, 0, 1) ** 2
    im = np.empty((n, n, 3), np.float32)
    im[:] = cream
    k = 16
    ph = (th / (2 * math.pi) * k) % 1.0
    aa = lambda d, w=1.0: np.clip(d * S / w + 0.5, 0, 1)[..., None]
    arc = lambda c: (np.abs(((ph - c + 0.5) % 1.0) - 0.5)) * 2 * math.pi / k * rr
    # long sunburst rays, dark between cream
    ray = aa(0.25 * 2 * math.pi / k * rr - arc(0.5))
    im = im * (1 - ray) + dark * ray
    # inner medallion and outer rings
    for (a, b, c) in ((0, 2.35, teal), (5.9, 7.3, teal), (9.0, 12.0, dark)):
        m = aa(rr - a) * aa(b - rr)
        im = im * (1 - m) + c * m
    star = aa(0.95 + 1.15 * np.abs(((ph * 1.0) % 1.0) - 0.5) * 2 - rr)
    im = im * (1 - star) + cream * star
    m = aa(0.62 - rr); im = im * (1 - m) + dark * m
    im = im * (0.86 + 0.28 * v) * (1 - 0.22 * vein)
    # brass inlay
    g = np.zeros((n, n, 1), np.float32)
    for q in (0.62, 2.35, 5.9, 7.3, 9.0):
        g = np.maximum(g, aa(0.028 - np.abs(rr - q)))
    edge = np.minimum(np.abs(arc(0.25)), np.abs(arc(0.75)))
    g = np.maximum(g, aa(0.016 - edge) * aa(rr - 2.35) * aa(5.9 - rr))
    edge = np.minimum(np.abs(arc(0.25)), np.abs(arc(0.75)))
    g = np.maximum(g, aa(0.016 - edge) * aa(rr - 7.3) * aa(9.0 - rr))
    im = im * (1 - g) + gold * g
    cv2.imwrite(OUT + "floor.png", (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))
    cv2.imwrite(OUT + "floor_g.png", (g[..., 0] * 255).astype(np.uint8))


def city():
    """16 x 16 windows; every building shows a different piece of it."""
    c, n = 32, 32
    im = np.zeros((c * n, c * n, 3), np.float32)
    pal = [hexc(q) for q in ("#ffcf87", "#ffdca6", "#ffb45e", "#fff0cf", "#bfe2ff", "#8fd0ff")]
    for j in range(n):
        dark_floor = r.random() < 0.16
        for i in range(n):
            p = 0.10 if dark_floor else 0.52
            on = r.random() < p
            col = pal[int(r.choice(6, p=[.30, .22, .18, .14, .10, .06]))] * (r.uniform(0.35, 1.0) if on else 0.035)
            y0, x0 = j * c + 6, i * c + 6
            im[y0:y0 + 21, x0:x0 + 20] = col
            if on and r.random() < 0.5:                      # blinds, half drawn
                im[y0:y0 + int(r.integers(4, 14)), x0:x0 + 20] *= 0.45
    cv2.imwrite(OUT + "city.png", (np.clip(im, 0, 1)[..., ::-1] ** (1 / 1.6) * 255).astype(np.uint8))


def sky():
    n = 2048
    a = noise(n, 3, 7, 21, 1.6); b = noise(n, 5, 7, 5, 1.6)
    # billows: warp one noise by another
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    w = cv2.remap(noise(n, 4, 8, 40, 1.8), xx + 260 * (a - 0.5), yy + 200 * (b - 0.5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w = np.clip((w - 0.36) / 0.30, 0, 1)
    v = yy / n                                  # 0 top .. 1 horizon
    deep, mid, lite, hor = hexc("#0a1230"), hexc("#1d2f63"), hexc("#7f93cf"), hexc("#c98a6a")
    im = deep + (mid - deep) * w[..., None]
    edge = np.clip(w - cv2.GaussianBlur(w, (0, 0), 26), 0, 1)[..., None] * 3.0
    im = im + (lite - im) * np.clip(edge, 0, 1) * 0.55
    fl = np.exp(-(((xx / n - 0.30) / 0.13) ** 2 + ((v - 0.42) / 0.30) ** 2))[..., None]      # lit from inside by the lightning
    im = im + (hexc("#dfe6ff") - im) * np.clip(fl * (0.25 + 0.9 * w[..., None]), 0, 1) * 0.85
    h = np.clip((v - 0.80) / 0.20, 0, 1)[..., None] ** 2.0
    im = im * (1 - 0.55 * h) + hor * 0.55 * h                                              # city glow on the low clouds
    cv2.imwrite(OUT + "sky.png", (np.clip(im, 0, 1)[..., ::-1] * 255).astype(np.uint8))


def sign():
    W, H = 1400, 620
    S = Sheet(W, H, "#f7c62f")
    for k in range(-2, 30):
        pa = skia.Path(); x = k * 104
        pa.moveTo(x, 0); pa.lineTo(x + 52, 0); pa.lineTo(x - 8, 62); pa.lineTo(x - 60, 62); pa.close()
        S.path(pa, "#1b1720")
        pa = skia.Path()
        pa.moveTo(x, H - 62); pa.lineTo(x + 52, H - 62); pa.lineTo(x - 8, H); pa.lineTo(x - 60, H); pa.close()
        S.path(pa, "#1b1720")
    S.text("NEVER", W * 0.29, 330, 250, "#1b1720", "alfa", fit=640)
    S.text("STOP IT", W * 0.55, 522, 230, "#cf1f1f", "alfa", fit=1060)
    S.text("(whatever it does)", W * 0.76, 285, 78, "#1b1720", "mark", rot=-5, fit=520)
    for x, y in ((52, 96), (W - 52, 96), (52, H - 96), (W - 52, H - 96)):
        S.circ(x, y, 15, "#6d6a72"); S.circ(x - 3, y - 4, 6, "#dcdce4")
    S.grain(5, 2, 9); S.save("sign.png")


def banner():
    W, H = 2600, 420
    S = Sheet(W, H, "#a3183a")
    S.rect(24, 24, W - 48, H - 48, "#f5c556", stroke=10)
    S.rect(46, 46, W - 92, H - 92, "#f5c556", stroke=4)
    S.text("THE BOSS'S BIG PARTY", W / 2, 290, 240, "#fbe9c0", "alfa", fit=W - 260)
    S.grain(5, 4, 10); S.save("banner.png")


if __name__ == "__main__":
    floor(); city(); sky(); sign(); banner()
