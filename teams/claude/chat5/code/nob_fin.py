# last fits: TESS times + ASAS-SN light + Gaia light, after the blind tests
import sys;sys.path.insert(0,'code')
import nob_lf as lf,nob_o as o,numpy as np,pickle,json,time
from multiprocessing import get_context
F=json.load(open('/mnt/user-data/outputs/chat5/laps_nobody_has_frozen_1.json'))['stars'];F2=json.load(open('/mnt/user-data/outputs/chat5/laps_nobody_has_frozen_2.json'))['stars'];_S={}
def job(a):
    t,i,v,scale=a
    if t not in _S:_S[t]=lf.LF(t,gaia=True)
    s=_S[t];tt=time.time()
    try:
        if scale is None:c,x,p,r=s.fit(s.begin(v),18)
        else:s.scale=list(scale);c,x,p,r=s.fit(s.begin(v),14,False)
        cov=np.linalg.inv(r.jac.T@r.jac);res=dict(t=t,i=i,c=c,x=x,parts=p,cov=cov,scale=list(s.scale),n=[len(s.R)]+[len(l[1]) for l in s.L],f=dict(s.f))
    except Exception as e:res=dict(t=t,i=i,c=1e9,err=repr(e)[:100])
    pickle.dump(res,open(f'nob/fin_{t}_{i}.pkl','wb'));print(t,i,round(res['c'],1),'lap %.1f+-%.1f e %.3f'%(np.exp(res['x'][6]),np.exp(res['x'][6])*np.sqrt(res['cov'][6,6]),np.hypot(*res['x'][7:9])) if 'x' in res else res['err'],'%.0fs'%(time.time()-tt),flush=True);return res
if __name__=='__main__':
    T=[int(a) for a in sys.argv[1].split(',')];J=[]
    for t in T:
        r=pickle.load(open(f'nob/orbg/{t}.pkl','rb'))
        v=F2[str(t)]['vector'] if str(t) in F2 else F[str(t)].get('vector')
        if v is None:s=lf.LF(t);v=s.start(r['best'])
        J.append((t,0,np.array(v[:10]),None))
    with get_context('fork').Pool(2) as p:R=p.map(job,J,chunksize=1)
