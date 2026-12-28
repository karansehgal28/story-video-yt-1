"""The submarine film: 50 pictures, timed on the words. python plan.py prints the list and flags pictures over 2 seconds."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T4 = "/home/claude/jet/sub/"
FPS, OV = 30, 1.0667


LINES = [
    ("n", "He took the wheels off his boss's truck and bolted them onto a brand-new submarine."),
    ("n", "And when his boss sees it, he swallows his whistle."),
    ("b", "Is that a submarine or a shopping cart?"),
    ("n", "You see, his company is building the deepest submarine in the world, to fix a cable that snapped."),
    ("n", "And if it works, the whole island gets its internet back."),
    ("n", "He's the youngest engineer on the job, and if he's wrong, he's fired."),
    ("n", "But he won't take off a single wheel."),
    ("n", "The other engineers keep theirs smooth like a whale, the way it's always been done."),
    ("n", "Theirs is twice as fast, while his gets a parking ticket."),
    ("n", "Soon the whole island calls it the shopping cart, and it gets one sailor."),
    ("n", "He lost a bet."),
    ("n", "Then comes the big dive, and something weird happens."),
    ("n", "His submarine sinks to the bottom and stays there."),
    ("n", "No alarm."),
    ("n", "No call for help."),
    ("n", "And his boss is thrilled."),
    ("b", "See? It's so bad it can't even swim!"),
    ("n", "You see, it's all mud down there, and his wheels roll right over it to the cable."),
    ("n", "But the smooth one lies down to grab it, and gets stuck like a boot."),
    ("n", "So he fixes the cable, and every phone on the island goes ping."),
    ("n", "And when the mud lets go, the smooth one flies up like soap, right as his boss goes live to take the credit."),
]
GAP = {0: .24, 1: .10, 2: .22, 3: .22, 4: .16, 5: .16, 6: .16, 7: .22, 8: .16, 9: .22, 10: .34, 11: .34, 12: .24, 13: .34, 14: .16, 15: .18, 16: .20, 17: .26, 18: .20, 19: .14, 20: .24}
REAL, BURST, FLY, FALL = 1.00, 0.90, 0.80, 0.80   # the wordless end: he realises, the smooth one shoots out, he flies home filming, through the roof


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
EV = dict(real=SPEECH, burst=SPEECH + REAL, fly=SPEECH + REAL + BURST, fall=SPEECH + REAL + BURST + FLY)
END = SPEECH + REAL + BURST + FLY + FALL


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


def shot(id, set_, at, a, b=None, mid=None, **k):
    cam = [(0.0, *a)] + ([(m[0], *m[1:]) for m in mid] if mid else []) + ([(1.0, *b)] if b else [])
    s = Shot(id, set_, at, cam, **k); ORDER.append(s); S[id] = s


# ------------------------------------------------------------------ the pictures, in order.  at = (line, word[, seconds later])
W_, H_, D_, B_, V_ = "shop", "harbor", "deep", "sea", "void"
SB, SH = (-.50, -.46, -.73), (.46, .52, -.72)                            # sun for looks out to sea, sun for looks at the village
F1 = ((-1.62, -5.85, 1.32), (.42, -2.2, 2.52), 23)                       # the first picture = the last one
shot("01", W_, (0, 0), F1, ((-1.50, -5.60, 1.34), (.44, -2.2, 2.40), 23.5), var="truck.sub", keys=(0.0, 1.0))
shot("02", W_, (0, 5), ((-2.0, -5.7, .72), (.25, -2.3, 1.0), 26), ((-1.85, -5.4, .72), (.25, -2.3, .98), 26.5), var="bricks.sub")
shot("03", W_, (0, 8), ((-1.0, -2.0, .95), (-2.6, 1.0, .88), 29), ((-1.1, -1.75, .92), (-2.6, 1.0, .86), 30), var="sub", keys=(0.5,))
shot("03b", W_, (0, 13), ((-1.0, -5.6, 1.15), (-3.5, 1.2, 1.95), 25), ((-1.2, -6.5, 1.35), (-3.5, 1.2, 2.10), 24), var="trdown.sub", keys=(0.0, 0.5, 1.0))
shot("04", W_, (1, 0), ((1.4, -6.4, 1.45), (-1.9, -1.2, 1.62), 28), ((1.2, -6.0, 1.45), (-1.9, -1.2, 1.62), 28.5), var="sub", keys=(0.5,))
shot("05", W_, (1, 6), ((-1.55, -5.2, 1.42), (-.30, -2.6, 1.40), 40), ((-1.45, -5.0, 1.42), (-.30, -2.6, 1.36), 43), var="sub", keys=(0.5,))
shot("06", W_, (2, 0), ((.1, -5.1, 1.20), (-2.5, .6, 1.78), 27), ((-.1, -4.8, 1.20), (-2.5, .6, 1.80), 28), var="sub", keys=(0.5,))
shot("07", W_, (2, 5), ((-.95, -1.25, .66), (-2.84, 1.26, .62), 33), ((-1.0, -1.05, .64), (-2.84, 1.26, .60), 34), var="subw")
shot("08", W_, (3, 0), ((4.3, -7.7, 1.6), (-1.6, 2.0, 2.05), 24.5), ((4.0, -7.2, 1.6), (-1.6, 2.0, 2.05), 25), var="sub")
shot("08b", W_, (3, 6, .16), ((3.1, -.2, 1.70), (2.75, 4.6, 1.98), 28), ((3.0, .25, 1.75), (2.80, 4.6, 2.02), 29), var="sub")
shot("09", D_, (3, 12), ((-2.6, -4.2, .95), (.3, 0, .50), 30), ((-2.3, -3.9, .90), (.3, 0, .46), 31))
shot("10", D_, (3, 16), ((.10, -2.10, .55), (0, 0, .30), 34), ((.10, -1.95, .55), (0, 0, .30), 36), keys=(0.5,))
shot("11", H_, (4, 0), ((9, -37, 5.0), (-1, 14, 7.0), 28), ((8.2, -33.5, 5.4), (-1, 14, 7.0), 28.5), var="night")
shot("12", H_, (4, 7), ((7.6, -17.6, 1.0), (7.3, -8, 2.15), 27), ((7.5, -16.9, 1.0), (7.3, -8, 2.25), 27.5), var="night", keys=(0.5,))
shot("13", W_, (5, 0), ((.2, -5.3, 1.50), (0, 0, 1.42), 31), ((.1, -4.8, 1.50), (0, 0, 1.42), 32), var="sub", keys=(0.5,))
shot("14", W_, (5, 7), ((2.6, -2.9, 1.60), (4.55, .5, 1.24), 30), ((2.75, -2.65, 1.58), (4.55, .5, 1.24), 31), var="sub", keys=(0.5,))
shot("15", W_, (6, 0), ((.7, -4.4, 1.35), (-1.45, -.6, 1.32), 30), ((.55, -4.1, 1.35), (-1.45, -.6, 1.32), 31), var="sub", keys=(0.5,))
shot("16", W_, (6, 5), ((-.75, -1.5, .98), (-2.65, 1.1, .82), 30), ((-.85, -1.25, .92), (-2.65, 1.1, .80), 31.5), var="sub", keys=(0.5,))
shot("17", H_, (7, 0), ((-.9, -11.8, 1.50), (-6.6, -.6, 1.10), 26), ((-1.4, -11.3, 1.50), (-6.6, -.6, 1.12), 26.5), var="bs.cradle", sun=SH, keys=(0.5,))
shot("18", H_, (7, 5), ((1.6, -12.4, 1.9), (-6.6, -4.2, -.5), 26), ((1.3, -12.2, 1.9), (-6.6, -4.8, -.5), 26.5), var="cradle", sun=SH)
shot("19", V_, (7, 7, .24), ((0, -17.0, 30.4), (0, 0, 30.6), 30), ((.6, -16.2, 30.3), (0, 0, 30.6), 31), keys=())
shot("20", H_, (8, 0), ((0, 3.4, 2.3), (-4, -26, -.3), 26), ((0, 3.1, 2.3), (2, -26, -.3), 27), var="", sun=SB, keys=(0, .5, 1))
shot("21", H_, (8, 6, -.18), ((-3.9, 11.6, 1.45), (-7.4, 1.5, 1.30), 26), ((-3.7, 11.8, 1.45), (-7.4, 2.6, 1.45), 26), var="", sun=SB)
shot("22", H_, (8, 9), ((-2.4, 14.9, 1.45), (-6.3, 8.6, 1.66), 27), ((-2.6, 14.5, 1.45), (-6.3, 8.6, 1.66), 28), var="yq0", sun=SB, keys=(0.5,))
shot("23a", H_, (9, 0), ((-1.7, 2.7, 1.40), (-6.0, 9.6, 1.75), 27), ((-1.9, 3.0, 1.40), (-6.0, 9.6, 1.75), 28), var="yq0", sun=SH, keys=(0.5,))
shot("23", H_, (9, 4), ((-2.1, 7.4, 1.45), (-6.6, 9.0, 1.72), 30), ((-2.3, 7.5, 1.45), (-6.6, 9.0, 1.72), 31.5), var="yq", sun=SH, keys=(0.5,))
shot("24", H_, (9, 9), ((-1.0, -13.8, 2.1), (-2.0, 4, .95), 24), ((-1.4, -13.2, 2.1), (-2.2, 4, .95), 24.5), var="bm.yq", sun=SH)
shot("25", H_, (9, 13), ((-9.6, 14.6, 1.40), (-4.7, 5.6, 1.30), 28), ((-9.4, 14.3, 1.40), (-4.7, 5.6, 1.28), 29), var="yq", sun=SB, keys=(0.5,))
shot("26", H_, (10, 0), ((-2.5, .4, 1.45), (-2.2, 5, 1.32), 32), ((-2.5, .8, 1.45), (-2.2, 5, 1.32), 33.5), var="yq", sun=SH, keys=(0.5,))
shot("27", H_, (11, 0), ((7.5, -1.4, 2.35), (7.0, -20, -.30), 26), ((7.5, -2.0, 2.30), (7.0, -20, -.50), 27), var="", sun=SB)
shot("28", V_, (11, 5), ((.5, -13.0, 30.8), (.5, 0, 29.8), 28), ((.3, -12.6, 30.8), (.5, 0, 29.4), 28), keys=())
shot("29", V_, (12, 0), ((-1.2, -13.4, 29.4), (.6, 0, 30.2), 28), ((-1.0, -13.0, 29.6), (.6, 0, 28.6), 28), keys=())
shot("30", D_, (12, 5), ((-6.4, -5.4, 1.30), (-.4, -12.8, 1.90), 26), ((-6.1, -5.7, 1.25), (-.4, -12.8, 1.75), 27))
shot("31", B_, (13, 0), ((1.5, 3.9, 1.80), (0, .1, 1.52), 33), ((1.4, 3.7, 1.80), (0, .1, 1.52), 34), var="boat", sun=SB, keys=(0.5,))
shot("32", B_, (14, 0), ((1.05, -.42, 1.98), (.30, .86, 1.60), 36), ((1.0, -.34, 1.94), (.32, .86, 1.60), 38), var="boat", keys=(0.5,), sun=SH)
shot("33", B_, (15, 0), ((-.12, -.30, 1.95), (-.27, .78, 1.70), 32), ((-.16, -.22, 1.92), (-.27, .78, 1.69), 34), var="boat", keys=(0.5,), sun=SH)
shot("34", B_, (15, 4), ((-1.7, 3.5, 1.65), (0, .0, 1.55), 34), ((-1.55, 3.2, 1.65), (0, .0, 1.58), 36), var="boat", sun=SB, keys=(0.5,))
shot("34b", B_, (16, 3), ((1.5, .2, 1.72), (-.1, -2.2, 1.22), 30), ((1.35, 0, 1.70), (-.1, -2.2, 1.22), 31), var="boat", sun=SB, keys=(0.5,))
shot("35", D_, (17, 0), ((-4.6, -6.0, 1.10), (-.5, -12.4, 1.75), 27), ((-4.3, -6.3, 1.05), (-.5, -12.0, 1.70), 28))
shot("36", D_, (17, 7), ((3.9, -11.2, .60), (-.3, -10.9, 1.15), 27), ((3.7, -8.9, .55), (-.3, -9.1, 1.05), 28), keys=(0, .5, 1))
shot("37", D_, (17, 12), ((1.75, 2.5, .62), (-.2, -2.4, 1.05), 28), ((1.6, 2.2, .60), (-.2, -2.4, 1.0), 29), keys=(0.5,))
shot("38", D_, (18, 0), ((8.2, -9.8, 1.95), (15.2, -2.6, 1.25), 26), ((8.5, -9.4, 1.75), (15.2, -2.6, 1.10), 27))
shot("39", D_, (18, 8), ((11.2, -7.4, 1.35), (13.6, -3.4, 1.25), 33), ((11.3, -7.2, 1.30), (13.6, -3.4, 1.10), 34), keys=(0.5,))
shot("40", D_, (18, 12), ((27.8, -7.8, 1.55), (22.2, -2.8, 1.0), 27), ((27.4, -7.6, 1.45), (22.2, -2.8, .95), 28), keys=(0.5,))
shot("41", D_, (19, 0), ((2.0, -2.2, 1.10), (.05, -.2, .50), 32), ((1.85, -2.0, 1.02), (.05, -.2, .46), 34), var="yr")
shot("42", D_, (19, 5), ((-2.5, -3.0, 1.15), (-11, .2, .55), 28), ((-8.5, -2.8, 1.25), (-17, .2, .70), 28), keys=(0, .33, .66, 1))
shot("43", H_, (19, 8), ((7.6, -15.6, 1.35), (7.35, -8, 1.38), 31), ((7.55, -14.8, 1.35), (7.35, -8, 1.38), 32), var="", sun=SH)
shot("44", D_, (20, 0), ((8.8, -9.8, 1.7), (15.6, -2.6, 1.5), 25), ((8.8, -9.8, 1.7), (15.6, -2.6, 2.4), 25))
shot("44b", V_, (20, 6), ((0, -15.0, 29.0), (0, 0, 31.5), 26), ((0, -15.0, 29.4), (0, 0, 35.0), 26), keys=())
shot("45", "bath", (20, 11, -.06), ((.1, -1.9, 1.35), (0, .7, 1.16), 30), ((.1, -1.75, 1.35), (0, .7, 1.22), 31), keys=(0.5,))
shot("46", B_, (20, 13), ((.9, 3.6, 1.70), (-.05, 0, 1.52), 36), ((.8, 3.3, 1.70), (-.05, 0, 1.55), 38), var="boat", sun=SB, keys=(0.5,))
shot("47", B_, (20, 17), ((1.3, -4.0, 1.70), (-.10, -.6, 1.52), 32), ((1.2, -3.7, 1.70), (-.10, -.6, 1.55), 33), var="boat", sun=SH, keys=(0.5,))
shot("48", B_, "real", ((.75, -3.5, 1.62), (-.05, -.6, 1.48), 38), ((.6, -3.1, 1.62), (-.05, -.6, 1.52), 42), var="boat", sun=SH, keys=(0.0, 0.5))
shot("49", B_, "burst", ((3.6, -25, 2.8), (0, 0, 4.6), 27), ((3.8, -25, 2.8), (0, 0, 6.6), 27), var="", sun=SH)
shot("49b", H_, "fly", ((3.4, -14.8, 1.9), (4.5, 16, 8.2), 25), ((3.8, -14.2, 1.9), (2.5, 16, 8.8), 25), var="yq", sun=SH)
shot("50", W_, "fall", ((-1.80, -6.15, 1.30), (.40, -2.2, 2.56), 22.6), F1, var="truck.sub+", keys=(0.0, 0.5))
X50 = Shot("50h", W_, "fall", S["50"].cam, keys=(0.4, 1.0), var="truck.sub"); S["50h"] = X50     # the same view once the boss is through the roof
for i, s in enumerate(ORDER):
    s.t0 = EV[s.at] if isinstance(s.at, str) else (WT[s.at[0]][s.at[1]][1] + (s.at[2] if len(s.at) > 2 else 0.0) if i else 0.0)
for a, b in zip(ORDER, ORDER[1:]):
    a.t1 = b.t0
ORDER[-1].t1 = END; X50.t0, X50.t1 = S["50"].t0, S["50"].t1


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
