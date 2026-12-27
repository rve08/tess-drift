"""Own QLP per-sector fits with the super-Gaussian shape fixed to p=4.
The p-free fit is saved separately; p=4 is used for width/trend comparisons
because ground-based eclipse shapes are fixed to this exponent too.
"""
from __future__ import annotations
import sys, math
from pathlib import Path
import numpy as np, pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares
TEAM=Path(__file__).resolve().parent
ROOT=TEAM/'cache'/'why_349202681'
sys.path.insert(0,str(ROOT/'qlp_clock'))
from qlp_time import true_time
import why_tess_fit as ft

def fit4(t,y,texp,init):
    Tp0,Ts0,dp0,ds0=init
    P=ft.P_FOLD
    tref=float(np.mean(t)); h0=.15
    x0=np.array([1.,0.,0.,max(dp0,.015),h0,max(ds0,.008),h0*1.1,Tp0,Ts0])
    lo=np.array([.8,-.1,-.02,.002,.01,.0005,.01,Tp0-P/2,Ts0-P/2])
    hi=np.array([1.2,.1,.02,.7,min(.5,.08*P),.7,min(.5,.08*P),Tp0+P/2,Ts0+P/2])
    best=None
    for it in range(3):
        def fun(th):
            b0,b1,b2,dp,hp,ds,hs,Tp,Ts=th; dt=t-tref
            return (b0+b1*dt+b2*dt*dt-dp*ft.gbar(t,Tp,P,texp,hp,4.)-ds*ft.gbar(t,Ts,P,texp,hs,4.)-y)
        res=least_squares(fun,x0,bounds=(lo,hi),x_scale='jac',max_nfev=4000,ftol=1e-11,xtol=1e-11)
        r=res.fun; sig=1.4826*np.median(np.abs(r-np.median(r))); keep=np.abs(r-np.median(r))<5*max(sig,1e-5)
        if keep.sum()<.97*len(t): keep=keep # don't accept aggressive clipping
        if it<2:
            t,y=t[keep],y[keep]; x0=res.x.copy()
            lo[7],hi[7]=x0[7]-P/2,x0[7]+P/2; lo[8],hi[8]=x0[8]-P/2,x0[8]+P/2
        else: best=(res,t,y,tref)
    res,t,y,tref=best; th=res.x; r=res.fun; sig=1.4826*np.median(np.abs(r-np.median(r)))
    n,k=len(t),len(th); cov=np.linalg.pinv(res.jac.T@res.jac)*(sig**2); err=np.sqrt(np.maximum(np.diag(cov),0))
    o=dict(n=n,resid_sigma=float(sig),success=bool(res.success),status=int(res.status),b0=float(th[0]),b1=float(th[1]),b2=float(th[2]),
      dp=float(th[3]),ds=float(th[5]),hp=float(th[4]),hs=float(th[6]),e_dp=float(err[3]),e_ds=float(err[5]),e_hp=float(err[4]),e_hs=float(err[6]),
      Tp=float(th[7]),Ts=float(th[8]),e_Tp=float(err[7]),e_Ts=float(err[8]),sep=float((th[8]-th[7])%P),e_sep=float(np.hypot(err[7],err[8])),
      fwhm_p_h=float(2*th[4]*24),fwhm_s_h=float(2*th[6]*24),e_fwhm_p_h=float(2*err[4]*24),e_fwhm_s_h=float(2*err[6]*24),
      tref=float(tref),t_first=float(t.min()),t_last=float(t.max()),texp_s=float(texp*86400))
    return o

def main():
    # load same QLP SAP/alt arrays
    rows=[]
    for p in sorted((ROOT/'tess').glob('*qlp*.fits')):
        with fits.open(p) as h:
            sec=int(h[0].header['SECTOR']); ra=float(h[0].header['RA_OBJ']); dec=float(h[0].header['DEC_OBJ']); d=h[1].data; cols=list(d.columns.names)
            t=np.asarray(d['TIME'],float); cad=np.asarray(d['CADENCENO'],float); q=np.asarray(d['QUALITY'],int); good=np.isfinite(t)&(q==0)
            tt=np.asarray(true_time(sec,cad[good],ra,dec),float); te=float(np.median(np.diff(tt)))
            kinds=[('SAP_FLUX','SAP_FLUX')]
            if 'DET_FLUX' in cols: kinds.append(('DET_FLUX','DET_FLUX'))
            if 'KSPSAP_FLUX' in cols: kinds.append(('KSPSAP_FLUX','KSPSAP_FLUX'))
            for kind,col in kinds:
                f=np.asarray(d[col],float)[good]; m=np.isfinite(f); rows.append(dict(sector=sec,kind=kind,t=tt[m],y=f[m]/np.median(f[m]),texp=te))
    # initial centres from p-free table
    prior=pd.read_csv(TEAM/'tess_sector_own.csv')
    out=[]
    for r in rows:
        pr=prior[(prior.sector==r['sector'])&(prior.kind==r['kind'])].iloc[0]
        init=(pr.Tp,pr.Ts,pr.dp,pr.ds)
        try:
            o=fit4(r['t'],r['y'],r['texp'],init); o.update(sector=r['sector'],kind=r['kind']); out.append(o)
            print(r['sector'],r['kind'],'OK dp %.5f hp %.3f ds %.5f hs %.3f sep %.6f sig %.5f'%(o['dp'],o['fwhm_p_h'],o['ds'],o['fwhm_s_h'],o['sep'],o['resid_sigma']),flush=True)
        except Exception as e: print('FAIL',r['sector'],r['kind'],repr(e),flush=True)
        pd.DataFrame(out).to_csv(TEAM/'tess_sector_own_p4.csv',index=False)
    print('wrote',len(out))
if __name__=='__main__': main()
