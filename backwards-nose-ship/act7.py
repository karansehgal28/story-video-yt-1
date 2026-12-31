"""What everybody does in the ship film, pictures 01 to 13 (shipyard, rig, harbour). The sea, the bridge and the end are in act7b.py."""
from kit7 import *
ACT = {}


def act(*ids):
    def d(fn):
        for i in ids: ACT[i] = fn
        return fn
    return d


def bird(f, pos, hr=.14, flip=False, tilt=0.0, zf=.6, **k): A4.bird(f, pos, hr, flip, tilt, zf, **k)
def boss(f, pos, **k): k.setdefault("zf", .5); return f.card("boss", pos, **k)
def hero(f, pos, **k): k.setdefault("zf", .5); return f.card("hero", pos, **k)


def olds(f, spots, size=HR, zf=.5, each=None, **k):
    """The three old engineers: spots = (name, pos)."""
    for n, pos in spots:
        q = dict(k); q.update((each or {}).get(n, {}))
        if n == "bun": q.setdefault("plans", False)
        f.card(n, pos, size=size, zf=zf, **q)


def man(f, kind, pos, size=HR, zf=.4, flip=False, tilt=0.0, lift=0.0, foot=5.0, noshadow=False, contact=True, **k): k.setdefault("t", f.t); return f.draw(lambda a: C8.man(a, kind, **k), foot, pos, size=size, zf=zf, flip=flip, tilt=tilt, lift=lift, noshadow=noshadow, contact=contact and not noshadow)


def gum(r, x=.02, y=.50, left=True, sq=1.0):
    def o(a, p): turn(a, p["hx"] + x, p["hy"] + y, 0, lambda b: (b.c.scale(-1 if left else 1, 1), b.c.scale(sq, 1 / sq ** .5), C.bubble(b, max(.02, r))))
    return o


def held(fn, up=0.0, rot=0.0, s=1.0):
    """A thing in a hand, upright whatever the arm does."""
    def g(a, r_, side):
        with a.at(0, -up, rot, s, s): fn(a)
    return g


def tick(q, a, b): return min(1.0, max(0.0, (q - a) / (b - a)))


def sp(id, x, d, u=.5, z=0.0):
    """Spot on the floor straight under pixel column x, at distance d from the lens."""
    c, r = ray(id, x, 960, u); P = c.loc + d * r; P[2] = z; return P


_strip = []


def ribbon(f, P, w=.30, tw=0.0, where="front", seed=0, slack=.25, piece=5):
    """Toilet paper along world points, w wide, with its little tear lines."""
    if not _strip: _strip.append(pic(1.0, 4.0, lambda a: (a.fill(rrect(-.5, -2, 1, 4, 0), "#fdfcf6"), [a.fill(rrect(-.5 + .055 * i, y - .012, .032, .024, 0), "#aab2c0") for y in (-1.5, -.5, .5, 1.5) for i in range(19)]), 90))
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; V = P - f.cam.loc; V /= np.linalg.norm(V, axis=1, keepdims=True); S = np.cross(T, V); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; N = np.cross(S, T); q = np.linspace(0, 1, n); a = tw * np.sin(7 * q + seed + 2.2 * f.t) + .5 * tw * np.sin(17 * q - 1.3 * f.t); S = S * np.cos(a)[:, None] + N * np.sin(a)[:, None]; L = .93 + .07 * np.cos(a * 1.7 + 6 * q)
    for i in range(0, n - 1, piece - 1):
        j = slice(i, min(n, i + piece)); m = len(P[j])
        if m < 2: continue
        G = np.stack([P[j] - S[j] * w / 2, P[j], P[j] + S[j] * w / 2], 1); U = np.array([[(c / 2, r / (piece - 1)) for c in range(3)] for r in range(m)]); getattr(f, where).append(FX.sheet(f, _strip[0], G, U, light=np.repeat(L[j][:, None], 3, 1), slack=slack)); getattr(f, where).append(edge_lines(f, G, slack))


def edge_lines(f, G, slack):
    """Thin ink on both edges of a paper strip."""
    def fn(D, z):
        x, y, d = f.cam.project(G)
        if d.min() < .2: return D
        l = X.Lay(f.cam)
        for c in (0, 2):
            p = skia.Path(); p.addPoly([skia.Point(float(a), float(b)) for a, b in zip(x[:, c], y[:, c])], False); l.c.drawPath(p, X.paint(X.rgb("#2a2836"), .9, max(1.0, .016 * f.cam.fpx / float(d.mean()))))
        rgb, a = l.arr(); m = (z > float(d.mean()) - slack).astype(f32); return X.alpha_over(D, rgb * m[..., None], a * m)
    return fn


def hang(A, B_, sag, n=24):
    A, B_ = np.asarray(A, float), np.asarray(B_, float); q = np.linspace(0, 1, n)[:, None]; return A + (B_ - A) * q + np.array([0, 0, -1.0]) * sag * 4 * q * (1 - q)


import hdim as HD
HOLE = np.array(HD.HOLE, float)
SNIP = np.array([-3.10, -8.75, 1.62])                                # where the paper strip ends up in the shipyard


def strip01(f, end, cut=None, sway=1.0):
    """The strip from the hole in the roof to the front of the hall; cut = seconds since it was cut."""
    s = .05 * math.sin(1.7 * f.t) * sway; P = hang(HOLE + [0, 0, .3], end, 2.1, 30); P[:, 0] += s * np.sin(np.linspace(0, math.pi, 30)); ribbon(f, P, .34, .55, piece=5, slack=.5)


# ------------------------------------------------------------------ the shipyard
@act("01")
def s01(f, t=None, strip=True):
    """He snips the strip of paper that hangs from the roof, without looking up, and waves the nose in."""
    t = f.t - f.s.t0 if t is None else t; q = max(0, t); z = t - .62; sn = tick(t, .50, .62) * (1 - tick(t, .70, .9)); wv = math.sin(2 * math.pi * 1.9 * t); pos = np.array([-3.62, -8.55, 0.0]); h = f.local("hero", pos, SNIP + [-.02, 0, -.06])
    hero(f, pos, lean=1.5 * wv * .4, ht=-3 + 1.5 * wv, mouth="smirk", lid=.46 + .5 * blink(t, .95), look=-.35, hl=(-1.45, -.35 + .22 * wv), sl="open", rl=-105 + 16 * wv, hr=(h[0], h[1] + .55), sr="fist", pr=held(lambda a: C8.scissors(a, 1 - sn if t < .8 else .8 * tick(t, .8, 1.2)), .75, 6, .95), rr=-90, front="r", over=gum(.10 + .12 * abs(math.sin(2.1 * t))))
    if strip: strip01(f, SNIP)
    if not strip: pass
    elif z < 0: ribbon(f, hang(SNIP, SNIP + [.34, -.25, -1.55], -.10, 9), .34, .5, seed=2, slack=.5)
    else: P = hang(SNIP, SNIP + [.34, -.25, -1.55], -.10, 9); L_ = P[:, 2] - 4.2 * z * z; dn = np.maximum(0, .03 - L_); P[:, 2] = np.maximum(.03 + .05 * np.abs(np.sin(5 * dn)), L_); P[:, 0] += .45 * dn + .15 * z * np.sin(np.linspace(0, 3, 9)); P[:, 1] -= .25 * dn; ribbon(f, P, .34, .3, seed=2, slack=.5)
    if 0 <= z < .25: x, y, _ = px(f, SNIP); f.front.append(rays(f, x, y, 60, 120, 9, "#ffffff", .9 * math.exp(-9 * z), 7, 3))
    if f.s.id == "01": f.focus = 9.0; f.dofk = .35


@act("02")
def s02(f):
    """CLANG. The nose is on, backwards."""
    q = f.q; z = q - .02; k = math.exp(-5.5 * max(0, z)); f.shake = .75 * k; pop = q > 1.05; r = .10 + .52 * ss(q, .15, 1.0); pos = sp("02", 250, 5.6); hero(f, pos, lean=0, ht=2, mouth="smirk", lid=.42, look=-.3, hl=(-.62, 1.95), hr=(.62, 1.80), front="lr", rl=20, rr=160, over=None if pop else gum(r, left=False), sq=.05 * k)
    for i in range(3): FX.ring(f, (.6, -1.2, 2.9), (0, 1, 0), 2.6, 5.2 + i, f.s.t0 + .02 * i, .8, n=26, size=(.18, .6), alpha=.55, seed=i, c=(.98, .95, .90), d=(.62, .56, .52)) if i < 1 else None
    x, y, _ = px(f, (1.9, -1.9, 4.7)); f.front.append(rays(f, x, y, 330, 640, 20, "#ffffff", .85 * math.exp(-7 * max(0, z)), 13, 4))
    spray((.9, -4.6, 1.0), (0, -2.0, 2.5), f.s.t0, 40, 4, sz=(.012, .03), cols=("#ffd23f", "#ff9a2e", "#ffffff"))(f)
    f.focus = 6.0; f.dofk = .45


@act("03")
def s03(f):
    """Do you put your pants on ..."""
    v = loud(f.t); q = f.q; j = math.sin(2 * math.pi * 2.6 * q); r = .42 + .16 * q; f.shake = .22 * v
    boss(f, sp("03", 770, 4.35), lean=-9 + 1.5 * j, hx=-.22 - .06 * v, ht=-6 + 3 * v, mouth="yell", open=.2 + .8 * v, lid=.12, look=-.7, looky=.1, browA=1.0, flush=min(1, .55 + .5 * q), steam=.9 * ss(q, .15, .5), vein=1.0, hl=(-1.75, .92 + .12 * j), sl="point", rl=176, hr=(1.42, 1.5 - .3 * v), sr="fist", hat=1 + .20 * v, front="l")
    hero(f, sp("03", 265, 4.55), lean=-3 - 3 * v, ht=-4 - 2 * v, mouth="smirk", lid=.48, look=.7, hl=(-.70, 2.1), hr=(.66, 2.25), over=gum(r, left=False, sq=1 - .22 * v)); wind_lines(f, 700, 1250, 9, .5 * v, 3, 2600, L=(120, 300)); f.focus = 4.4; f.dofk = .8


@act("03b")
def s03b(f):
    """... on backwards too?  He looks down.  Yes."""
    v = loud(f.t); q = f.q; dn = ss(q, .10, .30) * (1 - ss(q, .86, 1.0)); sh = back(q, .92, 1.12); j = math.sin(2 * math.pi * 2.6 * q); pos = sp("03b", 520, 4.35); po = f.at("hero", pos, (.1, 2.05)) if False else None
    hero(f, pos, hy=.10 * dn, ht=5 * dn - 4 * sh, mouth="flat" if q < .92 else "smirk", lid=.40 + .12 * dn, looky=1.5 * dn, look=0 if dn > .3 else .3, browL=.10 * dn + .10 * sh, browR=.10 * dn + .10 * sh, hl=(lerp(-.95, -1.45, sh), lerp(2.35, 1.35, sh)), hr=(lerp(.95, 1.45, sh), lerp(2.35, 1.35, sh)), sl="open", sr="open", rl=lerp(120, -150, sh), rr=lerp(60, -30, sh), over=lambda a, p: C8.pockets(a, 2.02), sq=-.04 * sh)
    boss(f, sp("03b", 1010, 3.75), lean=-9 + 1.5 * j, hx=-.2, ht=-4 + 3 * v, mouth="yell" if q < 1.05 else "scowl", open=.2 + .8 * v, lid=.12, look=-.9, looky=.6, browA=1.0, flush=1.0, vein=1.0, hl=(-1.70 + .10 * j, 1.55), sl="point", rl=160, hr=(1.42, 1.5), front="l", hat=1 + .16 * v); f.focus = 4.35; f.dofk = .8; f.shake = .12 * v


# ------------------------------------------------------------------ the rig
@act("04")
def s04(f):
    """A hundred men on an oil rig."""
    q = f.q; r = np.random.default_rng(3); n = 21
    for i in range(n):
        x = -15.6 + 31.2 * i / (n - 1) + r.uniform(-.4, .4); j = math.sin(2 * math.pi * (1.3 + .4 * r.random()) * q + 6 * r.random()); up = r.random() < .45; man(f, "r%d" % (i % 6), f.on("rg", (x, -16.3 + r.uniform(0, .7), 17.05)), size=.50, zf=1.5, noshadow=True, feet=True, eyes="wide" if i % 3 else "drop", m="o", hands={-1: (-1.35, -.1 + .3 * j), 1: (1.35, -.1 - .3 * j)} if up else None, tilt=3 * j)
    for k in range(3): x0 = (-20 + 17 * k + 7 * q, -30 - 6 * k, 27 + 3 * k + .4 * math.sin(3 * q + k)); f.draw(lambda a: C5.gull_fly(a, f.t + .2 * k, hair=False), 0.0, np.array(x0), size=.55, zf=2, noshadow=True)


LINE = [(-3.35, 4.15), (-3.0, 3.25), (-2.62, 2.35), (-2.22, 1.45), (-1.80, .55), (-1.36, -.35), (-.88, -1.25), (-.34, -2.15), (.28, -3.05)]


@act("04b")
def s04b(f):
    """The line for the only toilet."""
    q = f.q
    for i, (x, y) in enumerate(LINE): w = math.sin(2 * math.pi * 1.6 * q + 1.9 * i); man(f, "r%d" % ((i * 5 + 1) % 6), (x + .04 * w + .22 * i, y, 0), size=.34, turn=-.7, look=-.7, knees=.85 if i % 2 else .2, tilt=2.5 * w, hands={-1: (-.35, 2.95), 1: (.35, 2.95)} if i % 3 == 1 else None, front=(-1, 1) if i % 3 == 1 else (), sweat_=.4 + .2 * w if i % 2 else 0, lid=.35, m="flat" if i % 2 else "frown", brow=.05)
    f.focus = 7.5; f.dofk = .5


@act("05")
def s05(f):
    """Only the cardboard is left."""
    q = f.q; g = ss(q, .02, .26); lift_ = back(q, .36, .62, 1.4); k = q - .62; P = dp("05", lerp(980, 590, g) - 20 * lift_, lerp(1700, 1190, g) - 210 * lift_, 1.15); w = 3 * math.sin(20 * q) * (q > .62)

    def g_(a):
        a.shape(capsule(.75, 2.0, 2.2, 5.4, .46, .60), "#f4722b", .060, shade="#a33a0a", sa=.5); a.shape(capsule(.62, 1.70, .98, 2.52, .47, .47), "#e9eef2", .050); limb_ = rig.limb(a, [(.10, .55), (.75, 1.95)], .34); rig.fist(a, .05, .35, -110, 1, 2.0)
        with a.at(-.10, -.38, -14 + w): C8.core(a, 1.25)
    f.draw(g_, 0.0, P, size=.135, zf=.8, noshadow=True)
    if k > 0:
        for i in range(2): S_ = P + np.array([.02 - .05 * i, .0, .03]) + np.array([.10 * math.sin(7 * k + 2 * i), 0, -.42 * k]); f.draw(lambda a: a.shape(poly([(-.5, -.4), (.5, -.35), (.42, .4), (.1, .28), (-.2, .45), (-.46, .30)]), "#fdfcf7", .10), 0.0, S_, size=.030, zf=.8, tilt=60 * math.sin(6 * k + i), noshadow=True)
    f.focus = 1.4; f.dofk = .5; f.shake = .10 * math.exp(-9 * max(0, q - .30)) * (q > .3)


@act("06")
def s06(f):
    """The whole line stares."""
    q = f.q; b = blink(q, .52); S_ = [(540, 3.6, "r0"), (170, 4.3, "r5"), (905, 4.4, "r2"), (350, 5.5, "r1"), (735, 5.7, "r4"), (60, 6.6, "r3"), (1030, 6.9, "r5"), (545, 7.4, "r3"), (220, 8.3, "r2"), (850, 8.6, "r1")]
    for i, (x, d, k) in enumerate(S_): man(f, k, sp("06", x, d) + [0, 0, 0], size=.36, eyes="wide" if b < .5 else "shut", m="o" if i in (0, 4, 7) else "flat", op=.45, brow=.10, look=0, looky=.1, hands={1: (.30, 1.85)} if i == 0 else None, front=(1,), props={1: lambda a: (a.c.translate(.0, -.35), a.c.rotate(-90), C8.core(a, 1.1))} if i == 0 else None, tilt=.8 * math.sin(1.7 * q + i))
    f.focus = 3.8; f.dofk = .7


# ------------------------------------------------------------------ the harbour
import pdim as PD
NBC = dict(x=PD.NB[0], y=PD.NB[1], z=PD.SEA, a=PD.NB[2], p=0.0, r=0.0); XBC = dict(NBC, x=PD.XB[0], y=PD.XB[1], a=PD.XB[2])


@act("07")
def s07(f):
    """The race: both ships loaded to the top."""
    q = f.q; b = abs(math.sin(2 * math.pi * 1.6 * q)); j = math.sin(2 * math.pi * 1.6 * q); P = MO.world(NBC, (0, 19.3, FC)); boss(f, P, size=1.25, zf=2.5, contact=False, noshadow=True, lift=.35 * b, mouth="grin", eyes="happy", browA=.2, hl=(-1.5, .1 + .3 * j), hr=(1.9, .75), sr="point", rr=-14, sl="fist", rl=-100, hat=1 + .18 * b)
    P2 = MO.world(XBC, (0, 7.8, 13.6)); hero(f, P2, size=1.25, zf=3.0, contact=False, noshadow=True, mouth="smirk", lid=.45, look=-.6, hl=(-.62, 1.95), hr=(.62, 1.80), front="lr", rl=20, rr=160, over=gum(.12 + .30 * ss(q, .2, 1.6)))
    r = np.random.default_rng(8)
    for i in range(16):
        c = NBC if i % 2 else XBC; t0 = .11 * i - .7; z = (q - t0) / .95
        if 0 < z < 1: A, B_ = MO.world(c, (r.uniform(-3, 3), -26, -1 + 6)), MO.world(c, (r.uniform(-2.4, 2.4), r.uniform(-14, -6), 7.0)); C_ = A + (B_ - A) * z + np.array([0, 0, 26 * z * (1 - z)]); f.draw(lambda a: C8.tp(a, .5), 0.0, C_, size=.75, zf=1.0, tilt=300 * z + 50 * i, noshadow=True)
        else: r.uniform(size=3)
    for k in range(3): f.draw(lambda a: C5.gull_fly(a, f.t + .2 * k, hair=False), 0.0, np.array([30 - 9 * k - 5 * q, -52 + 9 * k, 14.5 + 2.2 * k + .4 * math.sin(3 * q + k)]), size=.50, zf=2, noshadow=True)


@act("08")
def s08(f):
    """The youngest engineer on the job."""
    q = f.q; s = math.sin(2 * math.pi * 1.35 * q); pop = q > 1.35; r = .10 + .46 * ss(q, .1, 1.3); p2 = max(0, q - 1.35); pat = abs(math.sin(2 * math.pi * 1.9 * q)); hp = sp("08", 545, 4.7)
    olds(f, (("beard", sp("08", 215, 5.6)), ("bun", sp("08", 905, 5.5)), ("laugher", sp("08", 690, 6.8))), size=.33, each=dict(beard=dict(ht=5 + 5 * s, look=.8, looky=.6, lid=.42, hr=(1.35, 1.02), sr="open", rr=20, hl=(-.7, 2.6)), bun=dict(ht=-5 - 5 * s, look=-.8, lid=.45, hl=(-.95, 1.95), hr=(.75, 2.2)), laugher=dict(ht=4 * s, hl=(-1.2, 1.2))))
    hero(f, hp, size=.27, ht=2 - 2 * s, hy=.05 * pat, mouth="smirk", lid=.44 if not pop else .30, look=-.2, hl=(-.70, 2.1), hr=(1.10, 1.75), over=gum(r, left=False) if not pop else None)
    if pop: x, y, _ = px(f, f.at("hero", hp, (.35, .5)) if False else hp + [.12, -.1, 1.22]); f.front.append(rays(f, x, y, 40, 130, 12, "#ff8fc0", .95 * math.exp(-8 * p2), 10, 3))
    f.focus = 4.9; f.dofk = .8


_im = {}


def img(n):
    if n not in _im: im = cv2.imread(T7 + "tex/" + n, -1); im = cv2.cvtColor(im, cv2.COLOR_BGR2RGBA if im.shape[2] == 3 else cv2.COLOR_BGRA2RGBA); _im[n] = skia.Image.fromarray(np.ascontiguousarray(im), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
    return _im[n]


def face_cam(f): r = f.cam.r * [1, 1, 0]; return r / np.linalg.norm(r), np.array([0, 0, 1.0])


@act("09")
def s09(f):
    """If he loses, his ship is melted into frying pans."""
    q = f.q; u = back(q, .06, .42, 1.1); r, up = face_cam(f); s = math.sin(2 * math.pi * 2.2 * q); W_, H_ = 1.36, 1.36 * 1100 / 1500; T_ = dp("09", 585, 700, 4.25); h = max(.05, H_ * u); C_ = T_ - up * h / 2 + up * .012 * s; im = img("n_pans.png"); n = 9; U = np.array([[[i / (n - 1), (1 - min(1, u)) + min(1, u) * j / (n - 1)] for i in range(n)] for j in range(n)]); A = C_ - r * W_ / 2 + up * h / 2; P = A + r * W_ * U[..., :1] * 1.0 - up * h * np.linspace(0, 1, n)[:, None, None]; f.front.append(FX.sheet(f, im, P, U, slack=.12))
    bp = sp("09", 225, 4.55); hh = f.local("boss", bp, T_ - r * W_ * .46); boss(f, bp, lean=3 * s, ht=-3 * s, mouth="grin", eyes="happy" if q > .5 else "drop", lid=.2, look=.6, browA=.4, hr=hh, sr="fist", rr=-60, hl=(-1.3, 1.6 + .1 * s), front="r", hat=1 + .06 * abs(s))
    hero(f, sp("09", 955, 4.75), mouth="flat", lid=.42 + .5 * blink(q, 1.1), look=-.9, looky=.2, browL=.08 * ss(q, .5, .7), browR=.08 * ss(q, .5, .7), hl=(-.62, 2.2), hr=(.95, 2.3), ht=-3)
    for y in (0, 1): (lambda k: f.front.append(edge_rod(f, T_ - up * (h + .03 if k else -.035) - r * (W_ / 2 + .05), T_ - up * (h + .03 if k else -.035) + r * (W_ / 2 + .05))))(y)
    f.focus = 4.4; f.dofk = .8


def edge_rod(f, A, B_): return ink_lines(f, [([px(f, A)[:2], px(f, B_)[:2]], 34, "#17131f", 1.0), ([px(f, A)[:2], px(f, B_)[:2]], 22, "#fbf4e2", 1.0)])


@act("10")
def s10(f):
    """The old engineer already tries one."""
    q = f.q; ST_ = np.array([6.1, -6.4, .98]); fl = tick(q, .55, 1.35); s = math.sin(2 * math.pi * 1.5 * q); toss = pulse(q, .50, .18) if False else math.exp(-((q - .55) / .10) ** 2); r, up = face_cam(f); PN = ST_ + r * .04 + up * (.05 + .10 * toss) + np.array([0, -.10, 0]); lp = ST_ * [1, 1, 0] + r * .72 + np.array([.05, .42, 0]); hh = f.local("laugher", lp, PN + r * .33 + up * .02, hr=.36)
    f.card("laugher", lp, size=.36, zf=.2, ht=3 * s, hl=hh, hr=(1.5, 1.0 + .1 * s), sl="fist", sr="open", rr=-40, front="l", lift=.30)
    f.draw(lambda a: (a.c.translate(1.9, 0), C8.pan(a)), 0.0, PN, size=.24, zf=.9, tilt=-9 * toss, noshadow=True); E_ = PN + up * (.03 + 1.05 * 4 * fl * (1 - fl)) - r * .02; f.draw(lambda a: C8.egg(a, 1.0, f.t), 0.0, E_ + np.array([0, -.03, 0]), size=.24, zf=1.0, tilt=360 * fl, noshadow=True)
    for i in range(7): k = (q * .9 + i / 7) % 1.0; FX.puff(f, [(PN + r * (.10 * math.sin(9 * i) - .05) + up * (.06 + .75 * k), .07 + .16 * k, .34 * math.sin(math.pi * k), i, 90 * i + 60 * k)], (1, 1, 1), (.80, .80, .84))
    hero(f, sp("10", 190, 4.9), mouth="flat", lid=.42 + .5 * blink(q, 1.25), look=.9, looky=-.7 * math.sin(math.pi * fl), ht=2, hl=(-.7, 2.2), hr=(.7, 2.2)); f.focus = 5.0; f.dofk = .8


@act("11")
def s11(f):
    """His boss takes the normal ship."""
    q = f.q; s = math.sin(2 * math.pi * 1.3 * q); up = back(q, .30, .60, 1.5); pos = np.array([7.9, -11.3, 0.0]); boss(f, pos, size=.46, zf=.5, lean=-3 + 2 * s, ht=-3 + 2 * s, mouth="grin", eyes="happy" if q > .6 else "drop", lid=.2, browA=.2, look=.5, looky=-.5, hl=(-1.30, 2.05), sl="fist", rl=30, hr=(lerp(1.35, 1.50, up), lerp(1.9, -.35, up)), sr="open" if up < .3 else "point", rr=-70, hat=1 + .06 * abs(s), sq=-.04 * up); glint(f, (13.2, -15.6, 4.6), 2.2, math.sin(math.pi * tick(q, .75, 1.25)), 40 * q); f.focus = 12; f.dofk = .2


@act("11b")
def s11b(f):
    """The best captain."""
    q = f.q; u = back(q, .10, .30, 2.2); s = math.sin(2 * math.pi * 1.2 * q); p = sp("11b", 560, 3.85)
    man(f, "cap", p, size=.35, hands={1: (lerp(1.05, .98, u), lerp(2.5, -.42, u)), -1: (-1.02, 2.6)}, front=(1,), lid=.42, brow=.03, tilt=1.2 * s, hy=-.05 * u)
    for i, (k, x, d) in enumerate((("m1", 150, 5.2), ("m0", 930, 5.0), ("m2", 1010, 6.4), ("m2", 330, 6.8))): v = back(q, .16 + .05 * i, .36 + .05 * i, 2.0); man(f, k, sp("11b", x, d), size=.33, hands={1: (lerp(.95, .92, v), lerp(2.5, -.38, v))}, front=(1,), m="flat", lid=.38, look=.3 if x < 540 else -.3) if i < 3 else None
    glint(f, p + [.03, -.1, 1.98], .5, math.sin(math.pi * tick(q, .35, .75)), 60 * q); f.focus = 3.9; f.dofk = .8


@act("12")
def s12(f):
    """The start flag, dropped from the ship that is already on its way."""
    q = f.q; u = ss(q, .20, .36); b = math.sin(2 * math.pi * 2.2 * q); P = f.on("n", (0, 19.0, FC + .75)); boss(f, P, size=.62, zf=2.0, contact=False, noshadow=True, mouth="grin", eyes="happy" if q > .35 else "drop", lid=.2, browA=.3, hr=(lerp(1.15, 1.75, u), lerp(-.95, 2.15, u)), sr="fist", pr=lambda a, r_, sd: C5.flag(a, f.t, lerp(-78, 62, u), 2.5), rr=lerp(-90, 40, u), hl=(-1.5, .6 + .3 * b), sl="fist", rl=-120, front="r", sq=.05 * pulse(q, .30, .06), hat=1 + .10 * abs(b))
    f.wake = dict(n=dict(foam=1.0)); FX.streaks(f, (0, 0, 0), (0, 0, 0), 1, 1, 0, .1) if False else None
    foam(f, [(x, y, a) for x, y, a in bowwave(f, "n", f.t)], size=(.5, 1.5), alpha=.75, z=SEA + .1)


def bowwave(f, k, t, n=26, kind="n", spread=.36):
    """Two white lines that run back from the nose in calm water."""
    c = f.thing(k); o = []; r = np.random.default_rng(2)
    for s in (-1, 1):
        for i in range(n): u = i / (n - 1); y = 19.0 - 24 * u; h = float(half(kind, y, 0.2)) if y > -22 else HB; P = MO.world(dict(c, z=SEA, p=0, r=0), (s * (h + .25 + spread * (19 - y) * .5 * u + .15 * math.sin(9 * t + i)), y, 0)); o.append((P[0], P[1], .95 * (1 - .75 * u)))
    return o


@act("13")
def s13(f):
    """He still has to untie the rope, on his own."""
    q = f.q; s = math.sin(2 * math.pi * 2.4 * q); p = sp("13", 520, 5.4); hd = p + np.array([.10, -.05, .75 + .10 * s]); h = f.local("hero", p, hd); h2 = f.local("hero", p, hd + [.02, 0, .22]); hero(f, p, lean=4 - 3 * s, ht=3 + 2 * s, mouth="flat", lid=.42, look=.8, hl=(h2[0] - .15, h2[1]), hr=(h[0] + .15, h[1]), front="lr", rl=70, rr=100, over=gum(.12 + .05 * s)); bird(f, sp("13", 860, 5.0), .17, tilt=5 * s)
    r = np.linspace(0, 1, 14); A = sp("13", 1240, 7.2) + [0, 0, 4.4]; B_ = p + [.28, .05, .30]; f.front.append(ink_lines(f, [([px(f, hang(A, hd, .35, 14)[i])[:2] for i in range(14)], 26, "#17131f", 1.0), ([px(f, hang(A, hd, .35, 14)[i])[:2] for i in range(14)], 16, "#d9b070", 1.0), ([px(f, P)[:2] for P in hang(hd, B_, -.10 + .12 * s, 8)], 26, "#17131f", 1.0), ([px(f, P)[:2] for P in hang(hd, B_, -.10 + .12 * s, 8)], 16, "#d9b070", 1.0)])); f.focus = 5.4; f.dofk = .5


from act7b import *          # the sea, the bridge, the end: registers its pictures in the same table
