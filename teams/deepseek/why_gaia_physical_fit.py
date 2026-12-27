"""Fit Gaia DR4 G epoch magnitudes with the own TESS physical solution as a
shape/timing template.  All four years are extrapolated by the fit; only the
G-band amplitude scale and yearly baseline are free.  This tests whether Gaia's
seasonal depth changes follow the same tilting geometry as TESS.
"""
from pathlib import Path
import sys,json
import numpy as np,pandas as pd
TEAM=Path(__file__).resolve().parent
sys.path.insert(0,str(TEAM)); import why_fit_physical as ff
x=np.load(TEAM/'fit_tess_physical_x.npy')
P,e,om,omdot,c,cdot,R1a,R2a,J,Mref,alpha=x[:11]
g=pd.read_csv(TEAM/'cache'/'why_349202681'/'gaia_epoch_phot_349202681.csv')
t=g.g_obs_time.values-1802.5; mag=g.g_mag.values; foe=g.g_flux_over_error.values
sig=1.0857362047581294/np.maximum(foe,1e-6)
yr=2015+np.floor(t/365.25).astype(int)
tyr=(t-ff.TREF)/365.25; omt=np.deg2rad(om+omdot*tyr); ct=np.clip(c+cdot*tyr,0,.95)
dp,ds=ff.pm.depths(t,P,e,omt,ct,Mref,ff.TREF,R1a,R2a,J,ff.U_LD,0.0)
rows=[]
for y in sorted(set(yr)):
 m=yr==y
 # columns: constant, dp if support, ds if support
 cols=[np.ones(m.sum())]; names=['m0']
 if dp[m].max()>0.01: cols.append(dp[m]); names.append('k_p_mag_per_frac')
 if ds[m].max()>0.01: cols.append(ds[m]); names.append('k_s_mag_per_frac')
 H=np.array(cols).T
 w=1/np.maximum(sig[m],0.001)**2
 A=H.T@(H*w[:,None]); b=np.linalg.solve(A,H.T@(mag[m]*w))
 rr=mag[m]-H@b; chi2=float(np.sum((rr/np.maximum(sig[m],0.001))**2)); dof=len(rr)-len(b)
 s2=max(1.0,chi2/dof); err=np.sqrt(np.diag(np.linalg.inv(A))*s2)
 d=dict(band='G',year=int(y),n=int(m.sum()),t_start=float(t[m].min()),t_end=float(t[m].max()),
        max_dp=float(dp[m].max()), max_ds=float(ds[m].max()), rms=float(np.std(rr)),chi2red=float(chi2/dof))
 for n,v,ee in zip(names,b,err): d[n]=float(v); d['e_'+n]=float(ee)
 # peak magnitude depth implied where template reaches maximum that year
 if 'k_p_mag_per_frac' in d:
  d['depth_p_mag']=float(d['k_p_mag_per_frac']*d['max_dp']); d['e_depth_p_mag']=float(d['e_k_p_mag_per_frac']*d['max_dp'])
 if 'k_s_mag_per_frac' in d:
  d['depth_s_mag']=float(d['k_s_mag_per_frac']*d['max_ds']); d['e_depth_s_mag']=float(d['e_k_s_mag_per_frac']*d['max_ds'])
 rows.append(d)
df=pd.DataFrame(rows); df.to_csv(TEAM/'gaia_season_physical_own.csv',index=False)
print(df.to_string(index=False))

# global fit: separate scales for P/S and per-year baselines, to average the sparse visits
cols=[pd.get_dummies(yr.astype(str),dtype=float).values]; names=[f'm0_{y}' for y in sorted(set(yr))]
cols += [dp[:,None],ds[:,None]]; names += ['k_p_mag_per_frac','k_s_mag_per_frac']
H=np.column_stack(cols); w=1/np.maximum(sig,0.001)**2
A=H.T@(H*w[:,None]); b=np.linalg.solve(A,H.T@(mag*w)); rr=mag-H@b; chi2=np.sum((rr/np.maximum(sig,0.001))**2); dof=len(mag)-len(b)
s2=max(1,chi2/dof); err=np.sqrt(np.diag(np.linalg.inv(A))*s2)
print('\nGLOBAL G fit chi2red',chi2/dof,'rms',np.std(rr))
for n,v,ee in zip(names,b,err): print(n,v,ee)
print('peak G depths (mag) primary,secondary',b[-2]*dp.max(),b[-1]*ds.max())
json.dump({n:float(v) for n,v in zip(names,b)}|{'rms':float(np.std(rr)),'chi2red':float(chi2/dof)},open(TEAM/'gaia_global_physical_own.json','w'),indent=2)
