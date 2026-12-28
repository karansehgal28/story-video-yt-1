"""Tiny plates for trying out the acting: small4.py <scale> shot[:u,u..] ...  -> plates_s/<shot>/<k>.exr + .json"""
import json, os, sys, time; A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/car"]
import plan, sets4
D = "/home/claude/jet/car/plates_s"; sc = float(A[1])
for a in A[2:]:
    q = a.split(":"); id = q[0]; s = plan.S[id]; os.makedirs(f"{D}/{id}", exist_ok=True)
    for i, u in enumerate([float(x) for x in q[1].split(",")] if len(q) > 1 else [.5]):
        p = f"{D}/{id}/{i:02d}.exr"
        if os.path.exists(p): continue
        t = time.time(); c = sets4.render(s, u, int(round(540 * sc)) * 2, int(round(960 * sc)) * 2, 6, p, quick=True, thr=.12); json.dump(dict(u=u, cam=c.key()), open(p[:-4] + ".json", "w")); print("SMALL", id, i, round(time.time() - t, 1), time.strftime("%H:%M:%S"), flush=True)
print("ALLDONE", flush=True)
