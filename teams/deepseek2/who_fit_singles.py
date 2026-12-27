import numpy as np, pandas as pd, sys, time, json, os
sys.path.insert(0,'teams/deepseek2')
from who_ltte import null_fit
from who_ltte_fast import grid_fit
BASE='teams/deepseek2/'
stars=[('KIC 9657096','K'),('TIC 229910746','T'),('KIC 4244929','K'),('TIC 243337122','T'),('KIC 4078157','K'),('KIC 8122124','K'),('TIC 356014478','T'),('KIC 7506164','K'),('TIC 230012179','T'),('KIC 8563964','K'),('KIC 8143170','K'),('TIC 259168350','T')]
g=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str)
g['lap_d']=pd.to_numeric(g.lap_d,errors='coerce'); g['gaia_outer_d']=pd.to_numeric(g.gaia_outer_d,errors='coerce')
rows=[]
for star,kind in stars:
    key=star.split()[1]; f=(BASE+f'who_times_kepler_{key}.csv') if kind=='K' else (BASE+f'who_times_tess_{key}.csv')
    d=pd.read_csv(f); t=(d.t_bkjd if kind=='K' else d.t_btjd).values.astype(float); E=d.cycle.values.astype(float); sig=d.err_s.values/86400.0
    n=len(d); null=null_fit(t,E,sig); base=None
    if n>2:
        base=(n*np.log(null.chi2), null.chi2)
    gg=g[(g.star==star)&(g['compare']=='OTHER')]
    cands=[('paper',float(r.lap_d),r.paper.split(' arXiv')[0]) for _,r in gg.iterrows()]
    cands.append(('gaia',float(gg.gaia_outer_d.iloc[0]),gg.gaia_solution.iloc[0]))
    for typ,P,src in cands:
        if n<=2:
            rows.append(dict(star=star,key=key,kind=kind,typ=typ,period=P,source=src,n=n,null_chi2=null.chi2,chi2=np.nan,redchi2=np.nan,e=np.nan,A_s=np.nan,omega=np.nan,tp=np.nan,dBIC=np.nan,Nln=np.nan,note='only 2 times; null saturated; no degrees of freedom'))
            continue
        st=time.time(); r=grid_fit(t,E,sig,P,ne=10,nom=12,ntp=12,keep=3)
        Nln=n*np.log(null.chi2/r['chi2']); pen=(r['k']-2)*np.log(n); db=Nln-pen
        rows.append(dict(star=star,key=key,kind=kind,typ=typ,period=P,source=src,n=n,null_chi2=null.chi2,
                         chi2=r['chi2'],redchi2=r['chi2']/(n-r['k']),e=r['e'],A_s=r['A'],omega=r['omega'],tp=r['tp'],
                         dBIC=db,Nln=Nln,note=''))
        print(f"{star:15s} {typ:5s} P={P:8.2f} chi2={r['chi2']:10.1f} e={r['e']:.3f} A={r['A']:8.1f} dBIC={db:7.1f} ({time.time()-st:.1f}s)",flush=True)
        pd.DataFrame(rows).to_csv(BASE+'who_models_single.csv',index=False)
pd.DataFrame(rows).to_csv(BASE+'who_models_single.csv',index=False)
print('saved')
