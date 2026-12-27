import csv,numpy as np
from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
import astropy.units as u
R=list(csv.DictReader(open('ztf.csv')));loc=EarthLocation.of_site('Palomar') if False else EarthLocation.from_geodetic(-116.86*u.deg,33.36*u.deg,1700*u.m);st=SkyCoord(126.19113,84.01316,unit='deg')
T=Time([float(r['mjd'])+float(r['exptime'])/172800 for r in R],format='mjd',scale='utc',location=loc);t=(T.tdb+T.light_travel_time(st)).jd-2457000;m=np.array([float(r['mag']) for r in R]);g=np.array([r['oid'] for r in R]);e=np.array([float(r['magerr']) for r in R]);y=m.copy();s=np.ones(len(m))
for o in set(g):k=g==o;y[k]-=np.median(m[k]);s[k]=max(1.4826*np.median(np.abs(y[k])),.008)
ok=np.array([(g==o).sum()>=20 for o in g]);t,y,s,m,f=t[ok],y[ok],s[ok],m[ok],np.array([r['filtercode'] for r in R])[ok];print('ZTF points',len(t),{q:int((f==q).sum()) for q in set(f)},'scatter',np.round(np.median(s),3),'span',t.min(),t.max());d=y>5*s;d&=y>.1;print('faint points (>0.1 mag and >5 sigma):',d.sum())
nights=np.unique(np.floor(t[d]));print('on',len(nights),'nights')
# my own box search on the faint fraction, 0.4-20 d, blind
F=np.arange(1/20,1/.4,2e-6*4);best=[];w=1/s**2;yy=np.clip(y,-.1,.8);tot=(w*yy).sum();W=w.sum()
nb=200
for fr in F:
    b=((t*fr)%1*nb).astype(int);a=np.bincount(b,w*yy,nb);c=np.bincount(b,w,nb);a3=a+np.roll(a,1)+np.roll(a,2);c3=c+np.roll(c,1)+np.roll(c,2);sr=np.where(c3>0,a3**2/np.maximum(c3,1e-9)/(1-np.minimum(c3/W,.9)),0);sr=np.where(a3>0,sr,0);best.append(sr.max())
best=np.array(best);o=np.argsort(-best);pk=[]
for i in o:
    if all(abs(F[i]/q-1)>.002 for q in pk):pk.append(F[i])
    if len(pk)==8:break
print('best periods',[(round(1/q,5),round(best[np.argmin(abs(F-q))])) for q in pk])
P,T0=8.809943,2747.8361
def phase(t,P=P):return ((t-T0)/P+.25)%1-.25
p=phase(t);hw=1.75/24/P
for n,c in(('main',0.),('second',.4822)):
    k=np.abs(p-c)<hw*.5;print(n,'points near middle',k.sum(),'median drop',np.round(np.median(y[k]),3) if k.any() else None,'values',np.round(np.sort(y[k])[::-1][:12],2))
k=(np.abs(p)>hw*1.3)&(np.abs(p-.4822)>hw*1.3);print('outside: n',k.sum(),'faint points there',int((d&k).sum()),'expected inside window',int(d.sum()-(d&k).sum()))
z=((t-T0)/P);n=np.floor(z+.25).astype(int)
for nme,c in(('main',0.),('second',.4822)):
    q=np.abs(p-c)<hw*.6;print(nme,'even cycles',np.round(np.median(y[q&(n%2==0)]),2) if (q&(n%2==0)).any() else '-',int((q&(n%2==0)).sum()),'odd',np.round(np.median(y[q&(n%2==1)]),2) if (q&(n%2==1)).any() else '-',int((q&(n%2==1)).sum()))
np.savez('z.npz',t=t,y=y,s=s,f=f)
