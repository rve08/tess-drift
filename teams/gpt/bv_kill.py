from bv_spectra import *
from bv_ast import matched
def alias():
    t,y,s,b,g=rv();s=np.hypot(s,2)
    q=np.loadtxt('bv_orbit.txt')
    # Search close to binary and aliases, then allow sinusoidal coefficients linear drifts.
    def trial(p):
        X=binary(t,p,n=2)
        def chi(M):
            B=M/s[:,None];z=y/s
            return np.sum((z-B@np.linalg.lstsq(B,z,rcond=None)[0])**2)
        K=np.c_[X,X[:,1:]*(t[:,None]-900)/1000]
        return chi(X),chi(K),chi(np.c_[X,shape(t,*q)[2]])
    periods=np.linspace(2.62,2.75,13001)
    r=np.array([trial(p) for p in periods])
    for j in range(3):print('min',j,periods[r[:,j].argmin()],r[:,j].min())
    print('nominal',trial(P))
    for years in np.unique(np.floor((t+100)/365)):
        mask=np.floor((t+100)/365)!=years
        z=refine(t[mask],y[mask],s[mask],q)
        print('drop year',years,len(t[mask]),z[1][:2].round(3),round(z[2][-1],2))
    # held out errors from leave year out
    A=binary(t,P,n=2);v=shape(t,*q)[2]
    print('fraction of outer signal explained by pair/window',1-np.var(v-A@np.linalg.lstsq(A,v,rcond=None)[0])/np.var(v))
def linecheck(mask):
    Z,nu=transform(y,mask)
    ph=np.sin(a[mask]);v=F[mask];nn=mask.sum()
    # inner binary velocities and outer dynamical solution from timing
    def basis(x):return np.exp(-1j*nu[:,None]*x)
    def proj(B,z):
        c=(np.linalg.pinv(B)@z[:,:,None])
        return z-(B@c)[:,:,0]
    def comp(k,l,r,h):
        X=np.stack([basis(-k*ph-r*v),basis(l*ph-r*v)],axis=2)
        A=proj(X,Z);B=proj(X,basis(h*v))
        def power(C,A=A):return np.sum(abs(np.sum(C.conj()*A,axis=1))**2/np.sum(abs(C)**2,axis=1))
        coef=(np.sum(B.conj()*A,axis=1)/np.sum(abs(B)**2,axis=1))
        grid=np.arange(-80,101,5)
        score=np.array([power(proj(X,basis(k3*v))) for k3 in grid])
        if nn==34 or k==120:
            rng=np.random.default_rng(411)
            stat=proj(X,basis(v*0))
            residual=proj(np.stack([stat],axis=2),A)
            base=stat*(np.sum(stat.conj()*A,axis=1)/np.sum(abs(stat)**2,axis=1))[:,None]
            # test motion versus free stationary spectrum using permutations of residuals
            null=np.array([power(B,base+residual[:,rng.permutation(nn)]) for _ in range(500)])
            planted=(A-coef[:,None]*B)[:,rng.permutation(nn)]+coef[:,None]*B
            print('spec',nn,k,l,r,h,'best',grid[score.argmax()],'power nominal, static, shuffle ties, injected best',round(power(B),2),round(power(stat),2),sum(null>=power(B)),grid[np.argmax([power(proj(X,basis(g*v)),planted) for g in grid])])
    comp(120,146,39,53)
    comp(100,145,34,47)
    comp(140,160,43,59)
def astcheck():
    x,y,s,th,pl,g,col=matched();u,v,z=shape(x,*q)
    sn,cs=np.sin(th),np.cos(th);step=(x-900)/1.e3
    dn=10**(.4*(g-np.percentile(g,25)))-1
    E=np.stack([u*sn,u*cs,v*sn,v*cs],axis=1)
    for n in [1,3]:
        X=np.stack([pl]+[a*step**j for j in range(n+1) for a in [sn,cs]],axis=1)
        def test(h):
            H=np.c_[X,E*(1+dn[:,None]*h)]
            W=H/np.hypot(s,.065)[:,None];b=y/np.hypot(s,.065)
            c=np.linalg.lstsq(W,b,rcond=None)[0]
            return np.sum((W@c-b)**2),np.linalg.norm(c[-4:-2]),c[0],np.linalg.det(c[-4:].reshape(2,2))
        H=np.linspace(-6,10,321)
        value=np.array([test(h) for h in H])
        print('ast',n,'fixed no slide',np.round(test(0),3),'expect 3.5',np.round(test(3.5),3),'best',H[value[:,0].argmin()],np.round(value[value[:,0].argmin()],3))
if __name__=='__main__':
    alias()
    linecheck(np.ones(len(t),bool));linecheck(abs(np.sin(a))>.45)
    astcheck()
