"""Robustness variants, injections and high-statistics null for the old-plate test."""
import json
import os

import numpy as np
import pandas as pd

from plate_vec import CFG, WINDOWS, canonical_check

TEAM = 'teams/deepseek'
OUT = os.path.join(TEAM, 'cache/old_plates')


def load(name):
    d = pd.read_csv(os.path.join(TEAM, f'plate_good_{name}_primary.csv'))
    return d


def run_variants():
    import plate_analysis as PA
    rows = []
    for name in ['A', 'B']:
        d = PA.load(name + '_primary')
        t = d.date_jd.values - 2457000.0
        m = d.magcal_magdep.values
        det = np.isfinite(m) & np.isfinite(d.date_jd.values) & np.isfinite(d.magcal_local_rms.values)
        aok = (d.aflags.fillna(0).astype('int64').values & PA.BAD_AFLAGS) == 0
        base = det & aok & (d.reject_flag.values == 0) & (d.magcal_local_rms.values <= 0.5) & (d.magcal_local_rms.values > 0)
        med = np.median(m[base])
        mad = 1.4826 * np.median(np.abs(m[base] - med))
        variants = {
            'primary': base,
            'clip5MAD': base & (np.abs(m - med) <= 5 * mad),
            'no_reject_cut': det & aok & (d.magcal_local_rms.values <= 0.5) & (d.magcal_local_rms.values > 0),
            'rms<=0.3': base & (d.magcal_local_rms.values <= 0.3),
            'no_outlier_brighter': base & (m >= med - 1.5),
            'time_acc<0.01': base & (d.time_accuracy_days.values < 0.01),
        }
        if name == 'A':
            variants['aflags==0'] = base & (d.aflags.values == 0)
        for vname, mask in variants.items():
            mm = m[mask]; tt = t[mask]
            print('####', name, vname, 'N', mask.sum(), flush=True)
            for wname, wfun in WINDOWS[name].items():
                res, sw = canonical_check(tt, mm, name, wname, wfun, CFG[name],
                                          nwrong=1000, seed=777 + len(rows), tag=vname)
                res['variant'] = vname
                rows.append(res)
                print(vname, name, wname, 'N', mask.sum(), 'Sobs %.2f dP %.2f D %.3f nin %d p %.3f' % (
                    res['S_obs'], res['dP_best'], res['D_best'], res['n_in_best'], res['p']), flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'plate_variants.csv'), index=False)
    return rows


def run_injections():
    rows = []
    for name in ['A', 'B']:
        d = load(name)
        t = d.date_jd.values - 2457000.0
        m = d.magcal_magdep.values
        cfg = CFG[name]
        ph = ((t - cfg['T0']) / cfg['P0']) % 1.0
        for wname, wfun in WINDOWS[name].items():
            sel = wfun(ph)
            for dep in [0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5]:
                mm = m.copy()
                mm[sel] += dep
                res, sw = canonical_check(t, mm, name, wname, wfun, cfg, nwrong=1000,
                                          seed=12345 + len(rows), tag=f'inj{dep}')
                res['injected_depth'] = dep
                rows.append(res)
                print('INJ', name, wname, 'depth', dep, 'Sobs %.2f dP %.2f D %.3f nin %d p %.3f' % (
                    res['S_obs'], res['dP_best'], res['D_best'], res['n_in_best'], res['p']), flush=True)
                np.save(os.path.join(OUT, f'inj_wrongS_{name}_{wname}_{dep}.npy'), sw)
    pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'plate_injections.csv'), index=False)
    return rows


def run_highstat():
    rows = []
    for name in ['A', 'B']:
        d = load(name)
        t = d.date_jd.values - 2457000.0
        m = d.magcal_magdep.values
        for wname, wfun in WINDOWS[name].items():
            res, sw = canonical_check(t, m, name, wname, wfun, CFG[name], nwrong=10000,
                                      seed=314159, tag='10000wrong')
            rows.append(res)
            print('HIGH', name, wname, 'p %.4f pnom %.4f wrongmax %.2f wrong99 %.2f nge %d' % (
                res['p'], res['p_nom'], res['wrong_max'], np.percentile(sw, 99), res['n_wrong_ge']), flush=True)
            np.save(os.path.join(OUT, f'primary_wrongS_{name}_{wname}_10000.npy'), sw)
    pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'plate_highstat.csv'), index=False)
    return rows


if __name__ == '__main__':
    import sys
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('variants', 'all'):
        run_variants()
    if what in ('inj', 'all'):
        run_injections()
    if what in ('high', 'all'):
        run_highstat()
