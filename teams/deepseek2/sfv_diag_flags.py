import pandas as pd, numpy as np
import sfv_lib as L
d=pd.read_csv(L.OUT/'sfv_controls_faint_visits.csv')
for tic in [353151196,185615681,178010808]:
    sid=L.GAIA[tic]
    x=pd.read_csv(L.CSVD/f'{sid}.csv', low_memory=False)
    t=x.g_obs_time.values.astype(float)-1802.5
    f=d[d.tic==tic]
    print('\n===',tic,'rows',len(x),'faint rows',len(f))
    for tt in f.t_btjd.values[:12]:
        i=np.argmin(abs(t-tt))
        r=x.iloc[i]
        print('t %.3f gf %.1f'%(t[i], r.g_flux), 'acq',r.transit_acq_flags,'proc',r.transit_proc_flags,'ccd',str(r.phot_ccd_proc_flags)[:110],'xp',r.xp_ccd_info_flags)
    # how many visits have xp flag nonzero, ccd[:10] nonzero, acq variety
    def par(s):
        try: return np.array([int(float(v)) for v in str(s).strip('()').split(',') if v.strip()!=''])
        except: return np.array([])
    ccd=[par(s)[:10] for s in x.phot_ccd_proc_flags]
    xp=[par(s) for s in x.xp_ccd_info_flags]
    print('ccd[:10]>0',sum(a.size and a.max()>0 for a in ccd),'xp>0',sum(a.size and a.max()>0 for a in xp),'of',len(x))
    print('acq uniques', pd.Series(x.transit_acq_flags).value_counts().head(8).to_dict(), 'proc uniques', pd.Series(x.transit_proc_flags).value_counts().head(8).to_dict())
