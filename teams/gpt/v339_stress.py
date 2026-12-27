from v339_shapes import *
for band in ['Ag','AV','zg','zr','G','Agbs','AgbC']:
    j=(r.b==band) if len(band)<3 else ((r.b=='Ag')&(r.c==band[2:]))
    for local in [False,True]:
        ns=[];d=[];a=[]
        for n in np.unique(k[j]):
            i=j&(k==n)&(phase>=72)&(phase<91)
            b=j&(k==n)&(((phase>=54)&(phase<61))|((phase>=-90)&(phase<-10))|((phase>=7)&(phase<18))|(phase>=112))
            if not i.any() or (local and sum(b)<3):continue
            u=np.median(y[b]) if local else 0
            loss=(y[i]-u)/(1-u)
            g=np.exp(-4*np.log(2)*((phase[i]-80.86)/24.07)**2)
            ns.append(int(n));d.append(np.median(loss/g));a.append(np.median(loss))
        print(band,local,'cycle',ns,'depth',np.round(a,3),'scaled',np.round(d,3),'rho',round(spearmanr(ns,d).statistic,3) if len(ns)>2 else '-')
rr,kk,xx,ss,oo,yy,ll=prepare(True)
for n in np.unique(kk):
    i=(kk==n)&(abs(xx)<6)&(ss=='A')
    if i.any():print(n,'loose',' '.join('%.2f/%d'%(a,b*100) for a,b in zip(xx[i],ll[i])))
print('GAIA raw near center')
for a in read(D/'epoch/427087807010098048_EPOCH_PHOTOMETRY.csv'):
    t=float(a['g_obs_time'])+5197.5
    if abs(fold(t,epoch,period)[1])<4:print(t,a['g_mag'],a['bp_mag'],a['rp_mag'],a['transit_proc_flags'])
print('Gaia controls')
for f in (D/'epoch').glob('42708780*.csv'):
    u=[(float(a['g_obs_time'])+5197.5,float(a['g_mag'])) for a in read(f) if a['g_mag']]
    t,m=np.array(u).T
    i=abs(fold(t,epoch,period)[1])<2.5
    print(f.name[:18],np.round(m[i]-np.median(m),3))
print('held out last years')
u=timing(r,k,x,s,opt,y,L,last=0)
for n in [2,3,5,6,8,9]:
    i=opt&(k==n)&(abs(x)<10)
    dx=np.arange(-3,3.01,.01)
    cost=np.sum(np.hypot(shape(x[i,None]-u[0]-n*u[1]-dx,[0,*u[2:]])-L[i,None],.03),axis=0)
    print(n,round(dx[cost.argmin()],2))
# Simple uniform circular occulter, constant speed, star radius unit.
def disk(z,q):
    mid,R,b,speed,opacity=q
    d=np.hypot(b,(z-mid)*speed).clip(1e-8)
    def ac(x):return np.arccos(np.clip(x,-1,1))
    u=ac((d*d+1-R*R)/(2*d));v=ac((d*d+R*R-1)/(2*d*R))
    return opacity*(u+R*R*v-d*np.sin(u))/np.pi
for op in [False,True]:
    score=[];coef=[]
    for n in [*np.unique(N),99]:
        train=(N!=n)&(abs(Z)<10)
        # Refit clock on training cycles to match other validation
        with contextlib.redirect_stdout(io.StringIO()):
            q=timing(r,k,x,s,opt&(k!=n),y,L)
        t=Z+p[0]-q[0]+(p[1]-q[1])*N
        def residual(a):
            return (disk(t,a if op else [*a,1])-V)[train]
        options=[]
        for R in [.6,2.,5.]:
            start=[0,R,.1 if R<1 or op else R+.2,max(.35,R/3)]
            u=least_squares(residual,start+([.5] if op else []),bounds=([-2,.1,0,.01]+([.1] if op else []),[2,12,13,6]+([1] if op else [])),loss='soft_l1',f_scale=.03,max_nfev=500)
            if u.success:options.append(u)
        best=min(options,key=lambda a:a.cost)
        par=best.x if op else [*best.x,1]
        score.extend((disk(t,par)-V)[(N==n)&(abs(Z)<10)])
    print('disk',op,np.round(par,4),len(score),np.sqrt(np.mean(np.square(score))))
