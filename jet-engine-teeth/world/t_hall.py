import sys, time
sys.path.insert(0, "/home/claude/jet/world")
from kit3d import *
import set_hall as H
t0 = time.time()
reset()
out, p = H.build(hero=True, hero_pos=(0.6, 1.6), hero_rot=-24)
H.lights(sun_e=20, fill=1.5, front=1.8, pend=1.2)
W_, H_, spp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
cycles(W_, H_, spp, bounces=4, diffuse=2, glossy=3)
bpy.context.scene.cycles.adaptive_threshold = 0.05
camera((0.3, -8.6, 1.25), (0.0, 2.0, 2.35), 32)
bpy.context.scene.view_settings.exposure = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
print("build", time.time() - t0, "objs", len(bpy.data.objects))
for k in range(2):
    t0 = time.time()
    bpy.context.scene.camera.location.x += 0.05 * k
    render(sys.argv[4].replace(".png", f"_{k}.png"))
    print("render", k, time.time() - t0)
