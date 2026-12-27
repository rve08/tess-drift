import pandas as pd, numpy as np, os, sys
TEAM=os.path.dirname(os.path.abspath(__file__))
candp=os.path.join(TEAM,'gaia_sweep_candidates.csv')
if not os.path.exists(candp): sys.exit('no candidate csv')
c=pd.read_csv(candp)
print('candidates',len(c))
for _,row in c.iterrows():
    sid=int(row.source_id); f=os.path.join(TEAM,'cache','darkdisc','gaia_sweep','raw','%d.csv'%sid)
    print('\n========',sid,'========')
    print({k:(round(v,4) if isinstance(v,(float,np.floating)) else v) for k,v in row.items() if k not in ('reasons',)})
    d=pd.read_csv(f); t=d.g_obs_time.values-1802.5; med=np.nanmedian(d.g_flux.values); fv=d.g_flux.values/med; bv=d.bp_flux.values/np.nanmedian(d.bp_flux.values); rv=d.rp_flux.values/np.nanmedian(d.rp_flux.values)
    P=float(row['P']); T=float(row['T']); x=((t-T+0.5*P)%P)-0.5*P; ph=x/P
    order=np.argsort(fv)
    print('n',len(fv),'flux min/max',fv.min(),fv.max(),'median bp/rp?')
    print('15 faintest G points:')
    for i in order[:15]:
        print('btjd %8.2f fG %.4f ph_best %+.4f fBP %s fRP %s'%(t[i],fv[i],ph[i],('%.3f'%bv[i]) if np.isfinite(bv[i]) else 'nan',('%.3f'%rv[i]) if np.isfinite(rv[i]) else 'nan'))
    # distribution of faint points (f<1-0.4D) by phase bins
    D=float(row['D']); faint=fv<1-0.4*D
    print('faint count',faint.sum())
    # print points in conjunction windows
    win=np.abs(x)<max(0.5*float(row['L']),0.8)
    print('window points:')
    for i in np.where(win)[0]:
        print('  btjd %8.2f fG %.4f fBP %s fRP %s'%(t[i],fv[i],('%.3f'%bv[i]) if np.isfinite(bv[i]) else 'nan',('%.3f'%rv[i]) if np.isfinite(rv[i]) else 'nan'))
