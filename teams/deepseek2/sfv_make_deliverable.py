"""64-ds2-a: add star-level context columns to the final single_faint_visits.csv."""
import pandas as pd
import sfv_lib as L

v = pd.read_csv(L.TEAM / 'single_faint_visits.csv')
r = pd.read_csv(L.OUT / 'sfv_ranking_all.csv')
keep = r[['tic', 'rank', 'n_faint', 'n_clean', 'n_flagged', 'n_in_lineup_all',
          'n_in_lineup_clean', 'p_fake', 'max_sig_g', 'E_expected']].copy()
keep.columns = ['tic', 'star_rank', 'star_n_faint', 'star_n_clean', 'star_n_flagged',
                'star_n_in_lineup', 'star_n_in_lineup_clean', 'star_p_fake',
                'star_max_sig_g', 'star_E_expected']
v = v.merge(keep, on='tic', how='left')
v['star_in_top15'] = v.star_rank <= 15
v = v.sort_values(['star_rank', 'in_lineup', 'sig_g'], ascending=[True, False, False])
v.to_csv(L.TEAM / 'single_faint_visits.csv', index=False)
print(v.shape)
print(v.columns.tolist())
print('top15 rows', int(v.star_in_top15.sum()))
