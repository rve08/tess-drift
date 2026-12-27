# Final fit: eclipse times + tilts + Gaia positions (+ the velocity amplitude K1 and outer velocities for 141685465). Chain started around the best shared fit.
import sys;sys.path.insert(0,'code')
from tb_pos import *
import tb_post
class ALL(TBP):
    K1=None
    def lnp(s,p,inner,full=False):
        L,inn,bl=TB3.lnp(s,p,inner)
        if L<-1e98:return L,inn,bl
        L-=.5*(np.clip(s.rpos(p),-1e3,1e3)**2).sum()
        if s.K1:
            m1,m2=p[0],p[1];k=212.9*m2*np.sin(np.radians(s.i0+p[4]))/(m1+m2)**(2/3)/s.P**(1/3);L-=.5*((k-s.K1[0])/s.K1[1])**2
        return L,inn,bl
def tune_floor(V,seeds):
    """noise floor so that the best free orbit has a reduced chi2 of 1 (needed when the smooth path of degree 5 is not flexible enough)"""
    lo,hi=.005,.4
    for _ in range(9):
        f=(lo+hi)/2;q=ap.Pos(V,floor=f);c=alone(q,seeds)[0]/(q.n-12)
        if c>1:lo=f
        else:hi=f
    return f
if __name__=='__main__':
    t=int(sys.argv[1]);tag=sys.argv[2];chain=sys.argv[3];n=int(sys.argv[4]);S=setup(t,dict(PR[t],di=(0.,.3)),'both',ALL);S.jit=4.;V=ap.load(SID[t]);d,P,L,I,B,N=tb_post.load(chain,n=400,seed=11);seeds=[(np.log(outer(p)[0]),outer(p)[1],outer(p)[2]/outer(p)[0]) for p in P[:40]]
    f=tune_floor(V,seeds);pos=ap.Pos(V,floor=f);ca,x=alone(pos,seeds);print('floor %.3f mas, visits %d, positions alone chi2 %.1f, straight line %.0f, degree 3 %.0f'%(f,pos.n,ca,pos.chi_line,pos.poly(3)),flush=True)
    if t==141685465:S.K1=(48.5,.6)
    J=joint(S,pos,P,I,nstart=3);g=grav_only(S,P,I,L,3);b=J[0];S.mir=b[1];print('best %.1f gravity alone %.1f D %.1f'%(b[0],g[0],b[0]-g[0]-ca),'mirror' if b[1]<0 else 'direct','other side of the sky',[round(j[0],1) for j in J if j[1]!=b[1]][:1],flush=True)
    r=least_squares(S.res3,b[2],bounds=(S.lo2,S.hi2),x_scale=S.xs2*np.array([1,1,1,1,1,.1,.1,.1,.1,.1,.3]),max_nfev=3,diff_step=1e-6);Jm=r.jac;H=Jm.T@Jm+np.diag(1/(S.xs2*3)**2);C=np.linalg.inv(H);rng=np.random.default_rng(5);A=np.linalg.cholesky(C+1e-14*np.eye(11));Np=44;W=np.array([r.x+.7*A@rng.normal(size=11) for _ in range(Np)]);In=[list(b[3]) for _ in range(Np)]
    o=sampler(S,W,In,n,rng,log=max(n//10,1));pickle.dump(dict(chain=o,i0=S.i0,P=S.P,names=S.N2,mir=S.mir,floor=f,D=b[0]-g[0]-ca,alone=(ca,x),gravity=g[0],best=b),open(f'out/all_{t}_{tag}.pkl','wb'));print('DONE',flush=True)
