"""The ship film: the pictures, timed on the words. python plan.py prints the list and flags pictures over 2 seconds."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T4 = "/home/claude/jet/ship/"
FPS, OV = 30, 1.0667


LINES = [
    ("n", "He put the nose on a brand-new ship backwards."),
    ("b", "Do you put your PANTS on backwards too?"),
    ("n", "You see, a hundred men on an oil rig just ran out of toilet paper."),
    ("n", "And the first ship to get there wins."),
    ("n", "He's the youngest engineer on the job, and if he loses, his ship gets melted into frying pans."),
    ("n", "His boss takes the normal ship, the best captain, and a head start."),
    ("n", "Then comes the storm, and something weird happens."),
    ("n", "Halfway there, his boss sees him coming the other way."),
    ("n", "And his boss is thrilled."),
    ("b", "See? He's going the WRONG WAY!"),
    ("n", "But he's not lost."),
    ("n", "He's on his way HOME."),
    ("n", "You see, a normal nose climbs every wave, then belly-flops, so it has to crawl."),
    ("n", "His leans back, so it glides right through, like scissors through wrapping paper."),
    ("n", "So a hundred men can finally sit down."),
    ("n", "And the biggest belly flop comes right as his boss sits down on the TOILET."),
]
GAP = {i: .20 for i in range(15)}
REAL, TOP, SPLAT, FALL = .72, .78, .98, 1.15   # the wordless end: he realises, the ship hangs on the wave, it slams down and he goes up, through the shipyard roof


def times():
    """[(word, start, end)] per line: from the recording if there is one, else a guess at the usual speed."""
    p = T4 + "voice/words.json"
    if os.path.exists(p):
        return json.load(open(p))
    out, t = [], 0.0
    for i, (w, s) in enumerate(LINES):
        q = []
        for x in s.split():
            d = 0.12 + 0.045 * len(x.strip(".,?!")) + (0.10 if x[-1] in ",.?!" else 0); q.append([x, round(t, 3), round(t + d, 3)]); t += d
        out.append(q); t += GAP.get(i, 0)
    return out


WT = times()
SPEECH = WT[-1][-1][2]
EV = dict(real=SPEECH + .02, top=SPEECH + .02 + REAL, splat=SPEECH + .02 + REAL + TOP, fall=SPEECH + .02 + REAL + TOP + SPLAT)
END = EV["fall"] + FALL


class Shot:
    def __init__(self, id, set_, at, cam, keys=(0.0, 1.0), var=None, hand=0.10, near=None, ease=None, **o):
        self.id, self.set, self.at, self.cam, self.keys, self.var, self.hand, self.near, self.ease, self.o = id, set_, at, cam, list(keys), var, hand, near, ease, o

    def pose(self, u):
        c = self.cam; u = min(1.0, max(0.0, u))
        if self.ease:
            u = self.ease(u)
        if len(c) == 1:
            return np.array(c[0][1], float), np.array(c[0][2], float), float(c[0][3])
        V = np.array([[*q[1], *q[2], math.log(q[3])] for q in c], float); T = np.array([q[0] for q in c], float)
        i = max(j for j in range(len(c) - 1) if T[j] <= u + 1e-9); h = T[i + 1] - T[i]; q = (u - T[i]) / h
        def tan(k):
            if k == 0: return (V[1] - V[0]) / (T[1] - T[0])
            if k == len(c) - 1: return (V[-1] - V[-2]) / (T[-1] - T[-2])
            a, b = (V[k] - V[k - 1]) / (T[k] - T[k - 1]), (V[k + 1] - V[k]) / (T[k + 1] - T[k]); w = (T[k + 1] - T[k]) / (T[k + 1] - T[k - 1]); return a * w + b * (1 - w)
        a, b, m0, m1 = V[i], V[i + 1], tan(i) * h, tan(i + 1) * h; q2, q3 = q * q, q ** 3
        v = (2 * q3 - 3 * q2 + 1) * a + (q3 - 2 * q2 + q) * m0 + (3 * q2 - 2 * q3) * b + (q3 - q2) * m1
        return v[:3], v[3:6], math.exp(v[6])

    def key_cam(self, u, W=1080, H=1920):
        """Camera of a plate: a little wider than the frame, so shakes never show an edge."""
        l, g, f = self.pose(u); W2, H2 = int(round(W * OV / 2)) * 2, int(round(H * OV / 2)) * 2
        return Cam(l, g, f * H / H2, W2, H2, 0.0)

    def camera(self, t, W=1080, H=1920, shake=0.0, u=None):
        u = (t - self.t0) / (self.t1 - self.t0) if u is None else u
        l, g, f = self.pose(u); h = self.hand * math.pi / 180; d = np.linalg.norm(g - l); s = sum(map(ord, self.id))
        n = lambda a, b: math.sin(t * a + s) * 0.6 + math.sin(t * b + 2.1 * s) * 0.4
        fw = (g - l) / d; r = np.cross(fw, [0, 0, 1.0]); r /= np.linalg.norm(r); up = np.cross(r, fw)
        g = g + d * h * (n(1.7, 2.9) * r + n(2.1, 3.3) * up); roll = self.hand * 1.2 * n(1.3, 2.3)
        if shake > 0:
            q = shake * math.pi / 180; k = lambda a, b, c: math.sin(t * a + 1.3 * s) * 0.5 + math.sin(t * b + s) * 0.3 + math.sin(t * c) * 0.2
            g = g + d * q * (k(71, 113, 157) * r + k(83, 127, 173) * up); roll += shake * 0.7 * k(61, 97, 139)
        return Cam(l, g, f, W, H, roll)


ORDER, S = [], {}


def PUSH(a): return lambda u: a + (1 - a) * u          # the same camera move, started a little later: its plate then reaches past every edge


def shot(id, set_, at, a, b=None, mid=None, **k):
    cam = [(0.0, *a)] + ([(m[0], *m[1:]) for m in mid] if mid else []) + ([(1.0, *b)] if b else [])
    s = Shot(id, set_, at, cam, **k); ORDER.append(s); S[id] = s



# ------------------------------------------------------------------ the pictures, in order.  at = (line, word[, seconds later])
# yard, port, bridge, loo, hall, pool, rdeck: 3D plates | storm, grey, clear: moving sea (ocean.py) with ships as layers | wrap: every picture rendered
Y_, P_, B_, L_, H_, O_, K_, S_, G_, C_, W_ = "yard", "port", "bridge", "loo", "hall", "pool", "rdeck", "storm", "grey", "clear", "wrap"
SL, SS = (.46, .52, -.72), (-.50, -.46, -.73)                            # sun for looks at the land, sun for looks out to sea
F1 = ((-4.5, -13.6, 1.25), (-.75, -1.0, 4.7), 22.5)                         # the first picture = the last one
shot("01", Y_, (0, 0), F1, ((-4.35, -13.2, 1.27), (-.75, -1.0, 4.6), 22.9), var="body", keys=(0.0, 1.0))
shot("02", Y_, (0, 7), ((-10.6, -9.6, 1.5), (.6, -2.2, 3.6), 23), ((-10.2, -9.9, 1.5), (.6, -2.2, 3.6), 23.5), var="ship", keys=(0.5,))
shot("03", Y_, (1, 0), ((-3.2, -13.6, 1.45), (-1.3, -8.6, 1.42), 30), ((-3.1, -13.2, 1.45), (-1.3, -8.6, 1.42), 32), var="ship", keys=(0.5,), ease=PUSH(0.12))
shot("03b", Y_, (1, 5), ((-1.35, -13.0, 1.18), (-1.0, -8.6, 1.20), 34), ((-1.35, -12.7, 1.10), (-1.0, -8.6, 1.10), 37), var="ship", keys=(0.5,), ease=PUSH(0.24))
shot("04", G_, (2, 0), ((-37, -75, 11), (0, 0, 23), 26), ((-33, -67, 11.5), (0, 0, 24), 26.5))
shot("04b", K_, (2, 6), ((1.9, -7.4, 1.55), (-1.7, 1.2, 1.62), 25), ((1.5, -7.0, 1.55), (-1.7, 1.2, 1.60), 26), keys=(0.5,))
shot("05", K_, (2, 9), ((-3.05, 3.05, 1.42), (-3.55, 4.55, 1.30), 34), ((-3.10, 3.2, 1.40), (-3.55, 4.55, 1.30), 36), var="open", keys=(0.5,), ease=PUSH(0.22))
shot("06", K_, (2, 14), ((-3.3, .9, 1.52), (-1.3, -6.0, 1.42), 28), ((-3.2, .5, 1.52), (-1.3, -6.0, 1.42), 29), var="open", keys=(0.5,))
shot("07", P_, (3, 3), ((38.0, -76, 13.0), (-3.0, -31.0, 5.2), 29), ((36.5, -74.5, 12.6), (-3.0, -31.0, 5.2), 29.5), var="both", sun=SL, keys=(0.5,))
shot("08", Y_, (4, 0), ((-.2, -14.6, 1.45), (0, -8.0, 1.52), 29), ((-.2, -14.1, 1.45), (0, -8.0, 1.52), 30), var="ship", keys=(0.5,))
shot("09", Y_, (4, 7), ((-6.6, -11.6, 1.45), (-8.3, -5.4, 1.50), 30), ((-6.7, -11.3, 1.45), (-8.3, -5.4, 1.50), 31), var="ship", keys=(0.5,))
shot("10", Y_, (4, 14), ((4.4, -11.4, 1.35), (6.1, -6.6, 1.18), 30), ((4.5, -11.1, 1.35), (6.1, -6.6, 1.16), 31.5), var="ship", keys=(0.5,))
shot("11", P_, (5, 0), ((4.6, -21.0, .95), (8.4, -9.8, 3.05), 25), ((4.8, -20.6, .95), (8.4, -9.8, 3.05), 25.5), var="boss", sun=SL, keys=(0.5,))
shot("11b", P_, (5, 6), ((3.2, -9.4, 1.35), (8.0, -6.2, 1.50), 29), ((3.4, -9.3, 1.35), (8.0, -6.2, 1.50), 30), var="boss", sun=SL, keys=(0.5,))
shot("12", P_, (5, 9, -.10), ((3.6, -63.6, 8.3), (-.9, -49.0, 6.6), 27), ((3.6, -67.8, 8.3), (-.9, -53.2, 6.6), 27), var="", sun=SL, keys=(0.0, 1.0))
shot("13", P_, (5, 12, .25), ((-15.6, 5.4, 1.35), (-20.6, -3.6, 1.75), 26), ((-15.8, 5.1, 1.35), (-20.6, -3.6, 1.75), 27), var="his", sun=SS, keys=(0.5,))
shot("14", S_, (6, 3, -.16), ((10, -58, 3.6), (1, 8, 9.5), 27), ((9, -55, 4.0), (1, 8, 11.0), 26.5))
shot("15", B_, (6, 6), ((-1.0, -.75, 1.28), (.15, 1.25, .92), 33), ((-.95, -.65, 1.26), (.15, 1.25, .92), 34), keys=(0.5,))
shot("16", B_, (7, 0), ((-2.25, .55, 1.52), (-1.15, 3.0, 1.52), 30), ((-2.15, .75, 1.52), (-1.15, 3.0, 1.52), 31.5), keys=(0.5,), ease=PUSH(0.1))
shot("17", S_, (7, 4, -.10), ((3.0, -34, 12.2), (-13, 30, 7.2), 30), ((3.0, -30, 12.0), (-13.5, 24, 7.4), 30))
shot("17b", S_, (7, 7), ((1.6, -4.0, 11.6), (-13.5, 5.0, 11.6), 33), ((1.6, -2.0, 11.6), (-13.5, 1.5, 11.6), 34))
shot("18", B_, (8, 2), ((-.55, 1.1, 1.52), (-1.15, 2.75, 1.52), 34), ((-.62, 1.35, 1.50), (-1.15, 2.75, 1.50), 40), keys=(0.5,), ease=PUSH(0.36))
shot("19", B_, (9, 0, -.11), ((.6, 2.45, 1.45), (-.9, -.6, 1.48), 29), ((.55, 2.3, 1.45), (-.9, -.6, 1.48), 30.5), keys=(0.5,))
shot("19b", B_, (9, 4), ((-1.8, 1.9, 1.45), (1.0, -1.6, 1.42), 26), ((-1.7, 1.75, 1.45), (1.0, -1.6, 1.42), 27), keys=(0.5,))
shot("20", S_, (10, 0), ((9.0, -36, 11.0), (-.2, -2, 4.4), 29), ((7.0, -34, 11.5), (-.2, -2, 4.8), 29.5))
shot("21", C_, (11, 0), ((-14, 46, 4.2), (2.0, 0, 9.0), 26), ((-16, 50, 4.4), (3.0, 0, 9.6), 26))
shot("22", S_, (12, 0), ((54, 12, 10.5), (0, 9, 4.6), 29), ((54, 11, 10.5), (0, 10, 5.4), 29.5))
shot("22b", S_, (12, 5, -.10), ((17.0, 45, 5.0), (.4, 15, 6.6), 27), ((16.0, 44, 5.0), (.4, 15, 8.4), 27))
shot("23", S_, (12, 8, -.14), ((23, 45, 3.0), (0, 14, 4.6), 28), ((23, 44, 3.2), (0, 14, 3.4), 28))
shot("23b", O_, (12, 9, .15), ((.4, -7.4, 1.05), (0, 0, 1.10), 30), ((.4, -7.1, 1.05), (0, 0, 1.0), 31), keys=(0.5,))
shot("24", S_, (12, 10, .06), ((-40, 24, 5.0), (0, 6, 6.4), 29), ((-39.5, 24, 5.0), (0, 6, 6.4), 29.5))
shot("25", S_, (13, 0), ((54, 12, 10.5), (0, 9, 4.6), 29), ((50, 15, 10.5), (0, 12, 4.4), 29.5))
shot("25b", S_, (13, 5), ((9.5, 48, 9.5), (-.4, 12, 5.0), 29), ((8.5, 46, 9.0), (-.4, 13, 4.8), 29.5))
shot("26", W_, (13, 8, -.10), ((.22, 1.10, .82), (.0, .14, .0), 33), ((.20, 1.12, .80), (.0, .20, .0), 33), hand=0.0)
shot("27", S_, (13, 11, -.16), ((8.0, 50, 25), (.2, 14, 0.0), 30), ((7.4, 51, 24), (.2, 16, 0.0), 30))
shot("28", K_, (14, 0), ((-.6, -6.2, 1.40), (-3.4, 3.6, 1.62), 28), ((-.8, -5.8, 1.40), (-3.5, 3.8, 1.60), 29.5), var="wrap", keys=(0.5,))
shot("28b", K_, (14, 5), ((-2.8, -.4, 1.42), (-3.55, 3.9, 1.72), 31), ((-2.85, 0.1, 1.42), (-3.55, 3.9, 1.72), 33), var="wrap", keys=(0.5,), ease=PUSH(0.22))
shot("29", H_, (15, 0), ((-.25, -5.6, 1.35), (.05, .2, 1.32), 30), ((-.2, -5.0, 1.35), (.05, .2, 1.30), 31), keys=(0.0, 1.0))
shot("30", L_, (15, 5), ((.10, -2.55, 1.26), (0, .55, 1.12), 27), ((.08, -2.35, 1.26), (0, .55, 1.12), 28), keys=(0.5,))
shot("31", L_, (15, 10), ((-.62, -.22, 1.30), (.66, .90, 1.40), 24), ((-.56, -.16, 1.31), (.68, .88, 1.42), 25.5), keys=(0.5,), ease=PUSH(0.14))
shot("31b", L_, "real", ((.30, -1.55, 1.24), (.02, .55, 1.24), 32), ((.26, -1.15, 1.24), (.02, .55, 1.26), 36), keys=(0.5,), ease=PUSH(0.36))
shot("32", S_, "top", ((46, 16, 1.6), (0, 10, 10.0), 27), ((45.5, 15, 1.6), (0, 10, 11.5), 27.5))
shot("33", S_, "splat", ((40, 30, 4.0), (0, 8, 9.0), 25), ((40, 30, 4.0), (0, 8, 13.5), 24.5))
shot("34", Y_, "fall", ((-4.8, -14.1, 1.22), (-.75, -1.0, 5.0), 21.8), F1, var="body+", keys=(0.0, 0.5))
X34 = Shot("34h", Y_, "fall", S["34"].cam, keys=(0.4, 1.0), var="body"); S["34h"] = X34     # the same view once the boss is through the roof
X28 = Shot("28s", K_, S["28b"].at, S["28b"].cam, keys=(0.5,), var="wrap.closed"); S["28s"] = X28      # the same door, shut
for i, s in enumerate(ORDER):
    s.t0 = EV[s.at] if isinstance(s.at, str) else (WT[s.at[0]][s.at[1]][1] + (s.at[2] if len(s.at) > 2 else 0.0) if i else 0.0)
for a, b in zip(ORDER, ORDER[1:]):
    a.t1 = b.t0
ORDER[-1].t1 = END; X34.t0, X34.t1 = S["34"].t0, S["34"].t1; X28.t0, X28.t1 = S["28b"].t0, S["28b"].t1


def at(t):
    for s in ORDER:
        if t < s.t1 - 1e-6:
            return s
    return ORDER[-1]


if __name__ == "__main__":
    for s in ORDER:
        w = "" if isinstance(s.at, str) else " ".join(x[0] for L in WT for x in L if s.t0 - 1e-6 <= x[1] < s.t1 - 1e-6)
        print(s.id.ljust(3), s.set.ljust(6), "%6.2f %5.2f%s" % (s.t0, s.t1 - s.t0, " LONG" if s.t1 - s.t0 > 2.0 else ""), w)
    print("END %.2f" % END, len(ORDER), "pictures", sum(len(s.keys) for s in ORDER), "plates", sum(len(t.split()) for _, t in LINES), "words")
