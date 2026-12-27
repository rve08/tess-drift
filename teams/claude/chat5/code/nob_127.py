import sys;sys.path.insert(0,'code')
import nob_lf as lf,nob_n as n,numpy as np,pickle,time
from multiprocessing import get_context
t=int(sys.argv[1]);G=len(sys.argv)>3 and sys.argv[3]=='g'
A=pickle.load(open(f'nob/ns/{t}.pkl','rb'))['A']
_s=None
def job(a):
    global _s
    if _s is None:_s=lf.LF(t,gaia=G)
    s=_s;s.scale=[1.]*len(s.L) if len(a)==1 or a[1] is None else list(a[1])
    try:
        c,x,p,r=s.fit(s.begin(s.start(a[0])),16,a[1] is None);return dict(c=c,x=x,p=p,scale=list(s.scale),P0=a[0][0],n=[len(s.R)]+[len(l[1]) for l in s.L],cov=np.linalg.inv(r.jac.T@r.jac))
    except Exception as e:return dict(c=1e9,P0=a[0][0],err=repr(e)[:80])
if __name__=='__main__':
    L=[];
    for r in A[np.argsort(A[:,0])]:
        if all(abs(np.log(r[1]/q[1]))>.04 for q in L):L.append(r)
        if len(L)>=int(sys.argv[2]):break
    b=job((tuple(L[0][1:7]),None));print('best',round(b['c'],1),b['p'],b['n'],'scale',np.round(b['scale'],2),'lap %.2f +- %.2f e %.3f A %.2f B %.2f'%(np.exp(b['x'][6]),np.exp(b['x'][6])*np.sqrt(b['cov'][6,6]),np.hypot(*b['x'][7:9]),*np.exp(b['x'][:2])),flush=True);out=[b]
    with get_context('fork').Pool(2) as p:
        for r in p.imap(job,[(tuple(q[1:7]),b['scale']) for q in L[1:]]):
            out.append(r);print('start %.0f'%r['P0'],round(r['c'],1),r.get('p'),'lap %.1f e %.2f'%(np.exp(r['x'][6]),np.hypot(*r['x'][7:9])) if 'x' in r else r['err'],flush=True)
    pickle.dump(out,open(f'nob/q127_{t}{"_g" if G else ""}.pkl','wb'))
