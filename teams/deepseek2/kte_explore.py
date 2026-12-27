"""Quick look at the downloaded QLP light curves + first period clues."""
import glob, os, re
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.timeseries import LombScargle

ROOT = 'teams/deepseek2/cache/kill_the_eight/qlp'
meta = pd.read_csv('teams/deepseek2/cache/kill_the_eight/tic_meta.csv', dtype={'tic': str})
for tic in meta.tic:
    files = sorted(glob.glob(f'{ROOT}/tic_{tic}/*.fits'))
    print('\n=== TIC', tic, 'files', len(files))
    for fn in files:
        h = fits.open(fn); d = h[1].data
        names = d.columns.names
        t = np.asarray(d['TIME'], float); y = np.asarray(d['SAP_FLUX'], float)
        q = np.asarray(d['QUALITY'], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0) & (y > 0)
        sec = int(re.search(r'_s(\d{4})-', os.path.basename(fn)).group(1))
        cad = np.median(np.diff(t[m][:200])) * 1440 if m.sum() > 3 else np.nan
        yy = y[m] / np.median(y[m])
        print(f'  s{sec:03d} n={len(t):5d} good={m.sum():5d} qvals={sorted(set(q.tolist()))[:6]} '
              f't=[{t[m].min():.2f},{t[m].max():.2f}] cad={cad:.1f}min flux={np.median(y[m]):.3g} '
              f'std={np.std(yy):.4f} ptp={np.ptp(np.percentile(yy,[1,99])):.4f} {os.path.basename(fn)[-30:]}')
        h.close()
    # quick LS on the largest-coverage sector
    best = None
    for fn in files:
        h = fits.open(fn); d = h[1].data
        t = np.asarray(d['TIME'], float); y = np.asarray(d['SAP_FLUX'], float); q = np.asarray(d['QUALITY'], int)
        m = np.isfinite(t) & np.isfinite(y) & (q == 0) & (y > 0)
        if m.sum() > (best[0].sum() if best else 0):
            best = (m, t.copy(), y.copy())
        h.close()
    m, t, y = best
    tt, yy = t[m], y[m] / np.median(y[m])
    freqs = np.linspace(0.8, 20, 40000)
    p = LombScargle(tt, yy).power(freqs, method='fast')
    i = np.argsort(p)[-5:][::-1]
    print('  LS top freqs', [(round(float(freqs[j]), 4), round(float(p[j]), 3)) for j in i],
          '-> P', [round(1 / freqs[j], 4) for j in i])
