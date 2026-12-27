"""Eclipse times per TESS sector for one eclipsing pair, against a template built from the star itself.
times(tic, P, T0) -> list of (sector, mean time BTJD, epoch-based late seconds, error s, kind, number of eclipses, depth)"""
import sys, numpy as np, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/tess-drift/bulk/')
from quadcheck import get


def binmed(x, y, lo, hi, n):
    b = np.floor((x - lo) / (hi - lo) * n).astype(int); g = (b >= 0) & (b < n); out = np.full(n, np.nan)
    o = np.argsort(b[g], kind='stable'); bb, yy = b[g][o], y[g][o]; c = np.bincount(bb, minlength=n); k = np.r_[0, np.cumsum(c)]
    for i in np.flatnonzero(c > 2): out[i] = np.median(yy[k[i]:k[i + 1]])
    return lo + (np.arange(n) + .5) / n * (hi - lo), out


def prep(z):
    """per sector: normalised, slow drifts taken out with a robust straight line per 13-day orbit"""
    t, f, s = z['t'].astype(float), z['f'].astype(float).copy(), z['s'].astype(int); o = np.lexsort((t, s)); t, f, s = t[o], f[o], s[o]
    k = np.isfinite(t) & np.isfinite(f) & (f > .05) & (f < 3); t, f, s = t[k], f[k], s[k]
    for q in np.unique(s):
        m = np.flatnonzero(s == q); hi = np.percentile(f[m], 75); k = f[m] < hi + 6 * 1.48 * np.median(np.abs(f[m] - np.median(f[m]))); f[m] /= np.percentile(f[m], 60)
    return t, f, s


def disp(t, f, P, n=60):
    p = ((t - t[0]) / P) % 1; b = (p * n).astype(int); c = np.bincount(b, minlength=n); m = np.bincount(b, f, n) / np.maximum(c, 1); return np.sum((f - m[b]) ** 2)


def refine(t, f, s, P):
    """period on the TESS data, first within the best covered stretch, then over everything"""
    q = np.random.default_rng(0).permutation(len(t))[:30000]; q.sort(); a, b = t[q], np.clip(f[q], *np.percentile(f[q], [.3, 99.7])); span = np.ptp(a)
    S = np.unique(s[q]); L = max(np.ptp(a[s[q] == x]) for x in S); g = P * (1 + np.linspace(-1, 1, 161) * min(.02, .35 * P / L)); m = s[q] == S[np.argmax([np.sum(s[q] == x) for x in S])]
    P = g[np.argmin([disp(a[m], b[m], x) for x in g])]; half = .35 * P / L * P * .6; st = .05 * P * P / max(span, 1); N = int(min(half / st, 3000)); g = P + np.arange(-N, N + 1) * st
    P = g[int(np.argmin([disp(a, b, x) for x in g]))]; g = P + np.linspace(-1.5, 1.5, 31) * st; return g[int(np.argmin([disp(a, b, x, 150) for x in g]))]


def times(tic, P, z=None, plot=None, fixP=False):
    z = z if z is not None else get(tic)
    if not z: return None
    t, f, s = prep(z)
    if len(np.unique(s)) < 2: return None
    if not fixP: P = refine(t, f, s, P)
    nb = int(np.clip(P * 1440 / 10, 60, 400)); c, m = binmed(((t - t[0]) / P) % 1, f, 0, 1, nb); g = np.isfinite(m); m = np.interp(c, c[g], m[g], period=1)
    sm = np.convolve(np.r_[m[-3:], m, m[:3]], np.ones(5) / 5, 'same')[3:-3]; k1 = int(np.argmin(sm)); lv = np.percentile(m, 85); d1 = lv - sm[k1]; ph1 = c[k1]
    far = np.abs((c - ph1 + .5) % 1 - .5) > .12; k2 = np.flatnonzero(far)[np.argmin(sm[far])]; d2 = lv - sm[k2]; ph2 = c[k2]; R = []; info = dict(P=P, T0=t[0] + ph1 * P, d1=float(d1), d2=float(d2), ph2=float((ph2 - ph1) % 1))
    for ty, ph, d in (('p', ph1, d1), ('s', ph2, d2)):
        if d < 3 * np.median(np.abs(np.diff(m))) or d < .002: continue
        x = ((t - t[0]) / P - ph + .5) % 1 - .5; E = np.round((t - t[0]) / P - ph).astype(int)
        cc, mm = binmed(x, f, -.5, .5, nb); low = mm < lv - .5 * d; i0 = nb // 2; a = i0
        while a > 0 and low[a - 1]: a -= 1
        b = i0
        while b < nb - 1 and low[b + 1]: b += 1
        w = max((b - a + 1) / nb, 1.5 / nb); W = min(1.7 * w, .24); sel = np.abs(x) < W; dt = np.zeros(int(s.max()) + 1); S = np.unique(s)
        for it in range(4):
            xx = x[sel] - dt[s[sel]] / P; n2 = 81; ct, tp = binmed(xx, f[sel], -W, W, n2); g = np.isfinite(tp)
            if g.sum() < 30: break
            tp = np.interp(ct, ct[g], tp[g]); tp = np.convolve(np.r_[tp[:1], tp, tp[-1:]], [.2, .6, .2], 'valid'); out = []
            if it == 3: tt0 = tp.copy()
            for q in S:
                m1 = sel & (s == q); X = x[m1]; Y = f[m1]
                if m1.sum() < 25 or (X < 0).sum() < 8 or (X > 0).sum() < 8 or (np.abs(X) < w / 2).sum() < 4: continue
                G = np.linspace(-1, 1, 41) * min(.35 * w, .1) + dt[q] / P; chi = []
                for y in G:
                    T = np.interp(X - y, ct, tp); A = np.stack([np.ones_like(X), X, T - lv]); cf, *_ = np.linalg.lstsq(A.T, Y, rcond=None); r = Y - cf @ A; chi.append(np.sum(np.minimum(np.abs(r), 5 * 1.48 * np.median(np.abs(r)) + 1e-9) ** 2))
                chi = np.array(chi); j = int(np.argmin(chi))
                if j in (0, len(G) - 1): continue
                p2 = np.polyfit(G[j - 1:j + 2] - G[j], chi[j - 1:j + 2], 2); y0 = G[j] - p2[1] / (2 * p2[0]); T = np.interp(X - y0, ct, tp); A = np.stack([np.ones_like(X), X, T - lv]); cf, *_ = np.linalg.lstsq(A.T, Y, rcond=None); r = Y - cf @ A
                s2 = np.sum(r ** 2) / max(len(X) - 4, 1); h = np.gradient(T, ) ; dT = (np.interp(X - y0 + 1e-3, ct, tp) - np.interp(X - y0 - 1e-3, ct, tp)) / 2e-3 * cf[2]; er = np.sqrt(s2 / max(np.sum((dT - dT.mean()) ** 2), 1e-12)) * P * 86400
                ne = len(np.unique(E[m1])); out.append((int(q), float(np.mean(t[m1])), y0 * P * 86400, er, ty, ne, float(cf[2] * d)))
            for o in out: dt[o[0]] = o[2] / 86400
        R += out
    return info, R


if __name__ == '__main__':
    i, R = times(sys.argv[1], float(sys.argv[2])); print(i)
    for r in R: print('%3d %9.2f %8.1f +- %5.1f %s n=%d depth %.4f' % r)
