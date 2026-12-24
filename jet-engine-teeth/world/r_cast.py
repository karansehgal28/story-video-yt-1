import sys, time
sys.path.insert(0, "/home/claude/jet/world"); sys.path.insert(0, "/home/claude/jet/comp")
from kit3d import *
import set_hall as H
import json
W_, H_, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
reset()
o, p = H.build(hero=True, hero_pos=(0.55, 1.5), hero_rot=-27)
def podium(x0, x1, y0, y1, h):
    from props3d import P
    q = P()
    box((x1 - x0, y1 - y0, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, h - 0.025), mat=q["steel"], bevel=0.008)
    box((x1 - x0 - 0.06, y1 - y0 - 0.06, h - 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, (h - 0.05) / 2), mat=q["dteal"], bevel=0.01)
    hz = picture("hazard", "hazard.png", 0.5, wear=0.35)
    n = 4
    w = (x1 - x0 - 0.1) / n
    for k in range(n):
        quad(w, 0.13, (x0 + 0.05 + w * (k + 0.5), y0 - 0.002, h - 0.115), (0, 0, 0), hz)
    for k in range(14):
        cyl(0.012, 0.012, (x0 + 0.12 + k * (x1 - x0 - 0.24) / 13, y0 + 0.028, 0.10), (90, 0, 0), q["steel"], 10)


podium(-2.75, 2.75, -3.42, -2.45, 0.44)
H.lights(sun_e=34, fill=1.25, front=1.5, pend=1.6)
cycles(W_, H_, spp, bounces=5, diffuse=3, glossy=3)
bpy.context.scene.cycles.adaptive_threshold = 0.03
c = json.load(open("/home/claude/jet/comp/cast_cam.json"))
set_cam(c)
t0 = time.time()
plate(out)
print("RENDER", time.time() - t0)
