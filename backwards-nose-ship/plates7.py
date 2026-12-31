"""Key plates, resumable: plates6.py <scale> <folder plates|plates_s> shot[:u,u..] ...   -> <folder>/<shot>/<k>.exr + .json {u, cam}.   Small ones (plates_s) are for trying out the acting."""
import json, os, sys, time; A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/ship"]
import plan, sets7
sc, small = float(A[1]), A[2] == "plates_s"; D = "/home/claude/jet/ship/" + A[2]
for a in sorted(A[3:], key=lambda a: plan.S[a.split(":")[0]].set):
    q = a.split(":"); id = q[0]; s = plan.S[id]; us = [float(x) for x in q[1].split(",")] if len(q) > 1 else ([.5] if small else s.keys)
    if s.set in ("storm", "grey", "clear", "wrap"): continue
    os.makedirs(f"{D}/{id}", exist_ok=True)
    for i, u in enumerate(us):
        p = f"{D}/{id}/{i:02d}.exr"
        if os.path.exists(p): continue
        t = time.time(); c = sets7.render(s, u, int(round(540 * sc)) * 2, int(round(960 * sc)) * 2, 6 if small else None, p, quick=False, thr=.12 if small else None); json.dump(dict(u=u, cam=c.key()), open(p[:-4] + ".json", "w")); print("PLATE", id, i, round(time.time() - t, 1), time.strftime("%H:%M:%S"), flush=True)
print("ALLDONE", flush=True)
