"""66-ds2-a: Gaia single-visit G-band waves as an inner-pair clock (own cached DR4 epoch CSV)."""
from __future__ import annotations
import json, pathlib
import numpy as np, pandas as pd
from scipy.optimize import minimize
TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/'cache'/'contact_weight'
DATA=TEAM/'cache'/'triple_eclipses_gaia'/'epoch_csv'/'270031882460719360.csv'
P=.25804767; POUT=154.731230442647; TREF=1819.161; W=2*np.pi/P; WOUT=2*np.pi/POUT

def load():
    d=pd.read_csv(DATA)
    t=d.g_obs_time.to_numpy(float)-1802.5; y=d.g_mag.to_numpy(float)
    e=d.g_flux_error.to_numpy(float)/d.g_flux.to_numpy(float)*1.0857
    ok=np.isfinite(t)&np.isfinite(y)&np.isfinite(e)&(e>0)
    return t[ok],y[ok],e[ok]

def design(t,delta,K=6,trend=True):
    tt=t-delta
    cols=[np.ones(len(t)),(t-t.mean())/1000]
    for k in range(1,K+1):
        cols += [np.cos(k*W*tt),np.sin(k*W*tt)]
    return np.column_stack(cols)

def fit_static(t,y,e,K=6,trend=True):
    X=design(t,np.zeros(len(t)),K,trend)
    Xt=X/e[:,None]; yt=y/e
    co=np.linalg.lstsq(Xt,yt,rcond=None)[0]
    r=y-X@co
    return r,co,X

def clock(t,y,e,K=6,trend=True,scramble=False,seed=123):
    r,co,X=fit_static(t,y,e,K,trend)
    ph=WOUT*(t-TREF)
    if scramble:
        rng=np.random.default_rng(seed); ph=rng.permutation(ph)
    c0=float(np.sum((r/e)**2))
    def cost(par):
        Ds,O=None,None
        Dc_s,Ds_s=par
        delta=(Dc_s*np.cos(ph)+Ds_s*np.sin(ph))/86400
        XX=design(t,delta,K,trend)
        co=np.linalg.lstsq(XX/e[:,None],y/e,rcond=None)[0]
        rr=y-XX@co
        return float(np.sum((rr/e)**2))
    res=minimize(cost,[0.,0.],method='Nelder-Mead',options={'xatol':1e-3,'fatol':1e-6,'maxiter':700})
    xopt=res.x.copy(); h=2.;
    H=np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            ei=np.zeros(2); ej=np.zeros(2); ei[i]=h; ej[j]=h
            H[i,j]=(cost(xopt+ei+ej)-cost(xopt+ei-ej)-cost(xopt-ei+ej)+cost(xopt-ei-ej))/(4*h*h)
    dof=max(1,len(t)-X.shape[1]-2)
    cov=np.linalg.pinv(H)*max(1,c0/dof)
    amp=np.hypot(*xopt)
    return dict(Dc_seconds=float(xopt[0]),Ds_seconds=float(xopt[1]),amp_seconds=float(amp),
                errors=[float(np.sqrt(abs(cov[0,0]))),float(np.sqrt(abs(cov[1,1])))],
                cov=[[float(v) for v in row] for row in cov],chi2_static=c0,chi2_best=float(res.fun),
                delta_chi2=float(c0-res.fun),rms_mag=float(np.std(r)),n=len(t),K=K,
                dof=dof,success=bool(res.success),message=str(res.message),
                max_delay_phase=float(np.arctan2(xopt[1],xopt[0])%(2*np.pi)))

if __name__=='__main__':
    t,y,e=load(); out=[]
    for K in (2,3,4,6,8):
        rec=clock(t,y,e,K=K); rec['label']=f'GaiaG_K{K}'; out.append(rec)
        print(rec['label'],'amp %.1f +-%.1f sec dchi2 %.1f chi static %.1f best %.1f rms %.4f'%(rec['amp_seconds'],np.sqrt(abs(rec['cov'][0][0])),rec['delta_chi2'],rec['chi2_static'],rec['chi2_best'],rec['rms_mag']),flush=True)
    # phase-scramble Monte Carlo (fixed ph angles shuffled among visits)
    mc=[]
    for seed in range(120):
        rec=clock(t,y,e,K=4,scramble=True,seed=seed); mc.append(rec['delta_chi2'])
    best=next(r for r in out if r['label']=='GaiaG_K4')['delta_chi2']
    print('scramble K4 max',max(mc),'count >= obs',sum(x>=best for x in mc),'of',len(mc),flush=True)
    (OUT/'cw_gaia_clock.json').write_text(json.dumps({'fits':out,'scramble_K4':mc},indent=2),encoding='utf-8')
