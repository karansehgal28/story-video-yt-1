"""Where does the moving camera see something no plate has photographed? holes.py ids [step]"""
import os, sys
sys.path.insert(0, "/home/claude/jet/shots")
import numpy as np, cv2
import defs, film, warp
from warp import _splat, _gather, _fill_depth, pack
cv2.setNumThreads(2)
W, H = 270, 480


def holes(k, t, cam):
    ks = k.k; i = 0
    while i < len(ks) - 1 and ks[i + 1]["t"] <= t:
        i += 1
    pair = [ks[i]] if i == len(ks) - 1 else [ks[i], ks[i + 1]]
    zs = [_splat(q["z"], pack(q["cam"], q["off"]), pack(cam, np.zeros(3)), W, H, np.float32(k.far)) for q in pair]
    zF = zs[0] if len(zs) == 1 else np.minimum(zs[0], zs[1])
    zF = _fill_depth(zF, k.far); zFm = cv2.erode(zF, np.ones((5, 5), np.uint8))
    den = 0
    for q in pair:
        c, v = _gather(q["C"], q["z"], q["zm"], zF, zFm, pack(q["cam"], q["off"]), pack(cam, np.zeros(3)), 0.03, np.float32(k.far)); den = den + v
    m = ((den < 1e-4) & (zF < 300)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))          # thin cracks heal invisibly; only count real gaps
    return m


if __name__ == "__main__":
    st = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    for id in sys.argv[1].split(","):
        s = defs.S[id]
        if os.environ.get("HK"):
            film.PL = "/tmp/hk"
        k = film.keys(id)
        o = []
        for f in range(int(round(s.t0 * 30)), int(round(s.t1 * 30)), st):
            t = f / 30; m = holes(k, s.tw(t), s.camera(s.tw(t), W, H, ts=t)); o.append((100 * m.mean(), round(s.tw(t), 2), round(t, 2)))
        o2 = sorted(o, reverse=True)
        print(id, "worst %.2f%% at path %.2f (time %.2f)" % o2[0], "| all:", " ".join("%.1f" % q[0] for q in o), "| keys", [round(q["t"], 2) for q in k.k], flush=True)
