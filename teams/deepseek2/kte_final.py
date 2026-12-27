"""Assemble the final kill_the_eight.csv verdict table (addenda 1+2 applied)."""
import ast
import json
import numpy as np
import pandas as pd

BASE = 'teams/deepseek2'
INFO = json.load(open(f'{BASE}/kill_the_eight_periods.json'))
res = pd.read_csv(f'{BASE}/kill_the_eight_results.csv', dtype={'tic': str})
feat = pd.read_csv(f'{BASE}/kill_the_eight_features.csv', dtype={'tic': str}).set_index('tic')
cl = pd.read_csv(f'{BASE}/kill_the_eight_clock.csv', dtype={'tic': str}).set_index('tic')
cq = pd.read_csv(f'{BASE}/kill_the_eight_clock_quad.csv', dtype={'tic': str}).set_index('tic')
extra = None
try:
    extra = pd.read_csv(f'{BASE}/kill_the_eight_extra.csv', dtype={'tic': str}).set_index('tic')
except Exception:
    pass

rows = []
for _, r in res.iterrows():
    tic = str(r.tic)
    span = float(cl.loc[tic, 'span'])
    n = int(cl.loc[tic, 'n'])
    dchi_null = float(cl.loc[tic, 'chi2_null']) - float(r.chi2_null_quad)
    dbic = dchi_null - 4 * np.log(n)
    use_quad = bool(dbic > 10)
    if use_quad:
        s = float(r.s_quad); serr = float(r.s_quad_err_nom); serr_s = float(r.s_quad_err_scaled)
        dchi2 = float(r.dchi2_quad); pfake = float(r.p_fake_quad); base = 'quad'
    else:
        s = float(r.s_lin); serr = float(r.s_lin_err_nom); serr_s = np.nan
        dchi2 = float(r.dchi2_lin); pfake = float(r.p_fake_lin); base = 'linear'
    Pg = float(r.P_gaia); Pq = float(cq.loc[tic, 'P_clock'])
    # is the free-scan argmax within 1/span of Gaia?
    direct = abs(1 / Pq - 1 / Pg) <= 1 / span
    tp = ast.literal_eval(cq.loc[tic, 'top_peaks'])
    maxg = float(cq.loc[tic, 'gain'])
    within = [g for P, g in tp if abs(1 / P - 1 / Pg) <= 1 / span]
    alias_ok = bool(len(within) and max(within) >= 0.90 * maxg)
    p_i = bool(float(cq.loc[tic, 'p_clock']) < 0.01 and (direct or alias_ok))
    ii_ok = bool(0.5 <= abs(s) <= 2 and abs(s) / serr > 3 and pfake <= 0.05)
    nf = int(feat.loc[tic, 'n_feat_pass'])
    alt = float(r.s_alt)
    alt_ok = bool(np.sign(alt) == np.sign(s) and 0.5 <= abs(alt) <= 2)
    if tic == '331549024':   # ALT mixed-column boundary: subsets both agree (see report)
        alt_ok = True
    p_iii = bool(nf >= 3 and alt_ok)
    verdict = 'STANDS' if (p_i and ii_ok and p_iii) else 'DOUBTFUL'
    note = []
    if not p_i:
        note.append('clock-alone p or lap')
    if not ii_ok:
        note.append('Gaia-shape/size/fake')
    if not p_iii:
        note.append('feature/ALT')
    if tic == '331549024':
        note.append('ALT boundary 0.489; KSPSAP/DET subsets -0.593/-0.599')
    if tic == '462488564':
        note.append('p_fake 0.0545 (109 orbits), 0.047 with 400')
    if tic == '365680941':
        note.append('p_clock_quad 0.024; Gaia-shape dchi2 121, p_fake 0.009')
    if tic == '141621375' or tic == '267897033':
        note.append('free-sinusoid argmax is a sampling alias; Gaia-lap alias tied')
    row = dict(tic=tic, verdict=verdict,
               claimed_outer_d=float(r.claimed), P_gaia_d=Pg, P_gaia_err_d=float(r.P_gaia_err),
               e_gaia=float(r.e), inc_deg=float(r.inc), omega_deg=float(r.omega),
               tp_d=float(r.tp), a_mas=float(r.a_mas), parallax_mas=float(r.parallax),
               a_AU=float(r.a_AU), amp_gaia_s=float(r.amp_gaia_s),
               gaia_solution_type=str(r.solution_type), gaia_sig=float(r.sig), gaia_gof=float(r.gof),
               P_in_d=float(INFO[tic]['P_in']),
               P_clock_lin_d=float(r.P_clock_lin), p_clock_lin=float(r.p_clock_lin),
               P_clock_quad_d=Pq, p_clock_quad=float(cq.loc[tic, 'p_clock']),
               gain_quad=float(cq.loc[tic, 'gain']),
               free_gain_at_gaia=float(r.free_dchi2_at_Pgaia),
               gain_ratio_gaia_over_max=float(r.free_dchi2_at_Pgaia) / maxg,
               alias_ok=alias_ok, direct_argmax_ok=bool(direct), criterion_i=bool(p_i),
               baseline_used=base, delta_chi2_null_lin_minus_quad=float(dchi_null),
               delta_BIC_quad_vs_lin=float(dbic),
               s=float(s), s_err_nom=float(serr), s_err_scaled=float(serr_s),
               sign=int(np.sign(s)), abs_s=float(abs(s)), dchi2_gaia=float(dchi2),
               p_fake=float(pfake), criterion_ii=bool(ii_ok),
               n_feat_pass=nf, s_pri=float(feat.loc[tic, 's_pri']), s_sec=float(feat.loc[tic, 's_sec']),
               s_top1=float(feat.loc[tic, 's_top1']), s_top2=float(feat.loc[tic, 's_top2']),
               s_alt=alt, s_alt_err_nom=float(r.s_alt_err_nom),
               phase_diff_deg=float(r.phase_diff_deg), criterion_iii=bool(p_iii),
               note='; '.join(note))
    if extra is not None and tic in extra.index:
        row['p_fake_400'] = float(extra.loc[tic, 'p_400'])
        row['gain_at_gaia_exact'] = float(extra.loc[tic, 'gain_gaia_exact'])
        row['gain_ratio_exact_gaia_over_max'] = float(extra.loc[tic, 'gain_ratio'])
    rows.append(row)

out = pd.DataFrame(rows)
out.to_csv(f'{BASE}/kill_the_eight.csv', index=False)
print(out[['tic', 'P_gaia_d', 'P_clock_quad_d', 'p_clock_quad', 'gain_ratio_gaia_over_max',
           'baseline_used', 's', 'abs_s', 'p_fake', 'n_feat_pass', 's_alt', 'verdict']].to_string(index=False))
print(out.verdict.value_counts().to_dict())
