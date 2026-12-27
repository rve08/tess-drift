import pandas as pd, numpy as np

REF=936.875

def nu_t(r,nu):
    e=r['eccentricity']; E=2*np.arctan2(np.sqrt(1-e)*np.sin(nu/2),np.sqrt(1+e)*np.cos(nu/2))
    return REF+r['t_periastron']+(E-e*np.sin(E))/(2*np.pi)*r['period']

def limit(r,which):
    T=r['teff'] if np.isfinite(r['teff']) else np.clip(8600-2700*(r['bp_rp'] if np.isfinite(r['bp_rp']) else 1),3300,12000)
    MG=r['phot_g_mean_mag']+5+5*np.log10(max(r['parallax'],.05)/1000)-.5
    L=10**(-.4*(MG-4.74)); R=np.sqrt(L)*(5772/T)**2
    M=np.clip(L**.28,.7,8)*1.6 if R<15 else 2.4
    a=(M*(r['period']/365.25)**2)**(1/3)*215.03
    e=r['eccentricity']; nu=np.radians((90 if which==0 else 270)-r['arg_periastron'])
    v=2*np.pi*a/(r['period']*np.sqrt(1-e*e))*(1+e*np.cos(nu))
    return R,4*R/v

def box(t,f,s,P0,half):
    w=1/s**2; y=w*(1-f); span=np.ptp(t); dP=0.15*max(.004*P0,1.)*P0/span; n=300; i0=np.arange(n); best=(0,)
    for P in (np.arange(-half,half+dP,dP)+P0):
        b=(((t/P)%1)*n).astype(int)%n; a=np.bincount(b,y,n); ww=np.bincount(b,w,n)
        A=np.r_[0,np.cumsum(np.r_[a,a])]; V=np.r_[0,np.cumsum(np.r_[ww,ww])]; At,Vt=a.sum(),ww.sum()
        for k in (1,2,3,4,6,8,11,15,20,27,36):
            sa=A[i0+k]-A[i0]; sv=V[i0+k]-V[i0]
            dep=np.where(sv>0,sa/np.maximum(sv,1e-9),0)-(At-sa)/np.maximum(Vt-sv,1e-9)
            sn=np.where(dep>0,dep*np.sqrt(np.maximum(sv*(Vt-sv),0)/Vt),np.sqrt(np.maximum(sv*(Vt-sv),0)/Vt)*0)
            j=int(np.argmax(sn))
            if sn[j]>best[0]: best=(sn[j],P,((j+k/2)/n)*P,k/n*P,dep[j])
    return best

def judge(t,f,P,T,L,D,minpts=1):
    E=np.round((t-T)/P); x=t-T-E*P; c=abs(x)<max(.3*L,.8); lap=[]
    for k in np.unique(E[c]):
        i=c&(E==k)
        if i.sum()>=minpts: lap.append(np.median(f[i])<1-.4*D)
    return len(lap),int(sum(lap))

ctrl={'A':dict(file='cache/darkdisc/epoch_full_135917659.csv', row=dict(teff=7612.8,phot_g_mean_mag=13.3662,parallax=0.48379,bp_rp=1.0446,period=581.514,period_error=2.8036,eccentricity=0.33144,t_periastron=-2.4370,arg_periastron=130.3556)),
      'B':dict(file='cache/disc_spectra/gaia/427087807010098048_EPOCH_PHOTOMETRY.csv', row=dict(teff=8302.2,phot_g_mean_mag=13.6267,parallax=0.47701,bp_rp=1.0403,period=241.20175,period_error=1.17058,eccentricity=0.45675,t_periastron=-75.3771,arg_periastron=108.696))}
for name,c in ctrl.items():
    d=pd.read_csv(c['file']); t=d.g_obs_time.values-1802.5; f=d.g_flux.values/np.median(d.g_flux.values); err=d.g_flux_error.values/np.median(d.g_flux.values)
    mad=1.4826*np.median(abs(f-np.median(f)))
    k=np.isfinite(t)&np.isfinite(f)&np.isfinite(err)&(f>0.05)&(err>0)
    t,f,err=t[k],f[k],err[k]
    for label,s in [('formal',np.maximum(err,0.002)),('mad',np.full(len(f),max(mad,0.002))),('max',np.maximum(err,max(mad,0.002)))]:
        r=c['row']; b=box(t,f,s,r['period'],min(4*r['period_error'],.02*r['period']))
        sn,P,T,L,D=b; T=T+np.round((np.median(t)-T)/P)*P
        cov,hit=judge(t,f,P,T,L,D,minpts=1)
        # which conjunction
        m=[]
        for nu in (90,270):
            cc=nu_t(r,np.radians(nu-r['arg_periastron'])); c0=T+np.round((cc-T)/P)*P; m.append((c0-cc)/r['period'])
        j=int(np.argmin(np.abs(m))); R,lim=limit(r,j)
        print(name,label,'sn %.1f P %.2f T %.2f L %.1f frac %.3f D %.3f cov %d hit %d miss %.3f R %.2f lim %.2f ratio %.1f'%(sn,P,T,L,L/P,D,cov,hit,m[j],R,lim,L/lim))
