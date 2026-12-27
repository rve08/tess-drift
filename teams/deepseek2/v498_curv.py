import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import v498_analysis as va
D=pd.read_csv('teams/deepseek2/v498_oc_eclmean.csv')
for pn,sc,dc in [('A',-761.2,342.9),('B',1188.2,271.4)]:
    q=D[D.pair==pn]; print(pn)
    for sec,x in q.groupby('sector'):
        t0=x.time_btjd.mean(); t=np.linspace(t0-13.5,t0+13.5,200); G,M=va.shapes(t); pred=sc*G+dc*M
        co=np.polyfit(t,pred,1); rr=pred-np.polyval(co,t)
        print(sec,'rms after linear %.1f ptp %.1f'%(rr.std(),np.ptp(rr)))
