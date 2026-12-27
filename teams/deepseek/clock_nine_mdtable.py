import pandas as pd
d = pd.read_csv('teams/deepseek/clock_nine.csv').set_index('tic')
order = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]
print('| TIC | N_oc (A/T) | Pout (d) | e | K (s) | half p2p (s) | T_peri | T_max | chi2_par | dchi2 | p_500 |')
print('|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for t in order:
    r = d.loc[t]
    print(f"| {t} | {int(r.n_oc_points)} ({int(r.n_asassn_blocks)}/{int(r.n_tess_sectors)}) | {r.P_out_d:.0f} +- {r.P_out_err_d:.0f} | {r.stretch_e:.2f} +- {r.stretch_e_err:.2f} | {r.K_s:.0f} | {r.semi_range_s:.0f} | {r.date_peri_btjd:.0f} | {r.date_maxdelay_btjd:.0f} | {r.chi2_parabola:.0f} | {r.dchi2_orbit_parabola:.0f} | {r.p_fake_500:.3f} |")
print()
for t in order:
    r = d.loc[t]
    print(t, 'alt', round(r.other_lap_P), round(r.other_lap_dchi2, 1), 'minima', r.top_local_minima_P_dchi2,
          'nooff', round(r.no_offset_dchi2_orbit_parabola), 'med/p95/max',
          round(r.fake_dchi2_median), round(r.fake_dchi2_p95), round(r.fake_dchi2_max))
