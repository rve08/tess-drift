import numpy as np,pandas as pd,sys
sys.path.insert(0,'teams/deepseek2')
import leads_oc_models as om
C=299792.458
for tic in ['238878215','76748236']:
    d,t,oc,sig=om.get(tic,'QLP'); tmean=t.mean(); oc_s=oc*86400
    best=om.fit_sine(t,oc_s,sig,weighted=False)
    stat,P,q,r=best; A=q[2]; B=q[3]
    # q defined [const, t-tmean coefficient (per day), cos, sin]
    print('\n===',tic,'P %.0f d amp %.1f s rms %.1f s'%(P,np.hypot(A,B),r.std()))
    # predicted RV from this orbit (excluding linear slope) in km/s:
    rv=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv'); rv=rv[rv.rv_validity_flag.astype(str).str.lower()=='true']
    tr=rv.obs_time_rv.to_numpy()-1802.5; v=rv.radial_velocity.to_numpy(); se=rv.radial_velocity_error.to_numpy()
    th=2*np.pi*(tr-tmean)/P
    pred=(2*np.pi/(P*86400))*C*(-A*np.sin(th)+B*np.cos(th))
    # regress v on pred plus constant
    X=np.c_[np.ones_like(pred),pred]; qq,*_=np.linalg.lstsq(X,se_:=v/se[:,None] if False else v,rcond=None)
    # weighted regression manually
    w=1/se; qq,*_=np.linalg.lstsq(X*w[:,None],v*w,rcond=None); rr=v-X@qq
    print('  fit v = gamma + scale*pred: gamma %.2f scale %.3f rms %.2f km/s (raw rms %.2f)'%(qq[0],qq[1],rr.std(),v.std()))
    # compare with O-C-derived acceleration at rv epochs? just print derivative at t=1500 vs data trend
    print('  pred amplitude K %.2f km/s; pred range at rv times %.2f..%.2f'%(np.hypot(A,B)*(2*np.pi/(P*86400))*C,pred.min(),pred.max()))
