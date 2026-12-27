import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import epoch_astrometry as ea
V,w0=ea.load()
Pn=420.7989607671729; en=0.15349181084416819; tpn=62.932911192718166-1802.5
for use_w in ['floor','raw']:
    if use_w=='raw':
        for v in V: v['e']=v['e_raw']
    res=ea.refine(V,Pn,en,tpn,poly=1)
    print('weights',use_w,'refined P,e,tp',res.x,'chi2',2*res.cost)
    q,r,chi2,X,w,sig=ea.linear_solution(V,*res.x,poly=1)
    a,inc,om,O=ea.ti_to_elements(*q[-4:]); print('  a,i,om,O',a,inc,om,O,'plx',q[2],'pm',q[3],q[4])
    print('  rms',r.std(),'dof',len(V)-len(q),'redchi2',chi2/(len(V)-len(q)))
    cov=np.linalg.inv((X/sig[:,None]).T@(X/sig[:,None]))*chi2/(len(V)-len(q)); print('  sigma a-like linear TI', np.sqrt(np.diag(cov)[-4:]))
# print NSS vs ours
