# four-body search over the lap: for every lap start from the best formula orbits, fit, keep
import sys;sys.path.insert(0,'code')
import nob_q as q,nob_o as o,numpy as np,pickle,os,time
from multiprocessing import get_context
_C={}
def st(t):
    if t not in _C:
        s=q.Q4(t)
        if t in LM:s.lm,s.sm=np.log(LM[t][0]),LM[t][1]
        _C[t]=s
    return _C[t]
LM={}
def job(a):
    t,p,i=a;s=st(t);v=s.start(p)
    try:c,x,_=s.fit(v,18);return t,p[0],c,x
    except Exception as e:return t,p[0],1e9,v
def starts(t,lo=60,hi=2000,step=.012,n=3,seed=0):
    rng=np.random.default_rng(seed);r=pickle.load(open(f'nob/orbg/{t}.pkl','rb'));S=o.fit_(t);R=r['R'];Tm=r['Tm'];N=o.nuis(R,Tm,r['sl']);w=1/R[:,3];Q,_=np.linalg.qr(N*w[:,None]);y=R[:,2]*w;y=y-Q@(Q.T@y);PP=np.exp(np.arange(np.log(lo),np.log(hi),step));g=o.gridg(R[:,0]-Tm,R[:,1],np.c_[y,w],Q,PP,o.EE,24,24,20.,*S['P'],o.QS);J=[]
    for a in g:
        J.append((t,tuple(a[1:]),0))
        for k in range(1,n):J.append((t,(a[1],rng.uniform(.05,.6),rng.uniform(),rng.uniform(0,2*np.pi),1000.,rng.choice([.4,.5,.6])),k))
    return J
if __name__=='__main__':
    T=[int(x) for x in sys.argv[1].split(',')];n=int(sys.argv[2]);lo,hi=float(sys.argv[3]),float(sys.argv[4])
    for t in T:
        J=starts(t,lo,hi,n=n);out=[];a=time.time()
        with get_context('fork').Pool(2) as p:
            for i,r in enumerate(p.imap_unordered(job,J,chunksize=2)):
                out.append(r)
                if i%50==49:pickle.dump(out,open(f'nob/qs_{t}.pkl','wb'));print(t,i+1,len(J),round(time.time()-a),round(min(x[2] for x in out),1),flush=True)
        pickle.dump(out,open(f'nob/qs_{t}.pkl','wb'));out.sort(key=lambda x:x[2]);print(t,'DONE',[(round(float(np.exp(x[3][6])),1),round(x[2],1)) for x in out[:12]],flush=True)
