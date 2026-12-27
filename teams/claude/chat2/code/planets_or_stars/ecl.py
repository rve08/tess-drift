"""own eclipse times of the 36 pairs from every TESS sector: one smooth dip shape per eclipse kind, a time for every eclipse"""
import sys;sys.path.insert(0,'/home/claude/rv/ob');sys.path.insert(0,'/home/claude/rv/pl')
import os,glob,json,numpy as np,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits
from scipy.optimize import least_squares
sys.path.insert(0,"/mnt/user-data/uploads/tess-drift/teams/claude/chat4/qlp_clock")
from qlp_time import true_time,bary
from tab import TAB
BAD=(14,15,80,85,99,100,101,102,103,104);D='/home/claude/rv/pl/'
ST=json.load(open('/home/claude/rv/cbp/tic.json'));POS={str(t['ID']):(t['ra'],t['dec']) for t in ST}
def raw(f,ra,dec):
    h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY']).astype(int)&~4096;s=int(os.path.basename(f)[1:5])
    if 'QLP' in f and s in BAD: t=true_time(s,np.array(d['CADENCENO']),ra,dec)
    if 'QLP' in f and s==105: t=t+bary(np.where(np.isfinite(t),t,4220.),ra,dec)/86400     # this file has the satellite's own time
    k=np.isfinite(t+y)&(q==0)&(y>0);t,y=t[k],y[k]
    if len(t)<200: return None
    dt=np.median(np.diff(t));b=max(1,int(round(600/86400/dt)));g=np.r_[0,np.cumsum(np.diff(t)>3*dt)];T=[];Y=[]
    for i in np.unique(g):
        a,c=t[g==i],y[g==i];m=len(a)//b*b
        if m: T.append(a[:m].reshape(-1,b).mean(1));Y.append(c[:m].reshape(-1,b).mean(1))
    t,y=np.concatenate(T),np.concatenate(Y);return s,t,y/np.median(y),max(dt,b*dt)
def dip(x,w,g): 
    """1 in the middle, 0 outside; w width (d), g flatness"""
    return 1-(1-np.exp(1-np.cosh(np.clip(x/w,-30,30))))**g
def sm(x,w,g,te):
    if te<.012: return dip(x,w,g)
    return np.mean([dip(x+o*te,w,g) for o in(-.4,-.2,0,.2,.4)],0)
def rough(S):
    """dips: points clearly under a running median of 2 days"""
    E=[]
    for s,t,y,te in S:
        n=len(t);m=np.array([np.percentile(y[max(0,i-int(1./te)):i+int(1./te)+1],65) for i in range(n)]);r=y-m;sg=1.4826*np.median(abs(r-np.median(r)));lo=(r<-max(6*sg,.004))&(m>.3);i=0
        while i<n:
            if lo[i]:
                j=i
                while j+1<n and (lo[j+1] or (j+2<n and lo[j+2])) and t[j+1]-t[j]<.1: j+=1
                if j-i>=2: E.append((float(np.average(t[i:j+1],weights=-np.minimum(r[i:j+1],-1e-9))),float(-r[i:j+1].min()),float(t[j]-t[i]+te),s))
                i=j+1
            else: i+=1
    return E
def one(tic):
    ra,dec=POS[tic];P0=TAB[tic]['P'];S=[x for x in(raw(f,ra,dec) for f in sorted(glob.glob(D+f'lc/T{tic}/s*.fits'))) if x];E=rough(S)
    E=[e for e in E if e[1]<.95];L0=np.median([e[2] for e in E if e[1]>.5*np.percentile([q[1] for q in E],90)] or [0]);E=[e for e in E if e[2]>.2*L0]
    if len(E)<4: return dict(tic=tic,fail='few dips %d'%len(E),nsec=len(S))
    tt=np.array([e[0] for e in E]);dp=np.array([e[1] for e in E]);big=dp>.25*np.median(np.sort(dp)[-max(3,len(dp)//4):])
    span=np.ptp(tt);best=None
    # lap near the published one that puts the dips in two tight groups
    for P in P0+np.arange(-1.5e-3,1.501e-3,min(5e-5,.1*.02*P0/span))*(P0/8 if P0>8 else 1):
        ph=(tt/P)%1;wt=np.sqrt(np.minimum(dp,1.))*(dp<1.5)
        near=lambda c,h=.012:abs((ph-c+.5)%1-.5)<h
        sc=np.array([np.sum(wt*near(q)) for q in ph]);a=ph[np.argmax(sc)];i=near(a,.03);x=(ph-a+.5)%1-.5
        sc2=np.where(i,0,np.array([np.sum(wt*near(q)*~i) for q in ph]));b=ph[np.argmax(sc2)];z=(ph-b+.5)%1-.5;j=near(b,.03)&~i
        if i.sum()<2 or j.sum()<1: continue
        c=np.sum(np.minimum(abs(x[i]-np.median(x[i])),.01)*P)+np.sum(np.minimum(abs(z[j]-np.median(z[j])),.01)*P)-.05*(i.sum()+j.sum())
        if best is None or c<best[0]: best=(c,P,a+np.median(x[i]),b+np.median(z[j]),int(i.sum()),int(j.sum()),float(np.median(dp[i])),float(np.median(dp[j])),float(np.median([e[2] for e,q in zip(E,i) if q])),float(np.median([e[2] for e,q in zip(E,j) if q])))
    if best is None: return dict(tic=tic,fail='no two groups',nsec=len(S),E=E)
    _,P,p1,p2,n1,n2,d1,d2,L1,L2=best;out=dict(tic=tic,P=P,nsec=len(S),n=[n1,n2],depth=[d1,d2],len_h=[L1*24,L2*24],times=[])
    if d2>d1: p1,p2,d1,d2,L1,L2=p2,p1,d2,d1,L2,L1
    for kind,(p,d,L) in enumerate([(p1,d1,L1),(p2,d2,L2)]):
        L=max(L,.08);W=[]
        for s,t,y,te in S:
            for c in range(int(np.floor(t.min()/P-p)),int(np.ceil(t.max()/P-p))+1):
                T0=(c+p)*P;k=abs(t-T0)<1.6*L+.05
                in_=abs(t[k]-T0)<.5*L
                if k.sum()<8 or in_.sum()<max(3,.6*L/te): continue
                W.append((s,c,T0,t[k],y[k],te))
        if len(W)<2: continue
        # shape from all together, own time, own level and slope (and bend) per eclipse, own depth per sector
        sh=np.zeros(len(W));w,g=L/4,1.;keep=np.ones(len(W),bool)
        def lin(x,y,f):
            X=np.c_[np.ones(len(x)),x,x*x,-f];c=np.linalg.lstsq(X,y,rcond=None)[0];return y-X@c,c[3]
        for it in range(6):
            for i,(s,c,T0,t,y,te) in enumerate(W):
                gr=np.linspace(-.5*L,.5*L,41) if it==0 else sh[i]+np.linspace(-.1*L,.1*L,21)/(1+it);q=[np.sum(lin(t-T0,y,sm(t-T0-v,w,g,te))[0]**2) for v in gr];j=int(np.clip(np.argmin(q),1,len(gr)-2));a,b_,c_=q[j-1],q[j],q[j+1];dn=a-2*b_+c_;sh[i]=gr[j]+(gr[1]-gr[0])*(.5*(a-c_)/dn if dn>0 else 0)
            def res(v):
                R=[lin(t-T0,y,sm(t-T0-sh[i],np.exp(v[0]),np.exp(v[1]),te))[0] for i,(s,c,T0,t,y,te) in enumerate(W) if keep[i]];return np.concatenate([np.clip(r/max(1e-5,1.4826*np.median(abs(r))),-6,6) for r in R]) if False else np.concatenate(R)/2e-3
            z=least_squares(res,[np.log(w),np.log(g)],bounds=([np.log(L/40),np.log(.15)],[np.log(L),np.log(30)]),loss='soft_l1');w,g=np.exp(z.x)
        for i,(s,c,T0,t,y,te) in enumerate(W):
            f0=sm(t-T0-sh[i],w,g,te);r,dd=lin(t-T0,y,f0);h=1e-3;df=(sm(t-T0-sh[i]-h,w,g,te)-sm(t-T0-sh[i]+h,w,g,te))/(2*h);X=np.c_[np.ones(len(t)),t-T0,(t-T0)**2,-f0,-dd*df]
            sg=np.sqrt(np.sum(r**2)/max(1,len(t)-5))
            try: es=sg*np.sqrt(np.linalg.pinv(X.T@X)[4,4])
            except Exception: continue
            # time measured again on both halves of the noise: neighbouring points are not independent
            rho=np.sum(r[1:]*r[:-1])/np.sum(r*r);es*=np.sqrt(max(1,(1+rho)/(1-rho))) if rho<.9 else 3
            out['times'].append(dict(k=kind,c=int(c),t=float(T0+sh[i]),e=float(es),s=int(s),d=float(dd)))
        out[f'shape{kind}']=[float(w),float(g)]
    out['p']=[float(p1),float(p2)];return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    O={}
    with ProcessPoolExecutor(2) as ex:
        for k,z in [(k,ex.submit(one,k)) for k in TAB]:
            try: O[k]=z.result()
            except Exception as e: O[k]=dict(tic=k,fail=repr(e)[:150])
            o=O[k];print(k,o.get('fail') or (round(o['P'],5),TAB[k]['P'],o['nsec'],o['n'],np.round(o['depth'],3).tolist(),np.round(o['len_h'],1).tolist(),len(o['times'])),flush=True)
    json.dump(O,open(D+'ecl.json','w'))
