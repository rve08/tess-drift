import pandas as pd, numpy as np
ROOT='teams/deepseek2/cache/kill_two_tippers'
f=pd.read_csv(ROOT+'/tess_sector_fits.csv'); f['tic']=f.tic.astype(str)
def mag(frac): return -2.5*np.log10(1-frac)
print('=== 349 QLP SAP')
x=f[(f.tic=='349202681')&(f.prov=='QLP')&(f.kind=='SAP_FLUX')].sort_values('sector')
print(x[['sector','tmean','d_p','e_d_p','fwhm_p_h','e_fwhm_p_h','d_s','e_d_s','fwhm_s_h','e_fwhm_s_h','T_p','T_s']].round(5).to_string(index=False))
print('rel depth p S7->S88 %', (x.d_p.iloc[-1]/x.d_p.iloc[0]-1)*100, 'peak', (x.d_p.max()/x.d_p.iloc[0]-1)*100)
print('rel fwhm p %',(x.fwhm_p_h.iloc[-1]/x.fwhm_p_h.iloc[0]-1)*100,'fwhm s %',(x.fwhm_s_h.iloc[-1]/x.fwhm_s_h.iloc[0]-1)*100)
print('primary mags', [round(mag(v),4) for v in x.d_p]); print('secondary mags',[round(mag(v),4) for v in x.d_s])
# separation stats
sep=x.T_s.to_numpy()-x.T_p.to_numpy(); sep=np.where(sep<0,sep+x.P_local.to_numpy(),sep)
print('sep days',sep, 'diff first-last',sep[0]-sep[-1], 'hours',(sep[0]-sep[-1])*24, 'years',(x.tmean.iloc[-1]-x.tmean.iloc[0])/365.25)
print('=== 453 TESS')
for prov,kind in [('TESS-SPOC','PDCSAP_FLUX'),('TESS-SPOC','SAP_FLUX')]:
    y=f[(f.tic=='453535118')&(f.prov==prov)&(f.kind==kind)].sort_values('sector')
    print(prov,kind); print(y[['sector','tmean','d_p','e_d_p','fwhm_p_h','e_fwhm_p_h','d_s','e_d_s','fwhm_s_h','e_fwhm_s_h']].round(5).to_string(index=False))
    print(' primary mags',[round(mag(v),4) for v in y.d_p],'secondary mags',[round(mag(v),4) for v in y.d_s])
    print(' rel change p depth %',(y.d_p.iloc[-1]/y.d_p.iloc[0]-1)*100,'s',(y.d_s.iloc[-1]/y.d_s.iloc[0]-1)*100,'p fwhm %',(y.fwhm_p_h.iloc[-1]/y.fwhm_p_h.iloc[0]-1)*100,'s fwhm %',(y.fwhm_s_h.iloc[-1]/y.fwhm_s_h.iloc[0]-1)*100)
y=f[(f.tic=='453535118')&(f.prov=='QLP')&(f.kind=='SAP_FLUX')].sort_values('sector')
print('QLP SAP 453'); print(y[['sector','tmean','d_p','e_d_p','fwhm_p_h','e_fwhm_p_h','d_s','e_d_s','fwhm_s_h','e_fwhm_s_h']].round(5).to_string(index=False))
# ASAS3 453 numbers
print('=== ASAS3 453 conversion')
for A,e in [(0.1184,0.0093),(0.1025,0.0085),(0.118612,0.00941),(0.102847,0.00857),(0.094,0.0),(0.0851,0.0),(0.1063,0.0026)]:
    frac=1-10**(-0.4*A); ef=10**(-0.4*A)*np.log(10)*0.4*e
    print('A %.4f+-%.4f mag -> frac %.4f +- %.4f'%(A,e,frac,ef))
# D90 interpolation
inj=pd.read_csv(ROOT+'/asas3/asas3_349202681_injection.csv')
for tag in ['primary','secondary']:
    s=inj[inj.template==tag]
    print(tag,list(zip(s.depth_frac,s.n_recovered,s.frac_recovered)))
print('ASAS-SN 349 g depths', pd.read_csv(ROOT+'/asassn/../asassn_local_fits.csv').query("tic==349202681 and band=='g' and which=='P' and n_in>=5")[['season','t_mean','depth_mag','e_depth_mag','n_in']].round(4).to_string(index=False))
