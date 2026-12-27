import pandas as pd
import numpy as np

es = pd.read_csv('teams/claude/shared/eclipse_speeds.csv', dtype={'source_id': str})
nss = pd.read_csv('teams/gemini/cache/gaia/cands_nss.csv', dtype={'source_id': str})

for sid, P, label in [
    ('6761074883886230016', 1.45173930, 'G=6.64 P=1.4517d outer=342.8d'),
    ('316730580832862080', 4.78326804, 'G=9.65 P=4.7833d A5+K'),
    ('5845606178173190272', 2.12370623, 'G=7.80 P=2.1237d'),
]:
    rv = pd.read_csv(f'teams/gemini/cache/gaia/rvs/{sid}.csv')
    ph = pd.read_csv(f'teams/gemini/cache/gaia/phot/{sid}.csv')
    print(f'\n==================== {sid} ({label}) ====================')
    if sid == '6761074883886230016':
        print('RV cols:', list(rv.columns))
        print('Phot cols:', list(ph.columns))

    g_col = 'g_transit_mag' if 'g_transit_mag' in ph.columns else ('g_mag' if 'g_mag' in ph.columns else 'g_flux')
    g_med = np.nanmedian(ph[g_col])
    ph_map = dict(zip(ph['transit_id'].astype(str), ph[g_col]))
    bp_col = 'bp_mag' if 'bp_mag' in ph.columns else ('bp_flux' if 'bp_flux' in ph.columns else None)
    rp_col = 'rp_mag' if 'rp_mag' in ph.columns else ('rp_flux' if 'rp_flux' in ph.columns else None)

    rv_ok = rv[rv['radial_velocity'].notna() & (rv['rv_validity_flag'].astype(str).str.lower() == 'true')].sort_values('obs_time_rv').copy()
    print(f'Total valid RVs: {len(rv_ok)}, span: {rv_ok.obs_time_rv.min():.1f} to {rv_ok.obs_time_rv.max():.1f}, median {g_col}={g_med:.4f}')

    # Fit full orbital curve + linear/outer trend on out-of-eclipse points!
    es_s = es[es['source_id'] == sid]
    in_times = set(np.round(es_s['time_d'].values, 3))
    rv_ok['in_es'] = [any(abs(t - ti) < 0.002 for ti in in_times) for t in rv_ok['obs_time_rv']]
    out_rv = rv_ok[~rv_ok['in_es']]
    print(f'Out-of-eclipse valid RVs: {len(out_rv)}')

    # Check if outer orbit (e.g. 342.78d for 6761074883886230016) shifts systemic velocity!
    t_out = out_rv['obs_time_rv'].values
    v_out = out_rv['radial_velocity'].values
    e_out = out_rv['radial_velocity_error'].values
    phi_out = (t_out / P) % 1.0
    X_base = np.c_[np.ones_like(t_out), np.sin(2*np.pi*phi_out), np.cos(2*np.pi*phi_out)]
    b_base = np.linalg.lstsq(X_base / e_out[:, None], v_out / e_out, rcond=None)[0]
    res_out = v_out - X_base @ b_base
    print(f'Out-of-eclipse 1-harm fit: gamma={b_base[0]:+.2f} K={np.hypot(b_base[1],b_base[2]):.2f} km/s, out RMS={np.std(res_out):.2f} km/s')

    if sid == '6761074883886230016':
        P3 = 342.7827
        X3 = np.c_[X_base, np.sin(2*np.pi*t_out/P3), np.cos(2*np.pi*t_out/P3)]
        b3 = np.linalg.lstsq(X3 / e_out[:, None], v_out / e_out, rcond=None)[0]
        res3 = v_out - X3 @ b3
        print(f'With 342.8d outer wave on out-of-eclipse RVs: K_outer={np.hypot(b3[3],b3[4]):.2f} km/s, out RMS={np.std(res3):.2f} km/s!')

    print('Visit-by-visit in eclipse_speeds (with exact simultaneous Gaia G dimming!):')
    for _, r in es_s.sort_values(['eclipse', 'x']).iterrows():
        idx = (rv['obs_time_rv'] - r['time_d']).abs().idxmin()
        rr = rv.loc[idx]
        tid = str(rr['transit_id'])
        gv = ph_map.get(tid, np.nan)
        dg = (gv - g_med) if 'mag' in g_col else (-2.5 * np.log10(gv / g_med) if gv > 0 else np.nan)
        if abs(r['x']) < 1.3:
            print(f"  ecl={int(r.eclipse)} cov={int(r.covered)} x={r.x:+6.3f} t={r.time_d:8.2f} dv={r.leftover_kms:+7.2f}+-{r.error_kms:4.2f} rv_raw={rr.radial_velocity:+7.2f} dG={dg:+6.3f}mag vb={r.vbroad_kms:5.1f}")
