import numpy as np,pandas as pd
d=pd.read_csv('teams/deepseek2/v498_eclipse_times_pdcsap.csv')
# per sector mean delta and sem, then per type convert to time
for (pn,ty),dd in d.groupby(['pair','type']):
    print('===',pn,ty)
    for s,x in dd.groupby('sector'):
        w=x.delta_phase.to_numpy(); n=len(w)
        print(s,'n',n,'mean_delta_sec',round(w.mean()* (3.484806 if pn=='A' else 1.438457)*86400,1),'sem_sec',round(w.std(ddof=1)/np.sqrt(n)* (3.484806 if pn=='A' else 1.438457)*86400,1) if n>1 else np.nan)
