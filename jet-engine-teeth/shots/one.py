"""Make single frames: one.py <out.jpg> t1,t2,... [scale]  (side by side)"""
import sys, time
sys.path.insert(0, "/home/claude/jet/shots")
import film, act, defs, numpy as np, cv2
sc = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
W, H = int(1080 * sc), int(1920 * sc)
o = []
for t in map(float, sys.argv[2].split(",")):
    a = time.time(); s = defs.at(t); f = film.F(s, t, W, H)
    o.append(film.frame(f, act.ACT[s.id])); print(s.id, t, round(time.time() - a, 2), flush=True)
film.save(np.concatenate(o, 1), sys.argv[1])
