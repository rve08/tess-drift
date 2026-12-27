import numpy as np,pandas as pd,sys
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
C=299792.458
for tic in ['238878215','76748236']:
 d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400; tm=t.mean(); yr=(t-tm)/365.25; soc=15.0
 rv=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); rv=rv[rv.rv_validity_flag.astype(str).str.lower()=='true']
 tr=rv.obs_time_rv.to_numpy()-1802.5; v=rv.radial_velocity.to_numpy(); se=rv.radial_velocity_error.to_numpy(); yrr=(tr-tm)/365.25; Pin=0.35127664949341814 if tic=='238878215' else 0.420466363
 print('\n===',tic)
 for P in ([2000,3000,3787,4000,4199,4500,5000] if tic=='238878215' else [1500,2000,2445,3000,4000,5000,6000,8000,10000,12000,15000,20000,30000]):
  th=2*np.pi*(t-tm)/P; X=np.c_[np.ones_like(t),yr,np.cos(th),np.sin(th)]; qo,*_=np.linalg.lstsq(X/soc,oc/soc,rcond=None); ro=oc-X@qo; chi_oc=np.sum((ro/soc)**2)
  thr=2*np.pi*(tr-tm)/P; pred=(2*np.pi/(P*86400))*C*(-qo[2]*np.sin(thr)+qo[3]*np.cos(thr))
  Xr=np.c_[np.ones_like(tr),np.cos(2*np.pi*tr/Pin),np.sin(2*np.pi*tr/Pin),pred]
  qr,*_=np.linalg.lstsq(Xr/se[:,None],v/se,rcond=None); rr=v-Xr@qr; chi_rv=np.sum((rr/se)**2)
  # refit RV with scale fixed 1 (include pred as fixed no coefficient): design [1,cos,sin], subtract pred
  Xf=np.c_[np.ones_like(tr),np.cos(2*np.pi*tr/Pin),np.sin(2*np.pi*tr/Pin)]
  qf,*_=np.linalg.lstsq(Xf/se[:,None],(v-pred)/se,rcond=None); rf=(v-pred)-Xf@qf; chi_fix=np.sum((rf/se)**2)
  print(' P %6d chi_oc %.1f rms %.1f | chi_rv(scale free) %.0f scale %.2f | chi_rv(scale=1) %.0f rms %.1f'%(P,chi_oc,ro.std(),chi_rv,qr[3],chi_fix,rf.std()))
