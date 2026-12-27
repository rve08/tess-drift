import pandas as pd, numpy as np, os
B='teams/deepseek2/cache/triple_eclipses_gaia/'
d=pd.read_csv(B+'gaia_dates_1554.csv')
top=pd.read_csv(B+'top400_usable.csv')
print('1554 P stats', d.P.describe().round(2).to_dict())
for lim in [50,100,150,200,250,300,400,500]:
    print('P <',lim, (d.P<lim).sum(), 'of which in top400', (top.P<lim).sum())
have=set(int(x[:-4]) for x in os.listdir(B+'epoch_csv') if x.endswith('.csv'))
print('have epoch csv',len(have), 'overlap top',len(have & set(top.gaia_dr4.astype('int64'))))
print('P<300 and have', sum((d.P<300) & d.gaia_dr4.isin(have)))
print('P<300 and not have', sum((d.P<300) & ~d.gaia_dr4.isin(have)))
print('top400 P<300', (top.P<300).sum(), 'top400 P>=300', (top.P>=300).sum())
print(d[d.P<300].sort_values('P').head(15)[['gaia_dr4','tic','P','G','pair_lap_d','tilt','med_err_d']].to_string())
print('--- have but P>=300:')
print(top[top.P>=300][['gaia_dr4','tic','P','G']].head(10).to_string())
