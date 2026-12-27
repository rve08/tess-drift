from four_time import *
from four_pos import orbit
from scipy.optimize import minimize,minimize_scalar
fixed=np.loadtxt('four_pos.csv')[:3]
def design(a,mode,p=0,orb=fixed):
    cam,b,t,y,e,sg=a.T
    x=t/3000
    z=[np.ones(len(t)),x]
    if b.any():z.extend([b,b*x])
    z.extend(orbit(t,*orb))
    if mode=='bend':z.append(x*x)
    if mode=='wave':z.extend(orbit(t,p*365.25,0,0))
    return np.array(z).T
def solve(a,mode,p=0,orb=fixed):
    X=design(a,mode,p,orb)
    y,e=a[:,3:5].T
    c=np.linalg.lstsq(X/e[:,None],y/e,rcond=None)[0]
    v=(X@c-y)/e
    return v@v,c,v
def wave(a,orb=fixed):
    grid=np.arange(10,60.1,.25)
    chi=np.array([solve(a,'wave',p,orb)[0] for p in grid])
    p=grid[np.argmin(chi)]
    p=minimize_scalar(lambda x:solve(a,'wave',x,orb)[0],bounds=(max(10,p-.26),min(60,p+.26)),method='bounded').x
    q,c,r=solve(a,'wave',p,orb)
    return p,q,np.linalg.norm(c[-2:]),grid,chi
def free(a):
    t=a[:,2]
    grid=np.linspace(1/(80*365.25),1/(.5*365.25),500)
    def score(p):return solve(a,'free',orb=[1000/p[0],p[1],p[2]])[0]
    vals=[]
    for f in grid:
        par=[[1000*f,e,m] for e in [0,.45,.75,.9] for m in (np.arange(12)*np.pi/6 if e else [0])]
        vals.append(min([(score(q),q) for q in par]))
    ind=np.r_[0,find_peaks(-np.array([v[0] for v in vals]))[0],len(vals)-1]
    fits=[]
    for j in sorted(ind,key=lambda j:vals[j][0])[:16]:
        f=minimize(score,vals[j][1],method='Nelder-Mead',bounds=[(1000/29220,1000/182.625),(0,.95),(None,None)],options=dict(maxiter=650))
        fits.append([f.fun,1000/f.x[0],*f.x[1:]])
    return min(fits)
def detail(a):
    print('N',len(a))
    p,q,amp,g,u=wave(a)
    for mode,pen in [('third',0),('bend',1),('wave',3)]:
        chi,c,r=solve(a,mode,p)
        print(mode,round(chi,2),round(chi+(6+pen)*np.log(len(a)),2),np.round(c,3),'max',round(max(abs(r)),2))
    print('range',p,amp,[(min(g[u<q+j]),max(g[u<q+j])) for j in [1,4,9]])
    np.savetxt('four_profile.csv',np.c_[g,u],delimiter=',',header='yr,chi2')
    f=free(a);print('free',np.round(f,3),'BIC',round(f[0]+9*np.log(len(a)),2))
def tests(a):
    k,b,t,y,e,s=a.T
    alts={'base':a,'detrend':times(red='det'),'ap2':times(2),'width1':times(width=False),'inflate':a.copy(),'trim':a[abs(solve(a,'wave',wave(a)[0])[2])<3]}
    alts['inflate'][:,4]*=1.5
    for name,j in [('primary',b==0),('no11',k!=11),('no12',k!=12),('noV',k!=23),('noG',k!=40),('noearly',t>-4050),('nolate',t<4000),('ingress',s<=0),('egress',s>=0)]:
        alts[name]=a[j]
    for name,z in alts.items():
        p,q,amp,g,u=wave(z);bend=solve(z,'bend')[0]
        print(name,len(z),np.round([p,amp,bend-q-2*np.log(len(z))],2))
    for label,j in [('early',t<-4050),('late',t>4000),('middle',(t>-1000)&(t<1550)),('old',t<0)]:
        v=a[~j];w=a[j];pv=wave(v)[0]
        r=[]
        for m in ['bend','wave']:
            c=solve(v,m,pv)[1]
            diff=design(w,m,pv, fixed)
            if diff.shape[1]!=len(c):diff=np.insert(diff,[2,2],0,axis=1)
            r.append(np.sqrt(np.mean((diff@c-w[:,3])**2)))
        print('held',label,round(pv,2),np.round(r,2))
if __name__=='__main__':
    a=times()
    detail(a);tests(a)
