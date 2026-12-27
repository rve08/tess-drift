import json,glob,pandas as pd,numpy as np
from scipy import stats
# NSS
rows=[];meta=None
for f in glob.glob('teams/deepseek2/cache/who_is_right/gaia/nss_*.json'):
    j=json.load(open(f)); meta=meta or [m['name'] for m in j['metadata']]; rows+=j.get('data',[])
g=pd.DataFrame(rows,columns=meta)
mr=pd.read_csv('teams/deepseek2/cache/who_is_right/gaia/nss_missing_retry.csv')
g=pd.concat([g,mr],ignore_index=True).drop_duplicates(['source_id','solution_type','period'])
# source
rows=[];meta2=None
for f in glob.glob('teams/deepseek2/cache/who_is_right/gaia/src_*.json'):
    j=json.load(open(f)); meta2=meta2 or [m['name'] for m in j['metadata']]; rows+=j.get('data',[])
s=pd.DataFrame(rows,columns=meta2).drop_duplicates('source_id')
d=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str)
for c in ['lap_d','gaia_outer_d','gaia_outer_err_d']: d[c]=pd.to_numeric(d[c],errors='coerce')
h=d[d.gaia_outer_d.notna()].copy()
sets=h.groupby('star')['compare'].apply(set)
h['any_other']=h.star.map(lambda x:'OTHER' in sets[x]); h['any_agree']=h.star.map(lambda x:bool(sets[x]&{'SAME','MULTIPLE'}))
u=h.drop_duplicates('star').copy()
rec=[]
for _,r in u.iterrows():
    sid=int(r.gaia_dr4); P=r.gaia_outer_d
    gg=g[g.source_id==sid].copy()
    if len(gg)==0: continue
    gg['rel']=abs(gg.period-P)/P; rr=gg.sort_values('rel').iloc[0]
    ss=s[s.source_id==sid]
    rec.append(dict(star=r.star,any_other=r.any_other,any_agree=r.any_agree,gaia_dr4=sid,gaia_outer_d=P,
                    gaia_outer_err_d=r.gaia_outer_err_d,gaia_solution=r.gaia_solution,
                    period=rr.period,period_error=rr.period_error,sol_type=rr.solution_type,rel=rr.rel,
                    ecc=rr.eccentricity,incl=rr.inclination,semimajor=rr.semi_major_axis,parallax=rr.parallax,
                    significance=rr.significance,gof=rr.gof,flags=rr.flags,
                    ruwe=ss.ruwe.iloc[0] if len(ss) else np.nan,
                    ref_epoch=ss.ref_epoch.iloc[0] if len(ss) else np.nan,
                    excess=ss.astrometric_excess_noise.iloc[0] if len(ss) else np.nan,
                    varflag=ss.phot_variable_flag.iloc[0] if len(ss) else ''))
a=pd.DataFrame(rec); a.to_csv('teams/deepseek2/who_gaia_flags.csv',index=False)
# cleaned status
cl=pd.read_csv('teams/deepseek2/who_clean.csv')
a=a.merge(cl[['star','real_contradiction','near_miss_5pct','other_paper_agrees']],on='star',how='left')
a['real']=a.real_contradiction.fillna(False).astype(bool)
baseline=2013.0  # days, 66 months (2014-07-25 to 2020-01-28 ~2013 d)
a['p_over_baseline']=a.period/baseline
a['P_over_err']=a.period/a.period_error.replace(0,np.nan)
a['near_baseline']=a.p_over_baseline.between(0.5,1.5)
a['poor']=a.sol_type=='OrbitalPoorlyConstrained'
print('groups: any_other',a.any_other.sum(),'any_agree',a.any_agree.sum(),'real',a.real.sum())
def report(name,mask):
    x=a[mask]
    print('\n==',name,'N',len(x))
    print(' poor',int(x.poor.sum()),'=',round(x.poor.mean(),3))
    print(' soltypes',x.sol_type.value_counts().to_dict())
    print(' P/sigma median',round(x.P_over_err.median(),1),'<5',int((x.P_over_err<5).sum()),round((x.P_over_err<5).mean(),3),'<10',int((x.P_over_err<10).sum()),round((x.P_over_err<10).mean(),3))
    print(' sigma/P median',round((x.period_error/x.period).median(),4))
    print(' P>=baseline',int((x.p_over_baseline>=1).sum()),round((x.p_over_baseline>=1).mean(),3),'near[0.5,1.5]',int(x.near_baseline.sum()),round(x.near_baseline.mean(),3),'median P/baseline',round(x.p_over_baseline.median(),2))
    print(' NSS significance median',round(x.significance.median(),1),'gof median',round(x.gof.median(),2))
    print(' ruwe median',round(x.ruwe.median(),2),'excess Noise median',round(x.excess.median(),2),'phot_variable VARIABLE',round((x.varflag=='VARIABLE').mean(),3))
for name,mask in [('ANY_OTHER 41',a.any_other),('ANY_AGREE 158',a.any_agree),('REAL 15',a.real),('OTHER-only (any_other & ~any_agree)',a.any_other&~a.any_agree),('AGREE-only (~any_other & any_agree)',(~a.any_other)&a.any_agree)]:
    report(name,mask)
# tests contra41 vs agree158
c=a[a.any_other]; ag=a[a.any_agree]
print('\nTESTS contra41 vs agree158')
for col in ['poor','near_baseline']:
    tab=pd.crosstab(a.any_other,a[col]); odds,p=stats.fisher_exact(tab); print(col,tab.values.tolist(),'p=',p)
for col in ['P_over_err','p_over_baseline','significance','gof','ruwe','excess']:
    u=stats.mannwhitneyu(c[col].dropna(),ag[col].dropna(),alternative='two-sided'); print(col,'med contra',round(c[col].median(),2),'med agree',round(ag[col].median(),2),'MW p',u.pvalue)
print('\nfractions P>=baseline',c.p_over_baseline.ge(1).mean(),ag.p_over_baseline.ge(1).mean())
p=stats.fisher_exact(pd.crosstab(a.any_other,a.p_over_baseline>=1))[1]; print('p P>=baseline',p)
