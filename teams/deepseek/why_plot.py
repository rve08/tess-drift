"""Make the two main figures for why_349202681.md (system Python has matplotlib)."""
from pathlib import Path
import json,sys
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
TEAM=Path(__file__).resolve().parent
obs=pd.read_csv(TEAM/'tess_sector_own_p4.csv'); obs=obs[obs.kind=='SAP_FLUX'].copy()
md=pd.read_csv(TEAM/'tess_model_vs_obs.csv')
pv=json.loads((TEAM/'model_predictions_by_variant.json').read_text())
fp=pd.read_csv(TEAM/'forecast_2027_pairs.csv')
x=np.load(TEAM/'fit_tess_physical_x.npy'); P,e,om,omdot,c,cdot,R1a,R2a,J,Mref,alpha=x[:11]; tref=2967.81319
to=2014.94+obs.Tp.values/365.25
to_m=2014.94+md.Tp_obs.values/365.25

def yr(t): return 2014.94+np.asarray(t)/365.25

fig,ax=plt.subplots(2,2,figsize=(13,9),dpi=150)
# widths
a=ax[0,0]
a.plot(to,obs.fwhm_p_h,'o',color='C0',label='primary observed (p=4)')
a.plot(to,obs.fwhm_s_h,'s',color='C3',label='secondary observed')
a.plot(to_m,md.fwhm_p_h_model,'-',color='C0',label='BOTH model')
a.plot(to_m,md.fwhm_s_h_model,'-',color='C3')
# turning-only points joined
for col,color,mark in [('fwhm_p_h','C0','.'),('fwhm_s_h','C3','.')]:
 vals=[pv['turns_only'][str(s)][col] for s in [7,34,61,88]]
 a.plot(to_m,vals,'--',color=color,alpha=.7,label='turning-only '+('primary' if color=='C0' else 'secondary'))
# forecast points
a.plot(yr(fp.primary_btjd),fp.fwhm_p_h,'*',color='C0',ms=3)
a.plot(yr(fp.primary_btjd),fp.fwhm_s_h,'*',color='C3',ms=3)
a.set_xlabel('calendar year (BTJD-0 = 2014 Dec 8)'); a.set_ylabel('FWHM (h)')
a.set_title('Eclipse length: both grow; apsidal-only predicts opposite'); a.legend(fontsize=7,ncol=2); a.grid(alpha=.25)

# depths
a=ax[0,1]
a.plot(to,obs.dp,'o',color='C0',label='primary observed')
a.plot(to,obs.ds,'s',color='C3',label='secondary observed')
a.plot(to_m,md.depth_p_model,'-',color='C0',label='BOTH model')
a.plot(to_m,md.depth_s_model,'-',color='C3')
for col,color in [('depth_p','C0'),('depth_s','C3')]:
 vals=[pv['turns_only'][str(s)][col] for s in [7,34,61,88]]
 a.plot(to_m,vals,'--',color=color,alpha=.7)
a.plot(yr(fp.primary_btjd),fp.depth_p_frac,'*',color='C0',ms=3)
a.plot(yr(fp.primary_btjd),fp.depth_s_frac,'*',color='C3',ms=3)
a.set_xlabel('calendar year'); a.set_ylabel('eclipse depth (fraction of SAP flux)')
a.set_title('Depth is not decisive by itself (secondary is constant in the model)'); a.legend(fontsize=8); a.grid(alpha=.25)

# separation
a=ax[1,0]
a.plot(to,obs.sep*24,'o',color='k',label='observed separation')
a.plot(to_m,md.sep_model*24,'-',color='C0',label='BOTH model')
vals=[pv['turns_only'][str(s)]['sep_h'] for s in [7,34,61,88]]
a.plot(to_m,vals,'--',color='C2',label='turning-only')
a.plot(yr(fp.primary_btjd),fp.separation_h,'*',color='C0',ms=3)
a.set_xlabel('calendar year'); a.set_ylabel('secondary - primary (hours)')
a.set_title('Eclipse separation: the secular 3 h drift'); a.legend(fontsize=8); a.grid(alpha=.25)

# omega, i
a=ax[1,1]; tg=np.linspace(1400,4800,400); dtyr=(tg-tref)/365.25
omt=om+omdot*dtyr; it=np.degrees(np.arccos(c+cdot*dtyr))
a.plot(yr(tg),omt,color='C2',label='omega (deg)')
a.set_ylabel('omega (deg)',color='C2'); a.tick_params(axis='y',labelcolor='C2'); a.set_xlabel('calendar year')
b=a.twinx(); b.plot(yr(tg),it,color='C1',label='i (deg)'); b.set_ylabel('i (deg)',color='C1'); b.tick_params(axis='y',labelcolor='C1')
a.axvline(yr(tref-c/cdot*365.25),ls=':',color='gray'); a.text(2026.1,124,'i crosses 90\N{DEGREE SIGN} ~2026',fontsize=7)
a.set_title('Best empirical geometry: omega turns and i tips through edge-on'); a.grid(alpha=.25)
h1,l1=a.get_legend_handles_labels(); h2,l2=b.get_legend_handles_labels(); a.legend(h1+h2,l1+l2,fontsize=7,loc='best')
fig.tight_layout(); fig.savefig(TEAM/'why_349202681.png'); print('wrote',TEAM/'why_349202681.png')

# N-body figure if fit exists
if (TEAM/'nbody_fit_nominal.json').exists():
    jj=json.loads((TEAM/'nbody_fit_nominal.json').read_text())
    fig,ax=plt.subplots(1,2,figsize=(11,4.2),dpi=150)
    # target vs fit rates
    a=ax[0]; a.errorbar([jj['target_omega']],[jj['target_inc']],xerr=.02364,yerr=.014,color='k',fmt='o',label='measured TESS rates')
    a.plot([jj['omega_dot']],[jj['inc_dot']],'*',ms=16,color='C1',label='best 3-body fit')
    a.set_xlabel('omega-dot (deg/yr)'); a.set_ylabel('i-dot (deg/yr)'); a.legend(); a.grid(alpha=.25)
    a.set_title('Three-body model reproduces both precession rates')
    # predicted i,omega path from fit over years (load saved nbody curve if present)
    # use empirical / made from JSON if curve exists
    p=TEAM/'nbody_best_trend.csv'
    if p.exists():
        q=pd.read_csv(p); a2=ax[1]; a2.plot(yr(q.t),q.omega_deg,color='C2',label='omega'); a2.set_ylabel('omega (deg)',color='C2')
        a3=a2.twinx(); a3.plot(yr(q.t),q.i_deg,color='C1'); a3.set_ylabel('i (deg)',color='C1')
        a2.set_xlabel('calendar year'); a2.set_title('Best 3-body solution: long-term orientation'); a2.grid(alpha=.25)
    fig.tight_layout(); fig.savefig(TEAM/'why_349202681_nbody.png'); print('wrote',TEAM/'why_349202681_nbody.png')
