"""Gaia DR4 epoch photometry for TIC 349202681: G per observing year.

Times/centres: the quadratic continuation of the four own TESS primary centres
and separations, exact to ~0.03 d against the previously computed phases.
Widths: linear extrapolation of the own fixed-p=4 TESS FWHM trends.  Only
depth amplitudes and a baseline are fitted per season; sparse Gaia visits
cannot determine a new width or centre per season.
"""
from __future__ import annotations
import sys, json
from pathlib import Path
import numpy as np, pandas as pd

TEAM=Path(__file__).resolve().parent; ROOT=TEAM/'cache'/'why_349202681'
LN2=np.log(2.0); P=9.040788
# quadratic continuation from own TESS p=4 primary/secondary centres
tt=pd.read_csv(TEAM/'tess_sector_own_p4.csv')
tp=tt[tt.kind=='SAP_FLUX']
CP=np.polyfit(np.array([0,82,163,243]),tp.Tp.values,2)
Tp=np.array(tp.Tp.values); D=np.array(tp.sep.values); CD=np.polyfit(Tp,D,2)
# linear width trends (days FWHM)
CWp=np.polyfit(Tp,tp.fwhm_p_h.values/24,1); CWs=np.polyfit(Tp,tp.fwhm_s_h.values/24,1)


def phases(t):
    n=(t-CP[2])/CP[1]
    for _ in range(8):
        n-=(CP[0]*n*n+CP[1]*n+CP[2]-t)/(2*CP[0]*n+CP[1])
    ni=np.round(n).astype(int); tpr=CP[0]*ni*ni+CP[1]*ni+CP[2]
    tsr=tpr+np.polyval(CD,tpr)
    def wr(x): return ((x+P/2)%P)-P/2
    return wr(t-tpr), wr(t-tsr), tpr


def prof(x,h):
    return np.exp(-LN2*np.minimum(np.abs(x/h)**4,700.0))


def get_band(b):
    if b=='G': tcol,mcol,fcol,ecol='g_obs_time','g_mag','g_flux','g_flux_error'; fecol='g_flux_over_error'
    elif b=='BP': tcol,mcol,fcol,ecol='bp_obs_time','bp_mag','bp_flux','bp_flux_error'; fecol='bp_flux_over_error'
    else: tcol,mcol,fcol,ecol='rp_obs_time','rp_mag','rp_flux','rp_flux_error'; fecol='rp_flux_over_error'
    d=pd.read_csv(ROOT/'gaia_epoch_phot_349202681.csv')
    m=d[tcol].notna()&d[mcol].notna()
    t=d[tcol].values[m]-1802.5; mag=d[mcol].values[m].astype(float); f=d[fcol].values[m].astype(float)
    ferr=d[ecol].values[m].astype(float); foe=d[fecol].values[m].astype(float)
    sig=1.0857362047581294/np.maximum(foe,1e-6)
    return t,mag,sig,f,ferr


def fit_year(t,mag,sig,yr):
    xp,xs,_=phases(t)
    hp=np.polyval(CWp,t); hs=np.polyval(CWs,t)
    # avoid negative widths, floor at 0.1 day
    hp=np.maximum(hp,0.1); hs=np.maximum(hs,0.1)
    Ap=prof(xp,hp); As=prof(xs,hs)
    # parameters: baseline, then amplitudes only where profile has support
    cols=[np.ones(len(t))]; names=['baseline']
    if (np.abs(xp)<0.6).sum()>=1: cols.append(Ap); names.append('depth_p_mag')
    if (np.abs(xs)<0.6).sum()>=1: cols.append(As); names.append('depth_s_mag')
    H=np.array(cols).T
    w=1/np.maximum(sig,0.001)**2
    A=H.T@(H*w[:,None]); rhs=H.T@(mag*w)
    coef=np.linalg.solve(A,rhs); c2=np.linalg.inv(A)
    # scale errors by residual scatter if larger than formal
    r=mag-H@coef; dof=max(1,len(t)-len(coef)); s2=np.sum((r/np.maximum(sig,0.001))**2)/dof
    scale=max(1.0,s2)
    err=np.sqrt(np.diag(c2)*scale)
    return dict(year=yr,n=len(t),t_start=float(t.min()),t_end=float(t.max()),
                n_p=int((np.abs(xp)<0.25).sum()),n_s=int((np.abs(xs)<0.25).sum()),
                **{n:float(c) for n,c in zip(names,coef)},
                **{('e_'+n):float(c) for n,c in zip(names,err)},
                rms=float(np.std(r)), chi2red=float(s2))


def main():
    out=[]
    for band in ['G','BP','RP']:
        t,mag,sig,f,fe=get_band(band)
        # calendar year, with BTJD=0 at 2014-12-30
        yr=2015+np.floor(t/365.25).astype(int)
        for y in sorted(set(yr)):
            m=yr==y
            try:
                o=fit_year(t[m],mag[m],sig[m],int(y)); o['band']=band; out.append(o)
                print(o)
            except Exception as e: print('fail',band,y,repr(e))
    df=pd.DataFrame(out); df.to_csv(TEAM/'gaia_epoch_season_own.csv',index=False)
    print(df.to_string(index=False))

if __name__=='__main__': main()
