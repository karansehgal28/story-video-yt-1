"""Full-size key plates, resumable: plates.py <scale> shot ...   -> plates/<shot>/<k>.exr + .json {u, cam}"""
import json, os, sys, time; A = sys.argv; sys.argv = A[:1]
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import plan, sets
SC = float(A[1]); D = "/home/claude/jet/train/plates"; SPP = dict(shop=9, valley=14, cabin=14, cut=16, tea=16)
for id in A[2:]:
    q = id.split("@"); id = q[0]; sc = float(q[1]) if len(q) > 1 else SC; s = plan.S[id]; os.makedirs(f"{D}/{id}", exist_ok=True)
    for i, u in enumerate(s.keys):
        p = f"{D}/{id}/{i:02d}.exr"
        if os.path.exists(p): continue
        t = time.time(); c = sets.render(s, u, int(round(540 * sc)) * 2, int(round(960 * sc)) * 2, SPP[s.set], p, quick=False); json.dump(dict(u=u, cam=c.key()), open(p[:-4] + ".json", "w")); print("PLATE", id, i, round(time.time() - t, 1), time.strftime("%H:%M:%S"), flush=True)
print("ALLDONE", flush=True)
