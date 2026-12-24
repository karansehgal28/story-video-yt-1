"""Full-size key plates. render_keys.py <set> [ids] ; resumes, skips what exists."""
import sys, time, os, json
sys.path.insert(0, "/home/claude/jet/shots"); sys.path.insert(0, "/home/claude/jet/world")
import defs, scene
from kit3d import *
name = sys.argv[1]
# layers rendered by themselves on clear film: (shot, folder suffix)
LAY = dict(crane=(["05"], "E"), airliner=(["07"], "J"), desk=(["35"], "M"), lever=(["23a", "24a", "30a"], "L"))
sub = LAY[name][1] if name in LAY else ""
setn = "cockpit" if name == "lever" else name
ids = LAY[name][0] if name in LAY else sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "all" else [s.id for s in defs.ORDER if s.set == name]
SPP = dict(hall=8, cell=10, runway=12, tower=12, cockpit=20, assembly=9, office=14, corridor=12, crane=24, airliner=24, desk=24, lever=24)[name]
pick = None; last = None
for id in ids:
    s = defs.S[id]
    d = f"/home/claude/jet/plates/{id}{sub}"; os.makedirs(d, exist_ok=True)
    for i, t in enumerate(defs.LAYK.get(id + sub, s.keys)):
        out = f"{d}/{i:02d}.exr"
        if os.path.exists(out):
            continue
        if pick is None or (name == "tower" and last != s.var):
            pick, q = scene.build(setn, s.var); last = s.var
        var = s.var
        if id == "01":
            var = "cutA" if t < 0.4001 else "cut"
        if name in ("lever", "cockpit"):
            var = "lever" if sub else "base"
        pick(var)
        c = s.camera(t, over=defs.OV)
        cycles(c.W, c.H, SPP, bounces=q["bounces"], diffuse=q["diffuse"], glossy=q["glossy"])
        bpy.context.scene.cycles.adaptive_threshold = q["thr"]
        k = c.key(); k.update(loc=scene.to_world(name, k["loc"], s.var), target=scene.to_world(name, k["target"], s.var))
        if id + sub in defs.LAYOFF:
            o = defs.LAYOFF[id + sub](t)            # moving the lens down is the same as lifting the engine
            k.update(loc=[p - q for p, q in zip(k["loc"], o)], target=[p - q for p, q in zip(k["target"], o)])
        set_cam(k)
        a = time.time(); plate(out + ".part", transparent=bool(sub)); os.replace(out + ".part", out)
        json.dump(dict(t=t, cam=c.key()), open(f"{d}/{i:02d}.json", "w"))
        print("KEY", id, i, "%.2f" % t, "%.1fs" % (time.time() - a), time.strftime("%H:%M:%S"), flush=True)
print("DONE", name, flush=True)
