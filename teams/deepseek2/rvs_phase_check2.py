import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import rvs_fit as rf
d=rf.load(); t=d['t_btjd'].to_numpy(float); v=d['radial_velocity'].to_numpy(float); sig=d['radial_velocity_error'].to_numpy(float)
tref=2700.; X=np.c_[np.ones_like(t),np.cos(2*np.pi*(t-tref)/rf.P_IN),np.sin(2*np.pi*(t-tref)/rf.P_IN)]
for label,(P,e,tp,om,inc,a0,plx) in {
 'NSS-tp0':(rf.P_OUT,rf.E_OUT,rf.TP_OUT,rf.OMEGA_OUT,rf.I_OUT,rf.A0_MAS,rf.PLX_MAS),
 'NSS-tp0+P/2':(rf.P_OUT,rf.E_OUT,rf.TP_OUT+rf.P_OUT/2,rf.OMEGA_OUT,rf.I_OUT,rf.A0_MAS,rf.PLX_MAS),
 'own-refined':(420.542187,0.154249071,-2363.01311,np.radians(64.02793),np.radians(75.9414),1.592089,2.930993),
}.items():
    K=2*np.pi*(a0/plx)*rf.AU_KM*np.sin(inc)/(P*rf.DAY*np.sqrt(1-e*e))
    E=rf.E_of_time(t,P,tp,e); nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    vo=K*(np.cos(nu+om)+e*np.cos(om))
    for sgn in (+1,-1):
        XX=np.c_[X, sgn*vo]
        q,*_=np.linalg.lstsq(XX/sig[:,None],v/sig,rcond=None); r=v-XX@q; chi2=np.sum((r/sig)**2)
        print(label,'sgn',sgn,'fixed phase: chi2 %.1f rms %.2f outer scale %.3f Kin %.2f'%(chi2,r.std(),q[3],np.hypot(q[1],q[2])))
    for sgn in (+1,-1):
        XX=np.c_[X, sgn*np.cos(nu+om), sgn*np.sin(nu+om)]
        q,*_=np.linalg.lstsq(XX/sig[:,None],v/sig,rcond=None); r=v-XX@q; chi2=np.sum((r/sig)**2)
        print(label,'sgn',sgn,'free amp: chi2 %.1f rms %.2f cos %.2f sin %.2f Kamp %.2f Kin %.2f'%(chi2,r.std(),q[3],q[4],np.hypot(q[3],q[4]),np.hypot(q[1],q[2])))
