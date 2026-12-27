# own pulse delays per sector (start: the k found without cycle counting; then every sector free)
import sys,pickle;sys.path.insert(0,'code')
from sc3 import *
def delays(t,v='pdc'):
    Q=pickle.load(open(f'out/sc3_{t}.pkl','rb'));C,S_,T,F,e,k=[Q[x] for x in('C','S','T','F','e','k')];ok=np.array([m for m in range(len(F)) if chi(C[:,m],S_[:,m],T,F[m],e,np.array([k]))[0][0]/Q['jit'][m]-chi(C[:,m],S_[:,m],T,F[m],e)[0].min()/Q['jit'][m]<9]);C,S_,F=C[:,ok],S_[:,ok],F[ok];d=k*e;Tm=T.mean();s2=None
    df=np.array([chi(C[:,m],S_[:,m],T,F[m],e,np.array([k]))[1][0] for m in range(len(F))]);f=F+df
    for it in range(30):
        # common complex amplitude per mode, then shift per sector
        W=1/S_**2 if s2 is None else 1/(S_**2*s2);ph=np.exp(-2j*np.pi*(np.outer(T-Tm,f)-d[:,None]*f));A=(C*W*ph).sum(0)/W.sum(0);R=C*ph/A;res=C*ph-A;s2=np.maximum((abs(res)**2/S_**2).sum(0)/(2*len(T)-4),1)
        # frequency and delay by linearised phases
        y=np.angle(R)/(2*np.pi);w=W*abs(A)**2*(2*np.pi)**2
        n,M=len(T),len(f);X=[];Y=[];
        for i in range(n):
            for m in range(M):
                z=np.zeros(n+2*M);q=np.sqrt(w[i,m]);z[i]=-f[m]*q;z[n+m]=q;z[n+M+m]=(T[i]-Tm)/1000*q;X.append(z);Y.append(y[i,m]*q)
        # the straight line is free: fix it by two weak constraints
        for u in(np.ones(n),(T-Tm)/1000):z=np.zeros(n+2*M);z[:n]=u*1e3;X.append(z);Y.append(-(u*d).sum()*1e3+ (u*(k*e)).sum()*1e3)
        X,Y=np.array(X),np.array(Y);q=np.linalg.lstsq(X,Y,rcond=None)[0];d=d+q[:n];f=f+q[n+M:]/1000
        if abs(q[:n]).max()*86400<.05:break
    er=np.sqrt(np.diag(np.linalg.pinv(X.T@X))[:n]);return T,e*86400,d*86400,er*86400,len(f),(abs(res)**2/S_**2).sum(0)/(2*n-4)
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):
        T,e,d,er,n,_=delays(t);o=pickle.load(open(f'out/sc2_{t}_pdc.pkl','rb'));ee=o['ee']*86400;X=np.c_[e,np.ones(len(T)),(T-T.mean())/1000]
        s=20.
        for it in range(60):
            W=1/np.sqrt(er**2+(1.4*ee)**2+s**2);q=np.linalg.lstsq(X*W[:,None],d*W,rcond=None)[0];c=(((d-X@q)*W)**2).sum()/(len(T)-3);s=max(s*np.sqrt(c),.1) if s>.11 or c>1 else .1
        C=np.linalg.inv((X*W[:,None]).T@(X*W[:,None]));print(t,n,'pulsations; slope %.3f +- %.3f, extra scatter %.0f s'%(q[0],np.sqrt(C[0,0]),s))
        for a,b,c_,g,h,j in zip([r[0] for r in o['R']],T,e,ee,d,er):print('   s%d %.1f eclipse %+.0f +- %.0f pulses %+.0f +- %.0f'%(a,b,c_,g,h,j))
        np.savez(f'out/sc6_{t}.npz',s=[r[0] for r in o['R']],T=T,e=e,ee=ee,d=d,er=er)
