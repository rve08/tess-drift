import pandas as pd,numpy as np
for tic in ['238878215','76748236']:
 for prov in ['TESS-SPOC','QLP']:
    f=f'teams/deepseek2/lead_{tic}_{prov}_shifts.csv'; d=pd.read_csv(f)
    n=d.nrep.to_numpy(float); t=d.t_primary.to_numpy(float); sig=d.err_sec.to_numpy(float)
    X=np.c_[np.ones_like(n),n]
    q,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None); r=(t-X@q)*86400
    print('\n',tic,prov,'n',len(d),'Pfit %.9f'%q[1],'T0 %.5f'%q[0],'rms %.1f s'%r.std())
    print(pd.DataFrame({'sec':d.sector,'N':d.nrep.astype(int),'t':t.round(3),'oc_s':r.round(1),'err_s':sig.round(1)}).to_string(index=False))
    # quadratic fit
    X2=np.c_[np.ones_like(n),n,n*n]; q2,*_=np.linalg.lstsq(X2/sig[:,None],t/sig,rcond=None); r2=(t-X2@q2)*86400
    print('quad rms %.1f; coeff c2(s/day?)'%r2.std(),q2, 'c2 in s per day^2 ->',q2[2]*86400)
