import numpy as np, pandas as pd, sys, time
sys.path.insert(0,'teams/deepseek2')
from who_ltte import null_fit, fit_both, ltte_shape
BASE='teams/deepseek2/'
# primary paper lap per pre-registered rule: latest/most precise for multi-paper stars
items=[('KIC 9657096',1400,2194.89,'K'),('TIC 229910746',1199,1827.1,'T'),('KIC 4244929',2652,1663.54,'K'),
 ('TIC 243337122',1853,1139.86,'T'),('KIC 4078157',1377,1010.9,'K'),('KIC 8122124',1600,1198.67,'K'),
 ('TIC 356014478',328,248.583,'T'),('KIC 7506164',1300,1560.11,'K'),('KIC 8563964',1035.2,1188.05,'K'),
 ('KIC 8143170',1580.5,1458.12,'K'),('TIC 259168350',1158,1293.52,'T')]
single=pd.read_csv(BASE+'who_models_single.csv')
out=[]
for star,Pp,Pg,kind in items:
    key=star.split()[1]; f=(BASE+f'who_times_kepler_{key}.csv') if kind=='K' else (BASE+f'who_times_tess_{key}.csv')
    d=pd.read_csv(f); t=(d.t_bkjd if kind=='K' else d.t_btjd).values.astype(float); E=d.cycle.values.astype(float); sig=d.err_s.values/86400
    n=len(d); null=null_fit(t,E,sig)
    # best single among the two relevant (primary paper & gaia) and any single for this star
    ss=single[single.star==star].copy(); ss=ss[ss.chi2.notna()]
    bestrow=ss.loc[ss.chi2.idxmin()] if len(ss) else None
    st=time.time(); rb=fit_both(t,E,sig,Pp,Pg,nstart=14,seed=3)
    dln=n*np.log(null.chi2/rb.chi2); dB=n*np.log(null.chi2/rb.chi2)-(10-2)*np.log(n)
    # compare to best single by scaled BIC: dB_both_single = N ln(chi_single/chi_both) - 4 lnN
    if bestrow is not None:
        dBsingle=n*np.log(bestrow.chi2/rb.chi2)-4*np.log(n)
    else: dBsingle=np.nan
    # scaled amplitude errors from linear design at joint best
    t2=np.asarray(t); Ec=E-E.mean()
    f1=ltte_shape(t2,Pp,rb.e1,rb.omega1,rb.tp1); f2=ltte_shape(t2,Pg,rb.e2,rb.omega2,rb.tp2)
    X=np.vstack([np.ones_like(t2),Ec,f1,f2]).T; Xw=X/sig[:,None]
    dof=n-10
    try:
        cov=np.linalg.inv(Xw.T@Xw); sd=np.sqrt(np.maximum(np.diag(cov),0)*(rb.chi2/dof if dof>0 else np.nan))
        A1sd=sd[2]*86400; A2sd=sd[3]*86400
    except Exception as e: A1sd=A2sd=np.nan
    print(f'{star:15s} N={n:2d} dof={dof:2d} both chi2={rb.chi2:9.1f} A1={rb.A1:9.1f}+-{A1sd:7.1f} e1={rb.e1:.2f} A2={rb.A2:9.1f}+-{A2sd:7.1f} e2={rb.e2:.2f} dBIC_null={dB:7.1f} dBIC_vs_bestsingle={dBsingle:7.1f} ({time.time()-st:.0f}s)',flush=True)
    out.append(dict(star=star,key=key,kind=kind,P_paper=Pp,P_gaia=Pg,n=n,dof=dof,chi2=rb.chi2,e1=rb.e1,omega1=rb.omega1,tp1=rb.tp1,e2=rb.e2,omega2=rb.omega2,tp2=rb.tp2,
                    A1_s=rb.A1,A1_sd=A1sd,A2_s=rb.A2,A2_sd=A2sd,dBIC_null=dB,dBIC_vs_best_single=dBsingle))
    pd.DataFrame(out).to_csv(BASE+'who_models_both.csv',index=False)
print('saved')
