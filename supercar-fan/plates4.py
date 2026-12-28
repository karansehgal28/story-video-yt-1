"""Full-size key plates, resumable: plates4.py <scale> shot[@scale] ...   -> plates/<shot>/<k>.exr + .json {u, cam}.  Driving shots take their own scale from the plan (bg)."""
import json, os, sys, time; A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/car"]
import plan, sets4                                                       # plan first: the sets put the train folder in front of the path
D = "/home/claude/jet/car/plates"
for id in A[2:]:
    q = id.split("@"); id = q[0]; s = plan.S[id]; sc = float(q[1]) if len(q) > 1 else s.o.get("bg", float(A[1])); os.makedirs(f"{D}/{id}", exist_ok=True)
    for i, u in enumerate(s.keys):
        p = f"{D}/{id}/{i:02d}.exr"
        if os.path.exists(p): continue
        t = time.time(); c = sets4.render(s, u, int(round(540 * sc)) * 2, int(round(960 * sc)) * 2, None, p, quick=False); json.dump(dict(u=u, cam=c.key()), open(p[:-4] + ".json", "w")); print("PLATE", id, i, round(time.time() - t, 1), time.strftime("%H:%M:%S"), flush=True)
print("ALLDONE", flush=True)
