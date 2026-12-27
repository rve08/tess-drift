import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np, pandas as pd
import oc_fit as of
o=of.ORBITS['own_epoch_astrometry']
for fn in ['tess_oc_pdcsap.csv','tess_oc_sap.csv']:
    df=pd.read_csv('teams/deepseek2/'+fn); t=df.time_btjd.to_numpy(float); y=df.oc_seconds.to_numpy(float); sig=df.err_seconds.to_numpy(float)
    z=of.simple_kepler_model(t,o['P'],o['e'],o['tp'],o['omega'],o['i'],o['a0'],o['plx'])
    tm=t.mean(); X=np.c_[np.ones_like(t),t-tm,z]
    q,*_=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None); r=y-X@q; chi2=np.sum((r/sig)**2)
    print(fn,'scale %.3f chi2 %.1f rms %.1f'%(q[2],chi2,r.std()),'ptp',np.ptp(y))
    if 'pdcsap' in fn: pdc=df.set_index(['sector','type']).oc_seconds
    else:
        sap=df.set_index(['sector','type']).oc_seconds
        j=pd.concat([pdc,sap],axis=1,keys=['pdc','sap']).dropna(); print('corr',j.pdc.corr(j.sap),'rms diff',(j.pdc-j.sap).std())
