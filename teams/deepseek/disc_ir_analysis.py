"""Infrared fades of the two dark-disc stars: WISE/NEOWISE visits on the lap.

Rule: teams/deepseek/rule_discs_infrared.md (sha256 1577d2...), written before
the target data were downloaded.

Inputs : teams/deepseek/cache/disc_ir/{A,B}_{table}.csv
Outputs: teams/deepseek/disc_ir_exposures.csv   (kept exposures, long format)
         teams/deepseek/disc_ir_visits.csv      (per visit and band)
         teams/deepseek/disc_ir_summary.csv     (depths and counts)
         teams/deepseek/disc_ir_summary.txt     (human-readable log)
"""
import glob
import os

import numpy as np
import pandas as pd

OUT = 'teams/deepseek/cache/disc_ir'
TEAM = 'teams/deepseek'

TARGETS = {
    'A': dict(name='TIC 135917659', ra=150.6917, dec=-52.3028,
              T0=533.39, P=583.64,
              narrow=(-0.025, 0.025), wide=None, base=('abs>0.05',),
              opposite=(0.45, 0.55)),
    'B': dict(name='Gaia DR4 427087807010098048', ra=9.4907176, dec=60.3732012,
              T0=619.90, P=240.452,
              narrow=(-0.017, 0.017), wide=(0.12, 0.46), base=('wide_excluded',),
              opposite=(0.45, 0.55)),
}

TABLES = {
    'neowiser_p1bs_psd': 'NEOWISE',
    'allsky_4band_p1bs_psd': 'WISE4',
    'allsky_3band_p1bs_psd': 'WISE3',
    'allsky_2band_p1bs_psd': 'WISE2',
}
# allsky tables are 2010/2011 WISE single exposures; neowiser is 2013-2024


def phiq(s, i):
    return s.fillna('').str[i]


def load_target(key):
    rows = []
    for tab, tag in TABLES.items():
        fn = os.path.join(OUT, f'{key}_{tab}.csv')
        if not os.path.exists(fn):
            continue
        d = pd.read_csv(fn, dtype=str)
        if len(d) == 0:
            continue
        d['table'] = tag
        d['table_name'] = tab
        rows.append(d)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def band_long(d, key):
    """Long format: one row per exposure and band, with all quality flags."""
    out = []
    for b, w in (('W1', '1'), ('W2', '2')):
        x = pd.DataFrame({
            'target': key, 'band': b, 'table': d['table'], 'table_name': d['table_name'],
            'mjd': pd.to_numeric(d['mjd'], errors='coerce'),
            'mag': pd.to_numeric(d.get(f'w{w}mpro'), errors='coerce'),
            'mag_err': pd.to_numeric(d.get(f'w{w}sigmpro'), errors='coerce'),
            'snr': pd.to_numeric(d.get(f'w{w}snr'), errors='coerce'),
            'rchi2': pd.to_numeric(d.get(f'w{w}rchi2'), errors='coerce'),
            'ph': phiq(d['ph_qual'], int(w) - 1),
            'cc': phiq(d['cc_flags'], int(w) - 1),
            'moon': phiq(d['moon_masked'], int(w) - 1),
            'sat': pd.to_numeric(d.get(f'w{w}sat'), errors='coerce'),
            'nb': pd.to_numeric(d['nb'], errors='coerce'),
            'na': pd.to_numeric(d['na'], errors='coerce'),
            'qual_frame': pd.to_numeric(d['qual_frame'], errors='coerce'),
            'qi_fact': pd.to_numeric(d['qi_fact'], errors='coerce'),
            'saa_sep': pd.to_numeric(d['saa_sep'], errors='coerce'),
            'sso_flg': pd.to_numeric(d['sso_flg'], errors='coerce'),
            'frtr': phiq(d.get(f'w{w}frtr'), 0) if f'w{w}frtr' in d.columns else '',
            'ra': pd.to_numeric(d['ra'], errors='coerce'),
            'dec': pd.to_numeric(d['dec'], errors='coerce'),
            'scan_id': d['scan_id'].astype(str),
            'frame_num': d['frame_num'].astype(str),
            'src': d['src'].astype(str),
        })
        out.append(x)
    return pd.concat(out, ignore_index=True)


def quality_table(x, cc='primary'):
    ok = np.isfinite(x.mag) & np.isfinite(x.mag_err) & (x.mag_err > 0) & np.isfinite(x.mjd)
    ok &= x.ph.isin(['A', 'B'])
    if cc == 'primary':
        ok &= x.cc == '0'
    elif cc == 'lower_ok':
        # post-hoc robustness: keep lower-case (real but possibly contaminated)
        ok &= np.array([c != c.upper() for c in x.cc])  # has lowercase
    ok &= x.sat == 0
    ok &= x.moon == '0'
    ok &= (x.qual_frame > 0) & (x.qi_fact > 0) & (x.saa_sep > 0)
    ok &= x.sso_flg == 0
    return ok


def add_phase(v, key):
    t = TARGETS[key]
    phase = ((v['btjd'] - t['T0']) / t['P']) % 1.0
    v['phase'] = phase
    v['phase_signed'] = np.where(phase > 0.5, phase - 1.0, phase)
    v['cycle'] = (v['btjd'] - t['T0']) / t['P']
    return v


def classify(v, key):
    t = TARGETS[key]
    p = v['phase']
    lo, hi = t['narrow']
    v['in_narrow'] = (p >= lo % 1.0) & (p <= hi % 1.0) if lo < 0 else (p >= lo) & (p <= hi)
    # for A narrow is |phase|<=0.025 -> phase <=0.025 or >=0.975
    if key == 'A':
        v['in_narrow'] = (p <= 0.025) | (p >= 0.975)
        v['in_wide'] = False
    else:
        v['in_narrow'] = (p <= 0.017) | (p >= 0.983)
        v['in_wide'] = (p >= 0.12) & (p < 0.46)
    v['in_opposite'] = (p >= t['opposite'][0]) & (p < t['opposite'][1])
    return v


def make_visits(x, key, gap=0.5):
    """Visits: split the union of kept exposures when consecutive times differ > gap days."""
    x = x.sort_values('mjd').reset_index(drop=True)
    gaps = np.diff(x['mjd'].values)
    newvisit = np.r_[True, gaps > gap]
    x['visit'] = np.cumsum(newvisit) - 1
    x['btjd'] = x['mjd'] - 56999.5
    return x


def visit_stats(x, key):
    recs = []
    for (vis, b), g in x.groupby(['visit', 'band']):
        m = g.mag.values
        e = g.mag_err.values
        w = 1.0 / e ** 2
        wm = np.sum(w * m) / np.sum(w)
        wm_err = 1.0 / np.sqrt(np.sum(w))
        n = len(g)
        scat = np.std(m, ddof=1) if n > 1 else np.nan
        recs.append(dict(
            target=key, visit=int(vis), band=b, n=n,
            mjd_wmean=np.sum(w * g.mjd.values) / np.sum(w),
            btjd=np.sum(w * g.btjd.values) / np.sum(w),
            btjd_min=g.btjd.min(), btjd_max=g.btjd.max(),
            mag_wmean=wm, err_formal=wm_err,
            mag_unweighted=float(np.mean(m)), mag_median=float(np.median(m)),
            scatter=scat, err_visit=max(wm_err, scat / np.sqrt(n)) if n > 1 else wm_err,
            tables=','.join(sorted(g.table.unique())),
            n_tables=g.table.nunique(),
            n_lowcc=int((g.cc != '0').sum()),
            nb_max=int(np.nanmax(g.nb.values)) if np.isfinite(g.nb.values).any() else 0,
        ))
    v = pd.DataFrame(recs)
    v = add_phase(v, key)
    v = classify(v, key)
    return v


def wmean(m, e):
    w = 1.0 / np.asarray(e) ** 2
    return float(np.sum(w * np.asarray(m)) / np.sum(w)), float(1.0 / np.sqrt(np.sum(w)))


def depth(v, mask_in, name, band, verbose=True, errcol='err_eff'):
    g = v[v.band == band]
    base = g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite)]
    inn = g[mask_in(g)]
    if len(inn) == 0 or len(base) == 0:
        return dict(target=g.target.iloc[0] if len(g) else '', band=band, window=name,
                    n_in=len(inn), n_base=len(base), dmag=np.nan, e_dmag=np.nan,
                    depth_flux=np.nan, depth_flux_err=np.nan)
    mb, eb = wmean(base.mag_wmean.values, base[errcol].values)
    mi, ei = wmean(inn.mag_wmean.values, inn[errcol].values)
    dm = mi - mb
    ed = np.sqrt(eb ** 2 + ei ** 2)
    f = 1.0 - 10.0 ** (-0.4 * dm)
    # propagation of error on flux depth
    ef = abs(10.0 ** (-0.4 * dm) * 0.4 * np.log(10) * ed)
    return dict(target=g.target.iloc[0], band=band, window=name, n_in=int(len(inn)),
                n_base=int(len(base)), dmag=dm, e_dmag=ed,
                depth_flux=f, depth_flux_err=ef)


def main():
    allx, allv = [], []
    for key in TARGETS:
        d = load_target(key)
        print(key, 'rows', len(d), d.table.value_counts().to_dict())
        x = band_long(d, key)
        x['keep_primary'] = quality_table(x, 'primary')
        x['keep_Aonly'] = quality_table(x, 'primary') & (x.ph == 'A')
        x['keep_lower_ok'] = quality_table(x, 'primary') | (quality_table(x, 'lower_ok') & np.array([c != c.upper() for c in x.cc]))
        # stricter: also no moon/sso/qual checks for lower-case variant
        x['keep_lower_ok'] &= (x.sat == 0) & (x.moon == '0') & (x.qual_frame > 0) & (x.qi_fact > 0) & (x.saa_sep > 0) & (x.sso_flg == 0) & np.isfinite(x.mag) & np.isfinite(x.mag_err)
        allx.append(x)

    xall = pd.concat(allx, ignore_index=True)
    xall.to_csv(os.path.join(TEAM, 'disc_ir_exposures_all.csv'), index=False)
    x = xall[xall.keep_primary].copy()
    print('kept exposures primary:', len(x), x.groupby(['target', 'band']).size().to_dict())
    x.to_csv(os.path.join(TEAM, 'disc_ir_exposures.csv'), index=False)

    for key in TARGETS:
        xk = x[x.target == key].copy()
        xk = make_visits(xk, key)
        v = visit_stats(xk, key)
        # s_sys per band: robust scatter of out-of-fade visit means (baseline)
        for b in ('W1', 'W2'):
            g = v[v.band == b]
            base = g[(~g.in_narrow) & (~g.in_wide) & (~g.in_opposite)]
            vals = base.mag_wmean.values
            if len(vals) >= 3:
                s_sys = 1.4826 * np.median(np.abs(vals - np.median(vals)))
            elif len(vals) >= 2:
                s_sys = float(np.std(vals, ddof=1))
            else:
                s_sys = 0.0
            v.loc[v.band == b, 's_sys'] = s_sys
            v.loc[v.band == b, 'err_eff'] = np.sqrt(v.loc[v.band == b, 'err_visit'] ** 2 + s_sys ** 2)
            print(key, b, 'visits', len(g), 'base', len(base), 's_sys', round(float(s_sys), 4))
        allv.append(v)

    v = pd.concat(allv, ignore_index=True)
    v.to_csv(os.path.join(TEAM, 'disc_ir_visits.csv'), index=False)

    lines = []
    summ = []
    for key in TARGETS:
        g = v[v.target == key]
        t = TARGETS[key]
        lines.append('=' * 70)
        lines.append(f'{key}: {t["name"]}  T0={t["T0"]} P={t["P"]}')
        for b in ('W1', 'W2'):
            gb = g[g.band == b].sort_values('phase')
            lines.append(f'--- {b}: {len(gb)} visits, phase range {gb.phase.min():.3f}..{gb.phase.max():.3f}')
            lines.append('  in_narrow visits: %d  (ids %s)' % (gb.in_narrow.sum(), list(gb[gb.in_narrow]['visit'])))
            if 'in_wide' in gb and gb.in_wide.any():
                lines.append('  in_wide visits: %d (ids %s)' % (gb.in_wide.sum(), list(gb[gb.in_wide]['visit'])))
            lines.append('  in_opposite visits: %d' % gb.in_opposite.sum())
            # nearest to phase 0
            idx = np.argmin(np.abs(gb.phase.values - np.round(gb.phase.values)))
            idx = gb.index.get_loc(gb.index[np.argmin(np.minimum(gb.phase.values, 1 - gb.phase.values))])
            near = gb.iloc[idx]
            dphase = min(near.phase, 1 - near.phase)
            lines.append('  nearest to fade centre: visit %d phase %.4f (%.1f d from centre), mag %.4f +- %.4f (n=%d, %s)' % (
                near.visit, near.phase, dphase * t['P'], near.mag_wmean, near.err_eff, near.n, near.tables))
            lines.append(pd.DataFrame(gb[['visit', 'btjd_min', 'n', 'mag_wmean', 'err_visit', 'err_eff',
                                          'phase', 'in_narrow', 'in_wide', 'in_opposite', 'tables', 'n_lowcc']]).to_string(index=False))
            windows = [('narrow', lambda z: z.in_narrow)]
            if 'in_wide' in gb and gb.in_wide.any():
                windows.append(('wide', lambda z: z.in_wide))
            windows.append(('opposite', lambda z: z.in_opposite))
            for wname, fn in windows:
                for errcol in ('err_eff', 'err_visit'):
                    r = depth(gb, fn, wname, b, errcol=errcol)
                    r['errcol'] = errcol
                    summ.append(r)
                    lines.append('  DEPTH %s %s [%s]: n_in=%d n_base=%d dmag=%+.4f +- %.4f  flux_depth=%+.4f +- %.4f' % (
                        b, wname, errcol, r['n_in'], r['n_base'], r['dmag'], r['e_dmag'], r['depth_flux'], r['depth_flux_err']))
            # baseline stats
            base = gb[(~gb.in_narrow) & (~gb.in_wide) & (~gb.in_opposite)]
            lines.append('  baseline: n=%d weighted mean %.4f; scatter(MAD) %.4f; median e_visit %.4f' % (
                len(base), wmean(base.mag_wmean.values, base.err_eff.values)[0], gb.s_sys.iloc[0], np.median(gb.err_visit)))
            lines.append('')

    summ = pd.DataFrame(summ)
    summ.to_csv(os.path.join(TEAM, 'disc_ir_summary.csv'), index=False)
    txt = '\n'.join(lines)
    open(os.path.join(TEAM, 'disc_ir_summary.txt'), 'w', encoding='utf-8').write(txt + '\n')
    print(txt)


if __name__ == '__main__':
    main()
