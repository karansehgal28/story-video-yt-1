"""Line-up of the whole cast on a plain warm backdrop."""
import numpy as np, sys
from PIL import Image, ImageFilter
import cast
S = 150
W, H = 3200, 1560
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.hypot((xx - W / 2) / W, (yy - H * 0.45) / H)
t = np.clip(d / 0.75, 0, 1)[..., None]
bg = (1 - t) * np.array([255, 205, 120], np.float32) + t * np.array([232, 122, 62], np.float32)
fl = np.clip((yy - H * 0.80) / (H * 0.2), 0, 1)[..., None]
bg = np.where(yy[..., None] > H * 0.80, bg * (0.80 - 0.10 * fl), bg)
img = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
xs = dict(beard=300, bun=760, laugher=1190, hero=1660, boss=2115, pilot=2480)
xs = dict(beard=330, bun=830, laugher=1300, hero=1850, boss=2335, pilot=2830)
base = H - 165
for n in ("beard", "bun", "laugher", "pilot", "boss", "hero"):
    a, m = cast.paint(n, S)
    im = Image.fromarray(a.rgba().copy(), "RGBA")
    x = int(xs[n] - m["ox"] * S); y = int(base - (m["oy"] + m["foot"]) * S)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(sh).ellipse([xs[n] - 160, base - 26, xs[n] + 200, base + 34], fill=(70, 20, 10, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    cx = max(0, -x)
    img.alpha_composite(im.crop((cx, 0, min(im.width, W - x), im.height)), (x + cx, y))
img.convert("RGB").save(sys.argv[1], quality=93)
