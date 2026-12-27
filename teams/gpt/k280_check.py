from k280_light import *
from scipy.optimize import least_squares
def vim():
    sh,sol=m.compute(q0)
    d=m.detail(q0)
    t=m.A.t
    phi=phase(t)
    h,r=sol[2]
    base=h*sh[2]
    loss=.028*np.exp(-np.log(2)*abs(phi/.01762)**3.59)+.0035*np.exp(-np.log(2)*abs((abs(phi)-.5)/.01788)**3.49)
    # Lost photons come from the binary, opposite the light centre.
    effect=base*loss/(1-loss)*(1+d['aEB']*d['plx']/abs(h))
    # Fully refit astrometry with a fixed predicted extra displacement, and with a free scale.
    def residual(q,scale=0,skip=-1):
        a,b=m.compute(q[:6])
        mask=np.arange(len(t))!=skip
        c=q[6] if len(q)>6 else scale
        ast=m.A.proj(m.A.y-effect*c)
        w=m.A.proj(a[2])
        if skip!=-1:
            s=Series(t[mask],(m.A.y-effect*c)[mask],m.A.s[mask],m.A.X[mask])
            ast=s.r
            w=s.proj(a[2][mask])
        return np.r_[b[0][1],b[1][1],ast-w*(ast@w)/(w@w)]
    for skip in [-1,*np.where(abs(phi)<.018)[0]]:
        fits=[least_squares(lambda q:residual(q,c,skip),np.r_[q0,1.] if c==2 else q0) for c in range(3)]
        f=fits[-1]
        print('vim',skip,round(t[skip],1),round(effect[skip],3),'chi',np.round([2*x.cost for x in fits],3),'scale',round(f.x[-1],3),round(np.sqrt(np.linalg.pinv(f.jac.T@f.jac)[-1,-1]),3),'period',fits[1].x[0])
def signs():
    # For equal sign, if amplitude signs differ the constrained optimum sets one to zero.
    class Same(Model):
        def resid(self,q,mode='tva'):
            sh,ss=self.compute(q)
            (a,t),(v,r),(h,b)=ss
            if a*v<0:
                if self.T.r@self.T.r-t@t<self.V.r@self.V.r-r@r:t=self.T.r
                else:r=self.V.r
            return np.r_[t,r,b]
    a=Same(inner=True)
    rng=np.random.default_rng(42)
    fits=[a.fit(q0)]
    for i in range(45):
        x=np.r_[rng.uniform(4,40),rng.uniform(.01,.7),rng.uniform(-3,3,2),rng.uniform(-.97,.2),rng.uniform(-3,3)]
        fits.append(a.fit(x,n=90))
    c,q=min(fits,key=lambda r:r[0])
    print('same sign',c,q,a.detail(q))
    print('opposite',Model(inner=True).fit(q0)[0])
def project(a,q,t):
    sh,sol=a.compute(q)
    amp=sol[0][0]
    c=a.T.b@((a.T.y-amp*sh[0])/a.T.s)
    return c[0]+c[2]*(t-2700)/1000+amp*geo(t,q)[0]
def forecast():
    a=Model(ffi=True)
    short('plus86',a,a.fit(q0)[1])
    t=a.T.t[-2]
    print('predict',t,project(m,q0,t),'actual',a.T.y[-2])
    for degree in [1,2,3]:
        x=(m.T.t-2700)/1000
        X=np.c_[m.T.X[:,:2],np.column_stack([x**j for j in range(1,degree+1)])]
        b=np.linalg.lstsq(X/m.T.s[:,None],m.T.y/m.T.s,rcond=None)[0]
        print(degree,b[0]+sum(v*((t-2700)/1000)**j for j,v in enumerate(b[2:],1)))
    sims=read_sim()
    print('forecast spread',np.percentile([project(m,q,t) for q in sims],[2.5,16,50,84,97.5]))
def read_sim():
    return [np.r_[float(v['year']),float(v['e']),float(v['M']),float(v['w']),np.cos(np.radians(float(v['inc']))),float(v['node'])] for v in csv.DictReader(open('k280_resample.csv'))]
if __name__=='__main__':vim();forecast();signs()
