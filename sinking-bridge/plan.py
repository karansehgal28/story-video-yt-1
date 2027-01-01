"""The bridge film: the pictures, timed on the words. python plan.py prints the list and flags pictures over 2 seconds."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T4 = "/home/claude/jet/bridge/"
FPS, OV = 30, 1.0667
CUT_ = -4.7


LINES = [("n", "He built a brand-new bridge that SINKS."),
 ("b", "\"So how do I get to work? With a SNORKEL?\""),
 ("n", "You see, the tallest ship in the world is coming, and two bridges are in its way."),
 ("n", "He's the youngest engineer on the job, and if it hits his, the whole town has to SWIM to work."),
 ("n", "His boss's bridge lifts up, higher than the church."),
 ("n", "Then comes the ship, and something weird happens."),
 ("n", "His bridge is GONE."), ("n", "No road."), ("n", "No railing."), ("n", "NOTHING."),
 ("n", "And his boss is thrilled."),
 ("b", "\"See? It's so UGLY, it's HIDING!\""),
 ("n", "But it's not hiding."), ("n", "It's DUCKING."),
 ("n", "You see, a bridge that lifts is like a doorway."), ("n", "Sooner or later, somebody's too tall."),
 ("n", "His drops to the bottom, so there's nothing above it but sky."),
 ("n", "So the tallest ship in the world sails right over his, and gets stuck under his boss's."),
 ("n", "Then his boss parks his new car on it, to see how it works."),
 ("n", "He hears another ship, and suddenly remembers...")]
GAP = {i: .20 for i in range(15)}
ROOF = 1.9                                   # the wordless end: the lever, the bridge drops away, he goes out through the roof of his car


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
EV = dict(lever=SPEECH + .04, roof=SPEECH + .04 + .62)
END = EV['roof'] + 1.45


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
T_, D_, X_, O_ = "town", "deep", "cut", "door"
Q = 2.0                                                                     # height of the quay (dims.Q)
SL, SR, SS = (-.44, .56, -.70), (.50, .50, -.71), (-.50, -.46, -.73)      # sun for looks at the left bank, the right bank, out to sea
F1 = ((16.1, -11.2, 5.35), (11.95, -3.0, 2.25), 23)                          # the first picture = the last one
shot("01", T_, (0, 0), F1, ((15.95, -10.85, 5.25), (11.8, -2.9, 2.05), 23.4), var="shut", keys=(0.0, 1.0))
shot("02", T_, (0, 4), ((13.6, -5.9, 4.25), (6.75, -.7, .30), 24.5), ((13.2, -5.5, 3.85), (6.75, -.7, .15), 25.5), var="shutl", keys=(0.0, 1.0))
shot("03", T_, (1, 0), ((17.5, -11.9, 3.42), (13.9, -6.9, 3.40), 30), ((17.3, -11.6, 3.42), (13.9, -6.9, 3.40), 32), var="shut", keys=(0.5,), ease=PUSH(0.12))
shot("04", T_, (1, 7), ((12.9, -11.0, 3.42), (15.9, -5.6, 3.42), 30), ((13.0, -10.7, 3.42), (15.9, -5.6, 3.42), 31.5), var="shut", sun=SR, keys=(0.5,))
shot("05", T_, (2, 0), ((6.0, -47, 6.5), (1.0, -200, 22), 34), ((6.0, -50, 6.5), (1.0, -200, 24), 34.5), var="edeck.fb", sun=SS, keys=(0.5,))
shot("05b", T_, (2, 4), ((17, -92, 2.2), (1.5, -140, 30), 22), ((17, -89, 2.2), (1.5, -140, 34), 22), var="edeck", sun=SS, keys=(0.5,))
shot("06", T_, (2, 10), ((50, -162, 126), (-1, 22, 0), 31), ((44, -152, 120), (-1, 24, 0), 31.5), var="edeck.bdown.open", sun=SL, keys=(0.0, 1.0))
shot("07", T_, (3, 0), ((15.2, -20.4, 3.45), (17.6, -13.6, 3.48), 28), ((15.3, -20.0, 3.45), (17.6, -13.6, 3.48), 29.5), var="edeck.open", sun=SR, keys=(0.5,))
shot("08", T_, (3, 7), ((18.75, -17.9, 4.05), (19.20, -14.2, 3.42), 29), ((18.9, -17.6, 4.02), (19.35, -14.2, 3.36), 29.5), var="edeck.open", sun=SR, keys=(0.5,))
shot("09", T_, (3, 12), ((3.2, -27, 1.05), (-1.6, -14, 1.15), 27), ((2.8, -26.4, 1.0), (-1.6, -14, 1.10), 28), var="bdown", sun=SL, keys=(0.5,))
shot("10", T_, (3, 17), ((-3.4, -21.5, .72), (.6, -16.4, .80), 30), ((-3.2, -21.2, .70), (.6, -16.4, .78), 32), var="bdown", sun=SR, keys=(0.5,))
shot("11", T_, (4, 0), ((-2.0, 30, 3.2), (-16.5, 86, 19), 23), ((-2.0, 30, 3.6), (-16.5, 86, 24), 23), var="", sun=SL, keys=(0.0, 1.0))
shot("12", T_, (4, 5), ((9.6, 92.6, 39.2), (-5.0, 88.4, 33.6), 27), ((8.8, 92.4, 38.9), (-5.0, 88.4, 33.6), 27.8), var="bup", sun=SS, keys=(0.5,))
shot("13", T_, (5, 0), ((-19.8, -37.5, 3.5), (-9.6, -18, 7.0), 23), ((-19.6, -36.8, 3.5), (-9.6, -18, 7.4), 23.5), var="", sun=SL, keys=(0.5,))
shot("14", T_, (5, 5), ((-13.3, -30.6, 3.55), (-17.2, -25.6, 3.18), 29), ((-13.5, -30.2, 3.52), (-17.2, -25.6, 3.16), 30.5), var="", sun=SL, keys=(0.5,))
shot("15", T_, (6, 0), ((18.6, -2.5, 4.35), (6.0, .9, 1.1), 25), ((17.6, -2.2, 4.1), (6.0, .9, .9), 26), var="shutl", sun=SL, keys=(0.0, 1.0))
shot("16", T_, (7, 0), ((11.2, -5.4, 2.45), (12.2, .6, 2.75), 27), ((11.3, -5.1, 2.45), (12.2, .6, 2.75), 28), var="shutl", sun=SL, keys=(0.5,))
shot("16b", T_, (8, 0), ((8.6, -2.9, 3.55), (13.0, .9, 3.25), 30), ((8.8, -2.7, 3.55), (13.0, .9, 3.25), 31.5), var="shutl", sun=SR, keys=(0.5,))
shot("17", T_, (9, 0), ((4.6, -8.6, 8.2), (.6, .2, 0), 31), ((4.3, -7.9, 7.5), (.6, .2, 0), 32), var="shutl", sun=SL, keys=(0.5,))
shot("18", T_, (10, 0), ((-1.9, 81.7, 35.55), (-.25, 87.8, 34.60), 31), ((-1.75, 82.3, 35.45), (-.25, 87.8, 34.60), 32.5), var="bup", sun=SL, keys=(0.5,))
shot("18b", T_, (10, 4), ((1.6, 82.6, 34.55), (.1, 87.4, 34.62), 34), ((1.5, 83.0, 34.55), (.1, 87.4, 34.64), 38), var="bup", sun=SL, keys=(0.5,), ease=PUSH(.26))
shot("19", T_, (11, 0), ((-2.3, 83.0, 35.05), (.2, 87.7, 34.60), 31), ((-2.15, 83.35, 35.0), (.2, 87.7, 34.60), 32.5), var="bup", sun=SL, keys=(0.5,), ease=PUSH(.12))
shot("19b", T_, (11, 4), ((-12.6, -35.0, 3.65), (-17.9, -24.8, 3.40), 27), ((-12.8, -34.5, 3.62), (-17.9, -24.8, 3.40), 28), var="", sun=SL, keys=(0.5,))
shot("20", D_, (12, 0), ((11.0, -19.0, -.9), (-.5, .5, -4.6), 23), ((9.4, -15.2, -3.5), (-.5, .5, -6.2), 23), var="elow", sun=SL, keys=(0.0, 1.0))
shot("21", D_, (13, 0), ((8.4, -12.6, -6.4), (-.6, 1.5, -3.5), 22), ((8.0, -11.6, -6.3), (-.6, 1.5, -3.5), 22), var="elow", sun=SL, keys=(0.5,))
shot("22", T_, (14, 0), ((0, 52, 7.0), (0, 90, 23.5), 25), ((0, 54, 7.0), (0, 90, 23.5), 25.5), var="bup", sun=SL, keys=(0.5,))
shot("22b", O_, (14, 5), ((0, -6.4, 1.45), (0, 0, 1.52), 31), ((0, -6.0, 1.45), (0, 0, 1.52), 32), keys=(0.5,))
shot("23", O_, (15, 0), ((0, -5.6, 1.72), (0, 0, 1.86), 28), ((0, -5.3, 1.72), (0, 0, 1.86), 28.5), keys=(0.5,))
shot("24", O_, (15, 3), ((.34, -4.5, 1.50), (0, 0, 2.20), 27), ((.32, -4.2, 1.50), (0, 0, 2.22), 28), keys=(0.5,))
shot("26", X_, (16, 0), ((0, -37.5, 2.4), (1.2, CUT_, 2.6), 21), ((0, -36.2, 1.9), (1.2, CUT_, 1.6), 21), var="cut", sun=SL, keys=(0.5,), clip=31.3)
shot("27", T_, (16, 5), ((11.5, -33, 6.5), (1.5, -6, 20), 21), ((11.5, -33, 6.5), (0, -2, 58), 21), var="", sun=SL, keys=(0.0, 0.5, 1.0))
shot("27b", T_, (16, 11), ((9.0, -19, 77.0), (0, -3.0, 74.4), 28), ((8.6, -18.2, 77.2), (0, -3.0, 75.2), 28), var="", sun=SL, keys=(0.5,))
shot("28", T_, (17, 0), ((17.9, -43.0, 3.6), (3.4, -17, 12.5), 22), ((17.7, -42.6, 3.6), (3.4, -17, 13.5), 22), var="", sun=SL, keys=(0.5,))
shot("28b", T_, (17, 7), ((23, 17, 27), (.5, -3.0, 0), 25), ((21, 16, 25), (.5, -1.0, 0), 25.5), var="elow", sun=SS, keys=(0.0, 1.0))
shot("29", T_, (17, 11), ((15.5, 69.0, 29.5), (-.2, 86.5, 33.6), 25), ((15.1, 69.6, 29.6), (-.2, 86.5, 33.6), 25.5), var="", sun=SL, keys=(0.5,))
shot("30", T_, (17, 14), ((50, 39, 32), (.5, 77, 27.5), 27), ((48, 40.5, 31.3), (.5, 77, 28), 27.5), var="", sun=SL, keys=(0.5,))
shot("31", T_, (18, 0), ((4.4, -11.6, 4.5), (10.2, .4, 2.55), 27), ((4.0, -11.1, 4.4), (9.2, .4, 2.55), 27.5), var="edeck.open", sun=SR, keys=(0.0, 1.0))
shot("32", T_, (18, 7), ((4.4, -9.6, 3.35), (7.7, -2.4, 2.95), 29), ((4.6, -9.2, 3.35), (7.7, -2.4, 2.95), 30), var="edeck.open.pcar", sun=SR, keys=(0.5,))
shot("33", T_, (19, 0), ((8.4, 3.2, 3.75), (3.0, -12, 6.0), 28), ((8.2, 2.8, 3.72), (3.0, -12, 5.9), 30), var="edeck.open", sun=SS, keys=(0.5,))
shot("34", T_, (19, 4), ((5.4, -1.2, 3.75), (14.2, -3.55, 3.42), 27), ((6.1, -1.25, 3.75), (14.2, -3.65, 3.42), 28.5), var="edeck", sun=SR, keys=(0.5,))
shot("35", T_, (19, 6), ((7.62, -2.62, Q + 1.24), (8.30, .3, Q + 1.10), 33), ((7.70, -2.42, Q + 1.24), (8.33, .3, Q + 1.13), 35), var="edeck.shut.pcar", sun=SR, keys=(0.5,))
shot("36", T_, "lever", ((16.4, -9.5, 3.55), (14.70, -6.33, 3.25), 32), ((16.3, -9.3, 3.52), (14.74, -6.33, 3.22), 33.5), var="edeck.shut", keys=(0.5,))
shot("37", T_, "roof", ((16.3, -11.7, 5.50), (12.1, -3.3, 2.6), 22.7), F1, var="shut", keys=(0.0, 1.0))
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
