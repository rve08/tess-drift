import sys;sys.path.insert(0,'.')
import numpy as np,csv,urllib.request,os
from astropy.io import fits;from scipy.ndimage import median_filter
H={r['tic']:r for r in csv.DictReader(open('hunt_stars.csv'))};t='55746262';K=H[t]['files'].split(' ');K=[K[i] for i in np.unique(np.linspace(0,len(K)-1,14).round().astype(int))];P,T0=3.805843,.6692;E=[];X=[];Y=[]
os.makedirs('lc',exist_ok=True)
for k in K:
    b,a,c=k.split(':');f=f'lc/{t}_{b}.fits'
    if not os.path.exists(f):open(f,'wb').write(urllib.request.urlopen(f'https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:TESS/product/tess{a}-s{int(b):04d}-{int(t):016d}-{c}-s_lc.fits',timeout=120).read())
    d=fits.open(f)[1].data;q=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME']);tt=d['TIME'][q].astype(float);y=d['PDCSAP_FLUX'][q].astype(float);y/=np.median(y)
    ph=((tt-T0)/P+.25)%1-.25;X.append(tt);Y.append(y/median_filter(y,601))
    for n in np.unique(np.round((tt-T0)/P)):
        for off,lab in((0,'pri'),(.5,'sec')):
            c0=T0+(n+off)*P;h=(tt-c0)*24;o=(abs(h)>1.1)&(abs(h)<4);i=abs(h)<.4
            if i.sum()<20 or o.sum()<130:continue
            pf=np.polyfit(h[o],y[o],3);E.append((lab,int(n),c0,1-np.mean(y[i]/np.polyval(pf,h[i])),int(b)))
for lab in('pri','sec'):
    for par in(0,1):
        v=np.array([e[3] for e in E if e[0]==lab and e[1]%2==par]);print(lab,'odd' if par else 'even',len(v),'depth %.5f +- %.5f'%(v.mean(),v.std(ddof=1)/len(v)**.5))
for a,b in((0,1000),(1000,2000),(2000,2700),(2700,3500),(3500,5000)):
    v=np.array([e[3] for e in E if e[0]=='pri' and a<=e[2]<b])
    if len(v)>3:print('years',a,b,len(v),'%.5f +- %.5f'%(v.mean(),v.std(ddof=1)/len(v)**.5))
tt=np.concatenate(X);y=np.concatenate(Y);h=((tt-T0)/P+.5)%1*P*24-.5*P*24;b=np.arange(-2.4,2.5,.2);print([(round((b[i]+b[i+1])/2,1),round(1e4*(1-np.mean(y[(h>b[i])&(h<b[i+1])])),1)) for i in range(len(b)-1)])
