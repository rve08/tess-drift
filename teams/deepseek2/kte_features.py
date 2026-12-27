"""Per-feature Gaia-shape scales with errors (for criterion iii)."""
import numpy as np
import pandas as pd
import kte_compare as K
import kte_clock as C

g, src = K.load_gaia()
shifts = pd.read_csv(K.SH, dtype={'tic': str})
res = pd.read_csv('teams/deepseek2/kill_the_eight_results.csv', dtype={'tic': str}).set_index('tic')
rows = []
for tic in K.TICS:
    sid = str(K.L.META[K.L.META.tic == tic].GAIA.iloc[0])
    row = K.pick_orbit(g, sid, K.CLAIMED[tic])
    ds = shifts[(shifts.tic.astype(str) == tic) & (shifts.flux == 'SAP_FLUX')].reset_index(drop=True)
    chunks = C.chunk_times(tic, 'SAP_FLUX', ds, float(ds.P_in.iloc[0]))
    pred = K.pred_curve(row, 2017.5, chunks)
    rec = dict(tic=tic, s_joint=float(res.loc[tic, 's_quad']))
    for ft in C.FEATS:
        sub = ds[ds.feature == ft].reset_index(drop=True)
        pp = pred[(ds.feature == ft).to_numpy()]
        ff = K.fit_pred(sub, pp, deg=2)
        rec[f's_{ft}'] = ff['s']; rec[f'err_{ft}'] = ff['s_err_nom']
        rec[f'nsig_{ft}'] = ff['s'] / ff['s_err_nom'] if ff['s_err_nom'] > 0 else np.nan
        rec[f'dchi2_{ft}'] = ff['dchi2']
        rec[f'same_sign_{ft}'] = np.sign(ff['s']) == np.sign(rec['s_joint'])
        rec[f'pass1sig_{ft}'] = rec[f'same_sign_{ft}'] and (abs(rec[f'nsig_{ft}']) > 1.0)
    rec['n_feat_pass'] = sum(bool(rec[f'pass1sig_{ft}']) for ft in C.FEATS)
    rows.append(rec)
    print(tic, 'joint', round(rec['s_joint'], 3), '| ',
          ' '.join(f"{ft}={rec[f's_{ft}']:.2f}+-{rec[f'err_{ft}']:.2f}({rec[f'nsig_{ft}']:.0f}sig)" for ft in C.FEATS),
          'pass', rec['n_feat_pass'], flush=True)
df = pd.DataFrame(rows)
df.to_csv('teams/deepseek2/kill_the_eight_features.csv', index=False)
print('saved features')
