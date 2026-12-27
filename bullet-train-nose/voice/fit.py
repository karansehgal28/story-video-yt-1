"""Karan's recording of the train script -> trimmed take, word times, voice tracks.   fit.py <take.mp3>
Only silence is cut, the voice keeps its natural speed. Writes words.json (for plan.py), lines.json, vo_n.wav, vo_b.wav."""
import difflib, json, sys
sys.path[:0] = ["/home/claude/jet/voice", "/home/claude/jet/train"]
import numpy as np, soundfile as sf
import take as T
V = "/home/claude/jet/train/voice/"; SR = 48000
sys.argv = sys.argv[:2]
import plan
MOST = 0.20                                                        # ordinary pause between sentences
KEEP = {"before": {"Is": .20, "A": .52, "His train": .30, "No": .46, "See?": .24, "You see, his long": .24, "So when": .26}}


def main(path):
    raw = T.decode(path, SR); H0 = T.hear(T.decode(path, 16000)); S = [(i, w) for i, (_, t) in enumerate(plan.LINES) for w in t.split()]

    def match(H, n):
        sm = difflib.SequenceMatcher(a=[T.norm(w) for _, w in S], b=[T.norm(h[0]) for h in H], autojunk=False); st = [None] * len(S)
        for tag, a0, a1, b0, b1 in sm.get_opcodes():
            if tag == "equal":
                for k in range(a1 - a0): st[a0 + k] = H[b0 + k][1]
            elif a1 > a0 and b1 > b0:
                st[a0] = H[b0][1]; print("  script:", " ".join(w for _, w in S[a0:a1]), "| heard:", " ".join(h[0] for h in H[b0:b1]))
        ok = [k for k, q in enumerate(st) if q is not None]
        return np.interp(range(len(S)), ok + [len(S)], [st[k] for k in ok] + [n])
    st0 = match(H0, len(raw) / SR); first = {}
    for k, (i, w) in enumerate(S):
        first.setdefault(i, st0[k])
    want = {0: .24, 1: .22, 2: .22, 3: .16, 4: .20, 5: .16, 6: .20, 7: .16, 8: .22, 9: .50, 10: .34, 11: .30, 12: .44, 13: .22, 14: .20, 15: .20, 16: .24, 17: .16, 18: .24}
    P = []
    for i, w in want.items():                                       # the pause in front of line i+1
        q = [(a, b) for a, b in T.quiet(raw, SR) if abs((a + b) / 2 - first[i + 1]) < 0.55 or a - .02 <= first[i + 1] <= b + .1]
        if q:
            a, b = min(q, key=lambda ab: abs(ab[1] - first[i + 1])); P.append(((a + b) / 2, w))
    y = T.shorten(raw, SR, MOST, P); sf.write(V + "take_48k.wav", y, SR, subtype="PCM_24"); n = len(y) / SR
    st = match(T.hear(T.decode(V + "take_48k.wav", 16000)), n); st = np.maximum.accumulate(np.maximum(0, st - 0.03)); st[0] = 0.0; deep = T.level(y, SR, 10)
    for a, b in T.quiet(y, SR):                                     # a word after a pause starts where the sound starts
        if deep[int(a * SR):int(b * SR)].min() > 0.0013: continue
        k = int(np.searchsorted(st, a - 0.05))
        if 0 < k < len(st) and st[k] < b:
            st[k] = b - 0.02
            while k + 1 < len(st) and st[k + 1] < st[k] + 0.08: st[k + 1] = st[k] + 0.08; k += 1
    e = T.level(y, SR); th = np.percentile(e, 95) * 0.06; k = 0; L = []
    for i, (who, t) in enumerate(plan.LINES):
        W = []
        for w in t.split():
            a, b = st[k], (st[k + 1] if k + 1 < len(S) else n); z = np.flatnonzero(e[int(a * SR):int(b * SR)] > th); W.append(dict(w=w, s=round(float(a), 3), e=round(float(min(b, a + (z[-1] / SR + 0.02 if len(z) else b - a))), 3))); k += 1
        L.append(dict(i=i, who=who, text=t, words=W, s=W[0]["s"], e=W[-1]["e"]))
    json.dump(dict(total=round(n, 3), lines=L), open(V + "lines.json", "w"), indent=1); json.dump([[[w["w"], w["s"], w["e"]] for w in l["words"]] for l in L], open(V + "words.json", "w"))
    import tone
    N = int((n + 3.2) * SR); x, pk = tone.power(y, L, {12: 9.0}); x = np.pad(x[:N], (0, max(0, N - len(x)))); print("voice peak before the soft ceiling %.2f" % pk); m = np.zeros(N)
    for i, l in enumerate(L):
        if l["who"] == "b": m[int((l["s"] - .01) * SR):int((L[i + 1]["s"] - .01) * SR)] = 1
    m = np.convolve(m, np.ones(480) / 480, "same"); sf.write(V + "vo_n.wav", x * (1 - m), SR, subtype="PCM_16"); sf.write(V + "vo_b.wav", x * m, SR, subtype="PCM_16"); sf.write(V + "vo.wav", np.clip(x, -1, 1), SR, subtype="PCM_16")
    W = [w for l in L for w in l["words"]]; g = [b["s"] - a["e"] for a, b in zip(W[:-1], W[1:])]; print("pace %.0f words a minute, pauses over 0.25 s: %d, longest %.2f s, speech ends %.2f" % (len(W) / W[-1]["e"] * 60, sum(q > .25 for q in g), max(g), W[-1]["e"]))
    for l in L: print("%2d %6.2f-%6.2f" % (l["i"], l["s"], l["e"]), " ".join("%s@%.2f" % (w["w"], w["s"]) for w in l["words"]))


main(sys.argv[1])
