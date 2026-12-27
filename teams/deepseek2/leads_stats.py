import numpy as np,pandas as pd,sys
from scipy.stats import f as fdist,chi2 as chi2dist
sys.path.insert(0,'teams/deepseek2'); import leads_oc_models as om
for tic in ['238878215','76748236']:
 d,t,oc,sig=om.get(tic,'QLP'); oc=oc*86400
 print('\n===',tic,'QLP n',len(t))
 tm=t.mean(); yr=(t-tm)/365.25
 models={}
 X=np.c_[np.ones_like(t),yr]; q,*_=np.linalg.lstsq(X,oc,rcond=None); r=oc-X@q; models['linear']=(r.std(),len(t)-2)
 X=np.c_[np.ones_like(t),yr,yr*yr]; q,*_=np.linalg.lstsq(X,oc,rcond=None); r=oc-X@q; models['quadratic']=(r.std(),len(t)-3)
 X=np.c_[np.ones_like(t),yr,yr*yr,yr**3]; q,*_=np.linalg.lstsq(X,oc,rcond=None); r=oc-X@q; models['cubic']=(r.std(),len(t)-4)
 best=om.fit_sine(t,oc,sig,weighted=False); models['best_sine']=(best[3].std(),len(t)-4)
 for k,(rm,df) in models.items(): print(' ',k,'rms',round(rm,1),'dof',df)
 # formal weighted chi2
 for k,X in [('linear',np.c_[np.ones_like(t),yr]),('quad',np.c_[np.ones_like(t),yr,yr*yr]),('cubic',np.c_[np.ones_like(t),yr,yr*yr,yr**3])]:
  q,*_=np.linalg.lstsq(X/sig[:,None],oc/sig,rcond=None); print('  weighted',k,'chi2',round(float(np.sum(((oc-X@q)/sig)**2)),0),'dof',len(t)-X.shape[1])
 print('  best sine P %.0f rms %.1f A %.1f'%(best[1],best[3].std(),np.hypot(best[2][2],best[2][3])))
 # F tests
 rl=models['linear'][0]; rq=models['quadratic'][0]
 F=((rl**2-rq**2)/(rl**2))*((len(t)-3)/1); print('  F quad vs linear',round(F,1),'p',fdist.sf(F,1,len(t)-3))
 rc=models['cubic'][0]
 F=((rq**2-rc**2)/(rq**2))*((len(t)-4)/2); print('  F cubic vs quad',round(F,1),'p',fdist.sf(F,2,len(t)-4))
 rs=models['best_sine'][0]
 F=((rl**2-rs**2)/(rl**2))*((len(t)-4)/3); print('  F sine vs linear',round(F,1),'p',fdist.sf(F,3,len(t)-4))
 # RV weighted chi2 stats
 rv=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); rv=rv[rv.rv_validity_flag.astype(str).str.lower()=='true']; v=rv.radial_velocity.to_numpy(); se=rv.radial_velocity_error.to_numpy(); tr=rv.obs_time_rv.to_numpy()-1802.5; yr2=(tr-tr.mean())/365.25
 for deg in [0,1,2,3]:
  X=np.array([yr2**k for k in range(deg+1)]).T; q,*_=np.linalg.lstsq(X/se[:,None],v/se,rcond=None); r=v-X@q; print('  RV poly',deg,'chi2 %.0f dof %d rms %.2f'%(np.sum((r/se)**2),len(v)-deg-1,r.std()))
