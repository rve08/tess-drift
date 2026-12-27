"""eclipse clock of the close pair against the outer lap: python3 clock.py TIC [days per piece]"""
from dip import *
import csv
from scipy.optimize import least_squares
P_=json.load(open(D+'plan.json'));U={u['tic']:u for k in 'FNE' for u in P_[k]};GG=json.load(open(D+'groups.json'));GR={r['source_id']:r for k in 'EFN' for r in GG[k]}
def kep(t,P,e,w,T):
    M=2*np.pi*((t-T)/P);E=M+e*np.sin(M)
    for _ in range(60): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    v=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2));return (1-e*np.cos(E))*np.sin(v+w)
def run(t,W,cut=(),mul=1,verbose=True,S=None):
    u=U[t];r=GR[u['id']];S=S or [x for x in(raw(f,u["ra"],u["dec"]) for f in sorted(glob.glob(D+f"lc/{t}/s*.fits"))) if x];P=mul/float(r['frequency']);L=[]
    for s,tt,y,te,c in S:
        k=np.ones(len(tt),bool)
        for a,b in cut: k&=~((tt>a)&(tt<b))
        tt,y=tt[k],y[k];f0=slow(tt,y-1,np.ones(len(tt),bool),max(2.5,3*P/mul));L.append((s,tt,y/(1+f0),te))
    T0=L[0][1][0];n=int(np.clip(P/max(x[3] for x in L)*1.5,24,300))
    # best single lap over all sectors, then a common curve
    T=np.concatenate([x[1] for x in L]);Y=np.concatenate([x[2] for x in L]);span=np.ptp(T);best=None;st=P*P/span/n*.7
    for p in P+np.arange(-250,251)*st:
        m=templ((T/p)%1,Y,np.ones(len(T),bool),min(n,120))
        if m is None: continue
        q=np.mean(np.minimum(abs(Y/m-1),6*1.4826*np.median(abs(Y/m-1))))
        if best is None or q<best[0]: best=(q,p)
    p=best[1];off=np.zeros(len(L));pcs=[]
    for i,(s,tt,y,te) in enumerate(L):
        for a in np.arange(tt[0],tt[-1],W):
            k=(tt>=a)&(tt<a+W)
            if np.ptp(tt[k]) >min(.6*W,W) if k.sum()>10 else False: pcs.append([i,k])
    d=np.zeros(len(pcs));grid=(np.arange(720)+.5)/720
    for it in range(5):
        X=[];V=[]
        for (i,k),q in zip(pcs,d): X.append(((L[i][1][k]-q)/p)%1);V.append(L[i][2][k])
        X=np.concatenate(X);V=np.concatenate(V);m=templ(X,V,np.ones(len(X),bool),n);o=np.argsort(X);xs,ms=X[o],m[o];tm=lambda ph:np.interp(ph%1,xs,ms,period=1.)
        e=np.zeros(len(pcs));b=np.zeros(len(pcs))
        for j,(i,k) in enumerate(pcs):
            tt,y=L[i][1][k],L[i][2][k];w=.05*p if it==0 else .02*p
            def fit(q):
                M=np.column_stack([np.ones(len(tt)),tm((tt-q)/p)-1]);c,*_=np.linalg.lstsq(M,y,rcond=None);r_=y-M@c;s_=1.4826*np.median(abs(r_-np.median(r_)));return np.sum(np.minimum((r_/s_)**2 if s_>0 else r_*0,16)),c[1],r_
            g=d[j]+np.linspace(-w,w,81);sc=1.4826*np.median(abs(fit(d[j])[2]));v=[]
            for q in g:
                M=np.column_stack([np.ones(len(tt)),tm((tt-q)/p)-1]);c,*_=np.linalg.lstsq(M,y,rcond=None);r_=y-M@c;v.append(np.sum(np.minimum((r_/sc)**2,16)))
            v=np.array(v);h=int(np.argmin(v));h=min(max(h,3),len(g)-4);co=np.polyfit(g[h-3:h+4]-g[h],v[h-3:h+4],2);d[j]=g[h]-co[1]/2/co[0] if co[0]>0 else g[h];e[j]=1/np.sqrt(co[0]) if co[0]>0 else 9;d[j]=np.clip(d[j],g[0],g[-1]);b[j]=fit(d[j])[1]
        tc=np.array([L[i][1][k].mean() for i,k in pcs]);good=(e<.02*p)&(b>.4)
        A=np.column_stack([np.ones(good.sum()),tc[good]-tc.mean()]);
        c=np.linalg.lstsq(A/e[good,None],d[good]/e[good],rcond=None)[0] if it<3 else (0,0);d=d-c[0]-c[1]*(tc-tc.mean()) if it<1 else d
        if it<1: p=p*(1+c[1])
    return dict(t=tc[good],d=d[good]*86400,e=e[good]*86400,b=b[good],s=np.array([L[i][0] for i,k in pcs])[good],p=p,r=r,u=u)
def ltt(Q,Po=None,T=None,verbose=True,floor=0.):
    r=Q['r'];P,e,w,Tp=[float(r[k]) for k in('period','eccentricity','arg_periastron','t_periastron')];P=Po or P;w=np.radians(w);t,d=Q['t'],Q['d'];er=np.hypot(Q['e'],floor)
    a=float(r['semi_major_axis'])/float(r['parallax'])*499.005 if r['solution_type'].startswith('Orbital') else float(r['semi_amplitude_primary'])*P*86400/2/np.pi*np.sqrt(1-e*e)/299792.458
    def fitp(w,Tp,P):
        M=np.column_stack([np.ones(len(t)),t-t.mean(),a*kep(t,P,e,w,Tp+Z0B)]);C=np.linalg.inv((M/er[:,None]).T@(M/er[:,None]));c=C@((M/er[:,None]).T@(d/er));return c,np.sqrt(np.diag(C)),np.sum(((d-M@c)/er)**2)
    M0=np.column_stack([np.ones(len(t)),t-t.mean()]);c0=np.linalg.lstsq(M0/er[:,None],d/er,rcond=None)[0];x0=np.sum(((d-M0@c0)/er)**2);c,s,x=fitp(w,Tp,P);rng=np.random.default_rng(1);ct=[x0-fitp(rng.uniform(0,6.28),rng.uniform(0,P),P*rng.uniform(.7,1.4))[2] for _ in range(500)]
    if verbose: print(f"{Q['u']['tic']} n={len(t)} straight chi2 {x0:.1f}; Gaia's lap {x:.1f}; share s={c[2]:+.2f}+-{s[2]:.2f} of {a:.0f} s; as good with wrong orbits {np.mean(np.array(ct)>=x0-x):.3f}")
    return c,s,x0,x,a
Z0B=936.875
if __name__=='__main__':
    t=sys.argv[1];Q=run(t,float(sys.argv[2]) if len(sys.argv)>2 else 5.,mul=int(sys.argv[3]) if len(sys.argv)>3 else 1)
    print('pair',Q['p']);[print(int(s),'%.2f %.1f +- %.1f  depth %.2f'%(a,b,c,q)) for s,a,b,c,q in zip(Q['s'],Q['t'],Q['d'],Q['e'],Q['b'])];ltt(Q);ltt(Q,floor=float(np.median(Q['e'])))
