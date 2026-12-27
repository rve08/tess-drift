import pandas as pd, numpy as np
import sfv_lib as L
d = pd.read_csv(L.OUT / 'top400_usable.csv')
r = d[(d.P > 300)].iloc[0]
print(r[['gaia_dr4','tic','P','pair_lap_d','G']].to_dict())
st = L.load_epoch(int(r.gaia_dr4))
print('n', len(st['t']), 'warn', st['warn'].sum(), 'bp ok', st['bp_ok'].sum(), 'rp ok', st['rp_ok'].sum())
df, f = L.faint_visits(st, float(r.pair_lap_d), float(r.Tp_btjd))
print('s_g', df.s_g.iloc[0], 's_bp', df.s_bp.iloc[0], 's_rp', df.s_rp.iloc[0], 'nfaint', len(f))
print(df[['t_btjd','g_mag','res_g','res_bp','res_rp','warning']].head(5).round(4).to_string())
print(df.res_g.describe().round(4).to_dict())
