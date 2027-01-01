"""Clear, calm water laid over a finished picture: what lies below is seen through it, what stands above is mirrored in it.   water(L, z, cam, t, ...) -> L, z (both changed)
Works from above and from below the surface; cut = y of a pane where the sea is sliced open."""
import math, os, sys
import cv2, numpy as np, numba as nb
f32 = np.float32; T = "/home/claude/jet/bridge/tex/"; os.makedirs(T, exist_ok=True)
sys.path.append("/home/claude/jet/ship")


def _spec(n, lo, hi, seed, wind=(0.5, -.86), pw=3.2):
    r = np.random.default_rng(seed); k = np.fft.fftfreq(n, 1 / n); kx, ky = np.meshgrid(k, k); K = np.hypot(kx, ky); K[0, 0] = 1; a = (np.abs((kx * wind[0] + ky * wind[1]) / K) ** 1.2 * .7 + .3) * K ** (-pw / 2) * (K >= lo) * (K <= hi); F = a * np.exp(2j * np.pi * r.random((n, n))); q = 2j * np.pi; sx, sy = np.fft.ifft2(F * kx * q).real, np.fft.ifft2(F * ky * q).real; s = math.sqrt((sx ** 2 + sy ** 2).mean()); return np.stack([sx / s, sy / s], -1).astype(f32)


def _caust(n, cells, seed):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); p = r.random((cells, 2)); Q = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); x = (np.arange(n) + .5) / n; X, Y = np.meshgrid(x, x); w = _spec(n, 2, 9, seed + 5, pw=4.0) * .035; d, _ = cKDTree(Q).query(np.stack([X + w[..., 0], Y + w[..., 1]], -1).reshape(-1, 2), k=2); d = d.reshape(n, n, 2) * math.sqrt(cells); return np.exp(-(d[..., 1] - d[..., 0]) * 4.2).astype(f32)


def _load(n, fn):
    p = T + n + ".npy"
    if not os.path.exists(p): np.save(p + ".%d.npy" % os.getpid(), fn()); os.replace(p + ".%d.npy" % os.getpid(), p)
    return np.ascontiguousarray(np.load(p), f32)


_t = {}


def tex():
    if not _t:
        def env(): I = cv2.imread(T + "sky.hdr", -1)[..., ::-1]; I = cv2.resize(I, (1024, 512), interpolation=cv2.INTER_AREA); return cv2.GaussianBlur(np.minimum(I, 6), (0, 0), 1.5).astype(f32)
        _t.update(det=_load("w_det", lambda: _spec(512, 4, 110, 3)), ref=_load("w_ref", lambda: _spec(512, 3, 24, 9, pw=4.0)), ca=_load("w_ca", lambda: _caust(768, 110, 2)), sky=_load("w_sky", env))
    return _t


@nb.njit(fastmath=True, cache=True, inline="always")
def _samp2(A, u, v):
    n = A.shape[0]; u = (u - math.floor(u)) * n; v = (v - math.floor(v)) * n; i = int(u); j = int(v); a = u - i; b = v - j; i %= n; j %= n; i1 = (i + 1) % n; j1 = (j + 1) % n
    w00, w10, w01, w11 = (1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b
    return A[j, i, 0] * w00 + A[j, i1, 0] * w10 + A[j1, i, 0] * w01 + A[j1, i1, 0] * w11, A[j, i, 1] * w00 + A[j, i1, 1] * w10 + A[j1, i, 1] * w01 + A[j1, i1, 1] * w11


@nb.njit(fastmath=True, cache=True, inline="always")
def _samp1(A, u, v):
    n = A.shape[0]; u = (u - math.floor(u)) * n; v = (v - math.floor(v)) * n; i = int(u); j = int(v); a = u - i; b = v - j; i %= n; j %= n; i1 = (i + 1) % n; j1 = (j + 1) % n
    return (A[j, i] * (1 - a) + A[j, i1] * a) * (1 - b) + (A[j1, i] * (1 - a) + A[j1, i1] * a) * b


@nb.njit(fastmath=True, cache=True, inline="always")
def _ca(A, x, y, t): return 1.9 * min(_samp1(A, x / 5.6 + .030 * t, y / 5.6 + .021 * t), _samp1(A, -y / 6.3 + .43 - .026 * t, x / 6.3 + .19 + .024 * t))


@nb.njit(fastmath=True, cache=True, inline="always")
def _env(S, x, y, z):
    h, w, _ = S.shape; el = math.asin(max(-1.0, min(1.0, z))); az = math.atan2(x, y); u = (az / (2 * math.pi) + .5) * w - .5; v = (.5 - el / math.pi) * h - .5; i = int(math.floor(u)); j = int(math.floor(v)); a = u - i; b = v - j; j = max(0, min(h - 2, j)); i0 = i % w; i1 = (i + 1) % w
    f = lambda c: (S[j, i0, c] * (1 - a) + S[j, i1, c] * a) * (1 - b) + (S[j + 1, i0, c] * (1 - a) + S[j + 1, i1, c] * a) * b
    return f(0), f(1), f(2)


@nb.njit(fastmath=True, cache=True, parallel=True)
def _run(L, z, O, Zo, M, cam, t, det, ref, ca, S, sun, par, rings):
    H, W = z.shape; C = cam[0:3]; R = cam[3:6]; U = cam[6:9]; F = cam[9:12]; fp, cx, cy = cam[12], cam[13], cam[14]; cut, rough, ax, ay, az_, sx_, sy_, sz_, bs, refl, gl, causk, fk, foamk = par[0], par[1], par[2], par[3], par[4], par[5], par[6], par[7], par[8], par[9], par[10], par[11], par[12], par[13]; A = (ax, ay, az_); SC = (sx_, sy_, sz_); under = C[2] < 0; sl = 1 / max(.2, sun[2])
    for y_ in nb.prange(H):
        y = np.int64(y_)
        for x in range(W):
            px, py = (x + .5 - cx) / fp, -(y + .5 - cy) / fp; d0, d1, d2 = F[0] + R[0] * px + U[0] * py, F[1] + R[1] * px + U[1] * py, F[2] + R[2] * px + U[2] * py; dl = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2); D0, D1, D2 = d0 / dl, d1 / dl, d2 / dl; zs = z[y, x]; ds = zs * dl
            if under:
                tw = -C[2] / D2 if D2 > 1e-4 else 1e9
                if tw < ds or zs > 5e4:
                    if tw > 900: tw = 900.0
                    X, Y = C[0] + tw * D0, C[1] + tw * D1; fo = tw / fp / max(.08, D2); f2 = max(0.0, min(1.0, 1.4 - fo * 2.0)); a0, a1 = _samp2(det, X / 9.0 + .05 * t, Y / 9.0 - .04 * t); b0, b1 = _samp2(det, X / 2.7 - .09 * t, Y / 2.7 + .07 * t); nx, ny = rough * 1.6 * (a0 + .6 * f2 * b0), rough * 1.6 * (a1 + .6 * f2 * b1); cs = D2 - nx * D0 - ny * D1; sn2 = max(0.0, 1 - cs * cs) * 1.77
                    if sn2 < 1: k = min(1.0, (1 - sn2) * 3.0); e0, e1, e2 = _env(S, D0 * 1.33 - nx * 1.5, D1 * 1.33 - ny * 1.5, math.sqrt(max(.02, 1 - sn2))); q = 1.15 + 1.2 * max(0.0, _ca(ca, X, Y, t) - .25)
                    else: k = 0.0; e0 = e1 = e2 = 0.0; q = 0.0
                    sh = .55 + .9 * _ca(ca, X * .5, Y * .5, t); r0, r1, r2 = SC[0] * 2.4 * sh, SC[1] * 1.9 * sh, SC[2] * 1.7 * sh; c0, c1, c2 = e0 * k * q + r0 * (1 - k), e1 * k * q + r1 * (1 - k), e2 * k * q + r2 * (1 - k); dd = tw; zo = tw / dl
                else:
                    Px, Py, Pz = C[0] + ds * D0, C[1] + ds * D1, C[2] + ds * D2; q = _ca(ca, Px - sun[0] * sl * Pz, Py - sun[1] * sl * Pz, t); g = math.exp(.045 * Pz) * (.62 + causk * 1.1 * q); w0 = math.exp(A[0] * .8 * Pz); w1 = math.exp(A[1] * .8 * Pz); w2 = math.exp(A[2] * .8 * Pz); c0, c1, c2 = L[y, x, 0] * g * w0, L[y, x, 1] * g * w1, L[y, x, 2] * g * w2; dd = ds; zo = zs
                # light shafts
                sf = 0.0; n = 9; far = min(dd, 34.0)
                for i in range(n): s = far * (i + .5) / n; Px, Py, Pz = C[0] + s * D0, C[1] + s * D1, C[2] + s * D2; sf += _ca(ca, (Px - sun[0] * sl * Pz) * .8, (Py - sun[1] * sl * Pz) * .8, t * .6) * math.exp(-.06 * s + .05 * Pz)
                sf = sf * far / n / 34.0; lg = math.exp(.05 * (C[2] + min(dd, 25.0) * .5 * D2)); k = 1 - math.exp(-bs * dd * .75); c0 = c0 * math.exp(-A[0] * dd * .55) + SC[0] * 1.5 * lg * k + .10 * sf * gl; c1 = c1 * math.exp(-A[1] * dd * .55) + SC[1] * 1.5 * lg * k + .46 * sf * gl; c2 = c2 * math.exp(-A[2] * dd * .55) + SC[2] * 1.5 * lg * k + .50 * sf * gl
                O[y, x, 0] = c0; O[y, x, 1] = c1; O[y, x, 2] = c2; Zo[y, x] = zo; continue
            front = False
            if D2 < -1e-5: tw = -C[2] / D2
            else: tw = 1e12
            if cut > -1e8 and C[1] < cut and D1 > 1e-5:
                tf = (cut - C[1]) / D1; zf = C[2] + tf * D2
                if zf < 0: front = True; tw = tf
            if tw >= ds or tw > 2e5: O[y, x, 0] = L[y, x, 0]; O[y, x, 1] = L[y, x, 1]; O[y, x, 2] = L[y, x, 2]; Zo[y, x] = zs; continue
            X, Y = C[0] + tw * D0, C[1] + tw * D1; fo = tw / fp / max(.06, -D2); nx = ny = 0.0; lost = 0.0
            if not front:
                f0 = max(0.0, min(1.0, 1.5 - fo * .28)); f1 = max(0.0, min(1.0, 1.5 - fo * .9)); f2 = max(0.0, min(1.0, 1.5 - fo * 3.2)); a0, a1 = _samp2(det, X / 23.0 + .022 * t, Y / 23.0 - .030 * t); b0, b1 = _samp2(det, (X * .8 + Y * .6) / 8.3 - .045 * t, (-X * .6 + Y * .8) / 8.3 + .05 * t); c0_, c1_ = _samp2(det, (X * .6 - Y * .8) / 2.6 + .10 * t, (X * .8 + Y * .6) / 2.6 + .08 * t)
                nx = rough * (.8 * f0 * a0 + f1 * (.8 * b0 - .6 * b1) + .55 * f2 * (.6 * c0_ + .8 * c1_)); ny = rough * (.8 * f0 * a1 + f1 * (.6 * b0 + .8 * b1) + .55 * f2 * (-.8 * c0_ + .6 * c1_)); lost = rough * rough * (.5 * (1 - f0) + .7 * (1 - f1) + .25 * (1 - f2))
                for i in range(rings.shape[0]):                                             # round waves that run outwards
                    r0 = rings[i]; q = t - r0[2]
                    if q <= 0 or q > r0[6]: continue
                    ex, ey = X - r0[0], Y - r0[1]; r = math.sqrt(ex * ex + ey * ey) + 1e-4; fr = r0[4] * q; w = r0[5]; g = math.exp(-((r - fr) / (1.6 * w)) ** 2) * (1 - q / r0[6]) * r0[3] / (1 + .25 * r); sl_ = g * math.cos(6.2832 * (r - fr) / w); nx += sl_ * ex / r; ny += sl_ * ey / r
            gz = min(1.0, .16 + 3.2 * max(0.0, -D2)); nx *= gz; ny *= gz                      # calm towards the horizon: clean mirrors instead of grain
            nl = 1 / math.sqrt(nx * nx + ny * ny + 1); N0, N1, N2 = -nx * nl, -ny * nl, nl; nv = max(.02, -(N0 * D0 + N1 * D1 + N2 * D2)) if not front else 1.0
            fr = .02 + .98 * (1 - nv) ** 5 / (1 + 10 * lost); fr = fr if not front else .035
            # below: a little bent, darker and greener with every metre
            rr0 = rr1 = 0.0
            if not front:
                q0, q1 = _samp2(ref, X / 7.0 + .05 * t, Y / 7.0 - .04 * t); q2, q3 = _samp2(ref, (X * .6 - Y * .8) / 4.3 - .07 * t, (X * .8 + Y * .6) / 4.3 + .06 * t); ff = max(0.0, min(1.0, 1.4 - fo * 2.2)); rr0, rr1 = -rough * ff * (q0 + .6 * (.6 * q2 + .8 * q3)), -rough * ff * (q1 + .6 * (-.8 * q2 + .6 * q3))
                for i in range(rings.shape[0]):
                    r0 = rings[i]; q = t - r0[2]
                    if q <= 0 or q > r0[6]: continue
                    ex, ey = X - r0[0], Y - r0[1]; r = math.sqrt(ex * ex + ey * ey) + 1e-4; w = r0[5]; g = math.exp(-((r - r0[4] * q) / (1.6 * w)) ** 2) * (1 - q / r0[6]) * r0[3] / (1 + .25 * r); sl_ = g * math.cos(6.2832 * (r - r0[4] * q) / w) * .4; rr0 -= sl_ * ex / r; rr1 -= sl_ * ey / r
            ox, oy = (rr0 * R[0] + rr1 * R[1]) * fp * .28 / max(1.0, tw * .16 + .8), -(rr0 * U[0] + rr1 * U[1]) * fp * .28 / max(1.0, tw * .16 + .8); dep = max(0.0, ds - tw); k = min(1.0, dep * .5); xx, yy = int(x + ox * k), int(y + oy * k); xx = max(0, min(W - 1, xx)); yy = max(0, min(H - 1, yy)); px2, py2 = (xx + .5 - cx) / fp, -(yy + .5 - cy) / fp; e0, e1, e2 = F[0] + R[0] * px2 + U[0] * py2, F[1] + R[1] * px2 + U[1] * py2, F[2] + R[2] * px2 + U[2] * py2; el = math.sqrt(e0 * e0 + e1 * e1 + e2 * e2); ds2 = z[yy, xx] * el; Pz = C[2] + ds2 * e2 / el
            if Pz > -.02 and not front or ds2 > 4e4: xx, yy = x, y; ds2 = ds; e0, e1, e2, el = d0, d1, d2, dl; Pz = C[2] + ds * D2
            lp = max(0.0, ds2 - tw); lp = min(lp, 400.0); Px, Py = C[0] + ds2 * e0 / el, C[1] + ds2 * e1 / el; q = _ca(ca, Px - sun[0] * sl * Pz, Py - sun[1] * sl * Pz, t); dz = min(0.0, Pz); g = .74 + causk * .95 * (q - .18) * math.exp(.06 * dz); k = 1 - math.exp(-bs * lp); lp2 = lp * .80
            b0, b1, b2 = L[yy, xx, 0] * g * math.exp(-A[0] * lp2) + SC[0] * k, L[yy, xx, 1] * g * math.exp(-A[1] * lp2) + SC[1] * k, L[yy, xx, 2] * g * math.exp(-A[2] * lp2) + SC[2] * k
            if front:
                zf = C[2] + tw * D2; e = math.exp(-abs(zf) / .05) * .8; w = .05 + .05 * math.exp(zf * .5); O[y, x, 0] = b0 * (1 - w) + .55 * w + .8 * e; O[y, x, 1] = b1 * (1 - w) + .9 * w + .95 * e; O[y, x, 2] = b2 * (1 - w) + 1.0 * w + 1.0 * e; Zo[y, x] = zs; continue
            # above: mirrored, looked up along the bounced ray in the picture itself
            r0, r1, r2 = D0 + 2 * nv * N0, D1 + 2 * nv * N1, D2 + 2 * nv * N2; r2 = abs(r2) * .97 + .012; rl = 1 / math.sqrt(r0 * r0 + r1 * r1 + r2 * r2); r0 *= rl; r1 *= rl; r2 *= rl; m0, m1, m2 = _env(S, r0, r1, r2); s = .35 + tw * .006; hit = False
            if refl > 0:
                sp = s
                for i in range(26):
                    X1, Y1, Z1 = X + r0 * s - C[0], Y + r1 * s - C[1], r2 * s - C[2]; zc = X1 * F[0] + Y1 * F[1] + Z1 * F[2]
                    if zc < .1: break
                    u = cx + fp * (X1 * R[0] + Y1 * R[1] + Z1 * R[2]) / zc; v = cy - fp * (X1 * U[0] + Y1 * U[1] + Z1 * U[2]) / zc
                    if u < 0 or v < 0 or u >= W or v >= H: break
                    zz = z[int(v), int(u)]
                    if zz < zc and zz > zc - 1.5 * (s - sp) - .8 - .02 * zc:
                        lo, hi = sp, s
                        for _ in range(4):
                            md = (lo + hi) / 2; X1, Y1, Z1 = X + r0 * md - C[0], Y + r1 * md - C[1], r2 * md - C[2]; zc = X1 * F[0] + Y1 * F[1] + Z1 * F[2]; u = cx + fp * (X1 * R[0] + Y1 * R[1] + Z1 * R[2]) / zc; v = cy - fp * (X1 * U[0] + Y1 * U[1] + Z1 * U[2]) / zc; u = max(0.0, min(W - 1.0, u)); v = max(0.0, min(H - 1.0, v))
                            if z[int(v), int(u)] < zc: hi = md
                            else: lo = md
                        iu, iv = int(u), int(v); g = min(1.0, min(u, W - 1 - u) / (.06 * W)) * min(1.0, v / (.04 * H)) * refl; m0 = m0 * (1 - g) + L[iv, iu, 0] * g; m1 = m1 * (1 - g) + L[iv, iu, 1] * g; m2 = m2 * (1 - g) + L[iv, iu, 2] * g; hit = True; break
                    sp = s; s *= 1.27
            h0, h1, h2 = sun[0] - D0, sun[1] - D1, sun[2] - D2; hn = 1 / math.sqrt(h0 * h0 + h1 * h1 + h2 * h2); nh = max(0.0, min(1.0, (N0 * h0 + N1 * h1 + N2 * h2) * hn)); rg = .0016 + lost * .8; ta = (1 - nh * nh) / (nh * nh + 1e-4); sp_ = min(14.0, math.exp(-ta / rg) / (rg * 30)) * gl * (0.0 if hit else 1.0)
            fm = 0.0
            if foamk > 0: e = math.exp(-lp / .16) * foamk; fm = e * (.25 + 1.1 * _ca(ca, X * 2.1, Y * 2.1, t * 2)); fm = min(.9, fm)
            c0, c1, c2 = b0 * (1 - fr) + sp_ * .9, b1 * (1 - fr) + sp_ * .82, b2 * (1 - fr) + sp_ * .68; M[y, x, 3] = 1.0; M[y, x, 0] = m0 * fr * (1 - fm); M[y, x, 1] = m1 * fr * (1 - fm); M[y, x, 2] = m2 * fr * (1 - fm)
            O[y, x, 0] = c0 * (1 - fm) + 1.0 * fm; O[y, x, 1] = c1 * (1 - fm) + 1.02 * fm; O[y, x, 2] = c2 * (1 - fm) + 1.03 * fm; Zo[y, x] = tw / dl


CLEAR = dict(a=(.34, .060, .046), s=(.012, .300, .360), b=.125)


def water(L, z, cam, t, sun=(.44, -.56, .70), cut=None, rough=.050, refl=.95, glint=1.0, caust=1.0, foam=1.0, rings=None, a=None, s=None, b=None):
    q = tex(); a, s, b = a or CLEAR["a"], s or CLEAR["s"], b or CLEAR["b"]; sun = np.array(sun, float); sun = sun / np.linalg.norm(sun); cm = np.array([*cam.loc, *cam.r, *cam.u, *cam.f, cam.fpx, cam.cx, cam.cy], f32); par = np.array([cut if cut is not None else -1e9, rough, *a, *s, b, refl, glint, caust, 1.0, foam], f32); O, Zo = np.empty_like(L), np.empty_like(z); M = np.zeros(z.shape + (4,), f32); rg = np.array(rings if rings else np.zeros((0, 7)), f32).reshape(-1, 7); _run(np.ascontiguousarray(L, f32), np.ascontiguousarray(z, f32), O, Zo, M, cm, f32(t), q["det"], q["ref"], q["ca"], q["sky"], sun.astype(f32), par, rg)
    if cam.loc[2] > 0:                                   # the mirror image is kept apart and softened a little, or it sparkles like sand
        k = z.shape[1] / 1080.0; sg = (1.5 * k + .35, 2.6 * k + .5); w = cv2.GaussianBlur(M[..., 3], (0, 0), sg[0], sigmaY=sg[1]); m = cv2.GaussianBlur(M[..., :3], (0, 0), sg[0], sigmaY=sg[1]) / np.maximum(w, 1e-3)[..., None]; O = O + m * M[..., 3:]
    return O, Zo
