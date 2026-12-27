"""Parametric eclipse photometry. All widths are half-depth half-widths."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from scipy.stats import binned_statistic
from inventory import cache

DAY=86400.
LOG2=np.log(2.)

# For failed catalogue folds, seeds from the measured phase minima and
# periods.py. Phase shifts are fractions of the replacement period.
SEEDS={
    '305466425':(6.599861,.49946), # alternating depths at the shorter period
    '319558164':(16.596551,0.),    # two distinct unequal inter-eclipse gaps
    '280095254':(10.090334,.43907),
    '179440289':(2.04670452,-.4521),
    '272672133':(None,.49),
    '382028425':(None,.636),
}

def starting_star(star):
    p,phase=SEEDS.get(star['tic'],(None,0.))
    p=p or float(star['period_d'])
    return dict(star,period_d=p,t0_btjd=float(star['t0_btjd'])+p*phase)

def data(tic):
    with np.load(cache/'clean'/(tic+'.npz')) as z:
        return {int(k):z[k] for k in z.files}

def mad(a):
    return 1.4826*np.median(np.abs(a-np.median(a)))

def dip(u,k):
    return np.exp(-LOG2*np.abs(u)**k)

def initialize(curves,epoch,period):
    """Localize the primary per sector. Only use minima to seed the nonlinear fits."""
    coarse={}
    n=600
    phase=(np.arange(n)+.5)/n-.5
    for sector,(t,y,e) in curves.items():
        cycles=(t-epoch)/period
        b=((cycles+.5)%1*n).astype(int)
        weight=gaussian_filter1d(np.bincount(b,minlength=n).astype(float),1.6,mode='wrap')
        prof=gaussian_filter1d(np.bincount(b,y-1,minlength=n),1.6,mode='wrap')/weight.clip(.1)
        region=(np.abs(phase)<.16)&(weight>.3*len(t)/n)
        if not region.any(): continue
        idx=np.argmin(np.where(region,prof,np.inf))
        coarse[sector]=(np.mean(cycles),phase[idx])
    if len(coarse)<3: return period,{}
    x,y=np.array(list(coarse.values())).T
    if np.ptp(x)<10: return period,{}
    slopes=[(a-b)/(i-j) for i,a in coarse.values() for j,b in coarse.values() if i-j>.3*np.ptp(x)]
    slope=np.median(slopes)
    if abs(slope)>.002 or abs(slope)*np.ptp(x)<.003: slope=0.
    return period*(1+slope),{i:v-j*slope for i,(j,v) in coarse.items()}

def fold(curves,epoch,period):
    t,y,e=np.hstack(list(curves.values()))
    phase=((t-epoch)/period)%1
    n=min(2400,len(t)//15)
    profile=binned_statistic(phase,y,statistic='median',bins=n,range=(0,1))[0]
    x=(np.arange(n)+.5)/n
    ok=np.isfinite(profile)
    if n<200 or ok.sum()<.7*n: raise ValueError('inadequate phase coverage')
    # Interpolation here is only for locating minima, never for fitting.
    smooth=gaussian_filter1d(np.interp(x,x[ok],profile[ok],period=1.),max(1,n*.001),mode='wrap')
    return x,profile,smooth,np.median(e)*np.sqrt(n/len(t))

def shape(folded,kind,primary=0.):
    x,y,s,noise=folded
    offset=(x-primary+.5)%1-.5
    region=(np.abs(offset)<.105) if kind=='p' else (np.abs(offset)>.15)
    j=np.argmin(np.where(region,s,np.inf))
    center=x[j]
    if kind=='p' and center>.5: center-=1
    dx=(x-center+.5)%1-.5
    # Look locally to avoid placing the continuum inside another dip.
    top=min(np.percentile(s[(dx>0)&(dx<.155)],92),
            np.percentile(s[(dx<0)&(dx>-.155)],92))
    d=top-s[j]
    if d<3*noise: raise ValueError('no significant folded minimum')
    # Flat-bottomed eclipses can have their lowest sample near either limb.
    edges=dx[s>s[j]+d*.5]
    left,right=edges[edges<0].max(),edges[edges>0].min()
    center+=(left+right)*.5
    dx=(x-center+.5)%1-.5
    w0=max(.002,min(.085,(right-left)*.5))
    window=min(.205,3.8*w0)
    use=(abs(dx)<window)&np.isfinite(y)
    z=dx[use]/w0
    f=(y[use]-top)/d
    def fun(p):
        a,b,c,depth,mu,w,k=p
        return a+b*z+c*z*z-depth*dip((z-mu)/w,k)-f
    fit=least_squares(fun,[0,0,0,1,0,1,2.4],
          bounds=([-1,-1,-.3,.05,-.8,.22,1.35],[1,1,.3,2,.8,1.7,10]),
          loss='soft_l1',f_scale=max(.012,noise/d),max_nfev=250)
    a,b,c,depth,mu,w,k=fit.x
    if not fit.success or depth*d<max(4*noise,3*mad(fit.fun)*d) or abs(mu)>.79:
        raise ValueError('unreliable folded dip fit')
    center+=mu*w0
    return center,w*w0,k,depth*d

def event(t,y,e,mid,width,k,window,depth):
    # Scaled time and flux. Fit local baseline, depth and center jointly.
    lo,hi=np.searchsorted(t,[mid-window,mid+window])
    if hi-lo<15: return None
    x=(t[lo:hi]-mid)/width
    f=y[lo:hi]-1
    sigma=e[lo:hi]
    if x[0]>-1.25 or x[-1]<1.25: return None
    shift=0.
    weights=np.median(sigma)/sigma
    base=np.column_stack((np.ones_like(x),x,x*x))
    for iteration in range(12):
        u=x-shift
        profile=dip(u,k)
        deriv=-LOG2*k*profile*np.sign(u)*np.abs(u)**(k-1)
        A=np.column_stack((base,-profile,deriv))
        Aw=A*weights[:,None]
        coef,_,rank,_=np.linalg.lstsq(Aw,f*weights,rcond=None)
        if rank<5 or coef[3]<=0: return None
        resid=f-A@coef
        scale=max(np.median(sigma),mad(resid))
        weights=(scale/sigma)/np.maximum(1,np.abs(resid)/(4*scale))
        delta=np.clip(coef[4]/coef[3],-.35,.35)
        shift+=delta
        if abs(shift)>.95: return None
        if iteration>=2 and abs(delta)<1e-5: break
    if abs(delta)>.001 or not .16<coef[3]/depth<4: return None
    # Require data on both flanks, including the half-depth points.
    for sign in (-1,1):
        limb=u*sign
        if np.count_nonzero((limb>.55)&(limb<1.45))<max(3,.35*width*720): return None
        if np.min(np.abs(limb-1))>max(.17,1.3/(720*width)): return None
    J=A/sigma[:,None]
    J*=np.minimum(1,4*scale/np.maximum(np.abs(resid),1.e-14))[:,None]
    cov=np.linalg.inv(J.T@J)*max(1.,scale/np.median(sigma))**2
    err=width*np.sqrt(cov[4,4])/coef[3]
    if not 0<err<.16*width or coef[3]<5*np.sqrt(cov[3,3]): return None
    return mid+shift*width,err*DAY

def average(hits,period):
    cycles,times,errors=np.array(hits).T
    values=((times-times[0])-(cycles-cycles[0])*period)*DAY
    # Reject gross within-sector outliers only. No inter-sector clipping.
    good=np.abs(values-np.median(values))<=5*max(mad(values),np.median(errors))
    good|=(len(hits)<4)
    if not good.any(): raise ValueError('no consistent eclipses')
    cyc,t,e,v=[a[good] for a in (cycles,times,errors,values)]
    wt=1/e**2
    inflation=max(1.,np.sum(wt*(v-np.average(v,weights=wt))**2)/max(1,len(v)-1))
    return dict(time_btjd=np.average(t,weights=wt),cycle=np.average(cyc,weights=wt),
                err_seconds=np.sqrt(inflation/wt.sum()),n_eclipses=len(t))

def measure(star,curves):
    tic=star['tic']
    epoch,period=float(star['t0_btjd']),float(star['period_d'])
    period,seeds=initialize(curves,epoch,period)
    folded=fold(curves,epoch,period)
    failures=[]; rows=[]; shapes={}; events=[]
    for kind in 'ps':
        try:
            model=shape(folded,kind,shapes.get('p',[0])[0])
            shapes[kind]=model
        except ValueError as exc:
            failures.append([tic,kind,'','shape',str(exc)])
            continue
        for sector,(t,y,e) in curves.items():
            center,w,k,d=model
            offset=seeds.get(sector,0)-shapes['p'][0] if sector in seeds and 'p' in shapes else 0
            # Strongly changing depths and differential phase smear both dips
            # on this object. Refit the analytic shape in each sector.
            if tic=='167692429':
                try:
                    center,w,k,d=shape(fold({sector:(t,y,e)},epoch,period),kind)
                    if d<.01 or not .002<w<.025:
                        raise ValueError('no resolved sector dip of comparable depth')
                    offset=0.
                except ValueError as exc:
                    failures.append([tic,kind,sector,'local shape',str(exc)])
                    continue
            window=min(.205,3.6*w)*period
            guess=center+offset if .4*w<abs(offset)<.045 else center
            first=int(np.ceil((t[0]-epoch)/period-guess))
            last=int(np.floor((t[-1]-epoch)/period-guess))
            hits=[]
            for n in range(first,last+1):
                mid=epoch+(n+guess)*period
                hit=event(t,y,e,mid,w*period,k,window,d)
                if hit is not None:
                    hits.append((n,*hit))
                    events.append((tic,kind,sector,n,*hit))
            if hits:
                rows.append(dict(tic=tic,type=kind,sector=sector,**average(hits,period)))
            else:
                failures.append([tic,kind,sector,'timing','no center in sector' if last<first else
                                 'no eclipse passed coverage, convergence and S/N cuts'])
    return rows,failures,shapes,events
