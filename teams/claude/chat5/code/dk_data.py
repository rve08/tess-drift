
import numpy as np,pandas as pd
U='/mnt/user-data/uploads/tess-drift/teams/'
TA,PA=1124.0,583.64      # first guess of the middle of a fade of star A (the fit moves it)
TB,PB=619.90,240.452
def nightly(t,m,e,cam,band):
    """5-sigma cut in a 10-day running window, then one mean per camera per night."""
    d=pd.DataFrame(dict(t=t,m=m,e=e,cam=cam,band=band)).dropna().sort_values('t');out=[]
    for c,g in d.groupby('cam'):
        tt=g.t.values;mm=g.m.values;k=np.ones(len(g),bool)
        for i in range(len(g)):
            w=(np.abs(tt-tt[i])<5);med=np.median(mm[w]);s=1.4826*np.median(np.abs(mm[w]-med))+.01
            if w.sum()>4 and abs(mm[i]-med)>5*max(s,g.e.values[i]):k[i]=False
        g=g[k];n=np.floor(g.t.values+.2)
        for _,h in g.groupby(n):
            w=1/(h.e.values**2+.01**2);mu=(w*h.m).sum()/w.sum()
            sc=h.m.std(ddof=1)/np.sqrt(len(h)) if len(h)>2 else 0
            out.append((( w*h.t).sum()/w.sum(),mu,max(1/np.sqrt((1/h.e.values**2).sum()),sc,.004),c,g.band.iloc[0]))
    return pd.DataFrame(out,columns=['t','m','e','cam','band']).sort_values('t').reset_index(drop=True)
def gaia(f):
    g=pd.read_csv(f);g=g[g.g_flux.notna()&(g.g_flux_over_error>20)]
    return pd.DataFrame(dict(t=g.g_obs_time-1802.5,m=-2.5*np.log10(g.g_flux),e=np.hypot(1.0857/g.g_flux_over_error,.004),cam='Gaia',band='G',bp=-2.5*np.log10(g.bp_flux),rp=-2.5*np.log10(g.rp_flux)))
def asas(f):
    a=pd.read_csv(f,comment='#');a=a[(a.detected==1)&(a.quality==0)&(a.mag<90)]
    return nightly(a.bjd.values-2457000,a.mag.values,a.mag_err.values,a.camera.values,a.band.values)
def load(star):
    if star=='A':
        d=[asas(U+'deepseek/cache/kill_dark_disc/asassn.csv'),gaia(U+'deepseek3/cache/odd/gaia/5404908173836312448_PHOT.csv')];T,P=TA,PA
    else:
        z=pd.read_csv(U+'deepseek/cache/disc_ir/B_ztf_lightcurve.csv');z=z[(z.catflags==0)&z.filtercode.isin(['zg','zr'])]
        zz=nightly(z.hjd.values-2457000,z.mag.values,z.magerr.values,z.filtercode.values,z.filtercode.values)
        d=[asas(U+'deepseek3/cache/asassn_7035080_lc.csv'),zz,gaia(U+'deepseek3/cache/epoch/427087807010098048_EPOCH_PHOTOMETRY.csv')];T,P=TB,PB
    d=pd.concat(d,ignore_index=True);x=(d.t-T)/P;d['n']=np.round(x if star=='A' else x-.2).astype(int);d['ph']=x-d.n
    base=(np.abs(d.ph)>.08) if star=='A' else ((d.ph>=.55)|(d.ph<=-.15))
    d['base']=base;d['f']=np.nan;d['s']=np.nan
    keep=[]
    for c,g in d.groupby('cam'):
        b=g[g.base]
        if len(b)<8:continue
        z0=np.median(b.m);r=b.m-z0;j2=max((1.4826*np.median(np.abs(r-np.median(r))))**2-np.median(b.e**2),0)
        d.loc[g.index,'zp']=z0;d.loc[g.index,'jit']=np.sqrt(j2);keep+=list(g.index)
        d.loc[g.index,'dm']=g.m-z0;d.loc[g.index,'s']=np.sqrt(g.e**2+j2)
    d=d.loc[keep].sort_values('t').reset_index(drop=True)
    return d
