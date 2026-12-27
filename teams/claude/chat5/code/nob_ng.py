# search again with Gaia's light added (after the blind test)
import sys,os,json,pickle,time;sys.path.insert(0,'code')
import nob_n as n,numpy as np
from multiprocessing import get_context
def one(t):
    f=f'nob/nsg/{t}.pkl'
    if os.path.exists(f):return n.text(pickle.load(open(f,'rb')))
    try:
        a=time.time();F=1.5
        for rnd in range(2):   # error factor from the misfit of the first try's best orbit
            s=n.NS(int(t),gaia=F)
            if rnd==0:
                A0=pickle.load(open(f'nob/ns/{t}.pkl','rb'))['A'];b=A0[np.argsort(A0[:,0])[:200]];r=s.search(PP=b[:,1],init=np.c_[b[:,0],b[:,1:7]],nt=2,nw=2,npol=200,nstart=1);p=r[np.argmin(r[:,0]),1:7];z,_,c=s.delay(p);v=s.table(z);m=s.lb=='G';y=[l for l in s.LC if l[0]=='G'][0];tot=v[m].sum()+np.minimum((np.interp(s.lt[m],np.sort(y[1]),y[2][np.argsort(y[1])])/y[3][0])**2,25).sum();F=F*float(np.clip(np.sqrt(tot/max(m.sum()-4,5)),.7,4))
        st=s.steady();A=s.full(nt=11,nw=11);u=n.sumup(A);z,_,c=s.delay(u['best'][1:7]);v=s.table(z);r=dict(t=int(t),A=A,steady=st,u=u,n=len(s.x),m=s.N.shape[1],nl=len(s.lx),seasons=[0,0],sec=time.time()-a,F=F,gl=int((s.lb=='G').sum()),gain_g=float(-v[s.lb=='G'].sum()));os.makedirs('nob/nsg',exist_ok=True);pickle.dump(r,open(f,'wb'));return n.text(r)+' F %.2f'%F
    except Exception as e:
        import traceback;return f'{t} failed '+traceback.format_exc()[-300:]
if __name__=='__main__':
    with get_context('fork').Pool(2) as p:
        for r in p.imap(one,sys.argv[1].split(','),chunksize=1):print(r,flush=True)
