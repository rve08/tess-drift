"""66-ds2-a: ASAS-SN fast-wave phase (ellipsoidal clock) at the Gaia outer period.

No new HTTP request; reads the cached V3 light curve (2 requests total).
"""
from __future__ import annotations
import json, pathlib, sys, time
import numpy as np, pandas as pd
from scipy.optimize import least_squares, minimize

TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/'cache'/'contact_weight'
P=0.25804767
POUT=154.731230442647
TREF=1819.161
W=2*np.pi/P; WOUT=2*np.pi/POUT
PATH=OUT/'ground'/'asassn_lc_3888945.csv'

def prepare(K=6,clip_dip=0.0050,magclip=3.0):
    d=pd.read_csv(PATH,comment='#')
    t=d.bjd.to_numpy(float)-2457000.0
    good=(d.quality.to_numpy()==0)&(d.detected.to_numpy()==1)&np.isfinite(d.mag)&np.isfinite(d.mag_err)&(d.mag_err>0)
    # mask the third-star dips: phase zero is the TESS dip centre; window +-0.774 d
    phout=((t-TREF)/POUT+0.5)%1-0.5
    good &= np.abs(phout)>clip_dip
    good &= (d.mag.to_numpy()<16.0)&(d.mag.to_numpy()>13.4)&(d.mag_err.to_numpy()<0.2)
    x=d.loc[good].copy(); x['t']=t[good]; x['base_cam']=x['band'].astype(str)+'_'+x['camera'].astype(str)
    # Fixed seasonal blocks expose, rather than absorb, the 154.73 d modulation
    x['block']=np.floor((x.t-10.0)/80.0).astype(int)
    return x

def columns(x,delta=None,bands=('g','V'),K=6,trend=True):
    t=x.t.to_numpy(); w=np.ones(len(x))*0.0
    if delta is None: tt=t
    else: tt=t-delta
    cols=[]; names=[]
    for band in bands:
        use=(x.band.to_numpy()==band).astype(float)
        if not use.any(): continue
        for k in range(1,K+1):
            cols += [use*np.cos(k*W*tt),use*np.sin(k*W*tt)]
            names += [f'{band}_c{k}',f'{band}_s{k}']
        # intercept per camera within band
        for cam in sorted(x.loc[x.band==band,'base_cam'].unique()):
            cols.append((x.base_cam.to_numpy()==cam).astype(float)); names.append('off_'+cam)
        # block intercepts per band (observing seasons ~80 d)
        for b in sorted(x.loc[x.band==band,'block'].unique()):
            cols.append(use*(x.block.to_numpy()==b)); names.append(f'blk_{band}_{b}')
        if trend:
            cols += [use*(t-t.mean())/1000, use*((t-t.mean())/1000)**2]; names += [f'tr_{band}_1',f'tr_{band}_2']
    return np.column_stack(cols),names

def fit(x,dl0=None,bands=('g','V'),K=6,weighted=True,trend=True,clip=None):
    if dl0 is None: dl0=np.zeros(len(x))
    X,names=columns(x,delta=dl0,bands=bands,K=K,trend=trend)
    y=x.mag.to_numpy(float)
    sig=np.sqrt(x.mag_err.to_numpy(float)**2+0.015**2) if weighted else np.ones(len(x))
    keep=np.ones(len(x),bool) if clip is None else clip.copy()
    for _ in range(2):
        sw=1/sig[keep]
        co=np.linalg.lstsq(X[keep]*sw[:,None],y[keep]*sw,rcond=None)[0]
        r=y-X@co
        if clip is None:
            mad=1.4826*np.median(np.abs(r[keep]-np.median(r[keep])))
            keep=np.abs(r-np.median(r))<3.5*max(mad,.01)
    return r,co,names,keep

def profile_clock(x,bands=('g','V'),K=6,weighted=True,trend=True):
    # clip fixed from static fit
    r0,co0,names0,keep=fit(x,bands=bands,K=K,weighted=weighted,trend=trend)
    xo=[]; cw=minimize_scalar if False else None
    # cos/sin outer latent. evaluate inner LS
    tt=x.t.to_numpy(); ph=WOUT*(tt-TREF)
    def cost_for_delta(dl):
        r,co,names,_=fit(x,dl,bands=bands,K=K,weighted=weighted,trend=trend,clip=keep)
        sw=1/(np.sqrt(x.mag_err.to_numpy(float)**2+0.015**2) if weighted else np.ones(len(x)))
        return float(np.sum((r[keep]*sw[keep])**2))
    def prof(par):
        Dc_s,Ds_s=par; dl=(Dc_s*np.cos(ph)+Ds_s*np.sin(ph))/86400.0
        return cost_for_delta(dl)
    c0=prof([0,0])
    res=minimize(prof,[10.,10.],method='Nelder-Mead',options={'xatol':1e-3,'fatol':1e-6,'maxiter':350})
    # finite-difference Hessian of the profile chi2 around the optimum, seconds units
    h=2.0
    xopt=res.x.copy(); f0=res.fun
    H=np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            ei=np.zeros(2); ej=np.zeros(2); ei[i]=h; ej[j]=h
            H[i,j]=(prof(xopt+ei+ej)-prof(xopt+ei-ej)-prof(xopt-ei+ej)+prof(xopt-ei-ej))/(4*h*h)
    cov=np.linalg.pinv(H)*max(1,2*res.fun/max(1,keep.sum()-len(co0)-2))
    Dc_s,Ds_s=res.x; amp=np.hypot(Dc_s,Ds_s)
    # phase peaks of cos+sin: Dc cos+Dsin = amp cos(ph-pha0), maximum delay at ph=pha0
    maxph=np.arctan2(Ds_s,Dc_s)%(2*np.pi)
    return dict(Dc_seconds=float(Dc_s),Ds_seconds=float(Ds_s),amp_seconds=float(amp),
                err_seconds=[float(np.sqrt(abs(cov[0,0]))),float(np.sqrt(abs(cov[1,1])))],
                corr=float(cov[0,1]/np.sqrt(cov[0,0]*cov[1,1])),
                amp_err_seconds=float(np.sqrt(max(abs(np.diag(cov)).max(),0))),
                chi2_static=float(c0),chi2_best=float(f0),delta_chi2=float(c0-f0),
                max_delay_outer_phase=float(maxph),max_delay_btjd_mod_P=float(TREF+maxph/WOUT),
                n=int(keep.sum()),n_total=len(x),K=K,weighted=weighted,trend=trend,success=bool(res.success)),res

def main():
    out=[]
    for K in (4,6,8):
        x=prepare(K=min(max(K,4),6))
        kw=dict(K=K,weighted=True,trend=True)
        rec,res=profile_clock(x,**kw)
        rec['label']=f'ASASSN_gV_K{K}'; out.append(rec); print(json.dumps(rec),flush=True)
    # variants: unweighted, separate bands, no long trend, no season intercept
    x=prepare(K=6)
    for lab,kw in [('unweighted',dict(weighted=False,trend=True)),('g_only',dict(bands=('g',),weighted=True,trend=True)),('V_only',dict(bands=('V',),weighted=True,trend=True)),('notrend',dict(weighted=True,trend=False))]:
        try:
            rec,res=profile_clock(x,**kw); rec['label']='ASASSN_'+lab; out.append(rec); print(json.dumps(rec),flush=True)
        except Exception as e: print('FAILED',lab,repr(e),flush=True)
    (OUT/'cw_asassn_clock.json').write_text(json.dumps(out,indent=2),encoding='utf-8')

if __name__=='__main__':
    main()
