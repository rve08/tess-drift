"""64-ds2-a: do faint visits of the 16 controls cluster in line-up windows?
(all-visit window counts vs faint-visit counts)."""
import numpy as np, pandas as pd
import sfv_lib as L

meta=pd.read_csv(L.OUT/'sfv_controls_meta.csv')
faint=pd.read_csv(L.OUT/'sfv_controls_faint_visits.csv')
rng=np.random.default_rng(20261226)
rows=[]
for _,m in meta.iterrows():
    tic=int(m.tic); sid=int(m.gaia_dr4)
    st=L.load_epoch(sid); t=st['t']
    orow=pd.Series(dict(period=m.P, eccentricity=m.e, arg_periastron=m.omega_deg,
         t_periastron=m.Tp_btjd-936.875, period_error=m.period_error,
         t_periastron_error=m.t_periastron_error, eccentricity_error=m.eccentricity_error,
         arg_periastron_error=m.arg_periastron_error, correlations=m.correlations,
         solution_type=m.orbit_type))
    P,e,om,Tp,Pd,ed,omd,Tpd=L.sample_params(orow,rng)
    u,tc,sig,du90,du270,use270=L.phase_geometry(t,P,e,om,Tp,Pd,ed,omd,Tpd)
    inw=np.abs(t-tc)<2*sig+0.5
    f=faint[faint.tic==tic]
    rows.append(dict(tic=tic,n_vis=len(t),n_inwin=int(inw.sum()),frac_win=float(inw.mean()),
                     n_faint=len(f),n_faint_inwin=int(f.in_lineup.sum()) if len(f) else 0,
                     frac_faint_inwin=float(f.in_lineup.mean()) if len(f) else np.nan,
                     med_sigma=float(np.median(sig))))
df=pd.DataFrame(rows)
df.to_csv(L.OUT/'sfv_controls_window_enrichment.csv',index=False)
pd.set_option('display.width',240)
print(df.round(3).to_string())
print('stars with >=1 faint in window (all visits):', int((df.n_faint_inwin>0).sum()), 'of',len(df))
print('total faint', int(df.n_faint.sum()), 'in window', int(df.n_faint_inwin.sum()), 'all visits', int(df.n_vis.sum()), 'in window', int(df.n_inwin.sum()))
print('expected faint-in-window if random:', float((df.frac_win*df.n_faint).sum()))
