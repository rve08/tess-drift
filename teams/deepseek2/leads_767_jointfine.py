import numpy as np,pandas as pd,sys
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
C=299792.458
tic='76748236'; d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400; tm=t.mean(); yr=(t-tm)/365.25
rv=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); rv=rv[rv.rv_validity_flag.astype(str).str.lower()=='true']
tr=rv.obs_time_rv.to_numpy()-1802.5; v=rv.radial_velocity.to_numpy(); se=rv.radial_velocity_error.to_numpy()
Pin=0.420466363
out=[]
for P in np.exp(np.linspace(np.log(1000),np.log(30000),400)):
 th=2*np.pi*(t-tm)/P; X=np.c_[np.ones_like(t),yr,np.cos(th),np.sin(th)]; qo,*_=np.linalg.lstsq(X,oc,rcond=None); ro=oc-X@qo; rms_oc=ro.std()
 thr=2*np.pi*(tr-tm)/P; pred=(2*np.pi/(P*86400))*C*(-qo[2]*np.sin(thr)+qo[3]*np.cos(thr))
 Xr=np.c_[np.ones_like(tr),np.cos(2*np.pi*tr/Pin),np.sin(2*np.pi*tr/Pin),pred]
 qr,*_=np.linalg.lstsq(Xr/se[:,None],v/se,rcond=None); rr=v-Xr@qr; chi_rv=np.sum((rr/se)**2)
 out.append((chi_rv,np.sum((ro/15)**2),P,np.hypot(qo[2],qo[3]),qr[3],rms_oc,rr.std()))
out.sort(key=lambda z:z[0]+z[1])
print('best joint (P, O-C amp, RV scale, chiRV, chiOC):')
for z in out[:15]: print('  P %.0f Kpred %.1f? ampOC %.0f Kpair %.1f scale %.2f chiRV %.0f chiOC %.1f rmsOC %.1f rmsRV %.1f'%(z[2], np.hypot(z[3],0), z[3], z[3]*2*np.pi/(z[2]*86400)*C, z[4], z[0], z[1], z[5], z[6]))

