"""ASAS-SN g seasons refitted with the TESS physical-model widths fixed.
This separates the depth trend from noisy free-width fits and checks whether
the published fixed-template depth signal survives the width growth."""
from __future__ import annotations
import sys,json,time
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import least_squares
TEAM=Path(__file__).resolve().parent; sys.path.insert(0,str(TEAM))
import why_asassn_fit as af, why_model as pm, why_fit_physical as ff
x=np.load(TEAM/'fit_tess_physical_x.npy'); Pmod,e,om,omdot,c,cdot,R1a,R2a,J,Mref,alpha=x[:11]

def model_width_at(t_guess,kind):
    g=np.arange(t_guess-0.7,t_guess+0.7,1/1440.); tyr=(g-ff.TREF)/365.25; omg=np.deg2rad(om+omdot*tyr); cg=c+cdot*tyr
    dp,ds=pm.depths(g,Pmod,e,omg,cg,Mref,ff.TREF,R1a,R2a,J,ff.U_LD,0.)
    y=dp if kind=='p' else ds; sel=np.abs(g-t_guess)<0.4; im=np.where(sel)[0][np.argmax(y[sel])]; mx=y[im]; half=mx/2
    i0=im
    while i0>0 and y[i0]>half: i0-=1
    i1=im
    while i1<len(y)-1 and y[i1]>half: i1+=1
    return (g[i1]-g[i0]),g[im],mx

def fit_band(band='g'):
    data=af.load()[band]; seasons=af.prep_band(data)
    # widths in days from physical model at each season's two rough centre predictions
    for q in seasons:
        wp,_,_=model_width_at(q['Tp0'],'p'); ws,_,_=model_width_at(q['Ts0'],'s')
        q['hp']=wp/2.; q['hs']=ws/2.; q['w_p_h']=wp*24; q['w_s_h']=ws*24
    nS=len(seasons); npar=6
    x0=[]; lo=[]; hi=[]
    for q in seasons:
        t=q['t']; tm=np.median(t); b0=np.median(q['mag']); b1=np.polyfit(t-tm,q['mag'],1)[0]
        x0 += [0.,0.,.143,.050,b0,b1]
        lo += [-.45,-.45,.005,.005,b0-.10,-.002]; hi += [.45,.45,.6,.4,b0+.10,.002]
    x0=np.array(x0);lo=np.array(lo);hi=np.array(hi)
    def pred(th,q,idx):
        sp,ss,ap,ass,b0,b1=th[idx:idx+npar]; t=q['t']; tm=np.median(t)
        return b0+b1*(t-tm)+ap*af.gg(t,q['Tp0']+sp,q['hp'],4.)+ass*af.gg(t,q['Ts0']+ss,q['hs'],4.)
    def fun(th): return np.concatenate([(pred(th,q,npar*i)-q['mag'])/q['err'] for i,q in enumerate(seasons)])
    res=least_squares(fun,x0,bounds=(lo,hi),x_scale='jac',loss='soft_l1',f_scale=2.,max_nfev=400,verbose=2,ftol=1e-11,xtol=1e-11)
    rr=fun(res.x); n=len(rr); k=len(res.x); cov=np.linalg.inv(res.jac.T@res.jac)*np.var(rr)*n/(n-k); err=np.sqrt(np.maximum(np.diag(cov),0))
    rows=[]
    for i,q in enumerate(seasons):
        sp,ss,ap,ass,b0,b1=res.x[npar*i:npar*i+npar]; e0=err[npar*i:npar*i+npar]
        rows.append(dict(band=band,season=q['season'],n=q['n'],t_start=float(q['t'].min()),t_end=float(q['t'].max()),
                         Tp=float(q['Tp0']+sp),Ts=float(q['Ts0']+ss),sep=float((q['Ts0']+ss-q['Tp0']-sp)%af.P_FOLD),
                         e_Tp=float(e0[0]),e_Ts=float(e0[1]),fwhm_p_h=float(q['w_p_h']),fwhm_s_h=float(q['w_s_h']),
                         depth_p_mag=float(ap),e_depth_p_mag=float(e0[2]),depth_s_mag=float(ass),e_depth_s_mag=float(e0[3]),
                         b0=float(b0),b1=float(b1)))
    df=pd.DataFrame(rows); df.to_csv(TEAM/'asassn_g_fixedwidth_season.csv',index=False)
    return df,res

if __name__=='__main__':
    df,res=fit_band('g'); print(df.to_string(index=False)); print('cost',res.cost,'nfev',res.nfev)
