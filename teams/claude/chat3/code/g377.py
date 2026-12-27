import csv,numpy as np,glob
from astropy.io import fits
P=2.5221279;T0=1765.93534
# refine clock with TESS sector delays
q=np.genfromtxt('../hunt/out2/times/377278259.csv',delimiter=',',skip_header=1);c,o=np.polyfit(q[:,1]-2600,q[:,2],1);print('clock residuals s',np.round(q[:,2]-c*(q[:,1]-2600)-o,1));P2=P*(1+c/86400);
def ph(t):   # days from eclipse centre
    t=t-(c*(t-2600)+o)/86400;return ((t-T0)/P+.5)%1*P-.5*P
# TESS folded shape early (S17,18,24) and late (S77,78), PDCSAP, no local trend removed except a polynomial outside
def shape(S):
    X,Y=[],[]
    for s in S:
        d=fits.open(f'../hunt/lc/377278259_{s}.fits')[1].data;k=(d['QUALITY']==0)&np.isfinite(d['PDCSAP_FLUX'])&np.isfinite(d['TIME']);t=d['TIME'][k].astype(float);y=d['PDCSAP_FLUX'][k].astype(float);X.append(ph(t));Y.append(y/np.median(y))
    X=np.concatenate(X);Y=np.concatenate(Y);b=np.linspace(-P/2,P/2,505);i=np.digitize(X,b)-1;return (b[1:]+b[:-1])/2,np.array([np.median(Y[i==j]) if (i==j).sum()>3 else np.nan for j in range(504)])
A={k:shape(S) for k,S in(('2019-20',(17,18,24)),('2022',(57,58)),('2024',(77,78)))}
a=np.array([(float(r['g_obs_time'])-1802.5,float(r['g_flux']),float(r['g_flux_error'])) for r in csv.DictReader(open('2213047255786256000_EPOCH_PHOTOMETRY.csv')) if r['g_flux'] not in('','NaN')]);x=ph(a[:,0]);m=np.median(a[:,1]);y=a[:,1]/m
for k,(b,s) in A.items():
    g=np.isfinite(s);f=np.interp(x,b[g],s[g]);i=abs(x)<.055
    # model: y = z*(oot shape)*(1 - k*depthshape); use trend from out-of-eclipse interpolation
    oo=(abs(b)>.06)&(abs(b)<.25)&g;pq=np.polyfit(b[oo],s[oo],4);dep=np.where(abs(x)<.06,np.polyval(pq,x)-f,0);base=np.where(abs(x)<.06,np.polyval(pq,x),f);M=np.c_[base,-dep];w=1/np.hypot(a[:,2]/m,.0025)
    for lab,sel in(('all Gaia',np.ones(len(x),bool)),('before 2017.5',a[:,0]<936),('after 2017.5',a[:,0]>=936)):
        W=w[sel];co=np.linalg.lstsq(M[sel]*W[:,None],y[sel]*W,rcond=None)[0];r=(y[sel]-M[sel]@co)*W;C=np.linalg.inv((M[sel]*W[:,None]).T@(M[sel]*W[:,None]))*max(1,r@r/(sel.sum()-2));print('template',k,'max depth %.4f'%np.nanmax(np.where(abs(b)<.06,np.polyval(pq,b)-s,0)),lab,'n in eclipse',(i&sel).sum(),'depth relative to template %.3f +- %.3f'%(co[1]/co[0],C[1,1]**.5),'chi2r %.2f'%(r@r/(sel.sum()-2)))
print(sorted([(round(x[j]*24,2),round(y[j],4),round(a[j,0])) for j in np.where(abs(x)<.07)[0]]))
