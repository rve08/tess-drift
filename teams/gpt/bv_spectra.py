from bv_rv import *
from scipy.optimize import differential_evolution
def array():
    z=zipfile.ZipFile(R/'EPOCH_SPECTRUM_RVS.csv')
    rows={r['transit_id']:r for r in source('EPOCH_PARAMETERS_RVS_SINGLE')}
    L=[]
    for f in z.namelist():
        txt=z.read(f)
        row=rows[txt.splitlines()[1].decode().split(',')[2]]
        a=np.genfromtxt(io.BytesIO(txt),delimiter=',',skip_header=1,usecols=(3,4,5))
        L.append((float(row['obs_time_rv']),float(row['radial_velocity']),float(row['grvs_mag'] or np.nan),a))
    L.sort()
    t,vel,g=np.array([v[:3] for v in L]).T
    t=bt(t)
    w=L[0][-1][:,0];y=np.stack([a[:,1] for _,_,_,a in L])
    print('coverage',len(t),np.percentile(np.isfinite(y).sum(1),[0,50,100]),np.round(np.nanpercentile(g,[0,50,100]),3))
    return t,vel,g,w,y
t,vel,g,w,y=array()
q=np.loadtxt('bv_orbit.txt');U,V,F=shape(t,*q)
a=tau*(t-T)/P
A=np.c_[np.ones(len(t)),np.sin(a),np.cos(a),F]
def linear(v):return np.linalg.lstsq(A,v,rcond=None)[0]
def transform(spectra,mask,lo=846.8,hi=869.4):
    ok=(w>lo)&(w<hi)
    vstep=299792.458*np.log(w[ok][-1]/w[ok][0])/(sum(ok)-1)
    Y=np.array([np.interp(np.geomspace(w[ok][0],w[ok][-1],sum(ok)),w[np.isfinite(f)],f[np.isfinite(f)]) for f in spectra[mask]])
    taper=np.clip(np.minimum(np.arange(sum(ok)),np.arange(sum(ok))[::-1])/24,0,1)
    Z=np.fft.rfft((Y-1)*taper,axis=1).T
    nu=np.fft.rfftfreq(sum(ok),vstep)*tau
    select=(nu>.002)&(nu<.025)
    return Z[select],nu[select]
def test(mask,seed=133,spectra=y):
    Z,nu=transform(spectra,mask)
    ph=np.sin(a[mask]);v=F[mask];nn=mask.sum()
    def design(b):
        k,l,r,h=b
        return np.stack([-k*ph+r*v,l*ph+r*v,h*v],axis=1)
    def score(b,cols=(0,1,2),z=Z,detail=False):
        B=design(b)[:,cols]
        H=np.exp(-1j*nu[:,None,None]*B)
        c=(np.linalg.pinv(H)@z[:,:,None])
        res=z-(H@c)[:,:,0]
        if detail:return c[:,:,0],res
        return np.sum(abs(res)**2)
    def best(sg,cols=(0,1,2),z=Z):
        bounds=[(60,210),(65,235),(-65,-8) if sg<0 else (8,65),(12,90) if sg<0 else (-90,-12)]
        return differential_evolution(lambda b:score(b,cols,z),bounds,seed=seed,popsize=7,tol=2e-5,maxiter=45,polish=True)
    sols=[best(sg) for sg in (-1,1)]
    for fit in sols:
        c,r=score(fit.x,detail=True)
        light=(c[:8]@np.ones(3)).conj()@c[:8]
        print('free',nn,np.round(fit.x,1),round(fit.fun,1),'low frequency relative strengths',np.round(light.real/sum(light.real),2),flush=True)
    fit=min(sols,key=lambda z:z.fun)
    for sg in (-1,1):
        alt=best(sg,(0,1))
        print('binary',np.round(alt.x[:3],1),round(alt.fun,1))
    # constrained common shape, positive line strengths
    def tied(b,detail=False):
        k,l,r,h,fa,fb=b
        B=design([k,l,r,h])
        H=np.exp(-1j*nu[:,None,None]*B)@np.array([fa,(1-fa)*fb,(1-fa)*(1-fb)])
        c=np.sum(H.conj()*Z,axis=1)/np.sum(abs(H)**2,axis=1)
        return np.sum(abs(Z-c[:,None]*H)**2)
    for sg in [-1,1]:
        lim=[(50,210),(65,220),(-65,-8) if sg<0 else (8,65),(12,90) if sg<0 else (-90,-12),(.01,.95),(.01,.99)]
        b=differential_evolution(tied,lim,seed=seed,popsize=6,tol=1e-5,maxiter=90)
        print('tied',b.x.round(3),round(b.fun,2))
    return fit
if __name__=='__main__':
    print('broadening test',np.linalg.lstsq(np.c_[A,np.cos(2*a),np.sin(2*a),F*np.sin(a),F**2],np.array([float(r['vbroad']) for r in sorted(source('EPOCH_PARAMETERS_RVS_SINGLE'),key=lambda r:float(r['obs_time_rv']))]),rcond=None)[0])
    test(np.ones(len(t),bool))
    test(abs(np.sin(a))>.45)
