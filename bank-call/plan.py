"""The bank film: the pictures, timed on the words. python plan.py prints the list and flags pictures over 2 seconds."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, "/home/claude/jet/comp")
from cam import Cam

T4 = "/home/claude/jet/bnk/"
FPS, OV = 30, 1.0667


LINES = [
    ("n", "He's about to steal ten million dollars with a phone call."),
    ("n", 'You see, this bank has a secret room that sends money all over the world, and all you need is a secret code.'),
    ("n", 'They change it every single day, so nobody can ever guess it.'),
    ("n", 'But nobody can ever remember it either, so they stick it on the wall.'),
    ("n", "And he's just the computer guy, so when he walks in, everybody says hi."),
    ("n", 'He reads the wall, says bye, and walks right back out.'),
    ("n", "Then he calls that same room, says he's Mike from another department, and reads them their own code."),
    ("n", 'And they send ten million dollars to New York.'),
    ("n", 'No gun, no mask, and he never even touches the money.'),
    ("n", 'But ten million dollars in a bank account is really easy to find.'),
    ("n", 'So he turns it into diamonds, and now eight million dollars weighs about as much as a car tire.'),
    ("n", 'He puts them in his suitcase and flies home.'),
    ("n", 'And a whole week goes by, and the bank still has no idea.'),
    ("n", 'All he has to do now is keep his mouth shut.'),
    ("n", 'Except he goes to his old lawyer for help, and his old lawyer calls the FBI.'),
    ("n", "Then the FBI has to call the bank and tell them they've been robbed."),
    ("n", "So they arrest him, and he's looking at ten years in prison."),
    ("n", 'But until the judge decides, they let him go home.'),
    ("n", 'So he picks another bank, and tries the exact same thing.'),
]

WT = json.load(open(T4 + "voice/words.json"))
SPEECH = WT[-1][-1][2]
EV = {}
END = round((SPEECH + .50) * FPS) / FPS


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
ST, WI, HA, CU, CA, GE, PO, CB, HO, LA, FB, PC, MU, CO, SP, PG = "street wire hall cut cash gem port cabin home law fbi porch mug court steps page".split()
AP = ".p0.p1.p2.p3.p4.p5.p6"; K1 = dict(keys=(0.5,))
DCX = (.17, .325, 1.575)
F1 = ((-.40, -3.05, 1.43), (.02, .3, 1.47), 35)                          # the first picture = the last one
shot("01", ST, (0, 0), F1, ((-.33, -2.70, 1.44), (.00, .3, 1.48), 35.5), var="dial", keys=(0.0, 1.0))
shot("02", ST, (0, 4, -.10), ((-2.5, -3.6, .50), (.5, 10, 8.3), 23), ((-2.4, -3.4, .50), (.6, 10, 9.0), 23), var="dial.hook", **K1)
shot("03", ST, (0, 7, -.12), ((.05, -.86, 1.66), (.14, .325, 1.565), 42), ((.08, -.66, 1.64), (.15, .325, 1.565), 42), var="hook", **K1)
shot("04", CU, (1, 0, -.06), ((-1.0, -17.5, 3.6), (-.4, 2, 2.4), 24), ((0, -10.6, -6.2), (0, 2, -6.9), 25), mid=[(.22, (-.9, -17.2, 3.4), (-.4, 2, 2.1), 24)], keys=(0.12, 0.45, 0.72, 1.0))
shot("05", WI, (1, 8, -.10), ((-1.0, -5.2, 1.75), (-.5, 5, 1.95), 25), ((-.9, -4.7, 1.75), (-.5, 5, 1.98), 25.5), var="n1.open" + AP, **K1)
shot("05b", WI, (1, 11, -.05), ((-2.2, 1.4, 1.85), (-2.6, 6, 2.55), 29), ((-2.0, 1.8, 1.85), (-2.4, 6, 2.55), 29), var="n1.open" + AP, **K1)
shot("06", WI, (1, 16, -.10), ((.10, -2.15, 1.36), (.02, .9, 1.22), 34), ((.08, -1.95, 1.36), (.02, .9, 1.22), 34.5), var="n1.open" + AP, **K1)
shot("07", WI, (2, 0, -.05), ((-1.7, -3.9, 1.50), (-6, -.9, 1.58), 29), ((-1.9, -3.8, 1.50), (-6, -.9, 1.58), 29.5), var="n1.shut" + AP, **K1)
shot("08", WI, (2, 6, -.08), ((-2.7, -1.75, 1.42), (-3.1, 1.0, 1.24), 32), ((-2.8, -1.55, 1.42), (-3.1, 1.0, 1.24), 32.5), var="n1.open.p1.p2.p3.p4.p5.p6", **K1)
shot("09", WI, (3, 0, -.08), ((.3, -3.9, 1.60), (.15, 1.2, 1.40), 30), ((.2, -3.5, 1.58), (.15, 1.2, 1.40), 30.5), var="n1.open" + AP, **K1)
shot("10", WI, (3, 7, -.10), ((2.6, -1.0, 1.55), (6, 1.46, 1.70), 29), ((2.9, -.8, 1.55), (6, 1.46, 1.72), 29.5), var="n1.open" + AP, **K1)
shot("11", HA, (4, 0, -.06), ((.0, -7.7, 1.12), (0, 1, 1.30), 28), ((.0, -8.3, 1.12), (0, 1, 1.30), 28), **K1)
shot("12", WI, (4, 6, -.06), ((-1.7, -1.0, 1.42), (-6, -2.8, 1.30), 28), ((-2.0, -1.15, 1.42), (-6, -2.8, 1.30), 28.5), var="n1.open" + AP, **K1)
shot("12b", WI, (4, 11, -.08), ((-1.9, -1.7, 1.60), (1.65, 2.4, 1.16), 26), ((-1.7, -1.5, 1.60), (1.65, 2.4, 1.18), 26.5), var="n1.open" + AP, **K1)
shot("13", WI, (5, 0, -.05), ((4.75, 1.0, 1.60), (0, 1.6, 1.56), 52), ((4.60, 1.0, 1.60), (0, 1.6, 1.56), 54), var="n1.open" + AP, **K1)
shot("14", WI, (5, 4, -.08), ((1.9, -2.2, 1.62), (-1.95, 2.2, 1.14), 27), ((1.7, -2.0, 1.62), (-1.95, 2.2, 1.16), 27.5), var="n1.open" + AP, **K1)
shot("15", HA, (5, 6, -.05), ((-.5, -5.4, .42), (.10, 0, 1.30), 27), ((-.5, -5.7, .42), (.10, 0, 1.30), 27), **K1)
shot("16", ST, (6, 0, -.05), ((.52, -2.45, .86), (.03, .3, 1.40), 33), ((.46, -2.25, .86), (.03, .3, 1.42), 33.5), var="dial", **K1)
shot("17", WI, (6, 3, -.05), ((.42, -.95, 1.12), (-.02, .55, .90), 36), ((.34, -.80, 1.10), (-.02, .55, .92), 36), var="n1.open.p0.o1.p2.p3.p4.p5.p6", **K1)
shot("18", ST, (6, 6, -.06), ((-.62, -1.85, 1.46), (-.02, .3, 1.36), 33), ((-.55, -1.65, 1.46), (-.02, .3, 1.36), 33.5), var="dial", **K1)
shot("19", ST, (6, 12, -.06), ((.30, -1.45, 1.52), (-.02, .4, 1.34), 40), ((.24, -1.25, 1.50), (-.02, .4, 1.34), 41), var="dial", **K1)
shot("19b", WI, (6, 15, -.06), ((3.2, -.65, 1.52), (6, 1.14, 1.68), 34), ((3.4, -.5, 1.52), (6, 1.14, 1.70), 34.5), var="n1.open" + AP, **K1)
shot("20", WI, (7, 0, -.05), ((3.02, -.78, 1.22), (3.13, .55, .97), 34), ((3.05, -.60, 1.19), (3.14, .55, .96), 35), var="n1.open.term.p0.p1.p3.p4.p5.p6", **K1)
shot("21", WI, (7, 4, -.05), ((-4.0, 1.6, 2.15), (-2.7, 6, 2.72), 33), ((-3.3, 1.9, 2.25), (-2.25, 6, 2.76), 34), var="n1.open" + AP, **K1)
shot("22", ST, (8, 0, -.06), ((-1.45, -4.5, 1.15), (-.60, -1.4, 1.02), 32), ((-1.40, -4.2, 1.15), (-.60, -1.4, 1.02), 32), var="dial.hook", **K1)
shot("22b", ST, (8, 2, -.05), ((-1.25, -3.1, 1.52), (-.66, -1.4, 1.46), 37), ((-1.22, -2.95, 1.52), (-.66, -1.4, 1.46), 38), var="dial.hook", **K1)
shot("23", ST, (8, 4, -.05), ((.26, -2.02, 1.12), (-.12, .3, 1.16), 33), ((.22, -1.82, 1.14), (-.12, .3, 1.18), 33.5), var="dial.hook", **K1)
shot("24", CA, (9, 0, -.06), ((-1.2, -7.4, .70), (-.05, 2, 2.35), 31), ((-.9, -7.1, .75), (-.05, 2, 2.40), 31), **K1)
shot("25", CA, (9, 8, -.10), ((1.3, -4.6, 1.15), (-.1, 1.2, 1.85), 30), ((1.1, -4.3, 1.15), (-.1, 1.2, 1.80), 30.5), **K1)
shot("26", GE, (10, 0, -.05), ((.02, -1.25, 1.52), (.0, .55, 1.10), 34), ((.02, -1.10, 1.50), (.0, .55, 1.10), 34.5), var="velvet", **K1)
shot("27", GE, (10, 6, -.06), ((-.30, -.80, 1.32), (.05, .60, 1.12), 34), ((-.24, -.70, 1.30), (.05, .60, 1.13), 34), var="velvet", **K1)
shot("28", GE, (10, 9, -.05), ((-.10, -2.45, 1.96), (.0, .2, 1.24), 32), ((-.05, -2.25, 1.90), (.0, .2, 1.24), 32.5), var="scale.tyre", **K1)
shot("28b", GE, (10, 14, -.06), ((.62, -1.25, 1.30), (.40, .2, 1.22), 33), ((.60, -1.12, 1.30), (.40, .2, 1.23), 34), var="scale.tyre", **K1)
shot("29", PO, (11, 0, -.06), ((-1.0, -3.9, 1.32), (-.1, 1.5, 1.12), 33), ((-.8, -3.7, 1.32), (-.05, 1.5, 1.12), 33), var="case", **K1)
shot("30", CB, (11, 6, -.06), ((-.38, -2.2, 1.36), (-.17, .4, 1.20), 28), ((-.32, -2.05, 1.36), (-.17, .4, 1.20), 28.5), **K1)
shot("31", WI, (12, 0, -.05), ((3.0, -.4, 1.58), (6, 1.45, 1.86), 34), ((3.3, -.2, 1.60), (6, 1.42, 1.90), 35), var="n2.open" + AP, **K1)
shot("32", WI, (12, 6, -.08), ((1.8, -3.4, 1.50), (2.55, 2.4, 1.72), 34), ((1.9, -3.1, 1.50), (2.55, 2.4, 1.74), 35), var="n2.open" + AP, **K1)
shot("32b", WI, (12, 9, -.06), ((3.25, -1.15, 1.52), (3.50, 1.6, 1.50), 36), ((3.25, -.95, 1.52), (3.50, 1.6, 1.50), 37), var="n2.open" + AP, **K1)
shot("33", HO, (13, 0, -.06), ((-.25, -3.4, 1.42), (.0, .8, .96), 34), ((-.20, -3.0, 1.40), (.0, .8, .98), 34.5), var="dia", **K1)
shot("34", HO, (13, 7, -.10), ((.10, -1.40, 1.35), (.0, .8, 1.24), 36), ((.08, -1.15, 1.35), (.0, .8, 1.26), 38), var="dia", **K1)
shot("35", LA, (14, 0, -.05), ((.45, -3.05, 1.55), (-.40, .5, 1.14), 29), ((.40, -2.85, 1.55), (-.38, .5, 1.14), 29.5), var="phone", **K1)
shot("36", LA, (14, 6, -.40), ((.30, -1.65, 1.52), (-.04, .8, 1.36), 33), ((.27, -1.45, 1.52), (-.04, .8, 1.38), 34), var="dia.phone", **K1)
shot("37", LA, (14, 9, -.08), ((1.35, -1.55, 1.30), (.42, .4, 1.06), 33), ((1.25, -1.45, 1.28), (.46, .4, 1.06), 34), var="dia.phone", **K1)
shot("38", LA, (14, 13, -.06), ((.70, -.92, 1.34), (.62, .5, 1.12), 34), ((.70, -.80, 1.32), (.64, .5, 1.12), 35), var="dia.phone0", **K1)
shot("39", FB, (15, 0, -.05), ((-.30, -2.7, 1.42), (.0, .5, 1.33), 33), ((-.22, -2.5, 1.42), (.0, .5, 1.33), 33.5), var="phone0", **K1)
shot("40", WI, (15, 5, -.08), ((-.42, -1.75, 1.36), (.0, .9, 1.24), 34), ((-.36, -1.55, 1.36), (.0, .9, 1.25), 35), var="n2.open.p0.o1.p2.p3.p4.p5.p6", **K1)
shot("41", WI, (15, 11, -.10), ((2.6, -3.5, 1.62), (.25, 2.4, 1.26), 35), ((2.4, -3.2, 1.62), (.25, 2.4, 1.26), 36), var="n2.open.p0.o1.p2.p3.p4.p5.p6", **K1)
shot("42", PC, (16, 0, -.05), ((.35, -4.6, 1.30), (.0, .9, 1.22), 32.5), ((.30, -4.2, 1.30), (.0, .9, 1.22), 33), var="open", **K1)
shot("43", MU, (16, 4, -.05), ((0, -2.75, 1.42), (0, .4, 1.34), 33), ((0, -2.60, 1.42), (0, .4, 1.34), 33.5), var="mug", **K1)
shot("43b", MU, (16, 8, -.05), ((-.25, -3.7, 1.30), (0, .4, 1.36), 33), ((-.20, -3.4, 1.30), (0, .4, 1.36), 33.5), var="cell", **K1)
shot("44", CO, (17, 0, -.05), ((.35, -3.0, 1.62), (.0, .6, 1.86), 36), ((.30, -2.7, 1.64), (.0, .6, 1.86), 36.5), **K1)
shot("45", SP, (17, 5, -.10), ((-1.2, -7.2, 1.20), (.85, 2, 1.95), 27), ((-1.0, -7.0, 1.20), (.95, 2, 1.90), 27.5), **K1)
shot("46", PG, (18, 0, -.05), ((.20, -.64, .94), (.25, .04, .04), 35), ((.21, -.52, .84), (.26, .06, .04), 36), **K1)
shot("47", ST, (18, 5, -.10), ((.02, -.62, 1.80), (.12, .325, 1.70), 40), ((.05, -.50, 1.78), (.12, .325, 1.70), 40), var="dial.hook", **K1)
shot("48", ST, (18, 7, .0), ((-.60, -4.1, 1.41), (.05, .3, 1.46), 34.5), F1, var="dial", keys=(0.0, 1.0))
for i, s in enumerate(ORDER):
    s.t0 = (WT[s.at[0]][s.at[1]][1] + (s.at[2] if len(s.at) > 2 else 0.0) if i else 0.0)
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
