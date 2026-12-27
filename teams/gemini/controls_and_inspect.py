import math
import numpy as np
import pandas as pd

df = pd.read_csv('teams/claude/shared/eclipse_speeds.csv')
df['Kabs'] = np.hypot(df['K_sin'], df['K_cos'])
df['d_ratio'] = df['depth2'].fillna(0.0) / df['depth1'].clip(lower=0.01)

clean_mask = (
    (df['valid'] == 1)
    & (df['scatter_kms'] < 8.0)
    & (df['error_kms'] < 8.0)
    & (df['Kabs'] > np.maximum(15.0, 4.0 * df['scatter_kms']))
    & (df['K_sin'].abs() > 2.0 * df['K_cos'].abs())
)
dc = df[clean_mask].copy()
NORM_ODD = 3.0 * math.sqrt(3.0) / 2.0

# Pre-extract per-star arrays for fast 5,000-shuffle & planted-star tests (u_max = 0.75)
U_MAX = 0.75
stars_elig_retro = []
stars_elig_polar = []

for sid, grp in dc.groupby('source_id'):
    ins = grp[(grp['covered'] == 1) & (grp['x'].abs() < U_MAX)]
    if len(ins) < 4:
        continue
    u = ins['x'].values / U_MAX
    n_ing = int(((u > -0.98) & (u < -0.08)).sum())
    n_egr = int(((u > +0.08) & (u < +0.98)).sum())
    if n_ing < 2 or n_egr < 2:
        continue
    y = ins['leftover_kms'].values
    s = np.sqrt(ins['error_kms'].values**2 + ins['scatter_kms'].values**2 + 1.5**2)
    w = 1.0 / (s**2)
    psi_odd = -u * np.maximum(0.0, 1.0 - u**2) * NORM_ODD
    psi_even = np.maximum(0.0, 1.0 - u**2)
    r0 = ins.iloc[0]
    vb = float(np.nanmedian(grp['vbroad_kms'])) if grp['vbroad_kms'].notna().any() else 30.0
    rec = dict(sid=int(sid), u=u, y=y, s=s, w=w, psi_odd=psi_odd, psi_even=psi_even,
               d_ratio=float(r0['d_ratio']), depth1=float(r0['depth1']), vb=vb, n=len(ins))
    stars_elig_retro.append(rec)
    if len(ins) >= 5:
        stars_elig_polar.append(rec)

print(f"Eligible multi-visit stars (N_ing>=2, N_egr>=2, |x|<{U_MAX}): {len(stars_elig_retro)} for retrograde, {len(stars_elig_polar)} for polar")
print(f"  Of which SB1-like (D2/D1 < 0.35): {sum(r['d_ratio']<0.35 for r in stars_elig_retro)} retro, {sum(r['d_ratio']<0.35 for r in stars_elig_polar)} polar")

# 1. SHUFFLED-PHASE CONTROL (5,000 full-catalog realizations!)
# Shuffle 1A: Randomly permute u among the star's in-eclipse + near-eclipse visits (or flip u signs randomly per visit!)
# Wait: flipping u -> -u independently per visit (conditioning on keeping >=2 ingress and >=2 egress, i.e., randomly permuting the signs of u across the N_in visits so exact N_ing and N_egr are preserved!) tests pure phase-order randomness while preserving the exact non-Gaussian distribution of y_i and |u_i|!
rng = np.random.default_rng(42)
N_SHUF = 2000
fa_retro_all, fa_retro_sb1 = [], []
fa_polar_signflip = []

for trial in range(N_SHUF):
    c_all, c_sb1, c_pol = 0, 0, 0
    for r in stars_elig_retro:
        # Permute signs of u while preserving exact counts of negative and positive u!
        signs = np.sign(r['u']).copy()
        rng.shuffle(signs)
        u_sh = np.abs(r['u']) * signs
        p_odd = -u_sh * np.maximum(0.0, 1.0 - u_sh**2) * NORM_ODD
        w, y = r['w'], r['y']
        d_o = np.sum(w * p_odd**2)
        ao = np.sum(w * p_odd * y) / d_o
        zo = ao * math.sqrt(d_o)
        if zo < -4.0:
            # check jackknife > 3.0
            ok_jk = True
            for di in range(r['n']):
                m = np.arange(r['n']) != di
                do_m = np.sum(w[m] * p_odd[m]**2)
                if do_m <= 1e-9 or -(np.sum(w[m]*p_odd[m]*y[m])/do_m)*math.sqrt(do_m) <= 3.0:
                    ok_jk = False
                    break
            if ok_jk:
                c_all += 1
                if r['d_ratio'] < 0.35:
                    c_sb1 += 1
        # For polar control: randomly flip signs of y_i (testing symmetric zero-mean null with real |y_i| tails!)
        if r['n'] >= 5:
            ys = y * rng.choice([-1.0, 1.0], size=r['n'])
            pe = r['psi_even']
            de = np.sum(w * pe**2)
            ae = np.sum(w * pe * ys) / de
            ze = abs(ae) * math.sqrt(de)
            if ze > 4.5:
                ao2 = np.sum(w * r['psi_odd'] * ys) / d_o
                if abs(ao2) < 0.5 * abs(ae):
                    ok_p = True
                    for di in range(r['n']):
                        m = np.arange(r['n']) != di
                        de_m = np.sum(w[m] * pe[m]**2)
                        ae_m = np.sum(w[m] * pe[m] * ys[m]) / de_m
                        if ae_m * ae <= 0 or abs(ae_m)*math.sqrt(de_m) <= 3.2:
                            ok_p = False
                            break
                    if ok_p:
                        c_pol += 1
    fa_retro_all.append(c_all)
    fa_retro_sb1.append(c_sb1)
    fa_polar_signflip.append(c_pol)

print(f"\n=== 2,000-CATALOG SHUFFLE FALSE-ALARM TEST ===")
print(f"Retrograde false alarms per catalog (all {len(stars_elig_retro)} stars): mean = {np.mean(fa_retro_all):.3f}, 95th pct = {np.percentile(fa_retro_all,95):.1f}, max = {np.max(fa_retro_all)}, P(>=1) = {np.mean(np.array(fa_retro_all)>=1)*100:.1f}%")
print(f"Retrograde false alarms per catalog (SB1 D2/D1<0.35, {sum(r['d_ratio']<0.35 for r in stars_elig_retro)} stars): mean = {np.mean(fa_retro_sb1):.3f}, max = {np.max(fa_retro_sb1)}, P(>=1) = {np.mean(np.array(fa_retro_sb1)>=1)*100:.1f}%")
print(f"Polar false alarms per catalog (random y-sign null, {len(stars_elig_polar)} stars): mean = {np.mean(fa_polar_signflip):.3f}, 95th pct = {np.percentile(fa_polar_signflip,95):.1f}, max = {np.max(fa_polar_signflip)}")

# 2. PLANTED TILTED-STAR INJECTION-RECOVERY TEST (on SB1-like stars D2/D1 < 0.35)
# Empirical RM calibration from crowd: peak RM ~ 0.14 * vbroad * depth1_flux / (1 - 0.5*depth1_flux) (let's check exact empirical scaling!)
sb1_recs = [r for r in stars_elig_retro if r['d_ratio'] < 0.35]
for vsini_plant in [30.0, 60.0, 100.0]:
    rec_retro, rec_polar = 0, 0
    tot_r, tot_p = 0, 0
    for r in sb1_recs:
        # Realistic RM amplitude for eclipse depth D_flux = 1 - 10**(-0.4 * depth1):
        d_flux = 1.0 - 10.0**(-0.4 * min(r['depth1'], 1.5))
        # Peak RM for b = 0.4: V_peak ~ 0.45 * d_flux / (1 - 0.5*d_flux) * vsini
        v_amp = 0.45 * (d_flux / (1.0 - 0.5 * d_flux)) * vsini_plant
        # Wipe real coherent phase by shuffling u signs first, then add planted retrograde (-v_amp * psi_odd)
        for rep in range(5):
            tot_r += 1
            noise = r['s'] * rng.standard_normal(r['n'])
            # Retrograde lambda = 180 deg (b = 0.3 -> cos lambda = -1, sqrt(1-b^2)=0.954)
            y_sim = -0.95 * v_amp * r['psi_odd'] + noise
            w = r['w']; p_odd = r['psi_odd']
            d_o = np.sum(w * p_odd**2)
            ao = np.sum(w * p_odd * y_sim) / d_o
            if ao * math.sqrt(d_o) < -4.0:
                if all(-(np.sum(w[np.arange(r['n'])!=di]*p_odd[np.arange(r['n'])!=di]*y_sim[np.arange(r['n'])!=di])/np.sum(w[np.arange(r['n'])!=di]*p_odd[np.arange(r['n'])!=di]**2))*math.sqrt(np.sum(w[np.arange(r['n'])!=di]*p_odd[np.arange(r['n'])!=di]**2)) > 3.0 for di in range(r['n'])):
                    rec_retro += 1
            if r['n'] >= 5:
                tot_p += 1
                # Polar lambda = 90 deg at b = 0.6 -> A_even = 0.6 * v_amp / 0.385? Wait: at u=0, f/(1-f)*vsini*b = (d_flux/(1-d_flux)) * 0.6 * vsini
                v_pol = min(0.8 * (d_flux / max(1.0 - 0.7*d_flux, 0.2)) * 0.6 * vsini_plant, 0.9 * vsini_plant)
                y_pol = v_pol * r['psi_even'] + noise
                pe = r['psi_even']; de = np.sum(w * pe**2)
                ae = np.sum(w * pe * y_pol) / de
                ao_p = np.sum(w * p_odd * y_pol) / d_o
                if abs(ae)*math.sqrt(de) > 4.5 and abs(ao_p) < 0.5*abs(ae):
                    if all((np.sum(w[np.arange(r['n'])!=di]*pe[np.arange(r['n'])!=di]*y_pol[np.arange(r['n'])!=di])/np.sum(w[np.arange(r['n'])!=di]*pe[np.arange(r['n'])!=di]**2))*ae > 0 and abs(np.sum(w[np.arange(r['n'])!=di]*pe[np.arange(r['n'])!=di]*y_pol[np.arange(r['n'])!=di])/np.sum(w[np.arange(r['n'])!=di]*pe[np.arange(r['n'])!=di]**2))*math.sqrt(np.sum(w[np.arange(r['n'])!=di]*pe[np.arange(r['n'])!=di]**2)) > 3.2 for di in range(r['n'])):
                        rec_polar += 1
    print(f"Planted recovery (vsini={vsini_plant:5.1f} km/s, real SB1 depths & sampling): Retrograde (lambda=180) = {100*rec_retro/tot_r:5.1f}% ({rec_retro}/{tot_r}); Polar (lambda=90, b=0.6) = {100*rec_polar/tot_p:5.1f}% ({rec_polar}/{tot_p})")

# 3. Print visit-by-visit details of all interesting low/moderate D2/D1 retrograde & top polar stars!
watch_ids = [
    2169847886307673600, 1870090406364885504, 2169263324081986560, 6761074883886229504,
    5845606178173190144, 5796631967425008640, 2029662352793694208, 6243197244960789504,
    5344209771868356608, 5413819234532311040, 858511327647325696, 5853346190318213120,
    2176782854045565184, 316730580832862080, 3737730061399512064, 4054252452283369984,
    5649684407332871168, 4452314080023146496, 548272473920331136, 4587902383629015552,
]
print("\n=== VISIT-BY-VISIT INSPECTION OF TOP SCREENED TARGETS ===")
for sid in watch_ids:
    sub = df[df['source_id'] == sid].sort_values(['eclipse', 'x'])
    if len(sub) == 0: continue
    r0 = sub.iloc[0]
    print(f"\n--- source_id={sid} | P={r0.period_d:.6f} d | G={r0.G:.2f} | d1={r0.depth1:.3f} d2={r0.depth2:.3f} | dur1={r0.dur1:.4f} dur2={r0.dur2} | K=({r0.K_sin:+.1f},{r0.K_cos:+.1f}) | scat={r0.scatter_kms:.2f} n_out={r0.n_outside} | outer={r0.outer_lap_d} ---")
    for _, r in sub.iterrows():
        print(f"  ecl={int(r.eclipse)} cov={int(r.covered)} val={int(r.valid)} ph={r.phase:+.5f} x={r.x:+6.3f} dv={r.leftover_kms:+7.2f}+-{r.error_kms:4.2f} vb={r.vbroad_kms:5.1f} t={r.time_d:.2f}")
