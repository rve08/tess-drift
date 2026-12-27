from other_models import *
def blocks(tic):
    fn='other_'+tic
    a=np.loadtxt(fn+'_-1.csv',delimiter=',')
    orb=np.loadtxt(fn+'_orbit.csv')[:3]
    rows=list(a[a[:,0]>=100])
    for group in [1,2,3,4]:
        for j in [0,1]:
            z=a[(a[:,0]//10==group)&(a[:,1]==j)]
            if not len(z):continue
            u=np.floor((z[:,2]-35)/120)
            for k in np.unique(u):
                v=z[u==k]
                w=1/v[:,4]**2
                n=len(set(np.rint(v[:,2])))
                med=np.median(v[:,3])
                sig=max(mad(v[:,3]),1/np.sqrt(np.mean(w)),1)
                w=w/np.hypot(1,(v[:,3]-med)/(1.6*sig))
                tt,yy=np.average(v[:,2:4],weights=w,axis=0)
                err=np.hypot(max(1/np.sqrt(sum(w)),mad(v[:,3])/np.sqrt(n)),1.5)
                rows.append([group*10,j,tt,yy,err,0])
    a=np.array(rows)
    np.savetxt(fn+'_blocks.csv',a,delimiter=',',header='camera,dip,time,lag,err,side')
    for keep in [a,a[a[:,0]!=10]]:
        p,q,amp,g,u=wave(keep,orb)
        print(tic,len(keep),np.round([p,amp,solve(keep,'bend',orb)[0]-q-2*np.log(len(keep))],3),flush=True)
if __name__=='__main__':
    for t in stars:blocks(t)
