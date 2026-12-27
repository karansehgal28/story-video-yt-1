"""Renders the finished frames of every picture whose plates and trains are complete. worker3.py <out dir> [shots, comma separated]
Several can run side by side: each frame is claimed with a lock file. SEG=k/n lets them start in different parts of the film, so each one opens fewer plates."""
import os, sys, time

os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/train")
import cv2
import make3, moves, plan

T3 = "/home/claude/jet/train/"; out = sys.argv[1]; only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None; os.makedirs(out, exist_ok=True); cv2.setNumThreads(int(os.environ.get("TH", "1")))


def ready():
    r = set(); lay = os.environ.get("LAY", T3 + "layers")
    for s in plan.ORDER:
        P = [f"{T3}plates/{s.id}/{k:02d}.json" for k in range(len(s.keys))]
        if s.id == "47": P += [f"{T3}plates/47h/{k:02d}.json" for k in range(len(plan.X47.keys))]
        if s.id in moves.M: P.append(f"{lay}/{s.id}/done")
        if all(os.path.exists(p) for p in P) and (only is None or s.id in only): r.add(s.id)
    return r


def order(N):
    k, n = (int(q) for q in os.environ.get("SEG", "0/1").split("/")); todo = [i for i in range(N) if not os.path.exists(f"{out}/{i:05d}.png")]; a = todo[len(todo) * k // n] if todo else 0; return list(range(a, N)) + list(range(a))


def fresh(t0=time.time(), src=("act3", "act3b", "film3", "fx3", "make3", "plan", "moves", "cast3", "cast4")):
    """Start again with the new code when a picture was changed."""
    if max(os.path.getmtime(f"{T3}{q}.py") for q in src) > t0: time.sleep(2); os.execv(sys.executable, [sys.executable] + sys.argv)


if __name__ == "__main__":
    N = make3.N; ND = {i: make3.need(i) for i in range(N)}
    while True:
        r = ready(); did = left = 0
        for i in order(N):
            p = f"{out}/{i:05d}.png"
            if os.path.exists(p) or (only is not None and not all(q in only for q in ND[i])): continue
            left += 1
            if not all(q in r for q in ND[i]): continue
            try: os.close(os.open(p + ".lock", os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            a = time.time()
            try:
                cv2.imwrite(p + ".part.png", make3.grain(make3.picture(i), i)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(p + ".part.png", p)
            finally: os.remove(p + ".lock")
            did += 1; print(i, ND[i], "%.2fs" % (time.time() - a), flush=True)
            if did % 8 == 0: fresh(); r = ready()
        if left == 0: break
        if did == 0: time.sleep(8); fresh()
    print("FINISHED", flush=True)
