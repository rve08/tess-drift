# times every eclipse of a pair: shape = Mikulasek (2015) profile, shared by all sectors; free per eclipse: time, depth factor, straight baseline
import numpy as np,glob,sys,json,os
from astropy.io import fits
from scipy.optimize import least_squares
def load(tic):
    out=[]
    for f in sorted(glob.glob(f'/home/claude/rv/et/lc/{tic}/s*.fits')):
        h=fits.open(f);d=h[1].data;n=os.path.basename(f);s=int(n[1:5])
        col='PDCSAP_FLUX' if 'PDCSAP_FLUX' in d.names else 'SAP_FLUX';t=np.array(d['TIME'],float);y=np.array(d[col],float);q=np.array(d['QUALITY'])
        if 'QLP' in n: q=q&~4096
        ok=(q==0)&np.isfinite(t)&np.isfinite(y);t,y=t[ok],y[ok]
        if len(t)<200: continue
        ex=float(np.median(np.diff(t)));y=y/np.median(y);out.append((s,t,y,ex,n));h.close()
    return out
def prof(x,d,G,C):  # x = time from middle, returns 0..1 depth
    u=np.minimum(np.abs(x/d),30.);return (1+C*u*u*0)*(1-(1-np.exp(1-np.cosh(u)))**G)
def smear(x,d,G,ex):
    if ex<.003: return prof(x,d,G,0)
    k=np.linspace(-.5,.5,7)*ex;return np.mean([prof(x+a,d,G,0) for a in k],0)
def run(tic,P,T0,ph2=.5,w=.02,verbose=True,wmul=1.6):
    L=load(tic);res=[];shape={}
    for typ,ph in((1,0.),(2,ph2)):
        # gather windows
        W=[];half=w*P*wmul/2
        for s,t,y,ex,n in L:
            for E in range(int(np.floor((t[0]-T0)/P-ph))-1,int(np.ceil((t[-1]-T0)/P-ph))+2):
                c=T0+(E+ph)*P;m=np.abs(t-c)<half+.03
                if m.sum()*ex>1.6*half and (t[m]<c).sum()*ex>.6*half and (t[m]>c).sum()*ex>.6*half: W.append((s,E,c,t[m]-c,y[m],ex))
        if not W: continue
        off=collections_defaultdict(float);par=[w*P/5,1.2]
        def lin(x,y,dt,d,G,ex,depth=None):
            p=smear(x-dt,d,G,ex);X=np.c_[np.ones_like(x),x,-p] if depth is None else np.c_[np.ones_like(x),x];yy=y if depth is None else y+depth*p;q=np.linalg.lstsq(X,yy,rcond=None)[0];return q,yy-X@q
        for it in range(4):
            # per sector shift by grid + refine, then shape
            for s in sorted({a[0] for a in W}):
                A=[a for a in W if a[0]==s];g=lambda q:np.concatenate([lin(a[3],a[4],q,par[0],par[1],a[5])[1] for a in A])
                if it==0:
                    G=np.linspace(-half*.7,half*.7,57);off[s]=G[np.argmin([(g(q)**2).sum() for q in G])]
                r=least_squares(lambda q:g(q[0])*1e3,[off[s]+4e-4],x_scale=.002,diff_step=1e-2);off[s]=float(r.x[0])
            r=least_squares(lambda q:np.concatenate([lin(a[3],a[4],off[a[0]],abs(q[0]),abs(q[1]),a[5])[1] for a in W])*1e3,par,x_scale=[.01,.2]);par=[abs(r.x[0]),abs(r.x[1])]
        dep=[];rms=[]
        for a in W:
            q,rr=lin(a[3],a[4],off[a[0]],*par,a[5]);dep.append(q[2]/q[0]);rms.append(np.std(rr))
        shape[typ]=dict(d=par[0],G=par[1],depth=float(np.median(dep)),n=len(W))
        for a,D in zip(W,dep):
            s,E,c,x,y,ex=a;f=lambda q:lin(x,y,q[0],par[0],par[1],ex)[1];r=least_squares(lambda q:f(q)*1e3,[off[s]+4e-4],x_scale=.002,diff_step=1e-2);dt=float(r.x[0]);rr=f(r.x);sg=np.std(rr)*np.sqrt(len(x)/max(1,len(x)-4));J=(f([dt+1e-4])-f([dt-1e-4]))/2e-4;er=sg/np.sqrt((J**2).sum()+1e-12);q=lin(x,y,dt,par[0],par[1],ex)[0]
            nb=max(1,int(round(.0417/ex)));m=len(rr)//nb;red=max(1.,np.std(rr[:m*nb].reshape(m,nb).mean(1))*np.sqrt(nb)/max(np.std(rr),1e-12)) if m>3 else 1.
            res.append(dict(tic=tic,type=typ,sector=s,E=E,t=c+dt,err=float(er*red),oc=dt*86400,depth=float(q[2]/q[0]),rms=float(sg),ex=ex))
    if verbose:
        print(tic,'shape',shape)
        for typ in(1,2):
            for s in sorted({r['sector'] for r in res}):
                a=[r for r in res if r['type']==typ and r['sector']==s]
                if a: 
                    o=np.array([r['oc'] for r in a]);e=np.array([r['err']*86400 for r in a]);w_=1/e**2;print(f"  type {typ} S{s} n {len(a)} t {np.mean([r['t'] for r in a]):.1f} O-C {np.average(o,weights=w_):8.1f} s  scatter {np.std(o):6.1f}  median err {np.median(e):5.1f}  depth {np.median([r['depth'] for r in a]):.4f}")
    return res,shape
import collections
collections_defaultdict=collections.defaultdict
if __name__=='__main__':
    L={r['tic']:r for r in json.load(open('/home/claude/rv/pub/list.json'))}
    for tic,ph2,w in(('102929927',.5024,.024),):
        r=L[tic];res,sh=run(tic,r['Pin'],r['t0'],ph2,w);json.dump(res,open(f'{tic}.json','w'))
