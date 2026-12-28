"""Small looks at pictures of the plan: pvs.py W H spp id[:u] ...  -> pv/p<id>.png (also :a :b for start and end)"""
import sys, time; A = sys.argv; sys.argv = A[:1]; sys.path[:0] = ["/home/claude/jet/car"]
import plan, sets4
for a in A[4:]:
    q = a.split(":"); s = plan.S[q[0]]; u = float(q[1]) if len(q) > 1 else .5; t = time.time(); sets4.render(s, u, int(A[1]), int(A[2]), int(A[3]), "/home/claude/jet/car/pv/p%s.png" % a.replace(":", "_"), quick=True, thr=.12, still=True); print("PV", a, round(time.time() - t, 1), flush=True)
