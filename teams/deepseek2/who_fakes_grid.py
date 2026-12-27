import numpy as np, pandas as pd, sys, time
sys.path.insert(0,'teams/deepseek2')
from who_ltte import null_fit
from who_ltte_fast import grid_fit
BASE='teams/deepseek2/'
stars=[('KIC 9657096','K'),('TIC 229910746','T'),('KIC 4244929','K'),('TIC 243337122','T'),('KIC 4078157','K'),('KIC 8122124','K'),('TIC 356014478','T'),('KIC 7506164','K'),('TIC 230012179','T'),('KIC 8563964','K'),('KIC 8143170','K'),('TIC 259168350','T')]
g=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str); g['lap_d']=pd.to_numeric(g.lap_d,errors='coerce'); g['gaia_outer_d']=pd.to_numeric(g.gaia_outer_d,errors='coerce')
o=g[g['compare']=='OTHER']
laps={}
for star,kind in stars:
    gg=o[o.star==star]; vals=set(np.round(gg.lap_d.dropna().values,4)); vals.add(round(float(gg.gaia_outer_d.iloc[0]),4)); laps[star]=vals
allpool=sorted(set().union(*[laps[s] for s,_ in stars]))
single=pd.read_csv(BASE+'who_models_single.csv')
realwin={s:single[single.star==s]['dBIC'].max() for s,_ in stars}
realwin=single.groupby('star')['dBIC'].max().to_dict()
print('pool',len(allpool),flush=True)
rng=np.random.default_rng(20261227)
rows=[]
for star,kind in stars:
    key=star.split()[1]; f=(BASE+f'who_times_kepler_{key}.csv') if kind=='K' else (BASE+f'who_times_tess_{key}.csv')
    d=pd.read_csv(f); t=(d.t_bkjd if kind=='K' else d.t_btjd).values.astype(float); E=d.cycle.values.astype(float); sig=d.err_s.values/86400
    n=len(d)
    if n<=2: print(star,'skip N=2',flush=True); continue
    null=null_fit(t,E,sig)
    # grid-only realwin on same grid
    gr=[]
    for P in laps[star]:
        r=grid_fit(t,E,sig,float(P),ne=10,nom=12,ntp=12,keep=0)
        gr.append(n*np.log(null.chi2/r['chi2'])-4*np.log(n))
    realgrid=max(gr)
    pool=[p for p in allpool if p not in laps[star]]
    draws=rng.choice(pool,size=200,replace=True)
    db=[]; st=time.time()
    for j,P in enumerate(draws):
        r=grid_fit(t,E,sig,float(P),ne=10,nom=12,ntp=12,keep=0)
        v=n*np.log(null.chi2/r['chi2'])-4*np.log(n); db.append(v)
        rows.append(dict(star=star,key=key,fake_index=j,period=float(P),chi2=r['chi2'],dBIC_grid=v,
                         realwin_refined=realwin[star],realwin_grid=realgrid,
                         beats_real_grid=bool(v>=realgrid),beats_real_refined=bool(v>=realwin[star])))
    db=np.array(db)
    print(f'{star:15s} real refin={realwin[star]:7.1f} grid={realgrid:7.1f} | fake med={np.median(db):6.1f} 95%={np.quantile(db,.95):6.1f} max={db.max():6.1f} | beats grid {np.sum(db>=realgrid):3d}/200 refined {np.sum(db>=realwin[star]):3d}/200 ({time.time()-st:.1f}s)',flush=True)
    pd.DataFrame(rows).to_csv(BASE+'who_fakes.csv',index=False)
pd.DataFrame(rows).to_csv(BASE+'who_fakes.csv',index=False)
print('saved',len(rows),flush=True)
