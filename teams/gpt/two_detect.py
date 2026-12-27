from two_light import *
from v548 import waves,fit,LombScargle,D
from measure import mad,shape,fold
def gather(tic,raw=False):
    for k in pick(tic):
        t,y,c=curve(k,raw)
        yield k[1],t,y,c
def base(t,y,p,c):
    phase=t/p%1
    x=(t-t.mean())/14
    N= min(55,round(.44*p/c))
    X=np.column_stack([waves(phase,np.arange(1,N+1)),x[:,None]*waves(phase,np.arange(1,16)),np.vander(x,4),np.maximum(0,x[:,None]-np.arange(-.85,.9,.13))**3])
    ok=np.ones(len(x),bool)
    for i in range(3):
        r=y-1-X@fit(X[ok],y[ok]-1)
        ok=abs(r)<max(.00008,7*mad(r[ok]))
    return X,r,ok
def detect(tic):
    P=1.7785 if tic==ids[0] else 1.6975
    a=list(gather(tic))
    t,y,c=np.hstack([z[1] for z in a]),np.hstack([z[2] for z in a]),a[0][-1]
    sub=np.arange(0,len(t),5)
    freq=np.linspace(2/P-.005,2/P+.005,501)
    power=LombScargle(t[sub],np.clip(y[sub],.7,1.05)).power(freq)
    p=2/freq[power.argmax()]
    print(tic,len(a),p,flush=True)
    b=np.bincount((t/p%1*200).astype(int),y)/np.bincount((t/p%1*200).astype(int))
    ep=(int(t.min()/p)+np.argmin(b)/200)*p
    print('raw',ep,np.round((b[::5]-1)*1000,1))
    folded=fold({s:(t,y,np.full(len(t),.0002)) for s,t,y,c in a},ep,p)
    for k in 'ps':
        try:print(k,shape(folded,k))
        except Exception as e:print(e)
    freq=np.arange(2,100,.002)
    spectra=[]
    for s,t,y,c in a:
        X,r,ok=base(t,y,p,c)
        if c*86400>400:continue
        L=LombScargle(t[ok],r[ok])
        amp=np.sqrt(4*L.power(freq,method='fast',normalization='psd')/ok.sum())
        spectra.append(amp)
    a=np.median(spectra,axis=0)*1e6
    peaks=find_peaks(a,distance=22)[0]
    for i in sorted(peaks,key=lambda i:-a[i])[:19]:
        print('%9.4f %6.1f %6.1f %7.4f'%(freq[i],a[i],a[i]/np.median(a[abs(freq-freq[i])<1.5]),freq[i]-round(freq[i]*p)/p))
if __name__=='__main__':
    for tic in ids:detect(tic)
