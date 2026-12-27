from v339_data import *
from scipy.optimize import least_squares
from scipy.special import expit
T=9062.35
P=240.45
def prepare(loose=False):
    r=nightly(loose)
    k,x=fold(r.t,T,P)
    base=(x<-15)&(x>-110)
    y=norm(r,base)
    s=np.array([b[0] for b in r.b])
    opt=~np.isin(r.b,['BP','RP','zi','W1','W2'])
    local=y.copy()
    for n in np.unique(k):
        j=(k==n)&opt
        i=j&(((x<-6)&(x>-70))|((x>6)&(x<17))|((x>113)|(x<-110)))
        if sum(i)>=4: local[j]=(y[j]-np.median(y[i]))/(1-np.median(y[i]))
    return r,k,x,s,opt,y,local
r,k,x,s,opt,y,L=prepare()
# Standard coordinates are days from seed, FWHM and 10-90% ramp duration
def shape(x,p,mode='edge'):
    w,h,a,d=p[:4]
    b=p[4] if mode=='asym' else a
    z=x-w
    if mode=='gauss':return d*np.exp(-4*np.log(2)*(z/h)**2)
    if mode=='trap':return d*np.clip(.5+(h/2-abs(z))*.8/a,0,1)
    return d*expit((z+h/2)*4.394/a)*expit((h/2-z)*4.394/b)
def timing(r,k,x,s,opt,y,L,mode='edge',use=None,last=99,local=True,boot=0):
    i=opt&(abs(x)<10)&(k<=last)
    if use:i&=np.isin(s,list(use))
    z=x[i]; n=k[i]; v=(L if local else y)[i]
    ns,ind=np.unique(n,return_inverse=True)
    wt=1/np.sqrt(np.unique(np.floor(r.t[i]+.5),return_inverse=True,return_counts=True)[2][np.unique(np.floor(r.t[i]+.5),return_inverse=True)[1]])
    def f(p):return wt*(shape(z-p[1]*n,np.delete(p,1),mode)-v)
    ini=[0.,0.,6.,1.4,.34]; lo=[-3,-.4,3,.3,.2];hi=[3,.4,10,5,.5]
    if mode=='asym': ini+=[1.4];lo+=[.3];hi+=[5.]
    def fit(w,start):
        return least_squares(lambda p:f(p)*w,start,bounds=(lo,hi),loss='soft_l1',f_scale=.025,max_nfev=100)
    ans=fit(1,ini); p=ans.x
    print(mode,use,last,local,'n=',len(z),'T,P,fw,ramp,D,[out]',np.round(p+([T,P]+[0]*(len(p)-2)),4),'rms',round(np.sqrt(np.mean(f(p)**2)),4),'pred10-12',np.round(p[0]+np.arange(10,13)*p[1],3))
    if boot:
        rng=np.random.default_rng(339)
        # repeat full cycle blocks, with replacement
        draws=[]
        for _ in range(boot):
            pick=rng.choice(len(ns),len(ns))
            indices=np.concatenate([np.flatnonzero(ind==j) for j in pick])
            u=least_squares(lambda q:f(q)[indices],p,bounds=(lo,hi),loss='soft_l1',f_scale=.025,max_nfev=100)
            if u.success:draws.append(u.x)
        a=np.array(draws)
        print('boot',len(a),np.round(np.percentile(a,[2.5,50,97.5],axis=0),4))
        for j in range(10,13):
            center=T+p[0]+(P+p[1])*j
            print(j,center,date(center),'offset quantiles',np.round(np.percentile(a[:,0]-p[0]+j*(a[:,1]-p[1]),[2.5,16,50,84,97.5]),3))
        np.savetxt('v339_boot.csv',a,delimiter=',',header='offset,dperiod,FWHM,ramp,depth')
    return p
if __name__=='__main__':
    args=r,k,x,s,opt,y,L
    p=timing(*args,boot=1000)
    for mode in ['trap','asym','gauss']:timing(*args,mode=mode)
    for use in ['A','z','Az']:timing(*args,use=use)
    timing(*args,local=False)
    timing(*prepare(True))
    for n in [0,2,3,5,6]:timing(*args,last=n)
    for n in np.unique(k):
        i=opt&(k==n)&(abs(x)<9)
        if not i.any():continue
        z=x[i]; v=L[i]; q=p[0]+n*p[1]
        offsets=np.arange(-3,3.01,.01)
        cost=np.sum(np.hypot(shape(z[:,None]-offsets,[0,*p[2:]])-v[:,None],.03),axis=0)
        print(n,'fit, O-C, min cost +.04 range',np.round([offsets[cost.argmin()],offsets[cost.argmin()]-q,*offsets[cost<=cost.min()+.04][[0,-1]]],2))
    print('strict rule counts')
    for a in ('A','z','G','W','all'):
        i=((opt if a!='W' else s=='W')&((s==a) if a!='all' else True)&(abs(x)<6)&(y>=.15))
        print(a,{int(j):len(set(np.floor(r.t[i&(k==j)]+.5))) for j in np.unique(k[i])})


