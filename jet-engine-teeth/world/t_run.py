import sys, time, json
sys.path.insert(0, "/home/claude/jet/world"); sys.path.insert(0, "/home/claude/jet/comp")
from kit3d import *
import set_runway as R
reset()
t0 = time.time()
p, M = R.build()
R.meter_stand(p, -3.2, -17.0, -10)
R.lights()
cycles(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), bounces=4, diffuse=2, glossy=3)
bpy.context.scene.cycles.adaptive_threshold = 0.05
bpy.context.scene.view_settings.exposure = 0.3
print("BUILD", time.time() - t0)
cams = [((-13, -44, 1.7), (14, 40, 6.5), 26), ((14.5, -9.5, 1.6), (9.6, 4, 3.0), 30), ((-6, -26, 1.5), (-3.0, 0, 4.2), 30), ((26, -6, 1.1), (9.9, 3, 2.7), 35)]
for i in map(int, sys.argv[4].split(",")):
    loc, tgt, lens = cams[i]
    set_cam(dict(loc=loc, target=tgt, lens=lens))
    t0 = time.time(); render(f"/tmp/run{i}.png"); print("RENDER", i, round(time.time() - t0, 1), flush=True)
