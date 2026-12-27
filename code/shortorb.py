import numpy as np,pandas as pd,pickle,warnings
warnings.filterwarnings('ignore')
D,Ss,CT=pickle.load(open('/root/claude-science-work/claude-042486f3/.cache/short/in.pkl','rb'))
def score1(t,y,P,nb=60):
    x=(t-t[0])/P; cy=np.floor(x).astype(int); b=np.minimum(((x-cy)*nb).astype(int),nb-1); par=cy%2; pred=np.full(len(y),np.nan)
    for k in (0,1):
        s=par==k; o=np.lexsort((y[s],b[s])); bb=b[s][o]; yy=y[s][o]; u,i,c=np.unique(bb,return_index=True,return_counts=True)
        a=np.full(nb,np.nan); a[u]=(yy[i+(c-1)//2]+yy[i+c//2])/2; pred[~s]=a[b[~s]]
    m=np.isfinite(pred)
    if m.mean()<.5: return np.nan
    return 1-np.mean((y[m]-pred[m])**2)/np.var(y[m])
def best(t,y,P):
    if (t[-1]-t[0])<2*P: return np.nan
    n=int(np.clip(4*(t[-1]-t[0])/P*.01*60/2,11,201)); return np.nanmax([score1(t,y,p) for p in P*np.linspace(.995,1.005,n)]+[-9])
def fam(L,P):
    r=[]
    for k in (1,2,.5):
        z=[best(t,y,P*k) for t,y in L]; z=[a for a in z if np.isfinite(a) and a>-9]; r.append(np.median(z) if z else np.nan)
    return r
def mx(a): return np.nanmax(a) if np.isfinite(a).any() else np.nan
def verdict(n,e,L,N):
    nb=mx(n); eb=mx(e)
    if not np.isfinite(eb):
        if max(t[-1]-t[0] for t,y in L)/N<3: return 'untestable'
        eb0=0
    else: eb0=eb
    if np.isnan(nb): return 'untestable'
    if nb>=.15 and nb>=2*max(eb0,0): return 'orbit'
    if eb0>=.15 and eb0>=2*max(nb,0): return 'eclipse'
    if nb>=.15 and eb0>=.15: return 'both'
    return 'none'
def one(i):
    x=Ss.loc[i]; L=D[i]; n=fam(L,x.period); e=fam(L,x.p_eb); cf=[fam(L,Ss.loc[j].period) for j in CT[i]]
    c=[verdict(q,e,L,Ss.loc[j].period) for q,j in zip(cf,CT[i])]
    return dict(source_id=i,tic=x.tic,N=x.period,E=x.p_eb,sol=x.solution_type,sk=x.g_skewness,nsec=len(L),n1=n[0],n2=n[1],nh=n[2],e1=e[0],e2=e[1],eh=e[2],E_testable=np.isfinite(e).any(),verdict=verdict(n,e,L,x.period),ctl=c,cbest=[mx(q) for q in cf])
