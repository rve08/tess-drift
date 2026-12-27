from laps_trials import *
class Joint:
    def __init__(self,tic,flip=0,na=0,nb=0,noise=False,steps=48):
        self.us=[Triple(get(tic,k)) for k in 'AB']
        if noise:
            for u in self.us:u.a.setnoise(45,0,45)
        self.flip=flip;self.steps=steps
        self.nodes=[na,nb]
    def separate(self,x,k):
        return np.r_[x[4*k:4*k+4],np.pi/2,self.nodes[k],x[8] if not k else 1-x[8],x[9:12]]
    def resid(self,x,prior=True,saveit=False):
        r=[]
        for k,u in enumerate(self.us):
            z=self.separate(x,k)
            dt=u.pred(z,self.flip^k,self.steps)
            r.extend(u.a.W@dt)
        if prior:r.extend([x[9],x[10]])
        return np.array(r)
    def start(self):
        xa,xb=[u.guess(node=self.nodes[k],flip=self.flip^k,h=0,steps=self.steps) for k,u in enumerate(self.us)]
        return np.r_[xa[:4],xb[:4],.5,0.,0.,4.]
    def fit(self,start=None,n=65):
        if start is None:start=self.start()
        b=least_squares(self.resid,start,bounds=([-1,-.15,-.1,-.12]*2+[.15,-2,-2,1.2],[1,.15,.1,.12]*2+[.85,2,2,10]),x_scale='jac',max_nfev=n,ftol=1.e-6)
        x=b.x
        y=self.resid(x,False)
        nA=len(self.us[0].a.t)
        P,E,T,W,dP,dT=self.us[0].pi
        a=499.004784*np.sin(self.us[0].inc)*((P+dP*x[9])**2*x[11]/365.25**2)**(1/3)
        f=x[8]
        cov=np.linalg.pinv(b.jac.T@b.jac,rcond=1e-14)
        sf=np.sqrt(max(0,cov[8,8]))
        jac=np.zeros((2,len(x)))
        jac[:,8]=[a,-a]
        jac[:,9]=np.array([f,1-f])*a*2*dP/(3*(P+dP*x[9]))
        jac[:,11]=np.array([f,1-f])*a/(3*x[11])
        sa,sb=np.sqrt(abs(np.diag(jac@cov@jac.T)))
        return dict(tic=self.us[0].tic,flip=self.flip,nodeA=self.nodes[0],nodeB=self.nodes[1],steps=self.steps,chi=y@y,chiA=y[:nA]@y[:nA],chiB=y[nA:]@y[nA:],P=P+x[9]*dP,tp=T+x[10]*dT,mass=x[11],A=a*f,B=a*(1-f),ratio=f/(1-f),errA=sa,errB=sb,err_ratio=sf/(1-f)**2,**{'x'+str(i):v for i,v in enumerate(x)})
if __name__=='__main__':
    runs=[]
    for tic in [ids[2],ids[1]]:
        for flip in [0,1]:
            for n in [0,np.pi]:
                J=Joint(tic,flip,n,n)
                r=J.fit(n=45)
                runs.append(dict(test='trial',**r))
                print(tic,flip,n,np.round([r[k] for k in ['chi','chiA','chiB','P','tp','mass','A','B','ratio','errA','errB','err_ratio']],3),flush=True)
        if tic==ids[2]:
            best=min(runs,key=lambda z:z['chi'])
            for noise in (False,True):
                J=Joint(tic,best['flip'],best['nodeA'],best['nodeB'],noise,96)
                x=extract(best)
                for k,u in enumerate(J.us):
                    z=J.separate(x,k)
                    x[k*4:k*4+2]-=u.inv@u.pred(z,J.flip^k,96)/D
                r=J.fit(x,n=45)
                runs.append(dict(test='noise' if noise else 'refine',**r))
                print(tic,'check',noise,np.round([r[k] for k in ['chi','chiA','chiB','P','tp','mass','A','B','ratio','errA','errB','err_ratio']],3),flush=True)
        save('laps_joint.csv',runs)
