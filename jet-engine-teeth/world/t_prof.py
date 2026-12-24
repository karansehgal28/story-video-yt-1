import sys, time
sys.path.insert(0, "/home/claude/jet/world")
from kit3d import *
import set_hall as H
reset()
out, p = H.build(hero=True, hero_pos=(0.6, 1.6), hero_rot=-24)
H.lights(sun_e=20, fill=1.5, front=1.8, pend=1.2)
sc = cycles(640, 480, 8, bounces=4, diffuse=2, glossy=3)
c = sc.cycles
cam = camera((0.3, -8.6, 1.25), (0.0, 2.0, 2.35), 32)
def go(tag):
    cam.location.x += 0.01
    t0 = time.time(); render("/tmp/prof.png"); print("TIME", tag, round(time.time() - t0, 2), flush=True)
c.use_adaptive_sampling = False
c.use_denoising = False
c.samples = 1; go("warm 1spp nodn")
go("1spp nodn")
c.samples = 8; go("8spp nodn")
c.samples = 16; go("16spp nodn")
c.use_denoising = True; c.samples = 1; go("1spp dn acc high")
c.denoising_prefilter = "FAST"; go("1spp dn fast high")
c.denoising_prefilter = "NONE"; c.denoising_quality = "BALANCED"; go("1spp dn none balanced")
c.use_denoising = False; c.samples = 8
c.use_fast_gi = True; c.fast_gi_method = "REPLACE"; c.ao_bounces_render = 1; go("8spp fastgi")
c.use_fast_gi = False; c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 2; go("8spp b2")
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 3
c.use_light_tree = False; go("8spp no lighttree")
