"""Extra plates for moments where the camera sees round a corner. render_extra.py ; reads shots/extras.json {id: [times along the path]}"""
import sys, time, os, json
sys.path.insert(0, "/home/claude/jet/shots"); sys.path.insert(0, "/home/claude/jet/world")
import defs, scene
from kit3d import *
EX = json.load(open("/tmp/hk_extras.json"))
sub = ""
SPP = dict(hall=8, cell=10, runway=12, tower=12, cockpit=20, assembly=9, office=14, corridor=12, crane=24, airliner=24, desk=24, lever=24)
built = None
for name in ("hall", "cell", "corridor", "office", "assembly", "runway", "tower", "cockpit"):
    for id in [k for k in EX if defs.S[k].set == name]:
        s = defs.S[id]
        d = f"/tmp/hk/{id}"
        for t in EX[id]:
            out = f"{d}/x{int(round(t * 100)):05d}.exr"
            if os.path.exists(out):
                continue
            key = (name, s.var if name == "tower" else None)
            if built != key:
                pick, q = scene.build(name, s.var); built = key
            var = ("cutA" if t < 0.4001 else "cut") if id == "01" else "base" if name == "cockpit" else s.var
            pick(var)
            c = s.camera(t, 288, 512, over=1.0001)
            cycles(c.W, c.H, 3, bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"])
            bpy.context.scene.cycles.adaptive_threshold = q["thr"]
            k = c.key(); k.update(loc=scene.to_world(name, k["loc"], s.var), target=scene.to_world(name, k["target"], s.var))
            set_cam(k)
            a = time.time(); plate(out + ".part", transparent=False); os.replace(out + ".part", out)
            json.dump(dict(t=t, cam=c.key()), open(out[:-4] + ".json", "w"))
            print("KEY", id, "x", "%.2f" % t, "%.1fs" % (time.time() - a), time.strftime("%H:%M:%S"), flush=True)
print("DONE extras", flush=True)
