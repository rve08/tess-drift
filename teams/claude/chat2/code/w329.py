import sys;sys.path.insert(0,'/home/claude/rv/et');from r329 import *;from scipy.optimize import least_squares
def base(t,extra=()):
    X=[];g=np.r_[0,np.where(np.diff(t)>.7)[0]+1,len(t)]
    for a,b in zip(g[:-1],g[1:]):
        x=(t[a:b]-t[a:b].mean())/max(np.ptp(t[a:b])/2,.1);n=int(min(6,max(0,np.ptp(t[a:b])//2)))
        for k in range(n+1): c=np.zeros(len(t));c[a:b]=np.polynomial.legendre.legval(x,[0]*k+[1]);X.append(c)
    for P,T in((PA,TA),(PB,TB)):
        for k in(1,2,3): X+=[np.cos(2*np.pi*k*(t-T)/P),np.sin(2*np.pi*k*(t-T)/P)]
    for f in extra: X+=[np.cos(2*np.pi*f*t),np.sin(2*np.pi*f*t)]
    return np.array(X).T
SM=np.linspace(-.5,.5,7)*30/1440
def prof(x,w): return np.mean([np.clip(1-((x+s)/w)**2,0,None)**1.5 for s in SM],0)   # grazing-type dip seen through 30-minute exposures
def shapes(t,wA,wB,dA,dB): return np.array([-prof(ph(t,P,T+d,h)*P,w) for P,T,w,d in((PA,TA,wA,dA),(PB,TB,wB,dB)) for h in(0,.5)]).T
def one(s,src,col=None,nx=8,crow=None):
    t,y,c=raw(s,src,col);t,y=bin30(t,y);ex=[];k=np.ones(len(t),bool);p=np.array([.06,.075,0.,0.])
    def solve(p,ex,k,full=False):
        X=np.c_[base(t,ex),shapes(t,*p)];q=np.linalg.lstsq(X[k],y[k],rcond=None)[0];r=y-X@q;return (r,q,X) if full else r[k]
    lo,hi=[.02,.03,-.03,-.03],[.12,.14,.03,.03]
    for it in range(nx+1):
        r=least_squares(lambda q:solve(q,ex,k)*1e3,p,x_scale=[.01,.01,.005,.005],bounds=(lo,hi));p=r.x;R,q,X=solve(p,ex,k,True);sd=1.48*np.median(abs(R[k]));k=abs(R)<4.5*sd
        if it<nx:
            fr=np.arange(.15,12,.01);a=np.array([abs(np.exp(-2j*np.pi*f*t[k])@R[k])*2/k.sum() for f in fr]);
            for f0 in ex+[j/P for P in(PA,PB) for j in(1,2,3)]: a[abs(fr-f0)<.5/np.ptp(t)]=0
            if a.max()<4*np.median(a): break
            ex=ex+[fr[a.argmax()]]
    return t,y,p,ex,k,solve
if __name__=='__main__':
    rng=np.random.default_rng(0);out={}
    for src2,lab in((None,'raw light (SAP)'),('QLP','other light product (QLP)')):
        print('\n',lab)
        for s,src in S:
            try: t,y,p,ex,k,solve=one(s,src2 or src)
            except Exception as e: print(s,repr(e)[:60]);continue
            R,q,X=solve(p,ex,k,True);d=q[-4:];fit=X@q;B=[];day=np.floor(t/1.0).astype(int);u=np.unique(day)
            for _ in range(60):   # residuals of whole days moved around
                e=np.zeros(len(t));sh=dict(zip(u,rng.permutation(u)))
                for a in u:
                    i=np.where(day==a)[0];j=np.where(day==sh[a])[0];m=min(len(i),len(j));e[i[:m]]=np.where(k[j[:m]],R[j[:m]],0)
                y2=fit+e;f=lambda pp:(lambda Xk:(y2[k]-Xk@np.linalg.lstsq(Xk,y2[k],rcond=None)[0])*1e3)(np.c_[base(t,ex),shapes(t,*pp)][k])
                r2=least_squares(f,p,x_scale=[.01,.01,.005,.005],bounds=([.02,.03,-.03,-.03],[.12,.14,.03,.03]),max_nfev=12);Xk=np.c_[base(t,ex),shapes(t,*r2.x)][k];B.append(np.r_[np.linalg.lstsq(Xk,y2[k],rcond=None)[0][-4:],r2.x])
            B=np.array(B).std(0);out[lab,s]=(t.mean(),d,B,p);print('S%d %.1f | A main %.2f+-%.2f second %.2f+-%.2f half-length %.2f+-%.2f h | B main %.2f+-%.2f second %.2f+-%.2f half-length %.2f+-%.2f h | shift A %.1f+-%.1f B %.1f+-%.1f min | other rhythms %s noise %.2f'%(s,2014.94+t.mean()/365.25,*[v for i in(0,1) for v in(100*d[i],100*B[i])],p[0]*24,B[4]*24,*[v for i in(2,3) for v in(100*d[i],100*B[i])],p[1]*24,B[5]*24,p[2]*1440,B[6]*1440,p[3]*1440,B[7]*1440,np.round(ex,2)[:4],100*np.std(R[k])),flush=True)
    import pickle;pickle.dump(out,open('w329.pkl','wb'))
