import pandas as pd, numpy as np, json, os, glob, sys
W='/home/claude/tess-drift/bulk/le/'; sys.path.insert(0,W); from tess import dates
R=pd.read_csv(W+'asfit.csv',dtype={'g':str,'tic':str}).set_index('g'); R=R[np.isfinite(R['P'])]
d=pd.read_csv('/mnt/user-data/uploads/tess-drift/teams/claude/chat2/long_eclipses.csv',dtype={'gaia_dr4':str}).set_index('gaia_dr4')
def bins(t,f,L):
    b=np.clip(L/12,10/1440,.1); k=np.floor(t/b).astype(int); u,i=np.unique(k,return_inverse=True); o=np.argsort(i,kind='stable'); c=np.bincount(i); s=np.r_[0,np.cumsum(c)]; ff=f[o]
    return (u+.5)*b,np.array([np.median(ff[s[j]:s[j+1]]) for j in range(len(u))]),b
def meas(t,f,b,c,L):
    x=t-c; full=abs(x)<max(L/2,b); 
    if full.sum()*b<.6*max(L,2*b): return None
    i=abs(x)<max(.3*L,b*.75); w=.9*L+max(1.5*L,1.); l=(x<-.9*L)&(x>-w); r=(x>.9*L)&(x<w); nl,nr=l.sum(),r.sum()
    if max(nl,nr)<5 or i.sum()<1: return None
    if min(nl,nr)>=5: ml,mr=np.median(f[l]),np.median(f[r]); xl,xr=np.median(x[l]),np.median(x[r]); base=ml+(mr-ml)*(0-xl)/(xr-xl)
    else: base=np.median(f[l] if nl>nr else f[r])
    return 1-np.median(f[i])/base
def best(t,f,b,c,L,S):
    v=[(meas(t,f,b,c+x,L),x) for x in np.arange(-S,S+1e-9,max(min(L/6,.25),.02))]; v=[a for a in v if a[0] is not None]
    v0=meas(t,f,b,c,L); return None if v0 is None or not v else max(v)
rows=[];ctl=[];rng=np.random.default_rng(11)
for g,r in R.iterrows():
    L=r.L; D={}
    for q in glob.glob(W+f'lc/{g}_*.npz'):
        z=np.load(q); t,f=z['t'],z['f']; o=np.argsort(t); D[int(q.rsplit('_',1)[1][:-4])]=(*bins(t[o],f[o],L),int(z['p']))
    if not D: rows.append(dict(g=g,tic=r.tic,note='no TESS')); continue
    ev=[]; cc=[]
    for s,(t,f,b,p) in D.items():
        for c in dates(r,t[0],t[-1],0):
            n=round((c-r['T'])/r.P); S=min(.25*L+r.eP*abs(n)+.1,.25*L+.5); v=best(t,f,b,c,L,S)
            if v is not None: ev.append((s,c,*v,p,S))
    alld=np.array(sorted(D)); tries=0; S0=np.median([e[5] for e in ev]) if ev else .25*L+.1
    while len(cc)<20 and tries<600:
        tries+=1; t,f,b,p=D[int(rng.choice(alld))]; c=rng.uniform(t[0],t[-1]); n=np.round((c-r['T'])/r.P)
        if abs(c-r['T']-n*r.P)<1.5*L+S0: continue
        v=best(t,f,b,c,L,S0)
        if v is not None: cc.append(v[0])
    cc=np.array(cc); sg=1.4826*np.median(abs(cc-np.median(cc))) if len(cc)>=8 else np.nan; md=np.median(cc) if len(cc) else 0
    hit=lambda v:(v>=.3*r.depth)&(v-md>4*max(sg if np.isfinite(sg) else .004,.0008))
    # other dips, at least half as deep as the one on the date, in the sectors with a hit
    oth=0; ns=0
    for e in ev:
        if not hit(e[2]): continue
        t,f,b,p=D[e[0]]; ns+=1; G=np.arange(t[0],t[-1],max(L/4,.05)); m=np.array([meas(t,f,b,c,L) or 0 for c in G]); m[abs(G-e[1]-e[3])<1.5*L+.3]=0; k=m>.5*e[2]; oth+=int(((~np.r_[False,k[:-1]])&k).sum())
    for e in ev: rows.append(dict(g=g,tic=r.tic,sector=e[0],date=e[1],depth=e[2],shift=e[3],prov=e[4],asas=r.depth,L=L,lap=r.P,sig=sg,hit=bool(hit(e[2])),same=abs(r.differ_d)<L/2+.3,others=oth/ns if ns else np.nan,short=d.gaia_wrong_period_d[g],nc=len(cc)))
    ctl+=[dict(g=g,depth=v,hit=bool(hit(v))) for v in cc]
    if not ev: rows.append(dict(g=g,tic=r.tic,note='no covered date'))
E=pd.DataFrame(rows); C=pd.DataFrame(ctl); E.to_csv(W+'events.csv',index=False); C.to_csv(W+'controls.csv',index=False); K=E[E.hit.notna()].copy(); K['hit']=K.hit.astype(bool)
print('stars',R.shape[0],'| no TESS',int((E.note=='no TESS').sum()),'| no covered date',int((E.note=='no covered date').sum()),'| with covered date',K.g.nunique())
print('covered dates',len(K),'hits',int(K.hit.sum()),'= %.3f'%K.hit.mean(),'| control dates',len(C),'hits',int(C.hit.sum()),'= %.3f'%C.hit.mean())
s=K.groupby('g').hit.agg(['sum','count']); print('stars with at least one hit',int((s['sum']>0).sum()),'; covered and never a hit',int((s['sum']==0).sum()))
for a,x in K.groupby('same'): print('ASAS-SN date agrees with claude2:',a,'dates',len(x),'hits',int(x.hit.sum()),'stars',x.g.nunique())
u=K[K.hit].drop_duplicates('g'); print('other dips as deep, per sector: median %.1f mean %.2f; expected if the short period were real: median %.1f'%(u.others.median(),u.others.mean(),(27/u.short).median())); print(u[u.others>=1][['tic','others','short','lap']].round(2).to_string(index=False))
print('MISSES'); print(K[~K.hit][['tic','sector','date','depth','asas','sig','L','lap','shift','prov','same','nc']].round(4).to_string(index=False))
