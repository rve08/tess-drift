import math
import numpy as np
import pandas as pd

df = pd.read_csv('teams/claude/shared/eclipse_speeds.csv', dtype={'source_id': str})
df['Kabs'] = np.hypot(df['K_sin'], df['K_cos'])
df['d_ratio'] = df['depth2'].fillna(0.0) / df['depth1'].clip(lower=0.01)

# Clean orbital & RVS quality cut
clean_orb = (
    (df['valid'] == 1)
    & (df['scatter_kms'] < 8.0)
    & (df['error_kms'] < 8.0)
    & (df['Kabs'] > np.maximum(15.0, 4.0 * df['scatter_kms']))
    & (df['K_sin'].abs() > 1.5 * df['K_cos'].abs())  # allow mild eccentricity too so we don't miss eccentric DI Her analogs, then vet eccentricity explicitly!
)

# Crucial physical eclipse validity cut:
# If covered==1 is on eclipse==1: require depth1 >= 0.05 mag and dur1 <= 0.22 orbits.
# If covered==1 is on eclipse==2: require depth2 >= 0.05 mag, dur2 <= 0.22 orbits, and dur2 <= 1.8 * dur1 (eliminates vari_eclipsing_binary dummy dur2=0.3-0.4 Gaussians on non-eclipsing phases!).
real_ecl_cov1 = (
    ((df['eclipse'] == 1) & (df['covered'] == 1) & (df['depth1'] >= 0.05) & (df['dur1'] <= 0.22))
    | ((df['eclipse'] == 2) & (df['covered'] == 1) & (df['depth2'] >= 0.05) & (df['dur2'] <= 0.22) & (df['dur2'] <= 1.8 * df['dur1']))
)

dc = df[clean_orb].copy()
dc['real_cov1'] = real_ecl_cov1[clean_orb]

NORM_ODD = 3.0 * math.sqrt(3.0) / 2.0

def analyze_all(u_max=0.80, floor=1.5):
    rows = []
    star_arrays = []
    for sid, grp in dc.groupby('source_id', sort=False):
        ins = grp[grp['real_cov1'] & (grp['x'].abs() < u_max)]
        if len(ins) == 0:
            continue
        u = ins['x'].values / u_max
        y = ins['leftover_kms'].values
        s = np.sqrt(ins['error_kms'].values**2 + ins['scatter_kms'].values**2 + floor**2)
        w = 1.0 / (s**2)

        psi_odd = -u * np.maximum(0.0, 1.0 - u**2) * NORM_ODD
        psi_even = np.maximum(0.0, 1.0 - u**2)

        d_o = np.sum(w * psi_odd**2)
        d_e = np.sum(w * psi_even**2)
        if d_o <= 1e-9:
            continue
        ao = float(np.sum(w * psi_odd * y) / d_o)
        seo = float(1.0 / math.sqrt(d_o))
        ae = float(np.sum(w * psi_even * y) / d_e) if d_e > 1e-9 else 0.0
        see = float(1.0 / math.sqrt(d_e)) if d_e > 1e-9 else np.inf

        # Joint fit (odd + even simultaneously)
        X = np.c_[psi_odd, psi_even]
        XtWX = (X * w[:, None]).T @ X
        if np.linalg.det(XtWX) > 1e-9:
            cov = np.linalg.inv(XtWX)
            b = cov @ ((X * w[:, None]).T @ y)
            ajo, aje = float(b[0]), float(b[1])
            sejo, seje = float(math.sqrt(cov[0, 0])), float(math.sqrt(cov[1, 1]))
        else:
            ajo, aje, sejo, seje = ao, ae, seo, see

        n_ing = int(((u > -0.98) & (u < -0.08)).sum())
        n_egr = int(((u > +0.08) & (u < +0.98)).sum())

        jk_retro, jk_polar = np.nan, np.nan
        if len(ins) >= 4:
            zr, zp = [], []
            for di in range(len(ins)):
                m = np.arange(len(ins)) != di
                dom = np.sum(w[m] * psi_odd[m]**2)
                if dom > 1e-9:
                    zr.append(-float(np.sum(w[m] * psi_odd[m] * y[m]) / dom) * math.sqrt(dom))
                dem = np.sum(w[m] * psi_even[m]**2)
                if dem > 1e-9:
                    zp.append(float(np.sum(w[m] * psi_even[m] * y[m]) / dem) * math.sqrt(dem))
            if len(zr) == len(ins):
                jk_retro = float(np.min(zr))
            if len(zp) == len(ins):
                zpa = np.array(zp)
                if np.all(zpa > 0): jk_polar = float(np.min(zpa))
                elif np.all(zpa < 0): jk_polar = float(np.min(-zpa))
                else: jk_polar = 0.0

        r0 = ins.iloc[0]
        ecl_num = int(r0['eclipse'])
        # Flux ratio proxy: depth of the OTHER eclipse divided by depth of THIS occulted eclipse!
        d_occ = float(r0['depth1']) if ecl_num == 1 else float(r0['depth2'])
        d_other = (float(r0['depth2']) if pd.notna(r0['depth2']) else 0.0) if ecl_num == 1 else float(r0['depth1'])
        sb2_ratio = d_other / max(d_occ, 0.01)

        # Out-of-eclipse shoulder check (0.95 <= |x| <= 1.50 on same eclipse)
        sh = grp[(grp['eclipse'] == ecl_num) & (grp['x'].abs() >= 0.95) & (grp['x'].abs() <= 1.50)]
        sh_diff = np.nan
        if len(sh) >= 2 and (sh['x'] < 0).any() and (sh['x'] > 0).any():
            sh_diff = float(np.median(sh['leftover_kms'][sh['x'] > 0]) - np.median(sh['leftover_kms'][sh['x'] < 0]))
        sh_med = float(np.median(sh['leftover_kms'])) if len(sh) >= 2 else np.nan

        vb_med = float(np.nanmedian(grp['vbroad_kms'])) if grp['vbroad_kms'].notna().any() else np.nan
        vb_in = ins['vbroad_kms'].dropna()
        vb_out = grp['vbroad_kms'][grp['x'].abs() >= 0.90].dropna()
        vb_collapse = float(np.median(vb_out) / max(np.median(vb_in), 5.0)) if (len(vb_out)>=1 and len(vb_in)>=1) else np.nan

        rows.append(dict(
            source_id=sid, ecl_occ=ecl_num, period_d=float(r0['period_d']), G=float(r0['G']),
            d_occ=d_occ, d_other=d_other, sb2_ratio=sb2_ratio,
            dur_occ=float(r0['dur1'] if ecl_num==1 else r0['dur2']),
            Kabs=float(r0['Kabs']), K_sin=float(r0['K_sin']), K_cos=float(r0['K_cos']),
            scatter_kms=float(r0['scatter_kms']), n_outside=int(r0['n_outside']),
            outer_lap_d=float(r0['outer_lap_d']) if pd.notna(r0['outer_lap_d']) else np.nan,
            vbroad_med=vb_med, vb_collapse=vb_collapse,
            n_in=len(ins), n_ing=n_ing, n_egr=n_egr,
            A_odd=ao, se_odd=seo, z_odd=ao/seo,
            A_even=ae, se_even=see, z_even=ae/see,
            Aj_odd=ajo, sej_odd=sejo, zj_odd=ajo/sejo,
            Aj_even=aje, sej_even=seje, zj_even=aje/seje,
            jk_retro=jk_retro, jk_polar=jk_polar,
            sh_diff=sh_diff, sh_med=sh_med
        ))
        if len(ins) >= 4 and n_ing >= 2 and n_egr >= 2:
            # Residuals after removing ONLY non-negative prograde RM (so true prograde signal is not inverted into fake retrograde!)
            r_null = y - max(0.0, ao) * psi_odd
            r_null_pol = y - ae * psi_even - ao * psi_odd
            star_arrays.append(dict(sid=sid, u=u, w=w, s=s, psi_odd=psi_odd, psi_even=psi_even,
                                    r_null=r_null, r_null_pol=r_null_pol, sb2_ratio=sb2_ratio, d_occ=d_occ, n=len(ins)))
    return pd.DataFrame(rows), star_arrays

st, sarr = analyze_all(u_max=0.80)
st.to_csv('teams/gemini/clean_star_fits.csv', index=False)
print(f"Total clean real-eclipse stars fitted (u_max=0.80): {len(st)}; multi-visit (N_ing>=2, N_egr>=2): {len(sarr)}")
print(f"  Multi-visit with low blend (sb2_ratio < 0.35): {sum(a['sb2_ratio']<0.35 for a in sarr)}")

# True Null Shuffle Control (5,000 realizations of random sign flips of empirical non-Gaussian residuals r_null!)
rng = np.random.default_rng(20261225)
N_TRIALS = 5000
fa_ret_all, fa_ret_sb1, fa_pol_sb1 = np.zeros(N_TRIALS, int), np.zeros(N_TRIALS, int), np.zeros(N_TRIALS, int)
max_z_ret_sb1 = np.zeros(N_TRIALS)

sb1_sarr = [a for a in sarr if a['sb2_ratio'] < 0.35]
for t in range(N_TRIALS):
    best_zr = 0.0
    for a in sarr:
        flips = rng.choice([-1.0, 1.0], size=a['n'])
        yn = a['r_null'] * flips
        w, po = a['w'], a['psi_odd']
        do = np.sum(w * po**2)
        ao = np.sum(w * po * yn) / do
        zr = -ao * math.sqrt(do)
        if a['sb2_ratio'] < 0.35 and zr > best_zr:
            best_zr = zr
        if zr > 4.0:
            ok = True
            for di in range(a['n']):
                m = np.arange(a['n']) != di
                dom = np.sum(w[m]*po[m]**2)
                if dom <= 1e-9 or -(np.sum(w[m]*po[m]*yn[m])/dom)*math.sqrt(dom) <= 3.0:
                    ok = False; break
            if ok:
                fa_ret_all[t] += 1
                if a['sb2_ratio'] < 0.35:
                    fa_ret_sb1[t] += 1
        if a['n'] >= 5 and a['sb2_ratio'] < 0.35:
            ynp = a['r_null_pol'] * flips
            pe = a['psi_even']; de = np.sum(w * pe**2)
            ae = np.sum(w * pe * ynp) / de
            if abs(ae)*math.sqrt(de) > 4.5 and abs(np.sum(w*po*ynp)/do) < 0.5*abs(ae):
                okp = True
                for di in range(a['n']):
                    m = np.arange(a['n']) != di
                    dem = np.sum(w[m]*pe[m]**2)
                    aem = np.sum(w[m]*pe[m]*ynp[m])/dem
                    if aem*ae <= 0 or abs(aem)*math.sqrt(dem) <= 3.2:
                        okp = False; break
                if okp:
                    fa_pol_sb1[t] += 1
    max_z_ret_sb1[t] = best_zr

print(f"\n=== 5,000-CATALOG EMPIRICAL RESIDUAL NULL CONTROL ===")
print(f"Retrograde FA per catalog (all {len(sarr)} stars): mean = {fa_ret_all.mean():.3f}, P(>=1) = {(fa_ret_all>=1).mean()*100:.2f}%, max = {fa_ret_all.max()}")
print(f"Retrograde FA per catalog (SB1 sb2_ratio<0.35, {len(sb1_sarr)} stars): mean = {fa_ret_sb1.mean():.3f}, P(>=1) = {(fa_ret_sb1>=1).mean()*100:.2f}%, 99th pct max z_retro = {np.percentile(max_z_ret_sb1,99):.2f}")
print(f"Polar FA per catalog (SB1 sb2_ratio<0.35): mean = {fa_pol_sb1.mean():.3f}, P(>=1) = {(fa_pol_sb1>=1).mean()*100:.2f}%")

# Print ALL retrograde & polar candidates passing on real eclipses!
ret = st[(st['n_ing']>=2) & (st['n_egr']>=2) & (st['z_odd'] < -3.5) & (st['jk_retro'] > 2.5)].sort_values('z_odd')
print(f"\n=== REAL-ECLIPSE RETROGRADE CANDIDATES (z_odd < -3.5 & jk > 2.5): {len(ret)} ===")
cols = ['source_id','ecl_occ','period_d','G','d_occ','d_other','sb2_ratio','dur_occ','Kabs','K_sin','K_cos','vbroad_med','vb_collapse','n_in','n_ing','n_egr','A_odd','z_odd','zj_odd','Aj_even','jk_retro','sh_diff','outer_lap_d']
print(ret[cols].to_string(index=False))

pol = st[(st['n_in']>=5) & (st['n_ing']>=2) & (st['n_egr']>=2) & (st['z_even'].abs() > 4.5) & (st['A_odd'].abs() < 0.55*st['A_even'].abs()) & (st['jk_polar'] > 3.2)].sort_values('z_even', key=lambda s: s.abs(), ascending=False)
print(f"\n=== REAL-ECLIPSE POLAR/SIDEWAYS CANDIDATES (|z_even| > 4.5 & jk > 3.2): {len(pol)} ===")
cols_p = ['source_id','ecl_occ','period_d','G','d_occ','d_other','sb2_ratio','dur_occ','Kabs','K_sin','K_cos','vbroad_med','n_in','n_ing','n_egr','A_even','z_even','A_odd','jk_polar','sh_med','outer_lap_d']
print(pol[cols_p].to_string(index=False))
