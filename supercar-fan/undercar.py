"""Set: underneath the fan car, much roomier than the real thing: the floor above, the road below, daylight at the sides, the fan at the far end (-y)."""
import sys
sys.path[:0] = ["/home/claude/jet/car"]
from town import *
import town as TW, car3d, cliff


def build(quick=False):
    M = car3d.mats(); T = TW.mats(); asp = cliff.asphalt(); wh = surf("rline", "#f7f3e8", .6, dirt=.3, var=.05); fl = surf("uflo", "#343841", .75, metal=.05, coat=0, dirt=.15, var=.08); bl = surf("ublu", "#5a6270", .32, metal=.6, dirt=.1)
    box((14, 40, .2), (0, 0, -.10), mat=asp, bevel=0); [box((.11, 1.4, .006), (-.42, y, .003), mat=wh, bevel=0) for y in np.arange(-14, 12, 2.6)]
    # ceiling: panel, long ribs, a channel that opens toward the fan
    h = .80; yy = np.linspace(4.2, -2.75, 40); R = [[(x, y, h + .16 * ss(1.0, -2.6, y) * 0 + (.34 * ss(1.4, -2.4, y)) * math.exp(-(x / .52) ** 4) - .10 * ss(.75, 1.15, abs(x))) for x in np.linspace(-1.22, 1.22, 41)] for y in yy]; rows_mesh(R, "ceil", [fl], closed=False, smooth=50)
    for x in (-.98, -.72, .72, .98): beam((x, 4.2, h - .05), (x, -2.7, h - .05), .035, .09, bl, .008)
    for y in np.arange(3.8, -2.6, -.62): [box((.030, .03, .03), (x + .08, y, h - .02), mat=M["steel"], bevel=.004) for x in (-.72, .72)]; beam((-1.2, y, h - .035), (-.70, y, h - .035), .05, .04, bl, .006); beam((.70, y, h - .035), (1.2, y, h - .035), .05, .04, bl, .006)
    tube([(-.62, 4.0, h - .05), (-.60, 1.0, h - .05), (-.55, -1.0, h + .06), (-.50, -2.5, h + .14)], .035, M["gold"], res=8, u=3); tube([(.60, 4.0, h - .05), (.62, .6, h - .05), (.56, -1.2, h + .06), (.50, -2.5, h + .14)], .028, M["oran"], res=8, u=3)
    # wheels left and right
    for y in (.75, -2.0):
        for s in (-1, 1): b4 = set(bpy.data.objects); car3d.wheel(M, .50, .34, s, "w"); [setattr(o, "location", Vector(o.location) + Vector((s * 1.18, y, .50))) for o in bpy.data.objects if o not in b4]
    # the fan at the end, in a round mouth
    y0, z0, r = -2.9, .56, .52; q = [(y0 + .28, r + .10), (y0 + .22, r + .03), (y0 + .10, r), (y0 - .5, r)]; car3d.lathe(q, M["chrome"], "y", 96, name="mouth", smooth=50).location = (0, 0, z0)
    n = 72; th = np.linspace(0, 2 * math.pi, n + 1); V = []; F = []
    for t in th[:-1]: k = min(1.75 / max(1e-6, abs(math.cos(t))), 1.0 / max(1e-6, abs(math.sin(t)))); V += [((r + .06) * math.cos(t), y0 + .25, z0 + (r + .06) * math.sin(t)), (k * math.cos(t), y0 + .25, z0 + k * math.sin(t))]
    F = [(2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)) for i in range(n)]; mesh("wall", V, F, fl)
    e = car3d.blades(M); e.location = (0, y0, z0); e.scale = (r / car3d.FR,) * 3; car3d.lathe([(.16, .100), (.10, .118), (-.06, .118)], M["oran"], "y", 48, name="hub", smooth=60).location = (0, y0, z0); ball(.118, (0, y0 + .10, z0), M["oran"], seg=32)
    e.keyframe_insert("rotation_euler", frame=0); e.rotation_euler = (0, math.radians(360 * 2.2), 0); e.keyframe_insert("rotation_euler", frame=48); area((0, y0 - .8, z0), (0, 0, z0), 1.1, 60, "#bfeaff"); area((0, y0 + 1.1, h - .06), (0, y0, z0), .5, 9, "#9fe0ff")
    sky(1.1); L = sun(Vector((-.62, .18, -.55)).normalized(), 5.5, "#ffe9c6", 1.0); area((-2.2, .4, .45), (0, -.6, .35), 1.2, 60, "#e8f4ff"); area((2.2, .4, .45), (0, -.6, .35), 1.2, 90, "#fff0d8")
    sc = bpy.context.scene; sc.frame_set(24); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .9
    for o in bpy.data.objects:
        if o.parent == e: o.cycles.motion_steps = 4
    for fc in e.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(e.animation_data.action, "layers") else e.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    return (lambda v: None), dict(bounces=6, diffuse=3, glossy=4, thr=.06, spp=14)
