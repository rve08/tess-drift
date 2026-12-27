import pandas as pd, numpy as np, os
TEAM=os.path.dirname(os.path.abspath(__file__))
R=pd.read_csv(os.path.join(TEAM,'gaia_sweep_results.csv'))
P=pd.read_csv(os.path.join(TEAM,'gaia_sweep_candidate_points_summary.csv'))
E=pd.read_csv(os.path.join(TEAM,'gaia_sweep_candidate_ebcheck.csv'))
A=5404908173836312448; B=427087807010098048
CAND=5593826360487373696; WEAK=3051609624280753664; LPVS=4072838768640644480
EBIDS=set(pd.read_csv(os.path.join(TEAM,'gaia_sweep_cand_eb_all.csv')).source_id.astype(int))
# merge columns
for col in ['source_id']:
    R[col]=R[col].astype('int64')
extra=P.drop(columns=[c for c in ['part','cls','G','P_gaia','sn','P_fit','T','L','D','hit','cov'] if c in P.columns],errors='ignore')
R=R.merge(extra,on='source_id',how='left')
R=R.merge(E[['source_id','n_faint95','n_faint95_in_EB','frac_faint95_in_EB']],on='source_id',how='left')
R['vet']=''
R['vet_reason']=''
raw=R['find'].astype(str).str.lower().eq('true')
for idx in R.index[raw]:
    sid=int(R.at[idx,'source_id'])
    if sid==A or sid==B:
        R.at[idx,'vet']='known_control_recovered'
        R.at[idx,'vet_reason']='known dark-disc control; passes the pre-registered rule'
    elif sid==CAND:
        R.at[idx,'vet']='candidate_after_vet'
        R.at[idx,'vet_reason']='17/17 faint and 13/13 deep G epochs all at the slow conjunction; no short-period EB solution; still LPV-classified and needs kill checks'
    elif sid==WEAK:
        R.at[idx,'vet']='weak_lead_after_vet'
        R.at[idx,'vet_reason']='only one deep epoch (11%) plus two shallow 4-5% epochs near conjunction; no EB solution; low confidence'
    elif sid in EBIDS:
        R.at[idx,'vet']='rejected_short_period_EB'
        fe=R.at[idx,'frac_faint95_in_EB']
        R.at[idx,'vet_reason']='Gaia vari_eclipsing_binary short-period solution explains %.0f%% of the G<0.95 epochs' % (100*fe if np.isfinite(fe) else np.nan)
    elif sid==LPVS:
        R.at[idx,'vet']='rejected_LPV_smooth_variation'
        R.at[idx,'vet_reason']='Gaia class LPV (0.996); phase-binned light curve varies smoothly/continuously from 0.62 to 1.23 across the whole lap, not a localized slow eclipse'
    else:
        nd=R.at[idx,'n_deep_total']; nn=R.at[idx,'n_deep_near_conj']; fd=R.at[idx,'frac_deep_near_conj']
        if sid in (1992612216849040640,4144848499567925120):
            R.at[idx,'vet']='rejected_LPV_or_all_lap_variability'
            R.at[idx,'vet_reason']='LPV-like flux changes at many phases; deep-point fraction near conjunction %s; not a clean slow eclipse' % (('%.2f'%fd) if np.isfinite(fd) else 'nan')
        else:
            R.at[idx,'vet']='rejected_all_lap_faintness'
            R.at[idx,'vet_reason']='deep faint points occur at many phases; only %s of %s deep points near a conjunction' % (int(nn) if np.isfinite(nn) else '?',int(nd) if np.isfinite(nd) else '?')
R.to_csv(os.path.join(TEAM,'gaia_sweep.csv'),index=False)
cand=R[raw].copy()
cand.to_csv(os.path.join(TEAM,'gaia_sweep_candidates.csv'),index=False)
print('all',len(R),'raw finds',len(cand))
print(cand.vet.value_counts().to_string())
print('\nKept/vetted top:')
cols=['source_id','part','cls','sn','P','L','frac','D','cov','hit','miss','ratio','n_deep_total','n_deep_near_conj','frac_deep_near_conj','frac_faint95_in_EB','vet']
print(cand[cand.vet.isin(['known_control_recovered','candidate_after_vet','weak_lead_after_vet'])][cols].round(2).to_string(index=False))
print('\nRejected with no EB solution:')
print(cand[(~cand.source_id.isin(EBIDS))&(~cand.vet.isin(['known_control_recovered','candidate_after_vet','weak_lead_after_vet']))][cols].sort_values('frac_deep_near_conj',ascending=False).round(2).to_string(index=False))
# clean non-raw nibble file
print('\nall status',R.status.value_counts().to_dict())
