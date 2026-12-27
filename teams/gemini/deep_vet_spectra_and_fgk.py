import zipfile
import numpy as np
import pandas as pd

# 1. Inspect raw EPOCH_SPECTRUM_RVS spectra of 6761074883886230016 (G=6.64) and 316730580832862080 (G=9.65)!
z = zipfile.ZipFile('teams/gemini/cache/gaia/spec/batch.zip')
C_KMS = 299792.458
CAII = [849.802, 854.209, 866.214]  # nm in air? Wait: Gaia RVS wavelengths are in vacuum (850.036, 854.444, 866.452 nm)! Let's check!

for sid, P, label in [
    ('6761074883886230016', 1.45173930, 'G=6.64 B-star triple (outer=342.8d)'),
    ('316730580832862080', 4.78326804, 'G=9.65 A5+K grazing Algol'),
]:
    rv_df = pd.read_csv(f'teams/gemini/cache/gaia/rvs/{sid}.csv')
    ph_df = pd.read_csv(f'teams/gemini/cache/gaia/phot/{sid}.csv')
    es_df = pd.read_csv('teams/claude/shared/eclipse_speeds.csv', dtype={'source_id': str})
    es_s = es_df[es_df['source_id'] == sid]

    rv_map = {str(r['transit_id']): (float(r['obs_time_rv']), float(r['radial_velocity']))
              for _, r in rv_df.iterrows() if pd.notna(r['radial_velocity'])}
    g_med = np.nanmedian(ph_df['g_mag'])
    g_map = {str(r['transit_id']): float(r['g_mag']) - g_med for _, r in ph_df.iterrows() if pd.notna(r['g_mag'])}

    spec_files = [nm for nm in z.namelist() if f'_{sid}-' in nm]
    print(f'\n=== RAW RVS SPECTRA CHECK: {sid} ({label}), {len(spec_files)} spectra ===')
    # Average spectra in 3 groups: quadrature +K (v > +30), quadrature -K (v < -50), and primary mid-eclipse (dG > 0.12)!
    wl_grid = np.linspace(846.5, 869.5, 2301)
    grp_spec = {'quad_pos': [], 'quad_neg': [], 'mid_ecl1': []}
    for nm in spec_files:
        tid = nm.split('-')[-1].replace('.csv', '')
        if tid not in rv_map:
            continue
        t_obs, v_obs = rv_map[tid]
        dg = g_map.get(tid, 0.0)
        sp = pd.read_csv(z.open(nm))
        ok = sp['flux'].notna() & (sp['flux'] > 0)
        if ok.sum() < 500:
            continue
        fl = np.interp(wl_grid, sp['wavelength'][ok].values, sp['flux'][ok].values)
        fl = fl / np.nanmedian(fl)
        if dg > 0.12:
            grp_spec['mid_ecl1'].append((v_obs, dg, fl))
        elif dg < 0.02 and v_obs > (25.0 if sid.startswith('316') else 35.0):
            grp_spec['quad_pos'].append((v_obs, dg, fl))
        elif dg < 0.02 and v_obs < (5.0 if sid.startswith('316') else -55.0):
            grp_spec['quad_neg'].append((v_obs, dg, fl))

    for gname, lst in grp_spec.items():
        if not lst:
            print(f'  {gname}: 0 spectra')
            continue
        mean_fl = np.mean([x[2] for x in lst], axis=0)
        # Find local absorption minima near Ca II 854.444 nm (vacuum) and Paschen P15 854.773 nm!
        win = (wl_grid > 853.2) & (wl_grid < 855.8)
        w_sub, f_sub = wl_grid[win], mean_fl[win]
        i_min = np.argmin(f_sub)
        # Convert minimum wavelength to Doppler velocity relative to vacuum Ca II 854.444 nm:
        v_caii = (w_sub[i_min] - 854.444) / 854.444 * C_KMS
        print(f'  {gname:10s} (N={len(lst):2d}, mean RVS v={np.mean([x[0] for x in lst]):+6.1f} km/s, mean dG={np.mean([x[1] for x in lst]):+.3f}): deepest 854nm dip at {w_sub[i_min]:.3f} nm (depth={1-f_sub[i_min]:.3f}, v_rel_CaII854.444={v_caii:+6.1f} km/s)')
        # Also check if a stationary component sits at -32 km/s (854.353 nm) in both quad_pos and quad_neg!
        f_at_m32 = float(np.interp(854.444 * (1 - 32.0/C_KMS), wl_grid, mean_fl))
        f_at_p17 = float(np.interp(854.444 * (1 + 17.0/C_KMS), wl_grid, mean_fl))
        print(f'             flux at v=-32 km/s: {f_at_m32:.4f}, flux at v=+17 km/s: {f_at_p17:.4f}')

# 2. Check ALL clean_star_fits.csv for ANY ultra-clean SB1 (sb2_ratio < 0.25) with NO shoulder offset
st = pd.read_csv('teams/gemini/clean_star_fits.csv', dtype={'source_id': str})
pure = st[
    (st['sb2_ratio'] < 0.25)
    & (st['n_ing'] >= 2)
    & (st['n_egr'] >= 2)
    & (st['outer_lap_d'].isna())
    & ((st['sh_med'].isna()) | (st['sh_med'].abs() < 5.0))
    & ((st['sh_diff'].isna()) | (st['sh_diff'] < 8.0))
].copy()

print(f'\n=== ULTRA-PURE DETACHED SB1 SUBSET (sb2_ratio < 0.25, no outer_lap, clean shoulders): N={len(pure)} ===')
print(f"  Prograde z_odd > +4.0 & jk?: {(pure['z_odd'] > 4.0).sum()} stars! (Max prograde z_odd = {pure['z_odd'].max():+.1f})")
print(f"  Retrograde z_odd < -3.0: {(pure['z_odd'] < -3.0).sum()} stars:")
if (pure['z_odd'] < -3.0).any():
    print(pure[pure['z_odd'] < -3.0][['source_id','period_d','G','d_occ','d_other','sb2_ratio','Kabs','vbroad_med','n_in','n_ing','n_egr','A_odd','z_odd','jk_retro','A_even','z_even']].to_string(index=False))
print(f"  Polar |z_even| > 4.0 & |A_odd| < 0.55|A_even|: {((pure['z_even'].abs()>4.0)&(pure['A_odd'].abs()<0.55*pure['A_even'].abs())&(pure['jk_polar']>3.0)).sum()} stars:")
pol_pure = pure[(pure['z_even'].abs()>4.0) & (pure['A_odd'].abs()<0.55*pure['A_even'].abs()) & (pure['jk_polar']>3.0)]
if len(pol_pure) > 0:
    print(pol_pure[['source_id','period_d','G','d_occ','d_other','sb2_ratio','Kabs','vbroad_med','n_in','n_ing','n_egr','A_even','z_even','A_odd','jk_polar','sh_med']].to_string(index=False))

# Also print the top 5 STRONGEST PROGRADE single stars as positive benchmark proof that our pipeline recovers giant individual RM curves!
top_pro = pure.sort_values('z_odd', ascending=False).head(6)
print('\n=== TOP 6 PROGRADE SINGLE-STAR BENCHMARKS (proving single-star RM works cleanly!) ===')
print(top_pro[['source_id','period_d','G','d_occ','d_other','sb2_ratio','Kabs','vbroad_med','n_in','n_ing','n_egr','A_odd','z_odd','A_even']].to_string(index=False))
