import math
import numpy as np
import pandas as pd

def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2.0))

def binom_p_greater(k, n, p=0.5):
    if n == 0:
        return 1.0
    z = (k - 0.5 - n * p) / math.sqrt(n * p * (1.0 - p))
    return norm_sf(z)

df = pd.read_csv('teams/claude/shared/eclipse_speeds.csv')
Kabs = np.hypot(df['K_sin'], df['K_cos'])
df['Kabs'] = Kabs
df['d_ratio'] = df['depth2'].fillna(0.0) / df['depth1'].clip(lower=0.01)

clean_mask = (
    (df['valid'] == 1)
    & (df['scatter_kms'] < 8.0)
    & (df['error_kms'] < 8.0)
    & (df['Kabs'] > np.maximum(15.0, 4.0 * df['scatter_kms']))
    & (df['K_sin'].abs() > 2.0 * df['K_cos'].abs())
)
dc = df[clean_mask].copy()
print(f"Clean rows: {len(dc)} across {dc['source_id'].nunique()} unique stars")

NORM_ODD = 3.0 * math.sqrt(3.0) / 2.0  # so max(psi_odd) = 1.0 at u = -1/sqrt(3)

def fit_star_rm(sub, u_max=0.75, floor=1.5):
    ins = sub[(sub['covered'] == 1) & (sub['x'].abs() < u_max)]
    if len(ins) == 0:
        return None
    u = ins['x'].values / u_max
    y = ins['leftover_kms'].values
    s = np.sqrt(ins['error_kms'].values**2 + ins['scatter_kms'].values**2 + floor**2)
    w = 1.0 / (s**2)

    psi_odd = -u * np.maximum(0.0, 1.0 - u**2) * NORM_ODD
    psi_even = np.maximum(0.0, 1.0 - u**2)

    denom_odd = np.sum(w * psi_odd**2)
    if denom_odd <= 1e-9:
        return None
    A_odd = np.sum(w * psi_odd * y) / denom_odd
    se_odd = 1.0 / np.sqrt(denom_odd)
    dchi2_odd = (A_odd / se_odd)**2

    denom_even = np.sum(w * psi_even**2)
    A_even = np.sum(w * psi_even * y) / denom_even if denom_even > 1e-9 else 0.0
    se_even = 1.0 / np.sqrt(denom_even) if denom_even > 1e-9 else np.inf

    X = np.c_[psi_odd, psi_even]
    XtWX = (X * w[:, None]).T @ X
    if np.linalg.det(XtWX) > 1e-9:
        cov = np.linalg.inv(XtWX)
        beta = cov @ ((X * w[:, None]).T @ y)
        Aj_odd, Aj_even = beta[0], beta[1]
        sej_odd, sej_even = np.sqrt(cov[0, 0]), np.sqrt(cov[1, 1])
    else:
        Aj_odd, Aj_even, sej_odd, sej_even = A_odd, A_even, se_odd, se_even

    sh = sub[(sub['covered'] == 1) & (sub['x'].abs() >= 0.85) & (sub['x'].abs() <= 1.50)]
    sh_slope = np.nan
    if len(sh) >= 2 and (sh['x'] < 0).any() and (sh['x'] > 0).any():
        sh_slope = float(np.median(sh['leftover_kms'][sh['x'] > 0]) - np.median(sh['leftover_kms'][sh['x'] < 0]))

    front = sub[(sub['covered'] == 0) & (sub['x'].abs() < 1.1)]
    front_asym = np.nan
    if len(front) >= 2 and (front['x'] < 0).any() and (front['x'] > 0).any():
        front_asym = float(np.median(front['leftover_kms'][front['x'] < 0]) - np.median(front['leftover_kms'][front['x'] > 0]))

    jk_min_z_retro = np.nan
    jk_min_z_polar = np.nan
    if len(ins) >= 4:
        z_retros, z_polars = [], []
        for drop_i in range(len(ins)):
            m = np.arange(len(ins)) != drop_i
            d_o = np.sum(w[m] * psi_odd[m]**2)
            if d_o > 1e-9:
                ao = np.sum(w[m] * psi_odd[m] * y[m]) / d_o
                z_retros.append(-ao * np.sqrt(d_o))
            d_e = np.sum(w[m] * psi_even[m]**2)
            if d_e > 1e-9:
                ae = np.sum(w[m] * psi_even[m] * y[m]) / d_e
                z_polars.append(ae * np.sqrt(d_e))
        if len(z_retros) == len(ins):
            jk_min_z_retro = float(np.min(z_retros))
        if len(z_polars) == len(ins):
            zp = np.array(z_polars)
            if np.all(zp > 0):
                jk_min_z_polar = float(np.min(zp))
            elif np.all(zp < 0):
                jk_min_z_polar = float(np.min(-zp))
            else:
                jk_min_z_polar = 0.0

    r0 = ins.iloc[0]
    n_ing = int(((u > -0.98) & (u < -0.08)).sum())
    n_egr = int(((u > +0.08) & (u < +0.98)).sum())
    vb_out = sub['vbroad_kms'][sub['x'].abs() >= 0.75].dropna()
    vb_in = ins['vbroad_kms'].dropna()
    vb_med = float(np.nanmedian(sub['vbroad_kms'])) if sub['vbroad_kms'].notna().any() else np.nan
    vb_ratio_out_in = float(np.median(vb_out) / max(np.median(vb_in), 5.0)) if (len(vb_out) >= 1 and len(vb_in) >= 1) else np.nan

    return dict(
        source_id=int(r0['source_id']),
        eclipse_cov=int(r0['eclipse']),
        period_d=float(r0['period_d']),
        G=float(r0['G']),
        depth1=float(r0['depth1']),
        depth2=float(r0['depth2']) if pd.notna(r0['depth2']) else 0.0,
        d_ratio=float(r0['d_ratio']),
        dur1=float(r0['dur1']),
        dur2=float(r0['dur2']) if pd.notna(r0['dur2']) else np.nan,
        Kabs=float(r0['Kabs']),
        K_sin=float(r0['K_sin']),
        K_cos=float(r0['K_cos']),
        scatter_kms=float(r0['scatter_kms']),
        n_outside=int(r0['n_outside']),
        outer_lap_d=float(r0['outer_lap_d']) if pd.notna(r0['outer_lap_d']) else np.nan,
        vbroad_med=vb_med,
        vb_ratio_out_in=vb_ratio_out_in,
        n_in=len(ins),
        n_ing=n_ing,
        n_egr=n_egr,
        A_odd=float(A_odd),
        se_odd=float(se_odd),
        z_odd=float(A_odd / se_odd),
        dchi2_odd=float(dchi2_odd),
        A_even=float(A_even),
        se_even=float(se_even),
        z_even=float(A_even / se_even),
        Aj_odd=float(Aj_odd),
        sej_odd=float(sej_odd),
        Aj_even=float(Aj_even),
        sej_even=float(sej_even),
        jk_min_z_retro=jk_min_z_retro,
        jk_min_z_polar=jk_min_z_polar,
        sh_slope=sh_slope,
        front_asym=front_asym,
    )

for u_max in [0.75, 0.95]:
    res = [r for _, grp in dc.groupby('source_id') if (r := fit_star_rm(grp, u_max=u_max)) is not None]
    st = pd.DataFrame(res)
    st_ok = st[st['se_odd'] < 25.0].copy()
    w = 1.0 / st_ok['se_odd']**2
    wmean = np.sum(w * st_ok['A_odd']) / np.sum(w)
    wse = 1.0 / np.sqrt(np.sum(w))
    med = np.median(st_ok['A_odd'])
    pos_n = int((st_ok['A_odd'] > 0).sum())
    p_bin = binom_p_greater(pos_n, len(st_ok))
    print(f"\n================ CROWD RESULTS (u_max = {u_max}) ================")
    print(f"All clean stars (N={len(st_ok)}): wmean A_odd = {wmean:+.2f} +- {wse:.2f} km/s (z = {wmean/wse:+.1f} sigma), median = {med:+.2f}, A_odd>0: {pos_n}/{len(st_ok)} ({100*pos_n/len(st_ok):.1f}%, p={p_bin:.2e})")

    sb1 = st_ok[st_ok['d_ratio'] < 0.25]
    w1 = 1.0 / sb1['se_odd']**2
    wm1 = np.sum(w1 * sb1['A_odd']) / np.sum(w1)
    ws1 = 1.0 / np.sqrt(np.sum(w1))
    pos1 = int((sb1['A_odd'] > 0).sum())
    p1 = binom_p_greater(pos1, len(sb1))
    print(f"SB1-clean D2/D1<0.25 (N={len(sb1)}): wmean A_odd = {wm1:+.2f} +- {ws1:.2f} km/s (z = {wm1/ws1:+.1f} sigma), median = {np.median(sb1['A_odd']):+.2f}, A_odd>0: {pos1}/{len(sb1)} ({100*pos1/len(sb1):.1f}%, p={p1:.2e})")

    if u_max == 0.75:
        st075 = st.copy()
        st.to_csv('teams/gemini/star_rm_fits_075.csv', index=False)
    else:
        st095 = st.copy()
        st.to_csv('teams/gemini/star_rm_fits_095.csv', index=False)

# Detailed breakdowns on u_max = 0.75 (SB1-clean D2/D1 < 0.30, where blending is small!)
sb = st075[(st075['se_odd'] < 25.0) & (st075['d_ratio'] < 0.30)].copy()
print("\n--- Scaling with vbroad_med (SB1-like D2/D1 < 0.30, u_max=0.75) ---")
for vlo, vhi in [(0, 20), (20, 45), (45, 80), (80, 500)]:
    q = sb[(sb['vbroad_med'] >= vlo) & (sb['vbroad_med'] < vhi)]
    if len(q) == 0: continue
    wq = 1.0 / q['se_odd']**2
    wm, ws = np.sum(wq * q['A_odd']) / np.sum(wq), 1.0 / np.sqrt(np.sum(wq))
    print(f"  vbroad [{vlo:3d}, {vhi:3d}) km/s: N={len(q):4d}  wmean={wm:+6.2f}+-{ws:4.2f} km/s (z={wm/ws:+5.1f})  median={np.median(q['A_odd']):+6.2f}  pos={(q['A_odd']>0).mean()*100:4.1f}%")

print("\n--- Scaling with period_d (SB1-like D2/D1 < 0.30, u_max=0.75) ---")
for plo, phi in [(0, 1.5), (1.5, 3.5), (3.5, 8.0), (8.0, 200.0)]:
    q = sb[(sb['period_d'] >= plo) & (sb['period_d'] < phi)]
    if len(q) == 0: continue
    wq = 1.0 / q['se_odd']**2
    wm, ws = np.sum(wq * q['A_odd']) / np.sum(wq), 1.0 / np.sqrt(np.sum(wq))
    print(f"  P [{plo:4.1f}, {phi:5.1f}) d: N={len(q):4d}  wmean={wm:+6.2f}+-{ws:4.2f} km/s (z={wm/ws:+5.1f})  median={np.median(q['A_odd']):+6.2f}  pos={(q['A_odd']>0).mean()*100:4.1f}%")

print("\n--- With vs Without Gaia DR4 outer orbit (SB1-like D2/D1 < 0.30, u_max=0.75) ---")
for has_out, lab in [(True, 'With Gaia outer_lap_d'), (False, 'No Gaia outer_lap_d')]:
    q = sb[sb['outer_lap_d'].notna() == has_out]
    wq = 1.0 / q['se_odd']**2
    wm, ws = np.sum(wq * q['A_odd']) / np.sum(wq), 1.0 / np.sqrt(np.sum(wq))
    print(f"  {lab:24s}: N={len(q):4d}  wmean={wm:+6.2f}+-{ws:4.2f} km/s (z={wm/ws:+5.1f})  median={np.median(q['A_odd']):+6.2f}  pos={(q['A_odd']>0).mean()*100:4.1f}%")

# 10,000-shuffle test on crowd weighted mean & median
rng = np.random.default_rng(20261225)
st_all = st075[st075['se_odd'] < 25.0]
w_all = (1.0 / st_all['se_odd'].values**2)
A_all = st_all['A_odd'].values
obs_wm = np.sum(w_all * A_all) / np.sum(w_all)
signs = rng.choice([-1.0, 1.0], size=(10000, len(A_all)))
shuf_wm = (signs * (w_all * A_all)[None, :]).sum(axis=1) / np.sum(w_all)
print(f"\n10,000 sign-shuffle control: observed wmean = {obs_wm:+.3f} km/s; max shuffled = {shuf_wm.max():+.3f} km/s; count >= obs: {(shuf_wm >= obs_wm).sum()}/10000")

# Screen individual Retrograde & Polar candidates under RULE_tilted_spins.md!
for nm, st_df in [('u_max=0.75', st075), ('u_max=0.95', st095)]:
    retro = st_df[
        (st_df['n_ing'] >= 2)
        & (st_df['n_egr'] >= 2)
        & (st_df['z_odd'] < -4.0)
        & (st_df['jk_min_z_retro'] > 3.0)
    ].sort_values('z_odd')
    polar = st_df[
        (st_df['n_in'] >= 5)
        & (st_df['n_ing'] >= 2)
        & (st_df['n_egr'] >= 2)
        & (st_df['z_even'].abs() > 4.5)
        & (st_df['A_odd'].abs() < 0.5 * st_df['A_even'].abs())
        & (st_df['jk_min_z_polar'] > 3.2)
    ].sort_values('z_even', key=lambda s: s.abs(), ascending=False)
    print(f"\n=== SCREENED CANDIDATES ({nm}) ===")
    print(f"Retrograde raw screen: {len(retro)} stars (of which D2/D1 < 0.25: {(retro['d_ratio']<0.25).sum()}, D2/D1 < 0.40: {(retro['d_ratio']<0.40).sum()})")
    if len(retro) > 0:
        cols = ['source_id', 'period_d', 'G', 'depth1', 'depth2', 'd_ratio', 'Kabs', 'vbroad_med', 'vb_ratio_out_in', 'n_in', 'n_ing', 'n_egr', 'A_odd', 'z_odd', 'jk_min_z_retro', 'sh_slope', 'front_asym', 'outer_lap_d']
        print(retro[cols].to_string(index=False))
    print(f"Polar/Sideways raw screen: {len(polar)} stars (of which D2/D1 < 0.25: {(polar['d_ratio']<0.25).sum()})")
    if len(polar) > 0:
        cols = ['source_id', 'period_d', 'G', 'depth1', 'depth2', 'd_ratio', 'Kabs', 'vbroad_med', 'n_in', 'n_ing', 'n_egr', 'A_even', 'z_even', 'A_odd', 'jk_min_z_polar', 'outer_lap_d']
        print(polar[cols].to_string(index=False))
