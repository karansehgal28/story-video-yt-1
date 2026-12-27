"""The film: script, pictures, cameras. Every picture starts on a word, so a new recording only moves the cuts.
Camera paths run over u = 0..1 of their picture; plates are rendered at fixed u and stay valid whatever the voice does."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T3 = "/home/claude/jet/train/"
FPS, OV = 30, 1.0667
LINES = [
    ("n", "He bolted a nose longer than a bus onto a brand-new train."),
    ("n", "And when his boss sees it, he goes bright red."),
    ("b", "Is that a train or Pinocchio?"),
    ("n", "You see, his company is building the fastest train in the world, straight through the mountains of Japan."),
    ("n", "And if it works, it'll even beat the plane."),
    ("n", "He's the youngest engineer on the job, and the nose just ate the front seats."),
    ("n", "But he won't cut off a single inch."),
    ("n", "The other engineers keep theirs short and round, the way it's always been done."),
    ("n", "Theirs have room for everybody, while his leaves grandma on the platform."),
    ("n", "Soon the whole country calls it Pinocchio, and it leaves with one passenger."),
    ("n", "A bird."),
    ("n", "Then comes the first tunnel, and something weird happens."),
    ("n", "His train doesn't make a sound."),
    ("n", "No windows rattle."),
    ("n", "The cat doesn't even wake up."),
    ("n", "And his boss is thrilled."),
    ("b", "See? It's so slow you can't even hear it!"),
    ("n", "You see, his long nose lets the air slip right past."),
    ("n", "But a round one goes into the tunnel like a cork, and all that air has only one way out."),
    ("n", "So when the next round train slams in, the other end goes off like a cannon, right as his boss leans in to listen."),
]
GAP = {0: .28, 1: .16, 2: .26, 3: .14, 4: .22, 5: .16, 6: .26, 7: .18, 8: .24, 9: .30, 10: .30, 11: .24, 12: .34, 13: .16, 14: .18, 15: .16, 16: .26, 17: .16, 18: .22}
REAL, BOOM, FLY, CRASH = 0.72, 0.80, 0.95, 0.70   # the wordless end: he realises, blast, flight, through the wall


def times():
    """[(word, start, end)] per line: from the recording if there is one, else a guess at the usual speed."""
    p = T3 + "voice/words.json"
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
END = SPEECH + REAL + BOOM + FLY + CRASH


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


# ------------------------------------------------------------------ the pictures, in order
V, H_, C, X = "valley", "shop", "cabin", "cut"
shot("01", H_, (0, 0), ((0.42, -8.05, 1.80), (2.02, -4.55, 1.80), 29), ((0.62, -7.55, 1.84), (2.02, -4.55, 1.86), 29.5), var="hole")
shot("02", H_, (0, 4), ((-0.05, -12.8, 8.6), (-0.05, 0.6, 0.2), 26), ((-0.05, -11.2, 9.1), (-0.05, 2.3, 0.2), 26), var="bus")
shot("03", H_, (0, 8), ((0.55, -11.9, 0.95), (1.75, -1.0, 2.5), 30), ((0.95, -10.6, 1.05), (1.85, -1.0, 2.3), 30), var="hole")
shot("04", H_, (1, 0), ((4.60, -10.1, 1.75), (0.55, -4.5, 1.55), 30), ((4.40, -9.7, 1.72), (0.45, -4.5, 1.58), 31), var="hole")
shot("05", H_, (1, 6), ((-2.75, -7.6, 1.62), (-1.45, -5.0, 1.66), 36), ((-2.55, -7.2, 1.64), (-1.45, -5.0, 1.70), 38), var="hole", keys=(0.5,))
shot("06", H_, (2, 0), ((-2.3, -8.5, 1.45), (1.05, -4.5, 1.95), 31), ((-2.05, -8.2, 1.45), (1.05, -4.5, 1.98), 32), var="hole")
shot("07", H_, (2, 4), ((0.45, -9.6, 1.35), (0.55, -5.6, 1.62), 32), ((0.45, -9.0, 1.40), (0.55, -5.6, 1.66), 33), var="hole")
shot("08", H_, (3, 0), ((1.55, -8.5, 2.30), (2.02, -4.6, 2.12), 32), ((1.62, -7.7, 2.36), (2.02, -4.6, 2.20), 33), var="hole")
shot("09", V, (3, 6), ((-1.3, -85.5, 1.5), (0.05, -60, 4.6), 29), ((-1.3, -86.8, 1.5), (2.1, -60, 4.4), 29), mid=[(0.62, (-1.3, -86.3, 1.5), (0.15, -60, 4.6), 29)], near=(0, -76, 16))
shot("10", V, (3, 12), ((17.5, -97, 32.5), (-1.6, -14, 23.6), 33), ((12.5, -84, 30), (-1.6, -14, 22.8), 33), near=(-10, -38, 34), clear=((16, -92, 46), (14, -52, 17), (13, -36, 12)))
shot("11", V, (4, 0), ((-3.5, -46.4, 2.55), (0.30, -53.4, 1.95), 30), ((-3.2, -42.8, 2.55), (0.30, -49.8, 1.98), 31), near=(-1, -52, 13), turned=True)
shot("12", V, (4, 4), ((-13.5, -44.0, 2.9), (-0.6, -62.0, 7.6), 27), ((-13.5, -40.0, 2.9), (-0.6, -58.0, 7.6), 27), near=(-9, -54, 15), turned=True)
shot("13", H_, (5, 0), ((-2.2, -9.4, 1.30), (-4.3, -2.0, 1.75), 31), ((-2.4, -8.7, 1.30), (-4.2, -2.0, 1.72), 32), var="hole")
shot("14a", H_, (5, 7), ((-3.15, -9.0, 1.42), (-3.75, -3.6, 1.55), 32), ((-3.20, -8.6, 1.42), (-3.75, -3.6, 1.55), 33), var="hole", keys=(0.5,))
shot("14b", "paper", (5, 10), ((0, -3.2, 0), (0, 0, 0), 36), keys=())
shot("15", H_, (6, 0), ((-2.6, -7.7, 1.60), (0.95, -3.1, 1.70), 32), ((-2.35, -7.4, 1.60), (0.95, -3.1, 1.72), 33), var="hole")
shot("16", H_, (6, 5), ((0.62, -6.75, 2.35), (1.92, -4.55, 2.02), 36), ((0.72, -6.45, 2.35), (1.92, -4.55, 2.02), 37), var="hole", keys=(0.5,))
shot("17a", H_, (7, 0), ((-3.4, -10.6, 1.25), (0.9, -5.2, 1.95), 28), ((-2.9, -10.2, 1.25), (1.0, -5.2, 1.95), 28.5), var="round")
shot("17b", H_, (7, 3), ((1.15, -10.4, 1.35), (1.98, -5.6, 1.98), 30), ((1.35, -9.7, 1.40), (1.98, -5.6, 1.98), 31), var="round")
shot("18", H_, (7, 8), ((3.3, -9.35, 2.05), (2.55, -6.0, 1.86), 34), ((3.2, -8.95, 2.05), (2.55, -6.0, 1.88), 35), var="round")
shot("19", V, (8, 0), ((4.15, -122.6, 2.55), (0.75, -116.4, 2.72), 29), ((4.05, -121.6, 2.55), (0.75, -115.8, 2.72), 29.5), near=(0, -112, 10), stat=True)
shot("20", V, (8, 5), ((4.75, -119.6, 2.30), (1.55, -115.9, 2.28), 28), ((4.50, -119.3, 2.30), (1.55, -115.9, 2.28), 29), near=(0, -112, 10), stat=True)
shot("21", V, (8, 9), ((3.35, -123.6, 2.05), (2.75, -116.6, 2.25), 29), ((3.40, -123.0, 2.05), (2.80, -116.6, 2.25), 30), near=(0, -118, 10), stat=True)
shot("22a", V, (9, 0), ((3.0, -131.3, 2.55), (4.75, -124.5, 2.50), 31), ((3.15, -130.6, 2.55), (4.75, -124.5, 2.50), 32), near=(0, -118, 10), stat=True, var="none")
shot("22b", V, (9, 4), ((4.75, -103.4, 2.45), (1.35, -112.5, 2.15), 29), ((4.55, -104.1, 2.42), (1.35, -112.5, 2.15), 29.5), near=(0, -112, 10), stat=True, turned=True)
shot("23a", V, (9, 7), ((-3.4, -131.0, 2.0), (0.4, -116, 2.6), 30), ((-3.4, -130.4, 2.0), (0.4, -112, 2.6), 30), near=(-3, -122, 12), stat=True, var="none")
shot("23b", C, (9, 11), ((0.0, -3.0, 1.50), (0.0, 4.0, 1.42), 24), ((0.0, -1.9, 1.46), (0.0, 4.0, 1.40), 24.5))
shot("24", C, (10, 0), ((0.30, -1.75, 1.28), (1.10, 0.55, 1.12), 34), ((0.38, -1.50, 1.24), (1.10, 0.55, 1.10), 35), keys=(0.5,))
shot("25", V, (11, 0), ((-15.4, -34.6, 1.25), (-2.8, -6.6, 4.2), 29.5), ((-13.4, -31.2, 1.35), (-2.4, -5.6, 4.1), 30), near=(-9, -17, 25))
shot("26", V, (11, 5), ((-1.85, 9.0, 1.75), (0.10, -6.0, 3.0), 27), ((-1.90, 9.7, 1.75), (0.10, -6.0, 2.95), 27), near=(0, -14, 22), turned=True)
shot("27", V, (12, 0), ((-4.7, -21.8, 1.15), (0.35, -4, 3.8), 30), ((-4.75, -21.2, 1.18), (0.25, -4, 3.7), 30.5), near=(-3, -11, 20))
shot("28", "tea", (13, 0), ((0.32, -1.10, 1.30), (0.07, 0.30, 1.17), 34), ((0.26, -0.98, 1.29), (0.07, 0.30, 1.17), 35), keys=(0.5,))
shot("29", V, (14, 0), ((-5.45, -19.3, 0.62), (-3.05, -16.6, 0.72), 34), ((-5.25, -19.1, 0.60), (-3.05, -16.6, 0.70), 36), near=(-4, -16, 9), keys=(0.5,))
shot("30", V, (15, 0), ((3.2, -21.8, 0.95), (-2.6, -8.5, 3.0), 29), ((2.8, -20.9, 0.95), (-2.6, -8.5, 3.0), 30), near=(-2, -12, 18))
shot("31", V, (16, 0), ((-9.6, -25.6, 1.35), (-2.6, -20.0, 2.00), 31), ((-9.2, -25.2, 1.35), (-2.6, -20.0, 2.02), 32), near=(-5, -20, 12))
shot("32", V, (16, 4), ((-2.75, -28.2, 1.15), (-4.7, -19.0, 2.35), 32), ((-2.85, -27.5, 1.15), (-4.75, -19.0, 2.40), 33), near=(-5, -18, 14), extra="board")
shot("33", X, (17, 0), ((-20.5, -29, 5.4), (-19.0, 0, 5.0), 36), ((-13.5, -28, 5.2), (-12.0, 0, 4.8), 36.5))
shot("34", X, (17, 5), ((-9.5, -11.5, 2.5), (-3.2, 0, 2.7), 34), ((-3.9, -11.2, 2.5), (2.35, 0, 3.15), 47))
shot("35", V, (18, 0), ((1.15, -7.5, 0.95), (-0.35, -60, 4.6), 40), ((1.15, -6.4, 0.95), (-0.35, -60, 4.9), 40), near=(0, -24, 16), turned=True)
shot("36", X, (18, 8), ((-24.5, -21, 5.2), (-21.5, 0, 4.6), 34), ((-22.0, -20, 5.0), (-19.0, 0, 4.5), 35))
shot("37", X, (18, 11), ((-6.0, -21, 4.6), (-2.0, 0, 4.4), 33), ((19.0, -21, 4.6), (23.0, 0, 4.4), 33), keys=(0.0, 0.5, 1.0))
shot("38", V, (18, 15), ((2.9, -18.4, 1.10), (-0.7, 0, 4.0), 29), ((2.5, -17.4, 1.10), (-0.7, 0, 3.9), 30), near=(0, -9, 14))
shot("39", V, (19, 0), ((-3.6, 3.3, 11.6), (0.35, -34, 1.6), 31), ((-3.3, 2.7, 11.3), (0.35, -34, 1.6), 31), near=(0, -24, 20), turned=True)
shot("40", V, (19, 6), ((2.95, -15.2, 1.05), (-0.75, -0.5, 3.75), 26), ((2.95, -14.6, 1.05), (-0.70, -0.5, 3.70), 26), near=(3, -9, 14))
shot("41", V, (19, 8), ((0.15, -4.6, 1.35), (-3.0, -13.0, 1.75), 30), ((0.05, -5.1, 1.35), (-3.0, -13.0, 1.75), 31), near=(-3, -12, 16), turned=True)
shot("42", V, (19, 11), ((0.35, 8.0, 2.4), (0.0, 40, 2.9), 23), ((0.25, 4.6, 2.4), (0.0, 40, 2.9), 23), near=(0, -14, 12))
shot("43", V, (19, 16), ((-1.2, -10.4, 1.3), (-0.25, 0, 3.6), 27), ((-1.2, -9.2, 1.35), (-0.35, 0, 3.2), 28), near=(-1, -4, 16))
shot("44", V, (19, 21), ((1.9, -4.4, 1.62), (-1.25, -1.0, 1.72), 34), ((1.75, -4.1, 1.62), (-1.25, -1.0, 1.72), 36), near=(-1, -4, 9), keys=(0.5,))
shot("45", V, "boom", ((-1.5, -17.5, 1.25), (0.0, 0, 4.4), 28), ((-1.5, -18.4, 1.25), (0.0, 0, 4.6), 28), near=(-1, -10, 16))
shot("46", V, "fly", ((14, -96, 41), (-9.0, -14, 38.5), 34), ((14, -96, 41), (-5.0, -14, 38.0), 34), near=(-10, -38, 30), clear=((16, -92, 46), (14, -52, 17), (13, -36, 12)))
shot("47", H_, "crash", ((0.24, -8.50, 1.76), (2.02, -4.55, 1.75), 28.6), ((0.42, -8.05, 1.80), (2.02, -4.55, 1.80), 29), var="whole", keys=(0.0, 0.5))
X47 = Shot("47h", H_, "crash", S["47"].cam, keys=(0.4, 1.0), var="hole"); S["47h"] = X47          # the same view once the boss is through the wall
for i, s in enumerate(ORDER):
    s.t0 = {"boom": SPEECH + REAL, "fly": SPEECH + REAL + BOOM, "crash": SPEECH + REAL + BOOM + FLY}[s.at] if isinstance(s.at, str) else (WT[s.at[0]][s.at[1]][1] if i else 0.0)
for a, b in zip(ORDER, ORDER[1:]):
    a.t1 = b.t0
ORDER[-1].t1 = END; X47.t0, X47.t1 = S["47"].t0, S["47"].t1


def at(t):
    for s in ORDER:
        if t < s.t1 - 1e-6:
            return s
    return ORDER[-1]


if __name__ == "__main__":
    for s in ORDER:
        w = "" if isinstance(s.at, str) else " ".join(x[0] for L in WT for x in L if s.t0 - 1e-6 <= x[1] < s.t1 - 1e-6)
        print(s.id, s.set.ljust(6), "%6.2f %5.2f%s" % (s.t0, s.t1 - s.t0, " LONG" if s.t1 - s.t0 > 2.0 else ""), w)
    print("END %.2f" % END, len(ORDER), "pictures", sum(len(s.keys) for s in ORDER), "plates", sum(len(t.split()) for _, t in LINES), "words")
