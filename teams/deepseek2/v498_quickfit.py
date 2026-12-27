import numpy as np,pandas as pd
P=291.2610943;e=.6901772;w=np.radians(151.5268757);tp=936.875-130.80697696
def vf(t):
    M=(2*np.pi*(t-tp)/P)%(2*np.pi);E=M.copy()
    for _ in range(50):
        dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=dE
        if np.max(abs(dE))<1e-13:break
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)),M
d=pd.read_csv('teams/deepseek2/v498_oc_pdcsap.csv');t=d.time_btjd.to_numpy();v,l=vf(t);G=(1-e*e)*np.sin(v+w)/(1+e*np.cos(v))+e*np.sin(w);Mv=v-l+e*np.sin(v)
for pn in ['A','B']:
    m=(d.pair==pn).to_numpy(); tt=t[m]; yy=d.oc_seconds.to_numpy()[m]; sig=d.err_seconds.to_numpy()[m]; gg=G[m]; mm=Mv[m]
    ones=np.ones(m.sum()); tm=tt.mean()
    for name,cols in [('linear',[ones,tt-tm]),('G',[ones,tt-tm,gg]),('M',[ones,tt-tm,mm]),('G+M',[ones,tt-tm,gg,mm]),('G-M',[ones,tt-tm,gg,-mm])]:
        X=np.array(cols).T; q,*_=np.linalg.lstsq(X/sig[:,None],yy/sig,rcond=None); r=yy-X@q; chi2=np.sum((r/sig)**2)
        print(pn,name,'chi2 %.1f'%chi2,'params',np.round(q,1),'rms %.1f'%r.std(), 'dof',m.sum()-X.shape[1])
