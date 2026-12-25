"""Makes a clean recording sound big and close, the way story shorts do: even lines, warm lows, crisp top, dense and loud.
The voice keeps its own speed and pitch."""
import numpy as np
from scipy import signal

SR = 48000
# tone curve in dB: warmer below 300 Hz, less honk and bite from 400 Hz to 3.5 kHz, more air on top
HZ = [20, 60, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000, 10000, 12500, 16000, 24000]
DB = [-30, -14, 0, 2.5, 5.8, 6.6, 3.6, 1.9, 0.5, -2.0, -3.8, -2.9, -3.6, -3.8, -3.5, -3.5, -3.4, -4.6, -6.8, -1.6, 3.6, 2.4, 1.8, 2.8, 2.2, 0.0, -6]


def eq(x):
    f = np.linspace(0, SR / 2, 4097)
    g = 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(HZ), DB) / 20)
    h = np.fft.irfft(g, 8192); h = np.roll(h, 4096)[1:] * np.hanning(8191)
    return signal.fftconvolve(x, h, "same")


def follow(x, att, rel):
    """Level in dB, one value per ms."""
    h = SR // 1000; m = np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1)); a, b = np.exp(-1 / (att * 1000)), np.exp(-1 / (rel * 1000))
    e, o = 0.0, np.empty(len(m))
    for i, v in enumerate(m):
        c = a if v > e else b; e = c * e + (1 - c) * v; o[i] = e
    return 20 * np.log10(o + 1e-7)


def spread(g, n):
    """dB per ms -> gain per sample."""
    return 10 ** (np.interp(np.arange(n), (np.arange(len(g)) + 0.5) * SR / 1000, g) / 20)


def squeeze(x, th, ratio, att, rel, knee=6.0):
    d = follow(x, att, rel) - th
    over = np.where(d > knee / 2, d, np.where(d > -knee / 2, (d + knee / 2) ** 2 / (2 * knee), 0))
    return x * spread(-over * (1 - 1 / ratio), len(x))


def active(x):
    r = np.sqrt((x[: len(x) // 960 * 960].reshape(-1, 960) ** 2).mean(1)); r = r[r > 0.25 * np.percentile(r, 90)]
    return 20 * np.log10(np.sqrt((r ** 2).mean()))


def even(x, lines, goal=-20.0, special={}):
    """Brings every line to the same strength; special = {line number: dB louder or quieter than the rest}."""
    n = len(x) / SR; t, g = [], []
    for k, L in enumerate(lines):
        a, b = L["s"], L["e"]; v = np.clip(goal + special.get(k, 0) - active(x[int(a * SR):int(b * SR)]), -6, 14)
        t += [max(0, a - 0.02), min(n, b + 0.03)]; g += [v, v]
        print("  line %2d  %+5.1f dB" % (k, v), end="\n" if k % 5 == 4 else "")
    print()
    return x * 10 ** (np.interp(np.arange(len(x)) / SR, t, g) / 20)


def deess(x, most=7.0):
    """Turns s and sh sounds down only when they stick out."""
    sos = signal.butter(4, [5200, 11000], "band", fs=SR, output="sos"); s = signal.sosfiltfilt(sos, x)
    d = follow(s, 0.001, 0.03) - (follow(x, 0.005, 0.10) - 7.0)
    return x - s * (1 - spread(-np.clip(d, 0, most), len(x)))


def power(x, lines, special={}):
    x = even(x.astype(np.float64), lines, -20.0, special)
    x = eq(x)
    x = squeeze(x, -27, 1.5, 0.008, 0.10)          # light: stressed words must still jump out, that is what sounds powerful
    x = x * 10 ** ((-17.0 - active(x)) / 20)
    x = np.tanh(x * 1.15) / 1.15                       # a little tape-like density
    x = squeeze(x, -19, 1.3, 0.002, 0.05)
    x = deess(x)
    x = x * 10 ** ((-17.0 - active(x)) / 20)
    pk = np.abs(x).max()
    return np.where(np.abs(x) > 0.7, np.sign(x) * (0.7 + 0.25 * np.tanh((np.abs(x) - 0.7) / 0.25)), x), pk
