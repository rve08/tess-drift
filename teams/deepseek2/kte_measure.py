"""Measure the half-sector, per-feature timing clocks for the kill-the-eight stars."""
from __future__ import annotations
import json, sys, time
import numpy as np
import pandas as pd
import kte_lib as L

OUT = L.CACHE
WIN = 0.08


def measure_star(tic, flux='SAP_FLUX', P=None, H=None):
    st = L.load_star(tic, flux)
    t, y, s = st['t'], st['y'], st['sec']
    info = {}
    if P is None:
        P0, Pphot, f0, pw, secbest = L.initial_period(t, y, s)
        P, d = L.refine_period(t, y, s, P0)
        info.update(P0=P0, Pphot=Pphot, f_ls=f0, ls_pow=pw, ls_sec=secbest,
                    n_sectors=int(len(np.unique(s))), span=float(t.max() - t.min()),
                    n_points=int(len(t)), nsec_refit=int(len(d)))
    if H is None:
        H = L.choose_H(t, y, P)
    coef = L.fourier_template(t, y, P, H)
    feats, T = L.find_features(coef, H)
    rows = []
    for sec in np.unique(s):
        m = s == sec
        tt = t[m]; yy = y[m]
        mid = 0.5 * (tt.min() + tt.max())
        for half in (0, 1):
            sel = (tt < mid) if half == 0 else (tt >= mid)
            tth = tt[sel]; yyh = yy[sel]
            if len(tth) < 100 or (tth.max() - tth.min()) < 2.0:
                continue
            for fname, ph in feats.items():
                phi = (tth / P) % 1.0
                dphi = ((phi - ph + 0.5) % 1.0) - 0.5
                sel2 = np.abs(dphi) <= WIN
                if sel2.sum() < 20:
                    continue
                r = L.measure_shift(tth[sel2], yyh[sel2], P, coef, H, deg=2, span=0.03, ngrid=61)
                if r is None:
                    continue
                rows.append(dict(tic=tic, feature=fname, sector=int(sec), half=int(half),
                                 t_mean=float(tth[sel2].mean()), n=int(sel2.sum()),
                                 delta_phase=float(r['delta']),
                                 delta_s=float(r['delta'] * P * 86400),
                                 err_s=float(r['err'] * P * 86400),
                                 s=float(r['s']), s_err=float(r['s_err']),
                                 chi2red=float(r['chi2red']), rms=float(r['rms']),
                                 P_in=float(P), H=int(H), flux=flux,
                                 feature_phase=float(ph)))
    return P, H, feats, info, pd.DataFrame(rows)


if __name__ == '__main__':
    tic = sys.argv[1] if len(sys.argv) > 1 else '207496306'
    flux = sys.argv[2] if len(sys.argv) > 2 else 'SAP_FX'
    flux = 'SAP_FLUX' if flux == 'SAP_FX' else flux
    t0 = time.time()
    P, H, feats, info, d = measure_star(tic, flux, H=16)
    print(tic, flux, 'P', P, 'H', H, 'secs', len(d), 'time', round(time.time() - t0, 1))
    print(d.groupby('feature').agg(n=('delta_s', 'size'), med_err=('err_s', 'median'),
                                    mean=('delta_s', 'mean'), std=('delta_s', 'std')).to_string())
    print(d.sort_values(['feature', 't_mean'])[['feature', 'sector', 'half', 't_mean', 'n',
                                                'delta_s', 'err_s', 's', 'chi2red']].to_string(index=False))
