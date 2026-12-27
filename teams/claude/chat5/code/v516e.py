# V516 Cam: the light outside the eclipses. Which orbit puts the closest approach where the light curve has its bump?
import sys,pickle;sys.path.insert(0,'code')
from v516c import *
def curve(n=240):
    X,Y=[],[]
    for s,t,y,c in R:
        x=((t-T0)/P)%1;k=(np.minimum(x,1-x)>.028)&(np.abs(x-.6225)>.03)
        # slow drifts of the telescope: one straight line per orbit of the pair
        n_=np.floor((t-T0)/P).astype(int)
        for e in np.unique(n_):
            j=k&(n_==e)
            if j.sum()<1500:continue
            X.append(x[j]);Y.append((np.full(j.sum(),e),t[j],y[j]))
    x=np.concatenate(X);t=np.concatenate([a[1] for a in Y]);y=np.concatenate([a[2] for a in Y]);g=np.concatenate([np.full(len(a[0]),i) for i,a in enumerate(Y)]);z=np.zeros(len(y));m=np.zeros(n)
    for it in range(6):
        for i in range(len(Y)):
            j=g==i;q=np.polyfit(t[j]-t[j][0],y[j]/(1+m[np.minimum((x[j]*n).astype(int),n-1)]),1);z[j]=y[j]/np.polyval(q,t[j]-t[j][0])-1
        b=np.minimum((x*n).astype(int),n-1);m=np.array([np.median(z[b==k]) if (b==k).sum()>20 else 0. for k in range(n)]);m-=m[m!=0].mean()
    e=np.array([1.25*z[b==k].std()/np.sqrt((b==k).sum()) if (b==k).sum()>20 else np.nan for k in range(n)]);return (np.arange(n)+.5)/n,m,e
if __name__=='__main__':
    ph,m,er=curve();k=np.isfinite(er);ph,m,er=ph[k],m[k],np.hypot(er[k],3e-5);np.savez('out/v516_outside.npz',ph=ph,m=m,e=er)
    def heart(h,ec,inc,lin=True):
        """tidal stretch, heating and beaming of two stars on this orbit: three free sizes"""
        e=np.hypot(ec,h);w=np.arctan2(h,ec);M=Mconj(np.pi/2-w,e)+2*np.pi*ph;E=kep(M,e);nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));r=1-e*np.cos(E);si=np.sin(inc);u=nu+w-np.pi/2      # u=0 at the main eclipse
        T=(1-3*si**2*np.cos(u)**2)/r**3;H1=(1-si*np.cos(u))/r**2;H2=(1+si*np.cos(u))/r**2;V=np.cos(nu+w)+e*np.cos(w);return np.stack([np.ones_like(ph),T,H1,H2,V],1)
    B=[]
    for h in np.arange(-.3,.62,.02):
        ec=ecos(h,.6225);A=heart(h,ec,np.radians(82 if h>.1 else 87));q=np.linalg.lstsq(A/er[:,None],m/er,rcond=None)[0];c=(((m-A@q)/er)**2).sum();B.append((h,c,q));
    c0=((m/er)**2).sum();print('no model:',round(c0),'points',len(ph));print(' '.join('%+.2f:%d'%(h,c) for h,c,_ in B));h,c,q=min(B,key=lambda b:b[1]);print('best e sin w from the light outside eclipse: %.2f (chi2 %.0f)'%(h,c),'sizes (ppm)',(1e6*q).round())
