"""64-ds2-a: summarise the search results and apply the pre-registered Best-15 ranking."""
import numpy as np, pandas as pd
import sfv_lib as L

v = pd.read_csv(L.TEAM / 'single_faint_visits.csv')
s = pd.read_csv(L.OUT / 'sfv_search_stars.csv')
s['has_inlineup'] = s.n_in_lineup_all.fillna(0) > 0
s['has_clean_inlineup'] = s.n_in_lineup_clean.fillna(0) > 0

print('stars', len(s), 'visits', len(v))
print('stars with >=1 faint:', int((s.n_faint > 0).sum()),
      ' clean faint stars:', int((s.n_clean > 0).sum()),
      ' with faint in line-up:', int(s.has_inlineup.sum()))
print('faint visits:', len(v), 'clean:', int((~v.warning).sum()),
      'in line-up:', int(v.in_lineup.sum()), 'clean in line-up:', int((v.in_lineup & ~v.warning).sum()))
print('strict 2sigma:', int(v.in_lineup_strict.sum()))
exp_rand = (2 * (2 * v.sigma_tc_d + 0.5) / v.P).clip(upper=1).sum()
print('expected in-window faint visits if phase were random (sum of window fractions): %.2f' % exp_rand,
      ' observed:', int(v.in_lineup.sum()))
print('p_fake min %.4f, stars p<0.01: %d, p<0.05: %d' % (s.p_fake.min(), (s.p_fake < 0.01).sum(), (s.p_fake < 0.05).sum()))
print('E_expected total: %.2f' % s.E_expected.sum())

# BEST 15: distinct stars with faint visit, ranked by (1) line-up, (2) p_fake, (3) max sig_g
r = s[s.n_faint > 0].copy()
r = r.sort_values(['has_inlineup', 'p_fake', 'max_sig_g'], ascending=[False, True, False]).reset_index(drop=True)
r['rank'] = np.arange(1, len(r) + 1)
r.to_csv(L.OUT / 'sfv_ranking_all.csv', index=False)
top = r.head(15)
top.to_csv(L.OUT / 'sfv_best15.csv', index=False)
pd.set_option('display.width', 300)
cols = ['rank', 'tic', 'gaia_dr4', 'G', 'P', 'pair_lap_d', 'n_vis', 'n_faint', 'n_clean',
        'n_flagged', 'n_in_lineup_all', 'p_fake', 'max_sig_g', 'E_expected']
print('\nBEST 15\n', top[cols].round(3).to_string())
print('\nfirst 1-15 faint visits:')
print(v[v.tic.isin(top.tic)].sort_values(['tic', 'in_lineup', 'sig_g'], ascending=[True, False, False])[
    ['tic', 't_btjd', 'warning', 'res_g', 'res_bp', 'res_rp', 's_g', 'sig_g', 'u_deg', 'du90', 'du270',
     'dt_lineup_d', 'sigma_tc_d', 'in_lineup', 'p_fake']].round(3).to_string())
print('\nclean faint visits:')
print(v[~v.warning].round(3).to_string())
