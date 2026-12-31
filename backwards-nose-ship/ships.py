"""The two ships.  normal() leans forward, his() leans back; both carry a mountain of toilet rolls.  Frame: +y bow, +x starboard, z = 0 water line.  Every part hangs on one empty, so that the whole ship can be moved."""
import math, os, random, sys
sys.path[:0] = ["/home/claude/jet/ship", "/home/claude/jet/sub", "/home/claude/jet/car", "/home/claude/jet/train", "/home/claude/jet/world"]
import bpy
import numpy as np
from kit3d import *
import kit3d as K
import props3d as PR
import town as TW
from sdim import *
T7 = "/home/claude/jet/ship/tex/"


def mats():
    M = dict(red=surf("s_red", "#8e1f16", .55, dirt=.35, var=.12, drips=.25), line=surf("s_line", "#f4f1e6", .4, dirt=.15), navy=surf("s_navy", "#14325e", .32, coat=.5, dirt=.16, var=.08, drips=.30, dirt_col="#5a3a24"), org=surf("s_org", "#f0491a", .32, coat=.55, dirt=.14, var=.06, drips=.22, dirt_col="#6a2a12"), white=surf("s_white", "#f3f1ea", .35, coat=.4, dirt=.14, var=.04, drips=.28, dirt_col="#7a5a3c"),
             deck=surf("s_deck", "#3f7a5a", .55, dirt=.35, var=.10, scratch=.4), wood=surf("s_wood", "#a98458", .7, dirt=.3, var=.18, bump="wood", bstr=.12), glass=surf("s_glass", "#0b1a26", .06, coat=1.0, dirt=0, var=0, spec=.9), lit=glow("s_lit", "#ffd58a", 1.6), steel=surf("s_steel", "#b6bec6", .32, metal=1.0, dirt=.2), dark=surf("s_dark", "#22282e", .5, dirt=.2), yel=surf("s_yel", "#ffb91c", .4, coat=.3, dirt=.15),
             paper=surf("s_paper", "#fbfaf6", .85, dirt=.03, var=.03), core=surf("s_core", "#b48a5c", .85, dirt=.1), lb=surf("s_lb", "#ff6a14", .35, coat=.5, dirt=.08), rope=surf("s_rope", "#d9c08a", .9, dirt=.2), blk=surf("s_blk", "#15181c", .6, dirt=.1), funnel=surf("s_fun", "#1f4a86", .4, coat=.4, dirt=.15), funo=surf("s_funo", "#f0491a", .4, coat=.4, dirt=.15))
    return M


def shell(kind, M):
    """Hull from many lines round the ship; coloured by height."""
    zs = [-4.2, -4.05, -3.7, -3.1, -2.3, -1.4, -.7, -.25, .15, .8, 1.6, 2.4, 3.0]; nt = 14; n = 90; a = np.linspace(0, 1, n); a = a + .055 * np.sin(2 * np.pi * a) * -1; a = np.clip(1 - (1 - np.linspace(0, 1, n)) ** 1.35, 0, 1); R = []
    y0 = -AFT + a * (BOW + AFT)
    for z in zs: s = float(stem(kind, z)); y = -AFT + a * (s + AFT); R.append((y, np.full(n, z)))
    for j in range(1, nt + 1):
        y = y0.copy()
        for _ in range(8): t = top(kind, y); z = 3.0 + (t - 3.0) * j / nt; y = -AFT + a * (stem(kind, z) + AFT)
        R.append((y, z))
    V, F, mi = [], [], []; m = len(R)
    for s in (1, -1):
        b = len(V)
        for y, z in R: x = np.maximum(half(kind, y, z), .02) * s; x[-1] = 0; V += list(zip(x, y, z))
        for j in range(m - 1):
            for i in range(n - 1): q = b + j * n + i; f = (q, q + 1, q + n + 1, q + n); F.append(f if s > 0 else f[::-1]); zz = V[q][2]; mi.append(0 if zz < -.3 else 1 if zz < .1 else 2)
    for j in range(m - 1): F.append((j * n, (j + 1) * n, m * n + (j + 1) * n, m * n + j * n)); mi.append(0 if V[j * n][2] < -.3 else 1 if V[j * n][2] < .1 else 2)      # flat stern
    for i in range(n - 1): F.append((i, m * n + i, m * n + i + 1, i + 1)); mi.append(0)
    o = mesh("hull_" + kind, V, F, smooth=50, mats=[M["red"], M["line"], M["navy" if kind == "n" else "org"]], mi=mi); o.data.validate()
    # the rail on the upper edge
    for s in (1, -1): y, z = R[-1]; x = half(kind, y, z) * s; x[-1] = 0; tube([(x[i], y[i], z[i]) for i in range(0, n, 2)] + [(x[-1], y[-1], z[-1])], .09, M["white" if kind == "x" else "line"], res=3, u=2)
    return o


def plan(kind, z, y0, y1, mat, n=60, inset=.06, name="deck", th=.08):
    """Deck: the hull's outline at height z between y0 and y1."""
    y1 = min(y1, float(stem(kind, z)) - .05); ys = y1 - (y1 - y0) * np.linspace(0, 1, n) ** 1.4; x = np.maximum(half(kind, ys, z) - inset, .01); V = [(-a, b, z) for a, b in zip(x, ys)] + [(a, b, z) for a, b in zip(x, ys)]; F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; return mesh(name, V, F, mat)


def wall(pts, z0, z1, mat, z0f=None):
    """Upright sheet along a line of (x, y)."""
    n = len(pts); V = [(*p, z0) for p in pts] + [(*p, z1) for p in pts]; F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; return mesh("wall", V, F + [f[::-1] for f in F], mat)


def railing(pts, M, h=1.05, step=1.5, col="white", bars=2):
    P = [Vector(p) for p in pts]
    for a, b in zip(P, P[1:]):
        L = (b - a).length; k = max(1, int(L / step)); up = Vector((0, 0, h))
        for i in range(k + 1): p = a.lerp(b, i / k); rod(p, p + up, .035, M[col], n=8)
        for q in range(bars + 1): u = Vector((0, 0, h * (1 - q / (bars + .6)))); rod(a + u, b + u, .032 if q else .042, M[col], n=8)


def windows(M, x0, x1, y, z, h, n, face, gap=.16, lit=()):
    """Row of windows on an upright wall: face 'f' (+y), 'a' (-y); for sides use sidewin."""
    w = (x1 - x0) / n
    for i in range(n): c = x0 + w * (i + .5); s = 1 if face == "f" else -1; box((w - gap, .06, h), (c, y + s * .02, z), mat=M["lit"] if i in lit else M["glass"], bevel=.02); box((w - gap + .14, .05, h + .14), (c, y + s * .005, z), mat=M["white"], bevel=.03)


def sidewin(M, y0, y1, x, z, h, n, gap=.18, lit=()):
    w = (y1 - y0) / n; s = 1 if x > 0 else -1
    for i in range(n): c = y0 + w * (i + .5); box((.06, w - gap, h), (x + s * .02, c, z), mat=M["lit"] if i in lit else M["glass"], bevel=.02); box((.05, w - gap + .14, h + .14), (x + s * .005, c, z), mat=M["white"], bevel=.03)


def porthole(M, x, y, z, nx, r=.24, lit=False):
    """Round window on the hull; nx = outward direction (x, y, z)."""
    d = Vector(nx).normalized(); q = d.to_track_quat("Z", "Y").to_euler(); a = [math.degrees(v) for v in q]; cyl(r, .06, Vector((x, y, z)) + d * .02, a, M["lit"] if lit else M["glass"], n=28); o = ring_at(M["steel"], (x, y, z), d, r + .03, .04); return o


def ring_at(mat, c, d, r, w):
    d = Vector(d).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); return tube([Vector(c) + d * .04 + u * r * math.cos(t) + v * r * math.sin(t) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], w, mat, cyclic=True, res=3, u=2)


def skin(kind, y, z, s=1, up=0.0):
    """Point on the hull's side and its outward direction."""
    p = np.array([float(half(kind, y, z)) * s, y, z]); e = .05; a = np.array([float(half(kind, y + e, z)) * s, y + e, z]) - p; b = np.array([float(half(kind, y, z + e)) * s, y, z + e]) - p; n = np.cross(a, b); n = n / np.linalg.norm(n); n = n if n[0] * s > 0 else -n; return p + n * up, n


def onskin(kind, name, y, z, w, h, s, up=.03, mat=None, n=12, flip=False):
    """Picture painted on the hull's side."""
    V, U, F = [], [], []; m = n
    for j in range(5):
        for i in range(m + 1): u, v = i / m, j / 4; yy = y + (u - .5) * w * (1 if s > 0 else -1); p, _ = skin(kind, yy, z + (v - .5) * h, s, up); V.append(tuple(p)); U.append((u, v))
    uv = []
    for j in range(4):
        for i in range(m): q = j * (m + 1) + i; f = (q, q + 1, q + m + 2, q + m + 1); F.append(f); uv += [U[k] for k in f]
    return mesh("dec", V, F, mat or picture("p_" + name, T7 + "n_%s.png" % name, .4, coat=.3, alpha=True), uv=uv)


_roll = {}


def roll_mesh(M, r=.37, h=.62, n=16):
    """One toilet roll."""
    if "roll" in bpy.data.meshes: return bpy.data.meshes["roll"]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s = np.cos(a), np.sin(a); ri = r * .36; V = []; 
    for q, z in ((r * .95, -h / 2), (r, -h / 2 + .03), (r, h / 2 - .03), (r * .95, h / 2), (ri, h / 2), (ri, -h / 2)): V += [(q * x, q * y, z) for x, y in zip(c, s)]
    F, mi = [], []
    for k in range(6):
        for i in range(n): a_, b_ = k * n + i, k * n + (i + 1) % n; c_, d_ = ((k + 1) % 6) * n + (i + 1) % n, ((k + 1) % 6) * n + i; F.append((a_, b_, c_, d_)); mi.append(1 if k == 4 else 0)
    me = bpy.data.meshes.new("roll"); me.from_pydata([tuple(map(float, v)) for v in V], [], F); me.materials.append(M["paper"]); me.materials.append(M["core"]); me.polygons.foreach_set("material_index", np.array(mi, np.int32)); me.update(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); return me


def heap_rolls(M, seed=1, sc=1.0, f=heap, xr=4.5, y0=-21.4, y1=.7, z0=DECK, step=.60, layers=2):
    """Mountain of rolls: one white heap underneath and rolls all over it."""
    me = roll_mesh(M); r = random.Random(seed); out = []; X, Y = np.meshgrid(np.linspace(-xr, xr, 30), np.linspace(y0, y1, 50)); Z = z0 + np.maximum(f(X, Y) - .45, -.3); from land import grid; g = grid("heap", np.stack([X, Y, Z], -1), M["paper"]); out.append(g)
    for l in range(layers):
        for y in np.arange(y0, y1, step):
            for x in np.arange(-xr, xr, step):
                a, b = x + r.uniform(-.2, .2), y + r.uniform(-.2, .2); h = float(f(a, b))
                if h < .15 and r.random() < .75: continue
                o = bpy.data.objects.new("roll", me); o.location = (a, b, z0 + max(.22, h - .22 + .22 * l + r.uniform(-.08, .10))); lie = r.random() < .72; o.rotation_euler = (math.pi / 2 + r.uniform(-.5, .5) if lie else r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 6.28)); o.scale = (sc,) * 3; link(o); out.append(o)
    return out


def cargo_net(M):
    for y in (-18.6, -14.4, -10.2, -6.0, -2.0):
        P = [(x, y, DECK + max(.05, float(heap(x, y))) + .26) for x in np.linspace(-4.7, 4.7, 15)]; tube([(-5.1, y, DECK + .5)] + P + [(5.1, y, DECK + .5)], .05, M["rope"], res=3, u=3)


def mast(M, y, z, h=5.0):
    rod((0, y, z), (0, y, z + h), .16, M["white"]); beam((-1.5, y, z + h * .55), (1.5, y, z + h * .55), .10, .10, M["white"]); beam((-1.0, y, z + h * .82), (1.0, y, z + h * .82), .08, .08, M["white"]); box((2.2, .22, .26), (0, y + .45, z + h * .66), (0, 0, 18), M["white"], .05); box((1.5, .18, .20), (.2, y + .40, z + h * .92), (0, 0, -24), M["white"], .05); [rod((x, y, z + h * .55), (x, y, z + h * .55 + 1.7), .025, M["steel"]) for x in (-1.35, 1.35)]; rod((0, y, z + h), (0, y, z + h + 1.6), .03, M["steel"]); ball(.42, (-.95, y - .1, z + h * .55 + .40), M["white"], seg=20); [ball(.09, (x, y + .1, z + h * q), M["lit"], seg=12) for x, q in ((0, .75), (0, .99))]


def boatlet(M, x, y, z):
    """Orange lifeboat on its arms."""
    s = 1 if x > 0 else -1; ball(1.0, (x, y, z), M["lb"], seg=28, scale=(.92, 2.5, .86)); box((1.2, 2.4, .55), (x, y - .2, z + .78), mat=M["lb"], bevel=.22); [box((.05, .34, .22), (x + s * .60, y - .9 + .6 * k, z + .84), mat=M["glass"], bevel=.02) for k in range(3)]; tube([(x + s * .86 * math.cos(t) * 1.0, y + 2.42 * math.sin(t), z + .02) for t in np.linspace(-1.35, 1.35, 9)], .05, M["white"], res=3, u=3)
    for q in (-1.7, 1.7): tube([(x - s * 1.0, y + q, z - 1.3), (x - s * .95, y + q, z + 1.1), (x, y + q, z + 1.55)], .09, M["white"], res=3, u=4); rod((x, y + q, z + 1.5), (x, y + q, z + .6), .03, M["steel"])


def fun(M, x, y, z, h, c):
    box((1.3, 2.0, h), (x, y, z + h / 2), mat=M["white"], bevel=.18); box((1.34, 2.04, h * .30), (x, y, z + h * .72), mat=M[c], bevel=.10); box((1.2, 1.9, .20), (x, y, z + h + .02), mat=M["blk"], bevel=.06); [cyl(.18, .9, (x + q, y - .3, z + h + .35), mat=M["blk"], n=20) for q in (-.28, .28)]


def common(kind, M, cargo):
    """What both have: cargo deck, rails, stern."""
    plan(kind, DECK, -AFT + .05, 6.0, M["wood"], inset=.10)
    for s in (-1, 1):
        wall([(s * (float(half(kind, y, 3.0)) - .16), y) for y in np.linspace(-22.8, 1.5, 20)], DECK, 3.45, M["line"] if kind == "n" else M["white"]); rail = [(s * 4.95, y, 3.45) for y in np.linspace(-22.4, .5, 9)]
        for p in rail: rod(p, (p[0], p[1], 5.0), .09, M["yel"])
        rod(rail[0][:2] + (5.0,), rail[-1][:2] + (5.0,), .10, M["yel"]); rod(rail[0][:2] + (4.3,), rail[-1][:2] + (4.3,), .06, M["yel"])
        for y in (-20.5, -2.4): p, n = skin(kind, y, 1.2, s, .10); cyl(.62, .34, tuple(p), (0, 90, 0), M["blk"], n=30, bevel=.1); cyl(.30, .36, tuple(p), (0, 90, 0), M["navy" if kind == "n" else "org"], n=24)
    cyl(.35, 9.0, (0, -22.9, DECK + .15), (0, 90, 0), M["steel"], n=28); box((1.6, .06, .9), (-3.0, -23.05, 2.9), mat=M["line"], bevel=.02)
    if cargo: heap_rolls(M, 1 if kind == "n" else 2); cargo_net(M)


def normal(cargo=True):
    """The boss's ship: the nose leans forward."""
    M = mats(); a = set(bpy.data.objects); shell("n", M); common("n", M, cargo); plan("n", FC, 3.6, 27, M["deck"], inset=.12)
    wall([(x, 3.8) for x in (-5.2, 5.2)], DECK, FC + .1, M["white"]); windows(M, -4.2, 4.2, 3.78, 4.6, .7, 6, "a", lit=(1, 4)); box((1.0, .08, 2.0), (0, 3.74, DECK + 1.05), mat=M["dark"], bevel=.03)
    box((9.2, 8.8, 2.7), (0, 8.6, FC + 1.35), mat=M["white"], bevel=.12); box((8.4, 7.4, 2.5), (0, 8.8, FC + 3.95), mat=M["white"], bevel=.12); box((10.4, .5, .12), (0, 12.9, FC + 2.72), mat=M["line"], bevel=.03); box((9.8, 9.4, .12), (0, 8.6, FC + 2.74), mat=M["deck"], bevel=.02); box((9.4, 8.2, .12), (0, 8.8, FC + 5.24), mat=M["deck"], bevel=.02)
    for z, x, y0, y1, n in ((FC + 1.45, 4.6, 5.0, 12.4, 6), (FC + 4.0, 4.2, 5.8, 12.0, 5)):
        [sidewin(M, y0, y1, s * x, z, .80, n, .55, lit=(1, 3) if s > 0 else (2,)) for s in (-1, 1)]
    windows(M, -4.0, 4.0, 13.0, FC + 1.5, .85, 6, "f", .5, lit=(1, 4)); windows(M, -3.6, 3.6, 12.5, FC + 4.05, .85, 5, "f", .5, lit=(2,))
    zb = FC + 5.3; box((10.6, 6.6, .9), (0, 9.2, zb + .45), mat=M["white"], bevel=.08)                # the bridge with its big windows
    for s in (-1, 1): box((.16, 6.0, 1.25), (s * 5.02, 9.2, zb + 1.5), mat=M["glass"], bevel=.02); [box((.20, .14, 1.3), (s * 5.03, 6.4 + 1.12 * k, zb + 1.5), mat=M["white"], bevel=.01) for k in range(6)]
    box((10.1, .14, 1.30), (0, 12.42, zb + 1.52), (-10, 0, 0), M["glass"], .02); [box((.15, .20, 1.36), (-4.95 + 1.1 * k, 12.44, zb + 1.52), (-10, 0, 0), M["white"], .01) for k in range(10)]; box((10.1, .14, 1.25), (0, 5.96, zb + 1.5), mat=M["glass"], bevel=.02); [box((.15, .20, 1.3), (-4.95 + 1.1 * k, 5.95, zb + 1.5), mat=M["white"], bevel=.01) for k in range(10)]
    box((11.0, 7.4, .34), (0, 9.2, zb + 2.32), mat=M["white"], bevel=.10); box((11.04, 7.44, .12), (0, 9.2, zb + 2.36), mat=M["navy"], bevel=.03); mast(M, 8.6, zb + 2.5, 5.2); railing([(-4.4, 5.8, zb + 2.5), (4.4, 5.8, zb + 2.5)], M)
    [railing([(s * 4.8, 4.2, FC + 2.8), (s * 4.8, 13.0, FC + 2.8)], M) for s in (-1, 1)]; [fun(M, s * 3.6, 5.2, FC + 2.8, 4.6, "funnel") for s in (-1, 1)]
    [boatlet(M, s * 5.6, 8.6, FC + 4.4) for s in (-1, 1)]
    # foredeck: winches, bollards, a small mast
    for s in (-1, 1): cyl(.55, 1.3, (s * 1.6, 16.6, FC + .75), (0, 90, 0), M["funnel"], n=30, bevel=.05); cyl(.75, .14, (s * 1.0, 16.6, FC + .75), (0, 90, 0), M["yel"], n=30); cyl(.75, .14, (s * 2.3, 16.6, FC + .75), (0, 90, 0), M["yel"], n=30); [cyl(.16, .6, (s * 3.0 + q, 18.6, FC + .3), mat=M["dark"], n=20, bevel=.03) for q in (-.25, .25)]
    rod((0, 19.6, FC), (0, 19.6, FC + 4.2), .13, M["white"]); beam((-.8, 19.6, FC + 3.2), (.8, 19.6, FC + 3.2), .08, .08, M["white"]); ball(.12, (0, 19.75, FC + 3.6), M["lit"], seg=12)
    for s in (-1, 1):
        for y in (13.0, 15.5, 18.0): p, n = skin("n", y, 4.6, s, .02); porthole(M, *p, n, .26, lit=y == 15.5)
        p, n = skin("n", 20.6, 4.2, s, .02); q = Vector(n); box((.9, .9, .10), tuple(p), [math.degrees(v) for v in q.to_track_quat("Z", "Y").to_euler()], M["dark"], .05); rod(Vector(p) + q * .22 + Vector((0, 0, .5)), Vector(p) + q * .22 + Vector((0, 0, -.9)), .10, M["dark"]); beam(Vector(p) + q * .22 + Vector((0, -.6, -.55)), Vector(p) + q * .22 + Vector((0, .6, -.95)), .16, .16, M["dark"])
        onskin("n", "sjef", -9.4, 1.62, 7.3, 3.0, s)
    return parent(a)


def his(cargo=True, stage=None, pole=True):
    """The backwards nose: furthest forward at the water, then it leans back up to the bridge."""
    M = mats(); a = set(bpy.data.objects); shell("x", M); common("x", M, cargo); ztop = 10.4; plan("x", ztop, 4.6, 27, M["deck"], inset=.05)
    wall([(x, 4.9) for x in (-5.25, 5.25)], DECK, ztop + .1, M["white"]); box((1.0, .08, 2.0), (2.4, 4.84, DECK + 1.05), mat=M["dark"], bevel=.03); windows(M, -4.4, 1.2, 4.88, DECK + 1.9, .75, 4, "a", .4, lit=(1,)); windows(M, -4.4, 4.4, 4.88, DECK + 4.6, .75, 6, "a", .4, lit=(2, 4)); box((9.4, 1.2, .10), (0, 4.3, DECK + 3.4), mat=M["deck"], bevel=.02); railing([(-4.7, 3.75, DECK + 3.45), (4.7, 3.75, DECK + 3.45)], M)
    # the bridge: a ring of glass that follows the round nose and keeps leaning back
    def ring(z, y0=5.4, n=44, inset=0.0): s = float(stem("x", z)) - inset; ys = s - (s - y0) * np.linspace(0, 1, n) ** 1.7; x = np.maximum(half("x", ys, z) - inset, 0); x[0] = 0; return [(-a, b, z) for a, b in zip(x[::-1], ys[::-1])] + [(a, b, z) for a, b in zip(x[1:], ys[1:])]
    def band(z0, z1, mat, i0=0.0, i1=0.0, name="band"):
        A, B = ring(z0, inset=i0), ring(z1, inset=i1); n = len(A); return mesh(name, A + B, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n + i, n + i + 1, i + 1, i) for i in range(n - 1)], mat, smooth=50)
    band(10.38, 11.0, M["white"]); band(11.0, 12.55, M["glass"], .05, .05); band(12.55, 13.1, M["white"]); top_ = ring(13.1); n = len(top_); mesh("roof", top_ + [(0, 5.4, 13.1)], [(i, i + 1, n) for i in range(n - 1)], M["white"]); [tube(ring(z, inset=-.02), .06, M["org"], res=3, u=1) for z in (13.1,)]
    A, B = ring(11.0, inset=-.01), ring(12.55, inset=-.01)
    for i in range(1, n, 5): beam(A[i], B[i], .13, .10, M["white"], .01)
    box((8.6, .12, 2.7), (0, 5.4, 11.75), mat=M["white"], bevel=.02); windows(M, -4.0, 4.0, 5.36, 11.85, 1.0, 6, "a", .2, lit=(3,)); mast(M, 8.4, 13.1, 4.8) if pole else None; [fun(M, s * 4.1, 3.9, DECK + 3.4, 8.4, "funo") for s in (-1, 1)]
    railing([(-3.8, 5.6, 13.1), (3.8, 5.6, 13.1)], M)
    # swoosh, portholes and the name
    for s in (-1, 1):
        for y, z in ((9.0, 6.6), (11.4, 6.6), (13.8, 6.6), (16.0, 6.6), (9.0, 3.6), (11.4, 3.6), (13.8, 3.6), (16.2, 3.6)): p, q = skin("x", y, z, s, .02); porthole(M, *p, q, .27, lit=(y, z) in ((11.4, 6.6), (16.2, 3.6)))
        stripe = [(y, 8.3 + .02 * (y - 6)) for y in np.linspace(6.6, 17.2, 40)]; V = []
        for y, z in stripe:
            for d in (-.34, .34): p, _ = skin("x", y, z + d, s, .025); V.append(tuple(p))
        mesh("stripe", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(stripe) - 1)] + [(2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i) for i in range(len(stripe) - 1)], M["white"]); onskin("x", "bak", -9.6, 1.62, 9.4, 3.0, s)
    return parent(a)


def parent(before):
    e = bpy.data.objects.new("ship", None); bpy.context.scene.collection.objects.link(e)
    for o in bpy.data.objects:
        if o not in before and o is not e and o.parent is None: o.parent = e
    return e


if __name__ == "__main__":
    import time, cv2
    sys.path.insert(0, "/home/claude/jet/ship"); A = sys.argv[1:]; I = []
    for nm, fn in (("n", normal), ("x", his)):
        for i, (l, t, f) in enumerate((((60, 22, 7), (0, 2, 4), 40), ((26, 52, 5), (0, 6, 5), 34))):
            if i == 0: reset(); TW._B.clear(); fn(); world_gradient("#c8d4dc", "#6a8098", "#30505c", .9); sun(Vector((-.5, -.4, -.6)), 4.0, "#ffe9c6", 1.0); hide = box((400, 400, .1), (0, 0, -.05), mat=surf("w", "#1c5a6a", .15), bevel=0)
            cycles(720, 480, 10, 4, 2, 3, 3); set_cam(dict(loc=l, target=t, lens=f, roll=0)).data.clip_end = 3000; t0 = time.time(); p = "/home/claude/jet/ship/pv/ship_%s%d.png" % (nm, i); render(p); print(nm, i, "%.1f" % (time.time() - t0), len(bpy.data.objects), flush=True); I.append(cv2.imread(p))
    cv2.imwrite("/home/claude/jet/ship/pv/ships.jpg", np.vstack([np.hstack(I[:2]), np.hstack(I[2:])]))
