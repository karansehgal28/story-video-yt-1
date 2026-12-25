"""Builds voice/timemap.json from the words of the first narration (lines_v7.json) and of the new one (lines.json)."""
import json
import sys

import numpy as np
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, "/home/claude/jet/shots")
V = "/home/claude/jet/voice/"
CUTS = [2.85, 3.90, 6.70, 9.00, 9.95, 11.15, 13.12, 14.50, 15.95, 17.25, 19.35, 21.35, 23.95, 25.70, 28.00, 29.75, 32.35, 34.35, 35.55, 37.15, 38.80, 39.55, 40.35, 41.00, 42.25, 43.70, 45.05, 46.25,
        48.45, 50.50, 52.15, 52.62, 53.10, 54.45, 56.00, 57.25, 58.80, 59.75, 61.35]
# moments inside a shot that belong to a word
HITS = [1.20, 14.66, 15.47, 17.05, 18.55, 20.20, 27.18, 29.02, 37.95, 47.35, 49.16, 51.74, 62.76]
BARS = [0, 3.90, 13.12, 16.02, 17.25, 19.35, 21.35, 25.70, 28.00, 29.75, 32.35, 34.35, 42.25, 46.25, 52.15, 53.15, 57.25, 62.62, 63.85]
END0 = 63.85


def words(p):
    J = json.load(open(p))
    return [w for L in J["lines"] for w in L["words"]]


def build(a=V + "lines_v7.json", b=V + "lines.json", cuts={}):
    """cuts: {written time of a scene change: word number it should land on instead}"""
    A, B = words(a), words(b)
    assert len(A) == len(B), (len(A), len(B))
    so, sn = np.array([w["s"] for w in A]), np.array([w["s"] for w in B])
    eo, en = A[-1]["e"], B[-1]["e"]
    o = np.concatenate([[min(0, so[0])], so[1:], [eo, END0]]); n = np.concatenate([[0.0], sn[1:], [en, en + (END0 - eo)]])
    w = lambda t: float(np.interp(t, o, n))
    T = np.array([0.0] + CUTS + [END0]); to, tn = [0.0], [0.0]
    for x, y in zip(T[:-1], T[1:]):                                 # one smooth pace inside each shot, bent only for its key moments
        k = [x] + [h for h in HITS if x + 0.25 < h < y - 0.25] + [y]
        kn = [float(sn[cuts[str(q)]]) if str(q) in cuts else w(q) for q in k]
        g = np.linspace(x, y, max(3, int((y - x) * 200)))
        v = np.interp(g, k, kn) if len(k) == 2 else PchipInterpolator(k, kn)(g)
        to += list(g[1:]); tn += list(v[1:])
    to, tn = np.array(to), np.array(tn)
    assert np.all(np.diff(tn) > 0), "time runs backwards somewhere"
    d = dict(old=[round(float(q), 5) for q in to], new=[round(float(q), 5) for q in tn], bars_old=BARS, bars_new=[round(float(np.interp(q, to, tn)), 5) for q in BARS])
    json.dump(d, open(V + "timemap.json", "w"))
    print("film is now %.2f s (was %.2f)" % (tn[-1], END0))
    for x, y in zip(T[:-1], T[1:]):
        a_, b_ = np.interp([x, y], to, tn); print("  %5.2f-%5.2f -> %5.2f-%5.2f  pace x%.2f" % (x, y, a_, b_, (y - x) / (b_ - a_)))
    # how far each word now is from the moment written for it
    off = np.array([np.interp(q, to, tn) for q in so]) - sn
    print("words against their pictures: median %.0f ms, worst %.0f ms at '%s'" % (1000 * np.median(np.abs(off)), 1000 * np.abs(off).max(), A[int(np.abs(off).argmax())]["w"]))
    return d


if __name__ == "__main__":
    build()
