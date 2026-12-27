from d3_light import *
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
import csv
settings={'265613590':[(.002,.073,.070),(.4925,.073,.0032)],'55253556':[(-.010,.052,.059),(.481,.049,.0032)],'244685313':[(-.001,.048,.114),(.497,.052,.019)]}
def mad(x):return np.median(abs(x-np.median(x)))*1.4826
def profile(t,i,L,previous=()):
    P,T=init(t)
    ph,w,depth=settings[t][i]
    T+=ph*P
    q,y=np.hstack([np.array([q,y]) for q,y,c in L.values() if c<=200])
    cyc=np.rint((q-T)/P).astype(int)
    x=(q-T)-cyc*P
    if previous:
        offsets={v[3]:v[5]/D for v in previous}
        x-=np.array([offsets.get(v,np.nan) for v in cyc])
    keep=abs(x)<3*w
    x=x[keep]/w;y=y[keep]
    # smooth symmetric shape from high resolution eclipses
    centers=np.arange(0,2.81,.025)
    base=np.median(y[abs(x)>2.35])
    yy=np.array([np.median(y[abs(abs(x)-v)<.026]) for v in centers])
    h=gaussian_filter1d((base-yy)/depth,1.05)
    h[centers>2.2]*=np.clip((2.7-centers[centers>2.2])/.5,0,1)
    return CubicSpline(np.r_[-centers[:0:-1],centers],np.r_[h[:0:-1],h])
def events(t,i,L,prof,raw):
    P,T=init(t)
    ph,w,depth=settings[t][i]
    T+=ph*P
    for s,(q,y,cad) in L.items():
        cycles=np.rint((q-T)/P).astype(int)
        for n in np.unique(cycles):
            cen=T+n*P
            z=(q-cen)/w
            use=abs(z)<3.15
            if use.sum()<11 or not all(np.any((sign*z>.4)&(sign*z<1.6)) and np.any((sign*z>1.8)&(sign*z<3.15)) for sign in [-1,1]):continue
            u=z[use];v=y[use]
            grid=u[:,None]+(np.arange(13)-6)*cad/(13*D*w)
            sig=max(1e-5,mad(np.diff(v[abs(u)>2]))/np.sqrt(2))
            def resid(a):
                shape=prof(np.clip(grid-a[0],-2.8,2.8)).mean(axis=1)
                return (a[1]+a[2]*u+a[3]*u*u-depth*a[4]*shape-v)
            par=least_squares(resid,[0,1,0,0,1],max_nfev=24).x
            fit=least_squares(resid,par,loss='soft_l1',f_scale=sig*3,x_scale='jac')
            a=fit.x
            if abs(a[0])>.76 or a[4]<.16 or not fit.success:continue
            J=fit.jac
            h=np.linalg.pinv(J)[0]
            r=resid(a)
            scale=max(mad(r),sig)
            scores=h*np.clip(r,-4*scale,4*scale)
            cl=np.bincount(np.floor((u-u.min())/.28).astype(int),weights=scores)
            err=np.hypot(5,max(np.linalg.norm(h)*scale,np.linalg.norm(cl))*w*D)
            if err>800:continue
            yield [t,'ps'[i],s,n,cen+a[0]*w,a[0]*w*D,err,a[4]*depth,scale,len(u),cad]
if __name__=='__main__':
    for raw in [False,True]:
        with open('d3_'+('sap' if raw else 'main')+'.csv','w',newline='') as f:
            writer=csv.writer(f)
            writer.writerow('tic,type,sector,cycle,btjd,late,err,depth,scatter,n,cadence'.split(','))
            for t in sid:
                L=series(t)
                W=series(t,True) if raw else L
                for i in [0,1]:
                    r=[]
                    for _ in range(2):r=list(events(t,i,L,profile(t,i,L,r),False))
                    r=list(events(t,i,W,profile(t,i,L,r),raw))
                    writer.writerows(r);f.flush()
                    print(t,i,raw,len(r),np.round(np.percentile(np.array(r,dtype=object)[:,6].astype(float),[25,50,75]),1),flush=True)
