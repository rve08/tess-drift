import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np,pandas as pd
import short_asassn as sa
for tic in ['249892331','143603179']:
 g,v=sa.build_template(tic); E=sa.EPH[tic]
 print('\n===',tic,'whole-phase ASAS-SN')
 for band in ['g','V']:
  d=pd.read_csv(f'teams/deepseek2/cache/short/asassn_{tic}.csv',comment='#',low_memory=False); d=d[(d.band==band)&(d.detected==1)&d.mag.notna()&d.mag_err.notna()].copy(); d['t']=d.bjd-2457000; d['yr']=np.floor(d.t/365.25).astype(int)
  rows=[]
  for yr,z in d.groupby('yr'):
   if len(z)<30: continue
   r=sa.fit_season(z.t.to_numpy(),(z.mag-np.median(z.mag)).to_numpy(),z.mag_err.to_numpy(),E['P'],E['T0p'],g,v,center_phase=0.0,half=0.5,broad=0.05)
   if r: rows.append(dict(yr=yr,t=z.t.mean(),n=r['n'],delta=r['delta'],err=r['err_emp'],amp=r['amp'],rms=r['rms'],chi2r=r['scaled_chi2']))
  r=pd.DataFrame(rows); print('\n',band); print(r.round(6).to_string(index=False)) if len(r) else print('none')
  if len(r): r.to_csv(f'teams/deepseek2/short_{tic}_asassn_{band}_whole.csv',index=False)
