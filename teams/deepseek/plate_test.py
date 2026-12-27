"""DASCH old-plate fade test, following rule_old_plates.md exactly.

A: P0=583.5 +- 0.7 d, T0=533.39, narrow |phase|<=0.0231.
B: P0=240.44 +- 0.15 d, T0=619.90, narrow |phase|<=0.0146, wide 0.12<=phase<0.46.
"""
import json
import os

import numpy as np
import pandas as pd

TEAM = 'teams/deepseek'
OUT = os.path.join(TEAM, 'cache/old_plates')
RNG = np.random.default_rng(20261225)

CFG = {
    'A': dict(P0=583.5, dP=0.7, step=0.01, T0=533.39),
    'B': dict(P0=240.44, dP=0.15, step=0.01, T0=619.90),
}
WINDOWS = {
    'A': {'narrow': lambda ph: (ph <= 0.0231) | (ph >= 1 - 0.0231)},
    'B': {'narrow': lambda ph: (ph <= 0.0146) | (ph >= 1 - 0.0146),
          'wide': lambda ph: (ph >= 0.12) & (ph < 0.46)},
}


def phase(t, P, T0):
    return ((t - T0) / P) % 1.0


def stat(t, m, P, T0, wfun):
    ph = phase(t, P, T0)
    sel = wfun(ph)
    n_in = int(sel.sum())
    n_out = len(t) - n_in
    if n_in < 3 or n_out < 10:
        return np.nan, np.nan, n_in, n_out
    mi = m[sel].mean()
    mo = m[~sel].mean()
    so = m[~sel].std(ddof=1)
    S = (mi - mo) / (so * np.sqrt(1.0 / n_in + 1.0 / n_out))
    return S, mi - mo, n_in, n_out


def scan(t, m, Pw, T0, wfun, cfg):
    grid = np.arange(-cfg['dP'], cfg['dP'] + 1e-9, cfg['step'])
    vals = np.array([stat(t, m, Pw + d, T0, wfun)[0] for d in grid])
    if not np.isfinite(vals).any():
        return -1e9, 0.0, vals
    k = np.nanargmax(vals)
    return vals[k], grid[k], vals


def run(name, wins, nwrong=1000):
    d = pd.read_csv(os.path.join(TEAM, 'plate_good_' + name + '_primary.csv'))
    t = d.date_jd.values - 2457000.0   # BTJD
    m = d.magcal_magdep.values
    out = {}
    for wname, wfun in wins.items():
        cfg = CFG[name]
        P0 = cfg['P0']
        S_obs, dP_best, gridvals = scan(t, m, P0, cfg['T0'], wfun, cfg)
        S0, D0, ni0, no0 = stat(t, m, P0, cfg['T0'], wfun)
        Sb, Db, nib, nob = stat(t, m, P0 + dP_best, cfg['T0'], wfun)
        # wrong laps
        sw = []
        while len(sw) < nwrong:
            Pw = RNG.uniform(0.6 * P0, 1.4 * P0)
            if abs(Pw - P0) < 3 * cfg['dP']:
                continue
            s, db, _ = scan(t, m, Pw, cfg['T0'], wfun, cfg)
            sw.append((s, db, Pw))
        sw = np.array(sw)
        p = (1 + (sw[:, 0] >= S_obs).sum()) / (1 + nwrong)
        res = dict(target=name, window=wname, n_good=len(t), S_obs=S_obs, dP_best=dP_best,
                   P_best=P0 + dP_best, depth_best=Db, n_in_best=nib,
                   S_nominal=S0, depth_nominal=D0, n_in_nominal=ni0,
                   p_value=p, wrong_S_median=float(np.median(sw[:, 0])),
                   wrong_S_p95=float(np.percentile(sw[:, 0], 95)),
                   wrong_S_max=float(sw[:, 0].max()),
                   n_wrong_ge=int((sw[:, 0] >= S_obs).sum()))
        out[wname] = res
        print('=' * 80)
        print(name, wname, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}))
        print('  S(P) profile: max at dP=%.2f, S=%.2f ; at dP=0 S=%.2f depth=%.3f (n_in=%d)' % (
            dP_best, S_obs, S0, D0, ni0))
        print('  best dP depth %.3f mag, n_in=%d, S=%.2f' % (Db, nib, Sb))
        idx = np.argsort(-gridvals)[:9]
        print('  top grid:', [(round(float(np.arange(-cfg["dP"], cfg["dP"] + 1e-9, cfg["step"])[i]), 2),
                                round(float(gridvals[i]), 2)) for i in idx])
        # phase histogram at nominal
        ph = phase(t, P0, cfg['T0'])
        print('  phase histogram (10 bins):', np.histogram(ph, bins=np.linspace(0, 1, 11))[0].tolist())
        print('  wrong-lap S: median %.2f p95 %.2f max %.2f; >= obs: %d' % (
            res['wrong_S_median'], res['wrong_S_p95'], res['wrong_S_max'], res['n_wrong_ge']))
        np.save(os.path.join(OUT, f'{name}_{wname}_wrong_S.npy'), sw[:, 0])
        out[wname]['wrong_laps'] = sw.tolist()
    with open(os.path.join(OUT, f'dasch_test_{name}.json'), 'w') as f:
        json.dump(out, f)
    return out


if __name__ == '__main__':
    run('A', WINDOWS['A'])
    run('B', WINDOWS['B'])
