# own aperture photometry (round aperture at the star's sky position, sub-pixel edges, own background) from 2-minute pixel files and full-frame cutouts; one eclipse shape for all sectors
import numpy as np,glob,re,sys,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.optimize import least_squares
RA,DE=343.1631510,67.1783817; P=2.5221279; T0=1765.93534
def light(kind,s,R):
    f=f'tp/{s}.fits' if kind=='tp' else glob.glob(f'ffi/tess-s{s:04d}-*')[0]; h=fits.open(f); d=h[1].data; F=d['FLUX'].astype(float)
    if kind=='tp': F=F+d['FLUX_BKG']
    t=d['TIME'].astype(float); q=d['QUALITY']; bad=(q&(1|2|4|8|16|32|128|512|1024|2048|4096|8192|16384))>0; ok=~bad&np.isfinite(t)&np.isfinite(F).all((1,2)) if kind=='tp' else ~bad&np.isfinite(t); t,F=t[ok],F[ok]; w=WCS(h[2].header); x,y=w.all_world2pix(RA,DE,0); ny,nx=F.shape[1:]; yy,xx=np.indices((ny,nx)); g=(np.arange(10)+.5)/10-.5
    W=np.zeros((ny,nx))
    for a in g:
        for b in g: W+=np.hypot(xx+a-x,yy+b-y)<R
    W/=100; r=np.hypot(xx-x,yy-y); M=np.nanmedian(F,0); o=r>4.2; lim=np.nanpercentile(M[o],35); bg=o&(M<=lim); B=np.nanmedian(F[:,bg],1); L=(np.nan_to_num(F)*W).sum((1,2))-B*W.sum(); ex=np.median(np.diff(t)); return t,L/np.median(L),ex,x,y
def shape(x,w,g,ex):
    z=0
    for a in (-.4,-.2,0,.2,.4): z=z+np.exp(-(np.abs((x+a*ex)/w))**g)
    return z/5
def eclipses(t,y,ex,T,g,win=.17):
    n=np.round((t-T)/P); E=[]
    for k in np.unique(n):
        x=t-T-k*P; m=(n==k)&(np.abs(x)<win); X,Y=x[m],y[m]
        need=.6*2*win/ex
        if m.sum()<need or (np.abs(X)<.025).sum()<.05/ex*.7 or (X<-.09).sum()<.08/ex*.5 or (X>.09).sum()<.08/ex*.5: continue
        def r(p,full=False): A=np.vander(X,3)*(1-p[1]*shape(X-p[0],p[2],g,ex))[:,None]; c,*_=np.linalg.lstsq(A,Y,rcond=None); return (Y-A@c)*1e3
        q=least_squares(r,[0,.035,.055],loss='soft_l1',x_scale=[.002,.003,.003]); s=np.std(q.fun); keep=np.abs(q.fun)<5*s; X,Y=X[keep],Y[keep]; q=least_squares(r,q.x,x_scale=[.002,.003,.003]); s=np.std(q.fun); C=np.linalg.inv(q.jac.T@q.jac)*s*s; E.append((k,q.x[0]*86400,q.x[1]*100,q.x[2]*24*np.log(2)**(1/g),*np.sqrt(np.diag(C))*[86400,100,24*np.log(2)**(1/g)],s))
    return np.array(E)
def summ(E):
    o=[]
    for i,j in ((1,4),(2,5),(3,6)):
        w=1/E[:,j]**2; m=(w*E[:,i]).sum()/w.sum(); k=max(1,(w*(E[:,i]-m)**2).sum()/max(len(E)-1,1)); o+=[m,np.sqrt(k/w.sum())]
    return o
def squareness():
    best=[]
    t,y,ex,*_=light('tp',57,2.0)
    for g in (1.8,2,2.2,2.5,2.8,3.2,4):
        n=np.round((t-T0)/P); c=0
        for k in np.unique(n):
            x=t-T0-k*P; m=(n==k)&(np.abs(x)<.17)
            if m.sum()<200: continue
            X,Y=x[m],y[m]
            def r(p): A=np.vander(X,3)*(1-p[1]*shape(X-p[0],p[2],g,ex))[:,None]; a,*_=np.linalg.lstsq(A,Y,rcond=None); return (Y-A@a)*1e3
            c+=2*least_squares(r,[0,.035,.055],loss='soft_l1',x_scale=[.002,.003,.003]).cost
        best.append((c,g))
    return min(best)[1],best
if __name__=='__main__':
    g,b=squareness(); print('squareness',g,[(round(c),z) for c,z in b]); out=[]
    for R in (2.0,1.5,2.8):
        print('aperture radius',R,'pixels')
        for kind,S in (('tp',(17,18,24,57,58,77,78)),('ffi',(57,58,77,78,84,85))):
            for s in S:
                t,y,ex,px,py=light(kind,s,R); rows=[]
                for nm,T in (('main',T0),('second',T0+P/2)):
                    E=eclipses(t,y,ex,T,g); 
                    if len(E)<2: print('  ',kind,s,nm,'too few',len(E)); continue
                    q=summ(E); rows.append('%s n%d late %.0f+-%.0f s depth %.3f+-%.3f%% half width %.4f+-%.4f h'%(nm,len(E),*q)); out.append((R,kind=='ffi',s,nm=='second',np.median(t),len(E),*q))
                print('  %-3s S%d exp %.0fs | '%(kind,s,ex*86400)+' | '.join(rows),flush=True)
    np.save('phot.npy',np.array(out,float))
