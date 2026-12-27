# Step 4 of RULE_tce_mining.md: light-curve test of the candidates. Own pair removal; the box search engine (C) is the one in hunt.py
import sys,os,json,time,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'code');sys.path.insert(0,'hunt')
import numpy as np,pandas as pd
from multiprocessing import Pool
from scipy.ndimage import median_filter
import hunt,tce_mine,contextlib,io
from lc_get import one
NM={int(k):v for k,v in json.load(open('data/sector_names.json')).items()}
with contextlib.redirect_stdout(io.StringIO()):ST=tce_mine.stars();D=tce_mine.tces()
MAXS=14;B=10/1440
def sectors(t):
    q=D[(D.ticid==t)&(D.s0==D.s1)];s=sorted(set(q.s0));s=[x for x in s if x in NM];return [s[i] for i in np.unique(np.linspace(0,len(s)-1,min(MAXS,len(s))).round().astype(int))] if s else []
def left(t,sap=False):
    """10-minute light with the known pair taken out: per sector a folded median if at least 5 turns fit in, else a fold over all sectors; bins inside the pair's eclipses get low weight if they scatter"""
    P,ra,dec,tm,src,T0,pp,ps,wp,ws=ST[t];T,Y,W,S=[],[],[],[];R=[]
    for s in sectors(t):
        f=f'lc4/{t}_{s}.npz'
        if not os.path.exists(f):
            if not one((t,s,f'mast:TESS/product/tess{NM[s][0]}-s{s:04d}-{t:016d}-{NM[s][1]}-s_lc.fits')):continue
        d=np.load(f);x,y=d['t'],(d['sap'] if sap else d['f']).astype(float);g=np.isfinite(y)&np.isfinite(x)&(y>0)
        if g.sum()>4000:x,y=x[g],y[g];R.append((s,x,y/np.median(y)))
    if len(R)<2:return None
    nb=int(np.clip(P/(6/1440),60,400));ph=lambda x:((x-T0)/P)%1
    # refine the catalogue period on the data
    xa=np.concatenate([r[1] for r in R]);ya=np.concatenate([r[2] for r in R]);k=np.random.default_rng(0).permutation(len(xa))[:50000];xs,ys=xa[k],np.clip(ya[k],*np.percentile(ya[k],[.3,99.7]));span=np.ptp(xs)
    def disp(p,n=80):i=(((xs-T0)/p)%1*n).astype(int);c=np.bincount(i,minlength=n);m=np.bincount(i,ys,n)/np.maximum(c,1);return ((ys-m[i])**2).sum()
    st=.05*P*P/span;g=P+np.arange(-300,301)*st;g=g[np.abs(g/P-1)<2e-3];d0=[disp(p) for p in g];P=g[int(np.argmin(d0))]
    def fold(x,y):
        i=np.minimum((ph(x)*nb).astype(int),nb-1);o=np.argsort(i,kind='stable');ii,yy=i[o],y[o];e=np.searchsorted(ii,np.arange(nb+1));return np.array([np.median(yy[a:b]) if b>a+3 else np.nan for a,b in zip(e[:-1],e[1:])])
    c=(np.arange(nb)+.5)/nb;A=fold(xa,ya);g=np.isfinite(A);A=np.interp(c,np.r_[c[g]-1,c[g],c[g]+1],np.r_[A[g],A[g],A[g]])
    for s,x,y in R:
        M=fold(x,y) if np.ptp(x)/P>=5 else A;h=np.isfinite(M);M=np.interp(ph(x),np.r_[c[h]-1,c[h],c[h]+1],np.r_[M[h],M[h],M[h]]);z=y-M+np.median(M);b=np.minimum((ph(x)*nb).astype(int),nb-1);dv=z-np.median(z);mad=np.array([1.48*np.median(np.abs(dv[b==j]-np.median(dv[b==j]))) if (b==j).sum()>5 else np.nan for j in range(nb)]);m0=np.nanmedian(mad);mad=np.where(np.isfinite(mad),np.maximum(mad,.7*m0),3*m0);w=1/mad[b]**2
        k=np.floor((x-x[0])/B).astype(int);n=k.max()+1;sw=np.bincount(k,w,n);v=np.bincount(k,w*z,n)/np.maximum(sw,1e-30);cn=np.bincount(k,minlength=n);ok=cn>=3;tb=x[0]+(np.arange(n)+.5)*B;T.append(tb[ok]);Y.append(v[ok]);W.append(sw[ok]/np.median(sw[ok]));S.append(np.full(ok.sum(),s))
    return P,T,Y,W,S,(xa,ya)
def flat(T,Y,W,win):
    out=[];ww=[]
    for t,y,w in zip(T,Y,W):
        g=np.interp(np.arange(t[0],t[-1]+B/2,B),t,y);m=median_filter(g,int(win/B)|1,mode='nearest');z=y-np.interp(t,np.arange(t[0],t[-1]+B/2,B),m);s=1.48*np.median(np.abs(z))+1e-9;k=z<5*s;out.append((t[k],z[k],w[k]/s**2,k))
    return out
def dips(t,z,w,p,t0,dur):
    h=((t-t0+p/2)%p)-p/2;q=np.abs(h)<dur/2;n=np.round((t-t0-h)/p).astype(int);de=[];er=[]
    for e in np.unique(n[q]):
        v=q&(n==e);l=(n==e)&(np.abs(h)>dur*.75)&(np.abs(h)<max(1.,dur*2))|((np.abs(t-(t0+e*p))<1.)&(np.abs(h)>dur*.75))
        if v.sum()>=3 and l.sum()>=12:de.append(np.median(z[l])-np.average(z[v],weights=w[v]));er.append(np.std(z[l])/np.sqrt(v.sum()))
    return np.array(de),np.array(er)
def test(t,pe,sap=False):
    L=left(t,sap)
    if L is None:return dict(tic=t,note='too few light curves')
    P,T,Y,W,S,_=L;best=None
    for p0 in(pe,2*pe):
        F=flat(T,Y,W,max(1.5,min(3.,1.5*p0)));tt,zz,ww=(np.concatenate([f[i] for f in F]) for i in range(3));ss=np.concatenate([s[f[3]] for s,f in zip(S,F)]);span=np.ptp(tt);st=.02*p0*p0/span;N=int(min(.005*p0/st,12000));g=p0+np.arange(-N,N+1)*st;du=np.unique(np.clip([.03*p0,.06*p0,.1*p0,.16*p0],.03,.45));o=hunt.bls(tt,zz,ww,g,du);u=hunt.bls(tt,-zz,ww,g,du);i=int(np.argmax(o[:,0]));p,t0,dur=g[i],o[i,1],o[i,2];de,er=dips(tt,zz,ww,p,t0,dur)
        if len(de)<3:continue
        sc=de.mean()/(de.std(ddof=1)/np.sqrt(len(de)));ko=[]
        us=np.unique(ss)
        for r in range(3):
            k=~np.isin(ss,us[r::3])
            if k.sum()<500:ko.append(np.nan);continue
            d2,_=dips(tt[k],zz[k],ww[k],p,t0,dur);ko.append(d2.mean()/(d2.std(ddof=1)/np.sqrt(len(d2))) if len(d2)>3 else np.nan)
        # odd against even dips, and the light half a turn later
        h=((tt-t0+p/2)%p)-p/2;n=np.round((tt-t0-h)/p).astype(int);q=np.abs(h)<dur/2;odd=np.average(zz[q&(n%2==0)],weights=ww[q&(n%2==0)])-np.average(zz[q&(n%2==1)],weights=ww[q&(n%2==1)]) if (q&(n%2==0)).any() and (q&(n%2==1)).any() else np.nan
        d3,_=dips(tt,zz,ww,p,t0+p/2,dur);sh=d3.mean()/(d3.std(ddof=1)/np.sqrt(len(d3))) if len(d3)>3 else 0
        r=dict(tic=t,P_pair=P,p=p,T0=t0,dur_h=dur*24,turn=dur/p,depth_pct=100*de.mean(),score=sc,ndips=len(de),down=(de>0).mean(),upside=o[i,0]/max(u[:,0].max(),1e-9),keep=np.nanmin(ko),odd_even_pct=100*odd,half_score=sh,half_pct=100*d3.mean() if len(d3)>3 else np.nan,nsec=len(us),note='')
        if best is None or (r['score']>best['score']*1.25 and abs(r['p']/best['p']-1)>.01):best=r
        if p0==pe:first=r
    if best is None:return dict(tic=t,note='no fit')
    # double period only when odd and even dips differ
    b=first if 'first' in locals() else best
    b['lead']=int(b['score']>7 and b['ndips']>=4 and b['down']>.75 and b['turn']<.2 and b['upside']>1.4 and b['keep']>4);b['alt_p2']=best['p'];return b
def safe(a):
    try:return test(*a)
    except Exception as x:return dict(tic=a[0],note='error '+repr(x)[:120])
if __name__=='__main__':
    C=pd.read_csv('out/tce_candidates.csv');mode=sys.argv[1];C=C[~C.twin] if mode=='others' else C[C.twin];C=C.head(int(sys.argv[2]) if len(sys.argv)>2 else 200);fn=f'out/tce_lc_{mode}.json';R=json.load(open(fn)) if os.path.exists(fn) else [];h={r['tic'] for r in R};J=[(int(a),float(b)) for a,b in zip(C.tic,C.P_extra) if a not in h];t0=time.time();print(len(J),'to do',flush=True)
    with Pool(2) as p:
        for i,r in enumerate(p.imap_unordered(safe,J)):
            R.append(r);json.dump(R,open(fn,'w'),default=float)
            if r.get('lead'):print('LEAD',{k:(round(float(v),4) if isinstance(v,(int,float,np.floating)) else v) for k,v in r.items()},flush=True)
            if i%10==9:print(i+1,round(time.time()-t0),'s',flush=True)
    print('DONE',flush=True)
