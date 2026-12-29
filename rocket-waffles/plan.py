"""The rocket film: the pictures, timed on the words. python plan.py prints the list and flags pictures over 2 seconds."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T4 = "/home/claude/jet/rkt/"
FPS, OV = 30, 1.0667


LINES = [
    ("n", "He bolted four giant metal waffles onto a brand-new rocket."),
    ("n", "And when his boss sees it, he bites his pen in half."),
    ("b", "Is that a rocket or breakfast?"),
    ("n", "You see, his company is building the first rocket that can land on a ship."),
    ("n", "And if it works, they can stop dumping every rocket in the sea."),
    ("n", "He's the youngest engineer on the job, and if it misses, he's paying for it."),
    ("n", "But he won't take off a single waffle."),
    ("n", "The other engineers keep theirs smooth, the way it's always been done."),
    ("n", "Theirs make the front page, while his makes the breakfast menu."),
    ("n", "Soon the whole country calls it Breakfast, and it gets one customer."),
    ("n", "A syrup company."),
    ("n", "Then comes the big day, and something weird happens."),
    ("n", "His rocket comes back."),
    ("n", "Nothing's broken."),
    ("n", "Nobody hit the wrong button."),
    ("n", "And his boss is thrilled."),
    ("b", "See? It's so ugly, even space sent it back!"),
    ("n", "You see, a falling rocket has no steering wheel."),
    ("n", "His has four."),
    ("n", "He tilts them, and the wind pushes the rocket sideways, like your hand out a car window."),
    ("n", "A solid plate would catch the wind like a door."),
    ("n", "His lets it through."),
    ("n", "So his lands right on the ship, and he doesn't pay a cent."),
    ("n", "But a smooth rocket lands wherever it feels like."),
    ("n", "And the next one joins his boss for breakfast, right as he cuts into his waffles."),
]
GAP = {0: .20, 1: .20, 2: .20, 3: .20, 4: .20, 5: .20, 6: .20, 7: .20, 8: .20, 9: .20, 10: .20, 11: .20, 12: .20, 13: .20, 14: .20, 15: .20, 16: .20, 17: .20, 18: .20, 19: .20, 20: .20, 21: .20, 22: .20, 23: .20}
SEE, REAL, BLOW, FALL = .88, .90, .92, .85   # the wordless end: he looks through the waffle, he realises, the engine blows him away, through the roof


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
EV = dict(see=SPEECH + .02, real=SPEECH + .02 + SEE, blow=SPEECH + .02 + SEE + REAL, fall=SPEECH + .02 + SEE + REAL + BLOW)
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


def shot(id, set_, at, a, b=None, mid=None, **k):
    cam = [(0.0, *a)] + ([(m[0], *m[1:]) for m in mid] if mid else []) + ([(1.0, *b)] if b else [])
    s = Shot(id, set_, at, cam, **k); ORDER.append(s); S[id] = s


# ------------------------------------------------------------------ the pictures, in order.  at = (line, word[, seconds later])
W_, H_, Q_, C_, A_, X_, D_, T_ = "hangar", "coast", "ship", "ctrl", "air", "edge", "deep", "tv"
SL, SS = (.44, .56, -.70), (-.50, -.46, -.73)                            # sun for looks at the land, sun for looks out to sea
F1 = ((-2.72, -6.75, 1.22), (-.62, -1.0, 2.62), 23)                      # the first picture = the last one
shot("01", W_, (0, 0), F1, ((-2.62, -6.50, 1.24), (-.62, -1.0, 2.52), 23.5), var="waf", keys=(0.0, 1.0))
shot("02", W_, (0, 4), ((-.30, -10.8, 1.42), (.0, -1, 2.20), 28), ((-.24, -10.3, 1.42), (.0, -1, 2.20), 28.5), var="waf")
shot("02b", W_, (0, 7), ((-8.4, -8.0, 1.65), (.0, 2.4, 2.0), 22), ((-8.0, -8.4, 1.75), (.2, 2.4, 2.1), 22.5), var="waf")
shot("03", W_, (1, 0), ((-1.5, -6.6, 1.42), (-5.7, 1.0, 1.62), 27), ((-1.7, -6.2, 1.42), (-5.7, 1.0, 1.60), 27.5), var="waf", keys=(0.5,))
shot("04", W_, (1, 6), ((-3.7, -4.7, 1.42), (-4.1, -1.6, 1.33), 38), ((-3.75, -4.5, 1.40), (-4.1, -1.6, 1.31), 40), var="waf", keys=(0.5,))
shot("05", W_, (2, 0), ((-3.6, -6.2, 1.30), (-2.9, -2.4, 1.28), 33), ((-3.5, -5.9, 1.30), (-2.9, -2.4, 1.28), 35), var="waf", keys=(0.5,))
shot("06", W_, (2, 5), ((-3.1, -4.7, 1.15), (-2.0, -1.0, 2.05), 29), ((-3.0, -4.5, 1.15), (-2.0, -1.0, 2.05), 30), var="waf", keys=(0.5,))
shot("07", H_, (3, 0), ((-1.0, 7.6, 2.65), (1.3, -14, 1.75), 31), ((-.8, 7.2, 2.65), (1.4, -14, 1.75), 32), var="", sun=SS, keys=(0.5,))
shot("08", W_, (3, 4), ((-6.6, -1.3, 1.42), (-7.7, 1.2, 1.12), 34), ((-6.7, -1.1, 1.40), (-7.7, 1.2, 1.10), 35.5), var="waf", keys=(0.5,))
shot("09", W_, (3, 9), ((-5.7, 1.7, 1.75), (-6.75, 5.6, 2.02), 30), ((-5.7, 2.2, 1.75), (-6.60, 5.6, 1.96), 32), var="waf", keys=(0.0, 1.0))
shot("10", H_, (4, 0), ((5.4, .8, 2.05), (9.4, -20, .55), 27), ((5.5, .5, 2.05), (9.4, -20, .60), 27.5), var="", sun=SS, keys=(0.5,))
shot("11", D_, (4, 6), ((-1.5, -9.4, 2.0), (1.0, 8, 4.6), 24), ((-1.2, -8.9, 1.9), (1.0, 8, 4.4), 24.5), keys=(0.5,))
shot("12", H_, (4, 9), ((8.6, -11.6, 1.55), (7.9, -20, 1.05), 30), ((8.5, -11.9, 1.55), (7.9, -20, 1.10), 31), var="", sun=SS, keys=(0.5,))
shot("13", W_, (5, 0), ((.22, -11.2, 1.45), (0, -6.6, 1.50), 30), ((.12, -10.7, 1.45), (0, -6.6, 1.50), 31), var="waf", keys=(0.5,))
shot("14", W_, (5, 7), ((-4.0, -6.0, .95), (-5.4, .4, .80), 27), ((-4.0, -6.3, 1.0), (-5.4, .4, .80), 27), var="waf", keys=(0.5,))
shot("15", W_, (5, 11), ((-5.4, -2.5, 1.45), (-7.3, 1.6, 1.42), 32), ((-5.5, -2.3, 1.45), (-7.3, 1.6, 1.42), 33), var="waf", keys=(0.5,))
shot("16", W_, (6, 0), ((-4.7, -5.4, 1.22), (-2.35, -1.1, 1.42), 29), ((-4.6, -5.2, 1.22), (-2.35, -1.1, 1.42), 30), var="waf", keys=(0.5,))
shot("17", W_, (6, 6), ((-3.4, -4.6, 1.38), (-2.75, -1.2, 1.28), 33), ((-3.4, -4.3, 1.38), (-2.75, -1.2, 1.28), 35), var="waf", keys=(0.5,))
shot("18", W_, (7, 0), ((-5.0, -4.6, 1.45), (-.9, 1.6, 1.75), 26), ((-4.8, -4.9, 1.45), (-.9, 1.4, 1.75), 26.5), var="chr", keys=(0.5,))
shot("19", W_, (7, 6, -.18), ((-6.6, -7.5, 2.05), (-10.3, -7.3, 2.12), 30), ((-6.9, -7.2, 2.05), (-10.3, -7.2, 2.12), 31), var="waf", keys=(0.5,))
shot("20", H_, (8, 0), ((13.6, -1.2, 1.45), (16.5, 5.4, 1.72), 27), ((13.8, -.9, 1.45), (16.5, 5.4, 1.70), 28), var="", keys=(0.5,))
shot("21", H_, (8, 5), ((-3.9, -4.9, 1.25), (-5.75, -1.0, 1.22), 31), ((-4.0, -4.7, 1.25), (-5.75, -1.0, 1.22), 32), var="", keys=(0.5,))
shot("21b", H_, (8, 9), ((-5.0, -3.2, 1.10), (-5.38, -1.2, .98), 36), ((-5.0, -3.0, 1.08), (-5.38, -1.2, .98), 38), var="", keys=(0.5,))
shot("22", T_, (9, 0), ((-.42, -2.75, 1.78), (-.08, .2, 1.66), 34), ((-.36, -2.5, 1.75), (-.10, .2, 1.66), 36), keys=(0.5,))
shot("23", W_, (9, 7, -.29), ((-.4, -9.2, 1.75), (5.6, -7.5, 1.05), 24), ((-.1, -9.1, 1.75), (5.6, -7.5, 1.05), 25), var="waf.chairs", keys=(0.5,))
shot("24", W_, (10, 0, -.10), ((-4.7, 1.3, 1.50), (-1.25, 4.5, 1.72), 29), ((-4.5, 1.5, 1.50), (-1.25, 4.5, 1.72), 30), var="waf", keys=(0.5,))
shot("25", H_, (11, 0), ((134.5, 12.5, 1.6), (150.6, 40, 10.6), 23), ((134.5, 12.5, 1.6), (150.6, 40, 13.6), 23), var="", keys=(0.0, 1.0))
shot("26", X_, (11, 5), ((-7.5, -20, 15), (.4, 0, 11.0), 24), ((-7.0, -20.5, 15.5), (.4, 0, 11.0), 24), sun=(-.35, .55, -.60), keys=(0.5,))
shot("27", H_, (12, 0, -.10), ((15.6, 2.4, 1.55), (15.2, -20, 6.2), 25), ((15.6, 2.2, 1.55), (15.2, -20, 6.4), 25.5), var="", sun=SS, keys=(0.5,))
shot("28", C_, (13, 0), ((-1.5, -.5, 1.72), (.3, 6, 1.85), 24), ((-1.2, -.2, 1.72), (.3, 6, 1.85), 25), keys=(0.5,))
shot("29", C_, (14, 0), ((.1, 5.4, 1.62), (0, .9, 1.44), 36), ((.0, 5.1, 1.62), (0, .9, 1.44), 37), keys=(0.5,))
shot("30", C_, (15, 0), ((.7, -.6, 1.35), (0, 4.0, 1.75), 27), ((.5, -.3, 1.35), (0, 4.0, 1.75), 27.5), keys=(0.5,))
shot("31", C_, (16, 0), ((.25, 2.2, 1.48), (0, 4.7, 1.42), 29), ((.15, 2.4, 1.48), (0, 4.7, 1.42), 31), keys=(0.5,))
shot("31b", C_, (16, 4), ((2.5, 1.9, 1.45), (-.1, 6, 1.95), 25), ((2.4, 2.1, 1.45), (-.2, 6, 1.95), 26), keys=(0.5,))
shot("32", A_, (17, 0), ((-3.4, -4.6, 20.6), (.2, .7, 6.5), 24), ((-2.6, -5.0, 20.2), (.2, .7, 6.5), 24), var="", sun=SS, keys=(0.0, 1.0))
shot("33", A_, (17, 5), ((-.35, -7.6, .62), (-.05, 0, .06), 44), ((-.25, -7.2, .62), (-.05, 0, .06), 45), var="cab", keys=(0.5,))
shot("34", A_, (18, 0), ((-4.4, -8.4, 17.6), (0, 0, 12.9), 26), ((-4.0, -8.6, 17.4), (0, 0, 12.9), 26), var="", sun=SS, keys=(0.5,))
shot("35", A_, (19, 0), ((-3.3, -4.9, 15.3), (-1.35, -1.2, 13.72), 32), ((-3.2, -4.7, 15.2), (-1.35, -1.2, 13.72), 33), var="", sun=SS, keys=(0.5,))
shot("36", A_, (19, 4), ((-3.0, -27.0, 13.0), (0, 0, 7.6), 31), ((-2.2, -27.0, 12.4), (.4, 0, 7.6), 31), var="", sun=SL, keys=(0.5,))
shot("37", H_, (19, 10), ((27.0, 18.3, 1.44), (27.95, 13.7, 1.30), 31), ((38.0, 18.3, 1.44), (38.95, 13.7, 1.30), 31), var="", sun=SS, keys=(0, .125, .25, .375, .5, .625, .75, .875, 1))
shot("38", H_, (20, 0), ((50.0, -10.2, 1.30), (52.0, 3, 1.62), 26), ((50.3, -10.0, 1.30), (52.3, 3, 1.62), 26.5), var="", keys=(0.5,))
shot("38b", H_, (20, 5), ((53.5, -11.0, 1.15), (51.0, 3, 4.6), 24), ((53.3, -11.0, 1.15), (50.6, 3, 5.6), 24), var="", keys=(0.5,))
shot("39", H_, (21, 0), ((56.2, -9.6, 1.40), (53.6, 3, 1.45), 30), ((56.0, -9.3, 1.40), (53.5, 3, 1.45), 31), var="", keys=(0.5,))
shot("41", Q_, (22, 0), ((-15.5, -27, 2.2), (.6, 0, 8.4), 23), ((-15.0, -26.5, 2.2), (.6, 0, 8.0), 23.5), var="", keys=(0.5,))
shot("42", Q_, (22, 4, .10), ((-5.0, -13.0, 1.5), (.2, 0, 8.2), 22), ((-4.4, -13.2, 1.5), (.2, 0, 8.2), 22), var="his", keys=(0.5,))
shot("43", H_, (22, 7), ((7.0, .9, 1.55), (6.8, -20, 1.80), 29), ((7.0, .6, 1.55), (6.6, -20, 1.85), 30), var="land", sun=SS, keys=(0.5,))
shot("44", Q_, (23, 0), ((-22, -31, 3.0), (7, 0, 7.4), 23), ((-22, -31, 3.0), (8, 0, 6.6), 23), var="", keys=(0.5,))
shot("45", H_, (23, 5), ((7.4, -14.6, 1.48), (7.8, -6, 1.72), 30), ((7.5, -14.3, 1.48), (7.8, -6, 1.72), 31), var="", keys=(0.5,))
shot("46", H_, (24, 0), ((-9.5, -5.0, 1.45), (-10.85, 1.2, 1.38), 33), ((-9.7, -4.7, 1.45), (-10.85, 1.2, 1.36), 34), var="table", keys=(0.5,))
shot("46b", H_, (24, 7), ((-10.6, -2.1, 1.95), (-10.88, -.30, .80), 34), ((-10.65, -1.9, 1.90), (-10.88, -.30, .80), 36), var="table", keys=(0.5,))
shot("46c", H_, (24, 9), ((-10.3, -4.0, 1.36), (-10.92, .4, 1.26), 35), ((-10.4, -3.7, 1.36), (-10.92, .4, 1.26), 37), var="table", keys=(0.5,))
shot("47", H_, "see", ((-11.75, 1.7, 1.62), (-10.32, -14, 2.62), 88), ((-11.70, 1.5, 1.62), (-10.27, -14, 2.62), 96), var="table.land", sun=SS, keys=(0.5,))
shot("48", H_, "real", ((-10.6, -3.2, 1.40), (-10.92, .4, 1.34), 40), ((-10.65, -2.9, 1.40), (-10.92, .4, 1.36), 44), var="table", keys=(0.5,))
shot("49", H_, "blow", ((-18.6, -11.0, 1.35), (-8.9, -4.0, 4.4), 21), ((-18.8, -11.2, 1.35), (-9.0, -4.0, 5.2), 21), var="", keys=(0.5,))
shot("50", W_, "fall", ((-2.95, -7.10, 1.18), (-.62, -1.0, 2.72), 22.4), F1, var="waf+", keys=(0.0, 0.5))
X50 = Shot("50h", W_, "fall", S["50"].cam, keys=(0.4, 1.0), var="waf"); S["50h"] = X50     # the same view once the boss is through the roof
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
