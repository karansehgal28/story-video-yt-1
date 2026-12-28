"""The supercar film: 50 pictures, timed on the words. python plan.py prints the list and flags pictures over 2 seconds."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T4 = "/home/claude/jet/car/"
FPS, OV = 30, 1.0667


LINES = [
    ("n", "He sawed a hole in a brand-new supercar and stuck a giant fan in it."),
    ("n", "And when his boss sees it, he spits out his coffee."),
    ("n", "The fan spits it back."),
    ("b", "Is that a supercar or a hair dryer?"),
    ("n", "You see, his company is building the lightest supercar in the world."),
    ("n", "Even the screws are on a diet."),
    ("n", "He's the youngest engineer on the job, and he just made it heavier."),
    ("n", "But he won't take out a single blade."),
    ("n", "The other engineers put a giant wing on theirs, the way it's always been done."),
    ("n", "Theirs turn every head, while his blows the mayor's hair into the sea."),
    ("n", "Soon the whole town calls it the hair dryer, and it gets one customer."),
    ("n", "A wet poodle."),
    ("n", "Then comes race day, and something weird happens."),
    ("n", "His car starts to sink."),
    ("n", "The tires aren't flat."),
    ("n", "The poodle only had a salad."),
    ("n", "And his boss is thrilled."),
    ("b", "See? It's so heavy it can't even stand up!"),
    ("n", "You see, his fan sucks the air from under the car, so it grips the road like a vacuum cleaner."),
    ("n", "But a wing only works when you're fast."),
    ("n", "Brake for a corner, and it lets go."),
    ("n", "So his car takes the first corner like it's on rails, and the other one just keeps going, right as his boss waves goodbye with both hands."),
]
GAP = {0: .24, 1: .10, 2: .22, 3: .22, 4: .16, 5: .16, 6: .16, 7: .22, 8: .16, 9: .22, 10: .34, 11: .34, 12: .24, 13: .34, 14: .16, 15: .18, 16: .20, 17: .26, 18: .20, 19: .14, 20: .24}
REAL, CRASH, FLY, FALL = 0.70, 0.75, 0.95, 0.75   # the wordless end: he realises, through the fence, off the awning, through the roof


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
END = SPEECH + REAL + CRASH + FLY + FALL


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


def road(s, off=0.0):
    """Middle of the race road (see cliff.py): x, y, yaw at s metres after the start line, 'off' metres to the right."""
    YC, R, TURN = 240.0, 25.0, math.radians(118); a = min(max((s - YC) / R, 0), TURN); e = max(0, s - YC - R * TURN); x, y = -R + R * math.cos(a) - e * math.sin(a), min(s, YC) + R * math.sin(a) + e * math.cos(a); return x + off * math.cos(a), y + off * math.sin(a), a


class Move(Shot):
    """A lens that drives along: the camera path is written relative to a point that moves down the road (x right, y ahead)."""
    def frame(self, u):
        s0, s1, off = self.o["mv"][:3]; f = self.o["mv"][3] if len(self.o["mv"]) > 3 else (lambda q: q); q = f(min(1.0, max(0.0, u))); return (off, s0 + (s1 - s0) * q, 0.0) if self.o.get("line") else road(s0 + (s1 - s0) * q, off)

    def pose(self, u):
        l, g, f = super().pose(u); x, y, a = self.frame(u); w = lambda p: np.array([x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), p[2]]); return w(l), w(g), f


def shot(id, set_, at, a, b=None, mid=None, **k):
    cam = [(0.0, *a)] + ([(m[0], *m[1:]) for m in mid] if mid else []) + ([(1.0, *b)] if b else [])
    s = (Move if "mv" in k else Shot)(id, set_, at, cam, **k); ORDER.append(s); S[id] = s


def span(k): return [i / (k - 1) for i in range(k)]


# ------------------------------------------------------------------ the pictures, in order.  at = (line, word[, seconds later])
W_, T_, C_ = "shop", "town", "cliff"
F1 = ((-1.62, -5.85, 1.32), (.42, -2.2, 2.05), 24)                       # the first picture = the last one
shot("01", W_, (0, 0), F1, ((-1.40, -5.45, 1.36), (.46, -2.2, 1.95), 24.5), var="cut")
shot("02", W_, (0, 6), ((-2.7, -5.6, .72), (-.10, -1.6, .88), 27), ((-2.5, -5.2, .72), (-.10, -1.6, .86), 28), var="hole")
shot("03", W_, (0, 9), ((2.05, -5.35, 1.40), (.02, -2.2, 1.04), 30), ((1.70, -4.95, 1.34), (.02, -2.2, 1.00), 31.5), var="hole")
shot("04", W_, (1, 0), ((1.35, -6.9, 1.45), (-2.45, -3.75, 1.42), 30), ((1.15, -6.6, 1.45), (-2.35, -3.8, 1.42), 31), var="fan")
shot("05", W_, (1, 6), ((.12, -2.75, 1.20), (-.55, -5.6, 1.42), 31), ((.12, -2.75, 1.20), (-.55, -5.6, 1.45), 33), var="fan", keys=(0.5,))
shot("06", W_, (2, 0), ((-4.35, -3.98, 1.30), (.1, -3.38, 1.20), 26), ((-4.05, -3.98, 1.30), (.1, -3.40, 1.24), 27), var="fan")
shot("07", W_, (3, 0), ((0, -8.3, 1.50), (0, -3, 1.45), 32), ((0, -7.9, 1.50), (0, -3, 1.46), 33.5), var="fan")
shot("08", W_, (3, 5), ((-.35, -7.1, 1.50), (-.42, -3.6, 1.45), 38), ((-.35, -6.7, 1.50), (-.42, -3.6, 1.47), 41), var="fan", keys=(0.5,))
shot("09", W_, (4, 0), ((2.3, -7.2, 1.45), (-.2, -2.4, 1.30), 32), ((1.9, -7.0, 1.45), (-.3, -2.4, 1.30), 33), var="fan")
shot("10", W_, (4, 6), ((-2.7, -6.5, .85), (.05, -1.1, 1.62), 25.5), ((-2.35, -6.1, .85), (.05, -1.1, 1.64), 26), var="lift")
shot("11", W_, (5, 0), ((3.18, -6.88, 1.28), (3.36, -5.7, 1.16), 38), ((3.24, -6.78, 1.27), (3.38, -5.7, 1.16), 39), var="fan")
shot("12", W_, (5, 3), ((3.62, -6.80, 1.26), (3.74, -5.7, 1.15), 40), ((3.66, -6.70, 1.25), (3.74, -5.7, 1.15), 42), var="fan", keys=(0.5,))
shot("13", W_, (6, 0), ((0, -9.0, 1.50), (0, -4.2, 1.42), 32), ((0, -8.6, 1.50), (0, -4.2, 1.44), 33.5), var="fan")
shot("14", W_, (6, 7), ((-1.00, -7.8, 1.30), (-.80, -2, 1.36), 27.5), ((-1.10, -7.4, 1.30), (-.86, -2, 1.36), 28.5), var="scale")
shot("15", W_, (7, 0), ((-4.4, -5.9, 1.25), (-.05, -2.9, 1.08), 33), ((-4.1, -5.7, 1.25), (-.05, -2.9, 1.08), 34), var="fan")
shot("16", W_, (7, 6), ((.85, -5.35, 1.30), (.30, -2.15, 1.00), 38), ((.75, -5.05, 1.28), (.30, -2.15, .98), 39.5), var="blades", keys=(0.5,))
shot("17", W_, (8, 0), ((-2.1, -5.7, 1.50), (-7, -3.6, 1.78), 26), ((-2.45, -5.55, 1.50), (-7, -3.6, 1.78), 26.5), var="red")
shot("18", W_, (8, 6), ((-2.5, -5.9, 2.75), (.05, -1.7, 1.28), 31), ((-2.1, -5.7, 2.75), (.05, -1.7, 1.28), 32), var="red")
shot("19", W_, (8, 9), ((0, -7.9, 2.75), (0, -2.1, 1.22), 31), ((0, -7.5, 2.75), (0, -2.1, 1.22), 32), var="red")
shot("20", T_, (9, 0), ((-1.7, -6.6, 1.50), (-2.6, 3, 1.35), 27), ((-1.7, -6.3, 1.50), (-2.3, 3, 1.35), 27.5), var="none")
shot("21", T_, (9, 4), ((2.1, 9.5, 1.55), (-2.9, 0, 1.40), 28), ((2.0, 9.1, 1.55), (-2.9, 0, 1.40), 28.5), var="none", keys=(0.5,))
shot("22", T_, (9, 7), ((-.2, -4.2, 1.62), (4.6, 2.2, 1.80), 30), ((1.35, -2.0, 1.62), (5.30, 2.35, 1.92), 35), var="none")
shot("23", T_, (10, 0), ((-1.0, -7.6, 1.45), (.45, -1.5, 1.25), 32), ((-.9, -7.2, 1.45), (.45, -1.5, 1.27), 33), var="parked")
shot("23b", T_, (10, 6), ((1.55, -5.4, 1.45), (-.72, -.93, 1.42), 33.5), ((1.42, -5.15, 1.45), (-.74, -.90, 1.44), 34.5), var="parked", keys=(0.5,))
shot("24", T_, (10, 9), ((.2, -8.2, 1.50), (0, -3, 1.30), 32), ((.2, -7.8, 1.50), (0, -3, 1.32), 33), var="parked", keys=(0.5,))
shot("25", T_, (11, 0), ((-1.3, -6.4, .80), (.05, -3.6, .78), 40), ((-1.2, -6.1, .80), (.05, -3.6, .80), 42), var="parked", keys=(0.5,))
shot("26", T_, (11, 2, .30), ((1.7, -7.0, 1.20), (-.1, -3.3, 1.10), 34), ((1.6, -6.7, 1.20), (-.1, -3.3, 1.12), 35), var="parked", keys=(0.5,))
shot("27", C_, (12, 1), ((-.55, 9.0, 1.20), (.12, 0, 2.06), 25), ((-.48, 8.3, 1.16), (.12, 0, 2.04), 25.3), var="start", keys=(0.5,))
shot("28", C_, (12, 5), ((-.25, -11.0, 1.15), (-.45, -2, 1.30), 29), ((-.25, -10.6, 1.12), (-.45, -2, 1.30), 30), sun=(-.35, .45, -.82))
shot("29", C_, (13, 0), ((-3.78, 1.95, .74), (-.70, .50, .68), 31), ((-3.45, 1.72, .70), (-.70, .52, .64), 31.5), mv=(40, 78, .9), keys=span(16), bg=.5)
shot("30", C_, (14, 0), ((-3.3, 2.90, .62), (-.95, 1.48, .53), 36), ((-3.1, 2.80, .60), (-.95, 1.50, .51), 38), mv=(86, 110, .9), keys=span(11), bg=.5)
shot("31", C_, (15, 0), ((-1.25, 4.0, 1.52), (.24, -.15, 1.03), 54), ((-1.15, 3.7, 1.48), (.24, -.15, 1.03), 57), mv=(60, 92, .6), keys=span(13), bg=.5)
shot("32", C_, (16, 0), ((-.45, 7.0, 1.38), (-.10, 0, 1.00), 30), ((-.35, 6.6, 1.38), (-.10, 0, 1.03), 31), mv=(112, 152, 0), keys=span(15), bg=.5)
shot("33", C_, (17, 0), ((-1.15, 2.75, 1.42), (1.32, -.10, 1.10), 34), ((-1.05, 2.60, 1.42), (1.32, -.10, 1.12), 36), mv=(100, 132, 0), keys=span(12), bg=.5)
shot("34", C_, (17, 5), ((-.45, 7.7, 1.05), (.00, 0, 1.0), 29), ((-.45, 7.3, 1.05), (-.45, 0, 1.0), 31), mv=(142, 172, 0), keys=span(11), bg=.5)
shot("35", "cut", (18, 0), ((3.00, -4.62, 1.78), (-.10, -.80, .60), 31.5), ((3.62, -3.62, 1.46), (-.10, -.86, .62), 30))
shot("36", "under", (18, 7), ((.10, 1.35, .33), (0, -3, .50), 22), ((.04, -.15, .38), (0, -3, .55), 22))
shot("37", C_, (18, 11), ((3.6, 4.6, .55), (-.1, -.1, .62), 32), ((3.3, 4.2, .50), (-.1, -.1, .60), 33.5), mv=(60, 86, -.6), keys=span(9), bg=.5)
shot("38", "room", (18, 16), ((-.30, -4.5, 1.45), (.36, 0, 1.30), 30), ((-.18, -4.1, 1.45), (.36, 0, 1.34), 31.5))
shot("39", C_, (19, 0), ((-2.8, -6.3, 2.15), (.10, -1.1, 1.62), 31), ((-2.6, -5.9, 2.10), (.10, -1.1, 1.62), 32.5), mv=(96, 122, .4), keys=span(10), bg=.5, sun=(.42, .42, -.80))
shot("39b", C_, (19, 5), ((1.75, 5.0, .80), (-.05, -.7, 1.45), 29), ((1.6, 4.6, .78), (-.05, -.7, 1.47), 30), mv=(130, 156, .4), keys=span(9), bg=.5)
shot("40", C_, (20, 0), ((-.6, 0, 1.55), (5.4, 26, 1.95), 38), ((-.6, 0, 1.50), (5.0, 26, 1.95), 41), mv=(217, 232, 0), keys=span(5), var="holes", sun=(.40, .50, -.77))
shot("41", C_, (20, 4), ((1.9, -6.2, 1.75), (.05, -1.2, 1.62), 31), ((1.7, -5.6, 1.70), (.05, -1.2, 1.62), 32), mv=(196, 217, .9, lambda q: q * (1.28 - .28 * q)), keys=span(9), var="holes", sun=(.42, .42, -.80))
PX = lambda s, o, z: (*road(s, o)[:2], z)
shot("42", C_, (21, 0), (PX(268.5, 1.4, 3.4), PX(252, -.9, .3), 47), (PX(270, 1.4, 3.1), PX(269.8, -1.6, .3), 24), mid=[(.5, PX(269, 1.4, 3.3), PX(259, -1.1, .3), 34), (.8, PX(269.5, 1.4, 3.2), PX(264.5, -1.5, .3), 26)], var="holes", keys=(0, .30, .55, .75, .88, 1.0), sun=(-.22, -.72, -.66))
shot("43", C_, (21, 7), ((.42, 1.42, 1.16), (.10, -.25, 1.00), 27), ((.30, 1.36, 1.15), (.10, -.25, 1.01), 28), mv=(246, 268, -1.9), keys=span(12), bg=.5, var="holes")
shot("44", C_, (21, 11), ((.1, 226.2, 3.1), (1.15, 238.5, .20), 28), ((.8, 239.0, 2.95), (1.3, 253.5, .55), 29), mid=[(.5, (.3, 232.0, 3.05), (.75, 245.5, .28), 28)], var="holes", keys=(0, .25, .5, .75, 1.0), sun=(.40, .50, -.77))
shot("45", C_, (21, 18), ((-1.6, 4.4, 1.50), (-.20, -.1, 1.12), 37), ((-1.5, 4.1, 1.48), (-.20, -.1, 1.13), 39), mv=(214, 226, 1.9), line=1, keys=span(6), bg=.5, var="holes")
shot("46", C_, (21, 22), ((.25, 4.7, 1.55), (-.25, -.1, 1.36), 33), ((.15, 4.3, 1.53), (-.25, -.1, 1.38), 34.5), mv=(222, 237, 1.9), line=1, keys=span(8), bg=.5, var="holes")
shot("46b", C_, (21, 25), ((.45, -5.5, 3.05), (-.10, 3, 1.35), 30), ((.40, -5.1, 3.00), (-.10, 3, 1.40), 31), mv=(239, 247, 1.9), line=1, keys=span(6), var="holes", sun=(.40, .50, -.77))
shot("47", C_, "real", ((-.75, 3.5, 1.56), (-.30, -.1, 1.27), 40), ((-.65, 3.1, 1.58), (-.30, -.1, 1.30), 44), mv=(244, 249, 1.9), line=1, keys=span(4), bg=.5, var="holes")
shot("48", C_, "crash", ((-1.4, 246.6, 1.75), (2.3, 256.0, 1.72), 31), ((-1.2, 247.2, 1.75), (2.3, 256.0, 1.75), 32), var="boss", keys=(0.5,), sun=(.40, .50, -.77))
shot("49", T_, "fly", ((.9, -5.2, 1.10), (-4.9, 1.2, 3.75), 25), ((.95, -5.0, 1.10), (-4.2, 1.5, 3.95), 25), var="none")
shot("50", W_, "fall", ((-1.80, -6.15, 1.30), (.40, -2.2, 2.12), 23.6), F1, var="cut+", keys=(0.0, 0.5))
X50 = Shot("50h", W_, "fall", S["50"].cam, keys=(0.4, 1.0), var="cut"); S["50h"] = X50            # the same view once the boss is through the roof
EV = dict(real=SPEECH, crash=SPEECH + REAL, fly=SPEECH + REAL + CRASH, fall=SPEECH + REAL + CRASH + FLY)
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
