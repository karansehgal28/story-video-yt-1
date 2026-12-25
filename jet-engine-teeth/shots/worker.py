"""Renders finished pictures for every shot whose plates are complete and that is listed in shots/ok.txt.
worker.py <out dir> [stop when nothing left: 1]   Several can run side by side; each picture is claimed with a lock file."""
import json
import os
import sys
import time

os.environ.setdefault("NUMBA_NUM_THREADS", os.environ.get("TH", "1"))
sys.path.insert(0, "/home/claude/jet/shots")
import cv2
import numpy as np

import defs
import make
import timemap

J = "/home/claude/jet/"
LAY = {"05": "05E", "07": "07J", "35": "35M", "23a": "23aL", "24a": "24aL", "30a": "30aL"}
out = sys.argv[1]
once = len(sys.argv) > 2 and sys.argv[2] == "1"
rev = os.environ.get("REV") == "1"
os.makedirs(out, exist_ok=True)
cv2.setNumThreads(int(os.environ.get("TH", "1")))


def need(i):
    """Shots seen in picture i."""
    t = timemap.old(i / make.FPS)
    for T, tr in make.TR.items():
        n = tr[1]
        if n and T - n / 2 / make.FPS <= t < T + n / 2 / make.FPS - 1e-6:
            j = [k for k, s in enumerate(defs.ORDER) if abs(s.t0 - T) < 1e-6][0]
            return [defs.ORDER[j - 1].id, defs.ORDER[j].id]
    return [defs.at(t).id]


def ready():
    ex = json.load(open(J + "shots/extras.json"))
    ok = open(J + "shots/ok.txt").read().split()
    r = set()
    for s in defs.ORDER:
        if s.id not in ok:
            continue
        src = "33" if s.id == "34b" else s.id
        S = defs.S[src]
        P = [f"{J}plates/{src}/{k:02d}.json" for k in range(len(S.keys))] if S.set != "clouds" else []     # clouds are marched, not plates
        P += [f"{J}plates/{src}/x{int(round(t * 100)):05d}.json" for t in ex.get(src, [])]
        if src in LAY:
            P += [f"{J}plates/{LAY[src]}/{k:02d}.json" for k in range(len(defs.LAYK.get(LAY[src], S.keys)))]
        if all(os.path.exists(p) for p in P):
            r.add(s.id)
    return r


def order(N):
    """Workers side by side start in different parts of the film, so each one opens fewer plates. SEG=k/n"""
    if os.environ.get("SEG"):
        k, n = (int(q) for q in os.environ["SEG"].split("/"))
        todo = [i for i in range(N) if not os.path.exists(f"{out}/{i:05d}.png")]
        a = todo[len(todo) * k // n] if todo else 0
        return list(range(a, N)) + list(range(a))
    return range(N - 1, -1, -1) if rev else range(N)


def grain(P, i, w, h):
    r = np.random.default_rng(i)
    g = cv2.resize(r.normal(0, 1.0, (h // 2, w // 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR) * 0.8 + r.normal(0, 0.7, (h, w)).astype(np.float32)
    return P * 255 + g[..., None] * 1.5


if __name__ == "__main__":
    N = make.N
    ND = {i: need(i) for i in range(N)}
    while True:
        r = ready(); did = left = 0
        for i in order(N):
            p = f"{out}/{i:05d}.png"
            if os.path.exists(p):
                continue
            left += 1
            if not all(q in r for q in ND[i]):
                continue
            try:
                os.close(os.open(p + ".lock", os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                continue
            a = time.time()
            try:
                P = grain(np.clip(make.picture(i), 0, 1), i, 1080, 1920)
                cv2.imwrite(p + ".part.png", np.clip(P[..., ::-1] + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
                os.replace(p + ".part.png", p)
            finally:
                os.remove(p + ".lock")
            did += 1
            print(i, ND[i], "%.2fs" % (time.time() - a), flush=True)
            if did % 25 == 0:
                r2 = ready()
                if r2 != r:
                    r = r2
        if left == 0 or (once and did == 0):
            break
        if did == 0:
            time.sleep(8)
    print("FINISHED", flush=True)
