import numpy as np,pandas as pd
from astropy.timeseries import LombScargle
for tic in ['238878215','76748236']:
 d=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); d=d[d.rv_validity_flag.astype(str).str.lower()=='true']; t=d.obs_time_rv.to_numpy()-1802.5; y=d.radial_velocity.to_numpy(); sig=d.radial_velocity_error.to_numpy()
 yr=(t-t.mean())/365.25
 # remove cubic trend (all points)
 X=np.array([yr**k for k in range(4)]).T; q,*_=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None); r=y-X@q
 print('\n===',tic,'n',len(t),'trend residual rms',r.std())
 f=np.linspace(1/100.,10,200000); pw=LombScargle(t,r,sig).power(f,normalization='standard')
 idx=np.argsort(pw)[-10:][::-1]
 for i in idx[:10]: print('  P %.5f d pow %.3f'%(1/f[i],pw[i]))
 # candidate inner P from TESS
 for P0 in ([0.35127664949341814] if tic=='238878215' else [0.420466363]):
  ph=2*np.pi*t/P0; A=np.c_[np.ones_like(t),np.cos(ph),np.sin(ph)]; qq,*_=np.linalg.lstsq(A/sig[:,None],r/sig,rcond=None); rr=r-A@qq
  print('  at TESS P',P0,'amp',np.hypot(qq[1],qq[2]),'chi2 before',np.sum((r/sig)**2),'after',np.sum((rr/sig)**2),'rms',rr.std())
