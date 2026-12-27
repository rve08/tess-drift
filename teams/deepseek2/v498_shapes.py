import numpy as np, pandas as pd
P=291.2610943; e=.6901772; w=np.radians(151.5268757); tp=936.875-130.80697696
def vfunc(t):
    M=(2*np.pi*(t-tp)/P)%(2*np.pi)
    E=M.copy()
    for _ in range(50):
        dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E)); E-=dE
        if np.max(abs(dE))<1e-13: break
    v=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)); 
    l=M
    return v,l
for fn in ['tess_oc_pdcsap.csv']:
    d=pd.read_csv('teams/deepseek2/'+fn); t=d.time_btjd.to_numpy();
    v,l=vfunc(t); G=(1-e*e)*np.sin(v+w)/(1+e*np.cos(v))+e*np.sin(w); Mv=v-l+e*np.sin(v)
    print('t range',t.min(),t.max(),'G range',G.min(),G.max(),'M range',Mv.min(),Mv.max())
    print(pd.DataFrame({'t':t,'G':G,'M':Mv}).to_string(index=False))
