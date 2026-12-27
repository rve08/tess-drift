import pandas as pd, numpy as np
REF=936.875
ctrl={'A':dict(sid=5404908173836312448, file='cache/darkdisc/epoch_full_135917659.csv',
        P=581.514127194115,e=0.3314379913552277,tper=-2.437032308684593,omega=130.35562086284676),
      'B':dict(sid=427087807010098048, file='cache/disc_spectra/gaia/427087807010098048_EPOCH_PHOTOMETRY.csv',
        P=241.20175458484377,e=0.4567502844274822,tper=-75.37711485833071,omega=108.69608750985101)}
def conjunction_T(P,e,tper,omega,nu_deg):
    nu=np.radians(nu_deg)
    E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2))
    return REF+tper+(E-e*np.sin(E))/(2*np.pi)*P
for name,c in ctrl.items():
    d=pd.read_csv(c['file'])
    t=d.g_obs_time.values-1802.5
    f=d.g_flux.values/np.median(d.g_flux.values)
    s=d.g_flux_error.values/np.median(d.g_flux.values)
    print('\n====',name,'==== n',len(d),'median flux',np.median(d.g_flux.values),'g_ratio min',f.min())
    print('g flux error median',np.median(d.g_flux_error.values)/np.median(d.g_flux.values),'scatter MAD',1.4826*np.median(abs(f-np.median(f))))
    # conjunction times
    for nu in [90-c['omega'],270-c['omega']]:
        T=conjunction_T(c['P'],c['e'],c['tper'],c['omega'],nu)
        print('conjunction nu=%.1f T_btjd=%.2f'%(nu,T))
    # phase relative to conjunction for nu1 & nearest lap
    Ts=[conjunction_T(c['P'],c['e'],c['tper'],c['omega'],nu) for nu in [90-c['omega'],270-c['omega']]]
    print('faintest points')
    order=np.argsort(f)
    for i in order[:20]:
        ph=[((t[i]-T+c['P']/2)%c['P']-c['P']/2)/c['P'] for T in Ts]
        print('btjd %9.2f ratio %.3f err %.4f phase_nu1 %+.3f phase_nu2 %+.3f'%(t[i],f[i],s[i],ph[0],ph[1]))
    # hist phases from either conjunction
    print('number g_ratio<0.9', (f<0.9).sum(), '<0.95', (f<0.95).sum())
