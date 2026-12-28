"""The fan's blades once, seen straight from behind -> tex/blades.exr (transparent).  The film turns and blurs this picture."""
import sys
sys.path[:0] = ["/home/claude/jet/car"]
import sets4
from kit3d import *
import bpy, car3d
reset(); M = car3d.mats(); car3d.blades(M); world_gradient("#dcebf6", "#a8cbe6", "#a89a86", .9); sun((-.35, .75, -.60), 3.4, "#fff0d8", .8); area((-1.4, -4.2, 1.9), (0, car3d.FY, car3d.FZ), 1.6, 60, "#fff4e4")
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = 2 * car3d.FR * 1.03; o = bpy.data.objects.new("c", cd); link(o); o.location = (0, -5, car3d.FZ); o.rotation_euler = (math.radians(90), 0, 0); bpy.context.scene.camera = o; cycles(900, 900, 40, 5, 2, 4, 2); plate("/home/claude/jet/car/tex/blades.exr", transparent=True)
