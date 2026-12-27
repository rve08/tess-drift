import pandas as pd, numpy as np
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
oc=pd.read_csv("cache/odd_eclipses/scanangle/oc_asassn.csv",dtype={"tic":str,"source_id":str})
s=u[u.source_id=="5707814865541020416"].iloc[0]; g=oc[oc.tic=="5707814865541020416"].sort_values("t_centre")
print("rows",len(g))
# copy L_curve from earlier quickly via read? define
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
t=g.t_centre.values;y=g.delay_s.values;er=g.delay_err_s.values
L=L_curve(t,float(s.P_outer),float(s.ecc),float(s.argperi),float(s.tperi),float(s.K))
d,A,r=fit(t,y,er,L); print("all dchi",round(d,1),"A",round(A,3),"nbad4",(abs(r)>4).sum(),"worst",round(r[np.argmax(abs(r))],1))
# robust drop >4sig, refit
k=np.abs(r)<=4
if k.sum()>3:
 d2,A2,_=fit(t[k],y[k],er[k],L[k]); print("clipped n",k.sum(),"dchi",round(d2,1),"A",round(A2,3))
# fakes
probe=pd.read_csv("cache/odd_eclipses/scanangle_probe.csv",dtype={"source_id":str})
for c in ["period","semi_amplitude_primary","eccentricity","arg_periastron","t_periastron"]: probe[c]=pd.to_numeric(probe[c],errors="coerce")
fire=0;nv=0
for i,pr in probe.iterrows():
 if pr.source_id==s.source_id: continue
 Lf=L_curve(t,float(pr.period),float(pr.eccentricity),float(pr.arg_periastron),float(pr.t_periastron),float(pr.semi_amplitude_primary))
 if not np.all(np.isfinite(Lf)): continue
 df,Af,_=fit(t,y,er,Lf); nv+=1
 if df>=d and Af>0 and .2<=Af<=5: fire+=1
print("pfair",fire/nv,"nvalid",nv)
