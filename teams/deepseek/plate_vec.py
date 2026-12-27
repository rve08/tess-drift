"""Vectorised re-run of the DASCH test with robustness variants, injections
and the nominal-phase ("on time") null probabilities.

Rule: teams/deepseek/rule_old_plates.md.
"""
import json
import os

import numpy as np
import pandas as pd

TEAM = 'teams/deepseek'
OUT = os.path.join(TEAM, 'cache/old_plates')
CFG = {'A': dict(P0=583.5, dP=0.7, step=0.01, T0=533.39),
       'B': dict(P0=240.44, dP=0.15, step=0.01, T0=619.90)}
WINDOWS = {
    'A': {'narrow': lambda ph: (ph <= 0.0231) | (ph >= 1 - 0.0231)},
    'B': {'narrow': lambda ph: (ph <= 0.0146) | (ph >= 1 - 0.0146),
          'wide': lambda ph: (ph >= 0.12) & (ph < 0.46)},
}


def S_grid(t, m, Pgrid, T0, wfun, wts=None):
    """Return S for every trial period in Pgrid (vectorised)."""
    ph = ((t[None, :] - T0) / np.asarray(Pgrid)[:, None]) % 1.0
    sel = wfun(ph)
    N = len(t)
    if wts is None:
        wts = np.ones(N)
    w = wts[None, :]
    ws = np.where(sel, w, 0.0)
    n_in = sel.sum(1)
    n_out = N - n_in
    sw = ws.sum(1)
    so = w.sum() - sw
    with np.errstate(divide='ignore', invalid='ignore'):
        mi = (ws * m).sum(1) / sw
        mo = ((w - ws) * m).sum(1) / so
        # weighted variance in the out-of-window sample
        vo = (((w - ws) * (m ** 2)).sum(1) - so * mo ** 2) / np.maximum(so - 1, 1)
        S = (mi - mo) / np.sqrt(vo * (1.0 / sw + 1.0 / so))
    bad = (n_in < 3) | (n_out < 10)
    S[bad] = np.nan
    return S, mi - mo, n_in


def scan(t, m, Pw, T0, wfun, cfg, wts=None):
    grid = np.arange(-cfg['dP'], cfg['dP'] + 1e-9, cfg['step'])
    S, D, n_in = S_grid(t, m, Pw + grid, T0, wfun, wts)
    if not np.isfinite(S).any():
        return -1e9, 0.0, np.nan, 0
    k = int(np.nanargmax(S))
    return float(S[k]), float(grid[k]), float(D[k]), int(n_in[k])


def canonical_check(t, m, name, wname, wfun, cfg, nwrong=1000, seed=20261225, wts=None, tag=''):
    rng = np.random.default_rng(seed)
    P0 = cfg['P0']
    S_obs, dP_best, D_best, ni_best = scan(t, m, P0, cfg['T0'], wfun, cfg, wts)
    S_nom, D_nom, ni_nom = S_grid(t, m, np.array([P0]), cfg['T0'], wfun, wts)
    S_nom = float(S_nom[0]); D_nom = float(D_nom[0]); ni_nom = int(ni_nom[0])
    sw = []
    while len(sw) < nwrong:
        Pw = rng.uniform(0.6 * P0, 1.4 * P0)
        if abs(Pw - P0) < 3 * cfg['dP']:
            continue
        s, *_ = scan(t, m, Pw, cfg['T0'], wfun, cfg, wts)
        sw.append(s)
    sw = np.array(sw)
    p = (1 + (sw >= S_obs).sum()) / (1 + nwrong)
    p_nom = (1 + (sw >= S_nom).sum()) / (1 + nwrong)
    res = dict(name=name, window=wname, tag=tag, N=len(t), S_obs=S_obs, dP_best=dP_best,
               P_best=P0 + dP_best, D_best=D_best, n_in_best=ni_best,
               S_nom=S_nom, D_nom=D_nom, n_in_nom=ni_nom,
               p=p, p_nom=p_nom, wrong_med=float(np.median(sw)),
               wrong_p95=float(np.percentile(sw, 95)), wrong_max=float(sw.max()),
               n_wrong_ge=int((sw >= S_obs).sum()), n_wrong_ge_nom=int((sw >= S_nom).sum()))
    return res, sw


def load(name):
    d = pd.read_csv(os.path.join(TEAM, f'plate_good_{name}_primary.csv'))
    return d.date_jd.values - 2457000.0, d.magcal_magdep.values, d


if __name__ == '__main__':
    results = []
    for name in ['A', 'B']:
        t, m, d = load(name)
        for wname, wfun in WINDOWS[name].items():
            res, sw = canonical_check(t, m, name, wname, wfun, CFG[name])
            print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}))
            results.append(res)
    json.dump(results, open(os.path.join(OUT, 'plate_vec_primary.json'), 'w'), indent=1)
