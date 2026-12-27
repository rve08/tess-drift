import numpy as np,pandas as pd
P=291.2610943;e=.6901772;w=np.radians(151.5268757);tp=936.875-130.80697696
def vf(t):
    M=(2*np.pi*(t-tp)/P)%(2*np.pi);E=M.copy()
    for _ in range(50):
        dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=dE
        if np.max(abs(dE))<1e-13:break
    return 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)),M
d=pd.read_csv('teams/deepseek2/v498_oc_pdcsap.csv');t=d.time_btjd.to_numpy();v,l=vf(t);G=(1-e*e)*np.sin(v+w)/(1+e*np.cos(v))+e*np.sin(w);Mm=v-l+e*np.sin(v)
for pn in ['A','B']:
 for ty in ['p','s','ps']:
    m=((d.pair==pn)&((d.type==ty) if ty!='ps' else True)).to_numpy()
    tt=t[m]; yy=d.oc_seconds.to_numpy()[m]; gg=G[m]; mm=Mm[m]; ones=np.ones(m.sum()); tm=tt.mean()
    for name,cols in [('linear',[ones,tt-tm]),('G+M',[ones,tt-tm,gg,mm])]:
        X=np.array(cols).T; q,*_=np.linalg.lstsq(X,yy,rcond=None); r=yy-X@q; ss=np.sum(r*r); dof=m.sum()-X.shape[1]
        F=((np.sum((yy-np.c_[ones,tt-tm]@np.linalg.lstsq(np.c_[ones,tt-tm],yy,rcond=None)[0])**2)-ss)/2)/(ss/dof) if name=='G+M' else 0
        print(pn,ty,name,'rms %.1f'%r.std(),'params',np.round(q,1),'dof',dof,('F %.2f'%F if name=='G+M' else ''))
