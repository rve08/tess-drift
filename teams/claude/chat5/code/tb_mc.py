# Posterior of the three-body model by differential-evolution MCMC. modes: both | timing (tilt not used, only predicted) | flat (outer orbit forced into the pair's plane)
import sys,json,time,pickle,glob;sys.path.insert(0,'code')
from tb_fit2 import *
from tb_list import imut
class TB3(TB2):
    H=1/32.
    def model(s,q,ta=None,tb=None):return run(s.el(q),s.t0,ta or s.ta,tb or s.tb,s.H)
    def lnp(s,p,inner,full=False):
        """returns ln posterior, solved inner clock, blob"""
        if (p<s.lo2).any() or (p>s.hi2).any() or np.hypot(p[6],p[7])>.95:return -1e99,inner,None
        s.inner=list(inner);z=s.solve(p,inner,3)
        if z is None:return -1e99,inner,None
        inn,(ty,t,inc),O=z;L=0
        for k in 'ps':v=s.obs[k][2]**2+s.jit**2;L-=.5*(O[k][3]**2/v+np.log(v)).sum()
        im=np.interp(s.tt,t,inc)-s.i0;w=1/(s.te**2);A=np.c_[im,np.ones_like(im)];H=(A*w[:,None]).T@A+np.diag([1/.15**2,0]);b=(A*w[:,None]).T@s.tv+np.array([1/.15**2,0]);c=np.linalg.solve(H,b);chi=((s.tv-A@c)**2*w).sum()+((c[0]-1)/.15)**2
        if s.use_tilt:L-=.5*chi
        for k,(v,e) in s.prior.items():L-=.5*((p[s.N2.index(k)]-v)/e)**2
        L+=np.log(np.sin(np.radians(p[9])));L-=.5*0
        eo=np.hypot(p[6],p[7]);L-=np.log(max(eo,1e-3))      # flat in eccentricity instead of flat in the (h,k) plane
        early,late=im[s.tt<s.tt.min()+380].mean(),im[s.tt>s.tt.max()-380].mean()
        return L,inn,(chi,c[0],late-early)
def sampler(S,P,I,n,rng,log=None):
    """P: walkers x dim, I: inner solutions. snooker-free DE-MC with a few big jumps"""
    N,D=P.shape;L=np.empty(N);B=[None]*N
    for i in range(N):L[i],I[i],B[i]=S.lnp(P[i],I[i])
    out=[];ac=0;t0=time.time()
    for k in range(n):
        for i in range(N):
            a,b=rng.choice(N-1,2,replace=False);a+=a>=i;b+=b>=i;u=rng.random();g=1. if u<.1 else 2.38/np.sqrt(2*D)*rng.uniform(.4,1.2);q=P[i]+g*(P[a]-P[b])+rng.normal(size=D)*S.xs2*1e-4;l,inn,bl=S.lnp(q,(np.array(I[i])+(np.array(I[a])-np.array(I[b]))*g).tolist())
            if np.log(rng.random())<l-L[i]:P[i],L[i],I[i],B[i]=q,l,inn,bl;ac+=1
        out.append((P.copy(),L.copy(),np.array(I),[b for b in B]))
        if log and k%log==0:print(k,'lnp %.1f max %.1f'%(np.median(L),L.max()),'acc %.2f'%(ac/((k+1)*N)),'imut %s'%np.round(np.percentile([imut(S.i0+p[4],p[9],p[10]) for p in P],[16,50,84]),1),'Po %.0f'%np.median(np.exp(P[:,5])),round(time.time()-t0),'s',flush=True)
    return out
def setup(t,prior,mode,cls=TB3):
    S=cls(t,prior);S.jit=4.;S.sgn=pickle.load(open(sorted(glob.glob(f'out/tb2_{t}_*.pkl'))[0],'rb'))[1];S.use_tilt=mode!='timing';return S
if __name__=='__main__':
    t=int(sys.argv[1]);prior={k:tuple(v) for k,v in json.loads(sys.argv[2]).items()};mode=sys.argv[3];n=int(sys.argv[4]);sd=int(sys.argv[5]);S=setup(t,prior,mode);rng=np.random.default_rng(sd);L=[]
    for f in glob.glob(f'out/tb2_{t}_*.pkl'):L+=pickle.load(open(f,'rb'))[0]
    grp=sys.argv[6] if len(sys.argv)>6 else 'all';cut=float(sys.argv[7]) if len(sys.argv)>7 else 12;G={'all':lambda m:True,'pro':lambda m:m<90,'retro':lambda m:m>=90}[grp];L=[b for b in L if G(imut(S.i0+b[1][4],b[1][9],b[1][10]))];L.sort(key=lambda b:b[0]);L=[b for b in L if b[0]<L[0][0]+cut];print(len(L),'good starts',flush=True);N=44;P=np.empty((N,11));I=[]
    for i in range(N):b=L[rng.integers(len(L))];P[i]=b[1]+rng.normal(size=11)*S.xs2*.02;P[i,8]=(P[i,8]+np.pi)%(2*np.pi)-np.pi;P[i,10]=(P[i,10]+180)%360-180;I.append(list(b[2]))
    o=sampler(S,P,I,n,rng,log=max(n//12,1));print('final',flush=True);pickle.dump(dict(chain=o,i0=S.i0,P=S.P,names=S.N2),open(f'out/mc_{t}_{mode}_{grp}_{sd}.pkl','wb'));print('DONE')
