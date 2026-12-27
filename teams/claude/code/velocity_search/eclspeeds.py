"""Gaia per-visit speeds during eclipses, after taking out the pair's own swing (fitted on the visits outside the eclipses). Output ecl_speeds.pkl"""
import sys,time,numpy as np,pandas as pd
W='/home/claude/tess-drift/bulk/'; sys.path.insert(0,W)
from search import IDS,ST,CT,Z,base,nullfit,coef
from multiprocessing import Pool
def one(a):
    s,f0,tref,ph1,ph2,d1,d2=a; k=np.searchsorted(IDS,s)
    if k>=len(IDS) or IDS[k]!=s: return None
    q=slice(ST[k],ST[k]+CT[k]); t,v,er,fl,vb,sb=(np.array(Z[c][q],float) for c in ('obs_time_rv','radial_velocity','radial_velocity_error','rv_validity_flag','vbroad','rv_assumed_sb2')); m=np.isfinite(t)&np.isfinite(v)&np.isfinite(er)&(er>0); t,v,er,fl,vb=t[m],v[m],np.maximum(er[m],.1),fl[m],vb[m]
    if np.nanmean(sb)>.3 or len(t)<14: return None
    x1=((t-tref)*f0-ph1+.5)%1-.5; x2=((t-tref)*f0-ph2+.5)%1-.5 if np.isfinite(ph2) else np.full(len(t),.5); h2=d2 if np.isfinite(d2) else d1
    out=(np.abs(x1)>.6*d1)&(np.abs(x2)>.6*h2)&(fl==1)
    if out.sum()<10: return None
    H=2 if out.sum()>=16 else 1; tt=t-tref; B=base(tt,f0,H); g=out.copy()
    for _ in range(3):
        _,sj=nullfit(B[:,g],v[g],er[g]); c,_=coef(B[:,g],v[g],er[g],sj); r=v-c@B; z=np.abs(r)/np.hypot(er,sj); n=out&(z<5)
        if (n==g).all() or n.sum()<9: break
        g=n
    pe=2*np.pi*ph1; a1,b1=c[1],c[2]; Ks=a1*np.cos(pe)-b1*np.sin(pe); Kc=a1*np.sin(pe)+b1*np.cos(pe); R=[]
    for i in np.flatnonzero((np.abs(x1)<.75*d1)|(np.abs(x2)<.75*h2)):
        o=abs(x1[i])/d1<=abs(x2[i])/h2; R.append((s,1/f0,1 if o else 2,x1[i] if o else x2[i],(x1[i]/(d1/2)) if o else (x2[i]/(h2/2)),r[i],er[i],int(fl[i]),vb[i],Ks,Kc,sj,int(out.sum()),t[i]))
    return R
if __name__=='__main__':
    e=pd.read_csv(W+'eb_g15.csv').drop_duplicates('source_id').set_index('source_id'); e=e[(e.derived_primary_ecl_duration<.2)&(e.derived_primary_ecl_depth>.03)&e.model_type.str.contains('GAUSSIAN')]
    J=[(int(s),r.frequency,r.reference_time,r.derived_primary_ecl_phase,r.derived_secondary_ecl_phase,r.derived_primary_ecl_duration,r.derived_secondary_ecl_duration) for s,r in e.iterrows() if np.isfinite(r.derived_primary_ecl_phase)]; t0=time.time()
    with Pool(2) as p: Q=[r for r in p.imap_unordered(one,J,chunksize=64) if r]
    d=pd.DataFrame([x for q in Q for x in q],columns='source_id period_d eclipse phase x leftover_kms error_kms valid vbroad_kms K_sin K_cos scatter_kms n_outside time_d'.split()); print(len(J),'stars tried',d.source_id.nunique(),'with speeds in eclipse',len(d),'visits %.0f s'%(time.time()-t0))
    for a,b in (('G','g_median'),('depth1','derived_primary_ecl_depth'),('depth2','derived_secondary_ecl_depth'),('dur1','derived_primary_ecl_duration'),('dur2','derived_secondary_ecl_duration')): d[a]=d.source_id.map(e[b])
    d.to_pickle(W+'ecl_speeds.pkl'); Kabs=np.hypot(d.K_sin,d.K_cos); good=(d.scatter_kms<8)&(d.error_kms<8)&(Kabs>4*d.scatter_kms.clip(lower=1))&(d.K_sin.abs()>2*d.K_cos.abs())&(d.valid==1); print('clean stars',d.source_id[good].nunique(),'| lines of the star covered at main eclipse',d[good&(d.K_sin<0)].source_id.nunique(),'| other star',d[good&(d.K_sin>0)].source_id.nunique())
    for nm,m in (('lines of the star that is covered',good&(((d.K_sin<0)&(d.eclipse==1))|((d.K_sin>0)&(d.eclipse==2)))),('lines of the star in front',good&(((d.K_sin<0)&(d.eclipse==2))|((d.K_sin>0)&(d.eclipse==1))))):
        y=d[m]; print(nm,len(y),'visits',y.source_id.nunique(),'stars')
        for lo in np.arange(-1.5,1.5,.25):
            q=y.leftover_kms[(y.x>=lo)&(y.x<lo+.25)]; print('   x %+.2f..%+.2f  n %4d  median %+6.2f  +- %.2f km/s'%(lo,lo+.25,len(q),q.median(),1.25*1.4826*np.median(np.abs(q-q.median()))/max(len(q),1)**.5))
