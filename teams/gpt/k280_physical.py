from k280_check import *
from k280_motion import motion
# Explicit nonlinear geometry, positive amplitudes. Reference omega belongs to EB.
class Physical:
    def __init__(self,a,case='third',phot='shape',prior=None):
        self.a=a
        self.case=case
        self.prior=prior
        t=a.A.t
        phi=phase(t)
        p=.028*np.exp(-np.log(2)*abs(phi/.01762)**3.59)
        s=.0035*np.exp(-np.log(2)*abs((abs(phi)-.5)/.01788)**3.49)
        self.loss=p+s
        if phot=='actual':
            data=read('EPOCH_PHOTOMETRY')
            for i in np.where(abs(phi)<.025)[0]:
                r=min(data,key=lambda row:abs(float(row['g_obs_time'] or -10000)-1802.5-t[i]))
                g=float(r['g_mag'] or np.nan)
                if abs(bt(float(r['g_obs_time']))-t[i])<.01 and np.isfinite(g):self.loss[i]=1-10**(-.4*(g-11.232491))
        if phot=='none':self.loss*=0
        self.aproj=Series(t,a.A.y,a.A.s,np.delete(a.A.X,2,axis=1))
    def fun(self,x):
        a=self.a
        q=x[:6]
        ab,star,L,plx=x[6:]
        per,e,_,_,ci,_=q
        si=np.sqrt(1-ci**2)
        f=a.compute(q)[0]
        A=ab*si*499.00478
        V=4.74047*tau*si/per*(-star if self.case=='third' else ab)
        sky=plx*((ab+star)*(L-self.loss)/(1-self.loss)-star)
        if self.case=='pair':sky=-sky
        R=a.T.proj(a.T.y-A*f[0])
        S=a.V.proj(a.V.y-V*f[1])
        W=self.aproj.proj(a.A.y-plx*a.A.X[:,2]-sky*f[2])
        m3=ab*(ab+star)**2/per**2
        out=np.r_[R,S,W]
        if self.prior:out=np.r_[out,(m3-self.prior[0])/self.prior[1]]
        self.d=dict(year=per,e=e,inc=np.degrees(np.arccos(ci)),delay=A,K=V/np.sqrt(1-e*e),plx=plx,pairLight=L,m3=m3,mEB=m3*star/ab,chiT=R@R,chiV=S@S,chiA=W@W,tot=out@out)
        return out
    def fit(self,start=None):
        if start is None:start=np.r_[q0,3.3,4.12,.18,2.47]
        b=least_squares(self.fun,start,bounds=([3,.001,-100,-100,-.9999,-100,.1,.1,.035,1.8],[60,.9,100,100,.9999,100,20,20,.995,3]),x_scale='jac',max_nfev=300)
        self.fun(b.x)
        return b
def run():
    out=[]
    for opts in [{},{'inner':True},{'ffi':True},{'inner':True,'ffi':True}]:
        a=Model(**opts)
        for phot,prior in [('none',None),('shape',None),('actual',None),('shape',(1.35,.25))]:
            f=Physical(a,phot=phot,prior=prior)
            b=f.fit()
            out.append(dict(setup=str(opts),phot=phot,prior=str(prior),**f.d))
            print(opts,phot,prior,np.round(list(f.d.values()),3))
        if opts=={'inner':True,'ffi':True}:
            for case in ('third','pair'):
                f=Physical(a,case=case)
                rng=np.random.default_rng(231)
                starts=[np.r_[q0,3.3,4.12,L,2.47] for L in (.18,.82)]
                for _ in range(20):
                    starts.append(np.r_[rng.uniform(6,24),rng.uniform(.05,.5),rng.uniform(-3,3,2),rng.uniform(-.95,-.2),rng.uniform(-3,3),3.3,4.1,rng.uniform(.1,.9),2.47])
                best=min([f.fit(v) for v in starts],key=lambda b:b.cost)
                f.fun(best.x)
                print(case,best.x,f.d)
    write('physical',out)
    sims=list(csv.DictReader(open('k280_resample.csv')))
    a=np.array([[float(r[k]) for k in ['m3','mEB','year','inc','pairLight']] for r in sims])
    for minmass,maxmass in [(1.05,1.65),(.9,1.9)]:
        k=(a[:,0]>minmass)&(a[:,0]<maxmass)&(a[:,4]>.035)&(a[:,4]<.5)
        print(minmass,maxmass,k.sum(),np.round(np.percentile(a[k],[16,50,84],axis=0),3))
if __name__=='__main__':run()
