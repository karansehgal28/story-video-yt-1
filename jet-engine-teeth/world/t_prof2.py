import sys, time
sys.path.insert(0, "/home/claude/jet/world")
from kit3d import *
import set_hall as H
reset()
out, p = H.build(hero=True, hero_pos=(0.6, 1.6), hero_rot=-24)
H.lights(sun_e=20, fill=1.5, front=1.8, pend=1.2)
sc = cycles(640, 480, 4, bounces=4, diffuse=2, glossy=3)
c = sc.cycles
cam = camera((0.3, -8.6, 1.25), (0.0, 2.0, 2.35), 32)
def go(tag):
    cam.location.x += 0.01
    t0 = time.time(); render("/tmp/prof.png"); print("TIME", tag, round(time.time() - t0, 2), flush=True)
c.use_adaptive_sampling = False
c.use_denoising = False
c.samples = 1; go("warm")
c.samples = 4; go("4spp base")
vl = bpy.context.view_layer
m = bpy.data.materials.new("ov"); m.use_nodes = True
vl.material_override = m
go("4spp override (sync)"); go("4spp override")
vl.material_override = None
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "POINT":
        o.hide_render = True
go("no points (sync)"); go("4spp no points")
c.max_bounces = 0; go("4spp 0 bounces")
c.max_bounces = 1; c.diffuse_bounces=1; c.glossy_bounces=1; go("4spp 1 bounce")
