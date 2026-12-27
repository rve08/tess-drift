import pandas as pd,numpy as np
d=pd.read_csv('teams/deepseek2/v498_eclipse_times_pdcsap.csv')
for (pn,ty),dd in d.groupby(['pair','type']):
    print(pn,ty)
    for s,x in dd.groupby('sector'):
        t=x.time_btjd.to_numpy(); n=x.cycle.to_numpy(float)
        if len(t)>2:
            co=np.polyfit(n,t,1); rr=(t-np.polyval(co,n))*86400
            print('  sector',s,'n',len(x),'rms',round(rr.std(),1),'range',round(np.ptp(rr),0))
        else: print('  sector',s,'n',len(x))
