import pandas as pd, numpy as np
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"tic":str})
oc=pd.read_csv("cache/odd_eclipses/scanangle/oc_tess.csv",dtype={"tic":str})
def Lshape(t,P,e,om,tperi,K):
    M=(2*np.pi*(t-tperi)/P)%(2*np.pi); E=M.copy()
    for _ in range(25): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return K*P*86400*np.sqrt(1-e*e)/(2*np.pi*299792.458)*((1-e*e)*np.sin(nu+om)/(1+e*np.cos(nu))+e*np.sin(om))
def fit(t,y,e,L):
    x=t-t.mean(); w=1/e**2; X0=np.column_stack([np.ones(len(t)),x]); X1=np.column_stack([np.ones(len(t)),x,L])
    c0=np.sum(w*(y-X0@np.linalg.solve(X0.T@(w[:,None]*X0),X0.T@(w*y)))**2); c1=np.sum(w*(y-X1@np.linalg.solve(X1.T@(w[:,None]*X1),X1.T@(w*y)))**2); b=np.linalg.solve(X1.T@(w[:,None]*X1),X1.T@(w*y)); return c0-c1,b[2]
for tic in ["32304746","426146826","4975297","308788307"]:
    s=u[u.tic==tic].iloc[0]; g=oc[oc.tic==tic]; t=g.t_centre.values;y=g.delay_s.values;er=g.delay_err_s.values
    for delta in [0, -1802.5, 1802.5, 902, -902]:
        L=Lshape(t,float(s.P_outer),float(s.ecc),np.radians(float(s.argperi)),float(s.tperi)-1802.5+delta,float(s.K))
        d,A=fit(t,y,er,L)
        print(tic,"delta",delta,"dchi",round(d,1),"A",round(A,2),"Lrange",round(L.max()-L.min(),1))
    # scan phase in days to find best fit
    best=None
    for dd in np.linspace(-float(s.P_outer)/2,float(s.P_outer)/2,181):
        L=Lshape(t,float(s.P_outer),float(s.ecc),np.radians(float(s.argperi)),float(s.tperi)-1802.5+dd,float(s.K))
        d,A=fit(t,y,er,L)
        if best is None or d>best[0]: best=(d,A,dd)
    print(" best phase shift",best[2],"dchi",round(best[0],1),"A",round(best[1],2))
