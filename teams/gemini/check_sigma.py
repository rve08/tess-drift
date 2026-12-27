import math
import numpy as np
import pandas as pd

df = pd.read_csv('teams/claude/shared/eclipse_speeds.csv', dtype={'source_id': str})
df['Kabs'] = np.hypot(df['K_sin'], df['K_cos'])
df['d_ratio'] = df['depth2'].fillna(0.0) / df['depth1'].clip(lower=0.01)

clean = (
    (df['valid'] == 1)
    & (df['scatter_kms'] < 8.0)
    & (df['error_kms'] < 8.0)
    & (df['Kabs'] > np.maximum(15.0, 4.0 * df['scatter_kms']))
    & (df['K_sin'].abs() > 2.0 * df['K_cos'].abs())
)
dc = df[clean].copy()
st = pd.read_csv('teams/gemini/star_rm_fits_075.csv', dtype={'source_id': str})
st_ok = st[st['se_odd'] < 25.0].copy()

rng = np.random.default_rng(20261225)

print("=== DECOMPOSING +25.2 SIGMA vs REAL STAR-BLOCK SHUFFLE SIGMA ===")
for name, sub in [
    ("All clean stars (u_max=0.75)", st_ok),
    ("SB1-clean D2/D1 < 0.25 (u_max=0.75)", st_ok[st_ok['d_ratio'] < 0.25]),
]:
    A = sub['A_odd'].values
    se = sub['se_odd'].values
    n_in = sub['n_in'].values
    w = 1.0 / (se**2)

    # 1. Naive formal inverse-variance weighted mean
    wm = float(np.sum(w * A) / np.sum(w))
    se_formal = float(1.0 / math.sqrt(np.sum(w)))
    z_formal = wm / se_formal

    # 2. Exact analytical & 50,000-shuffle star-block SD when flipping star sign (x -> -x for all visits of a star together!)
    # Note: flipping x -> -x for all visits of star i negates psi_odd(u) and therefore negates A_odd_i while keeping all within-star correlations intact!
    sd_shuf_exact = float(math.sqrt(np.sum((w * A)**2)) / np.sum(w))
    # Also Jackknife / bootstrap SE of the mean (does NOT mix signal^2 into null variance!)
    # Wait: under H0, E[A_i^2] = Var(A_i); if H1 is true (mean mu != 0), sum w_i^2 (A_i - wm)^2 / (sum w_i)^2 is the true variance of wm!
    se_hetero = float(math.sqrt(np.sum((w * (A - wm))**2)) / np.sum(w))
    signs = rng.choice([-1.0, 1.0], size=(50000, len(A)))
    shuf_vals = (signs @ (w * A)) / np.sum(w)
    sd_shuf_mc = float(np.std(shuf_vals))

    # How much is reduced chi2 of A_i around wm?
    chi2_red = float(np.sum(w * (A - wm)**2) / (len(A) - 1))
    # Effective top-10 star weight share!
    w_share_top10 = float(np.sort(w)[-10:].sum() / w.sum())
    pull_share_top10 = float(np.sort((w * A)**2)[-10:].sum() / np.sum((w * A)**2))

    # 3. Random-effects (DerSimonian-Laird) / empirical-dispersion-weighted mean: w* = 1 / (se^2 + tau^2)
    tau2 = max(0.0, (np.sum(w * (A - wm)**2) - (len(A) - 1)) / (np.sum(w) - np.sum(w**2)/np.sum(w)))
    wr = 1.0 / (se**2 + tau2)
    wmr = float(np.sum(wr * A) / np.sum(wr))
    ser_shuf = float(math.sqrt(np.sum((wr * A)**2)) / np.sum(wr))
    ser_het = float(math.sqrt(np.sum((wr * (A - wmr))**2)) / np.sum(wr))

    # 4. Star-level sign test (1 vote per star, 0 error assumptions!) & trimmed/median test
    k_pos = int((A > 0).sum())
    z_sign = (k_pos - 0.5 * len(A)) / math.sqrt(0.25 * len(A))
    med = float(np.median(A))
    shuf_meds = np.median(signs[:10000] * A[None, :], axis=1)
    sd_med_shuf = float(np.std(shuf_meds))

    print(f"\n--- {name} (N_stars = {len(A)}, total visits = {n_in.sum()}) ---")
    print(f"  [1] Formal inv-var weighted mean: {wm:+.3f} +- {se_formal:.3f} km/s -> formal z = {z_formal:+.2f} sigma")
    print(f"      WHY inflated: reduced chi2 across stars = {chi2_red:.2f} (sqrt = {math.sqrt(chi2_red):.2f}x!), top 10 stars hold {100*pull_share_top10:.1f}% of shuffle variance!")
    print(f"  [2] SAME weighted mean under star-block x->-x shuffle: {wm:+.3f} +- {sd_shuf_exact:.3f} km/s (MC {sd_shuf_mc:.3f}, hetero SE {se_hetero:.3f}) -> TRUE z = {wm/sd_shuf_exact:+.2f} sigma (hetero z = {wm/se_hetero:+.2f} sigma); >obs in {(shuf_vals>=wm).sum()}/50000")
    print(f"  [3] Random-effects weighted mean (tau={math.sqrt(tau2):.2f} km/s): {wmr:+.3f} +- {ser_shuf:.3f} km/s -> TRUE z = {wmr/ser_shuf:+.2f} sigma (hetero z = {wmr/ser_het:+.2f} sigma)")
    print(f"  [4] Star-level median (1 vote/star): {med:+.3f} +- {sd_med_shuf:.3f} km/s -> z_med = {med/sd_med_shuf:+.2f} sigma | Sign test: {k_pos}/{len(A)} ({100*k_pos/len(A):.1f}%) -> z_sign = {z_sign:+.2f} sigma")

# 5. Also test the exact two-bin visit medians (+2.23 and -2.38 km/s) under STAR-BLOCK x -> -x shuffles!
sb1_vis = dc[(dc['covered'] == 1) & (dc['d_ratio'] < 0.25) & (dc['x'].abs() < 0.75)].copy()
# Group by star for fast star-block flip x -> -x!
star_groups = [(grp['x'].values, grp['leftover_kms'].values) for _, grp in sb1_vis.groupby('source_id')]
m_ing_obs = float(np.median(sb1_vis['leftover_kms'][(sb1_vis['x'] >= -0.50) & (sb1_vis['x'] < -0.25)]))
m_egr_obs = float(np.median(sb1_vis['leftover_kms'][(sb1_vis['x'] >= +0.25) & (sb1_vis['x'] < +0.50)]))
diff_2bin_obs = m_ing_obs - m_egr_obs

all_x = np.concatenate([g[0] for g in star_groups])
all_y = np.concatenate([g[1] for g in star_groups])
star_idx = np.concatenate([np.full(len(g[0]), i) for i, g in enumerate(star_groups)])
n_st = len(star_groups)

diffs_2bin = np.empty(10000)
diffs_allin = np.empty(10000)
obs_allin = float(np.median(all_y[(all_x > -0.75) & (all_x < -0.05)]) - np.median(all_y[(all_x > +0.05) & (all_x < +0.75)]))

for k in range(10000):
    fl = rng.choice([-1.0, 1.0], size=n_st)[star_idx]
    xs = all_x * fl
    mi = np.median(all_y[(xs >= -0.50) & (xs < -0.25)])
    me = np.median(all_y[(xs >= +0.25) & (xs < +0.50)])
    diffs_2bin[k] = mi - me
    diffs_allin[k] = np.median(all_y[(xs > -0.75) & (xs < -0.05)]) - np.median(all_y[(xs > +0.05) & (xs < +0.75)])

print(f"\n--- Visit-median bins under STAR-BLOCK x -> -x shuffles (10,000 runs, keeping each star's visits together) ---")
print(f"  Two peak bins [-0.50,-0.25) minus [+0.25,+0.50): obs = {diff_2bin_obs:+.3f} km/s (+2.23 - (-2.38) = +4.61), star-block shuffle SD = {np.std(diffs_2bin):.3f} km/s -> z = {diff_2bin_obs/np.std(diffs_2bin):+.2f} sigma (vs {4.61/math.hypot(0.39,0.32):.2f} sigma from independent-visit MAD!)")
print(f"  Full inner ingress (-0.75,-0.05) minus egress (+0.05,+0.75): obs = {obs_allin:+.3f} km/s, star-block shuffle SD = {np.std(diffs_allin):.3f} km/s -> z = {obs_allin/np.std(diffs_allin):+.2f} sigma")
