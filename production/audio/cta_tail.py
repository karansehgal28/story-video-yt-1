# Append a "watch Part 2" end-card tail to a mix: a low impact on the cut, a suspense drone and a high shimmer
# that fade out. Usage: python3 cta_tail.py <in.wav> <out.wav> <seconds>
import sys
import numpy as np
from dsp import SR, ns, rng, lp, hp, read_wav, write_wav, true_peak, dbg
src, dst, secs = sys.argv[1], sys.argv[2], float(sys.argv[3])
x, sr = read_wav(src); assert sr == SR, sr
n = ns(secs); t = np.arange(n) / SR; r = rng(3201)
boom = np.sin(2 * np.pi * 48 * t * (1 + 0.8 * np.exp(-t * 18))) * np.exp(-t * 2.2) + lp(r.standard_normal(n), 300, 2) * np.exp(-t * 9) * 0.5
drone = sum(np.sin(2 * np.pi * f * t + p) / k for k, (f, p) in enumerate([(73.4, 0), (110.0, 1), (146.8, 2), (155.6, 3)], 1))   # D minor with a b9 rub
drone *= np.clip(t / 0.6, 0, 1) * np.clip((secs - t) / 1.2, 0, 1) * 0.35
shimmer = hp(r.standard_normal(n), 6000, 2) * np.clip(t / 1.5, 0, 1) * np.clip((secs - t) / 1.0, 0, 1) * 0.03
y = boom * 0.9 + drone + shimmer
y = np.stack([y, y * 0.98]) if x.ndim == 2 else y
pk = np.abs(x).max(); y = y / np.abs(y).max() * pk * 0.95       # tail peaks at the mix's own peak level
out = np.concatenate([x, y], axis=-1)
write_wav(dst, out)
print(f"{x.shape[-1]/SR:.2f} s + {secs:.2f} s tail -> {out.shape[-1]/SR:.2f} s, true peak {true_peak(out):.2f} dBTP")
