import pandas as pd, numpy as np
from scipy.optimize import brentq
# kepler solver vectorized Newton
def kepler_rv_orbit(t_btjd,P,e,omega_rad,tperi_btjd,K):
    M=(2*np.pi*(t_btjd-tperi_btjd)/P)%(2*np.pi)
    E=M.copy()
    for _ in range(10):
        E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    rv=K*(np.cos(nu+omega_rad)+e*np.cos(omega_rad))
    return rv,nu
def Lsec(t_btjd,P,e,omega_deg,tperi_gaia,K):
    om=np.radians(omega_deg); tperi=tperi_gaia-1802.5
    M=(2*np.pi*(t_btjd-tperi)/P)%(2*np.pi); E=M.copy()
    for _ in range(20): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    A=K*P*86400.0*np.sqrt(1-e*e)/(2*np.pi*299792.458)
    return A*((1-e*e)*np.sin(nu+om)/(1+e*np.cos(nu))+e*np.sin(om))
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"tic":str,"source_id":str})
oc=pd.read_csv("cache/odd_eclipses/scanangle/oc_tess.csv",dtype={"tic":str,"source_id":str})
for tic in ["32304746","285339013","4975297","426146826","308788307","335507142","256104652","468997317"]:
    s=u[u.tic==tic].iloc[0]; g=oc[oc.tic==tic]
    L=Lsec(g.t_centre.values,float(s.P_outer),float(s.ecc),float(s.argperi),float(s.tperi),float(s.K))
    # Fit y=C+B(t-tm) vs + A L weights
    t=g.t_centre.values-g.t_centre.mean(); y=g.delay_s.values; e=g.delay_err_s.values
    w=1/e**2
    X0=np.column_stack([np.ones(len(t)),t]); X1=np.column_stack([np.ones(len(t)),t,L])
    def wls(X):
        A=X.T@(w[:,None]*X); b=np.linalg.solve(A,X.T@(w*y)); r=y-X@b; return b,float(np.sum(w*r*r))
    b0,c0=wls(X0); b1,c1=wls(X1); A=float(b1[2]); dchi=c0-c1
    # also free phase sinusoid
    th=2*np.pi*g.t_centre.values/float(s.P_outer)
    X2=np.column_stack([np.ones(len(t)),t,np.cos(th),np.sin(th)]); b2,c2=wls(X2)
    print(tic,"n",len(g),"L minmax",round(L.min(),1),round(L.max(),1),"dchi",round(dchi,1),"A",round(A,1),"ratio A/Aexp",round(A/(np.max(L)-np.min(L))) if False else "", "sin dchi",round(c0-c2,1),"sin amp",round(np.hypot(b2[2],b2[3]),1))
