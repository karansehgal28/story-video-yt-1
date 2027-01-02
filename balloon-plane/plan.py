"""The balloon plane film: the pictures, timed on the words. python plan.py prints the list and flags pictures over 2 seconds."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T4 = "/home/claude/jet/wing/"
FPS, OV = 30, 1.0667
CUT_ = -4.7


from lines_ import LINES
GAP = {i: .20 for i in range(19)}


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
EV = dict(loop=SPEECH + .10)
END = EV['loop'] + 1.35


class Shot:
    def __init__(self, id, set_, at, cam, keys=(0.0, 1.0), var=None, hand=0.10, near=None, ease=None, **o):
        self.id, self.set, self.at, self.cam, self.keys, self.var, self.hand, self.near, self.ease, self.o = id, set_, at, cam, list(keys), var, hand, near, ease, o

    def pose(self, u):
        c = self.cam; u = min(1.0, max(0.0, u)); F = np.array(self.o.get('fly', (0, 0, 0)), float) * (u * (self.t1 - self.t0))
        if self.ease:
            u = self.ease(u)
        if len(c) == 1:
            return np.array(c[0][1], float) + F, np.array(c[0][2], float) + F, float(c[0][3])
        V = np.array([[*q[1], *q[2], math.log(q[3])] for q in c], float); T = np.array([q[0] for q in c], float)
        i = max(j for j in range(len(c) - 1) if T[j] <= u + 1e-9); h = T[i + 1] - T[i]; q = (u - T[i]) / h
        def tan(k):
            if k == 0: return (V[1] - V[0]) / (T[1] - T[0])
            if k == len(c) - 1: return (V[-1] - V[-2]) / (T[-1] - T[-2])
            a, b = (V[k] - V[k - 1]) / (T[k] - T[k - 1]), (V[k + 1] - V[k]) / (T[k + 1] - T[k]); w = (T[k + 1] - T[k]) / (T[k + 1] - T[k - 1]); return a * w + b * (1 - w)
        a, b, m0, m1 = V[i], V[i + 1], tan(i) * h, tan(i + 1) * h; q2, q3 = q * q, q ** 3
        v = (2 * q3 - 3 * q2 + 1) * a + (q3 - 2 * q2 + q) * m0 + (3 * q2 - 2 * q3) * b + (q3 - q2) * m1
        return v[:3] + F, v[3:6] + F, math.exp(v[6])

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
B_, T_, S_, P_ = "base", "town", "sky", "pit"
HS = (.02, .10, -1.0)                                                          # inside the hangar the sun falls through the hole
IN = (0, 22, 0)                                                                # how fast the lens travels with the planes, metres a second
F1 = ((7.05, 9.0, 1.60), (5.25, 2.3, 2.28), 27)                                 # the first picture = the last one
shot("01", B_, (0, 0), F1, ((6.85, 8.6, 1.58), (5.15, 2.2, 2.22), 27.8), var="his.hole.tub", sun=HS, keys=(0.0, 1.0))
shot("02", B_, (0, 7), ((8.3, 3.7, 2.30), (3.5, .8, 1.62), 25), ((7.9, 3.5, 2.22), (3.4, .8, 1.60), 25.5), var="his.hole.tub", sun=HS, keys=(0.0, 1.0))
shot("03", B_, (1, 0), ((6.95, 7.75, 1.45), (6.92, 3.9, 1.50), 27), ((6.93, 7.4, 1.45), (6.90, 3.9, 1.50), 29), var="his.hole.tub", sun=HS, keys=(0.5,), ease=PUSH(.12))
shot("04", T_, (2, 0), ((34, -112, 74), (2, 4, 2), 30), ((27, -98, 62), (1, 6, 3), 31), keys=(0.0, 1.0))
shot("05", T_, (2, 5), ((-4.8, -11.5, 1.5), (1.6, 10, 3.4), 25), ((-4.2, -10.9, 1.45), (1.6, 10, 3.4), 25.5), keys=(0.5,))
shot("06", T_, (2, 8), ((5.45, .50, 1.52), (8.1, 1.33, 1.27), 44), ((5.75, .58, 1.46), (8.1, 1.33, 1.25), 47), keys=(0.5,))
shot("07", T_, (2, 13), ((.2, -12.6, 1.25), (-.2, -4, 1.35), 30), ((.2, -12.2, 1.25), (-.2, -4, 1.35), 31), keys=(0.5,))
shot("08", B_, (3, 0), ((-1.9, 8.2, 1.52), (-4.6, 3.8, 1.72), 25), ((-2.1, 7.9, 1.50), (-4.6, 3.8, 1.72), 26), var="his", sun=HS, keys=(0.5,))
shot("09", B_, (3, 7), ((3.9, -1.2, 1.75), (-.6, -18, 3.9), 25), ((3.7, -1.7, 1.75), (-.6, -18, 4.1), 25.5), var="his2.storm", keys=(0.5,))
shot("10", T_, (3, 13), ((-2.3, -9.6, .95), (-3.2, -5.2, 1.02), 30), ((-2.4, -9.3, .95), (-3.2, -5.2, 1.02), 31.5), keys=(0.5,))
shot("11", T_, (3, 18), ((-3.95, -8.3, 1.45), (-3.15, -5.2, 1.28), 31), ((-3.9, -8.05, 1.46), (-3.15, -5.2, 1.30), 33), keys=(0.5,))
shot("12", B_, (4, 0), ((-4.3, -36.6, 1.7), (1.6, -28.5, 2.0), 25), ((-3.9, -36.2, 1.65), (1.6, -28.5, 2.0), 25.5), var="boss", keys=(0.5,))
shot("13", B_, (4, 6), ((-3.7, -28.9, 2.45), (-1.0, -25.3, 1.62), 26), ((-3.4, -28.7, 2.35), (-.8, -25.3, 1.60), 27), var="boss", keys=(0.5,))
shot("13b", B_, (4, 9), ((.4, -74, 1.5), (0, -44, 6.0), 24), ((.4, -74, 1.5), (0, -44, 9.0), 24), var="", keys=(0.5,))
shot("14", S_, (5, 0), ((-8, -24, 9.5), (2.2, 40, 9), 30), ((-8, -22.5, 9.5), (2.2, 40, 9.8), 30), var="clear", fly=(0, 20, 0), keys=(0.0, 1.0))
shot("15", S_, (5, 5), ((-6.9, 10.4, 3.9), (.55, .5, 1.75), 30), ((-6.4, 9.8, 3.7), (.55, .5, 1.75), 31.5), var="in", fly=IN, keys=(0.5,))
shot("16", S_, (6, 0), ((9.6, 9.0, -1.1), (1.1, .6, 1.75), 30), ((9.3, 8.2, -1.4), (1.1, .6, 1.6), 31), var="in", fly=IN, keys=(0.5,))
shot("17", P_, (6, 3), ((-.70, -2.05, 1.52), (.52, .1, 1.34), 25), ((-.66, -1.95, 1.52), (.55, .1, 1.34), 26), var="boss", keys=(0.5,))
shot("18", P_, (7, 0), ((.10, -1.95, 1.36), (-.02, .2, 1.30), 29), ((.06, -1.60, 1.36), (-.02, .2, 1.34), 31), var="boss", keys=(0.5,), ease=PUSH(.15))
shot("19", P_, (8, 0), ((.64, -2.05, 1.45), (-.42, .1, 1.34), 26), ((.60, -1.92, 1.45), (-.42, .1, 1.35), 27), var="boss", keys=(0.5,))
shot("20", P_, (8, 3), ((-.34, -1.85, 1.72), (.16, .15, 1.28), 25), ((-.34, -1.78, 1.74), (.16, .15, 1.28), 25.5), var="boss", keys=(0.5,))
shot("21", S_, (9, 0), ((6.6, 12.2, 3.4), (1.5, .6, 1.8), 31), ((5.9, 11.2, 3.2), (1.5, .6, 1.85), 32.5), var="in", fly=IN, keys=(0.5,))
shot("22", S_, (10, 0), ((0, -3.2, 0), (0, 0, 0), 32), ((0, -2.9, 0), (0, 0, 0), 33), var="in", fly=(0, 6, 0), keys=(0.5,))
shot("23", S_, (11, 0), ((-5.9, 2.9, 2.05), (-4.5, .7, 1.50), 30), ((-5.7, 2.6, 1.95), (-4.5, .7, 1.50), 31), var="in", fly=IN, keys=(0.5,))
shot("24", S_, (11, 6), ((-7.4, 8.6, 3.7), (-1.9, .9, 1.7), 26), ((-6.9, 8.0, 3.4), (-1.9, .9, 1.7), 26.5), var="in", fly=IN, keys=(0.5,))
shot("25", S_, (11, 12), ((-6.6, 9.4, 2.3), (-.9, .4, 2.0), 30), ((-6.3, 9.0, 2.2), (-.9, .4, 1.5), 31), var="in", fly=IN, keys=(0.5,))
shot("26", S_, (11, 16), ((-7.4, 9.9, 2.7), (-.9, 0, 1.4), 25), ((-7.3, 9.8, 2.5), (-.9, 0, .9), 25), var="in", fly=IN, keys=(0.5,))
shot("27", P_, (12, 0), ((-.12, -1.95, 1.40), (.02, .2, 1.26), 30), ((-.10, -1.75, 1.40), (.02, .2, 1.27), 31), var="his", keys=(0.5,))
shot("28", P_, (12, 4), ((.50, -1.90, 1.46), (-.16, .2, 1.34), 31), ((.46, -1.75, 1.46), (-.14, .2, 1.36), 33), var="his", keys=(0.5,))
shot("29", S_, (13, 0), ((6.9, 3.3, 2.15), (4.3, .6, 1.52), 28), ((6.7, 3.0, 2.05), (4.3, .6, 1.52), 29), var="in", fly=IN, keys=(0.5,))
shot("30", S_, (13, 5), ((5.2, 3.9, 1.75), (4.2, .8, 1.55), 27), ((5.2, 4.1, 1.75), (4.2, .8, 1.55), 27), var="in", fly=IN, keys=(0.5,))
shot("31", S_, (13, 6), ((7.4, 11.6, 1.0), (1.3, .5, 1.95), 27), ((6.6, 12.0, 1.3), (1.3, .5, 1.95), 28), var="gold", fly=IN, keys=(0.0, 1.0))
shot("32", P_, (14, 0), ((-.66, -2.0, 1.44), (.50, .1, 1.36), 26), ((-.58, -1.85, 1.44), (.46, .1, 1.38), 27.5), var="boss", keys=(0.5,))
shot("33", S_, (14, 5), ((-3.0, -1.9, 2.75), (-4.6, .8, 1.75), 28), ((-3.1, -1.7, 2.65), (-4.6, .8, 1.75), 29), var="in", fly=IN, keys=(0.5,))
shot("34", S_, (15, 0), ((1.9, 13.0, 2.6), (.35, 0, 1.75), 30), ((1.7, 12.0, 2.4), (.35, 0, .9), 31), var="in", fly=IN, keys=(0.5,))
shot("35", T_, (16, 0), ((4.6, -12.2, 2.3), (-.8, 3, 4.2), 25), ((4.4, -11.8, 2.1), (-.8, 3, 2.6), 25.5), keys=(0.0, 1.0))
shot("36", T_, (16, 4), ((-2.2, -9.4, 1.10), (-3.1, -5.2, 1.20), 29), ((-2.3, -9.0, 1.10), (-3.1, -5.2, 1.24), 30.5), keys=(0.5,))
shot("37", T_, (16, 10), ((0, -12.0, .85), (.1, -3.4, 1.55), 27), ((0, -11.7, .85), (.1, -3.4, 1.60), 27.5), keys=(0.5,))
shot("38", T_, (16, 15), ((-4.2, -15.5, 2.0), (1.6, 24, 17), 24), ((-4.2, -15.5, 2.0), (1.6, 24, 9), 24), keys=(0.0, 1.0))
shot("39", T_, (17, 0), ((5.1, -8.9, 1.35), (2.6, -3.0, 1.42), 27), ((4.9, -8.5, 1.35), (2.6, -3.0, 1.45), 28), keys=(0.5,))
shot("40", B_, (18, 0), ((8.0, 9.0, 1.2), (6.2, 2.9, 3.5), 21), ((8.0, 9.0, 1.2), (6.2, 2.9, 2.6), 21.5), var="his.hole", sun=HS, keys=(0.0, 1.0))
shot("41", B_, (18, 3), ((6.1, 8.4, 1.42), (6.35, 3.6, 1.34), 28), ((6.15, 8.0, 1.42), (6.35, 3.6, 1.36), 30), var="his.hole", sun=HS, keys=(0.5,))
shot("42", B_, "loop", ((7.2, 9.35, 1.62), (5.32, 2.4, 2.32), 26.4), F1, var="his.hole.tub", sun=HS, keys=(0.0, 1.0))
for i, s in enumerate(ORDER):
    s.t0 = EV[s.at] if isinstance(s.at, str) else (WT[s.at[0]][s.at[1]][1] + (s.at[2] if len(s.at) > 2 else 0.0) if i else 0.0)
for a, b in zip(ORDER, ORDER[1:]):
    a.t1 = b.t0
ORDER[-1].t1 = END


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
