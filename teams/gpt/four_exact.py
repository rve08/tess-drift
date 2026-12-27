from four_models import *
def run(mode,ap=3,loose=False,fix=None,shifts=False):
    k,t,y,x,base,dep,s,sig=np.loadtxt('four_work'+str(ap)+'.csv',delimiter=',').T
    a=times(ap);a=a[a[:,0]>=100]
    data=np.r_[np.c_[k,np.zeros(len(k)),t,y,sig,x],a]
    src=np.unique(k);idx=np.searchsorted(src,k);groups=np.unique(k//10,return_inverse=True)[1]
    n=len(k);m=len(src)
    # allow a baseline curvature and width in each survey, independent camera depths and optional timing offsets
    clocks=times(ap)
    p=wave(clocks)[0]
    c=solve(clocks,mode,p)[1]
    off=len(c)
    loworb=[920,0,0] if loose else [955,0,2.0]
    highorb=[1050,.91,9] if loose else [1005,.8,6]
    if mode=='free':
        loworb=[182,.001,-50];highorb=[29221,.96,50]
    def make(q):
        orb=q[off:off+3]
        pp=q[off+3]
        z=q[off+4:]
        delay=design(data,mode,pp,orb)@q[:off]
        v=x-(delay[:n]+z[-3:][groups])/1440
        pred=z[idx]+z[2*m:2*m+3][groups]*x*x-z[m+idx]*shape(v/z[2*m+3:2*m+6][groups])
        res=np.r_[(pred-y)/sig,(delay[n:]-a[:,3])/a[:,4],z[-3:]/(3 if shifts else .001)]
        if not loose and mode!='free':res=np.r_[res,(orb-fixed)/[4,.03,.075]]
        if mode!='wave':res=np.r_[res,pp-p]
        return res
    q0=np.r_[c,fixed,p,np.full(m,.99),np.full(m,.55),np.zeros(3),np.ones(3),np.zeros(3)]
    lo=np.r_[np.full(off,-500),loworb,10,np.full(m,.85),np.full(m,.3),np.full(3,-.4),np.full(3,.84),np.full(3,-20)]
    hi=np.r_[np.full(off,500),highorb,60,np.full(m,1.3),np.full(m,.85),np.full(3,.4),np.full(3,1.16),np.full(3,20)]
    if fix:
        lo[off+3]=fix-.0001;hi[off+3]=fix+.0001;q0[off+3]=fix
    if mode!='wave':lo[off+3]=p-.001;hi[off+3]=p+.001
    def fit(q):
        return least_squares(make,q,bounds=(lo,hi),x_scale='jac',loss='soft_l1',f_scale=2.5,max_nfev=600,ftol=1.e-6,xtol=1.e-7)
    fits=[]
    options=[fixed]
    if loose and mode!='free':
        options+=[[979,.5,m] for m in [1,2.5,5.7]]
    if mode=='free':options=[[29220,.787,.565],[979,.38,4.14],[8900,.2,2],[14000,.6,1],[22000,.85,.85]]
    for orbit1 in options:
        q=q0.copy();q[off:off+3]=orbit1
        q[:off]=np.clip(solve(clocks,mode,q[off+3],orbit1)[1],-490,490)
        f=fit(q)
        if f.success:fits.append(f)
        else:
            with open('failed.csv','a',newline='') as h:csv.writer(h).writerow([tic,'','','four exact '+mode,'seed '+str(orbit1)+' no convergence'])
    f=min(fits,key=lambda a:a.cost)
    q=f.x
    print(mode,ap,'loose',loose,'shift',shifts,'2cost,chi,orb,period_yr,amp,offsets',np.round([2*f.cost,f.fun@f.fun,*q[off:off+3],q[off+3] if mode=='wave' else 0,np.linalg.norm(q[off-2:off]) if mode=='wave' else 0,*q[-3:]],3),flush=True)
    return q
if __name__=='__main__':
    for mode in ['third','bend','wave','free']:
        run(mode)
    for m in ['bend','wave']:
        run(m,loose=True)
        run(m,shifts=True)
    run('wave',ap=2)
    run('wave',fix=23)
