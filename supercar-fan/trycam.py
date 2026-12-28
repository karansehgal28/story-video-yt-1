"""Quick looks at a set through other lenses: trycam.py <shot> <out.jpg> "x,y,z;tx,ty,tz;lens" ..."""
import json, sys, time; A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/car"]
import plan, sets4, os
s = plan.S[A[1]]; P = []
for i, c in enumerate(A[3:]):
    a, b, l = c.split(";"); a, b = [tuple(float(v) for v in q.split(",")) for q in (a, b)]; s.cam = [(0, a, b, float(l)), (1, a, b, float(l))]; p = f"/tmp/try_{A[1]}_{i}.exr"; t = time.time(); sets4.render(s, .5, 300, 534, 5, p, quick=True, thr=.15); P.append(p); print("TRY", i, round(time.time() - t, 1), flush=True)
print("TRYDONE", flush=True)
