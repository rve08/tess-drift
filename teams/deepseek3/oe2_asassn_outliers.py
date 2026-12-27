import pandas as pd, numpy as np
# reuse L_curve copy quickly
def L_curve(t,P,e,om_deg,tp_gaia,K):
    om=np.radians(om_deg); tp=tp_gaia+936.875
    M=(2*np.pi*(t-tp)/P)%(2*np.pi); E=M.copy()
    for _ in range(30): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return K*P*86400*np.sqrt(1-e*e)/(2*np.pi*299792.458)*((1-e*e)*np.sin(nu+om)/(1+e*np.cos(nu))+e*np.sin(om))
def fit(t,y,e,L):
    x=t-t.mean(); w=1/e**2; X0=np.column_stack([np.ones(len(t)),x]); b0=np.linalg.solve(X0.T@(w[:,None]*X0),X0.T@(w*y)); c0=np.sum(w*(y-X0@b0)**2)
    X1=np.column_stack([np.ones(len(t)),x,L]); b1=np.linalg.solve(X1.T@(w[:,None]*X1),X1.T@(w*y)); r=y-X1@b1; c1=np.sum(w*r*r)
    return c0-c1,b1[2],r/np.sqrt(1/w)
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"tic":str,"source_id":str})
oc=pd.read_csv("cache/odd_eclipses/scanangle/oc_asassn.csv",dtype={"tic":str,"source_id":str})
for tic in ["457671987","308788307","335507142","32304746","4975297","256104652","358550446","5707814865541020416"]:
    s=u[u.tic==tic].iloc[0]; g=oc[oc.tic==tic].sort_values("t_centre"); t=g.t_centre.values;y=g.delay_s.values;er=g.delay_err_s.values
    L=L_curve(t,float(s.P_outer),float(s.ecc),float(s.argperi),float(s.tperi),float(s.K))
    d,A,r=fit(t,y,er,L)
    bad=np.abs(r)>4
    print("\n",tic,"n",len(t),"dchi",round(d,1),"A",round(A,2),"nbad4",bad.sum(),"worst r",round(r[np.argmax(abs(r))],1))
    if bad.sum():
        k=~bad; d2,A2,_=fit(t[k],y[k],er[k],L[k]); print("   after drop>4sig: n",k.sum(),"dchi",round(d2,1),"A",round(A2,2))
    # drop the single worst residual regardless
    k=np.ones(len(t),bool); k[np.argmax(abs(r))]=False; d3,A3,_=fit(t[k],y[k],er[k],L[k]); print("   drop worst only: dchi",round(d3,1),"A",round(A3,2))
