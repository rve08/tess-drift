"""light of one star without its pair, and the strongest extra dips"""
import sys,os,glob,json,numpy as np,warnings;warnings.filterwarnings('ignore')
from astropy.io import fits
sys.path.insert(0,"/mnt/user-data/uploads/tess-drift/teams/claude/chat4/qlp_clock")
from qlp_time import true_time,bary
BAD=(14,15,80,85,99,100,101,102,103,104);D='/home/claude/rv/te/';WD=np.array([2,4,8,16,30])/24
def raw(f,ra,dec):
    h=fits.open(f);d=h[1].data;t=np.array(d['TIME'],float);y=np.array(d['SAP_FLUX'],float);q=np.array(d['QUALITY']).astype(int)&~4096;s=int(os.path.basename(f)[1:5]);c=1.
    if 'QLP' in f and s in BAD: t=true_time(s,np.array(d['CADENCENO']),ra,dec)
    elif 'QLP' in f and s==105: t=t+bary(np.where(np.isfinite(t),t,4220.),ra,dec)/86400
    if 'QLP' not in f: c=float(h[1].header.get('CROWDSAP') or 1)
    k=np.isfinite(t+y)&(q==0)&(y>0);t,y=t[k],y[k];h.close()
    if len(t)<200: return None
    dt=np.median(np.diff(t));b=max(1,int(round(600/86400/dt)));g=np.r_[0,np.cumsum(np.diff(t)>3*dt)];T=[];Y=[]
    for i in np.unique(g):
        a,v=t[g==i],y[g==i];m=len(a)//b*b
        if m: T.append(a[:m].reshape(-1,b).mean(1));Y.append(np.median(v[:m].reshape(-1,b),1) if b>2 else v[:m].reshape(-1,b).mean(1))
    t,y=np.concatenate(T),np.concatenate(Y);return s,t,y/np.median(y),b*dt,c
def seg(t,gap=.35): return np.r_[0,np.cumsum(np.diff(t)>gap)]
def slow(t,r,ok,w=3.):
    """running median over w days inside each piece of data, from the good points"""
    o=np.zeros(len(t));g=seg(t,1.2)
    for i in np.unique(g):
        j=np.where(g==i)[0];k=j[ok[j]]
        if len(k)<10: o[j]=np.median(r[j]);continue
        x=np.arange(t[j[0]],t[j[-1]]+.25,.25);v=np.array([np.median(r[k[(abs(t[k]-a)<w/2)]]) if np.sum(abs(t[k]-a)<w/2)>5 else np.nan for a in x]);f=np.isfinite(v);o[j]=np.interp(t[j],x[f],v[f]) if f.any() else 0
    return o
def templ(ph,y,ok,n):
    """median curve in n phase steps"""
    i=np.minimum((ph*n).astype(int),n-1);c=np.full(n,np.nan);x=np.where(ok)[0];o=np.argsort(i[x],kind='stable');x=x[o];ii=i[x];st=np.searchsorted(ii,np.arange(n+1))
    for k in range(n):
        if st[k+1]-st[k]>=2: c[k]=np.median(y[x[st[k]:st[k+1]]])
    f=np.isfinite(c)
    if f.sum()<.5*n: return None
    c=np.interp(np.arange(n),np.arange(n)[f],c[f],period=n);return np.interp(ph*n,np.arange(n)+.5,c,period=n)
def fold(t,y,te,P,ok,n,wide=.12,k=25):
    """best lap near P: least scatter around the mean curve"""
    best=None;L=np.ptp(t);dP=P*P/max(L,1)*wide
    for p in np.r_[P,P+np.linspace(-dP,dP,k)]:
        m=templ((t/p)%1,y,ok,n)
        if m is None: continue
        r=abs(y/m-1);s=np.mean(np.minimum(r[ok],6*np.median(r[ok])+1e-4))
        if best is None or s<best[0]: best=(s,p,m)
    return best
def clean(S,P0,wins):
    """take the pair out of every sector. The mean curve is a median over many laps, so one extra dip can't shape it; with few laps all sectors share one curve"""
    out=[];ins=lambda t:np.any([(t>a)&(t<b) for a,b in wins],0) if len(wins) else np.zeros(len(t),bool);G=None
    if P0>4 and len(S)>1:
        T=np.concatenate([x[1] for x in S]);Y=np.concatenate([x[2]/(1+slow(x[1],x[2]-1,np.ones(len(x[1]),bool),6.)) for x in S]);te=max(x[3] for x in S);best=None
        for mul in(1,2,.5):
            P=P0*mul;n=int(np.clip(min(P/te,len(T)/8),12,300));L=np.ptp(T);st=.3*min(.1,.03*P)*P/L;b=None
            for p in P+np.arange(-60,61)*st:
                m=templ((T/p)%1,Y,np.ones(len(T),bool),n)
                if m is None: continue
                r=abs(Y/m-1);q=np.mean(np.minimum(r,.3))
                if b is None or q<b[0]: b=(q,p,n)
            if b and (best is None or b[0]*(1+.05*(mul==2))<best[0]): best=b
        if best:
            _,p,n=best;ph=(T/p)%1;m=templ(ph,Y,np.ones(len(T),bool),n);k=abs(Y/m-1)<6*1.4826*np.median(abs(Y/m-1))+.002;m=templ(ph,Y,k,n)
            if m is not None: o=np.argsort(ph);G=(p,ph[o],m[o])
    for s,t,y,te,c in S:
        al=np.ones(len(t),bool);y0=y/(1+slow(t,y-1,al,max(2.5,min(6.,3*P0))));cand=[]
        for mul in(1,2,.5):
            P=P0*mul;nc=np.ptp(t)/P
            if nc<4: continue
            n=int(np.clip(min(P/te,len(t)/8),12,220));b=fold(t,y0,te,P,al,n)
            if b: cand.append((b[0]*(1+.05*(mul==2)),mul,b,n))
        if cand:
            _,mul,(sg,p,m),n=min(cand,key=lambda x:x[0]);r=y0/m-1;sd=1.4826*np.median(abs(r));good=abs(r)<5*sd+.002;m2=templ((t/p)%1,y0,good,n);m=m2 if m2 is not None else m
        elif G: p,a,b=G;m=np.interp((t/p)%1,a,b,period=1.);mul=1
        else: out.append((s,t,None,te,c));continue
        r=y0/m-1;y1=y/m-1;sd=1.4826*np.median(abs(r));good=(abs(r)<5*sd+.001)&~ins(t) if (~ins(t)).sum()>.4*len(t) else abs(r)<5*sd+.001;r=y1-slow(t,y1,good,3.);out.append((s,t,r,te,c,p,mul,m))
    return out
def boxes(t,r,te):
    """mean of the light in boxes of five lengths around every point; nan close to gaps"""
    cs=np.r_[0,np.cumsum(r)];g=seg(t);lo=np.array([t[g==i][0] for i in np.unique(g)])[g];hi=np.array([t[g==i][-1] for i in np.unique(g)])[g];O=[]
    for w in WD:
        a=np.searchsorted(t,t-w/2,'left');b=np.searchsorted(t,t+w/2,'right');n=b-a;m=(cs[b]-cs[a])/np.maximum(n,1);bad=(n<max(3,.6*w/te))|(t-lo<min(.4,.25+w/2))|(hi-t<min(.4,.25+w/2));m[bad]=np.nan;O.append(m)
    return np.array(O)
def signal(C,wins):
    """for every point: strongest dip signal over the box lengths, its depth and length"""
    ins=lambda t:np.any([(t>a)&(t<b) for a,b in wins],0) if len(wins) else np.zeros(len(t),bool);B=[];
    for x in C:
        if x[2] is None: B.append(None);continue
        m=boxes(x[1],x[2],x[3]);o=~ins(x[1]);B.append((m,o))
    al=[np.concatenate([b[0][i][b[1]] for b in B if b is not None] or [np.array([np.nan])]) for i in range(len(WD))];gl=np.array([1.4826*np.nanmedian(abs(a-np.nanmedian(a))) for a in al]);R=[]
    for x,b in zip(C,B):
        if b is None: R.append(None);continue
        m,o=b;sg=np.array([1.4826*np.nanmedian(abs(m[i][o]-np.nanmedian(m[i][o]))) if np.isfinite(m[i][o]).sum()>.4*len(o) else np.nan for i in range(len(WD))]);sg=np.where(np.isfinite(sg),np.maximum(sg,.7*gl),gl);z=-m/sg[:,None];z=np.where(np.isfinite(z)&(m<-.003),z,0);k=np.argmax(z,0);R.append((z.max(0),-m[k,np.arange(len(k))],WD[k]))
    return R
def star(u,seed=1,nf=300,Wadd=1.):
    fs=sorted(glob.glob(D+f"lc/{u['tic']}/s*.fits"));S=[x for x in(raw(f,u['ra'],u['dec']) for f in fs) if x]
    if not S: return dict(tic=u['tic'],id=u['id'],fail='no light')
    wins=[(w[0]-2*w[1]-Wadd,w[0]+2*w[1]+Wadd) for w in u['win']];near=[w for w in wins if any((x[1][0]<w[1])&(x[1][-1]>w[0]) for x in S)]
    C=clean(S,u['Ppair'],near);Z=signal(C,near);t=np.concatenate([x[1] for x,z in zip(C,Z) if z is not None] or [np.array([])]);
    if len(t)==0: return dict(tic=u['tic'],id=u['id'],fail='pair not removable')
    z=np.concatenate([q[0] for q in Z if q is not None]);dp=np.concatenate([q[1] for q in Z if q is not None]);wd=np.concatenate([q[2] for q in Z if q is not None]);sec=np.concatenate([np.full(len(x[1]),x[0]) for x,q in zip(C,Z) if q is not None]);te=np.concatenate([np.full(len(x[1]),x[3]) for x,q in zip(C,Z) if q is not None]);inw=np.any([(t>a)&(t<b) for a,b in near],0) if near else np.zeros(len(t),bool);rng=np.random.default_rng(seed);R=[]
    for w,(a,b) in zip(u['win'],wins):
        k=(t>a)&(t<b)
        if not k.any(): continue
        cov=float(np.sum(te[k])/(b-a));core=abs(t-w[0])<max(w[1],.25);L=b-a
        if cov<.15: continue
        i=np.where(k)[0][np.argmax(z[k])];f=[]
        for _ in range(nf*6):
            c=rng.choice(t);q=(t>c-L/2)&(t<c+L/2)&~inw
            if np.sum(te[q])<.5*np.sum(te[k]): continue
            f.append(z[q].max())
            if len(f)==nf: break
        f=np.array(f);R.append(dict(T=w[0],eT=w[1],kind=w[2],cov=round(cov,2),core=round(float(np.sum(te[core])/(2*max(w[1],.25))),2),sec=int(sec[i]),z=float(z[i]),depth=float(dp[i]),len=float(wd[i]),t=float(t[i]),p=float((1+np.sum(f>=z[i]))/(1+len(f))) if len(f)>30 else None,nf=len(f)))
    j=np.argmax(np.where(inw,0,z));return dict(tic=u['tic'],id=u['id'],nsec=len(S),nclean=sum(q is not None for q in Z),win=R,elsewhere=dict(t=float(t[j]),z=float(z[j]),depth=float(dp[j]),len=float(wd[j])),noise=float(1.4826*np.median(abs(np.concatenate([x[2] for x,q in zip(C,Z) if q is not None])))))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    grp=sys.argv[1];P=json.load(open(D+'plan.json'))[grp];f=D+f'dip_{grp}.json';O=json.load(open(f)) if os.path.exists(f) else {};L=[u for u in P if u['id'] not in O and os.path.isdir(D+f"lc/{u['tic']}") and u['tic'] and len(os.listdir(D+f"lc/{u['tic']}"))]
    print(len(L),flush=True)
    with ProcessPoolExecutor(2) as ex:
        for i,(u,z) in enumerate([(u,ex.submit(star,u)) for u in L]):
            try: O[u['id']]=z.result()
            except Exception as e: O[u['id']]=dict(tic=u['tic'],id=u['id'],fail=repr(e)[:150])
            if i%40==0: json.dump(O,open(f,'w'))
    json.dump(O,open(f,'w'));print('END',len(O),sum('fail' in o for o in O.values()))
