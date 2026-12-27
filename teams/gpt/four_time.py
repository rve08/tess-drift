from four_tess import *
from scipy.ndimage import gaussian_filter1d
R=np.loadtxt('four_template.csv',delimiter=',')
prof=PchipInterpolator(R[:,0],gaussian_filter1d(R[:,1],.8))
def shape(x):return prof(np.minimum(abs(x),.37))
def prep(ap=3):
    data=np.loadtxt('four_phot'+str(ap)+'.csv',delimiter=',')
    out=[]
    for group in [1,2,4]:
        names=data[:,0]//10
        a=data[names==group]
        k,t,y,e=a.T
        # Combine nearby repetitions by instrument and night
        ix=k*100000+np.round(t)
        a=np.array([np.median(a[ix==i],axis=0) for i in np.unique(ix)])
        k,t,y,e=a.T
        x=(t-epochs[0]+period/2)%period-period/2
        ok=abs(x)<.57
        k,t,y,e,x=[v[ok] for v in (k,t,y,e,x)]
        A=(k[:,None]==np.unique(k)).astype(float)
        n=A.shape[1]
        sig={1:.021,2:.012,4:.004}[group]
        def fun(q):
            base=A@q[:n];d=A@q[n:2*n]
            return (base+q[-3]*x*x-d*shape((x-q[-1]/1440)/q[-2])-y)
        start=np.r_[np.ones(n),np.full(n,.56),0,1,10]
        f=least_squares(fun,start,bounds=(np.r_[np.full(n,.88),np.full(n,.30),-.3,.86,-80],np.r_[np.full(n,1.3),np.full(n,.78),.3,1.15,80]),loss='soft_l1',f_scale=sig*1.6,x_scale='jac')
        q=f.x
        base=A@q[:n]+q[-3]*x*x; d=A@q[n:2*n]
        print('survey',group,len(t),np.round(q,5),'rms',round(mad(f.fun),4),'phase',np.round(np.percentile(abs(x),[10,50,90]),3),'bounds',f.active_mask)
        out.extend(np.c_[k,t,y,x,base,d,np.full(len(t),q[-2]),np.full(len(t),sig)])
    a=np.array(out)
    np.savetxt('four_work'+str(ap)+'.csv',a,delimiter=',',header='cam,t,y,dt,base,dep,stretch,scatter')
def times(ap=3,red='raw',width=True):
    k,t,y,x,base,d,s,sig=np.loadtxt('four_work'+str(ap)+'.csv',delimiter=',').T
    if not width:s=np.ones(len(t))
    # invert measured ingress and egress using monotone part, reject bottom and plateau
    a=np.linspace(.01,.263,600)
    z=(base-y)/d
    u=np.interp(z,shape(a)[::-1],a[::-1])
    v=x-np.sign(x)*s*u
    err=1440*s*sig/np.maximum(abs(prof.derivative()(u))*d,.01)
    take=(abs(x)>.048)&(abs(x)<.238)&(u>.028)&(u<.25)&(abs(v)<.068)
    rows=[]
    for i in np.flatnonzero(take):
        rows.append([k[i],0,t[i],v[i]*1440,np.hypot(err[i],1.5),np.sign(x[i])])
    a=np.genfromtxt('four_events.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
    for sec in np.unique(a['sec']):
        for j in [0,1]:
            r=a[(a['ap']==red)&(a['sec']==sec)&(a['j']==j)]
            if not len(r):continue
            se=max(mad(r['oc']),np.median(r['se']))/np.sqrt(len(r))
            rows.append([100+sec,j,np.mean(r['t']),np.median(r['oc']),np.hypot(.35,se),0])
    return np.array(rows)
if __name__=='__main__':
    for ap in [3,2]:
        prep(ap)
        a=times(ap)
        np.savetxt('four_times'+str(ap)+'.csv',a,delimiter=',',header='cam,dip,time,minutes,error,side')
        if ap==3:
            for c in np.unique(a[:,0]):
                v=a[a[:,0]==c]
                if c<100:print(c,len(v),np.round(np.percentile(v[:,3],[10,50,90]),1),np.round(np.median(v[:,4]),1))
            for i in np.unique(np.floor(a[:,2]/365)):
                v=a[np.floor(a[:,2]/365)==i];v=v[v[:,0]<100]
                if len(v):print(int(i),len(v),np.round([np.mean(v[:,2]),np.median(v[:,3]),mad(v[:,3])],1))
