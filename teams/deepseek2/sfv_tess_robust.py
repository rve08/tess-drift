"""Robust (trimmed/median) versions of the TESS in-window comparison, to check the large
mean-based T's were outliers."""
import numpy as np, pandas as pd
from scipy.stats import trim_mean
import sfv_lib as L
import sfv_followup_tess as F

TOP = pd.read_csv(L.OUT / 'sfv_best15.csv')
rows = []
rng = np.random.default_rng(20261226)
for tic in [167389970, 301014606, 294001292, 289335451, 130730352, 184312567, 189151409, 256366514, 210325050]:
    t, m, sec = F.build_lightcurve(tic)
    r, orow = F.get_orbit(tic)
    P, e, om, Tp, Pd, ed, omd, Tpd = L.sample_params(orow, rng)
    phi = ((t - Tp) / float(r.pair_lap_d)) % 1.0
    res, s, nk = L.fit_resid(t, m, phi, None)
    u, tc, sig, du90, du270, use270 = L.phase_geometry(t, P, e, om, Tp, Pd, ed, omd, Tpd)
    inw = np.abs(t - tc) < 2 * sig + 0.5
    nin = int(inw.sum()); nout = int((~inw).sum())
    rec = dict(tic=tic, nin=nin, nout=nout, s=s)
    if nin >= 20 and nout >= 100:
        rec['med_diff'] = float(np.median(res[inw]) - np.median(res[~inw]))
        rec['trim_diff'] = float(trim_mean(res[inw], 0.05) - trim_mean(res[~inw], 0.05))
        # clip symmetric at 5 s around median
        keep = np.abs(res - np.median(res)) < 5 * s
        ki = inw & keep; ko = (~inw) & keep
        rec['clip_diff'] = float(res[ki].mean() - res[ko].mean())
        rec['T_clip'] = float(rec['clip_diff'] / (s * np.sqrt(1 / ki.sum() + 1 / ko.sum())))
        rec['n_clip'] = int(keep.sum())
    rows.append(rec)
    print(tic, {k: (round(v, 5) if isinstance(v, (float, np.floating)) else v) for k, v in rec.items() if k not in ('s',)}, 's', round(s, 5))
pd.DataFrame(rows).to_csv(L.OUT / 'sfv_tess_followup_robust.csv', index=False)
