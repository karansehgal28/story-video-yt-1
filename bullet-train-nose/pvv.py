"""Small previews straight from plan.py:  pvv.py W H spp id[:u] ...  -> pv/p<id>.exr"""
import sys, time; A = sys.argv; sys.argv = A[:1]
sys.path[:0] = ["/home/claude/jet/train", "/home/claude/jet/world"]
import sets, plan
W, H, spp = map(int, A[1:4])
for a in A[4:]:
    i, u = (a.split(":") + ["0.5"])[:2]; t = time.time(); sets.render(plan.S[i], float(u), W, H, spp, f"/home/claude/jet/train/pv/p{i}.exr", quick=W < 600, thr=0.09); print("DONE", i, round(time.time() - t, 1), flush=True)
