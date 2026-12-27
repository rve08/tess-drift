"""Exploration of TESS aperture light curves for 66-ds2-a (no rule changes)."""
import numpy as np, pandas as pd
from pathlib import Path
G=Path('teams/gpt')
OUT=Path('teams/deepseek2/cache/contact_weight'); OUT.mkdir(parents=True,exist_ok=True)
for s in (19,59):
    d=pd.read_csv(G/f'contact_{s}.csv')
    d['t']=d.btjd
    print('\nSECTOR',s,'N',len(d),'t',d.t.min(),d.t.max())
    for col in ['r1','r15','r21']:
        y=d[col].values
        print(col,'median',np.median(y),'MAD',1.4826*np.median(np.abs(y-np.median(y))),'range',np.percentile(y,[0.5,1,5,50,95,99,99.5]))
    if s==19:
        q=d[(d.t>1818)&(d.t<1820.5)]
        print('dip region rows',len(q),'every ~20')
        print(q.iloc[::20][['t','sky','r15']].to_string(index=False))
    # gaps >0.05 d
    dt=np.diff(d.t.values)
    print('gaps >0.02d',[(round(d.t.iloc[i],3),round(dt[i],3)) for i in np.where(dt>0.02)[0]][:20])
    # simple binned phase profile after highpass-ish linear baseline and mask dip
    P=0.25804767
    for col in ['r1','r15','r21']:
        y=d[col].values.astype(float)
        t=d.t.values
        mask=np.ones(len(t),bool)
        if s==19: mask &= ~((t>1818.55)&(t<1819.78))
        t0=1819.0 if s==19 else 2920.0
        ph=2*np.pi*(t-t0)/P
        # harmonic fit 5 + cubic trend, iter clip
        X=np.column_stack([np.ones_like(t), (t-t.mean())/10, ((t-t.mean())/10)**2,(((t-t.mean())/10))**3]+[f(k*ph) for k in range(1,7) for f in (np.cos,np.sin)])
        keep=mask.copy()
        for _ in range(4):
            co=np.linalg.lstsq(X[keep],y[keep],rcond=None)[0]
            r=y-X@co
            mad=1.4826*np.median(np.abs(r[keep]-np.median(r[keep])))
            keep=mask & (np.abs(r-np.median(r))<4*max(mad,1e-5))
        # evaluate harmonic part at median baseline
        XH=X.copy(); XH[:,:4]=0
        h=XH@co
        amps=np.hypot(co[4::2],co[5::2])
        print(col,'n',keep.sum(),'rms',np.std(r[keep]),'harm amps',np.round(amps,2),'ptp',round(np.ptp(h),2),'mean',round(np.mean(y[keep]),1),'rel ptp%',round(100*np.ptp(h)/np.mean(y[keep]),2))
