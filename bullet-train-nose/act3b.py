"""The train film outside the workshop: valley, station, inside the train, the cut-open mountain, the tea table and the plan."""
import math, sys
from act3 import *
from act3 import _cam
import act3 as A3, fx3 as FX
import look
from fx3 import on, img

_sp = {}


def spot(id, x, y, r=2):
    """World spot that is really there at pixel (x, y) of the 1080x1920 picture, half way through the shot (from the test picture's depth)."""
    if id not in _sp:
        s = plan.S[id]; e = look.load(f"{M.T3}pv/p{id}.exr"); h, w = e["z"].shape; _sp[id] = (e["z"], s.key_cam(0.5, int(round(w / plan.OV / 2)) * 2, int(round(h / plan.OV / 2)) * 2))
    z, c = _sp[id]; _, d = ray(id, x, y); P = _cam(id, 0.5).loc + d * 10; u, v, _ = c.project(P); h, w = z.shape; u, v = int(np.clip(float(u), r, w - r - 1)), int(np.clip(float(v), r, h - r - 1)); q = float(np.median(z[v - r:v + r + 1, u - r:u + r + 1])); return _cam(id, 0.5).loc + d * q


def stand(f, name, x, y, r, dz=0.0, **k):
    """Character whose feet are seen at pixel (x, y) with a head of r pixels (half way through the shot)."""
    id = f.s.id; P = spot(id, x, y) + [0, 0, dz]; q = sz(id, P, r); return f.card(name, P, size=q, **k), P, q


def ride(f, s=1.6, size=HR, d=1, wind=0.0, side=False, lift=0.0, foot=2.86, zf=1.6, knee=None, flip=False, muffs=0, **pose):
    """Hero on the nose of the moving train. d: where his hair blows (1 right, -1 left)."""
    t = f.t; P = on(f, s) + [0, 0, lift]; j = math.sin(t * 31) * 0.02 * (wind > 0); K = knee or ({-1: ((-1.12, 2.80), (-1.36, 3.80)), 1: ((1.12, 2.80), (1.36, 3.80))} if not side else {-1: ((-1.05, 2.72), (-1.30, 3.62)), 1: ((1.00, 2.74), (1.16, 3.66))}); pose.setdefault("t", t); p = rig.pose("hero", legfn=C.bent(K), muffs=muffs, **pose)

    def paint(a):
        if wind > 0: hairblow(a, p, t, wind, d)
        rig.hero(a, p)
    return f.draw(paint, foot, P + [0, 0, j], size=size, zf=zf, flip=flip), P


def hairblow(a, p, t, v, d=1):
    with rig.body_xf(a, p, 4.74, 2.6):
        with a.at(p["hx"], p["hy"] + 0.55, p["ht"]):
            with a.at(0, -0.55):
                for i in range(8):
                    y = -1.04 + 0.16 * i; x0 = 0.40 + 0.075 * i; L = (0.95 + 0.14 * (i % 2)) * v; q = [(d * x0, y), (d * (x0 + 0.45 * L), y - 0.06 + 0.05 * math.sin(40 * t + i)), (d * (x0 + L), y - 0.12 + 0.12 * math.sin(36 * t + 1.7 * i))]; a.line(q, 0.27, INK, taper=(0.0, 0.8)); a.line(q, 0.15, "#6b3a24", taper=(0.0, 0.8))


def plug(kind="ears", **k):
    """Hands over the ears, eyes shut: ready for a terrible noise."""
    return dict(dict(hl=(-1.12, 0.22), hr=(1.12, 0.22), sl="open", sr="open", rl=-75, rr=-105, front="lr", eyes="shut", mouth="grit", lid=0.6, browA=0.0), **k)


def binoc(a, p):
    with rig.body_xf(a, p, 4.60, 2.9):
        with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
            with a.at(-0.07, -0.57, 0, 1.06, 1.06): rig._binoc_up(a)


def popcorn(a, rot=0, side=1):
    """Striped bucket of popcorn in the hand."""
    b = poly([(-0.42, -0.55), (0.42, -0.55), (0.30, 0.42), (-0.30, 0.42)]); a.shape(b, "#ffffff", 0.055, shade="#b9b4cc", sa=0.5)
    with a.clip(b):
        for i in range(-2, 3): a.fill(poly([(i * 0.24 - 0.06, -0.6), (i * 0.24 + 0.06, -0.6), (i * 0.18 + 0.045, 0.5), (i * 0.18 - 0.045, 0.5)]), "#e2322c")
    a.ink(b, 0.05)
    for i, (x, y) in enumerate(((-0.32, -0.60), (-0.10, -0.66), (0.14, -0.62), (0.34, -0.60), (-0.20, -0.82), (0.05, -0.86), (0.24, -0.80), (0.02, -1.02))): a.shape(oval(x, y, 0.145, 0.125), "#fff3c4", 0.036, shade="#d9a93a", sa=0.6)


def paper_news(a, w=1.9, h=2.4, t=0.0, fold=0.0):
    """Front page: PINOCCHIO EXPRESS, with a drawing of the train."""
    p = rrect(-w / 2, -h / 2, w, h, 0.03); a.shape(p, "#f4efe2", 0.055, shade="#a79f8c", sa=0.45, sdx=0.05, sdy=0.05, sblur=0.10)
    with a.clip(p):
        jp(a, "ピノキオ号", 0, -h / 2 + 0.40 * w / 1.9, 0.245 * w / 1.9, "#1d1822"); en(a, "PINOCCHIO", 0, -h / 2 + 0.75 * w / 1.9, 0.265 * w / 1.9, "#c2261f"); en(a, "EXPRESS", 0, -h / 2 + 1.04 * w / 1.9, 0.22 * w / 1.9, "#1d1822")
        y = 0.18 * h; b = smooth([(-0.42 * w, y + 0.02, "c"), (-0.10 * w, y - 0.13), (0.40 * w, y - 0.30, "c"), (0.40 * w, y + 0.16, "c"), (-0.25 * w, y + 0.13)]); a.shape(b, "#2f66c8", 0.036); a.line([(-0.40 * w, y + 0.035), (0.0, y + 0.02), (0.40 * w, y - 0.02)], 0.05, "#ff8a35", taper=None)
        for i in range(6): a.line([(-0.40 * w, 0.34 * h + 0.075 * i), ((0.40 if i % 3 else 0.28) * w, 0.34 * h + 0.075 * i)], 0.022, "#8a8478", taper=None)
        a.line([(0, -h / 2), (0.01, h / 2)], 0.018, "#b3ab98", 0.8, taper=None)
    a.ink(p, 0.05)


_f = {}


def _font(kind, size):
    if (kind, size) not in _f: _f[(kind, size)] = skia.Font(skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf") if kind == "jp" else M_face(), size)
    return _f[(kind, size)]


def M_face():
    import glob
    return skia.Typeface.MakeFromFile([p for p in glob.glob("/home/claude/jet/fonts/oswald-latin-*.ttf") if "-700-" in p][0])


def _txt(a, kind, s, x, y, h, c, w=0.0):
    fo = _font(kind, 100.0); W_ = fo.measureText(s); k = h / 74.0; a.c.save(); a.c.translate(x, y); a.c.scale(k, k); p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(255 * v) for v in X.rgb(c)]))
    if w: p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(w)
    a.c.drawString(s, -W_ / 2, 0, fo, p); a.c.restore()


def jp(a, s, x, y, h, c): _txt(a, "jp", s, x, y, h, c, 5.0)
def en(a, s, x, y, h, c): _txt(a, "en", s, x, y, h, c, 1.5)


RUSH = 83.0                                                 # 300 km/h


# ------------------------------------------------------------------ 09 to 12: the fastest train in the world
@act("09")
def s09(f):
    t = f.t; hit = f.s.t0 + 0.565 * f.d; tip = moves.T("09", t)[0][1][1]; k = t - hit; P = on(f, 1.9)
    ride(f, 1.9, size=0.34, wind=0.9, d=1 if math.sin(t * 9) > 0 else -1, mouth="yell", open=0.55 + 0.25 * math.sin(t * 13), lid=0.1, lid2=0.1, browL=0.12, browR=0.12, hl=(-1.35, -0.55 + 0.1 * math.sin(t * 17)), hr=(1.35, -0.55 - 0.1 * math.sin(t * 17)), sl="open", sr="open", rl=-105, rr=-75, front="lr", gog=0.0)
    FX.banner(f, -72.0, hit)
    for sd, n in ((-1, "beard"), (1, "laugher")):
        x = sd * 3.95; b = ss(k, 0.02, 0.30); f.card(n, (x, -72.2, G(x, -72.2) + 0.05), size=0.36, tilt=sd * 78 * b, lift=0.5 * math.sin(math.pi * min(1, b)) * 0.8, eyes="wide" if n == "beard" and k > -0.2 else "drop", hr=(1.0, 0.1) if sd < 0 else None, hl=(-1.0, 0.1) if sd > 0 else None, sr="fist", sl="fist", look=0.0)
    if k > 0:
        confetti(f, (0, -72.2, 2.6), hit, 90, 6.0, up=2.0, size=0.075); FX.streaks(f, (0, -73, 2.2), (0, -34, 0), 40, 3, hit, 0.35, w=0.03, L=0.05, sp=3, box=2.4)
    f.shake = 0.5 * ss(k, 0.1, 0.6) + 0.5 * max(0, 1 - abs(k) / 0.12); f.focus = 13.5; f.dofk = 0.6; f.trs = 0.006


@act("10")
def s10(f):
    t, q = f.t, f.q; w = t * 3.1; P = dp("10", lerp(760, 470, q / f.d), lerp(560, 470, q / f.d) + 26 * math.sin(t * 4), 9.0)
    ride(f, 2.6, size=0.80, wind=0.7, d=1, mouth="yell", open=0.6 + 0.2 * math.sin(t * 13), lid=0.1, lid2=0.1, hl=(-1.35, -0.55 + 0.12 * math.sin(t * 17)), hr=(1.35, -0.55 - 0.12 * math.sin(t * 17)), sl="open", sr="open", rl=-105, rr=-75, front="lr")
    f.draw(lambda a: birdfly(a, t), 1.0, P, size=0.62, zf=5.0, noshadow=True, tilt=8 * math.sin(t * 4)); f.dofk = 0.0; f.trs = 0.012; f.mb = 0.12


def birdfly(a, t):
    C3.bird_fly(a, 0.15 + 0.85 * math.cos(2 * math.pi * 4.5 * t))


@act("11")
def s11(f):
    t = f.t; fl = 0.08 * math.sin(t * 47)
    c, P = ride(f, 4.4, size=0.36, wind=1.15, d=1, side=True, lean=-9, ht=-7 + 2 * math.sin(t * 29), mouth="grin", lid=0.12, lid2=0.10, browL=0.10, browR=0.10, hl=(-1.45, -0.45 - fl), sl="open", rl=-120, hr=(1.55, -0.35 + fl), sr="open", rr=-50 + 14 * math.sin(t * 37), front="lr", look=-0.5)
    bird(f, on(f, 2.1), 0.15, flip=True, tilt=16 + 5 * math.sin(t * 33), zf=1.0)
    f.wind = ((0, -RUSH, 0), 0.016, 240.0); wind_lines(f, 250, 1750, 26, 0.55, seed=4, speed=5200, slope=-0.42, dirn=1); f.shake = 0.35; f.focus = 5.5; f.dofk = 0.0; f.trs = 0.0


@act("12")
def s12(f):
    t, q = f.t, f.q; u = q / f.d; ride(f, 3.6, size=0.50, wind=1.0, d=1, side=True, lean=-6, ht=-10, mouth="smirk", lid=0.35, lid2=0.30, look=-0.3, looky=-0.9, hr=(1.45, -0.20 + 0.15 * math.sin(t * 17)), sr="open", rr=-60 + 20 * math.sin(t * 17), hl=(-0.95, 2.45), sl="fist", front="r")
    f.wind = ((0, -RUSH, 0), 0.010, 150.0); plane(f, u, t); wind_lines(f, 100, 1500, 16, 0.35, seed=6, speed=4300, dirn=1, slope=0.02); f.shake = 0.22; f.focus = 14; f.dofk = 0.0; f.trs = 0.004


def plane(f, u, t):
    """The airliner beside the train: rendered once, falling behind while the pilot's jaw drops."""
    global _pl
    try: _pl
    except NameError: q = np.load(M.T3 + "tex/plane.npz"); _pl = (q["C"].astype(f32), q["cab"], float(q["sc"]))
    C_, cab, sc = _pl; x = lerp(255, 760, ss(u, -0.1, 1.05)) + 8 * math.sin(t * 5); y = 470 + 12 * math.sin(t * 3.3); s = f.k / sc

    def fn(L, z):
        h, w = z.shape; Mx = np.array([[s, 0, (x - cab[0]) * f.k], [0, s, (y - cab[1]) * f.k]], f32); q = cv2.warpAffine(C_, Mx, (w, h), flags=cv2.INTER_AREA if s < 0.8 else cv2.INTER_LINEAR); a = np.clip(q[..., 3:], 0, 1); return L * (1 - a) + q[..., :3], z
    f.under.append(fn); P = dp("12", x - 18, y - 62, 12.0) + (f.cam.loc - _cam("12", 0.5).loc); k = ss(u, 0.40, 0.58); f.draw(lambda a: pilot_head(a, t, k), 0.0, P, size=0.56, zf=100.0, noshadow=True, tilt=-6 + 10 * k)


def pilot_head(a, t, k):
    """Pilot leaning out of the side window; his jaw falls down when the train goes by."""
    j = 0.95 * back(k, 0.2, 1.0); C.head(a); a.shape(smooth([(-1.08, -0.42, "c"), (-1.05, -1.02), (-0.4, -1.42), (0.5, -1.40), (1.12, -0.98), (1.10, -0.42, "c"), (0.4, -0.54), (-0.4, -0.54)]), "#24356b", 0.06, shade="#101a3c", sa=0.6); a.shape(smooth([(-1.12, -0.44, "c"), (0.0, -0.60), (1.12, -0.44, "c"), (0.7, -0.22), (0, -0.30), (-0.7, -0.22)]), "#141a2e", 0.05); a.shape(oval(0.02, -0.92, 0.20, 0.15), "#ffcf4a", 0.036)
    e = 1 + 0.45 * k
    for s in (-1, 1): g = oval(s * 0.36, 0.0, 0.21 * e, 0.24 * e); a.fill(g, "#ffffff"); a.ink(g, 0.044); a.fill(oval(s * 0.36 + 0.02, 0.10 * k, 0.085), INK)
    y1 = 0.55 + 1.15 * j; m = smooth([(-0.34, 0.42), (0.34, 0.42), (0.40, y1 - 0.15), (0.22, y1 + 0.12), (-0.22, y1 + 0.12), (-0.40, y1 - 0.15)]); a.shape(m, "#5b1626", 0.056)
    with a.clip(m): a.fill(oval(0, y1 + 0.02, 0.26, 0.22), "#ee6a6f"); a.fill(rrect(-0.30, 0.36, 0.60, 0.15, 0.04), "#ffffff")
    a.shape(smooth([(-0.46, y1 - 0.25 * j), (0, y1 + 0.26), (0.46, y1 - 0.25 * j), (0.40, y1 + 0.16), (0, y1 + 0.42), (-0.40, y1 + 0.16)]), "#fff1ea", 0.05) if j > 0.15 else None
    a.line([(-0.42, 0.34), (-0.15, 0.27), (0.0, 0.34), (0.15, 0.27), (0.42, 0.34)], 0.12, "#5a3a26", taper=(0.1, 0.1))


# ------------------------------------------------------------------ 14b: the drawn nose eats the drawn seats
@act("14b")
def s14b(f):
    f.paper = lambda f: chomp(f)
    f.mb = 0


_bp = {}


def chomp(f):
    w, h = f.W, f.H; q, t = f.q, f.t; k = f.k
    if (w, h) not in _bp: im = cv2.imread(M.T3 + "tex/blueprint.png")[..., ::-1]; z = 1.45; b = cv2.resize(im, (int(w * z), int(w * z * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA); _bp[(w, h)] = b
    b = _bp[(w, h)]; zm = lerp(1.0, 1.10, q / f.d); bite = q * 3.55; n = int(bite); ph = bite - n; jaw = abs(math.cos(math.pi * ph)) if q < 1.45 else 0.0; sh = 5 * math.exp(-10 * ph) * (n > 0) * (q < 1.5); ox, oy = (b.shape[1] - w) / 2, -40 * k; Mx = np.array([[zm, 0, -ox * zm - (zm - 1) * w / 2 + sh * math.sin(90 * t)], [0, zm, -oy * zm - (zm - 1) * h / 2 + sh * math.cos(80 * t)]], f32); D = cv2.warpAffine(b, Mx, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(f32) / 255
    sf = skia.Surface.MakeRasterN32Premul(w, h); c = sf.getCanvas(); c.clear(0); c.scale(k, k); c.translate(540, 960); c.scale(zm, zm); c.translate(-540 + sh, -960); W_ = "#f4fbff"
    from ink import Art
    pen = lambda wd, col_=W_, a=1.0: X.paint(X.rgb(col_), a, wd)

    def path(P, close=False, fill=None, wd=9):
        p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*x) for x in P[1:]]
        if close: p.close()
        if fill: c.drawPath(p, X.paint(X.rgb(fill), 1))
        c.drawPath(p, pen(wd)); return p
    # six seats in a row, eaten from the left
    ate = min(5, n + (1 if ph > 0.55 else 0)); tipx = 250 + 128 * (bite if q < 1.45 else 5.15)
    for i in range(6):
        x = 395 + 128 * i
        if i < ate: continue
        y = 1010; dy = -10 * abs(math.sin(t * 22 + i)) if i <= ate + 1 else 0
        path([(x - 34, y - 130 + dy), (x - 20, y - 150 + dy), (x + 8, y - 150 + dy), (x + 16, y - 20 + dy), (x + 74, y - 20 + dy), (x + 74, y + 18 + dy), (x - 18, y + 18 + dy)], True, "#2f6fc8", 8); path([(x + 2, y + 18 + dy), (x + 2, y + 62)], wd=8); path([(x + 58, y + 18 + dy), (x + 58, y + 62)], wd=8)
        c.drawCircle(x + 22, y - 72 + dy, 5, pen(5)); c.drawCircle(x + 44, y - 72 + dy, 5, pen(5)) if i == ate else None
    path([(60, 1074), (1030, 1074)], wd=8); path([(60, 1090), (1030, 1090)], wd=4)
    # the nose is a mouth: upper and lower jaw turn about a hinge, the rest of the train stays level behind it
    hx, hy = tipx - 330, 960; op = 24 * jaw + 1.5; BL, WH, NV = "#2a62b8", "#dfeaf8", "#17346e"; edge = lambda x: 150 * (1 - max(0.0, (x + 420) / 750) ** 3.2) ** 0.62
    for sg in (-1, 1):
        c.save(); c.translate(hx, hy); c.rotate(sg * op); P = [(-120, 0)] + [(x, sg * edge(x)) for x in np.linspace(-120, 330, 26)]; p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*x) for x in P[1:]]; p.close(); c.drawPath(p, X.paint(X.rgb(BL if sg < 0 else WH), 1))
        T = [(330 - 6, 0)]
        for i in range(9): T += [(330 - 34 * i - 20, sg * -26), (330 - 34 * (i + 1), 0)]
        q_ = skia.Path(); q_.moveTo(*T[0]); [q_.lineTo(*x) for x in T[1:]]; q_.close(); c.drawPath(q_, X.paint(X.rgb("#ffffff"), 1)); c.drawPath(q_, pen(5, NV)); c.drawPath(p, pen(9))
        if sg < 0: c.drawPath(_arc([(-60, -96), (30, -90), (110, -72)]), pen(10, "#ff9a4a"))
        c.restore()
    c.save(); c.translate(hx, hy); xs = np.linspace(-1000, 0, 20); up = 1 + 0.06 * jaw
    for sg in (-1, 1):
        p = skia.Path(); p.moveTo(-1000, 0); [p.lineTo(x, sg * edge(x) * (1 + (up - 1) * max(0.0, 1 + x / 300))) for x in xs]; p.lineTo(-8, sg * 60); p.lineTo(0, 0); p.close(); c.drawPath(p, X.paint(X.rgb(BL if sg < 0 else WH), 1)); c.drawPath(_line([(x, sg * edge(x) * (1 + (up - 1) * max(0.0, 1 + x / 300))) for x in xs]), pen(9))
    c.drawPath(_line([(-1000, 0), (0, 0)]), pen(9)); c.drawPath(_line([(-1000, -96), (-200, -98), (2, -95)]), pen(10, "#ff9a4a")); c.rotate(-op)
    ex, ey = 62, -88; c.drawCircle(ex, ey, 34, X.paint((1, 1, 1), 1)); c.drawCircle(ex, ey, 34, pen(7, NV)); c.drawCircle(ex + 12, ey + 4, 14, X.paint(X.rgb(NV), 1)); c.drawPath(_arc([(ex - 40, ey - 46), (ex, ey - 40), (ex + 40, ey - 20)]), pen(12, NV)); c.restore()
    # crumbs
    r = np.random.default_rng(n); a_ = ph / 3.55
    if n > 0 and q < 1.62:
        for i in range(16): v = r.normal(0, 1, 2) * [420, 300] + [120, -420]; x, y = tipx - 40 + v[0] * a_, 960 + v[1] * a_ + 1500 * a_ * a_; s = r.uniform(7, 17); c.save(); c.translate(x, y); c.rotate(400 * a_ + 40 * i); c.drawRect(skia.Rect.MakeXYWH(-s, -s * 0.6, 2 * s, 1.2 * s), X.paint(X.rgb("#5f9bea" if i % 2 else "#f4fbff"), max(0, 1 - 3.0 * a_))); c.restore()
    a = np.frombuffer(sf.makeImageSnapshot().tobytes(), np.uint8).reshape(h, w, 4).astype(f32) / 255; g = cv2.GaussianBlur(a[..., 3], (0, 0), 5 * k)[..., None]; D = D * (1 - 0.30 * g); return D * (1 - a[..., 3:]) + a[..., [2, 1, 0]]


def _line(P):
    p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*x) for x in P[1:]]; return p


def _arc(P):
    p = skia.Path(); p.moveTo(*P[0])
    for i in range(1, len(P) - 1): p.quadTo(*P[i], (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2)
    p.lineTo(*P[-1]); return p


# ------------------------------------------------------------------ the station
def window(f, id, quad_, faces, r=0.16):
    """Faces behind one window. quad_: its corners in pixels of the middle picture; faces: (x, y, radius) in pixels, kind, press, extra."""
    Q = [spot(id, *q) for q in quad_]; C0 = np.mean(Q, 0); hp = 60.0; z_ = sz(id, C0, hp)
    L = [f.local(0.0, C0, q, z_) for q in Q]; q0 = ray(id, 0, 0)[0]; mx, my = np.mean([q[0] for q in quad_]), np.mean([q[1] for q in quad_])

    def paint(a):
        p = smooth([(x, y, "c") for x, y in L]); cx, cy = np.mean([l[0] for l in L]), np.mean([l[1] for l in L]); p = smooth([(cx + (x - cx) * 0.96, cy + (y - cy) * 0.96) for x, y in _round(L)])
        with a.clip(p):
            a.fill(p, "#4a3a34"); a.lin(p, (0, -2), (0, 2.5), ["#e9c48a", "#8a5d42"], [0, 1])
            for (x, y, rr), kind, pr, ex in faces:
                with a.at((x - mx) / hp, (y - my) / hp, ex.get("rot", 0) + 2.5 * math.sin(7 * f.t + kind), rr / hp, rr / hp):
                    for s, (hx, hy) in ex.get("hands", ()): rig.hand(a, "open", hx, hy, -90, s, 0.95)
                    C.face(a, kind, pr, f.t, ex.get("look", 0.0), ex.get("m"))
            for i in range(2): a.fill(poly([(cx - 1.2 + 1.5 * i, -4), (cx - 0.8 + 1.5 * i, -4), (cx - 1.8 + 1.5 * i, 4), (cx - 2.2 + 1.5 * i, 4)]), "#ffffff", 0.14)
        a.ink(p, 0.075, "#2a2730")
    f.draw(paint, 0.0, C0, size=z_, zf=1.0, noshadow=True)


def _round(L, k=0.22):
    o = []
    for i in range(4):
        p, a, b = np.array(L[i]), np.array(L[i - 1]), np.array(L[(i + 1) % 4]); o += [tuple(p + (a - p) * k), tuple(p + (b - p) * k)]
    return o


@act("19")
def s19(f):
    q, t = f.q, f.t; j = 4 * math.sin(t * 9)
    window(f, "19", [(166, 868), (395, 905), (398, 1122), (166, 1150)], [((225, 960 + j, 72), 1, 1.0, dict(hands=[(-1, (-0.75, 0.95))])), ((345, 985 - j, 70), 0, 1.0, {}), ((285, 1090, 74), 4, 1.0, dict(rot=-14)), ((392, 1088, 62), 2, 0.8, {}), ((178, 1085, 60), 5, 0.6, {})])
    window(f, "19", [(470, 905), (616, 925), (618, 1095), (470, 1115)], [((512, 975 - j, 52), 3, 1.0, {}), ((590, 985 + j, 50), 1, 1.0, dict(rot=10)), ((548, 1068, 54), 2, 1.0, dict(hands=[(1, (0.9, 0.5))])), ((480, 1070, 46), 0, 0.6, {})])
    window(f, "19", [(668, 928), (790, 940), (792, 1072), (668, 1090)], [((700, 985, 42), 5, 1.0, {}), ((764, 990 + j, 40), 4, 1.0, {}), ((733, 1055, 42), 0, 1.0, dict(rot=-8))])
    c, P, z_ = stand(f, "laugher", 905, 1690, 128, ht=-6 + 4 * math.sin(t * 13), lift=0.03 * abs(math.sin(t * 10)))
    f.focus = 5.5; f.dofk = 0.4; f.lin += [white(f, gain=1.6), fill(0.9)]


def fill(a=0.8, k=0.20):
    """Fill light: lifts what lies in the deep shade of the platform roof and leaves the bright parts alone."""
    return lambda L, z: L * (1 + a * np.exp(-L.max(-1, keepdims=True) / k))


def vivid(f, sat=1.6, dark=0.82):
    """Along a train the sky mirrors in the paint and washes it out: give the moving train its colours back."""
    def fn(L, z):
        if getattr(f, "tr", None) is None: return L
        y = L.mean(-1, keepdims=True); return L + (np.maximum(0, y + (L - y) * sat) * dark - L) * f.tr[..., None]
    return fn


def white(f, a=0.75, gain=1.35):
    """White paint in the shade of the platform goes yellow from the yellow strip next to it: bring it back to a clean, light grey-white."""
    def fn(L, z):
        P = f.P; m = ((np.abs(P[..., 0]) < 1.80) & (P[..., 2] > 0.10) & (P[..., 2] < 3.95) & (z < 400)).astype(f32); r, g, b = L[..., 0], L[..., 1], L[..., 2]; q = np.maximum(r, 1e-4)
        w = m * np.clip((q - b) / q * 2.2, 0, 1) * np.clip((g / q - 0.66) / 0.14, 0, 1) * np.clip((0.9 - q) / 0.4, 0, 1); w = cv2.GaussianBlur(w, (0, 0), 1.0)[..., None]; y = (0.45 * r + 0.55 * g)[..., None] * np.array((1.02, 1.0, 0.93), f32) * gain; return L * (1 - a * w) + y * a * w
    return fn


def _inside(W=240, H=680):
    """What you see through the open door: lamp, wall with a window on the far side, blue seat, hand rail, floor (linear light)."""
    T = np.zeros((H, W, 3), f32); T[:] = (0.60, 0.46, 0.30); T *= (0.75 + 0.55 * np.exp(-((np.linspace(0, 1, H) - 0.10) / 0.30) ** 2))[:, None, None].astype(f32)
    cv2.rectangle(T, (0, int(0.86 * H)), (W, H), (0.10, 0.12, 0.20), -1); cv2.rectangle(T, (0, 0), (W, int(0.035 * H)), (3.2, 2.7, 2.0), -1)
    R_ = lambda x0, y0, x1, y1, r, c: (cv2.rectangle(T, (x0 + r, y0), (x1 - r, y1), c, -1), cv2.rectangle(T, (x0, y0 + r), (x1, y1 - r), c, -1), [cv2.circle(T, q, r, c, -1) for q in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r))])
    R_(70, 120, 196, 268, 26, (0.55, 0.53, 0.47)); R_(80, 130, 186, 258, 20, (0.55, 0.95, 1.05)); R_(80, 205, 186, 258, 18, (0.25, 0.62, 0.16))                        # window with the valley behind it
    R_(128, 318, 262, 560, 24, (0.03, 0.10, 0.42)); R_(138, 328, 262, 470, 20, (0.05, 0.20, 0.72)); R_(120, 486, 262, 560, 22, (0.05, 0.22, 0.78)); R_(136, 296, 262, 350, 18, (0.75, 0.74, 0.70)); cv2.rectangle(T, (140, 560), (W, int(0.88 * H)), (0.05, 0.05, 0.06), -1)
    cv2.line(T, (34, 60), (34, int(0.86 * H)), (0.95, 0.90, 0.80), 9); cv2.line(T, (37, 60), (37, int(0.86 * H)), (0.35, 0.33, 0.30), 3)
    return cv2.GaussianBlur(T, (0, 0), 1.6)


def door(f, quad_, k):
    """Sliding door: 1 open, 0 closed. The closed door is the photographed one, moved sideways."""
    Q = np.array([spot("20", *q) for q in quad_])

    def fn(L, z):
        if k <= 0.002: return L, z
        x, y, _ = f.cam.project(Q); q = np.stack([x, y], 1).astype(f32); u = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], f32); Hm = cv2.getPerspectiveTransform(q, u); Hi = cv2.getPerspectiveTransform(u, q); h, w = z.shape; yy, xx = np.mgrid[0:h, 0:w].astype(f32); d = Hm[2, 0] * xx + Hm[2, 1] * yy + Hm[2, 2]; U, V = ((Hm[0, 0] * xx + Hm[0, 1] * yy + Hm[0, 2]) / d).astype(f32), ((Hm[1, 0] * xx + Hm[1, 1] * yy + Hm[1, 2]) / d).astype(f32)
        m = np.clip(np.minimum(np.minimum(U, 1 - U) * 60, np.minimum(V, 1 - V) * 120), 0, 1); U2 = U + k; d2 = Hi[2, 0] * U2 + Hi[2, 1] * V + Hi[2, 2]; sx, sy = ((Hi[0, 0] * U2 + Hi[0, 1] * V + Hi[0, 2]) / d2).astype(f32), ((Hi[1, 0] * U2 + Hi[1, 1] * V + Hi[1, 2]) / d2).astype(f32); leaf = cv2.remap(np.ascontiguousarray(L, f32), sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        T = _bp.setdefault("inside", _inside()); ins = cv2.remap(T, np.clip(U, 0, 1) * (T.shape[1] - 1), np.clip(V, 0, 1) * (T.shape[0] - 1), cv2.INTER_LINEAR) * (0.36 + 0.26 * U * np.exp(-((V - 0.25) / 0.45) ** 2))[..., None]; on_ = (U2 < 1.0); edge = np.exp(-((U2 - 1.0) / 0.03) ** 2)[..., None]; o = np.where(on_[..., None], leaf, ins * (1 - 0.7 * np.exp(-np.maximum(0, U2 - 1) / 0.10))[..., None]) * (1 - 0.6 * edge); return L * (1 - m[..., None]) + o * m[..., None], z
    f.under.append(fn)


CASES = (((0.0, 0.0), 2.3, 1.25, "#c8372f", "#7a1712"), ((0.12, 1.30), 2.0, 1.05, "#2f7f86", "#144a52"), ((-0.10, 2.45), 1.75, 0.95, "#e8a52c", "#955d0b"), ((0.10, 3.48), 1.45, 0.85, "#7c5bb8", "#432b72"), ((-0.05, 4.38), 1.2, 0.75, "#5d8f3a", "#2f5318"), ((0.06, 5.15), 0.9, 0.62, "#d9688f", "#84294c"))


def tower(a, t, sway=0.0, fly=0.0):
    """Six suitcases on top of each other; local foot line at y = 0.65."""
    for i, ((x, y), w, h, c, d) in enumerate(CASES):
        k = i / 5.0; r = np.random.default_rng(i); u = max(0.0, fly - 0.03 * (5 - i)); vx, vy = r.uniform(0.1, 2.6), r.uniform(5.0, 9.5)        # away from her face
        with a.at(x + sway * k ** 1.5 * 0.9 + vx * u, -y - vy * u + 9.0 * u * u, 7 * sway * k + r.uniform(-500, 500) * u): C.suitcase(a, w, h, c, d)


@act("20")
def s20(f):
    q, t = f.q, f.t; cl = ss(q, 0.12, 0.40); door(f, [(432, 716), (634, 742), (640, 1268), (434, 1322)], 1 - cl if cl < 1 else 0.0); hit = pulse(q, 0.42, 0.06)
    P = spot("20", 700, 1605); z_ = sz("20", P, 108); w_ = 0.4 * math.sin(t * 5) + 1.2 * hit; f.draw(lambda a: C.grandma(a, t, m="smile" if q < 0.42 else "o", v=0.5, look=-0.6, shock=ss(q, 0.42, 0.55), hands={-1: (-1.35, 1.55 if q < 0.42 else 2.2)}), 4.05, P, size=z_, zf=0.6)
    P2 = spot("20", 945, 1630); f.draw(lambda a: tower(a, t, 0.35 * math.sin(t * 4.2) + 0.9 * hit), 0.65, P2, size=sz("20", P2, 92), zf=0.6); f.focus = 4.2; f.dofk = 0.5; f.lin += [white(f, gain=1.6), fill(1.3)]
    if hit > 0.1: x, y, _ = px(f, spot("20", 440, 1000)); f.front.append(rays(f, x, y, 40, 120, 9, "#ffffff", hit, 8, spin=2.4))


@act("21")
def s21(f):
    q, t = f.q, f.t; go = f.s.t0 + 0.10; b = ss(q, 0.10, 0.30) * (1 - 0.6 * ss(q, 0.85, 1.04)); P = spot("21", 520, 1640); z_ = sz("21", P, 118); f.wind = None
    f.lin += [vivid(f), fill(0.8)]
    f.draw(lambda a: C.grandma(a, t, m="o", v=0.7, look=-0.5, shock=1.0, blow=1.6 * b + 0.25 * b * math.sin(t * 40), hands={-1: (-1.25, 0.9), 1: (1.35, 1.0)}), 4.05, P, size=z_, zf=0.6)
    P2 = spot("21", 845, 1660); f.draw(lambda a: tower(a, t, 0.4 * math.sin(t * 30) * b, max(0, q - 0.22) * 0.9), 0.65, P2, size=sz("21", P2, 100), zf=2.0); FX.leaves(f, P + np.array([-1.4, 1.0, 0.8]), (1.5, 7.0, 0.8), go, 60, 5, sp=1.6, up=1.2, size=0.07, box=1.0, drag=0.8); FX.streaks(f, P + np.array([-1.2, -1.0, 1.0]), (0, 26, 0.5), 46, 8, go, 0.25, w=0.018, L=0.05, a=0.75, sp=1.2, box=1.6); f.shake = 0.55 * b; f.trs = 0.03; f.focus = 4.5; f.dofk = 0.4


@act("22a")
def s22a(f):
    q, t = f.q, f.t
    for i, (n, x, y, r, dl) in enumerate((("bun", 185, 1500, 104, 0.10), ("beard", 490, 1512, 114, 0.0), ("laugher", 820, 1530, 126, 0.18))):
        up = back(q, dl, dl + 0.24); P = spot("22a", x, y); z_ = sz("22a", P, r); fo = rig.FOOT[n]; k = dict(eyes="wide") if n != "laugher" else {}
        f.card(n, P, size=z_, ht=(3 if i % 2 else -3) + 3 * math.sin(t * 8 + i), lift=0.02 * abs(math.sin(t * 10 + i)), hl=(-1.05, 2.25 + 1.2 * (1 - up)), hr=(1.05, 2.25 + 1.2 * (1 - up)), sl="fist", sr="fist", front="lr", over=lambda a, p, up=up, i=i: _hold(a, up, i, t), **k)
    f.focus = 4.0; f.dofk = 0.5


def _hold(a, up, i, t):
    with a.at(0.0, 2.30 + 1.2 * (1 - up), (-4, 3, -2)[i] + 1.5 * math.sin(6 * t + i)): paper_news(a, 2.05, 2.3)
    for s in (-1, 1): rig.hand(a, "fist", s * 1.05, 2.25 + 1.2 * (1 - up), 0, s, 0.95)        # the body's own hands sit at the same spot


@act("22b")
def s22b(f):
    q, t = f.q, f.t
    for i, (n, x, y, r, h) in enumerate((("beard", 165, 1640, 112, (0.02, 0.18)), ("bun", 450, 1690, 114, (0.0, 0.20)), ("laugher", 760, 1740, 122, (0.0, 0.16)))):
        P = spot("22b", x, y); g = back(q, 0.05 + 0.12 * i, 0.30 + 0.12 * i); nz = 12 * math.sin(t * 11 + i)
        f.card(n, P, size=sz("22b", P, r), lift=0.04 * abs(math.sin(t * 9 + 1.3 * i)), ht=4 * math.sin(t * 11 + i), over=lambda a, p, h=h, g=g, nz=nz: _cone(a, p, h, g, nz), **({} if n == "laugher" else dict(eyes="happy", mouth="grin")))
    f.focus = 5.0; f.dofk = 0.4; f.front.append(clock_back(f))


def clock_back(f, C0=(3.6, -107.738, 4.10), h=52, m=300):
    """The station clock only has a dial on its other side: draw one on this side, too."""
    at = lambda a, r: f.cam.project(np.array(C0) + r * np.array([-math.sin(math.radians(a)), 0, math.cos(math.radians(a))]))
    def fn(D, z):
        l = X.Lay(f.cam); _, _, d = at(0, 0); k = f.cam.fpx / float(d); P = [at(a, 0.262) for a in range(0, 360, 6)]; q = skia.Path(); q.addPoly([skia.Point(float(x), float(y)) for x, y, _ in P], True); l.c.drawPath(q, X.paint(X.rgb("#f1ead8"), 0.94))
        def line(a, r0, r1, w): x0, y0, _ = at(a, r0); x1, y1, _ = at(a, r1); l.c.drawLine(float(x0), float(y0), float(x1), float(y1), X.paint(X.rgb("#2a2730"), 1, max(1.0, w * k)))
        for i in range(12): line(30 * i, 0.198 if i % 3 == 0 else 0.215, 0.240, 0.022 if i % 3 == 0 else 0.011)
        line(h, -0.02, 0.125, 0.024); line(m, -0.03, 0.190, 0.016); x, y, _ = at(0, 0); l.c.drawCircle(float(x), float(y), 0.018 * k, X.paint(X.rgb("#c4402c"), 1)); rgb, a_ = l.arr(); return X.alpha_over(D, rgb, a_)
    return fn


def _cone(a, p, h, g, nz):
    with a.at(p["hx"], p["hy"] + 0.6, p["ht"]):
        with a.at(0, -0.6): C.cone_nose(a, h[0], h[1], 1.75 * g, 0.20, -8 + 0.4 * nz)


@act("23a")
def s23a(f):
    q, t = f.q, f.t
    for i, (n, x, y, r) in enumerate((("boss", 640, 1130, 58), ("bun", 800, 1150, 56), ("laugher", 960, 1180, 66))):
        P = spot("23a", x, y); f.card(n, P, size=sz("23a", P, r), lift=0.05 * abs(math.sin(t * 10 + i)), ht=5 * math.sin(t * 12 + i), **(dict(mouth="yell", open=0.5 + 0.3 * math.sin(t * 20), eyes="happy", browA=0.0, hl=(-0.6, 2.1), hr=(1.7, 0.9), sr="point", rr=-20) if n == "boss" else dict(eyes="happy", mouth="grin") if n == "bun" else {}))
    FX.leaves(f, (-2.6, -127, 0.6), (0.5, 9.0, 0.6), f.s.t0, 40, 3, sp=1.6, up=1.0, size=0.07, box=1.5, loop=0.8); f.shake = 0.25; f.focus = 9.0; f.dofk = 0.5; f.trs = 0.014; f.front.append(tail_lights(f, moves.T("23a", t)[0][1][1] - moves.LONG))


def tail_lights(f, y0):
    """The nose we see is the back end of a train that leaves: its lamps are red. y0: its tip."""
    P = np.array([(k * (x if k < 0 else x - 0.05), y0 + s, z if k < 0 else z + 0.02) for s, x, z in ((5.35, 0.875, 2.115), (5.95, 0.928, 2.222)) for k in (-1, 1)]); W_ = (1.0, 0.45, 1.0, 0.45)        # the far pair is seen from the side
    def fn(D, z):
        x, y, d, v = X.vis(f.cam, z, P, 0.45); l = X.Lay(f.cam); on_ = [i for i in range(len(P)) if v[i] > 0.4]
        for i in on_:
            r = 0.17 * f.cam.fpx / float(d[i]); w = r * W_[i]; l.c.drawOval(skia.Rect.MakeXYWH(float(x[i]) - w, float(y[i]) - 0.72 * r, 2 * w, 1.44 * r), X.paint(X.rgb("#e81d14"), 1)); l.c.drawOval(skia.Rect.MakeXYWH(float(x[i]) - 0.5 * w, float(y[i]) - 0.36 * r, w, 0.72 * r), X.paint(X.rgb("#ff8a70"), 1))
        rgb, a_ = l.arr(); D = X.alpha_over(D, rgb, a_)
        for i in on_: D = X.screen(D, X.flash(f.cam, P[i], 0.75, (1.0, 0.10, 0.05), 0.8))
        return D
    return fn


# ------------------------------------------------------------------ inside the train
def reader(a, t, down=0.0):
    """The only passenger holds up the paper."""
    with a.at(0, 2.6 * down, 1.5 * math.sin(3 * t)): paper_news(a, 2.05, 2.35)
    for s in (-1, 1): a.shape(smooth([(s * 0.86, 0.10 + 2.6 * down), (s * 1.30, -0.05 + 2.6 * down), (s * 1.22, 0.32 + 2.6 * down), (s * 0.88, 0.42 + 2.6 * down)]), "#2f7ed8", 0.05, shade="#184a94")


@act("23b")
def s23b(f):
    q, t = f.q, f.t; P = spot("23b", 905, 1150) + np.array([0, -0.25, 0]); f.draw(lambda a: reader(a, t), 0.0, P, size=sz("23b", P, 88), zf=0.8, noshadow=True); f.focus = 4.0; f.dofk = 0.6


@act("24")
def s24(f):
    q, t = f.q, f.t; P = spot("24", 655, 1300) + np.array([-0.04, -0.12, 0]); z_ = sz("24", P, 205); dn = inn(q, 0.02, 0.16); hop = pulse(q, 0.20, 0.06)

    def seat(a):
        a.shape(rrect(-1.05, 0.92, 2.10, 0.62, 0.20), "#e2402c", 0.055, shade="#7f1710", lite="#ff9a86")
        with a.at(0, -0.10 * hop, 3 * math.sin(6 * t), 1, 1 + 0.05 * hop): C3.bird(a, t)
        a.line([(-1.0, 0.20), (-0.35, 0.46), (0.30, 0.42), (0.95, 0.98)], 0.23, INK, taper=None); a.line([(-1.0, 0.20), (-0.35, 0.46), (0.30, 0.42), (0.95, 0.98)], 0.14, "#4a5470", taper=None); a.shape(rrect(-0.16, 0.30, 0.34, 0.28, 0.05), "#ffcf4a", 0.04, shade="#a8660f")
    f.draw(seat, 1.0, P, size=z_, zf=0.8, noshadow=True)
    if dn < 1: f.draw(lambda a: reader(a, t, 1.5 * dn), 0.0, P + np.array([0, -0.12, z_ * 1.0]), size=z_ * 0.95, zf=0.9, noshadow=True)
    f.focus = 1.9; f.dofk = 0.8


# ------------------------------------------------------------------ the quiet tunnel
def hush(t): return dict(hr=(0.42, 0.72), sr="point", rr=-88, front="r", mouth="flat", br=1)


@act("25")
def s25(f):
    q, t = f.q, f.t; u = q / f.d; ride(f, 3.0, size=0.42, wind=0.8, d=1, side=True, lean=-4, mouth="smirk", lid=0.35, lid2=0.30, hl=(-0.95, 2.4), hr=(1.2, 2.2), sl="fist", sr="fist")
    sh = 1.5 * math.sin(t * 34)
    stand(f, "boss", 318, 1505, 112, dz=-0.05, **plug(ht=sh, sq=0.05, sweat=0.8)); stand(f, "bun", 128, 1445, 80, dz=-0.05, **plug(ht=-sh, look=0))
    f.focus = 9.0; f.dofk = 0.8; f.trs = 0.012


@act("26")
def s26(f):
    q, t = f.q, f.t; u = q / f.d; FX.ribbons(f, (8, 32, 58, 90, 122, 148, 172, -18, 198), amt=ss(q, 0.1, 0.45), s0=-10, s1=22, gap=0.22, speed=22, wid=0.05)
    ride(f, 2.2, size=0.33, look=0.4, looky=0.0, lid=0.25, lid2=0.2, ht=3 * math.sin(t * 2.6), hl=(-0.95, 2.45), sl="fist", **hush(t)); bird(f, on(f, 0.75), 0.13, tilt=3 * math.sin(t * 5), zf=0.8); f.focus = 9; f.dofk = 0.5; f.trs = 0.010; f.evb = 0.12


@act("27")
def s27(f):
    q, t = f.q, f.t; ride(f, 1.9, size=0.33, look=-0.6, lid=0.3, lid2=0.25, hl=(-0.95, 2.45), sl="fist", **hush(t)); bird(f, on(f, 0.6), 0.13, zf=0.8)
    x, y = -4.02, -13.5; sc = 9 * math.sin(t * 1.9); p = dict(mouth="scowl", lid=0.40, browA=1.0, look=0.0, ht=-4 + 0.4 * sc, hx=0.06 * math.sin(t * 1.9), lean=-3, hl=(-0.80, 0.34), hr=(0.66, 0.34), sl="fist", sr="fist", front="lr"); f.card("boss", (x, y, G(x, y) + 0.03), size=0.33, flip=False, zf=0.2, over=lambda a, p: binoc(a, p), **p)
    P = spot("27", 800, 1645); f.draw(lambda a: sleeper(a, t), 1.03, P, size=sz("27", P, 118), zf=0.5); f.focus = 7.0; f.dofk = 0.6; f.trs = 0.012


def sleeper(a, t, z=1.0):
    b = math.sin(t * 2.4)
    with a.at(0, 1.03, 0, 1 + 0.012 * b, 1 - 0.030 * b):
        with a.at(0, -1.03): C3.cat(a, t)
    if z:
        for i in range(3): u = (t * 0.55 + i / 3) % 1; _z(a, 0.15 + 1.75 * u + 0.08 * math.sin(6 * u), -0.80 - 1.55 * u, 0.24 + 0.34 * u, min(1, 5 * u) * min(1, 4 * (1 - u)))


def _z(a, x, y, q, al):
    with a.at(x, y, 10 * math.sin(7 * y)):
        P = [(-q / 2, -q / 2, "c"), (q / 2, -q / 2, "c"), (-q / 2, q / 2, "c"), (q / 2, q / 2, "c")]; a.line(P, 0.175, INK, al, taper=None); a.line(P, 0.085, "#ffffff", al, taper=None)


def steam(f, P, n=5, h=0.16, a=0.5, w=0.012):
    def fn(D, z):
        l = X.Lay(f.cam)
        for i in range(n):
            s = np.linspace(0, 1, 26); ph = 2.2 * i; Q = np.asarray(P, float) + np.stack([0.012 * (i - (n - 1) / 2) + 0.013 * np.sin(5 * s + ph - 3.2 * f.t) * s, 0 * s, h * (0.6 + 0.4 * math.sin(i + 1)) * s], 1); x, y, d = f.cam.project(Q); X.ribbon(l.c, np.stack([x, y], 1), w * f.cam.fpx / d * (0.5 + s), (1, 1, 1), a * np.sin(math.pi * s) ** 0.8, blend=skia.BlendMode.kSrcOver, blur=2.5 * f.k)
        rgb, m = l.arr(); return X.alpha_over(D, cv2.GaussianBlur(rgb, (0, 0), 3 * f.k), cv2.GaussianBlur(m, (0, 0), 3 * f.k))
    f.front.append(fn)


@act("28")
def s28(f):
    """The train races past the window at full speed; the old man goes on sipping, and nothing in the cup moves."""
    q, t = f.q, f.t; id = "28"

    def dark(L, z):                                                     # three specks of sky between the trunks draw the eye: close them
        k = f.k; y0, y1, x0, x1 = (int(v * k) for v in (640, 740, 690, 980)); q = L[y0:y1, x0:x1]; q[cv2.dilate((z[y0:y1, x0:x1] > 300).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = (0.004, 0.006, 0.003); return L, z

    def glass(D, z):                                                    # the pane between us and the train
        k = f.k; h, w = z.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k; s = xx + 0.62 * yy - 26 * f.u; far = cv2.GaussianBlur((z > 1.6).astype(np.float32), (0, 0), 1.0); m = 0
        for c, wd in ((330, 70), (450, 22), (905, 120), (1065, 30), (1420, 60)): m = m + np.clip((wd - np.abs(s - c)) / 3.0, 0, 1)
        a = (np.clip(m, 0, 1) * far * 0.15 * np.clip(1.25 - yy / 1500, 0, 1))[..., None]; return D * (1 - a) + a
    f.under.append(dark); f.back.append(glass)
    f.draw(lambda a: sipper(a, t), 2.2, dp(id, 850, 1385, 0.80), size=sz(id, dp(id, 850, 1385, 0.80), 196), zf=9.0, noshadow=True)
    ride(f, 3.0, size=0.42, mouth="smirk", hr=(1.4, 0.2), sr="open", rr=-80, side=True); steam(f, spot(id, 540, 1120) + [0, 0, 0.02]); f.focus = 1.35; f.dofk = 0.8; f.trs = 0.012


def cup(a):
    b = smooth([(-0.34, -0.34, "c"), (0.34, -0.34, "c"), (0.27, 0.24), (0.12, 0.36), (-0.12, 0.36), (-0.27, 0.24)]); a.shape(b, "#2fae8f", 0.055, shade="#135746", lite="#a6f2dd"); a.shape(oval(0, -0.34, 0.34, 0.09), "#dff7ee", 0.04); a.fill(oval(0, -0.33, 0.27, 0.06), "#9bbf4a")


def sipper(a, t):
    b = 0.02 * math.sin(2.2 * t); p = rig.pose("beard", t=t, eyes="happy", lid=0.9, mouth="smile", ht=-5 + 1.5 * math.sin(t * 2.2), hl=(-0.88, 1.16 + b), sl="fist", rl=-60, bl=1, front="l", pl=lambda a, rot, side: _up(a)); rig.painter("beard", p)(a)


def _up(a):
    with a.at(0.06, -0.28, 8): cup(a)


@act("29")
def s29(f):
    q, t = f.q, f.t; P = spot("29", 520, 1290); r = 235; z_ = sz("29", P, r); f.draw(lambda a: sleeper(a, t, 1.0), 1.03, P, size=z_, zf=2.2); f.focus = float(f.cam.project(P)[2]); f.dofk = 0.9; f.trs = 0.012


@act("30")
def s30(f):
    q, t = f.q, f.t; b = t * 2 * math.pi * 2.1; hop = abs(math.sin(b)); s = math.sin(b)
    stand(f, "boss", 600, 1740, 156, dz=0.02, lift=0.0, zf=4.0, eyes="happy", mouth="grin", browA=0.0, lean=11 * s, ht=-9 * s, hl=(-1.45, -0.25 - 0.9 * max(0, s)), hr=(1.45, -0.25 - 0.9 * max(0, -s)), sl="fist", sr="fist", rl=-100, rr=-80, front="lr", sq=0.08 * (1 - hop), hat=1 + 0.22 * hop, mo=1.0 * hop, legfn=C.bent({-1: ((-0.72 - 0.25 * max(0, s), 3.35 - 0.35 * max(0, s)), (-0.62 - 0.35 * max(0, s), 4.22 - 0.75 * max(0, s))), 1: ((0.72 + 0.25 * max(0, -s), 3.35 - 0.35 * max(0, -s)), (0.62 + 0.35 * max(0, -s), 4.22 - 0.75 * max(0, -s)))}, turn=(10 * max(0, s), -10 * max(0, -s))))
    confetti(f, spot("30", 600, 1740) + [0, 0, 1.2], f.s.t0 + 0.05, 70, 4.0, up=3.8, size=0.05); f.focus = 4.0; f.dofk = 0.7; f.trs = 0.010; f.lin += [white(f, gain=1.3), fill(1.0, 0.30)]


@act("31")
def s31(f):
    q, t = f.q, f.t; v = loud(t); lg = math.sin(t * 24)
    stand(f, "boss", 430, 1760, 168, dz=0.0, eyes="happy" if q > 0.55 else "drop", lid=0.3, look=0.2, mouth="yell", open=0.30 + 0.70 * v, browA=0.3, ht=-7 - 4 * v, lean=-6 + 1.0 * lg * v, hr=(1.75, 0.75 + 0.05 * lg), sr="thumb", rr=0, hl=(-0.62, 2.05), sl="open", rl=30, front="lr", hat=1 + 0.10 * v, mo=v, sq=0.015 * lg * v)
    f.focus = 4.6; f.dofk = 0.8; f.trs = 0.012


@act("32")
def s32(f):
    q, t = f.q, f.t; v = loud(t)
    stand(f, "boss", 800, 1800, 158, dz=0.0, eyes="happy", mouth="yell", browA=0.0, open=0.30 + 0.70 * v, look=-0.5, ht=-9 - 4 * v, lean=-8 - 3 * v, hl=(-1.56, 0.34), sl="open", rl=-62, hr=(0.75, 2.05), sr="fist", front="l", hat=1 + 0.10 * v, mo=v)
    n = "speed298" if q < 0.42 else "speed312" if q < 0.84 else None
    if n: a = math.radians(12); c, s_ = math.cos(a), math.sin(a); R = lambda x, y, z: np.array([-6.35 + 0.94 * (c * x - s_ * y), -17.2 + 0.94 * (s_ * x + c * y), 0.94 * z]); w, h = 0.96, 0.992; f.front.insert(0, glow_quad(f, n, R(-w, -0.15, 2.05 + h), R(w, -0.15, 2.05 + h), R(-w, -0.15, 2.05 - h), R(w, -0.15, 2.05 - h)))
    f.focus = 5.5; f.dofk = 0.5; f.trs = 0.012


def glow_quad(f, n, *K):
    g = FX.quad(f, n, *K, w=max(64, int(300 * f.k)))

    def fn(D, z): return g(D, z)
    return fn


# ------------------------------------------------------------------ why it works
def digs(f, items):
    """Little somebodies in the earth of the cut-open hill."""
    for fn, x, y, r, foot, k in items:
        P = spot(f.s.id, x, y) + [0, -0.25, 0]; f.draw(lambda a, fn=fn: fn(a), foot, P, size=sz(f.s.id, P, r), zf=1.5, noshadow=True, **k)


@act("33")
def s33(f):
    q, t = f.q, f.t; FX.ribbons(f, (-150, -125, -100, -75, -50, -25, 90), amt=0.95 * ss(q, 0.0, 0.15), s0=-9, s1=26, gap=0.20, speed=24, wid=0.085) if False else FX.ribbons(f, (90, 62, 118, 20, 160, 200, 230, 270), amt=ss(q, 0.0, 0.15), s0=-9, s1=30, gap=0.24, speed=24, wid=0.075)
    ride(f, 2.6, size=0.46, side=True, mouth="smirk", lid=0.35, lid2=0.3, look=0.8, hl=(-0.95, 2.45), sl="fist", hr=(1.5, 0.95), sr="point", rr=-10, front="r"); bird(f, on(f, 0.9), 0.20, zf=1.0)
    digs(f, [(lambda a: C.mole(a, t), 820, 610, 88, 1.0, {}), (lambda a: C.fossil(a), 420, 520, 78, 0.6, {})]); f.wind = ((-RUSH * 0.35, 0, 0), 0.012, 120.0); f.trs = 0.0


@act("34")
def s34(f):
    """The air slides past him, and so does the newspaper that laughed at him. Then the goggles come down."""
    q, t = f.q, f.t; FX.ribbons(f, (90, 66, 114, 24, 156, 196, 228, 270), amt=1.0, s0=-9, s1=30, gap=0.26, speed=22, wid=0.055); g = ss(q, 1.12, 1.24); u = (q - 0.16) / 1.10; tip = moves.T("34", t)[0][1][0]
    ride(f, 3.0, size=0.60, side=True, lid=0.45, lid2=0.40, look=lerp(0.9, -0.9, ss(u, 0.25, 0.80)), looky=-0.5 * pulse(u, 0.52, 0.18), hl=(-1.05, -0.05), hr=(1.05, -0.05), sl="open", sr="open", rl=-130, rr=-50, mouth="grin" if q > 1.10 else "smile", lean=-14 - 4 * g, ht=-6 + 5 * math.sin(t * 5), gog=0.5 + 0.5 * g if g > 0 else 0.0)
    bird(f, on(f, 1.1), 0.24, zf=1.0); f.wind = ((-RUSH * 0.35, 0, 0), 0.010, 120.0); f.trs = 0.0
    if 0 < u < 1:
        way = lambda v: (lambda s: np.array([tip - s, -0.35, on(f, max(s, 0.05))[2] + 0.75 + 2.75 * math.exp(-((s - 3.1) / 2.7) ** 2)]))(-3.6 + 12.6 * v); P, D = way(u), way(u + 0.02) - way(u - 0.02)
        f.draw(lambda a: paper_news(a, 1.9, 2.3), 0.0, P, size=0.62, zf=2.2, noshadow=True, tilt=math.degrees(math.atan2(D[2], -D[0])) * 0.9 + 9 * math.sin(t * 19))
    if g > 0: glint(f, on(f, 3.0) + np.array([-0.30, -0.6, 2.86 * 0.60 + 0.02]), 0.80, pulse(q, 1.31, 0.11), 200 * q)


@act("35")
def s35(f):
    q, t = f.q, f.t; tip = moves.T("35", t)[0][1][1]
    for i, (n, dx) in enumerate((("beard", -0.75), ("laugher", 0.75))):
        P = np.array([dx, tip - 6.2, 3.55]); f.card(n, P, size=0.36, foot=None, zf=2.5, ht=6 * math.sin(t * 14 + i), lift=0.0, contact=False, hl=(-1.4, -0.7 + 0.2 * math.sin(t * 15 + i)) if n == "beard" else None, sl="open", rl=-110, **(dict(eyes="happy", mouth="grin") if n == "beard" else {})) if False else None
    f.lin += [white(f, 0.85, gain=1.3)]; ride3(f, t); f.shake = 0.15 + 0.7 * ss(f.u, 0.4, 1.0); FX.streaks(f, (0, tip + 2, 2.0), (0, 30, 0), 30, 4, f.s.t0, 0.3, w=0.03, L=0.05, sp=4, box=3.0, a=0.5); f.focus = 20; f.dofk = 0.3; f.trs = 0.008


def ride3(f, t):
    """Two of the old engineers on the roof of their round train, sure of themselves."""
    for i, (n, th, s, fl) in enumerate((("beard", 112, 4.6, False), ("laugher", 66, 4.6, True))):
        P = on(f, s, th); f.card(n, P, size=0.40, flip=fl, contact=False, zf=2.5, ht=5 * math.sin(t * 13 + 2 * i), lift=0.04 * abs(math.sin(t * 15 + i)), **(dict(hl=(-1.35, -0.75 + 0.25 * math.sin(t * 15)), sl="fist", rl=-95, front="l", lid=0.3) if n == "beard" else {}))


# ------------------------------------------------------------------ the round train
def hot(f, q, **k): return FX.blast(f, **k)


@act("36")
def s36(f):
    q, t = f.q, f.t; tip = moves.T("36", t)[0][1][0]; k = ss(q, 0.10, 0.42); hit = 0.38
    x0, x1 = px(f, (tip - 3.2, 0, 2.9))[0] * f.k, px(f, (tip + 1.4, 0, 2.9))[0] * f.k; mask = lambda z: np.broadcast_to(np.clip((np.arange(z.shape[1], dtype=f32) - x0) / (x1 - x0), 0, 1)[None, :] ** 1.3, z.shape)
    FX.blast(f, pos=(tip - 4.9, 0.0, 2.9), rot=90.0, length=6.4 + 13 * k, front=4.2 + 11 * k, radius=2.25, spread=0.02, billow=0.70, speed=12.0, dens=1.5 * k, heat=30.0, glow=0.55, ground=-0.4, jag=0.8, amt=min(1, 1.5 * k), rmp=FX.FIRE, mask=mask)
    digs(f, [(lambda a: C.mole(a, t), 800, 610, 92, 1.0, {})]); f.wind = ((-RUSH * 0.2, 0, 0), 0.010, 60.0) if q < hit else None; f.shake = 0.9 * math.exp(-7 * max(0, q - hit)) * (q > hit) + 0.1; f.fires = [([(tip + 4, -1.0, 3.0)], (1.0, 0.45, 0.12), 34.0 * k, 2.0)]
    if q > hit: x, y, _ = px(f, np.array([tip - 0.6, -2.2, 3.0])); f.front.append(rays(f, x, y, 290, 350 + 260 * ss(q, hit, hit + 0.14), 14, "#ffffff", 0.9 * (1 - ss(q, hit + 0.04, hit + 0.24)), 12, seed=2))
    f.trs = 0.0


@act("37")
def s37(f):
    """All the squashed air runs ahead of the train."""
    q, t = f.q, f.t; u = q / f.d; tip = moves.T("37", t)[0][1][0]; hx = lerp(-2.0, 23.0, u) + 2.6 + 0.5 * math.sin(t * 9); fr = hx - tip + 0.2
    FX.blast(f, pos=(tip - 1.7, 0.0, 2.9), rot=90.0, length=fr + 5, front=fr, radius=2.30, spread=0.01, billow=0.75, speed=34.0, dens=1.7, heat=60.0, glow=0.55, ground=-0.4, jag=0.9, n=40, rmp=FX.FIRE)
    f.draw(lambda a: angry(a, t), 0.0, np.array([hx - 1.9, -1.3, 3.0]), size=1.45, zf=12.0, noshadow=True); f.fires = [([(hx, -1.0, 3.0), (hx - 6, -1.0, 3.0)], (1.0, 0.45, 0.12), 45.0, 2.0)]; f.shake = 0.55
    FX.streaks(f, (hx + 1, -1.6, 3.0), (46, 0, 0), 30, 9, f.s.t0 - 0.3, 0.22, w=0.05, L=0.03, sp=1.2, box=np.array([4, 0.4, 2.2]), a=0.8, col="#fff0c0"); f.wind = ((-60, 0, 0), 0.012, 150.0); f.trs = 0.0


def angry(a, t):
    """The squashed air has a face, and it is not happy."""
    j = 0.05 * math.sin(t * 55)
    for s in (-1, 1):
        e = smooth([(0.42 + s * 0.42, -0.42 + 0.20 * -s * 0 + j), (0.42 + s * 0.42 + 0.26, -0.18), (0.42 + s * 0.42, 0.10), (0.42 + s * 0.42 - 0.24, -0.16)]); a.fill(e, "#fff7da"); a.ink(e, 0.05, "#5a1408"); a.fill(oval(0.50 + s * 0.42, -0.12, 0.085, 0.11), "#5a1408"); a.line([(0.42 + s * 0.70, -0.62 if s > 0 else -0.52), (0.42 + s * 0.14, -0.28)], 0.13, "#5a1408", taper=(0.2, 0.0))
    m = smooth([(0.02, 0.42), (0.42, 0.30), (0.86, 0.42), (0.90, 0.86 + j), (0.44, 1.02 + j), (0.0, 0.86 + j)]); a.shape(m, "#5a1408", 0.05, )
    with a.clip(m): a.fill(poly([(0.0, 0.28), (0.95, 0.28), (0.95, 0.50), (0.80, 0.62), (0.66, 0.50), (0.52, 0.62), (0.38, 0.50), (0.24, 0.62), (0.10, 0.50)]), "#fff7da")


@act("38")
def s38(f):
    q, t = f.q, f.t; u = q / f.d; g = ss(q, 0.45, 1.5); A, B = spot("38", 95, 1560), spot("38", 330, 1440); P = lerp(A, B, min(1, u * 1.05)); z_ = sz("38", B, 118)
    f.card("boss", P, size=z_, walk=q * 1.9, face=1, eyes="happy", mouth="grin", browA=0.0, ht=5 * math.sin(q * 12), hl=(-1.05, 2.3), hr=(1.0, 2.3), sl="fist", sr="fist", look=0.6, hat=1.0)
    f.fires = [([(0, 6, 3), (0, 12, 3)], (1.0, 0.45, 0.12), 30.0 * g, 2.0)]; flick = 0.85 + 0.15 * math.sin(t * 41); f.lin.append(lambda L, z: glowhole(f, L, z, 0.34 * g * flick, far=lerp(0.30, 0.55, g))); FX.leaves(f, (0, -0.5, 1.2), (0.2, -4.5 * g, 0.5), f.s.t0 + 0.55, 34, 6, sp=1.0, up=0.8, size=0.07, box=1.6); f.shake = 0.18 * g; f.focus = 9.0; f.dofk = 0.5


def glowhole(f, L, z, a, col=(1.0, 0.36, 0.08), far=1.0):
    """Orange light growing in the black of the tunnel; far < 1: it is still small and deep inside."""
    P = f.P; ins = np.clip((P[..., 1] - 0.3) / 2.0, 0, 1) * (np.abs(P[..., 0]) < 3.6) * (P[..., 2] < 7.1); ins = cv2.GaussianBlur(ins.astype(f32), (0, 0), 1.5 * f.k); x, y, d = f.cam.project(np.array([0.0, 26.0, 3.1])); h, w = z.shape; yy, xx = np.mgrid[0:h, 0:w].astype(f32); r = far * 4.2 * f.cam.fpx / float(f.cam.project(np.array([0.0, 6.0, 3.0]))[2]); q = ((xx - float(x)) ** 2 + (yy - float(y)) ** 2) / (r * r); n = 0.75 + 0.25 * np.sin(6 * f.t + 0.02 * yy / f.k); return L + (ins * a * (0.35 + 1.9 * np.exp(-2.2 * q)) * n)[..., None] * np.array(col, f32)


@act("39")
def s39(f):
    """From above the tunnel: the next round train comes. The hero has his ear muffs on and brought popcorn."""
    q, t = f.q, f.t; tip = moves.T("39", t)[0][1][1]; H = gp("39", 285, 1400, 9.55); z_ = sz("39", H, 132); ch = abs(math.sin(t * 9))
    wv = 0.25 * math.sin(t * 15); f.draw(lambda a: C.grandma(a, t, m="smile", v=0.9, look=-0.3, hands={-1: (-1.35, 1.55), 1: (1.55, -0.55 + wv)}), 4.05, on(f, 4.6, 104), size=0.52, zf=3.0, contact=False, ht=4 * math.sin(t * 9)); f.draw(lambda a: tower(a, t, 0.5 * math.sin(t * 8)), 0.65, on(f, 5.2, 72), size=0.46, zf=3.0, contact=False)        # this one had room for grandma
    k = 0.5 + 0.5 * math.sin(t * 7); p = rig.pose("hero", t=t, muffs=1.0, legfn=C.bent({-1: ((-0.75, 3.15), (-0.62, 4.0 + 0.1 * math.sin(t * 5))), 1: ((0.75, 3.15), (0.70, 4.0 - 0.1 * math.sin(t * 5)))}), mouth="grin" if k < 0.5 else "smile", lid=0.3, lid2=0.25, look=0.9, looky=-0.2, ht=5, hl=(-0.55, 1.95), sl="fist", rl=0, hr=(lerp(0.60, 0.30, k), lerp(1.55, 0.62, k)), sr="fist", br=1, front="lr", pl=lambda a, rot, side: _corn(a)); f.draw(hero_muffs(p), 3.05, H, size=z_, zf=2.5)
    B = gp("39", 960, 1455, 9.55); f.draw(lambda a: bird_muffs(a, t), 1.0, B, size=sz("39", B, 66), zf=2.0, flip=True); f.shake = 0.10 + 0.35 * f.u; f.focus = 22.0; f.dofk = 1.3; f.trs = 0.010; f.lin += [white(f, 0.85, gain=1.15)]        # flowers close to the lens stay soft


def hero_muffs(p, cols=("#ff6a52", "#8d1420", "#ffc7b4")):
    def fn(a):
        rig.hero(a, p)
        with rig.body_xf(a, p, 4.74, 2.6):
            with a.at(p["hx"], p["hy"] + 0.55, p["ht"]):
                with a.at(0, -0.55):
                    b = smooth([(-1.10, 0.10), (-1.16, -0.75), (-0.68, -1.32), (0, -1.48), (0.68, -1.32), (1.16, -0.75), (1.10, 0.10)], closed=False); a.ink(b, 0.215, INK, bias=0); a.ink(b, 0.125, "#3a4258", bias=0); a.ink(b, 0.030, "#b9c4dc", 0.9, bias=0, taper=(0.3, 0.3))
                    for s in (-1, 1):
                        with a.at(s * 1.12, 0.12): C3.fluffy(a, 0.36, *cols)
        for sd, H, pr in ((-1, p["hl"], p["pl"]), (1, p["hr"], None)):
            if H is not None and H[1] < 1.0: rig.hand(a, "fist", H[0], H[1], -90, sd, 0.95)
    return fn


def _corn(a):
    with a.at(0.10, 0.12, 6, 0.95, 0.95): popcorn(a)


def bird_muffs(a, t):
    C3.bird(a, t); a.ink(smooth([(-0.40, -0.45), (-0.30, -0.98), (0.06, -1.12), (0.36, -0.95)], closed=False), 0.17, INK, bias=0); a.ink(smooth([(-0.40, -0.45), (-0.30, -0.98), (0.06, -1.12), (0.36, -0.95)], closed=False), 0.09, "#3a4258", bias=0)
    with a.at(-0.34, -0.40): C3.fluffy(a, 0.24, "#ffd34d", "#a3650c", "#fff3c0")


@act("40")
def s40(f):
    q, t = f.q, f.t; tip = moves.T("40", t)[0][1][1]; hit = f.s.t0 + 0.17; k = t - hit
    f.lin += [white(f, gain=1.3), fill(0.8, 0.30)]
    FX.ring(f, (0, -0.4, 3.4), (0, -1, 0), 2.6, 9.0, hit, 0.75, n=54, size=(0.5, 1.7), alpha=0.85, fwd=2.6, half=False); FX.leaves(f, (0, -0.6, 3.6), (0, -9.0, 1.0), hit, 110, 8, sp=5.5, up=2.0, size=0.12, box=2.6); FX.streaks(f, (0, -4, 2.4), (0, 46, 0), 34, 5, f.s.t0 - 0.2, 0.25, w=0.03, L=0.05, sp=2, box=2.8, a=0.7)
    if k > 0: light(f, lambda: X.flash(f.cam, (0, -0.5, 3.2), 5.0, (1.0, 0.85, 0.55), 0.8 * math.exp(-14 * k))); x, y, _ = px(f, (0, -0.4, 3.2)); FX.quakes(f, (x, y), 2, amp=14, t0=hit, speed=2600)
    if -0.2 < k: f.front.append(rays(f, 560, 980, 420, 520 + 500 * ss(k, 0, 0.12), 22, "#ffffff", 0.9 * (1 - ss(k, 0.05, 0.22)) * (k > 0), 13, seed=5))
    f.shake = 0.25 + 2.0 * math.exp(-7 * max(k, 0)) * (k > 0); f.focus = 13.0; f.dofk = 0.3; f.trs = 0.012


@act("41")
def s41(f):
    """The village knows what comes now."""
    q, t = f.q, f.t; COL = dict(beard=("#ff6a52", "#8d1420", "#ffc7b4"), bun=("#ffd34d", "#a3650c", "#fff3c0"), laugher=("#5fc3ff", "#17508c", "#d6f1ff"))
    for i, (n, x, y, r) in enumerate((("beard", 205, 1575, 124), ("bun", 520, 1560, 112), ("laugher", 850, 1640, 128))):
        on_ = 0.10 + 0.07 * i; k = pulse(q, on_ + 0.04, 0.045); P = spot("41", x, y); pose = dict(sq=0.10 * k, t=t, ht=2 * math.sin(t * 9 + i)); pose.update({} if n == "laugher" else dict(eyes="shut" if q > on_ else "drop", lid=0.7))
        if q < on_: pose.update(hl=(-1.0, -0.2), hr=(1.0, -0.2), sl="open", sr="open", front="lr")
        p = rig.pose(n, **pose); dr = (0.0 if q > on_ else -1.2 * (1 - q / on_)); f.draw((lambda a, n=n, p=p: C3.with_muffs(n, p, COL[n])(a)) if q > on_ else (lambda a, n=n, p=p, dr=dr: _muffs_above(a, n, p, COL[n], dr)), rig.FOOT[n], P, size=sz("41", P, r), zf=0.4, contact=True)
    P = spot("41", 690, 1800); z_ = sz("41", P, 120); f.draw(lambda a: C3.cat(a, t, muffs=True), 1.03, P, size=z_, zf=0.4); f.shake = 0.12; f.focus = 6.0; f.dofk = 0.6


def _muffs_above(a, n, p, cols, dr):
    rig.DRAW[n](a, p); ex, ey, k, top = C3.MF[n]
    with a.at(0, dr):
        b = smooth([(-ex - 0.10, ey), (-ex * 1.02, ey - 0.86), (-0.62, top + 0.16), (0, top), (0.62, top + 0.16), (ex * 1.02, ey - 0.86), (ex + 0.10, ey)], closed=False); a.ink(b, 0.215, INK, bias=0); a.ink(b, 0.125, "#3a4258", bias=0)
        for s in (-1, 1):
            with a.at(s * (ex + 0.12), ey + 0.06): C3.fluffy(a, 0.35 * k, *cols)


# ------------------------------------------------------------------ BOOM
@act("42")
def s42(f):
    q, t = f.q, f.t; u = q / f.d; fr = lerp(6, 44.4, u ** 1.1); FX.blast(f, pos=(0.0, 52.0, 3.0), rot=0.0, length=fr + 3, front=fr, radius=1.7, spread=0.012, billow=1.1, speed=40.0, dens=1.9, heat=22.0, glow=1.3, ground=-0.2, jag=0.9, n=44)
    y = 50.5 - fr; f.draw(lambda a: angry_front(a, t), 0.0, (0.0, y - 0.6, 3.0), size=1.05, zf=9.0, noshadow=True); FX.streaks(f, (0, y - 2, 3.0), (0, -60, 0), 44, 3, f.s.t0 - 0.3, 0.30, w=0.03, L=0.05, sp=2.5, box=np.array([2.6, 8, 2.6]), a=0.85, col="#ffe9b0"); f.shake = 0.25 + 0.9 * u ** 2; f.fires = [([(0, y, 3)], (1.0, 0.42, 0.10), 40.0, 2.0)]; f.evb = -0.10; f.focus = 20; f.dofk = 0.0


def angry_front(a, t):
    j = 0.05 * math.sin(t * 60)
    with a.at(-0.42, 0): angry(a, t)


def eager(q, t): return dict(eyes="happy", mouth="grin", browA=0.0)


@act("43")
def s43(f):
    q, t = f.q, f.t; u = q / f.d; k = back(q, 0.12, 0.50, 1.0); g = 0.16 + 0.54 * u ** 1.3; fl = 0.85 + 0.15 * math.sin(t * 37)
    P = spot("43", 400, 1740); z_ = sz("43", P, 150); f.card("boss", P, size=z_, lean=lerp(0, 17, k), ht=lerp(0, 13, k), hx=0.10 * k, eyes="happy", mouth="grin", browA=0.0, hr=(lerp(1.2, 1.62, k), lerp(2.0, 0.42, k)), sr="open", rr=-118, front="r", hl=(-0.95, 2.15), sl="fist", zf=0.4)
    f.fires = [([(0, 6, 3), (0, 14, 3)], (1.0, 0.42, 0.10), 75.0 * g * fl, 2.0)]; f.lin.append(lambda L, z: glowhole(f, L, z, 0.62 * g * fl, far=lerp(0.40, 1.0, u))); FX.leaves(f, (0.2, -0.2, 1.6), (0.1, -5.0, 0.4), f.s.t0 - 0.4, 44, 6, sp=1.0, up=0.5, size=0.06, box=1.8, loop=1.2, life=1.2); f.shake = 0.10 + 0.25 * u; f.focus = 7.0; f.dofk = 0.5


@act("44")
def s44(f):
    """His grin freezes, the light turns orange, and only now does he understand."""
    q, t = f.q, f.t; re = 0.70; k = ss(q, re, re + 0.10); g = 0.24 + 0.76 * ss(q, 0.25, 1.30); fl = 0.88 + 0.12 * math.sin(t * 43); sh = 0.03 * k * math.sin(t * 70); C0 = np.array([-0.86, -1.55, -0.02]); r = 0.345
    x, y, d = (float(v) for v in ray("44", 0, 0)[0].project(C0 + np.array([0, 0, 4.60 * r]))); P = dp("44", lerp(425, 560, k), 880, d); z_ = sz("44", P, 285); P = P - np.array([0, 0, 4.60 * z_])
    hold = dict(eyes="happy", mouth="grin", browA=0.0, hr=(1.52, 0.38), sr="open", rr=-118, front="r"); oh = dict(eyes="wide", look=0.95 if q < re + 0.38 else 0.0, mouth="worry" if q < re + 0.38 else "o", open=0.55, browA=-0.5, browL=0.16, browR=0.16, sweat=min(1, (q - re) * 3), hr=(1.30, 0.25 + 0.5 * k), sr="open", rr=-100, front="r")
    f.card("boss", P, size=z_, lean=lerp(12, 5, k), ht=lerp(11, 2, k) + 40 * sh, hx=sh, hat=1 + 0.35 * g * abs(math.sin(t * 26)) * k, mo=1.4 * g, hair=0.4 * g, **(hold if q < re else oh), zf=3.0, contact=False)
    x_, y_, _ = px(f, f.at("boss", P, (1.2, 0), hr=z_)); f.lin.append(lambda L, z: sidelight(f, L, g * fl)); f.back.append(lambda D, z: D * (1 - 0.0)); f.post.append(lambda D, z: warm(f, D, g * fl)); FX.streaks(f, P + np.array([1.2, 0.9, 2.2]), (-9, -9, 0.4), 40, 4, f.s.t0 + 0.55, 0.35, w=0.008, L=0.05, sp=1.0, box=1.0, a=0.9 * g, col="#ffe6b0"); FX.leaves(f, P + np.array([1.0, 0.8, 2.0]), (-3.5, -3.5, 0.3), f.s.t0 + 0.5, 30, 6, sp=0.8, up=0.3, size=0.035, box=0.8, loop=0.9, life=0.9); f.shake = 0.08 + 0.55 * g ** 2; f.focus = d; f.dofk = 1.0; f.evb = 0.15


def sidelight(f, L, g):
    """The dark of the tunnel starts to burn."""
    h, w = L.shape[:2]; xx = np.linspace(0, 1, w, dtype=f32)[None, :]; yy = np.linspace(0, 1, h, dtype=f32)[:, None]; m = f.P[..., 1]; ins = np.clip((m - 0.2) / 1.2, 0, 1); q = np.exp(-(((xx - 0.95) / 0.42) ** 2 + ((yy - 0.42) / 0.45) ** 2)); n = 0.8 + 0.2 * np.sin(18 * yy + 14 * f.t); return L + (ins * q * n * 1.9 * g)[..., None] * np.array((1.0, 0.34, 0.07), f32)


def warm(f, D, g):
    h, w = D.shape[:2]; xx = np.linspace(0, 1, w, dtype=f32)[None, :, None]; q = np.clip(xx * 1.25 - 0.25, 0, 1) ** 1.5 * g; return 1 - (1 - D) * (1 - q * np.array((0.50, 0.21, 0.03), f32)) - 0.06 * g * (1 - xx) * D


@act("45")
def s45(f):
    q, t = f.q, f.t; k = q; ex = 1 - math.exp(-5.5 * k); fr = 1.2 + 6.6 * ex; f.fires = [([(0, -2, 3), (0, -6, 3)], (1.0, 0.46, 0.14), 420.0 * math.exp(-2.2 * k), 2.5)]; f.lin.append(lambda L, z: glowhole(f, L, z, 1.6 * math.exp(-1.6 * k)))
    FX.blast(f, pos=(0.0, 2.2, 3.1), rot=0.0, length=fr + 2, front=fr, radius=2.2, spread=0.10, billow=1.5, speed=24.0, dens=2.0 * math.exp(-1.1 * k), heat=8.0, glow=1.0, ground=-0.6, jag=0.9, light=1.0, n=44)
    FX.ring(f, (0, -0.8, 3.2), (0, -1, 0), 2.4, 13.0, f.s.t0, 0.9, n=54, size=(0.5, 1.7), alpha=0.6, fwd=3.0, c=(1.0, 0.90, 0.74), d=(0.66, 0.48, 0.40)); FX.leaves(f, (0, -0.8, 3.8), (0, -13.0, 1.0), f.s.t0, 150, 8, sp=7.0, up=3.0, size=0.13, box=2.4, drag=1.2); spray((0, -0.6, 3.2), (0, -14.0, 5.0), f.s.t0, 90, 4, life=(0.5, 1.1), sz=(0.05, 0.16), cols=("#6b5a48", "#8f7d66", "#4a3d33"), sp=6.0)(f)
    v = min(1, q / 0.62); hx, hy = 505.0, 1010.0; X0, X1, X2 = np.array([hx, hy]), np.array([360.0, 620.0]), np.array([1010.0, 90.0]); e_ = (1 - v) ** 2 * X0 + 2 * v * (1 - v) * X1 + v * v * X2; dist = 1 / lerp(1 / 14.0, 1 / 3.4, v ** 1.5); P = dp("45", e_[0], e_[1], dist); f.draw(lambda a: boss_flying(a, t), 2.4, P, size=0.40, tilt=-40 + 470 * q, zf=6.0, noshadow=True)
    H = np.array([-2.7, 0.4, 9.42]); zh = 0.42; p = rig.pose("hero", t=t, muffs=1.0, legfn=C.bent({-1: ((-0.75, 3.15), (-0.62, 4.0)), 1: ((0.75, 3.15), (0.70, 4.0))}), mouth="grin", eyes="happy" if q > 0.3 else "drop", lid=0.3, ht=5 * math.sin(t * 9), hl=(-0.55, 1.95), sl="fist", hr=(0.45, 1.2), sr="fist", br=1, front="lr", pl=lambda a, rot, side: _corn(a)); f.draw(hero_muffs(p), 3.05, H, size=zh, zf=3.0, noshadow=True)
    light(f, lambda: X.flash(f.cam, (0, -1.0, 3.1), 7.5, (1.0, 0.80, 0.48), 1.6 * math.exp(-9 * k))); FX.quakes(f, (560, 1000), 3, amp=22, t0=f.s.t0, speed=2300, w=150); f.shake = 3.2 * math.exp(-4.5 * k) + 0.15; f.focus = 15.0; f.dofk = 0.0; f.trs = 0.0
    if k < 0.10: f.post.append(lambda D, z: 1 - (1 - D) * (1 - 0.85 * math.exp(-34 * k) * np.array((1.0, 0.93, 0.80), f32)))


@act("46")
def s46(f):
    q, t = f.q, f.t; u = q / f.d; p0, p1, p2 = np.array([765.0, 1610.0]), np.array([1000.0, 170.0]), np.array([-190.0, 640.0]); w = lambda v: (1 - v) ** 2 * p0 + 2 * v * (1 - v) * p1 + v * v * p2; D0 = lambda v: 1 / lerp(1 / 34.0, 1 / 5.2, v ** 1.2); v = min(1.0, u * 1.02); P = dp("46", *w(v), D0(v)); it = []
    for i in range(34):
        s = v - 0.022 * (i + 1)
        if s <= 0: break
        a_ = i / 34; it.append((dp("46", *w(s), D0(s) + 0.4), 0.22 + 1.05 * a_ ** 0.7 * min(2.4, D0(s) / 6), 0.95 * (1 - a_) ** 0.9, i, 50 * i))
    FX.puff(f, it, (1.0, 0.98, 0.95), (0.70, 0.72, 0.80)); f.draw(lambda a: boss_flying(a, t), 2.4, P, size=0.62, tilt=-560 * q, zf=40.0, noshadow=True); B = dp("46", 300 + 30 * math.sin(3 * t), 1235 + 18 * math.sin(4 * t), 8.0); f.draw(lambda a: birdfly(a, t), 1.0, B, size=0.42, zf=5.0, noshadow=True); f.shake = 0.12; f.dofk = 0.0
