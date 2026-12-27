import numpy as np, pandas as pd, ast, os
from scipy import optimize

D = 'cache/disc_spectra/gaia'
samp = pd.read_csv(os.path.join(D, 'sampling_wavelength/gaia-dr4-sampling-wavelength-used-for-astrophysical-parameter-estimation/cu8-wavelength-sampling-BPRP.csv'), comment='#')
u_grid_rp = samp['rp_sample'].values
w_grid_rp = samp['rp_waves'].values
u_grid_bp = samp['bp_sample'].values
w_grid_bp = samp['bp_waves'].values

def parse_arr(s):
    if not isinstance(s, str): return None
    return np.array(ast.literal_eval(s), dtype=float)

def norm_spec(flux, u, u1=20, u2=45):
    mask = (u >= u1) & (u <= u2) & np.isfinite(flux)
    if mask.sum() < 3: return None
    c = np.median(flux[mask])
    if not np.isfinite(c) or c <= 0: return None
    return flux / c

stars = {
 'A': dict(sid=5404908173836312448, phot='cache/darkdisc/epoch_full_135917659.csv', t0=2335.89, P=583.64),
 'B': dict(sid=427087807010098048, phot='cache/disc_spectra/gaia/427087807010098048_EPOCH_PHOTOMETRY.csv', t0=2422.4, P=240.452),
}

for name, s in stars.items():
    print('\n================', name, '================')
    es = pd.read_csv(os.path.join(D, '%d_EPOCH_SPECTRUM_XP.csv' % s['sid']))
    ph = pd.read_csv(s['phot'])
    print('epoch spectra', es.shape, 'phot', ph.shape)
    # merge on transit_id
    m = es.merge(ph[['transit_id','g_obs_time','g_flux','g_flux_error','g_mag']], on='transit_id', how='left', suffixes=('_xp','_ph'))
    print('matched', m['g_flux'].notna().sum(), 'of', len(m), 'xp times', m['rp_obs_time'].min(), m['rp_obs_time'].max())
    gm = np.nanmedian(m['g_flux'].values)
    m['g_ratio'] = m['g_flux']/gm
    phase = ((m['rp_obs_time'].values - s['t0'])/s['P']) % 1
    phase = np.where(phase>0.5, phase-1, phase)
    m['phase'] = phase
    print('G flux ratio quantiles', np.nanpercentile(m['g_ratio'], [0,1,5,10,50,90,95,100]))
    # count deep
    print('epochs g_ratio<0.9:', (m.g_ratio<0.9).sum(), 'phase window |ph|<0.04', (np.abs(phase)<0.04).sum())
    # stack all, out-of-eclipse, in-eclipse
    def stack(rows, label):
        arrs=[]; times=[]; good=0
        for i,row in rows.iterrows():
            u=parse_arr(row['rp_pseudo_wavelength']); f=parse_arr(row['rp_flux']); e=parse_arr(row['rp_flux_error'])
            if u is None or f is None or len(u)!=60: continue
            # mask non-finite
            fn=norm_spec(f,u)
            if fn is None: continue
            arrs.append(fn); times.append(row['rp_obs_time']); good+=1
        if not arrs:
            print(label,'no spectra'); return None
        A=np.array(arrs)
        med=np.nanmedian(A,axis=0); mean=np.nanmean(A,axis=0); std=np.nanstd(A,axis=0,ddof=1)
        print(label, 'n', good, 'median norm at i0,i17,i18,i30', med[[0,17,18,30]])
        return med, std, good, A
    allst = stack(m, 'ALL')
    out = m[(m.g_ratio>0.95) & (np.abs(m.phase)>0.08)]
    inst = m[(m.g_ratio<0.9)]
    out_st = stack(out, 'OUT (g_ratio>0.95,|phase|>0.08)')
    in_st = stack(inst, 'IN (g_ratio<0.9)')
    wide = m[(m.phase>0.12)&(m.phase<0.46)]
    wide_st=stack(wide,'WIDE phase 0.12-0.46')
    # print stacked RP centroid around Halpha from ALL
    if allst:
        med=allst[0]
        # map sample u from first row pseudo to wavelength
        u0=parse_arr(es.iloc[0]['rp_pseudo_wavelength'])
        lam=np.interp(u0, u_grid_rp, w_grid_rp)
        print('u and lambda for RP samples:')
        for i in range(0,60):
            if 630 < lam[i] < 690 or i<5:
                print('i %2d u %8.3f lam %8.2f med %.5f std %.5f' % (i,u0[i],lam[i],med[i],allst[1][i]))
    # Save stacked arrays and metadata
    if allst:
        u0=parse_arr(es.iloc[0]['rp_pseudo_wavelength'])
        lam=np.interp(u0,u_grid_rp,w_grid_rp)
        df=pd.DataFrame({'i':np.arange(60),'u_rp':u0,'wavelength_nm':lam,'med_all':allst[0],'std_all':allst[1],
                         'med_out': out_st[0] if out_st else np.nan, 'med_in': in_st[0] if in_st else np.nan,
                         'med_wide': wide_st[0] if wide_st else np.nan})
        df.to_csv('cache/disc_spectra/gaia/%s_stacked_rp.csv'%name,index=False)
        # Save selected epoch flags table
        m[['transit_id','rp_obs_time','bp_obs_time','g_ratio','phase','rp_ccd_proc_flags','bp_ccd_proc_flags']].to_csv('cache/disc_spectra/gaia/%s_epoch_xp_phot_join.csv'%name,index=False)
