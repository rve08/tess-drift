import pandas as pd, numpy as np, glob
f=glob.glob('teams/deepseek2/cache/triple_eclipses_gaia/epoch_csv/*.csv')[1]
x=pd.read_csv(f, low_memory=False)
print(f, x.shape)
print(list(x.columns))
for c in ['g_obs_time','g_mag','g_flux','g_flux_error','g_flux_over_error','bp_mag','bp_flux_error','rp_mag','rp_flux_error','transit_acq_flags','transit_proc_flags','phot_ccd_proc_flags','xp_ccd_info_flags']:
    if c in x.columns:
        print('---',c, x[c].dtype)
        print(x[c].head(4).tolist())
print('flag uniques')
for c in ['transit_acq_flags','transit_proc_flags','xp_ccd_info_flags']:
    if c in x.columns:
        print(c, x[c].value_counts(dropna=False).head(15).to_dict())
def parse(s):
    try: return np.array([int(v) for v in str(s).strip('()').split(',') if v.strip()])
    except Exception: return np.array([])
arr=[parse(s) for s in x.phot_ccd_proc_flags]
ok=[a for a in arr if a.size]
print('ccd lens', sorted(set(len(a) for a in ok))[:10], 'nonzero visits', sum(a.max()>0 for a in ok), 'of', len(ok))
from collections import Counter
cc=Counter(int(v) for a in ok for v in a if v)
print('ccd flag values',cc.most_common(20))
print('rows',len(x),'g err median', np.nanmedian(x.g_flux_error/x.g_flux*1.0857), 'g mag std', x.g_mag.std())
print(x[['g_mag','bp_mag','rp_mag']].describe().round(3).to_string())
print('null counts', x[['g_mag','bp_mag','rp_mag']].isna().sum().to_dict())
