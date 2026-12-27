import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import v498_timing as vt
d=pd.read_csv('teams/deepseek2/v498_eclipse_times_pdcsap.csv')
rows=[]
for (pn,ty),dd in d.groupby(['pair','type']):
    P=vt.PAIR[pn]['P']; T0=vt.PAIR[pn]['T0']; c=0 if ty=='p' else .5
    for s,x in dd.groupby('sector'):
        w=x.delta_phase.to_numpy(); n=len(w)
        delta=w.mean(); err=w.std(ddof=1)/np.sqrt(n) if n>1 else np.nan
        rows.append(dict(pair=pn,type=ty,sector=s,delta=delta,err_seconds=np.hypot(np.nan_to_num(err)*P*86400,5.0),
                         n_eclipses=n,time_btjd=T0+(c+delta)*P))
r=pd.DataFrame(rows)
out=[]
for pn in ['A','B']:
    q=r[r.pair==pn].copy(); t=q.time_btjd.to_numpy(); sig=q.err_seconds.to_numpy()/86400; n=q.n_eclipses.to_numpy(float); typ=q.type.to_numpy()
    # need cycle: use round((time - T0 - c*P)/P); c=0.5 for s
    c=np.where(typ=='s',0.5,0)
    T0=vt.PAIR[pn]['T0']; P=vt.PAIR[pn]['P']
    cyc=np.round((t-(T0+c*P))/P).astype(int)  # cycle number relative primary
    X=np.c_[np.ones(len(q)),(typ=='s').astype(float),cyc]
    # weight by sem
    qcoef,*_=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None); res=t-X@qcoef
    q['cycle']=cyc; q['oc_seconds']=res*86400; q['T0p_fit']=qcoef[0]; q['P_fit']=qcoef[2]
    print(pn,'Pfit %.6f'%qcoef[2],'T0 %.4f'%qcoef[0],'chi2 %.1f dof %d'%(np.sum((res/sig)**2),len(q)-3))
    print(q[['sector','type','oc_seconds','err_seconds','n_eclipses']].round(1).to_string(index=False))
    out.append(q)
out=pd.concat(out); out.to_csv('teams/deepseek2/v498_oc_eclmean.csv',index=False)
# fit G+M
import v498_analysis as va
for pn in ['A','B']:
  for ty in ['p','s',None]:
    q=out[out.pair==pn]
    if ty: q=q[q.type==ty]
    t=q.time_btjd.to_numpy(); y=q.oc_seconds.to_numpy(); sig=q.err_seconds.to_numpy()
    tm=t.mean()
    X0=np.c_[np.ones_like(t),t-tm]; q0,*_=np.linalg.lstsq(X0/sig[:,None],y/sig,rcond=None); r0=y-X0@q0; chi0=np.sum((r0/sig)**2)
    X=np.c_[X0,va.shapes(t)[0],va.shapes(t)[1]]; qf,*_=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None); rf=y-X@qf; chi1=np.sum((rf/sig)**2)
    print(pn,ty or 'ps','n',len(t),'linchi2 %.1f full %.1f dof %d rmsfull %.1f q %s'%(chi0,chi1,len(t)-4,rf.std(),np.round(qf,1)))

