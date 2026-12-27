"""Robustness variants for the WISE/NEOWISE fade analysis (post-hoc checks).

Reads teams/deepseek/disc_ir_exposures_all.csv (all exposures with flags) and
follows the same visit definition and windows as disc_ir_analysis.py.
Outputs teams/deepseek/disc_ir_variants.csv and .txt
"""
import numpy as np
import pandas as pd

import disc_ir_analysis as A

TEAM = 'teams/deepseek'
xall = pd.read_csv(f'{TEAM}/disc_ir_exposures_all.csv')
for c in ['ph', 'cc', 'moon', 'frtr', 'scan_id', 'frame_num', 'src', 'target', 'band', 'table', 'table_name']:
    if c in xall.columns:
        xall[c] = xall[c].astype(str)


def variant_mask(v):
    if v == 'primary':
        return xall.keep_primary.astype(bool)
    if v == 'Aonly':
        return xall.keep_primary.astype(bool) & (xall.ph == 'A')
    if v == 'lowcc':
        return xall.keep_lower_ok.astype(bool)
    if v == 'lower_only':
        return xall.keep_lower_ok.astype(bool) & ~xall.keep_primary.astype(bool)
    if v == 'noqualcut':
        return (xall.ph.isin(['A', 'B']) & (xall.cc == '0') & (xall.sat == 0) &
                (xall.moon == '0') & (xall.sso_flg == 0) &
                np.isfinite(xall.mag) & np.isfinite(xall.mag_err) & (xall.mag_err > 0))
    raise ValueError(v)


def analyse(mask, key, wmode='weighted'):
    t = A.TARGETS[key]
    x = xall[mask & (xall.target == key)].copy()
    if len(x) == 0:
        return None
    x = A.make_visits(x, key)
    v = A.visit_stats(x, key)
    for b in ('W1', 'W2'):
        g = v[v.band == b]
        base = g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite)]
        vals = base.mag_wmean.values
        med = np.median(vals) if len(vals) else np.nan
        s_sys = 1.4826 * np.median(np.abs(vals - med)) if len(vals) >= 3 else (
            float(np.std(vals, ddof=1)) if len(vals) >= 2 else 0.0)
        v.loc[v.band == b, 's_sys'] = s_sys
        v.loc[v.band == b, 'err_eff'] = np.sqrt(v.loc[v.band == b, 'err_visit'] ** 2 + s_sys ** 2)
    out = {}
    for b in ('W1', 'W2'):
        g = v[v.band == b]
        base = g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite)]
        wins = [('narrow', g.in_narrow), ('opposite', g.in_opposite)]
        if g.in_wide.any():
            wins.append(('wide', g.in_wide))
        for wn, m in wins:
            inn = g[m]
            if len(inn) == 0 or len(base) == 0:
                out[(b, wn)] = (0, len(base), np.nan, np.nan)
                continue
            if wmode == 'weighted':
                mb, eb = A.wmean(base.mag_wmean.values, base.err_eff.values)
                mi, ei = A.wmean(inn.mag_wmean.values, inn.err_eff.values)
                sd = np.sqrt(eb ** 2 + ei ** 2)
            else:  # unweighted mean, error from baseline scatter
                mb = float(np.mean(base.mag_wmean.values)); mi = float(np.mean(inn.mag_wmean.values))
                sb = float(np.std(base.mag_wmean.values, ddof=1)) if len(base) > 1 else 0.0
                si = float(np.std(inn.mag_wmean.values, ddof=1)) if len(inn) > 1 else 0.0
                sd = np.sqrt(sb ** 2 / len(base) + si ** 2 / len(inn))
            out[(b, wn)] = (int(len(inn)), int(len(base)), mi - mb, sd)
    return v, out


rows = []
for var in ['primary', 'Aonly', 'noqualcut', 'lowcc', 'lower_only']:
    for key in ['A', 'B']:
        r = analyse(variant_mask(var), key)
        if r is None:
            continue
        v, out = r
        for (b, wn), (ni, nb, dm, sd) in out.items():
            rows.append(dict(variant=var, target=key, band=b, window=wn, n_in=ni, n_base=nb,
                             dmag=dm, e_dmag=sd,
                             depth_flux=(1 - 10 ** (-0.4 * dm)) if np.isfinite(dm) else np.nan,
                             e_flux=(10 ** (-0.4 * dm) * 0.4 * np.log(10) * sd) if np.isfinite(dm) else np.nan))
        print('===', var, key)
        for b in ('W1', 'W2'):
            g = v[v.band == b]
            print('  %s visits=%d in_narrow=%d in_wide=%d in_opp=%d  s_sys=%.4f' % (
                b, len(g), int(g.in_narrow.sum()), int(g.in_wide.sum()), int(g.in_opposite.sum()), g.s_sys.iloc[0]))
            for wn in (['narrow', 'wide', 'opposite'] if g.in_wide.any() else ['narrow', 'opposite']):
                rr = [q for q in rows if q['variant'] == var and q['target'] == key and q['band'] == b and q['window'] == wn][0]
                print('    %-9s n_in=%d n_base=%d dmag=%+.4f +- %.4f depth=%+.4f +- %.4f' % (
                    wn, rr['n_in'], rr['n_base'], rr['dmag'], rr['e_dmag'], rr['depth_flux'], rr['e_flux']))

# unweighted primary
for key in ['A', 'B']:
    r = analyse(variant_mask('primary'), key, wmode='unweighted')
    v, out = r
    for (b, wn), (ni, nb, dm, sd) in out.items():
        rows.append(dict(variant='primary_unweighted', target=key, band=b, window=wn, n_in=ni,
                         n_base=nb, dmag=dm, e_dmag=sd,
                         depth_flux=(1 - 10 ** (-0.4 * dm)) if np.isfinite(dm) else np.nan,
                         e_flux=(10 ** (-0.4 * dm) * 0.4 * np.log(10) * sd) if np.isfinite(dm) else np.nan))

df = pd.DataFrame(rows)
df.to_csv(f'{TEAM}/disc_ir_variants.csv', index=False)
print(df.to_string(index=False))
