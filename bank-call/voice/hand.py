"""Word times without speech recognition: the script is known, so its sounds are lined up with the recording (hidden Markov model trained on the recording itself)."""
import json, sys, subprocess, re
import numpy as np
from scipy.fftpack import dct
LINES = """He's about to steal ten million dollars with a phone call.
You see, this bank has a secret room that sends money all over the world, and all you need is a secret code.
They change it every single day, so nobody can ever guess it.
But nobody can ever remember it either, so they stick it on the wall.
And he's just the computer guy, so when he walks in, everybody says hi.
He reads the wall, says bye, and walks right back out.
Then he calls that same room, says he's Mike from another department, and reads them their own code.
And they send ten million dollars to New York.
No gun, no mask, and he never even touches the money.
But ten million dollars in a bank account is really easy to find.
So he turns it into diamonds, and now eight million dollars weighs about as much as a car tire.
He puts them in his suitcase and flies home.
And a whole week goes by, and the bank still has no idea.
All he has to do now is keep his mouth shut.
Except he goes to his old lawyer for help, and his old lawyer calls the FBI.
Then the FBI has to call the bank and tell them they've been robbed.
So they arrest him, and he's looking at ten years in prison.
But until the judge decides, they let him go home.
So he picks another bank, and tries the exact same thing.""".split("\n")
D = """he's HH IY Z|about AH B AW T|to T UW|steal S T IY L|ten T EH N|million M IH L Y AH N|dollars D AA L ER Z|with W IH TH|a AH|phone F OW N|call K AO L|you Y UW|see S IY|this DH IH S|bank B AE NG K|has HH AE Z|secret S IY K R AH T|room R UW M|that DH AE T|sends S EH N D Z|money M AH N IY|all AO L|over OW V ER|the DH AH|world W ER L D|and AE N D|need N IY D|is IH Z|code K OW D|they DH EY|change CH EY N JH|it IH T|every EH V R IY|single S IH NG G AH L|day D EY|so S OW|nobody N OW B AA D IY|can K AE N|ever EH V ER|guess G EH S|but B AH T|remember R IH M EH M B ER|either IY DH ER|stick S T IH K|on AA N|wall W AO L|just JH AH S T|computer K AH M P Y UW T ER|guy G AY|when W EH N|he HH IY|walks W AO K S|in IH N|everybody EH V R IY B AA D IY|says S EH Z|hi HH AY|reads R IY D Z|bye B AY|right R AY T|back B AE K|out AW T|then DH EH N|calls K AO L Z|same S EY M|mike M AY K|from F R AH M|another AH N AH DH ER|department D IH P AA R T M AH N T|them DH EH M|their DH EH R|own OW N|send S EH N D|new N UW|york Y AO R K|no N OW|gun G AH N|mask M AE S K|never N EH V ER|even IY V AH N|touches T AH CH AH Z|account AH K AW N T|really R IH L IY|easy IY Z IY|find F AY N D|turns T ER N Z|into IH N T UW|diamonds D AY M AH N D Z|now N AW|eight EY T|weighs W EY Z|as AE Z|much M AH CH|car K AA R|tire T AY ER|puts P UH T S|his HH IH Z|suitcase S UW T K EY S|flies F L AY Z|home HH OW M|whole HH OW L|week W IY K|goes G OW Z|by B AY|still S T IH L|idea AY D IY AH|do D UW|keep K IY P|mouth M AW TH|shut SH AH T|except IH K S EH P T|old OW L D|lawyer L AO Y ER|for F AO R|help HH EH L P|fbi EH F B IY AY|tell T EH L|they've DH EY V|been B IH N|robbed R AA B D|arrest ER EH S T|him HH IH M|looking L UH K IH NG|at AE T|years Y IH R Z|prison P R IH Z AH N|until AH N T IH L|judge JH AH JH|decides D IH S AY D Z|let L EH T|go G OW|picks P IH K S|tries T R AY Z|exact IH G Z AE K T|thing TH IH NG"""
D = {q.split(" ", 1)[0]: q.split(" ", 1)[1].split() for q in D.split("|")}
V = set("AA AE AH AO AW AY EH ER EY IH IY OW UH UW".split()); SON = set("M N NG L R W Y".split()); SIB = set("S Z SH CH JH".split()); FR = set("F TH V DH HH".split())
LONG = set("AW AY EY OW AO IY UW AA ER".split())
SR = 16000


def feats(path):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); x = x - x.mean(); h, w = 160, 400; n = (len(x) - w) // h; F = np.stack([x[i * h:i * h + w] for i in range(n)]) * np.hamming(w); E = np.log(np.sqrt((F ** 2).mean(1)) + 1e-5)
    F = np.concatenate([F[:, :1], F[:, 1:] - .97 * F[:, :-1]], 1); S = np.abs(np.fft.rfft(F, 512)) ** 2; mel = lambda f: 2595 * np.log10(1 + f / 700); pts = 700 * (10 ** (np.linspace(mel(80), mel(7800), 28) / 2595) - 1); b = pts / (SR / 512); k = np.arange(257); B = np.stack([np.clip(np.minimum((k - b[i]) / (b[i + 1] - b[i]), (b[i + 2] - k) / (b[i + 2] - b[i + 1])), 0, 1) for i in range(26)]); M = np.log(S @ B.T + 1e-7)
    return x, E, S, M


def main(path, out):
    x, E, S, M = feats(path); n = len(E); f = np.arange(257) * SR / 512; P = S + 1e-9; hi = np.log(P[:, f > 3800].sum(1) / P[:, (f > 100) & (f < 1500)].sum(1)); e = (E - np.percentile(E, 3)) / (np.percentile(E, 97) - np.percentile(E, 3))
    C = dct(M, axis=1, norm="ortho")[:, :13]; d = np.zeros_like(C); d[2:-2] = (2 * (C[4:] - C[:-4]) + C[3:-1] - C[1:-3]) / 10; X = np.concatenate([C, d * 2.5], 1); X = (X - X.mean(0)) / X.std(0)
    # the chain of states: optional silence between words, each sound 3 states
    st, wid = [], []; wi = 0; words = []
    for i, l in enumerate(LINES):
        W = l.split()
        for j, w in enumerate(W):
            st.append(("sil", wi - .5, 2.2 if j == 0 else (1.0 if W[j - 1][-1] in ",." else -5.5)))
            for p in D[re.sub(r"[^a-z']", "", w.lower())]: st += [(p + str(q), wi, 0) for q in range(3)]
            words.append((i, w)); wi += 1
    st.append(("sil", wi, 2.0)); N = len(st); names = [s[0] for s in st]; ph = [re.sub(r"\d", "", s) for s in names]
    def cls(p): return "sil" if p == "sil" else "v" if p in V else "son" if p in SON else "sib" if p in SIB else "fr" if p in FR else "stop"
    g = lambda v, m, s: -.5 * ((v - m) / s) ** 2 - np.log(s); H = (hi - np.median(hi)) / hi.std()
    lp = dict(sil=g(e, .05, .10) + g(H, 0, 1.2), v=g(e, .85, .16) + g(H, -.5, .55), son=g(e, .70, .20) + g(H, -.6, .6), sib=g(e, .55, .18) + g(H, 2.2, .8), fr=g(e, .45, .22) + g(H, .5, .9), stop=g(e, .42, .25) + g(H, .3, 1.1))
    B = np.stack([lp[cls(p)] for p in ph], 1)
    def viterbi(B):
        """left to right; silences may be skipped"""
        stay = np.array([np.log(.97) if p == "sil" else np.log(.55 if p in V and p in LONG else .45 if p in V else .35) for p in ph]); go = np.log(1 - np.exp(stay)); sk = np.array([s[2] for s in st]); T = np.full((n, N), -1e18); bk = np.zeros((n, N), np.int8); T[0, 0] = B[0, 0]; T[0, 1] = B[0, 1] - 5; issil = np.array([p == "sil" for p in ph])
        for t in range(1, n):
            a = T[t - 1] + stay; b = np.full(N, -1e18); b[1:] = T[t - 1, :-1] + go[:-1] + np.where(issil[1:], sk[1:], 0); c = np.full(N, -1e18); c[2:] = np.where(issil[1:-1], T[t - 1, :-2] + go[:-2], -1e18); q = np.stack([a, b, c]); k = q.argmax(0); bk[t] = k; T[t] = q[k, np.arange(N)] + B[t]
        s = N - 1 if T[-1, -1] > T[-1, -2] else N - 2; path = np.zeros(n, int)
        for t in range(n - 1, -1, -1): path[t] = s; s -= int(bk[t, s])
        return path, T.max(1)[-1]
    path, sc = viterbi(B); key = {k: i for i, k in enumerate(sorted(set(names)))}; ki = np.array([key[k] for k in names]); glob_v = X.var(0)
    for it in range(24):
        lab = ki[path]; mu = np.zeros((len(key), X.shape[1])); va = np.zeros_like(mu)
        for k in range(len(key)):
            q = X[lab == k]; c = len(q); m = q.mean(0) if c else np.zeros(X.shape[1]); mu[k] = m * c / (c + 1.5); va[k] = ((q.var(0) * c if c else 0) + 12 * .55 * glob_v) / (c + 12)
        LL = np.stack([-.5 * (((X - mu[k]) ** 2 / va[k]) + np.log(va[k])).sum(1) for k in range(len(key))], 1); w = max(0.0, 1 - it / 6) * 3.0
        path2, sc = viterbi(LL[:, ki] * .5 + B * (w + .25)); ch = np.abs(path2 - path).mean(); path = path2
        if it > 8 and ch < .01: break
    print("rounds", it, "score/frame %.2f" % (sc / n))
    W = []; w_of = np.array([s[1] for s in st])[path]
    for k, (i, w) in enumerate(words): z = np.flatnonzero(w_of == k); W.append([i, w, round(z[0] * .01 + .008, 3), round(z[-1] * .01 + .02, 3)])
    json.dump(W, open(out, "w")); return W, e


if __name__ == "__main__":
    W, e = main(sys.argv[1], sys.argv[2])
    for i in range(len(LINES)): q = [w for w in W if w[0] == i]; print("%2d %6.2f-%6.2f" % (i, q[0][2], q[-1][3]), " ".join("%s@%.2f" % (w[1], w[2]) for w in q))
