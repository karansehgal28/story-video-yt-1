"""Procedural 3D kit (Blender/Cycles) for the jet-engine short.

Units are metres, z up. Everything is code-built; surfaces use the tileable maps
from maketex.py through box projection, so any object can take any finish.
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

TEX = "/home/claude/jet/tex/"
PNG = "/home/claude/jet/tex/gen/"
_img, _mat, _mesh = {}, {}, {}


# ------------------------------------------------------------------ basics
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _img.clear(); _mat.clear(); _mesh.clear()


def lin(h, k=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) * k for x in c) + (1.0,)


def image(name, data=True):
    if name not in _img:
        p = name if os.path.isabs(name) else TEX + name + ".png"
        im = bpy.data.images.load(p)
        im.colorspace_settings.name = "Non-Color" if data else "sRGB"
        _img[name] = im
    return _img[name]


class Nodes:
    """Tiny helper so node graphs read like code."""

    def __init__(self, tree):
        self.t = tree
        self.n = tree.nodes
        self.l = tree.links

    def add(self, kind, **kw):
        nd = self.n.new(kind)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def set(self, nd, **kw):
        for k, v in kw.items():
            nd.inputs[k.replace("_", " ")].default_value = v
        return nd

    def link(self, a, b):
        self.l.new(a, b)

    def math(self, op, a, b=None, c=None, clamp=False):
        m = self.add("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if hasattr(v, "node"):
                self.link(v, m.inputs[i])
            else:
                m.inputs[i].default_value = v
        return m.outputs[0]

    def mixc(self, fac, a, b, mode="MIX"):
        m = self.add("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        for idx, v in ((0, fac), (6, a), (7, b)):
            if hasattr(v, "node"):
                self.link(v, m.inputs[idx])
            else:
                m.inputs[idx].default_value = v
        return m.outputs[2]

    def ramp(self, x, a, b, c0=0.0, c1=1.0):
        m = self.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.link(x, m.inputs[0])
        for i, v in enumerate((a, b, c0, c1)):
            m.inputs[i + 1].default_value = v
        return m.outputs[0]

    def tex(self, name, co, scale=1.0, box=True, data=True, offset=(0, 0, 0), rot=(0, 0, 0), sc3=None):
        mp = self.add("ShaderNodeMapping")
        self.link(co, mp.inputs[0])
        mp.inputs[1].default_value = offset
        mp.inputs[2].default_value = rot
        mp.inputs[3].default_value = sc3 or (scale, scale, scale)
        t = self.add("ShaderNodeTexImage", image=image(name, data))
        if box:
            t.projection = "BOX"
            t.projection_blend = 0.25
        self.link(mp.outputs[0], t.inputs[0])
        return t.outputs[0]


def surf(name, color, rough=0.45, metal=0.0, coat=0.0, spec=0.5, dirt=0.25, dirt_col="#2a211c", var=0.10, scale=0.30,
         scratch=0.0, bump=None, bstr=0.25, bscale=1.0, streak=0.0, drips=0.0, emit=None, estr=0.0, uv=False, color2=None,
         sheen=0.0, trans=0.0, ior=1.5, gen=None, aniso=0.0, coat_rough=0.08):
    """General surface: base colour with slow variation, grime, scratches, brushed streaks and bump."""
    if name in _mat:
        return _mat[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = Nodes(m.node_tree)
    b = N.n["Principled BSDF"]
    co = N.add("ShaderNodeTexCoord").outputs["UV" if uv else "Object"]
    col = lin(color)
    out = None
    if var or dirt:
        g = N.tex("grunge", co, scale)
        g2 = N.tex("concrete_a", co, scale * 0.47, offset=(0.3, 0.7, 0.1))
    cin = col
    if var:
        v = N.math("MULTIPLY_ADD", N.math("SUBTRACT", g2, 0.60), var * 5.0, 1.0)
        cc = N.add("ShaderNodeCombineColor")
        for i in range(3):
            N.link(v, cc.inputs[i])
        cin = N.mixc(1.0, col, cc.outputs[0], "MULTIPLY")
    if color2:
        cin = N.mixc(N.ramp(g2, 0.52, 0.70), cin, lin(color2))
    if dirt:
        cin = N.mixc(N.math("MULTIPLY", g, dirt), cin, lin(dirt_col))
    if drips:
        d = N.tex("drips", co, scale * 1.3, sc3=(scale * 1.3, scale * 1.3, scale * 0.45))
        cin = N.mixc(N.math("MULTIPLY", d, drips), cin, lin(dirt_col))
    r = rough
    if var or dirt:
        r = N.math("ADD", rough, N.math("MULTIPLY", g, 0.28 * max(dirt, 0.15)))
    if streak:
        s = N.tex("brushed", co, scale * 2.2)
        r = N.math("ADD", r, N.math("MULTIPLY", N.math("SUBTRACT", s, 0.5), streak))
        cc = N.add("ShaderNodeCombineColor")
        sv = N.math("MULTIPLY_ADD", N.math("SUBTRACT", s, 0.5), streak * 0.7, 1.0)
        for i in range(3):
            N.link(sv, cc.inputs[i])
        cin = N.mixc(1.0, cin, cc.outputs[0], "MULTIPLY")
    if scratch:
        s = N.tex("scratch", co, scale * 1.8)
        r = N.math("ADD", r, N.math("MULTIPLY", s, 0.35 * scratch))
        cin = N.mixc(N.math("MULTIPLY", s, 0.45 * scratch, clamp=True), cin, (0.85, 0.85, 0.85, 1))
    if hasattr(cin, "node"):
        N.link(cin, b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = cin
    if hasattr(r, "node"):
        N.link(N.math("MINIMUM", N.math("MAXIMUM", r, 0.03), 1.0), b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = r
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coat_rough
    b.inputs["Specular IOR Level"].default_value = spec
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
        b.inputs["IOR"].default_value = ior
    if bump:
        nm = N.add("ShaderNodeNormalMap")
        nm.inputs[0].default_value = bstr
        N.link(N.tex(bump, co, bscale), nm.inputs[1])
        N.link(nm.outputs[0], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Color"].default_value = lin(emit)
        b.inputs["Emission Strength"].default_value = estr
    _mat[name] = m
    return m


def glow(name, color, strength):
    if name in _mat:
        return _mat[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = Nodes(m.node_tree)
    N.n.clear()
    e = N.add("ShaderNodeEmission")
    e.inputs[0].default_value = lin(color)
    e.inputs[1].default_value = strength
    o = N.add("ShaderNodeOutputMaterial")
    N.link(e.outputs[0], o.inputs[0])
    _mat[name] = m
    return m


def picture(name, png, rough=0.6, emit=0.0, coat=0.0, alpha=False, wear=0.0, metal=0.0, bump=None, bstr=0.2, bscale=1.0):
    """A painted PNG on a UV-mapped surface."""
    if name in _mat:
        return _mat[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N = Nodes(m.node_tree)
    b = N.n["Principled BSDF"]
    t = N.add("ShaderNodeTexImage", image=image(png if os.path.isabs(png) else PNG + png, False), extension="EXTEND")
    c = t.outputs[0]
    if wear:
        co = N.add("ShaderNodeTexCoord").outputs["Object"]
        g = N.tex("grunge", co, 0.4)
        c = N.mixc(N.math("MULTIPLY", g, wear), c, lin("#4a3b30"))
    N.link(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Metallic"].default_value = metal
    if emit:
        N.link(c, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        N.link(t.outputs[1], b.inputs["Alpha"])
    if bump:
        co = N.add("ShaderNodeTexCoord").outputs["Object"]
        nm = N.add("ShaderNodeNormalMap")
        nm.inputs[0].default_value = bstr
        N.link(N.tex(bump, co, bscale), nm.inputs[1])
        N.link(nm.outputs[0], b.inputs["Normal"])
    _mat[name] = m
    return m


# ------------------------------------------------------------------ mesh builders
class Bag:
    """A collection to build into; every builder adds to the current bag."""
    cur = None

    def __init__(self, name, link=True):
        self.c = bpy.data.collections.new(name)
        if link:
            bpy.context.scene.collection.children.link(self.c)

    def __enter__(self):
        self.prev = Bag.cur
        Bag.cur = self.c
        return self

    def __exit__(self, *a):
        Bag.cur = self.prev

    def put(self, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, name="inst"):
        e = bpy.data.objects.new(name, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = self.c
        e.location = loc
        e.rotation_euler = [math.radians(a) for a in rot]
        e.scale = (scale,) * 3 if not isinstance(scale, (tuple, list)) else scale
        (Bag.cur or bpy.context.scene.collection).objects.link(e)
        return e


def link(o):
    (Bag.cur or bpy.context.scene.collection).objects.link(o)
    return o


def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    if scale is not None:
        o.scale = (scale,) * 3 if not isinstance(scale, (tuple, list)) else scale
    return o


def mesh(name, V, F, mat=None, smooth=None, uv=None, loc=(0, 0, 0), rot=(0, 0, 0), mats=None, mi=None, scale=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    if uv is not None:
        ul = me.uv_layers.new(name="UVMap")
        ul.data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    for m in (mats or ([mat] if mat else [])):
        me.materials.append(m)
    if mi is not None:
        me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update()
    if smooth is not None:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me)
    link(o)
    return place(o, loc, rot, scale)


_CV = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
_CF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def box(size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.012, seg=2, name="box"):
    key = ("box", tuple(round(s, 4) for s in size), bevel, seg, mat.name if mat else None)
    if key in _mesh:
        o = bpy.data.objects.new(name, _mesh[key])
        link(o)
    else:
        V = [(x * size[0] / 2, y * size[1] / 2, z * size[2] / 2) for x, y, z in _CV]
        o = mesh(name, V, _CF, mat, smooth=40)
        _mesh[key] = o.data
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = min(bevel, 0.45 * min(size))
        b.segments = seg
        b.limit_method = "ANGLE"
        b.harden_normals = True
    return place(o, loc, rot)


def cyl(r, h, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, n=32, r2=None, bevel=0.0, name="cyl", cap=True, seg=2):
    """Cylinder/cone along local z, centred."""
    r2 = r if r2 is None else r2
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V = [(r * math.cos(t), r * math.sin(t), -h / 2) for t in a] + [(r2 * math.cos(t), r2 * math.sin(t), h / 2) for t in a]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if cap:
        F += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    o = mesh(name, V, F, mat, smooth=35)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(50)
        b.harden_normals = True
    return place(o, loc, rot)


def rod(p, q, r, mat, n=12, name="rod"):
    """Cylinder between two points."""
    p, q = Vector(p), Vector(q)
    d = q - p
    o = cyl(r, d.length, mat=mat, n=n, name=name)
    o.location = (p + q) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def beam(p, q, w, h, mat, bevel=0.006, name="beam", roll=0.0):
    """Rectangular bar between two points."""
    p, q = Vector(p), Vector(q)
    d = q - p
    o = box((w, h, d.length), mat=mat, bevel=bevel, name=name)
    o.location = (p + q) / 2
    o.rotation_euler = (d.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_euler()
    return o


def ibeam(p, q, w, h, mat, t=0.03, name="ibeam", roll=0.0):
    p, q = Vector(p), Vector(q)
    d = q - p
    L = d.length
    key = ("ib", round(w, 3), round(h, 3), round(L, 3), t, mat.name)
    if key in _mesh:
        o = bpy.data.objects.new(name, _mesh[key])
        link(o)
    else:
        s = t * 0.6
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + t), (s / 2, -h / 2 + t), (s / 2, h / 2 - t), (w / 2, h / 2 - t), (w / 2, h / 2), (-w / 2, h / 2),
               (-w / 2, h / 2 - t), (-s / 2, h / 2 - t), (-s / 2, -h / 2 + t), (-w / 2, -h / 2 + t)]
        n = len(pts)
        V = [(x, y, -L / 2) for x, y in pts] + [(x, y, L / 2) for x, y in pts]
        F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        o = mesh(name, V, F, mat, smooth=30)
        _mesh[key] = o.data
    o.location = (p + q) / 2
    o.rotation_euler = (d.to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_euler()
    return o


def tube(pts, r, mat, cyclic=False, res=6, name="tube", smooth=True, u=10):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = res
    cu.resolution_u = u
    cu.use_fill_caps = True
    if smooth:
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p
            bp.handle_left_type = bp.handle_right_type = "AUTO"
    else:
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for bp, p in zip(sp.points, pts):
            bp.co = (*p, 1)
    sp.use_cyclic_u = cyclic
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    return link(o)


def ball(r, loc, mat, name="ball", seg=24, scale=None):
    V, F = [], []
    rings = seg // 2
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            V.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
    for i in range(rings):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            F.append((a, a + seg, b + seg, b))
    return mesh(name, V, F, mat, smooth=80, loc=loc, scale=scale)


def quad(w, h, loc, rot, mat, name="quad", nx=1, ny=1, warp=None):
    """UV-mapped sheet in the local xz plane facing -y (toward a camera that looks along +y)."""
    V, F, U = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            y = warp(u, v) if warp else 0.0
            V.append(((u - 0.5) * w, y, (v - 0.5) * h))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            F.append((a, a + 1, a + nx + 2, a + nx + 1))
            for (di, dj) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                U.append(((i + di) / nx, (j + dj) / ny))
    return mesh(name, V, F, mat, smooth=60 if warp else None, uv=U, loc=loc, rot=rot)


def rows_mesh(R, name, mats, mi_fn=None, closed=True, smooth=40, uv=False, flip=False):
    """Skin a grid of rows (each row = n points) into quads."""
    R = np.asarray(R, float)
    m, n = R.shape[:2]
    V = R.reshape(-1, 3)
    F, MI, U = [], [], []
    nn = n if closed else n - 1
    for i in range(m - 1):
        for j in range(nn):
            a, b = i * n + j, i * n + (j + 1) % n
            f = (a, b, b + n, a + n)
            F.append(f[::-1] if flip else f)
            MI.append(mi_fn(i, j) if mi_fn else 0)
            if uv:
                q = [(j / nn, i / (m - 1)), ((j + 1) / nn, i / (m - 1)), ((j + 1) / nn, (i + 1) / (m - 1)), (j / nn, (i + 1) / (m - 1))]
                U += q[::-1] if flip else q
    return mesh(name, V, F, smooth=smooth, mats=mats, mi=MI, uv=U if uv else None)


def curve_pts(ctrl, per=6):
    """Catmull-Rom through (y, r, ...) control tuples."""
    c = np.asarray(ctrl, float)
    out = []
    for i in range(len(c) - 1):
        p0 = c[max(i - 1, 0)]; p1 = c[i]; p2 = c[i + 1]; p3 = c[min(i + 2, len(c) - 1)]
        for k in range(per):
            t = k / per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(c[-1])
    return np.array(out)


# ------------------------------------------------------------------ render set-up
def camera(loc, target, lens=35, name="cam", roll=0.0, sensor=36):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = sensor
    cd.sensor_fit = "AUTO"
    cd.clip_end = 5000
    cd.clip_start = 0.02
    o = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(o)
    aim(o, loc, target, roll)
    bpy.context.scene.camera = o
    return o


def aim(o, loc, target, roll=0.0):
    loc, target = Vector(loc), Vector(target)
    o.location = loc
    q = (target - loc).to_track_quat("-Z", "Y")
    o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_euler()


def sun(direction, strength, color, angle=1.0, name="sun"):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = strength
    ld.color = lin(color)[:3]
    ld.angle = math.radians(angle)
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return o


def area(loc, target, size, power, color, name="area", spread=None, cam_vis=False):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.color = lin(color)[:3]
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size if isinstance(size, (tuple, list)) else (size, size)
    if spread:
        ld.spread = math.radians(spread)
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    aim(o, loc, target)
    o.visible_camera = cam_vis
    return o


def point(loc, power, color, r=0.05, name="pt"):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = power
    ld.color = lin(color)[:3]
    ld.shadow_soft_size = r
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return o


def spot(loc, target, power, color, deg=50, blend=0.4, r=0.05, name="spot"):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = power
    ld.color = lin(color)[:3]
    ld.spot_size = math.radians(deg)
    ld.spot_blend = blend
    ld.shadow_soft_size = r
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    aim(o, loc, target)
    return o


def world_gradient(horizon, zenith, ground, strength=1.0, cam=None):
    """Smooth sky: ground, horizon and zenith colours; cam = separate strength for what the lens sees."""
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    N = Nodes(w.node_tree)
    N.n.clear()
    co = N.add("ShaderNodeTexCoord").outputs["Generated"]
    sp = N.add("ShaderNodeSeparateXYZ")
    N.link(co, sp.inputs[0])
    up = N.ramp(sp.outputs[2], 0.0, 0.55)
    dn = N.ramp(sp.outputs[2], -0.12, 0.0)
    c = N.mixc(dn, lin(ground), N.mixc(up, lin(horizon), lin(zenith)))
    bg = N.add("ShaderNodeBackground")
    N.link(c, bg.inputs[0])
    if cam is None:
        bg.inputs[1].default_value = strength
    else:
        lp = N.add("ShaderNodeLightPath").outputs[0]
        N.link(N.math("ADD", N.math("MULTIPLY", lp, cam - strength), strength), bg.inputs[1])
    o = N.add("ShaderNodeOutputWorld")
    N.link(bg.outputs[0], o.inputs[0])
    return w


def cycles(w, h, spp=64, bounces=5, diffuse=3, glossy=3, trans=4, clamp=6.0, denoise=True, threads=0, pct=100):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.adaptive_min_samples = max(8, spp // 4)
    c.seed = 0
    c.max_bounces = bounces
    c.diffuse_bounces = diffuse
    c.glossy_bounces = glossy
    c.transmission_bounces = trans
    c.transparent_max_bounces = 12
    c.volume_bounces = 0
    c.sample_clamp_indirect = clamp
    c.sample_clamp_direct = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 0.8
    c.use_denoising = denoise
    if denoise:
        c.denoiser = "OPENIMAGEDENOISE"
        try:
            c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
            c.denoising_prefilter = "ACCURATE"
            c.denoising_quality = "HIGH"
        except Exception as e:
            print("denoise opts", e)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = pct
    sc.render.use_persistent_data = True
    sc.render.threads_mode = "FIXED" if threads else "AUTO"
    if threads:
        sc.render.threads = threads
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = False
    return sc


def render(path, fmt="PNG"):
    sc = bpy.context.scene
    sc.render.filepath = path
    sc.render.image_settings.file_format = fmt
    if fmt == "PNG":
        sc.render.image_settings.color_depth = "8"
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------ merging for fast ray tracing
def _grab(insts):
    V, N, UVs, LV, LS, LT, MI, mats = [], [], [], [], [], [], [], {}
    nv = nl = 0
    for ob, M in insts:
        try:
            me = ob.to_mesh()
        except RuntimeError:
            continue
        if me is None or len(me.polygons) == 0:
            ob.to_mesh_clear()
            continue
        M = np.array(M)
        a = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", a)
        co = a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        k = len(me.loops)
        lv = np.empty(k, np.int32)
        me.loops.foreach_get("vertex_index", lv)
        nn = np.empty(k * 3, np.float32)
        me.corner_normals.foreach_get("vector", nn)
        inv = np.linalg.inv(M[:3, :3])
        nn = nn.reshape(-1, 3) @ inv
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        p = len(me.polygons)
        ls = np.empty(p, np.int32); lt = np.empty(p, np.int32); mi = np.empty(p, np.int32)
        me.polygons.foreach_get("loop_start", ls)
        me.polygons.foreach_get("loop_total", lt)
        me.polygons.foreach_get("material_index", mi)
        uv = np.zeros((k, 2), np.float32)
        if me.uv_layers:
            u = np.empty(k * 2, np.float32)
            me.uv_layers[0].data.foreach_get("uv", u)
            uv = u.reshape(-1, 2)
        ms = [s.material for s in ob.material_slots] or list(me.materials) or [None]
        idx = np.array([mats.setdefault(m.name if m else "", len(mats)) for m in ms] or [0], np.int32)
        mi = idx[np.clip(mi, 0, len(idx) - 1)]
        if np.linalg.det(M[:3, :3]) < 0:
            pass
        V.append(co); N.append(nn); UVs.append(uv); LV.append(lv + nv); LS.append(ls + nl); LT.append(lt); MI.append(mi)
        nv += len(co); nl += k
        ob.to_mesh_clear()
    return (np.concatenate(V), np.concatenate(N), np.concatenate(UVs), np.concatenate(LV), np.concatenate(LS), np.concatenate(LT), np.concatenate(MI), list(mats)) if V else None


def _build(name, d):
    V, N, U, LV, LS, LT, MI, mats = d
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(LV)); me.loops.foreach_set("vertex_index", LV)
    me.polygons.add(len(LS)); me.polygons.foreach_set("loop_start", LS)
    try:
        me.polygons.foreach_set("loop_total", LT)
    except Exception:
        pass
    for m in mats:
        me.materials.append(bpy.data.materials.get(m) if m else None)
    me.polygons.foreach_set("material_index", MI)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.ravel())
    me.update(calc_edges=True)
    me.normals_split_custom_set(N.astype(np.float32))
    return me


def _special(o):
    return not (o.visible_camera and o.visible_diffuse and o.visible_glossy and o.visible_shadow)


def freeze_bag(bag):
    """Collapse a Bag (nested instances included) into one mesh object inside a fresh Bag."""
    tmp = bpy.data.scenes.new("tmp")
    tmp.collection.children.link(bag.c)
    vl = tmp.view_layers[0]
    vl.update()
    dg = vl.depsgraph
    insts = [(i.object.original.evaluated_get(dg) if False else i.object, i.matrix_world.copy()) for i in dg.object_instances if i.object.type in ("MESH", "CURVE")]
    d = None
    V = []
    # object_instances is an iterator with reused storage, so meshes are read inside a second pass
    parts = []
    for i in dg.object_instances:
        if i.object.type in ("MESH", "CURVE"):
            g = _grab([(i.object, i.matrix_world)])
            if g:
                parts.append(g)
    me = _build(bag.c.name + "_f", _merge(parts))
    bpy.data.scenes.remove(tmp)
    nb = Bag(bag.c.name + "_frozen", link=False)
    o = bpy.data.objects.new(me.name, me)
    nb.c.objects.link(o)
    return nb


def _merge(parts):
    mats = {}
    V, N, U, LV, LS, LT, MI = [], [], [], [], [], [], []
    nv = nl = 0
    for (v, n, u, lv, ls, lt, mi, ms) in parts:
        idx = np.array([mats.setdefault(m, len(mats)) for m in ms], np.int32)
        V.append(v); N.append(n); U.append(u); LV.append(lv + nv); LS.append(ls + nl); LT.append(lt); MI.append(idx[mi])
        nv += len(v); nl += len(lv)
    return np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(LV), np.concatenate(LS), np.concatenate(LT), np.concatenate(MI), list(mats)


def freeze_scene(name="static", keep=()):
    """Merge every ordinary object of the scene into one mesh; lights, cards, sky panes and `keep` stay separate."""
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    vl.update()
    dg = bpy.context.evaluated_depsgraph_get()
    keep = {o.name for o in keep}
    parts, drop = [], set()
    for i in dg.object_instances:
        o = i.object
        if o.type not in ("MESH", "CURVE"):
            continue
        root = i.parent.original if i.is_instance and i.parent else o.original
        if root.name in keep or _special(root):
            continue
        g = _grab([(o, i.matrix_world)])
        if g:
            parts.append(g)
        drop.add(root.name)
    me = _build(name, _merge(parts))
    for nm in drop:
        ob = bpy.data.objects.get(nm)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    print("frozen", name, "tris~", int((np.concatenate([p[5] for p in parts]) - 2).sum()), "parts", len(parts))
    return o


# ------------------------------------------------------------------ plates for the compositor
def set_cam(cam, over=1.0):
    """Match a comp.Cam (loc, target, lens, roll, W, H); over = overscan factor."""
    sc = bpy.context.scene
    o = sc.camera or camera(cam["loc"], cam["target"], cam["lens"])
    o.data.lens = cam["lens"]
    o.data.sensor_width = 36.0
    o.data.sensor_fit = "AUTO"
    aim(o, cam["loc"], cam["target"], cam.get("roll", 0.0))
    return o


def plate(path, transparent=False):
    """Render the current camera to a half-float EXR with a depth layer."""
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_z = True
    sc.render.film_transparent = transparent
    st = sc.render.image_settings
    try:
        st.media_type = "MULTI_LAYER_IMAGE"
    except Exception:
        pass
    st.file_format = "OPEN_EXR_MULTILAYER"
    st.color_mode = "RGBA"
    st.color_depth = "16"
    st.exr_codec = "ZIP"
    sc.render.filepath = path
    sc.render.use_file_extension = False
    bpy.ops.render.render(write_still=True)
