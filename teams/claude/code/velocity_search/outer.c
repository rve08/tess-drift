/* outer.c: look for a slow second orbit in velocities, with the fast orbit's period known from the eclipses.
   gcc -O3 -march=native -ffast-math -shared -fPIC -o outer.so outer.c -lm                                             */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define NT 2048
#define NMAX 400
static float TC[2][NT + 1], TS[2][NT + 1];
static int ready = 0;
static const double EC[2] = {0.35, 0.65};
static void tables(void) {
  for (int k = 0; k < 2; k++)
    for (int i = 0; i <= NT; i++) {
      double M = 2 * M_PI * i / NT, e = EC[k], E = M + e * sin(M);
      for (int j = 0; j < 30; j++) E -= (E - e * sin(E) - M) / (1 - e * cos(E));
      TC[k][i] = cos(E) / (1 - e * cos(E)); TS[k][i] = sin(E) / (1 - e * cos(E));
    }
  ready = 1;
}
static double u01(unsigned long long *s) { *s ^= *s << 13; *s ^= *s >> 7; *s ^= *s << 17; return (*s >> 11) * (1.0 / 9007199254740992.0); }

/* weighted least squares by Gram-Schmidt: returns number of kept columns, Q is nq x n */
static int ortho(int n, int nd, const double *D, const double *w, double *Q) {
  int q = 0;
  for (int j = 0; j < nd; j++) {
    double *c = Q + q * n, n0 = 0, n1 = 0;
    for (int i = 0; i < n; i++) { c[i] = D[j * n + i] * w[i]; n0 += c[i] * c[i]; }
    for (int r = 0; r < 2; r++)
      for (int k = 0; k < q; k++) { double s = 0; for (int i = 0; i < n; i++) s += c[i] * Q[k * n + i]; for (int i = 0; i < n; i++) c[i] -= s * Q[k * n + i]; }
    for (int i = 0; i < n; i++) n1 += c[i] * c[i];
    if (n1 < 1e-8 * n0 + 1e-300) continue;
    n1 = 1 / sqrt(n1); for (int i = 0; i < n; i++) c[i] *= n1;
    q++;
  }
  return q;
}
/* best extra scatter for a linear model; returns -2lnL, writes scatter */
static double scatter(int n, int nd, const double *D, const double *v, const double *e, double *sout) {
  double w[NMAX], y[NMAX]; double *Q = malloc(sizeof(double) * n * nd), bL = 1e300, bs = 0;
  double lo = log(0.05), hi = log(300.);
  for (int pass = 0; pass < 2; pass++) {
    int m = pass ? 12 : 26; double a = lo, st = (hi - lo) / (m - 1);
    for (int g = pass ? 0 : -1; g < m; g++) {
      double s = g < 0 ? 0 : exp(a + g * st), L = 0;
      for (int i = 0; i < n; i++) { w[i] = 1 / sqrt(e[i] * e[i] + s * s); y[i] = v[i] * w[i]; L -= 2 * log(w[i]); }
      int q = ortho(n, nd, D, w, Q);
      for (int k = 0; k < q; k++) { double c = 0; for (int i = 0; i < n; i++) c += y[i] * Q[k * n + i]; for (int i = 0; i < n; i++) y[i] -= c * Q[k * n + i]; }
      for (int i = 0; i < n; i++) L += y[i] * y[i];
      if (L < bL) { bL = L; bs = s; }
    }
    if (bs <= 0) break;
    lo = log(bs) - st; hi = log(bs) + st;
  }
  free(Q); *sout = bs; return bL;
}
double null_fit(int n, int nd, const double *D, const double *v, const double *e, double *sout) { return scatter(n, nd, D, v, e, sout); }

/* out: S, best period, ecc index (0,1,2), phase, p (fraction of shuffles as good), number of shuffles done, extra scatter null, rms before, rms after, K of best orbit, S99 */
int outer(int n, const double *t, const double *v, const double *e, int nd, const double *D, double pmin, double pmax, double os, int nsh, int stop, unsigned long long seed, double *out, double *pg, int npg) {
  if (!ready) tables();
  if (n > NMAX) n = NMAX;
  double s; scatter(n, nd, D, v, e, &s);
  double w[NMAX], y[NMAX], r[NMAX]; double *Q = malloc(sizeof(double) * n * nd);
  for (int i = 0; i < n; i++) { w[i] = 1 / sqrt(e[i] * e[i] + s * s); y[i] = v[i] * w[i]; }
  int q = ortho(n, nd, D, w, Q);
  for (int rr = 0; rr < 2; rr++) for (int k = 0; k < q; k++) { double c = 0; for (int i = 0; i < n; i++) c += y[i] * Q[k * n + i]; for (int i = 0; i < n; i++) y[i] -= c * Q[k * n + i]; }
  double yy = 0; for (int i = 0; i < n; i++) { yy += y[i] * y[i]; r[i] = y[i]; }
  double T0 = t[0], T1 = t[0]; for (int i = 0; i < n; i++) { if (t[i] < T0) T0 = t[i]; if (t[i] > T1) T1 = t[i]; }
  double T = T1 - T0, f0 = 1 / pmax, f1 = 1 / pmin, df = os / T; int nf = (int)((f1 - f0) / df) + 1; const int nm = 21;
  float *A = malloc(sizeof(float) * (size_t)nf * nm * n), *B = malloc(sizeof(float) * (size_t)nf * nm * n);
  double best = -1; int bf = 0, bm = 0;
  for (int k = 0; k < nf; k++) {
    double f = f0 + k * df, bk = 0;
    for (int m = 0; m < nm; m++) {
      double a[NMAX], b[NMAX], na = 0, nb = 0, ab = 0, a0 = 0, b0 = 0;
      double p0 = m ? ((m - 1) % 10) * 0.1 : 0; int ec = m ? (m - 1) / 10 : -1;
      for (int i = 0; i < n; i++) {
        double x = (t[i] - T0) * f - p0; x -= floor(x);
        if (ec < 0) { a[i] = cos(2 * M_PI * x) * w[i]; b[i] = sin(2 * M_PI * x) * w[i]; }
        else { double z = x * NT; int j = (int)z; if (j >= NT) j = NT - 1; double g = z - j; a[i] = (TC[ec][j] * (1 - g) + TC[ec][j + 1] * g) * w[i]; b[i] = (TS[ec][j] * (1 - g) + TS[ec][j + 1] * g) * w[i]; }
        a0 += a[i] * a[i]; b0 += b[i] * b[i];
      }
      for (int c = 0; c < q; c++) { double sa = 0, sb = 0; const double *u = Q + c * n; for (int i = 0; i < n; i++) { sa += a[i] * u[i]; sb += b[i] * u[i]; } for (int i = 0; i < n; i++) { a[i] -= sa * u[i]; b[i] -= sb * u[i]; } }
      for (int i = 0; i < n; i++) na += a[i] * a[i];
      na = na > 1e-3 * a0 ? 1 / sqrt(na) : 0; for (int i = 0; i < n; i++) a[i] *= na;
      for (int i = 0; i < n; i++) ab += a[i] * b[i];
      for (int i = 0; i < n; i++) b[i] -= ab * a[i];
      for (int i = 0; i < n; i++) nb += b[i] * b[i];
      nb = nb > 1e-3 * b0 ? 1 / sqrt(nb) : 0; for (int i = 0; i < n; i++) b[i] *= nb;
      float *fa = A + ((size_t)k * nm + m) * n, *fb = B + ((size_t)k * nm + m) * n; double pa = 0, pb = 0;
      for (int i = 0; i < n; i++) { fa[i] = a[i]; fb[i] = b[i]; pa += a[i] * y[i]; pb += b[i] * y[i]; }
      double p = pa * pa + pb * pb; if (p > bk) bk = p;
      if (p > best) { best = p; bf = k; bm = m; }
    }
    if (pg && k < npg) pg[k] = bk / yy;
  }
  double S = best / yy; int cnt = 0, done = 0; double top[8] = {0};
  if (nsh > 0) {
    unsigned long long sd = seed ^ 0x9E3779B97F4A7C15ULL; float z[NMAX]; double zz[NMAX]; int id[NMAX];
    for (int h = 0; h < nsh; h++) {
      for (int i = 0; i < n; i++) id[i] = i;
      for (int i = n - 1; i > 0; i--) { int j = (int)(u01(&sd) * (i + 1)); int x = id[i]; id[i] = id[j]; id[j] = x; }
      for (int i = 0; i < n; i++) zz[i] = r[id[i]];
      for (int k = 0; k < q; k++) { double c = 0; for (int i = 0; i < n; i++) c += zz[i] * Q[k * n + i]; for (int i = 0; i < n; i++) zz[i] -= c * Q[k * n + i]; }
      float s2 = 0; for (int i = 0; i < n; i++) { z[i] = zz[i]; s2 += z[i] * z[i]; }
      float mx = 0; size_t N = (size_t)nf * nm;
      for (size_t k = 0; k < N; k++) { const float *fa = A + k * n, *fb = B + k * n; float pa = 0, pb = 0; for (int i = 0; i < n; i++) { pa += fa[i] * z[i]; pb += fb[i] * z[i]; } float p = pa * pa + pb * pb; if (p > mx) mx = p; }
      double Sh = mx / s2; done++; if (Sh >= S) cnt++;
      for (int k = 0; k < 8; k++) if (Sh > top[k]) { double x = top[k]; top[k] = Sh; Sh = x; }
      if (stop > 0 && cnt >= stop) break;
    }
  }
  /* rms in km/s before and after, amplitude */
  double *fa = malloc(sizeof(double) * n), pa = 0, pb = 0, sw = 0, r0 = 0, r1 = 0, lo = 1e9, hi = -1e9; float *a = A + ((size_t)bf * nm + bm) * n, *b = B + ((size_t)bf * nm + bm) * n;
  for (int i = 0; i < n; i++) { pa += a[i] * y[i]; pb += b[i] * y[i]; }
  for (int i = 0; i < n; i++) { double m = pa * a[i] + pb * b[i]; sw += w[i] * w[i]; r0 += y[i] * y[i]; r1 += (y[i] - m) * (y[i] - m); m /= w[i]; if (m < lo) lo = m; if (m > hi) hi = m; }
  out[0] = S; out[1] = 1 / (f0 + bf * df); out[2] = bm ? 1 + (bm - 1) / 10 : 0; out[3] = bm ? ((bm - 1) % 10) * 0.1 : 0; out[4] = nsh ? (1. + cnt) / (1. + done) : -1; out[5] = done; out[6] = s;
  out[7] = sqrt(r0 / sw); out[8] = sqrt(r1 / sw); out[9] = 0.5 * (hi - lo); out[10] = top[0]; out[11] = nf;
  free(fa); free(A); free(B); free(Q); return 0;
}
