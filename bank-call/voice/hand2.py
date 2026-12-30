"""Second pass: same recording and script, now with a sensible length for every sound (segment model), line by line."""
import json, re, sys, subprocess
import numpy as np
import hand as H
from hand import D, V, SON, SIB, FR, LONG, LINES


def pauses(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=noise=-38dB:d=0.085", "-f", "null", "-"], capture_output=True, text=True).stderr; a = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]; b = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]; return list(zip(a, b))


def main(path, first, out):
    x, E, S, M = H.feats(path); n = len(E); f = np.arange(257) * H.SR / 512; P = S + 1e-9; hi = np.log(P[:, f > 3800].sum(1) / P[:, (f > 100) & (f < 1500)].sum(1)); e = (E - np.percentile(E, 3)) / (np.percentile(E, 97) - np.percentile(E, 3)); Hn = (hi - np.median(hi)) / hi.std()
    C = H.dct(M, axis=1, norm="ortho")[:, :13]; d = np.zeros_like(C); d[2:-2] = (2 * (C[4:] - C[:-4]) + C[3:-1] - C[1:-3]) / 10; X = np.concatenate([C, d * 2.5], 1); X = (X - X.mean(0)) / X.std(0)
    W0 = json.load(open(first)); PA = pauses(path); L = []
    for i in range(len(LINES)):                                           # each line lies between two real pauses
        q = [w for w in W0 if w[0] == i]; a, b = q[0][2], q[-1][3]; A = [p for p in PA if p[1] - p[0] > .19]; s = 0.0 if i == 0 else min(A, key=lambda p: abs(p[1] - a))[1]; t = n * .01 if i == len(LINES) - 1 else min(A, key=lambda p: abs(p[0] - b))[0]; L.append((s, t))
    print(L)
    mean = lambda p: (.125 if p in LONG else .080) if p in V else .058 if p in SON else .095 if p in SIB else .062 if p in FR else .068
    units, segs = [], []
    for i, l in enumerate(LINES):
        u = []; W = l.split()
        for j, w in enumerate(W):
            ps = D[re.sub(r"[^a-z']", "", w.lower())]; end = w[-1] in ",." 
            for k, p in enumerate(ps): u.append((p, j, mean(p) * ((1.45 if k >= len(ps) - 2 else 1.1) if end else 1.0), 0))
            if j < len(W) - 1: u.append(("sil", j, .12 if end else .03, 1 if end else 2))
        units.append(u)
    g = lambda v, m, s: -.5 * ((v - m) / s) ** 2 - np.log(s)
    def cls(p): return "sil" if p == "sil" else "v" if p in V else "son" if p in SON else "sib" if p in SIB else "fr" if p in FR else "stop"
    lp = dict(sil=g(e, .03, .08) + g(Hn, 0, 1.5), v=g(e, .85, .16) + g(Hn, -.5, .55), son=g(e, .70, .20) + g(Hn, -.6, .6), sib=g(e, .55, .18) + g(Hn, 2.2, .8), fr=g(e, .45, .22) + g(Hn, .5, .9), stop=g(e, .42, .25) + g(Hn, .3, 1.1)); names = sorted({p for u in units for p, *_ in u}); par = None; res = None
    for it in range(9):
        em = {}
        for p in names:
            for q in range(3):
                b = lp[cls(p)] * (1.0 if par is None else .35)
                if par is not None: m, v = par[p, q]; b = b + .45 * -.5 * (((X - m) ** 2 / v) + np.log(v)).sum(1)
                em[p, q] = np.concatenate([[0], np.cumsum(b)])
        res = []; tot = 0
        for (s, t), u in zip(L, units):
            a, b = int(round(s * 100)), min(n, int(round(t * 100)) + 1); m = b - a; full = sum(q[2] for q in u if q[0] != "sil"); rate = m * .01 / full; T = np.full((len(u) + 1, m + 1), -1e18); BK = np.zeros((len(u) + 1, m + 1), int); T[0, 0] = 0
            for k, (p, j, md, kind) in enumerate(u):
                mx = max(3, int(100 * md * rate * 3.2)) if kind == 0 else 40
                if kind: T[k + 1] = T[k] - (3.0 if kind == 1 else 0); BK[k + 1] = 0                       # a pause may be left out
                for d_ in range(2 if kind == 0 else 4, mx + 1):
                    if d_ > m: break
                    st = np.arange(0, m - d_ + 1); c1, c2 = d_ // 3, 2 * d_ // 3; A = a + st; sc = (em[p, 0][A + c1] - em[p, 0][A]) + (em[p, 1][A + c2] - em[p, 1][A + c1]) + (em[p, 2][A + d_] - em[p, 2][A + c2])
                    sc = sc - (1.9 * (np.log(d_ * .01 / (md * rate)) / .40) ** 2 if kind == 0 else (4.0 if kind == 1 else 14.0)); v = T[k, st] + sc; e_ = st + d_; w = v > T[k + 1, e_]; T[k + 1, e_] = np.where(w, v, T[k + 1, e_]); BK[k + 1, e_] = np.where(w, d_, BK[k + 1, e_])
            t_ = m; q = []; tot += T[-1, m]
            for k in range(len(u), 0, -1): d_ = BK[k, t_]; q.append((u[k - 1][0], u[k - 1][1], a + t_ - d_, a + t_)); t_ -= d_
            res.append(q[::-1])
        acc = {}
        for q in res:
            for p, j, s, t in q:
                if t > s:
                    d_ = t - s; [acc.setdefault((p, r), []).append(X[s + r * d_ // 3:s + (r + 1) * d_ // 3]) for r in range(3)]
        par = {}
        for p in names:
            for r in range(3): Q = np.concatenate(acc.get((p, r), [np.zeros((0, X.shape[1]))])); c = len(Q); m = Q.mean(0) * c / (c + 3) if c else np.zeros(X.shape[1]); v = ((Q.var(0) * c if c else 0) + 10 * .6) / (c + 10); par[p, r] = (m, v)
        print(it, round(tot))
    O = []
    for i, (l, q) in enumerate(zip(LINES, res)):
        for j, w in enumerate(l.split()): z = [r for r in q if r[1] == j and r[0] != "sil"]; O.append([i, w, round(z[0][2] * .01 + .010, 3), round(z[-1][3] * .01 + .012, 3)])
    json.dump(O, open(out, "w")); return O


W = main(sys.argv[1], sys.argv[2], sys.argv[3]); W0 = json.load(open(sys.argv[2]))
for i in range(len(LINES)): print("%2d" % i, " ".join("%s@%.2f" % (w[1], w[2]) for w in W if w[0] == i))
print("differences over .12 s:", [(a[1], a[2], b[2]) for a, b in zip(W0, W) if abs(a[2] - b[2]) > .12])
