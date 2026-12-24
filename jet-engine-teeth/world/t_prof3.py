import sys, time
sys.path.insert(0, "/home/claude/jet/world")
from kit3d import *
import set_hall as H
reset()
out, p = H.build(hero=True, hero_pos=(0.6, 1.6), hero_rot=-24)
H.lights(sun_e=20, fill=1.5, front=1.8, pend=1.2)
t0 = time.time(); freeze_scene(); print("TIME freeze", time.time() - t0)
sc = cycles(640, 480, 4, bounces=4, diffuse=2, glossy=3)
c = sc.cycles
cam = camera((0.3, -8.6, 1.25), (0.0, 2.0, 2.35), 32)
sc.view_settings.exposure = 0.5
def go(tag, f="/tmp/prof.png"):
    cam.location.x += 0.01
    t0 = time.time(); render(f); print("TIME", tag, round(time.time() - t0, 2), flush=True)
c.use_adaptive_sampling = False
c.use_denoising = False
c.samples = 1; go("warm")
c.samples = 4; go("4spp base")
c.samples = 8; go("8spp base")
c.use_denoising = True; c.samples = 16; go("16 dn", "/tmp/h3.png")
