from des_light import *
from scipy.optimize import minimize_scalar
TAU=2*np.pi
def orbit(r):
    p=num(r,'period');e0=num(r,'eccentricity');i=np.radians(num(r,'inclination',90))
    K=num(r,'semi_amplitude_primary');w=np.radians(num(r,'arg_periastron'))
    amp=K*86400*p*np.sqrt(1-e0**2)/(TAU*299792.458) if K>0 else 499.0048*num(r,'semi_major_axis')/max(.001,num(r,'parallax')-num(r,'bias_g'))*np.sin(i)
    return [p,e0,936.875+num(r,'t_periastron'),w,amp]
def template(t,orbits):
    p,e,tp,w,K=orbits.T[:,:,None]
    M=TAU*(t-tp)/p
    E=M+e*np.sin(M)
    for _ in range(10):E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return (np.cos(E)-e)*np.sin(w)+np.sqrt(1-e**2)*np.sin(E)*np.cos(w)
def color(r):
    p=1/num(r,'inner_freq')
    c=num(r,'colour',np.nan)-num(r,'reddening',0)
    px=num(r,'px_g')-num(r,'bias_g')
    M=num(r,'gmag')-num(r,'dust')+5*np.log10(max(.00001,px)/100)
    R=10**(.2*(4.74-M+.15))*(5772/max(1,num(r,'temp_g')))**2
    sep=215.032*(2*(p/365.25)**2)**(1/3)
    ratio=R/sep if r['temp_g'] and px>0 and r['dust'] and r['reddening'] else np.nan
    length=num(r,'dur1')+num(r,'dur2')
    dd=fluxd(num(r,'d2'))/max(fluxd(num(r,'d1')),.0001)
    ph=abs((num(r,'ph1')-num(r,'ph2'))%1-.5)
    close=length>=.45 and dd>=.55 and ph<=.08
    return dict(duration_sum=length,ratio=dd,phase_error=ph,colour=c,radius_sep=ratio,broad=int(close),contact=int(close and .25<=c<=1.8 and .30<=ratio<=1))
def fluxd(y):return 1-10**(-.4*y)
def X(t,f,h=5):
    u=TAU*t[:,None]*f*np.arange(1,h+1)
    return np.c_[np.ones(len(t)),np.sin(u),np.cos(u)]
def ls(A,b):return np.linalg.lstsq(A,b,rcond=1e-8)[0]
def clock_tess(r):
    s=r['source_id'];file=D/(s+'.npy')
    if not file.exists():return {}
    t,y,k=np.load(file).T
    f=num(r,'inner_freq')*(1+1.55052e-8)
    # phase at twice f over each sector, refine local frequency then resolve whole-cycle aliases
    def phase(t,y,f):
        A=X(t,f,4);b=ls(A,y);h=b[6]+1j*b[2];err=mad(y-A@b)*np.sqrt(2/len(t))
        return np.angle(h),abs(h),err
    sectors=[]
    for sec in np.unique(k):
        a=k==sec
        if sum(a)<100:continue
        tt,yy=t[a],y[a]
        ph,amp,err=phase(tt,yy,f)
        if amp<4*err:continue
        sectors.append([sec,tt.mean(),ph,amp,err])
    if not sectors:return dict(sectors=0,continuous=0)
    sec,tt,ph,amp,err=np.array(sectors).T
    f0=f
    if len(sec)>=2 and np.ptp(tt)>40:
        # Positive phase in cos(2wt-phi) corresponds to later times.
        df=np.linspace(-.0015,.0015,1201)
        w0=np.minimum(amp/np.maximum(err,1.e-7),80)
        power=abs(np.exp(1j*(ph+2*TAU*df[:,None]*(tt-tt.mean())))@w0)/sum(w0)
        f+=df[np.argmax(power-.15*(df/.0015)**2)]
    a=np.isin(k,sec)
    t,y,k=t[a],y[a],k[a]
    A=X(t,f,6);b=ls(A,y);res=y-A@b
    u=np.arange(500)/500/f;shape=X(u,f,6)@b
    high=np.mean(shape>shape.min()+.9*np.ptp(shape))
    ampT=np.ptp(shape)
    even=np.hypot(b[2],b[8])
    out=dict(sectors=len(sec),freq=f,frac_top=high,ampT=ampT,scatterT=mad(res),continuous=int(high<.40 and even>.14*ampT and even>0.6*mad(res)),spanT=np.ptp(t))
    times=[]
    for sk in sec:
        mk=k==sk;ts=t[mk];ys=y[mk]
        step=max(1.7,5/f)
        groups=np.floor((ts-ts[0])/step).astype(int)
        for g in np.unique(groups):
            j=groups==g;tx=ts[j];v=ys[j]
            if len(tx)<38 or np.ptp(tx)<step*.58:continue
            A=X(tx,f,4)
            if np.linalg.cond(A)>20:continue
            b0=ls(A,v);sc=mad(v-A@b0)
            w=[]
            for h in [2,4]:
                ang=np.arctan2(b0[h],b0[h+4]);amp=np.hypot(b0[h],b0[h+4])
                fac=86400/(TAU*h*f)
                dt=((ang-np.arctan2(b[h],b[h+6])+np.pi)%TAU-np.pi)*fac
                sig=fac*sc*np.sqrt(2/len(v))/max(amp,1.e-7)
                w.extend([dt,sig])
            if w[1]<500:times.append([tx.mean(),sk,*w])
    if times:
        a=np.array(times);np.savetxt(D/(s+'.times'),a)
        out['nT']=len(a);out['phase_mad']=mad(a[:,2])
    return out
def wrapper(r):
    try:return (r['source_id'],clock_tess(r))
    except Exception as e:fail(r['source_id'],'clock_tess',e);return (r['source_id'],{})
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        a=dict(pool.map(wrapper,pick()))
    (D/'tess.json').write_text(json.dumps(a))
    print(len(a),sum(r.get('continuous',0) for r in a.values()))
