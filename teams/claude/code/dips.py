# Search for extra dips (a third star crossing the pair) in all local 120 s light curves.
# RULE, written before running on real data:
#  1. Remove the pair with a phase-folded median per sector (or over all sectors if a sector holds < 5 orbits). Weight by the scatter at each phase.
#  2. Bin to 10 min. Test windows of 3, 6, 12 and 24 h: window mean minus the local level within +-2 d, divided by the scatter of the same quantity in this star.
#  3. EVENT: score > 7, window at least 70% filled, at least 0.4 d away from gaps > 0.3 d and sector ends, and not seen in 3 or more other stars in the same sector within 0.3 d.
#  4. Control: the same search for upward bumps. Dips are only interesting where they clearly outnumber bumps. Every event is then looked at by eye.
import sys,csv,json,pickle,warnings,numpy as np;warnings.filterwarnings('ignore');sys.path.insert(0,'claude');import shared as sh
from multiprocessing import Pool
W=[.125,.25,.5,1.0];B=10/1440
def residual(tic,z=None,inject=None):
    r,ck=sh.clock(tic);z=dict(np.load(f'/home/claude/tess/lc/{tic}.npz')) if z is None else z;P=r['P'];T0,_,oc,_e=ck['p'];P=ck['p'][1];t,f,s=z['t'],z['f'].copy(),z['s']
    if inject is not None:
        for c,dep,wid in inject:x=np.abs(t-c)/(wid/2);f=f-dep*np.clip((1.15-x)/.3,0,1)
    out=[]
    nb=int(np.clip(P/(4/1440),60,500));ph=np.empty(len(t));
    for q in np.unique(s):m=s==q;ph[m]=((t[m]-T0-oc.get(q,0)/86400)/P)%1
    bi=(ph*nb).astype(int)
    def model(m):
        i=bi[m];o=np.argsort(i,kind='stable');i,y=i[o],f[m][o];e=np.searchsorted(i,np.arange(nb+1));md=np.array([np.median(y[a:b]) if b-a>3 else np.nan for a,b in zip(e[:-1],e[1:])]);g=np.isfinite(md);c=(np.arange(nb)+.5)/nb
        return np.interp(ph,np.r_[c[g]-1,c[g],c[g]+1],np.r_[md[g],md[g],md[g]]) if g.sum()>nb*.5 else None
    allm=None
    for q in np.unique(s):
        m=s==q
        if m.sum()<3000:continue
        M=model(m) if np.ptp(t[m])/P>=5 else None
        if M is None:
            if allm is None:allm=model(np.ones(len(t),bool))
            if allm is None:continue
            M=allm
        y=f[m]-M[m];sc=np.zeros(nb)+np.nan;i=bi[m]
        for k in range(nb):
            v=y[i==k]
            if len(v)>5:sc[k]=1.48*np.median(np.abs(v-np.median(v)))
        g0=np.nanmedian(sc);sc=np.where(np.isfinite(sc),np.maximum(sc,g0*.7),g0*3);w=1/sc[i]**2
        tt=t[m];k=np.floor((tt-tt[0])/B).astype(int);n=k.max()+1;sw=np.bincount(k,w,n);yb=np.bincount(k,w*y,n)/np.maximum(sw,1e-30);cnt=np.bincount(k,minlength=n);tb=tt[0]+(np.arange(n)+.5)*B;yb[cnt<2]=np.nan;out.append((int(q),tb,yb,sw))
    return out
def search(tic,inject=None,raw=False):
    try:
        R=residual(tic,inject=inject);C=[]
        for q,tb,y,sw in R:
            ok=np.isfinite(y);n=len(y);tg=tb[ok];gap=np.r_[tb[0]-1,tg[np.r_[np.diff(tg)>.3,False]],tb[-1]];gap2=np.r_[tb[0],tg[np.r_[False,np.diff(tg)>.3]],tb[-1]+1];edges=np.r_[gap,gap2]
            y0=np.where(ok,y,0);med=np.nanmedian(y);lim=np.nanpercentile(y,[1,99])
            cy=np.r_[0,np.cumsum(np.where(ok,y,0))];cn=np.r_[0,np.cumsum(ok)]
            for wd in W:
                h=max(int(round(wd/B/2)),2);L=int(2/B);i=np.arange(h,n-h);a=cy[i+h]-cy[i-h];c=cn[i+h]-cn[i-h]
                lo=np.maximum(i-L,0);hi=np.minimum(i+L,n);A=cy[hi]-cy[lo]-a;Cn=cn[hi]-cn[lo]-c
                good=(c>=.7*2*h)&(Cn>=3*h);d=np.where(good,a/np.maximum(c,1)-A/np.maximum(Cn,1),np.nan);C.append((q,wd,tb[i],d,edges))
        S=[]
        for wd in W:
            v=np.concatenate([d for q,w,tb,d,e in C if w==wd]) if C else np.zeros(0);v=v[np.isfinite(v)]
            if len(v)<200:continue
            s_all=1.48*np.median(np.abs(v-np.median(v)))
            for q,w,tb,d,e in C:
                if w!=wd:continue
                g=np.isfinite(d)
                if g.sum()<50:continue
                s=max(s_all,1.48*np.median(np.abs(d[g]-np.median(d[g]))));sn=np.where(g,d/s,0)
                for sign in(-1,1):
                    x=sn*sign;used=np.zeros(len(x),bool)
                    for _ in range(3):
                        j=np.argmax(np.where(used,-1,x))
                        if x[j]<5:break
                        used|=np.abs(tb-tb[j])<max(1.,wd)
                        S.append((tic,q,sign,wd,float(tb[j]),float(x[j]),float(d[j]),float(np.abs(e-tb[j]).min())))
        # keep the best window per event
        S.sort(key=lambda r:-r[5]);K=[]
        for r in S:
            if all(r[2]!=k[2] or abs(r[4]-k[4])>.7 for k in K):K.append(r)
        return K
    except Exception as x:return [(tic,'ERR',repr(x)[:80])]
if __name__=='__main__':
    T=sorted([str(k) for k,(st,r) in sh.R.items() if r],key=int)
    with Pool(2) as p:
        if sys.argv[1]=='inject':
            rng=np.random.default_rng(3);J=[]
            for t in rng.choice(T,60,replace=False):
                z=np.load(f'/home/claude/tess/lc/{t}.npz');tt=z['t']
                for dep in(.002,.005,.01,.03):
                    c=rng.choice(tt);wid=rng.choice([.15,.3,.6]);J.append((t,dep,wid,c))
            R=p.starmap(search,[(t,[(c,dep,wid)]) for t,dep,wid,c in J],chunksize=1)
            for dep in(.002,.005,.01,.03):
                k=[any(len(e)==8 and e[2]==-1 and e[5]>7 and e[7]>.4 and abs(e[4]-c)<.4 for e in r) for (t,d,w,c),r in zip(J,R) if d==dep];print(f'planted dip {dep*100:.1f}% deep: recovered {np.mean(k)*100:.0f}% of {len(k)}')
        else:
            R=p.map(search,T,chunksize=1);E=[e for r in R for e in r if len(e)==8];print('stars',len(T),'errors',[e for r in R for e in r if len(e)!=8][:5]);json.dump(E,open('data/dips.json','w'))
