import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import short_data as sd
for tic,P0 in [('249892331',3.0168),('143603179',2.8777)]:
    secs=sd.load(tic,'QLP',repair=True)
    T=np.concatenate([z['t'] for z in secs]);Y=np.concatenate([z['y'] for z in secs]);S=np.concatenate([np.full(len(z['t']),z['sector']) for z in secs])
    tt=T-T.mean()
    def stat(P,nbin=100):
        idx=np.minimum((((T/P)%1)*nbin).astype(int),nbin-1)
        cnt=np.bincount(idx,minlength=nbin); mean=np.bincount(idx,Y,nbin)/np.maximum(cnt,1)
        return np.sum((Y-mean[idx])**2)
    # coarse scan around P0 +-1.5%
    Ps=np.linspace(P0*0.985,P0*1.015,3001); vals=np.array([stat(P) for P in Ps]); i=np.argmin(vals)
    # refine
    Ps2=np.linspace(Ps[i]-0.0005,Ps[i]+0.0005,1001); vals2=np.array([stat(P,200) for P in Ps2]); i2=np.argmin(vals2)
    print('\n===',tic,'coarse P',Ps[i],'fine P',Ps2[i2],'stat',vals2[i2])
    P=Ps2[i2]; ph=(T/P)%1
    nbin=200; idx=np.minimum((ph*nbin).astype(int),nbin-1); prof=np.array([np.median(Y[idx==k]) if (idx==k).sum()>2 else np.nan for k in range(nbin)])
    print('global profile min flux',np.nanmin(prof),'at phases',np.round((np.argsort(prof)[:10]+.5)/nbin,3))
    # print local minima in smoothed profile around lowest
    for k in range(nbin):
        if np.isfinite(prof[k]) and prof[k]<0.99 and prof[k]<=np.nanmin(prof[max(0,k-3):min(nbin,k+4)]):
            print('  min phase %.3f flux %.4f'%((k+.5)/nbin,prof[k]))
    # print coarse profile
    print(' '.join('%.2f:%.3f'%(k/100,np.nanmedian(prof[k*2:k*2+2])) for k in range(0,100,4)))
