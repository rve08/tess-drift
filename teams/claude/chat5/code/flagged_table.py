import sys,json;sys.path.insert(0,'code')
from common import *
R=json.load(open('out/flagged_run.json'));d=pd.DataFrame([{k:v for k,v in r.items() if not k.startswith('_')} for r in R]);d=d.merge(FL[['tic','peak_to_peak_s','median_err_s']],on='tic');d=d.sort_values(['strong','peak_to_peak_s'],ascending=False)
pd.set_option('display.width',260);pd.set_option('display.max_rows',200);pd.set_option('display.max_columns',60)
print(d.cls.value_counts());print(pd.crosstab(d.strong,d.cls))
def f(r,k):return '' if not r.get(f'n{k}') else f"{r[f'delay{k}_s']:.0f}±{r[f'err{k}_s']:.0f}{'' if r[f'good{k}'] else '?'}"
for k in range(1,7):d[f'y{k}']=[f(r,k) for r in d.to_dict('records')]
d['P_t']=[f"{a:.0f} ({b:.0f}-{c:.0f})" if a==a else '' for a,b,c in zip(d.Pout_tess,d.Pout_tess_lo,d.Pout_tess_hi)];d['P_b']=[f"{a:.0f} ({b:.0f}-{c:.0f})" if a==a else '' for a,b,c in zip(d.Pout_both,d.Pout_both_lo,d.Pout_both_hi)]
print(d[['tic','class','strong','period_d','peak_to_peak_s','n_pre','scale_p','jit','y1','y2','y3','y4','y5','y6','Z_S','Z_R','Z_D','Z_W','alive','cls','P_t','P_b']].to_string(index=False));d.to_csv('out/flagged_table.csv',index=False)
