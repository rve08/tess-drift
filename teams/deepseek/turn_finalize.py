"""Merge Gaia DR4 third-body flags into the final turning-orbit table and sort it.
No candidate selection depends on these flags; they are only post-measurement context.
"""
from pathlib import Path
import pandas as pd,numpy as np
TEAM=Path(__file__).resolve().parent
B=TEAM.parent/'gpt'/'cache'/'length'
r=pd.read_csv(TEAM/'turning_orbits.csv')
sel=pd.read_csv(TEAM/'turning_sample_selection.csv'); sel=sel[sel.take200][['tic','ruwe','group']]
r=r.merge(sel,on='tic',how='left')
orbs=pd.concat([pd.read_csv(B/'two_body_orbit.csv'),pd.read_csv(B/'two_body_orbit_supp.csv')],ignore_index=True)
acc=pd.concat([pd.read_csv(B/'acceleration_astro.csv'),pd.read_csv(B/'acceleration_astro_supp.csv')],ignore_index=True)
nl=pd.read_csv(B/'non_linear_spectro.csv'); mo=pd.read_csv(B/'multiple_orbits.csv'); vim=pd.read_csv(B/'vim_fl.csv')
r['orbit_rows']=0; r['outer_orbit_periods']=''; r['gaia_accel']=False; r['gaia_nonlinear']=False
for i,row in r.iterrows():
 sid=str(int(row.source_id)); P=row.P_d; o=orbs[orbs.source_id.astype(str)==sid]
 outer=o[o.period>1.5*P]
 r.at[i,'orbit_rows']=len(o); r.at[i,'outer_orbit_periods']=';'.join(f'{x:.1f}' for x in sorted(outer.period.tolist()))
 r.at[i,'gaia_accel']=bool((acc.source_id.astype(str)==sid).any() or (mo.source_id.astype(str)==sid).any() or (vim.source_id.astype(str)==sid).any())
 r.at[i,'gaia_nonlinear']=bool((nl.source_id.astype(str)==sid).any())
r['gaia_third']= (r.outer_orbit_periods!='') | r.gaia_accel | r.gaia_nonlinear
r['geometry_sensitive']=(r.omega_deg.abs()<10)|(r.omega_deg.abs()>170)
def note(z):
    if z.turns_3x: return 'FAST in both width geometries'
    if z.fast_p4 or z.fast_cat:
        return ('fast in measured-width geometry only' if z.fast_p4 else 'fast in catalogue-duration geometry only')+'; geometry-sensitive near omega=0/180'
    if z.turns and z.ratio_to_expected>1.5: return 'significant turn, near 3x generous maximum; geometry-sensitive'
    if z.turns: return 'significant turning, below 3x generous maximum'
    return 'no significant line; not a fast-turn lead'
r['note']=r.apply(note,axis=1)
# best first: robust fast, then detected turns by ratio-to-expected, then non-turns by ratio
r['sort1']=~r.turns_3x; r['sort2']=~r.turns; r['sort3']=-r.ratio_to_expected; r['sort4']=-r.slope_sig
r=r.sort_values(['sort1','sort2','sort3','sort4']).drop(columns=['sort1','sort2','sort3','sort4']).reset_index(drop=True)
r.insert(0,'new_rank',range(1,len(r)+1))
r.to_csv(TEAM/'turning_orbits.csv',index=False)
print(r[['new_rank','tic','P_d','turn_deg_yr','turn_cat_deg_yr','ratio_to_expected','ratio_cat','slope_sig','turns','turns_3x','gaia_third','outer_orbit_periods','note']].head(15).to_string(index=False))
print('\ncounts',len(r),'turns',int(r.turns.sum()),'fastp4',int(r.fast_p4.sum()),'fastcat',int(r.fast_cat.sum()),'fastrob',int(r.turns_3x.sum()),'gaia3',int(r.gaia_third.sum()))
