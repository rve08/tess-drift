"""66-ds2-a: ZTF zg/zr public light curve fast-wave clock at the Gaia outer period."""
from __future__ import annotations
import json, pathlib
import numpy as np, pandas as pd
from scipy.optimize import minimize
TEAM=pathlib.Path(__file__).resolve().parent; OUT=TEAM/'cache'/'contact_weight'
P=.25804767; POUT=154.731230442647; TREF=1819.161; W=2*np.pi/P; WOUT=2*np.pi/POUT

def prep():
    d=pd.read_csv(OUT/'ground'/'ztf_lightcurve.csv',comment='#')
    t=d.mjd.to_numpy(float)-56999.5; y=d.mag.to_numpy(float); e=d.magerr.to_numpy(float)
    ph=((t-TREF)/POUT+.5)%1-.5
    ok=(d.catflags.to_numpy()==0)&np.isfinite(t)&np.isfinite(y)&np.isfinite(e)&(e>0)&(e<.1)&(np.abs(ph)>.0050)
    x=d.loc[ok].copy(); x['t']=t[ok]; x['mag']=y[ok]; x['mag_err']=e[ok]; x['block']=np.floor((x.t-10)/150).astype(int)
    # a few obvious photometric outliers
    ok2=(x.mag>12)&(x.mag<16.5)
    return x.loc[ok2].reset_index(drop=True)

def cols(x,delta=None,K=6,trend=True,blocks=True):
    t=x.t.to_numpy(); tt=t if delta is None else t-delta
    C=[]; names=[]
    for fil in sorted(x.filtercode.unique()):
        u=(x.filtercode.to_numpy()==fil).astype(float)
        for k in range(1,K+1):
            C += [u*np.cos(k*W*tt),u*np.sin(k*W*tt)]; names += [f'{fil}_c{k}',f'{fil}_s{k}']
        C.append(u); names.append('off_'+fil)
        if blocks:
            for b in sorted(x.loc[x.filtercode==fil,'block'].unique()):
                C.append(u*(x.block.to_numpy()==b)); names.append(f'blk_{fil}_{b}')
        if trend:
            C += [u*(t-t.mean())/1000,u*((t-t.mean())/1000)**2]; names += [f'tr_{fil}_1',f'tr_{fil}_2']
    return np.column_stack(C),names

def profile(x,K=6,weighted=True,trend=True,blocks=True):
    y=x.mag.to_numpy(float); sig=np.sqrt(x.mag_err.to_numpy(float)**2+(0.01 if weighted else 0.0)**2) if weighted else np.ones(len(x))
    sw=1/sig; X,names=cols(x,K=K,trend=trend,blocks=blocks)
    keep=np.ones(len(x),bool)
    for _ in range(2):
        co=np.linalg.lstsq(X[keep]*sw[keep,None],y[keep]*sw[keep],rcond=None)[0]
        r=y-X@co; mad=1.4826*np.median(np.abs(r[keep]-np.median(r[keep]))); keep=np.abs(r-np.median(r))<3.5*max(mad,.01)
    c0=float(np.sum((r[keep]*sw[keep])**2))
    ts=x.t.to_numpy(); ph=WOUT*(ts-TREF)
    def cost(par):
        Dc,Ds=par; delta=(Dc*np.cos(ph)+Ds*np.sin(ph))/86400
        XX,_=cols(x,delta=delta,K=K,trend=trend,blocks=blocks)
        co=np.linalg.lstsq(XX[keep]*sw[keep,None],y[keep]*sw[keep],rcond=None)[0]
        rr=y[keep]-XX[keep]@co
        return float(np.sum((rr*sw[keep])**2))
    res=minimize(cost,[0.,0.],method='Nelder-Mead',options={'xatol':1e-3,'fatol':1e-6,'maxiter':500})
    xo=res.x.copy(); h=2.; H=np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            ei=np.zeros(2); ej=np.zeros(2); ei[i]=h;ej[j]=h
            H[i,j]=(cost(xo+ei+ej)-cost(xo+ei-ej)-cost(xo-ei+ej)+cost(xo-ei-ej))/(4*h*h)
    dof=max(1,int(keep.sum())-X.shape[1]-2); scale=max(1,c0/dof); cov=np.linalg.pinv(H)*scale
    amp=np.hypot(*xo)
    rec=dict(K=K,weighted=weighted,trend=trend,blocks=blocks,Dc_seconds=float(xo[0]),Ds_seconds=float(xo[1]),amp_seconds=float(amp),
             err_components=[float(np.sqrt(abs(cov[0,0]))),float(np.sqrt(abs(cov[1,1])))],amp_err_seconds=float(np.sqrt(abs(np.diag(cov)).max())),
             chi2_static=c0,chi2_best=float(res.fun),delta_chi2=float(c0-res.fun),delta_chi2_scaled=float((c0-res.fun)/scale),scale=float(scale),
             n=int(keep.sum()),n_total=len(x),dof=dof,rms_mag=float(np.std(r[keep])),success=bool(res.success),
             max_delay_phase=float(np.arctan2(xo[1],xo[0])%(2*np.pi)),nfev=int(res.nfev))
    return rec

if __name__=='__main__':
    x=prep(); out=[]
    for K in (2,4,6,8):
        rec=profile(x,K=K); rec['label']=f'ZTF_K{K}'; out.append(rec)
        print(rec['label'],'n',rec['n'],'amp %.1f +-%.1f dchi2 %.1f scaled %.1f chi %.1f rms %.4f phase %.2f'%(rec['amp_seconds'],rec['amp_err_seconds'],rec['delta_chi2'],rec['delta_chi2_scaled'],rec['chi2_static'],rec['rms_mag'],rec['max_delay_phase']),flush=True)
    for lab,kw in [('unweighted',dict(weighted=False)),('noblocks',dict(blocks=False)),('notrend',dict(trend=False))]:
        rec=profile(x,K=6,**kw); rec['label']='ZTF_'+lab; out.append(rec); print(rec['label'],'amp %.1f dchi2 %.1f scaled %.1f'%(rec['amp_seconds'],rec['delta_chi2'],rec['delta_chi2_scaled']),flush=True)
    (OUT/'cw_ztf_clock.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
