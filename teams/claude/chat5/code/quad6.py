# blind: which lap time do the eclipses alone want? all orbit numbers free, nothing from Gaia; sizes free, gravity left out
import sys;sys.path.insert(0,'code')
from quad3 import *
from multiprocessing import Pool
def one(a):
    s,P=a;b=None
    for e in(.1,.3,.5,.7):
        for tp in np.arange(0,1,.125):
            for w in np.arange(0,np.pi,np.pi/4):
                q=s.fit((P,e,2800+tp*P,w),False)
                if b is None or q[0]<b[0]:b=(q[0],e,tp,w)
    f=lambda x:np.sqrt(max(s.fit((P,x[0],2800+x[1]*P,x[2]),False)[0],0));from scipy.optimize import minimize
    r=minimize(f,b[1:],method='Nelder-Mead',options=dict(maxiter=120,xatol=1e-3,fatol=1e-3),bounds=[(0,.9),(-1,2),(-7,7)]);return P,r.fun**2,*r.x
if __name__=='__main__':
    for t in map(int,sys.argv[1:]):
        s=T_(t);G=np.geomspace(150,3000,140)
        with Pool(2) as p:R=np.array(p.map(one,[(s,P) for P in G]))
        j=R[:,1].argmin();g=GA[t];print(t,'steady %.0f'%s.line,'best P %.0f misfit %.0f e %.2f'%tuple(R[j,:3]),'| within +9:',(R[R[:,1]<R[j,1]+9,0]).round(),'| nearest Gaia %.0f: misfit %.0f'%(float(g['P_out_d']),R[np.argmin(abs(R[:,0]-float(g['P_out_d']))),1]),flush=True);np.save(f'out/quad6_{t}.npy',R)
