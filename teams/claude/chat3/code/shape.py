"""Mean eclipse shape of TIC 32000625 from the 25 TESS two-minute sectors, after removing each sector's known delay and slow light variations."""
from orbit import *
import glob,json
from astropy.io import fits
J=fit()
PH=[];FL=[];SE=[]
for f in sorted(glob.glob('../raw/tess/*_lc.fits')):
    with fits.open(f) as h:
        d=h[1].data;s=h[0].header['SECTOR'];ok=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME'])
        T=d['TIME'][ok].astype(float);x=d['PDCSAP_FLUX'][ok].astype(float)
    x/=np.median(x);ph=((T-p0-delay(T,J)/86400)/PIN)%1
    ps=(s0-p0)/PIN%1
    ecl=(np.abs((ph+.5)%1-.5)<.095)|(np.abs((ph-ps+.5)%1-.5)<.095)
    # smooth trend + 2 harmonics on out-of-eclipse points, per orbit half
    for part in np.split(np.arange(len(T)),np.where(np.diff(T)>.5)[0]+1):
        if len(part)<800:continue
        u=(T[part]-T[part].mean())/np.ptp(T[part])*2;p=2*np.pi*ph[part]
        D=np.c_[np.ones_like(u),u,u**2,u**3,np.cos(p),np.sin(p),np.cos(2*p),np.sin(2*p)]
        o=~ecl[part];w=np.ones(o.sum(),bool)
        for _ in range(3):
            c=np.linalg.lstsq(D[o][w],x[part][o][w],rcond=None)[0];r=x[part][o]-D[o]@c;w=np.abs(r)<4*1.4826*np.median(np.abs(r))
        PH.append(ph[part]);FL.append(x[part]/(D@c));SE.append(np.full(len(part),s))
PH,FL,SE=map(np.concatenate,(PH,FL,SE));print(len(PH),'points',len(set(SE)),'sectors')
n=700;b=(PH*n).astype(int);S=np.array([np.median(FL[b==i]) for i in range(n)]);x=(np.arange(n)+.5)/n;mag=-2.5*np.log10(S)
def cut(center,h=.1):
    d=(x-center+.5)%1-.5;o=np.argsort(d);d=d[o];m=mag[o];k=np.abs(d)<h
    m=m-np.interp(d,[-.099,.099],[np.median(m[(d>-.1)&(d<-.09)]),np.median(m[(d<.1)&(d>.09)])]);return d[k],np.where(np.abs(d[k])<.093,m[k],0.)
ps=(s0-p0)/PIN%1
E=dict(p=cut(0.),s=cut(ps));print('secondary phase',ps)
for k,(d,m) in E.items():print(k,'depth %.4f mag'%m.max(),'half depth width +-%.4f phase'%(np.interp(.5*m.max(),m[:len(m)//2],d[:len(m)//2])),'centroid %.5f'%(np.sum(d*m)/np.sum(m)))
np.savez('shape.npz',pd=E['p'][0],pm=E['p'][1],sd=E['s'][0],sm=E['s'][1],ps=ps)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,a=plt.subplots(1,2,figsize=(11,3.6));a[0].plot(x,mag,lw=1);a[0].invert_yaxis();a[0].set_title('mean TESS curve (mag)')
for k in E:a[1].plot(*E[k],label=k)
a[1].invert_yaxis();a[1].legend();plt.tight_layout();plt.savefig('shape.png',dpi=80)
