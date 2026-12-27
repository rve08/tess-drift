import zipfile
import pandas as pd
import numpy as np

es = pd.read_csv('teams/claude/shared/eclipse_speeds.csv', dtype={'source_id': str})

CAND6 = [
    ('6243197244960789888', 'G=12.01 P=2.9493d Algol-like retro/polar?'),
    ('3737730061399511936', 'G=12.08 P=2.8880d B2+A polar +18.7 km/s'),
    ('4054252452283369984', 'G=11.35 P=2.1926d B5+A polar -19.9 km/s'),
    ('2169847886307673472', 'G=12.06 P=4.6764d d1=1.25mag RUWE=2.18'),
    ('3200137083794043264', 'G=12.72 P=2.8064d SB1 e=0.07 polar +19.0 km/s'),
    ('2029662352793694208', 'G=12.20 P=2.8323d polar -22.3 km/s'),
]

for sid, label in CAND6:
    rv = pd.read_csv(f'teams/gemini/cache/gaia/rvs/{sid}.csv')
    ph = pd.read_csv(f'teams/gemini/cache/gaia/phot/{sid}.csv')
    es_s = es[es['source_id'] == sid].copy()
    P = float(es_s['period_d'].iloc[0])

    g_med = np.nanmedian(ph['g_mag'])
    ph_g = dict(zip(ph['transit_id'].astype(str), ph['g_mag']))
    ph_bp = dict(zip(ph['transit_id'].astype(str), ph['bp_mag']))
    ph_rp = dict(zip(ph['transit_id'].astype(str), ph['rp_mag']))
    bprp_med = np.nanmedian(ph['bp_mag'] - ph['rp_mag'])

    rv_ok = rv[rv['radial_velocity'].notna() & (rv['rv_validity_flag'].astype(str).str.lower() == 'true')].sort_values('obs_time_rv').copy()
    in_times = set(np.round(es_s['time_d'].values, 3))
    rv_ok['in_es'] = [any(abs(t - ti) < 0.002 for ti in in_times) for t in rv_ok['obs_time_rv']]
    out_rv = rv_ok[~rv_ok['in_es']]
    t_out, v_out, e_out = out_rv['obs_time_rv'].values, out_rv['radial_velocity'].values, out_rv['radial_velocity_error'].values
    phi_out = (t_out / P) % 1.0
    # Check out-of-eclipse linear RV drift (third body!) as well!
    X1 = np.c_[np.ones_like(t_out), np.sin(2*np.pi*phi_out), np.cos(2*np.pi*phi_out), (t_out - 2600)/1000.0]
    b1 = np.linalg.lstsq(X1 / e_out[:, None], v_out / e_out, rcond=None)[0]
    r1 = v_out - X1 @ b1

    print(f'\n==================== {sid} ({label}) ====================')
    print(f'Valid RVs: {len(rv_ok)} (out={len(out_rv)}), out-of-ecl slope={b1[3]:+.2f} km/s/1000d, out RMS={np.std(r1):.2f} km/s, med G={g_med:.3f}, med BP-RP={bprp_med:.3f}')
    for _, r in es_s.sort_values(['eclipse', 'x']).iterrows():
        idx = (rv['obs_time_rv'] - r['time_d']).abs().idxmin()
        rr = rv.loc[idx]
        tid = str(rr['transit_id'])
        gv = ph_g.get(tid, np.nan)
        dg = gv - g_med
        dc = (ph_bp.get(tid, np.nan) - ph_rp.get(tid, np.nan)) - bprp_med
        sb2_f = rr.get('rv_assumed_sb2', False)
        if abs(r['x']) < 1.35:
            print(f"  ecl={int(r.eclipse)} cov={int(r.covered)} x={r.x:+6.3f} t={r.time_d:8.2f} dv={r.leftover_kms:+7.2f}+-{r.error_kms:4.2f} rv={rr.radial_velocity:+7.2f} dG={dg:+6.3f} dCol={dc:+6.3f} vb={r.vbroad_kms:5.1f} sb2={sb2_f}")

# Also inspect EPOCH_SPECTRUM_RVS zip contents for the 3 bright stars!
zp_path = 'teams/gemini/cache/gaia/spec/batch.zip'
import os
if os.path.exists(zp_path):
    z = zipfile.ZipFile(zp_path)
    print('\n=== EPOCH_SPECTRUM_RVS zip files ===')
    print(z.namelist()[:10])
    # Read first few lines of 6761074883886230016 spectrum CSV!
    for nm in z.namelist():
        if '6761074883886230016' in nm:
            df_sp = pd.read_csv(z.open(nm), nrows=5)
            print(nm, 'cols:', list(df_sp.columns), 'nrows preview:', len(df_sp))
