"""How much is left to render."""
import json, os, sys
sys.path.insert(0, "/home/claude/jet/shots")
import defs
J = "/home/claude/jet/"
LAY = {"05": "05E", "07": "07J", "35": "35M", "23a": "23aL", "24a": "24aL", "30a": "30aL"}
ex = json.load(open(J + "shots/extras.json"))
tot = done = 0; left = {}
for s in defs.ORDER:
    if s.id == "34b": continue
    P = [f"{J}plates/{s.id}/{k:02d}.json" for k in range(len(s.keys))] if s.set != "clouds" else []
    P += [f"{J}plates/{s.id}/x{int(round(t * 100)):05d}.json" for t in ex.get(s.id, [])]
    if s.id in LAY: P += [f"{J}plates/{LAY[s.id]}/{k:02d}.json" for k in range(len(defs.LAYK.get(LAY[s.id], s.keys)))]
    n = sum(os.path.exists(p) for p in P); tot += len(P); done += n
    if n < len(P): left[s.id] = len(P) - n
fr = len([f for f in os.listdir(J + "frames") if f.endswith(".png") and "part" not in f])
print(f"plates {done}/{tot}, frames {fr}/1916"); print("left:", " ".join(f"{k}:{v}" for k, v in left.items()))
