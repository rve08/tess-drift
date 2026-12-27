import pandas as pd, numpy as np
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"tic":str})
oc=pd.read_csv("cache/odd_eclipses/scanangle/oc_tess.csv",dtype={"tic":str})
def Lsec(t_btjd,P,e,omega_deg,tperi_gaia,K):
    om=np.radians(omega_deg); tperi=tperi_gaia-1802.5
    M=(2*np.pi*(t_btjd-tperi)/P)%(2*np.pi); E=M.copy()
    for _ in range(25): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    A=K*P*86400.0*np.sqrt(1-e*e)/(2*np.pi*299792.458)
    return A*((1-e*e)*np.sin(nu+om)/(1+e*np.cos(nu))+e*np.sin(om))
for tic in ["32304746","426146826","4975297","308788307"]:
    s=u[u.tic==tic].iloc[0]; g=oc[oc.tic==tic].sort_values("t_centre")
    L=Lsec(g.t_centre.values,float(s.P_outer),float(s.ecc),float(s.argperi),float(s.tperi),float(s.K))
    print("==",tic,"P",s.P_outer,"K",s.K,"e",s.ecc,"arg",s.argperi,"tperi",s.tperi)
    print(" t",np.round(g.t_centre.values,1)); print(" y",np.round(g.delay_s.values,1)); print(" L",np.round(L,1)); print(" err",np.round(g.delay_err_s.values,1))
