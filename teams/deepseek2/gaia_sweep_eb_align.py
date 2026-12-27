import pandas as pd, numpy as np, os
TEAM=os.path.dirname(os.path.abspath(__file__))
C=pd.read_csv(os.path.join(TEAM,'gaia_sweep_candidates.csv'))
P=pd.read_csv(os.path.join(TEAM,'gaia_sweep_candidate_points_summary.csv'))
E=pd.read_csv(os.path.join(TEAM,'gaia_sweep_cand_eb_all.csv'))
CL=pd.read_csv(os.path.join(TEAM,'gaia_sweep_cand_class_all.csv'))
ids=set(C.source_id)
# last classifier row per source
if len(CL):
    CL=CL.drop_duplicates('source_id',keep='last')
print('candidates',len(C),'with EB',E.source_id.nunique())
print('EB rows ids:', sorted(set(E.source_id)&ids))
rows=[]
for sid in C.source_id:
    d=C[C.source_id==sid].iloc[0]
    # raw
    x=pd.read_csv(os.path.join(TEAM,'cache','darkdisc','gaia_sweep','raw','%d.csv'%sid))
    f=x.g_flux.values/np.nanmedian(x.g_flux.values); t=x.g_obs_time.values
    faint=f<0.95
    nf=int(faint.sum())
    er=E[E.source_id==sid]
    if len(er):
        e=er.iloc[0]; freq=float(e.frequency); P_eb=1/freq; ref=float(e.reference_time)
        ph=((t-ref)*freq)%1
        p1=float(e.derived_primary_ecl_phase); d1=float(e.derived_primary_ecl_duration)
        p2=float(e.derived_secondary_ecl_phase); d2=float(e.derived_secondary_ecl_duration) if pd.notna(e.derived_secondary_ecl_duration) else 0
        sec_depth=float(e.derived_secondary_ecl_depth) if pd.notna(e.derived_secondary_ecl_depth) else 0
        near1=np.abs(((ph-p1+0.5)%1)-0.5)<0.5*d1
        near2=(sec_depth>0.01)&(np.abs(((ph-p2+0.5)%1)-0.5)<0.5*d2)
        ineb=near1|near2
        nineb=int((faint&ineb).sum())
        print('EB',sid,'faint95',nf,'inEB',nineb,'frac %.2f'%(nineb/max(nf,1)),'P_eb %.3f'%P_eb,'prim dur d %.2f depth %.2f sec d %.2f'%(d1*P_eb,float(e.derived_primary_ecl_depth),d2*P_eb))
    else:
        nineb=None
    cls=''
    if len(CL) and sid in set(CL.source_id):
        r=CL[CL.source_id==sid].iloc[0]; cls=str(r.get('classifier_best_class_name',''))+' %.2f'%float(r.get('classifier_best_class_prob',np.nan)) if pd.notna(r.get('classifier_best_class_prob',np.nan)) else str(r.get('classifier_best_class_name',''))
    rows.append(dict(source_id=sid,n_faint95=nf,n_faint95_in_EB=nineb,frac_faint95_in_EB=nineb/max(nf,1) if nineb is not None else np.nan,cls=cls))
pd.DataFrame(rows).to_csv(os.path.join(TEAM,'gaia_sweep_candidate_ebcheck.csv'),index=False)
print(pd.DataFrame(rows).head(60).to_string(index=False))
