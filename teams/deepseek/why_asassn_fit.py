"""Own per-season ASAS-SN g/V eclipse fits for TIC 349202681 (job 52-ds-a).
Shared widths are NOT assumed: each season has independent primary/secondary
centres, HWHM and magnitude amplitudes; a linear out-of-eclipse baseline is
fitted in the same season.  Shape exponent p=4 is fixed (as in the TESS runs).
"""
from __future__ import annotations
import sys, json, math, time
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import least_squares

TEAM=Path(__file__).resolve().parent
ROOT=TEAM/'cache'/'why_349202681'
P_FOLD=9.040788
LN2=math.log(2.0)

# Rough continuation of the four TESS primary centres and separations; only used
# to choose the correct eclipse cycle before the independent fit.
Ttess=np.array([1494.151530,2235.511156,2967.813190,3691.076525])
Ntess=np.array([0,82,163,243])
CP=np.polyfit(Ntess,Ttess,2)
CD=np.polyfit(Ttess,np.array([4.061773,4.001948,3.966628,3.936667]),2)


def predict_centres(season_t_mid):
    # choose an integer cycle n whose time is nearest the season mid
    n=(season_t_mid-CP[1])/P_FOLD
    for _ in range(8):
        n -= (CP[0]*n*n+CP[1]*n+CP[2]-season_t_mid)/(2*CP[0]*n+CP[1])
    n0=int(np.round(n))
    tp=CP[0]*n0*n0+CP[1]*n0+CP[2]
    return tp, tp+np.polyval(CD,tp)


def gg(t,T,h,p):
    x=((t-T+0.5*P_FOLD)%P_FOLD)-0.5*P_FOLD
    return np.exp(-LN2*np.minimum(np.abs(x/h)**p,700.0))


def load():
    d=pd.read_csv(ROOT/'asassn_349202681_clean.csv')
    d=d[(d.quality==0)&(d.detected==1)&np.isfinite(d.mag)].copy()
    d['t']=d.bjd-2457000.0
    out={}
    for band in ['g','V']:
        b=d[d.band==band].sort_values('t').reset_index(drop=True)
        b['season']=np.r_[0,np.cumsum(np.diff(b.t.values)>60)]
        out[band]=b
    return out


def prep_band(b, minpts=20):
    seasons=[]
    for s,x in b.groupby('season'):
        if len(x)<minpts: continue
        t=x.t.values; m=x.mag.values; e=x.mag_err.values
        Tp,Ts=predict_centres(np.median(t))
        # out-of-eclipse robust jitter (use approximate windows around predicted centres)
        distp=np.abs(((t-Tp+0.5*P_FOLD)%P_FOLD)-0.5*P_FOLD)
        # secondary predicted depends on cycle; use phase distance in phase units
        phs=((t-(Ts+np.round((t-Ts)/P_FOLD)*P_FOLD)))/P_FOLD
        # actually residual time to nearest secondary
        dists=np.abs(((t-Ts+0.5*P_FOLD)%P_FOLD)-0.5*P_FOLD)
        out=(distp>.35)&(dists>.35)
        if out.sum()>10:
            tt=t[out]-np.median(t[out]); c=np.polyfit(tt,m[out],2); r=m[out]-np.polyval(c,tt)
            jitter=1.4826*np.median(np.abs(r-np.median(r)))
        else: jitter=0.02
        sigma=np.sqrt(e*e+max(jitter,0.005)**2)
        seasons.append(dict(season=int(s),t=t,mag=m,err=sigma,jitter=float(jitter),Tp0=float(Tp),Ts0=float(Ts),n=len(t)))
    return seasons


def fit_band(b, band, p=4.0, verbose=True):
    seasons=prep_band(b)
    nS=len(seasons)
    # each season: shiftp, shifts, hp, hs, amp_p, amp_s, b0, b1
    x=[]; lo=[]; hi=[]
    for q in seasons:
        t=q['t']; tm=np.median(t); b0=np.median(q['mag']); b1=np.polyfit(t-tm,q['mag'],1)[0]
        # initial widths interpolated roughly from TESS trend
        yr=(tm-2967.8)/365.25
        hp0=max(0.10,0.31+0.015*yr); hs0=max(0.12,0.405+0.025*yr)
        x += [0.0,0.0,hp0,hs0,0.145,0.050,b0,b1]
        lo += [-0.45,-0.45,0.05,0.05,0.005,0.005,b0-0.10,-0.002]
        hi += [0.45,0.45,0.9,1.2,0.6,0.4,b0+0.10,0.002]
    x=np.array(x,float); lo=np.array(lo,float); hi=np.array(hi,float)
    # index helpers
    def pred(th,q,idx):
        sp,ss,hp,hs,ap,ass,b0,b1=th[idx:idx+8]
        t=q['t']; tm=np.median(t)
        return b0+b1*(t-tm)+ap*gg(t,q['Tp0']+sp,hp,p)+ass*gg(t,q['Ts0']+ss,hs,p)
    def fun(th):
        rr=[]
        for i,q in enumerate(seasons):
            rr.append((pred(th,q,8*i)-q['mag'])/q['err'])
        return np.concatenate(rr)
    if verbose:
        print(band,'seasons',[q['season'] for q in seasons],'N',sum(q['n'] for q in seasons),'params',len(x),flush=True)
        print('start chi2',np.sum(fun(x)**2),flush=True)
    t0=time.time()
    res=least_squares(fun,x,bounds=(lo,hi),x_scale='jac',loss='soft_l1',f_scale=2.0,
                      max_nfev=600,verbose=2 if verbose else 0,ftol=1e-11,xtol=1e-11,gtol=1e-11)
    if verbose: print('fit time',time.time()-t0,'cost',res.cost,'nfev',res.nfev,res.message,flush=True)
    rr=fun(res.x); n=len(rr); k=len(res.x)
    # jacobian of the robust loss is not the covariance; recompute linear residuals for errors
    def funlin(th):
        zz=[]
        for i,q in enumerate(seasons):
            zz.append((pred(th,q,8*i)-q['mag'])/q['err'])
        return np.concatenate(zz)
    rl=funlin(res.x)
    # numeric Jacobian of linear residuals at solution for covariance
    # use least_squares jac from a final linear fit quickly (one iteration)
    cov=np.linalg.pinv(res.jac.T@res.jac)*(np.var(rl)*n/(n-k))
    err=np.sqrt(np.maximum(np.diag(cov),0))
    rows=[]; phases={}
    for i,q in enumerate(seasons):
        sp,ss,hp,hs,ap,ass,b0,b1=res.x[8*i:8*i+8]
        e0=err[8*i:8*i+8]
        tp=q['Tp0']+sp; ts=q['Ts0']+ss
        sep=((ts-tp)%P_FOLD)
        rows.append(dict(band=band,season=q['season'],t_start=float(q['t'].min()),t_end=float(q['t'].max()),
                         n=q['n'],jitter=q['jitter'],Tp=float(tp),Ts=float(ts),
                         e_Tp=float(e0[0]),e_Ts=float(e0[1]),sep=float(sep),e_sep=float(np.hypot(e0[0],e0[1])),
                         fwhm_p_h=float(2*hp*24),fwhm_s_h=float(2*hs*24),
                         e_fwhm_p_h=float(2*e0[2]*24),e_fwhm_s_h=float(2*e0[3]*24),
                         depth_p_mag=float(ap),depth_s_mag=float(ass),e_depth_p_mag=float(e0[4]),e_depth_s_mag=float(e0[5]),
                         b0=float(b0),b1=float(b1),e_b0=float(e0[6]),e_b1=float(e0[7]),
                         chi2_lin=float(np.sum(((pred(res.x,q,8*i)-q['mag'])/q['err'])**2)),npar=8))
        phases[q['season']]=(q['t'],pred(res.x,q,8*i))
    return pd.DataFrame(rows),res,phases


def main():
    out=load(); allrows=[]
    for band in ['g','V']:
        b=out[band]
        df,res,ph=fit_band(b,band)
        allrows.append(df)
        df.to_csv(TEAM/f'asassn_{band}_season_own.csv',index=False)
        print('\n',df[['band','season','n','Tp','Ts','sep','fwhm_p_h','fwhm_s_h','depth_p_mag','e_depth_p_mag','depth_s_mag','e_depth_s_mag']].to_string(index=False),flush=True)
    pd.concat(allrows).to_csv(TEAM/'asassn_season_own.csv',index=False)

if __name__=='__main__': main()
