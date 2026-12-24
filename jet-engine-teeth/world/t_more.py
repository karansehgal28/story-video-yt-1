import sys, time
sys.path.insert(0, "/home/claude/jet/world")
from kit3d import *
import sets_more as S
which, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
C = dict(
    cell=[((-1.9, -4.6, 1.75), (0.45, 3.4, 3.05), 30)],
    assembly=[((-19.5, 27.0, 2.2), (-6.6, 5.0, 6.4), 24)],
    office=[((0.35, -5.2, 2.05), (0.0, 0, 2.45), 38)],
    clouds=[((0, -58, 6), (0, 60, -2), 30)],
    corridor=[((0.6, -5.2, 1.75), (0.0, 0, 2.35), 32)],
    cockpit=[((0.10, -1.72, 0.86), (0.0, 0.0, 0.80), 34)],
    cab=[((0.1, -3.5, 1.55), (0.0, 1.5, 1.75), 28)],
)
reset(); t0 = time.time()
if which == "cell": S.test_cell(len(sys.argv) > 5)
elif which == "cab": S.tower_cab(); S.tower_lights()
else: getattr(S, which)()
cycles(w, h, spp, bounces=5, diffuse=3, glossy=3)
bpy.context.scene.cycles.adaptive_threshold = 0.05
bpy.context.scene.view_settings.exposure = 0.3
print("BUILD", which, round(time.time() - t0, 1), flush=True)
for i, (l, t, f) in enumerate(C[which]):
    set_cam(dict(loc=l, target=t, lens=f)); t0 = time.time(); render(f"/tmp/m_{which}{i}.png"); print("RENDER", which, round(time.time() - t0, 1), flush=True)
