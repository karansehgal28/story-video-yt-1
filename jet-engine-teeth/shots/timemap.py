"""The film was written in the seconds of its first narration. When a new narration comes in, every moment moves with its words.
written time -> film time: new(t)      film time -> written time: old(t)      Without voice/timemap.json both are the same."""
import json
import os

import numpy as np

P = "/home/claude/jet/voice/timemap.json"
END0 = 63.85
_o = _n = np.array([0.0, END0])
_so = _sn = _o
if os.path.exists(P):
    _d = json.load(open(P))
    _o, _n = np.array(_d["old"]), np.array(_d["new"])                     # fine table: picture, effects, musical hits
    _so, _sn = np.array(_d["bars_old"]), np.array(_d["bars_new"])         # section by section: steady pulse for the music


def _f(t, a, b):
    t = np.asarray(t, float)
    y = np.interp(t, a, b)
    y = np.where(t < a[0], b[0] + (t - a[0]), np.where(t > a[-1], b[-1] + (t - a[-1]), y))
    return float(y) if y.ndim == 0 else y


def new(t):
    return _f(t, _o, _n)


def old(t):
    return _f(t, _n, _o)


def span(t, d):
    """How long something lasts now that started at t and lasted d."""
    return new(t + d) - new(t)


def bar(t):
    return _f(t, _so, _sn)


def pace(t):
    """How much longer a beat is now, around written time t."""
    i = int(np.clip(np.searchsorted(_so, t, "right") - 1, 0, len(_so) - 2))
    return float((_sn[i + 1] - _sn[i]) / (_so[i + 1] - _so[i]))


END = round(new(END0), 3)
