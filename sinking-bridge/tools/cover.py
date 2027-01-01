"""Does the plate reach past the edges of the picture at every moment?  Prints the worst shortfall per shot (percent of the frame width), also halfway in depth."""
import sys; sys.path[:0] = ["/home/claude/jet/bridge"]
import numpy as np, plan, json, glob
def plates(s):
    o = []
    for p in sorted(glob.glob(f'/home/claude/jet/bridge/plates/{s.id}/*.json')): q = json.load(open(p))['cam']; o.append(plan.Cam(np.array(q['loc']), np.array(q['target']), q['lens'], q['W'], q['H'], q['roll']))
    return o or [s.key_cam(u) for u in s.keys]
def pj(c, P): d = P - c.loc; z = d @ c.f; return c.cx + c.fpx * (d @ c.r) / z, c.cy - c.fpx * (d @ c.u) / z, z
only = sys.argv[1:]
for s in plan.ORDER:
    if s.set in ("storm", "grey", "clear", "wrap") or (only and s.id not in only): continue
    K = plates(s); l, g, f = s.pose(.5); D = np.linalg.norm(g - l); o = []
    for u in np.linspace(0, 1, 9):
        c = s.camera(s.t0 + u * (s.t1 - s.t0)); w = 0
        E = [(x, y) for x in np.linspace(0, c.W, 9) for y in np.linspace(0, c.H, 13) if x in (0, c.W) or y in (0, c.H)]
        for m in (.8, 1.5, 4, 50):
            for x, y in E:
                P = c.loc + D * m * (c.f + c.r * (x - c.cx) / c.fpx - c.u * (y - c.cy) / c.fpx); best = 1e9
                for k in K: a, b, z = pj(k, P); q = max(-a, a - k.W, -b, b - k.H) * (c.W / k.W); best = min(best, q)
                w = max(w, best)
        o.append(w / c.W * 100)
    print(f"{s.id:4s} {len(K)} keys  " + " ".join(f"{q:4.1f}" for q in o), "  <--" if max(o) > .6 else "")
