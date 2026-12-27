import pandas as pd, numpy as np
d=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str)
for c in ['lap_d','lap_err_d','gaia_outer_d','gaia_outer_err_d','dr3_outer_d','stretch','inner_period_d','baseline_d','n_laps','g_mag','sep_arcsec']:
    d[c]=pd.to_numeric(d[c],errors='coerce')
o=d[d['compare']=='OTHER'].copy()
o['ratio_max']=abs(o.gaia_outer_d-o.lap_d)/o[['gaia_outer_d','lap_d']].max(axis=1)
o['frac_paper']=abs(o.gaia_outer_d-o.lap_d)/o.lap_d
stars=sorted(o.star.unique())
def matches_tol(lap,err,g,ge):
    if not np.isfinite(lap) or not np.isfinite(g): return []
    if np.isfinite(err) and np.isfinite(ge) and err>0 and ge>0: tol=3*np.sqrt(err*err+ge*ge)
    else: tol=0.05*g
    out=[]
    for k in [1,2,3,4,5]:
        if abs(lap-g*k)<=tol or abs(g-lap*k)<=tol: out.append(k)
    return out
rows=[]
for star in stars:
    ro=o[o.star==star]
    ratio=ro.ratio_max.min()
    near=bool(ratio<=0.05)
    hits=[]
    gvals=ro[['gaia_outer_d','gaia_outer_err_d']].drop_duplicates().values
    other=d[(d.star==star)&(d['compare']!='OTHER')]
    for _,rr in other.iterrows():
        for g,ge in gvals:
            k=matches_tol(rr.lap_d,rr.lap_err_d,g,ge)
            if k: hits.append(dict(paper=rr.paper,lap=rr.lap_d,lap_err=rr.lap_err_d,match=k,compare=rr['compare']))
    agree=len(hits)>0
    r1=ro.sort_values('frac_paper',ascending=False).iloc[0]
    # primary paper lap = latest paper year; if tie within a year, smallest error
    ro2=ro.copy(); ro2['year']=ro2.paper.str.extract(r'(20\d\d)')[0].astype(int)
    py=ro2.year.max(); rp=ro2[ro2.year==py].sort_values('lap_err_d').iloc[0]
    rows.append(dict(star=star,n_other_rows=len(ro),papers='; '.join(ro.paper.unique()),
                     all_other_laps='; '.join(f'{a.lap_d:g}+-{a.lap_err_d:g} ({a.paper.split(" arXiv")[0]})' for _,a in ro.iterrows()),
                     lap_paper_primary=rp.lap_d,lap_paper_primary_err=rp.lap_err_d,
                     paper_primary=rp.paper,gaia_outer_d=ro.gaia_outer_d.iloc[0],gaia_outer_err_d=ro.gaia_outer_err_d.iloc[0],
                     gaia_solution=ro.gaia_solution.iloc[0],frac_gap_primary=abs(ro.gaia_outer_d.iloc[0]-rp.lap_d)/rp.lap_d,
                     ratio_maxdenom_min=ratio,
                     near_miss_5pct=near,other_paper_agrees=agree,real_contradiction=not(near or agree),
                     agree_detail='; '.join(f'{h["paper"].split(" arXiv")[0]} {h["lap"]:.1f} k={h["match"]}' for h in hits[:2])))
clean=pd.DataFrame(rows)
clean.to_csv('teams/deepseek2/who_clean.csv',index=False)
print('unique',len(clean),'near5',clean.near_miss_5pct.sum(),'agree',clean.other_paper_agrees.sum(),'both', (clean.near_miss_5pct&clean.other_paper_agrees).sum(),'real',clean.real_contradiction.sum())
print(clean[clean.real_contradiction].sort_values('frac_gap_primary',ascending=False)[['star','lap_paper_primary','gaia_outer_d','frac_gap_primary','ratio_maxdenom_min']].to_string(index=False))
print('\nREMOVED:')
print(clean[~clean.real_contradiction][['star','near_miss_5pct','other_paper_agrees','ratio_maxdenom_min','agree_detail']].to_string(index=False))
