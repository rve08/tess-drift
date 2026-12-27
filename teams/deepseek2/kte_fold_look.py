"""Fold one good sector at P_phot and 2*P_phot to decide the orbital period."""
import glob, os, re, sys
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.timeseries import LombScargle

ROOT = 'teams/deepseek2/cache/kill_the_eight/qlp'
meta = pd.read_csv('teams/deepseek2/cache/kill_the_eight/tic_meta.csv', dtype={'tic': str})
tic = sys.argv[1] if len(sys.argv) > 1 else None
tics = [tic] if tic else meta.tic.tolist()

for tic in tics:
    files = sorted(glob.glob(f'{ROOT}/tic_{tic}/*.fits'))
    # choose sector with most good points
    best = None
    for fn in files:
        h = fits.open(fn); d = h[1].data
        t = np.asarray(d['TIME'], float); y = np.asarray(d['SAP_FLUX'], float); q = np.asarray(d['QUALITY'], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0) & (y > 0)
        if best is None or m.sum() > best[0]:
            best = (m.sum(), t.copy(), y.copy(), m.copy(), os.path.basename(fn))
        h.close()
    n, t, y, m, fn = best
    t, y = t[m], y[m] / np.median(y[m])
    f0 = None
    freqs = np.linspace(0.8, 20, 40000)
    p = LombScargle(t, y).power(freqs, method='fast')
    f0 = float(freqs[np.argmax(p)])
    # refine
    fr = np.linspace(f0 - 0.02, f0 + 0.02, 20001)
    pr = LombScargle(t, y).power(fr, method='fast')
    f0 = float(fr[np.argmax(pr)])
    P0 = 1 / f0
    print('\n=== TIC', tic, fn, 'n', n, 'f0', round(f0, 6), 'P0', round(P0, 6), 'pow', round(float(pr.max()), 3))

    def binned(P, nb=24):
        ph = ((t - t.mean()) / P) % 1.0
        idx = np.minimum((ph * nb).astype(int), nb - 1)
        med = np.array([np.median(y[idx == i]) if (idx == i).any() else np.nan for i in range(nb)])
        return med

    for P, lab in [(P0, 'P0'), (2 * P0, '2P0')]:
        med = binned(P)
        print(lab, 'P=', round(P, 6), 'min', round(float(np.nanmin(med)), 4), 'max', round(float(np.nanmax(med)), 4))
        print('  ', ' '.join(f'{v:.3f}' for v in med))
        # local minima indices
        k = len(med)
        mins = [i for i in range(k) if med[i] < med[(i - 1) % k] and med[i] <= med[(i + 1) % k]]
        maxs = [i for i in range(k) if med[i] > med[(i - 1) % k] and med[i] >= med[(i + 1) % k]]
        print('   minima bins', mins, 'maxima bins', maxs)
