from bv_rv import *
def matched():
    z=astro()
    r=[z for z in source('EPOCH_PHOTOMETRY') if z['g_obs_time']]
    tt=bt(np.array([float(v['g_obs_time']) for v in r]))
    ind=np.argmin(abs(z[0,:,None]-tt),axis=1)
    print('matched dt max',abs(z[0]-tt[ind]).max())
    mag=np.array([float(r[j]['g_mag'] or np.nan) for j in ind])
    colour=np.array([float(r[j]['bp_mag'] or np.nan)-float(r[j]['rp_mag'] or np.nan) for j in ind])
    ok=np.isfinite(mag)&(abs(z[0]-tt[ind])<.01)
    z=z[:,ok]
    return *z[:5],mag[ok],colour[ok]
def model(q,order=1,slide=False,bright=False,extra=False):
    x,y,s,th,pl,g,col=obs
    u,v,V=shape(x,*q)
    dn=10**(.4*(g-np.percentile(g,25)))-1
    sn,cs=np.sin(th),np.cos(th)
    dt=(x-900)/1.e3
    E=np.stack([u*sn,u*cs,v*sn,v*cs],axis=1)
    X=np.stack([pl]+[a*dt**j for j in range(order+1) for a in [sn,cs]],axis=1)
    ang=(x-T)/P*tau
    if extra:X=np.c_[X,np.sin(ang)*sn,np.sin(ang)*cs,np.cos(ang)*sn,np.cos(ang)*cs,np.sin(3*th),np.cos(3*th),np.nan_to_num(col-np.nanmedian(col))]
    ok=dn<.015 if bright else np.isfinite(y)
    ss=np.hypot(s,.065)
    def fit(C):
        A=(C/ss[:,None])[ok];b=(y/ss)[ok]
        c=np.linalg.lstsq(A,b,rcond=None)[0];r=b-A@c
        return r@r,c,np.sqrt(np.diag(np.linalg.pinv(A.T@A))),np.std(r*ss[ok])
    z=fit(X)
    a=fit(np.c_[X,E])
    b=fit(np.c_[X,E,E*dn[:,None]])
    return z,a,b
if __name__=='__main__':
    obs=matched();q=np.loadtxt('bv_orbit.txt')
    print(len(obs[0]),np.percentile(obs[5],[0,20,50,80,90,100]))
    for order,bright,extra in [(1,False,False),(1,True,False),(3,False,False),(3,False,True)]:
        z,a,b=model(q,order,False,bright,extra)
        print(order,bright,extra,'chi',np.round([z[0],a[0],b[0]],2),'rms',np.round([z[3],a[3],b[3]],3),'parallax',b[1][0].round(3))
        print('orbit',a[1][-4:].round(3),a[2][-4:].round(3),'slide',b[1][-4:].round(3),b[2][-4:].round(3))
        rng=np.random.default_rng(550)
        sims=np.array([[r[0] for r in model([rng.uniform(100,500),q[1],rng.uniform(0,tau),q[3]],order,False,bright,extra)] for _ in range(500)])
        print('controls',sum(sims[:,1]<=a[0]),sum(sims[:,2]<=b[0]))
    np.savetxt('bv_ast.csv',np.array(obs).T,delimiter=',',header='btjd,al,error,theta,parallax_factor,g,colour')
