"""two limb-darkened discs whose crossing height changes with time, one model for all telescopes.
unknown: radii r1, r2 (orbit = 1), height of the second eclipse / the first, cos(tilt) at 2021 and its first and second time derivative.
light share hidden per band is free (TESS official, g, V, Gaia G); every QLP sector has its own (unknown stray light); ASAS-3 and ASAS-SN share V."""
from hist import *
from old import clock
from disc import cur
from scipy.optimize import minimize
O2=json.load(open(D+'old2.json'))
def data(k):
    T=Two(k);T.master();o=ST[k];P0=o['P'];R=[]
    for r in o['rows']:
        key=(r['sector'],r['src'])
        if key not in T.d: continue
        t,m,c,te=T.d[key];mk=np.ones(len(t),bool)
        for i in(0,1):
            q=r.get(f'e{i+1}')
            if not q or q['es']>.1*q['s'] or q['s']<.2: continue
            h=T.half[i];ph=((t/P0-T.cen[i]-q['sh']*h+.5)%1-.5);cyc=np.floor(t/P0-T.cen[i]-q['sh']*h+.5);f=10**(-.4*m);y=np.full(len(t),np.nan)
            for v in np.unique(cyc[abs(ph)<1.6*h]):
                z=(cyc==v)&(abs(ph)<1.6*h);u=z&(abs(ph)>1.12*h)
                if (ph[u]<0).sum()<3 or (ph[u]>0).sum()<3: continue
                y[z]=f[z]/np.polyval(np.polyfit(ph[u],f[u],1),ph[z])
            j=np.isfinite(y)
            if j.sum()<15: continue
            b=np.floor((ph[j]/h+1.6)/.05).astype(int);X=[];Y=[];E=[]
            for v in np.unique(b):
                w=b==v;X.append(ph[j][w].mean());Y.append(np.median(y[j][w]));E.append(1.5*np.std(y[j][w])/np.sqrt(w.sum()) if w.sum()>3 else np.nan)
            E=np.array(E,float);E=np.where(np.isfinite(E),E,np.nanmedian(E) if np.isfinite(E).any() else .015*T.dep[0]);dep=T.dep[i]
            R.append(dict(band='T' if r['src']=='S' else f"Q{r['sector']}",ecl=i,yr=np.full(len(X),r['yr']),x=np.array(X),y=np.array(Y),e=np.hypot(E,.012*T.dep[0]),te=te,free=True,tag=f"TESS {r['sector']}{r['src']}"))
    c=clock(T,k)
    if c is None:
        r0=next(r for r in o['rows'] if f"{r['sector']}{r['src']}"==o['ref']);c=(P0,np.median(T.d[T.ref][0]),r0['e1']['sh']*T.half[0]*P0,9.)
    P,tm,sh,s=c;E0=tm-((tm-sh)/P0%1)*P
    for nm,(t,m) in tele(k).items():
        Pn=P;En=E0
        f=fitdepth(T,t,m,Pn,En,rng=(.35,29));F=10**(-.4*m);ph=((t-En)/Pn-f['sh'])%1;H=np.c_[(np.ones(len(t)),)+tuple(g(2*np.pi*h_*ph) for h_ in(1,2) for g in(np.cos,np.sin))];S=[]
        out=np.ones(len(t),bool)
        for i in(0,1): out&=abs((ph-T.cen[i]+.5)%1-.5)>1.1*T.half[i]
        w=np.ones(out.sum())
        for _ in range(8): cc=np.linalg.lstsq(H[out]*w[:,None],F[out]*w,rcond=None)[0];rr=F[out]-H[out]@cc;w=1/np.sqrt(1+(rr/2/(1.4826*np.median(abs(rr-np.median(rr)))+1e-5))**2)
        sg=1.4826*np.median(abs(F[out]-H[out]@cc));y=1+(F-H@cc)/cc[0]
        band={'ASAS-3 V':'V','ASAS-SN V':'V','ASAS-SN g':'g','Gaia G':'G'}[nm]
        for i in(0,1):
            x=((ph-T.cen[i]+.5)%1-.5);j=abs(x)<1.5*T.half[i]
            if nm!='Gaia G' : j&=(y>1-6*sg-3*T.dep[i])&(y<1+5*sg)
            if j.sum()<2: continue
            R.append(dict(band=band,ecl=i,yr=YR(t[j]),x=x[j],y=y[j],e=np.full(j.sum(),max(sg,.04*T.dep[i] if nm=='Gaia G' else sg)),te=60.,free=False,tag=nm))
    return T,R,dict(P=P,E0=E0,P0=P0)
def height(p,yr): u=(yr-2021)/10;return p[3]+p[4]*u+p[5]*u*u
def shapes(p,R,u=.45):
    r1,r2=np.exp(p[0]),np.exp(p[1]);out=[]
    for d in R:
        b=height(p,d['yr'])*(1 if d['ecl']==0 else np.exp(p[2]));th=2*np.pi*d['x'];n=1 if d['te']<700 else 3;S=0
        for q in range(n):
            a=th+(0 if n==1 else ((q+.5)/n-.5)*d['te']/86400*2*np.pi/d['P']);X=np.sin(a)
            # one height per call of the C code: put it into the sideways distance
            dist=np.sqrt(b*b+X*X);S=S+(cur(dist,r1,r2,u,0.) if d['ecl']==0 else cur(dist,r2,r1,u,0.))/n
        out.append(S)
    return out
def cost(p,R,full=False,flat=False):
    if not(-4.6<p[0]<-.5 and -4.6<p[1]<-.5 and abs(p[2])<1.5): return 1e9
    if flat: p=np.r_[p[:4],0,0]
    S=shapes(p,R);A={}
    for d,s in zip(R,S):
        w=1/d['e']**2;k=(d['band'],d['ecl']);z=A.setdefault(k,[0.,0.]);z[0]+=np.sum(w*s*(1-d['y']));z[1]+=np.sum(w*s*s)
    q=0;amp={k:float(np.clip(v[0]/v[1],0,1.0)) if v[1]>0 else 0. for k,v in A.items()};L=[]
    for d,s in zip(R,S):
        r=(d['y']-1+amp[(d['band'],d['ecl'])]*s)/d['e'];c=np.minimum(r*r,16.);L.append(c.sum());q+=c.sum()
    # the shares can't add up to more than all the light
    for b in {k[0] for k in amp}:
        t=amp.get((b,0),0)+amp.get((b,1),0);q+=max(0,t-1.0)**2*1e4
    return (q,amp,S,L) if full else q
def fit(k,seeds=14,verbose=True):
    T,R,ck=data(k)
    for d in R: d['P']=ck['P0']
    h=T.half[0]*2*np.pi;rng=np.random.default_rng(1);best=None;res=[]
    for s in range(seeds):
        ra=rng.uniform(.25,.75);rs=h*rng.uniform(1.0,1.5);c0=rs*rng.uniform(.1,.95);c1=rs*rng.uniform(-.4,.4);x0=np.array([np.log(rs*ra),np.log(rs*(1-ra)),0.,c0,c1,rng.uniform(-.1,.1)*rs])
        z=minimize(cost,x0,args=(R,),method='Nelder-Mead',options=dict(maxiter=700,maxfev=900,xatol=1e-4,fatol=.05,initial_simplex=np.array([x0]+[x0+np.eye(6)[j]*[.15,.15,.1,.15*rs,.15*rs,.08*rs][j] for j in range(6)])));res.append((z.fun,z.x))
    res.sort(key=lambda v:v[0]);out=[]
    for f,x in res[:3]:
        z=minimize(cost,x,args=(R,),method='Nelder-Mead',options=dict(maxiter=3000,maxfev=4000,xatol=1e-5,fatol=.01));out.append((z.fun,z.x))
    out.sort(key=lambda v:v[0]);q,p=out[0];n=sum(len(d['x']) for d in R)
    z0=min((minimize(cost,np.r_[x[:4],0,0],args=(R,False,True),method='Nelder-Mead',options=dict(maxiter=2000,maxfev=2500)) for f,x in res[:3]),key=lambda z:z.fun)
    return dict(key=k,p=p.tolist(),q=float(q),n=n,steady=float(z0.fun),others=[float(o[0]) for o in out],clock=ck,**{})
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    K=sys.argv[1:]
    with ProcessPoolExecutor(2) as ex: L=list(ex.map(fit,K))
    f=D+'tilt.json';J=json.load(open(f)) if os.path.exists(f) else {}
    for o in L:
        J[o['key']]=o;p=o['p'];r=np.exp(p[0])+np.exp(p[1]);yr=np.arange(1990,2061,.1);c=height(p,yr);vis=abs(c)<r
        run=[];a=None
        for y,v in zip(yr,vis):
            if v and a is None: a=y
            if not v and a is not None: run.append((a,y));a=None
        if a is not None: run.append((a,yr[-1]))
        print(o['key'],'chi2 %.0f for %d points; no change: %.0f; others %s'%(o['q'],o['n'],o['steady'],[round(x) for x in o['others']]),'r1 %.3f r2 %.3f'%(np.exp(p[0]),np.exp(p[1])),'tilt from edge-on (deg) 2005 %.1f 2013 %.1f 2021 %.1f 2026 %.1f, eclipses while under %.1f'%(*[np.degrees(np.arcsin(np.clip(height(p,y),-1,1))) for y in(2005,2013,2021,2026)],np.degrees(np.arcsin(r))),'eclipses in',[(round(a,1),round(b,1)) for a,b in run])
    json.dump(J,open(f,'w'))
