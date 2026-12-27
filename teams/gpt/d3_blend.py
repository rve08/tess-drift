from d3_lines import *
from scipy.ndimage import gaussian_filter1d
def star(t):
    x,y,s,w,f,mu,v,g,profile,vel=check(t)
    z=sample(t,True);o=orbit(t)
    sol=fit(t,z,o)
    P,T=init(t)
    L,V,M,S=shapes(x,o,P)
    sg=np.sign(sol[0])
    P*=1+sol[5]/(D*1000)
    th=tau*(x-sg*L/D-T)/P
    A=np.c_[np.ones(len(y)),np.cos(th),np.sin(th),V,np.cos(2*th),np.sin(2*th)]
    def reg(ok):
        B=A[ok]/np.hypot(s[ok,None],1)
        rhs=y[ok]/np.hypot(s[ok],1)
        return least_squares(lambda p:B@p-rhs,np.linalg.lstsq(B,rhs,rcond=None)[0],loss='soft_l1',f_scale=2).x
    c=reg(x==x)
    jk=np.array([reg(np.arange(len(y))!=j) for j in range(len(y))])
    K=np.hypot(*c[1:3])
    fn=1.03615e-7*P*K**3
    k0=tau*o[5]*149597870.7*np.sin(o[4])/(o[0]*D*np.sqrt(1-o[1]**2))
    print('K inner, f inner, pred outer, RV ratio, JK',np.round([K,fn,k0,c[3],jk[:,3].std()*np.sqrt(len(y)-1)],4))
    print('M1 -> M2',[(u,round(brentq(lambda m:m**3/(m+u)**2-fn,.01,2),3)) for u in [1.1,1.3,1.5,1.7]])
    # Calcium triplet in the measured primary frame. Broad and narrow profile tests.
    ok=(s<8)&(abs(y-A@c)<12)&(np.isfinite(profile).mean(1)>.9)
    grid=np.arange(-170,171,5.)
    linecoord=(w[:,None]/np.array([850.035,854.444,866.452])-1)*299792.458
    def stack(flux):
        return np.nanmean([np.array([np.interp(grid+r,u,h) for h,r in zip(flux[ok],y[ok])]) for u in linecoord.T],axis=0)
    def score(F,track,width):
        avg=stack(F)
        template=np.nanmedian(avg,axis=0)
        der=np.gradient(gaussian_filter1d(template,.8))
        X=np.c_[np.ones(len(grid)),grid,template,der,np.gradient(der)]
        H=np.eye(len(grid))-X@np.linalg.pinv(X)
        a=np.nan_to_num(avg-template)@H
        b=-np.exp(-.5*((grid[None,:]-track[:,None])/width)**2)@H
        a-=a.mean(0);b-=b.mean(0)
        beta=np.sum(a*b)/np.sum(b*b)
        jk=np.array([np.sum(a[j]*b[j])/np.sum(b[j]*b[j]) for j in (np.arange(len(b))!=np.arange(len(b))[:,None])])
        return beta,jk.std()*np.sqrt(len(jk)-1)
    q=frac(t,o)
    for width in [15.,35.]:
        third=c[0]-sg*V*(1-q)/q
        rel=(third-y)[ok]
        beta,se=score(f,rel,width)
        # 5% continuum depression BEFORE projection. Non-overlap of Ca cores.
        plant=f-.05*np.exp(-.5*((linecoord[None,:,:]-third[:,None,None])/width)**2).sum(2)
        alt=score(plant,rel,width)[0]
        print('visits, width',sum(ok),width,'third depth, JK error, planted increment',np.round([beta,se,alt-beta],4))
    print('largest |resid|',np.max(abs(y-A@c)), 'rms good',np.std((y-A@c)[ok]))
    if __import__('sys').argv[1:]:
        avg=stack(f)
        grid2=np.arange(-4,4.01,.1)
        prim=(A[:,1:3]@c[1:3])[ok]
        vout=sg*V[ok]
        rng=np.random.default_rng(128)
        for width in [15.,35.]:
            shape=np.nanmedian(avg,axis=0)
            der=np.gradient(gaussian_filter1d(shape,.8))
            X=np.c_[np.ones(len(grid)),grid,shape,der,np.gradient(der)]
            H=np.eye(len(grid))-X@np.linalg.pinv(X)
            obs=np.nan_to_num(avg-shape)@H
            obs-=obs.mean(0)
            def atom(track):
                B=-np.exp(-.5*((grid[None,:]-track[:,None])/width)**2)@H
                return B-B.mean(0)
            def proj(U):return np.eye(len(U))-U@np.linalg.pinv(U)
            U=np.array([atom(c[0]+vout-prim*j-y[ok]).ravel() for j in [1.8,2.4,3.,3.6]]).T
            # free stationary line and a companion belonging to the eclipsing pair
            stationary=atom(c[0]-y[ok]).ravel()
            Z=np.c_[U,stationary]
            def clear(x):return x-Z@(np.linalg.pinv(Z)@x)
            g1=np.stack([atom(c[0]+j*vout-y[ok]).ravel() for j in grid2],axis=1)
            def corr(u):return (u.T@obs.ravel())/np.linalg.norm(u,axis=0)
            jj=np.argmax(corr(g1))
            pred=atom((third-y)[ok]).ravel()
            dis=clear(pred);vec=clear(obs.ravel())
            beta=vec@dis/(dis@dis)
            def stat(keep):
                W=Z.reshape(len(prim),len(grid),-1)[keep].reshape(-1,Z.shape[1])
                x1=obs[keep].ravel()
                y1=pred.reshape(obs.shape)[keep].ravel()
                return np.linalg.lstsq(np.c_[W,y1],x1,rcond=None)[0][-1]
            jk=np.array([stat(np.arange(len(prim))!=j) for j in range(len(prim))])
            print('scan',width,'best outer coeff, predicted, stationary, adjusted depth, JK',np.round([grid2[jj],1-1/q,stationary@obs.ravel()/(stationary@stationary),beta,jk.std()*np.sqrt(len(prim)-1)],4))
            rnd=np.array([atom(c[0]-(1-q)/q*rng.permutation(vout)-y[ok]).ravel() for j in range(999)]).T
            print('outer shuffle',np.sum(corr(rnd)>=corr(pred[:,None])[0]),'of 999')
            # Refit velocity track after allowing stationary features and inner secondary.
            if t=='244685313' and width==15:
                # sensitivity to phase subsets and anomalous visits
                print('leave visit out limits',jk.min(),jk.max())
                for tag,split in [('time',x[ok]),('inner',prim),('outer',vout)]:
                    mid=np.median(split)
                    print(tag,stat(split<=mid),stat(split>mid))
                print('amplitude with static/secondary removed')
                for mult in [-4,-3.4,-2.73,-2,-1,1,2.73]:
                    mask=clear(atom(c[0]+mult*vout-y[ok]).ravel())
                    print(mult,np.round([vec@mask/(mask@mask),vec@mask/np.linalg.norm(mask)],5))
            for idx,ax in enumerate(linecoord.T):
                avg1=np.array([np.interp(grid+r,ax,h) for h,r in zip(f[ok],y[ok])])
                zo=np.nan_to_num(avg1-np.nanmedian(avg1,axis=0))@H
                print('line',idx,np.round([zo.ravel()@pred/(pred@pred),zo.ravel()@dis/(dis@dis)],4))
for t in sid:star(t)
