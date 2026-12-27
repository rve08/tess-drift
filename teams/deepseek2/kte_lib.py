"""Timing library for 71-ds2-a-kill-the-eight: QLP half-sector clocks of contact pairs."""
from __future__ import annotations
import glob, os, re, sys, time
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.timeseries import LombScargle

TEAM = 'teams/deepseek2'
CACHE = f'{TEAM}/cache/kill_the_eight'
QLP = f'{CACHE}/qlp'
sys.path.insert(0, 'teams/claude/chat4/qlp_clock')
from qlp_time import true_time

BAD = {14, 15, 80, 85, 99, 100, 101, 102, 103, 104, 105}
META = pd.read_csv(f'{CACHE}/tic_meta.csv', dtype={'tic': str})
_STAR = {}


def load_star(tic, flux='SAP_FLUX', force=False):
    key = (tic, flux)
    if key in _STAR and not force:
        return _STAR[key]
    m = META[META.tic == tic].iloc[0]
    ra, dec = float(m.ra), float(m.dec)
    files = sorted(glob.glob(f'{QLP}/tic_{tic}/*.fits'))
    ts, ys, ss, fs = [], [], [], []
    for fn in files:
        h = fits.open(fn); d = h[1].data
        sec = int(re.search(r'_s(\d{4})-', os.path.basename(fn)).group(1))
        t = np.asarray(d['TIME'], float)
        if flux == 'ALT_FLUX':
            names = d.columns.names
            col = 'KSPSAP_FLUX' if 'KSPSAP_FLUX' in names else 'DET_FLUX'
            y = np.asarray(d[col], float)
        else:
            y = np.asarray(d[flux], float)
        q = np.asarray(d['QUALITY'], int)
        if sec in BAD:
            cad = np.asarray(d['CADENCENO'], float)
            tt = np.asarray(true_time(sec, cad, ra, dec), float)
        else:
            tt = t.copy()
        good = np.isfinite(tt) & np.isfinite(y) & (q == 0) & (y > 0)
        if good.sum() < 50:
            h.close(); continue
        med = np.median(y[good])
        yy = y[good] / med
        tt = tt[good]
        ok = (yy > 0.5) & (yy < 1.5)
        ts.append(tt[ok]); ys.append(yy[ok]); ss.append(np.full(ok.sum(), sec)); fs.append(np.full(ok.sum(), os.path.basename(fn)))
        h.close()
    t = np.concatenate(ts); y = np.concatenate(ys); s = np.concatenate(ss).astype(int)
    order = np.argsort(t); t = t[order]; y = y[order]; s = s[order]
    out = dict(t=t, y=y, sec=s)
    _STAR[key] = out
    return out


def fourier_design(phi, H):
    cols = [np.ones_like(phi)]
    for k in range(1, H + 1):
        cols.append(np.cos(2 * np.pi * k * phi))
        cols.append(np.sin(2 * np.pi * k * phi))
    return np.column_stack(cols)


def fourier_template(t, y, P, H):
    phi = (t / P) % 1.0
    X = fourier_design(phi, H)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return coef


def eval_template(phi, coef, H):
    X = fourier_design(phi, H)
    return X @ coef


def eval_deriv(phi, coef, H):
    out = np.zeros_like(phi)
    for k in range(1, H + 1):
        c = coef[1 + 2 * (k - 1)]; s = coef[2 + 2 * (k - 1)]
        out += 2 * np.pi * k * (-c * np.sin(2 * np.pi * k * phi) + s * np.cos(2 * np.pi * k * phi))
    return out


def choose_H(t, y, P, hmin=8, hmax=30, sample=4000, seed=1):
    rng = np.random.default_rng(seed)
    if len(t) > sample:
        idx = np.sort(rng.choice(len(t), sample, replace=False))
    else:
        idx = np.arange(len(t))
    tt = t[idx]; yy = y[idx]; phi = (tt / P) % 1.0
    n = len(tt)
    best = None
    for H in range(hmin, hmax + 1):
        X = fourier_design(phi, H)
        coef, *_ = np.linalg.lstsq(X, yy, rcond=None)
        r = yy - X @ coef
        k = 2 * H + 1
        bic = n * np.log(max(np.mean(r * r), 1e-30)) + k * np.log(n)
        if best is None or bic < best[1]:
            best = (H, bic)
    return best[0]


def _shift_chi2(t, y, P, coef, H, deg, delta, tau):
    phi = ((t / P) % 1.0) - delta
    T = eval_template(phi, coef, H)
    cols = [np.ones(len(t))]
    for d in range(1, deg + 1):
        cols.append(tau ** d)
    X = np.column_stack(cols + [T])
    c = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ c
    return float(r @ r), c


def measure_shift(t, y, P, coef, H, deg=2, mask=None, span=0.03, ngrid=61):
    """Fit y = poly(tau) + s*T(phi - delta) for a free phase shift (nonlinear scan + refine).
    Then linearise at the optimum to get s, delta and a scaled formal error."""
    if mask is not None:
        t = t[mask]; y = y[mask]
    n = len(t)
    if n < 12:
        return None
    tau = t - t.mean()
    grid = np.linspace(-span, span, ngrid)
    chis = np.array([_shift_chi2(t, y, P, coef, H, deg, d, tau)[0] for d in grid])
    i = int(np.argmin(chis))
    from scipy.optimize import minimize_scalar
    lo = grid[max(0, i - 1)]; hi = grid[min(len(grid) - 1, i + 1)]
    res = minimize_scalar(lambda d: _shift_chi2(t, y, P, coef, H, deg, d, tau)[0],
                          bounds=(lo, hi), method='bounded', options={'xatol': 1e-10})
    delta = float(res.x)
    # linear fit at optimum
    phi = ((t / P) % 1.0) - delta
    T = eval_template(phi, coef, H)
    D = eval_deriv(phi, coef, H)
    cols = [np.ones(n)]
    for d in range(1, deg + 1):
        cols.append(tau ** d)
    X = np.column_stack(cols + [T, -D])
    coef2, *_ = np.linalg.lstsq(X, y, rcond=None)
    # the actual model has delta small correction: linearisation gives g/s correction
    dcorr = float(coef2[-1] / coef2[-2])
    delta += dcorr
    r = y - X @ coef2
    dof = n - X.shape[1]
    if dof < 5:
        return None
    s2 = float(r @ r / dof)
    cov = np.linalg.pinv(X.T @ X) * s2
    s = float(coef2[-2]); g = float(coef2[-1])
    if s <= 0.05:
        return None
    var_delta = (cov[-1, -1] / s ** 2 + g ** 2 * cov[-2, -2] / s ** 4
                 - 2 * g * cov[-2, -1] / s ** 3)
    err = float(np.sqrt(max(var_delta, 0.0)))
    return dict(delta=delta, err=err, s=s, s_err=float(np.sqrt(max(cov[-2, -2], 0.0))),
                chi2red=float(r @ r / dof), n=n,
                rms=float(np.sqrt(s2)))


def initial_period(t, y, sec):
    """LS peak on the sector with most points -> photometric period; orbital = 2x if two-minima fold."""
    usec = np.unique(sec)
    best = None
    for s in usec:
        m = sec == s
        if best is None or m.sum() > best[0]:
            best = (m.sum(), s)
    m = sec == best[1]
    tt, yy = t[m], y[m] - np.median(y[m])
    fr = np.linspace(0.8, 20, 60000)
    p = LombScargle(tt, yy).power(fr, method='fast')
    f0 = float(fr[np.argmax(p)])
    fr2 = np.linspace(f0 - 0.01, f0 + 0.01, 40001)
    p2 = LombScargle(tt, yy).power(fr2, method='fast')
    f0 = float(fr2[np.argmax(p2)])
    # second stage: the SAME peak refined on all sectors together (the single-sector
    # peak can be off by enough to smear the global template)
    span = float(t.max() - t.min())
    nf = max(6001, int(0.04 * 20 * span))
    fr3 = np.linspace(f0 - 0.02, f0 + 0.02, nf)
    p3 = LombScargle(t, y - np.mean(y)).power(fr3, method='fast')
    f0 = float(fr3[np.argmax(p3)])
    return 2.0 / f0, 1.0 / f0, f0, float(p3.max()), int(best[1])


def refine_period(t, y, sec, P, niter=4, H=20, verbose=True):
    """Iterate global template shift fit to remove the linear phase drift from a P error."""
    for it in range(niter):
        coef = fourier_template(t, y, P, H)
        rows = []
        for s in np.unique(sec):
            m = sec == s
            tt = t[m]; yy = y[m]
            r = measure_shift(tt, yy, P, coef, H, deg=2, span=0.25, ngrid=101)
            if r is None: continue
            rows.append((s, float(tt.mean()), r['delta'], r['err'], r['n'], r['s']))
        d = pd.DataFrame(rows, columns=['sec', 'tmean', 'delta', 'err', 'n', 's']).astype(float)
        # weighted linear fit delta = a + b*(t - t0)
        w = 1 / np.maximum(d['err'].to_numpy(float), 1e-9) ** 2
        tt0 = float(d['tmean'].mean())
        X = np.column_stack([np.ones(len(d)), d['tmean'].to_numpy(float) - tt0])
        Xw = X * w[:, None]
        yv = d['delta'].to_numpy(float)
        c = np.linalg.lstsq(Xw.T @ X, Xw.T @ yv, rcond=None)[0]
        b = c[1]
        drift = b * (d.tmean.max() - d.tmean.min())
        if verbose:
            print(f'  iter {it} P={P:.12f} slip={b:.6g}/d drift_over_span={drift:.5f} cycles '
                  f'med_s={d["s"].median():.3f} scat_delta={np.std(d["delta"]):.5f}', flush=True)
        if abs(drift) < 2e-4:
            break
        P = P * (1.0 + b * P)
    return P, d


def find_features(coef, H, ng=4000):
    phi = np.arange(ng) / ng
    T = eval_template(phi, coef, H)
    # local minima and maxima
    mins = [i for i in range(ng) if T[i] <= T[(i - 1) % ng] and T[i] < T[(i + 1) % ng]]
    maxs = [i for i in range(ng) if T[i] >= T[(i - 1) % ng] and T[i] > T[(i + 1) % ng]]
    mins = sorted(mins, key=lambda i: T[i])[:2]
    maxs = sorted(maxs, key=lambda i: -T[i])[:2]
    out = {}
    if len(mins) >= 2:
        a, b = mins
        # primary = deeper minimum
        out['pri'] = a / ng
        out['sec'] = b / ng
    if len(maxs) >= 2:
        # tops between the two minima: designate by phase order relative to pri
        out['top1'] = maxs[0] / ng
        out['top2'] = maxs[1] / ng
    return out, T


if __name__ == '__main__':
    tic = sys.argv[1] if len(sys.argv) > 1 else '207496306'
    st = load_star(tic)
    t, y, s = st['t'], st['y'], st['sec']
    print(tic, 'n', len(t), 'sectors', len(np.unique(s)), 'span', t.min(), t.max())
    P0, Pphot, f0, pw, secbest = initial_period(t, y, s)
    print('initial P_orb', P0, 'Pphot', Pphot, 'f0', f0, 'pow', pw, 'best sector', secbest)
    P, d = refine_period(t, y, s, P0)
    print('refined P', P, 'nsec', len(d))
    H = choose_H(t, y, P)
    print('H chosen', H)
    coef = fourier_template(t, y, P, H)
    feat, T = find_features(coef, H)
    print('features', feat)
