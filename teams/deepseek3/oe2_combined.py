import pandas as pd,numpy as np
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"source_id":str,"tic":str})
toc=pd.read_csv("cache/odd_eclipses/scanangle/oc_tess.csv",dtype={"tic":str,"source_id":str})
aoc=pd.read_csv("cache/odd_eclipses/scanangle/oc_asassn.csv",dtype={"tic":str,"source_id":str})
def L_curve(t,P,e,om_deg,tp_gaia,K):
    om=np.radians(om_deg); tp=tp_gaia+936.875
    M=(2*np.pi*(t-tp)/P)%(2*np.pi); E=M.copy()
    for _ in range(30): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return K*P*86400*np.sqrt(1-e*e)/(2*np.pi*299792.458)*((1-e*e)*np.sin(nu+om)/(1+e*np.cos(nu))+e*np.sin(om))
rows=[]
for _,s in u.iterrows():
    key=str(s.tic) if pd.notna(s.tic) else str(s.source_id)
    g1=toc[toc.tic==key].copy() if pd.notna(s.tic) else pd.DataFrame()
    g2=aoc[aoc.tic==key].copy()
    parts=[];inst=[]
    if len(g1): parts.append(g1[["t_centre","delay_s","delay_err_s"]]); inst+= [0]*len(g1)
    if len(g2): parts.append(g2[["t_centre","delay_s","delay_err_s"]]); inst+=[1]*len(g2)
    if not parts or len(inst)<4: print(key,"insufficient"); continue
    g=pd.concat(parts); it=np.array(inst); t=g.t_centre.values; y=g.delay_s.values; er=g.delay_err_s.values
    assert np.all(er>0)
    w=1/er**2; x=t-t.mean()
    cols=[x]
    if (it==0).any(): cols.append((it==0).astype(float))
    if (it==1).any(): cols.append((it==1).astype(float))
    X0=np.column_stack(cols)
    def chi(X):
        b=np.linalg.solve(X.T@(w[:,None]*X),X.T@(w*y)); return np.sum(w*(y-X@b)**2),b
    c0,_=chi(X0)
    L=L_curve(t,float(s.P_outer),float(s.ecc),float(s.argperi),float(s.tperi),float(s.K))
    X1=np.column_stack([X0,L])
    c1,b1=chi(X1)
    print(key,"nT",len(g1),"nA",len(g2),"dchi_comb",round(c0-c1,1),"A",round(float(b1[-1]),3))
    rows.append(dict(tic=key,source_id=s.source_id,n_tess=len(g1),n_asassn=len(g2),dchi2_comb=c0-c1,A_comb=float(b1[-1])))
pd.DataFrame(rows).to_csv("cache/odd_eclipses/scanangle/combined_stats.csv",index=False)
