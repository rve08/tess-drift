
import json,csv,os,numpy as np
from collections import Counter,defaultdict
D='/home/claude/rv/dasch/';S=json.load(open(D+'stars.json'))
F=dict(back=6,plate=7,mexp=8,date=9,mblend=10,iso=11,loc=12,limit=13,edge=14,drad=15,bB=20,bC=21,bBC=22,pos=23,wedge=24,defect=25,sxt=26,rej=27,smooth=28,bright=29);BAD=sum(1<<v for v in F.values())
CL=dict(vela=dict(T=2457533.39,P=583.64,free=1.4),cas=dict(T=2457619.90,P=240.452,free=.4))
fl=lambda x:float(x) if x not in('',None) else np.nan
def load(n,j):
    R=[]
    for r in csv.DictReader(json.load(open(D+f'lc_{n}_{j:02d}.json'))):
        m=fl(r['magcal_magdep'])
        R.append(dict(jd=fl(r['date_jd']),s=r['series'],p=int(r['plate_number']),m=m if 5<m<25 else np.nan,rms=fl(r['magcal_local_rms']),lim=fl(r['limiting_mag_local']),a=int(r['aflags'] or 0),dist=fl(r['plate_center_dist_deg']),x=r['spatial_bin'],e=r['exposure_number'],drad=fl(r['drad_rms2'])))
    return R
def good(R,bad=BAD,dl=.6):
    med=np.nanmedian([r['m'] for r in R if np.isfinite(r['m'])]);G={};why=Counter()
    for r in R:
        if not np.isfinite(r['m']): why['not detected']+=1;continue
        if r['a']&bad: why['flag']+=1;continue
        if not r['lim']>=med+dl: why['limit']+=1;continue
        if not r['rms']<.4: why['rms']+=1;continue
        k=(r['s'],r['p'])
        if k in G: why['same plate']+=1;continue
        G[k]=r
    return G,med,why
def series(n,j,**kw):
    """residuals of star j, corrected by the other neighbours on the same plate"""
    G,med,why=good(load(n,j),**kw);O=[good(load(n,i),**kw) for i in range(1,13) if i!=j];N=defaultdict(list)
    for g,md,_ in O:
        for k,r in g.items(): N[k].append(r['m']-md)
    K=sorted(G,key=lambda k:G[k]['jd']);jd=np.array([G[k]['jd'] for k in K]);y=np.array([G[k]['m']-med for k in K]);c=np.array([np.median(N[k]) if len(N[k])>=4 else 0. for k in K]);nn=np.array([len(N[k]) for k in K]);s=np.array([k[0] for k in K]);d=y-c;keep=np.zeros(len(K),bool);w=np.zeros(len(K))
    for q in np.unique(s):
        i=s==q
        if i.sum()<8: continue
        keep|=i;d[i]-=np.median(d[i]);w[i]=1/max(.05,1.4826*np.median(abs(d[i])))
    return dict(jd=jd[keep],d=d[keep],w=w[keep],s=s[keep],nn=nn[keep],c=c[keep],K=[k for k,z in zip(K,keep) if z],G=G,N=N,med=med,why=why)
def prof(n,jd,T,P):
    if n=='vela': x=abs((jd-T+P/2)%P-P/2);return np.clip((17-x)/7,0,1)
    x=((jd-T)/P)%1;return np.clip(np.minimum((x-.105)/.03,(.475-x)/.03),0,1)
def score(L,n,T,P):
    """depth with one level per series, over the allowed laps"""
    s=L['s'];w=L['w'];d=L['d'];best=(-99,0,0,0)
    for p in P:
        f=prof(n,L['jd'],T,p);
        if f.sum()<3: continue
        fc=f.copy();dc=d.copy()
        for q in L['ser']: i,ww,sw=q;fc[i]-=(f[i]@ww)/sw;dc[i]-=(d[i]@ww)/sw
        a=(fc*w)@(fc*w)
        if a<=0: continue
        A=((fc*w)@(dc*w))/a;r=dc-A*fc;e=np.sqrt(max(1,np.mean(np.minimum((r*w)**2,25)))/a)
        if A/e>best[0]: best=(A/e,A,e,p)
    return best
def prep(L): L['ser']=[(np.where(L['s']==q)[0],L['w'][L['s']==q]**2,np.sum(L['w'][L['s']==q]**2)) for q in np.unique(L['s'])];return L
def laps(n,P=None):
    P=P or CL[n]['P'];f=CL[n]['free'];return P+np.arange(-1,1.001,.1 if n=='cas' else .1)*f*(P/CL[n]['P'])
def fakes(L,n,N=2000,seed=1):
    r=np.random.default_rng(seed);T,P=CL[n]['T'],CL[n]['P'];a=[];b=[]
    while len(a)<N:
        q=r.uniform(.77,1.29)
        if abs(q-1)<.02: continue
        a.append(score(L,n,T+r.uniform(0,P*q),laps(n,P*q))[0])
    for i in range(N): b.append(score(L,n,T+(r.uniform(40,P-40) if n=='vela' else r.uniform(.1,.9)*P),laps(n))[0])
    return np.array(a),np.array(b)
