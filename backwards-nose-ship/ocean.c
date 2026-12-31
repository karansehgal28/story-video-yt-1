/* Storm sea: Gerstner waves on a grid that fans out from the lens, drawn with a depth buffer, shaded per pixel.  gcc -Ofast -march=native -fopenmp -shared -fPIC ocean.c -o libsea.so -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define NA 853
#define NR 860
typedef struct { float A, k, dx, dy, w, ph, Q, foam; } Wave;
typedef struct { float x, y, c, s, bow, aft, hb, foam, bump, bx, wake, draft; } Hull;      /* c,s: right axis; forward = (-s, c).  bump: water piled up at the bow */
typedef struct { const float *p; int w, h; } Tex;
static inline float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline void samp(const float *p, int n, int ch, float u, float v, float *o) {          /* tile, bilinear */
    u = (u - floorf(u)) * n; v = (v - floorf(v)) * n; int i = (int)u, j = (int)v; float a = u - i, b = v - j; i %= n; j %= n; int i1 = (i + 1) % n, j1 = (j + 1) % n;
    const float *q00 = p + (j * n + i) * ch, *q10 = p + (j * n + i1) * ch, *q01 = p + (j1 * n + i) * ch, *q11 = p + (j1 * n + i1) * ch;
    for (int c = 0; c < ch; c++) o[c] = (q00[c] * (1 - a) + q10[c] * a) * (1 - b) + (q01[c] * (1 - a) + q11[c] * a) * b;
}
static inline void sky(const float *S, int sw, int sh, float x, float y, float z, float *o) {   /* upper half, v = sqrt(elevation) */
    float az = atan2f(y, x) * 0.15915494f + .5f, v = sqrtf(cl(asinf(cl(z, -1, 1)) * 0.63661977f, 0, 1)) * (sh - 1.001f), u = az * sw; int i = (int)floorf(u), j = (int)v; float a = u - i, b = v - j; i = ((i % sw) + sw) % sw; int i1 = (i + 1) % sw, j1 = j + 1 < sh ? j + 1 : j;
    const float *q00 = S + (j * sw + i) * 3, *q10 = S + (j * sw + i1) * 3, *q01 = S + (j1 * sw + i) * 3, *q11 = S + (j1 * sw + i1) * 3;
    for (int c = 0; c < 3; c++) o[c] = (q00[c] * (1 - a) + q10[c] * a) * (1 - b) + (q01[c] * (1 - a) + q11[c] * a) * b;
}
/* cam: loc3 r3 u3 f3 fpx cx cy ; par: t, far, fogpow, deep3, sss3, foamcol3, sun3, suncol3, glow, detail, hlo, hhi, foamk, ambient, warp */
void ocean(int W, int H, const float *cam, const Wave *wv, int nw, int nbig, const Hull *hu, int nh, const float *par, const float *det, int dn, const float *lace, int ln, const float *S, const float *SB, int sw, int sh, int sbw, int sbh, float *L, float *Z, int th)
{
    const float *C = cam, *R = cam + 3, *U = cam + 6, *F = cam + 9; float fp = cam[12], cx = cam[13], cy = cam[14], t = par[0];
    omp_set_num_threads(th);
    int NV = (NA + 1) * (NR + 1); float *V = malloc(sizeof(float) * NV * 9), *Q = malloc(sizeof(float) * NV * 3);                /* world 3, u v, slope 2, foam, height */
    float a0 = 1e9, a1 = -1e9, ac = atan2f(F[1], F[0]); int steep = fabsf(F[2]) > .80f;
    for (int j = 0; j <= 8; j++) for (int i = 0; i <= 8; i++) { float px = (W * i / 8.f - cx) / fp, py = -(H * j / 8.f - cy) / fp; float x = F[0] + R[0] * px + U[0] * py, y = F[1] + R[1] * px + U[1] * py, z = F[2] + R[2] * px + U[2] * py; if (z > .02f * sqrtf(x * x + y * y)) continue; float a = atan2f(y, x) - ac; while (a > M_PI) a -= 2 * M_PI; while (a < -M_PI) a += 2 * M_PI; if (a < a0) a0 = a; if (a > a1) a1 = a; }
    if (a0 > a1) { a0 = -.6f; a1 = .6f; } a0 -= .42f + .9f * fabsf(F[2]); a1 += .42f + .9f * fabsf(F[2]); if (steep) { a0 = -M_PI; a1 = M_PI; }
    float gu = C[0], gv = C[1]; for (int q = 0; q < 8; q++) { float dx = 0, dy = 0; for (int n = 0; n < nw; n++) { const Wave *w = wv + n; float cc = cosf(w->k * (w->dx * gu + w->dy * gv) - w->w * t + w->ph) * w->Q * w->A; dx += cc * w->dx; dy += cc * w->dy; } gu = C[0] - dx; gv = C[1] - dy; }
    float r0 = .08f, r1 = 14000.f, lr = logf(r1 / r0);
#pragma omp parallel for schedule(static)
    for (int j = 0; j <= NR; j++) {
        float rr = r0 * expf(lr * j / NR), sp = rr * lr / NR;
        for (int i = 0; i <= NA; i++) {
            float an = ac + a0 + (a1 - a0) * i / NA, u = gu + rr * cosf(an), v = gv + rr * sinf(an), x = u, y = v, z = 0, sx = 0, sy = 0, jx = 1, jy = 1, jq = 0, fo = 0;
            for (int n = 0; n < nw; n++) { const Wave *w = wv + n; float fade = cl(2.2f - sp * w->k * .9f, 0, 1); if (fade <= 0) continue; float p = w->k * (w->dx * u + w->dy * v) - w->w * t + w->ph, s = sinf(p), c = cosf(p), A = w->A * fade, q = w->Q * A; x += q * w->dx * c; y += q * w->dy * c; z += A * s; float k = A * w->k; sx += k * w->dx * c; sy += k * w->dy * c; float g = q * w->k * s; jx -= g * w->dx * w->dx; jy -= g * w->dy * w->dy; jq -= g * w->dx * w->dy; }
            for (int e = 0; e < 3; e++) { float tt = t - e * .42f, ax = 1, ay = 1, aq = 0; for (int n = 0; n < nbig; n++) { const Wave *w = wv + n; float p = w->k * (w->dx * u + w->dy * v) - w->w * tt + w->ph, s = sinf(p), g = w->Q * w->A * w->k * s * w->foam; ax -= g * w->dx * w->dx; ay -= g * w->dy * w->dy; aq -= g * w->dx * w->dy; } float J = ax * ay - aq * aq, q = ss(.62f, .18f, J) * (e == 0 ? 1.f : e == 1 ? .72f : .45f); if (q > fo) fo = q; }
            float slx = sx / cl(jx, .25f, 4), sly = sy / cl(jy, .25f, 4);
            for (int h = 0; h < nh; h++) {
                const Hull *b = hu + h; float X = (x - b->x) * b->c + (y - b->y) * b->s, Y = -(x - b->x) * b->s + (y - b->y) * b->c, aX = fabsf(X); if (Y > b->bow + 14 || Y < -b->aft - 130 || aX > 60) continue;
                float q = cl((b->bow - Y) / b->bx, 0, 1), hw = b->hb * sinf(1.5708f * powf(q, .75f)), d = aX - hw; if (Y > b->bow) d = sqrtf(X * X + (Y - b->bow) * (Y - b->bow)); if (Y < -b->aft) d = fmaxf(d, 0) ;
                float al = Y >= -b->aft ? 1 : 0, ring = al * expf(-fmaxf(d, 0) / (.55f + 1.5f * q)) * b->foam; float wash = al * b->foam * .75f * expf(-powf(fmaxf(d, 0) / (1.0f + 5.0f * cl((b->bow - Y) / (b->bow + b->aft), 0, 1)), 2)) * ss(0, .25f, q);
                if (Y < -b->aft) { float l = -b->aft - Y, wd = b->hb * .8f + l * .10f; ring = b->wake * expf(-powf(X / wd, 4)) * expf(-l / 60) * .95f; }
                float bw = b->bump * expf(-powf(fmaxf(d, 0) / 2.6f, 2)) * expf(-powf((Y - b->bow + 1.5f) / 6.5f, 2)); z += bw; fo = fmaxf(fo, cl(fmaxf(ring, wash) + bw * .35f, 0, 1.25f));
            }
            { float ex = x - C[0], ey = y - C[1], w = 1 - ss(7.f, 24.f, sqrtf(ex * ex + ey * ey)), over = z - (C[2] - 1.5f); if (over > 0) z -= w * over; }                 /* waves duck under the lens */
            float *o = V + (j * (NA + 1) + i) * 9; o[0] = x; o[1] = y; o[2] = z; o[3] = u; o[4] = v; o[5] = slx; o[6] = sly; o[7] = fo; o[8] = z;
            float dx = x - C[0], dy = y - C[1], dz = z - C[2], d = dx * F[0] + dy * F[1] + dz * F[2]; float *q = Q + (j * (NA + 1) + i) * 3; q[2] = d; if (d > .02f) { q[0] = cx + fp * (dx * R[0] + dy * R[1] + dz * R[2]) / d; q[1] = cy - fp * (dx * U[0] + dy * U[1] + dz * U[2]) / d; }
        }
    }
    int *T = malloc(sizeof(int) * W * H); float *B = malloc(sizeof(float) * W * H * 2);
#pragma omp parallel for
    for (int i = 0; i < W * H; i++) { T[i] = -1; Z[i] = 1e30f; }
    int nb = 32;
#pragma omp parallel for schedule(dynamic, 1)
    for (int bnd = 0; bnd < nb; bnd++) {                                                     /* bands of the picture, so that threads never meet */
        int y0 = H * bnd / nb, y1 = H * (bnd + 1) / nb;
        for (int j = 0; j < NR; j++) {
            for (int i = 0; i < NA; i++) for (int k = 0; k < 2; k++) {
                int a = j * (NA + 1) + i, b, c; if (k == 0) { b = a + 1; c = a + NA + 1; } else { a = a + 1; b = a + NA + 1; c = a + NA; }
                const float *p = Q + a * 3, *q = Q + b * 3, *r = Q + c * 3; if (p[2] <= .02f || q[2] <= .02f || r[2] <= .02f) continue;
                float ymin = fminf(p[1], fminf(q[1], r[1])), ymax = fmaxf(p[1], fmaxf(q[1], r[1])); if (ymax < y0 || ymin > y1) continue; float xmin = fminf(p[0], fminf(q[0], r[0])), xmax = fmaxf(p[0], fmaxf(q[0], r[0])); if (xmax < 0 || xmin > W) continue;
                float ar = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); if (fabsf(ar) < 1e-9f) continue; float ia = 1 / ar;
                int X0 = (int)fmaxf(0, ceilf(xmin - .5f)), X1 = (int)fminf(W - 1, floorf(xmax - .5f)), Y0 = (int)fmaxf(y0, ceilf(ymin - .5f)), Y1 = (int)fminf(y1 - 1, floorf(ymax - .5f)); float ip = 1 / p[2], iq = 1 / q[2], ir = 1 / r[2];
                for (int y = Y0; y <= Y1; y++) for (int x = X0; x <= X1; x++) {
                    float fx = x + .5f, fy = y + .5f, wb = ((fx - p[0]) * (r[1] - p[1]) - (fy - p[1]) * (r[0] - p[0])) * ia, wc = ((q[0] - p[0]) * (fy - p[1]) - (q[1] - p[1]) * (fx - p[0])) * ia, wa = 1 - wb - wc; if (wa < -1e-4f || wb < -1e-4f || wc < -1e-4f) continue;
                    float iz = wa * ip + wb * iq + wc * ir, z = 1 / iz; int n = y * W + x; if (z < Z[n]) { Z[n] = z; T[n] = (j * NA + i) * 2 + k; B[2 * n] = wb * iq * z; B[2 * n + 1] = wc * ir * z; }
                }
            }
        }
    }
    const float *deep = par + 3, *sss = par + 6, *fcol = par + 9, *sun = par + 12, *sc = par + 15; float farr = par[1], glow = par[18], dk = par[19], hlo = par[20], hhi = par[21], fk = par[22], amb = par[23], patch = par[24], wx = par[25], wy = par[26];
#pragma omp parallel for schedule(dynamic, 8)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        int n = y * W + x; float px = (x + .5f - cx) / fp, py = -(y + .5f - cy) / fp, D[3]; for (int c = 0; c < 3; c++) D[c] = F[c] + R[c] * px + U[c] * py; float dl = sqrtf(D[0] * D[0] + D[1] * D[1] + D[2] * D[2]); D[0] /= dl; D[1] /= dl; D[2] /= dl; float *o = L + 3 * n;
        if (T[n] < 0) { sky(S, sw, sh, D[0], D[1], D[2], o); Z[n] = 1e6f; continue; }
        int id = T[n] / 2, k = T[n] & 1, j = id / NA, i = id % NA, a = j * (NA + 1) + i, b, c_; if (k == 0) { b = a + 1; c_ = a + NA + 1; } else { a = a + 1; b = a + NA + 1; c_ = a + NA; }
        float wb = B[2 * n], wc = B[2 * n + 1], wa = 1 - wb - wc, q[9]; for (int c = 0; c < 9; c++) q[c] = wa * V[a * 9 + c] + wb * V[b * 9 + c] + wc * V[c_ * 9 + c];
        float dist = Z[n] * dl, foot = dist / fp / fmaxf(.10f, fabsf(D[2])); float d1[2] = {0, 0}, d2[2] = {0, 0}, d3[2] = {0, 0}, u = q[3], v = q[4];
        float f1 = cl(1.4f - foot * 2.2f, 0, 1), f2 = cl(1.4f - foot * 7.f, 0, 1), f3 = cl(1.5f - foot * .7f, 0, 1);
        if (f3 > 0) samp(det, dn, 2, (u * .809f + v * .588f) / 47.f + t * .025f, (-u * .588f + v * .809f) / 47.f, d3); if (f1 > 0) samp(det, dn, 2, u / 15.7f + t * .055f * wx, v / 15.7f + t * .055f * wy, d1); if (f2 > 0) samp(det, dn, 2, (u * .6f - v * .8f) / 4.3f - t * .11f, (u * .8f + v * .6f) / 4.3f + t * .07f, d2);
        float sx = q[5] + dk * (.9f * f3 * (.809f * d3[0] - .588f * d3[1]) + f1 * d1[0] + .8f * f2 * (.6f * d2[0] + .8f * d2[1])), sy = q[6] + dk * (.9f * f3 * (.588f * d3[0] + .809f * d3[1]) + f1 * d1[1] + .8f * f2 * (-.8f * d2[0] + .6f * d2[1])); float nl = 1 / sqrtf(sx * sx + sy * sy + 1), N[3] = {-sx * nl, -sy * nl, nl};
        float nv = -(N[0] * D[0] + N[1] * D[1] + N[2] * D[2]); if (nv < .02f) { nv = .02f; } float lost = dk * dk * (.030f * (1 - f1) + .035f * (1 - f2) + .02f * (1 - f3)); float fr = .02f + .98f * powf(1 - nv, 5) / (1 + 14 * lost + 1.2f * (1 - f2) * .4f);
        float Rr[3]; for (int c = 0; c < 3; c++) Rr[c] = D[c] + 2 * nv * N[c]; Rr[2] = fabsf(Rr[2]) * .92f + .08f; float rl = 1 / sqrtf(Rr[0] * Rr[0] + Rr[1] * Rr[1] + Rr[2] * Rr[2]); Rr[0] *= rl; Rr[1] *= rl; Rr[2] *= rl; float s1[3], s2[3], ref[3]; sky(SB, sbw, sbh, Rr[0], Rr[1], Rr[2], s1);
        for (int c = 0; c < 3; c++) ref[c] = s1[c];
        float hh = ss(hlo, hhi, q[8]), back = cl(-(D[0] * -sun[0] + D[1] * -sun[1]) * .5f + .5f, 0, 1); back = cl((D[0] * sun[0] + D[1] * sun[1]) * .5f + .55f, 0, 1); float face = cl((N[0] * D[0] + N[1] * D[1]) * -1.0f + .25f, 0, 1.2f); float tr = (hh * hh * .85f + .10f) * (.35f + .9f * back) * (.30f + face) * glow; float up = .55f + .45f * N[2];
        float hx = sun[0] - D[0], hy = sun[1] - D[1], hz = sun[2] - D[2], hn = 1 / sqrtf(hx * hx + hy * hy + hz * hz), nh_ = cl((N[0] * hx + N[1] * hy + N[2] * hz) * hn, 0, 1), rg = .0045f + lost * .9f, ta = (1 - nh_ * nh_) / (nh_ * nh_ + 1e-4f), sp = expf(-ta / rg) / (rg * 12.f); sp = fminf(sp, 9.f);
        /* foam */
        float l1[2], l2[2], pc[2]; samp(lace, ln, 2, (u * wx + v * wy) / 21.f, (-u * wy + v * wx) / 12.f, l1); samp(lace, ln, 2, (u * .7f - v * .714f) / 5.6f + .3f, (u * .714f + v * .7f) / 5.6f, l2); samp(lace, ln, 2, (u * wx + v * wy) / 260.f + t * .002f, (-u * wy + v * wx) / 95.f, pc);
        float am = q[7] * fk; float base = patch * ss(.45f, .85f, pc[1]); am = fmaxf(am, base); float tx = .62f * l1[0] + .38f * l2[0]; float ff = cl(foot * .55f, 0, 1); tx = tx * (1 - ff) + .42f * ff; float fa = ss(1.0f - am, 1.0f - am + .42f, tx) * cl(am * 3.f, 0, 1); fa = cl(fa + ss(.80f, 1.15f, am) * .75f, 0, 1) * .96f;
        float dif = .50f + .32f * N[2] + .45f * cl(N[0] * sun[0] + N[1] * sun[1] + N[2] * sun[2], 0, 1); float ftex = .80f + .28f * l2[0];
        for (int c = 0; c < 3; c++) { float body = deep[c] * amb * up + sss[c] * tr; float w = body * (1 - fr) + ref[c] * fr + sc[c] * sp * (.4f + .6f * fr) ; float fm = fcol[c] * dif * ftex; w = w * (1 - fa) + fm * fa; o[c] = w; }
        float hz_[3], E[3] = {D[0], D[1], fmaxf(D[2], .012f)}; sky(SB, sbw, sbh, E[0], E[1], E[2], hz_); float g = 1 - expf(-powf(dist / farr, par[2])); for (int c = 0; c < 3; c++) o[c] = o[c] * (1 - g) + hz_[c] * g;
    }
    free(V); free(Q); free(T); free(B);
}
