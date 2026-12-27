"""2027 forecast from the full empirical physical fit (linear omega and i rates).
The signed cos(i) extrapolation is used: the fitted c-dot crosses zero in 2026;
this is an extrapolation, so the report also compares the no-crossing clipped
variant and the N-body fit.
"""
from __future__ import annotations
import sys,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import brentq
from astropy.time import Time
TEAM=Path(__file__).resolve().parent; sys.path.insert(0,str(TEAM))
import why_fit_physical as ff, why_model as pm

x=np.load(TEAM/'fit_tess_physical_x.npy')
P,e,om,omdot,c,cdot,R1a,R2a,J,Mref,alpha=x[:11]
tref=ff.TREF

def state(t):
    tyr=(t-tref)/365.25
    return np.deg2rad(om+omdot*tyr), c+cdot*tyr

def u_of_t(t):
    omt,ct=state(t); tyr=(t-tref)/365.25
    # scalar orbital fields
    M=Mref+2*np.pi/P*(t-tref); E=pm.kepler_E(np.array([M]),e)[0]
    f=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return omt+f,ct

def events_between(t0,t1):
    ts=np.arange(t0,t1+1,1.0)
    co=np.array([np.cos(u_of_t(t)[0]) for t in ts]); ev=[]
    for i in range(len(ts)-1):
        if co[i]==0 or co[i]*co[i+1]<0:
            t=brentq(lambda tt: np.cos(u_of_t(tt)[0]),ts[i],ts[i+1])
            u,_=u_of_t(t); ev.append((t,'p' if np.sin(u)>0 else 's'))
    return ev

def shape_at(t,kind,DEL=0.001):
    # local grid: +/- 0.8 d, 48000 points is overkill; use 0.001 d
    g=np.arange(t-0.8,t+0.8,DEL)
    omg,cg=state(g)
    dp,ds=pm.depths(g,P,e,omg,cg,Mref,tref,R1a,R2a,J,ff.U_LD,0.0)
    y=(dp if kind=='p' else ds)*alpha
    mx=float(y.max()); half=mx/2
    # contiguous around nearest peak
    im=np.argmin(np.abs(g-t)); # shift to local max inside +-0.3
    loc=np.where(np.abs(g-t)<.45)[0]; im=loc[np.argmax(y[loc])]
    i0=im
    while i0>0 and y[i0]>half: i0-=1
    i1=im
    while i1<len(y)-1 and y[i1]>half: i1+=1
    # linear crossings around im
    def cross(i,j): return g[i]+(g[j]-g[i])*(half-y[i])/(y[j]-y[i])
    left=cross(i0,i0+1) if y[i0]<=half else g[i0]
    right=cross(i1,i1-1) if y[i1]<=half else g[i1]
    return float(g[im]),float(mx),float((right-left)*24),float(left),float(right)

def iso(t):
    return Time(2457000+t,format='jd',scale='tdb').utc.isot[:19].replace('T',' ')

def main():
    t0=Time('2027-01-01T00:00:00',scale='utc').jd-2457000
    t1=Time('2028-01-01T00:00:00',scale='utc').jd-2457000
    ev=events_between(t0,t1)
    rows=[]; details=[]
    for t,kind in ev:
        tc,mx,fw,left,right=shape_at(t,kind)
        _,ct=state(tc)
        rows.append(dict(type=kind,btjd=t,utc=iso(t),i_deg=np.degrees(np.arccos(ct)),omega_deg=np.degrees(state(tc)[0]),
                         depth_frac=float(mx),fwhm_h=fw,t_start=left,t_end=right))
    # match each primary with following secondary
    pairs=[]; current_p=None
    for r in rows:
        if r['type']=='p':
            current_p=r
        elif current_p is not None and r['btjd']>current_p['btjd'] and r['btjd']-current_p['btjd']<P*0.8:
            pairs.append(dict(primary_utc=current_p['utc'],primary_btjd=current_p['btjd'],secondary_utc=r['utc'],secondary_btjd=r['btjd'],
                              separation_h=(r['btjd']-current_p['btjd'])*24,
                              fwhm_p_h=current_p['fwhm_h'],depth_p_frac=current_p['depth_frac'],
                              fwhm_s_h=r['fwhm_h'],depth_s_frac=r['depth_frac'],i_deg=current_p['i_deg'],omega_deg=current_p['omega_deg']))
            current_p=None
    pd.DataFrame(rows).to_csv(TEAM/'forecast_2027_events.csv',index=False)
    pd.DataFrame(pairs).to_csv(TEAM/'forecast_2027_pairs.csv',index=False)
    print('events',len(rows),'pairs',len(pairs))
    print(pd.DataFrame(pairs).head(12).to_string(index=False))
    print(pd.DataFrame(pairs).tail(5).to_string(index=False))
    print('range i',min(r['i_deg'] for r in rows),max(r['i_deg'] for r in rows))
    print('range fwhm p',min(r['fwhm_h'] for r in rows if r['type']=='p'),max(r['fwhm_h'] for r in rows if r['type']=='p'))
    print('range fwhm s',min(r['fwhm_h'] for r in rows if r['type']=='s'),max(r['fwhm_h'] for r in rows if r['type']=='s'))
    print('separation range',min(p['separation_h'] for p in pairs),max(p['separation_h'] for p in pairs))
    print('depths range p',min(p['depth_p_frac'] for p in pairs),max(p['depth_p_frac'] for p in pairs),'s',min(p['depth_s_frac'] for p in pairs),max(p['depth_s_frac'] for p in pairs))
    print('first',rows[0]); print('last',rows[-1])
if __name__=='__main__': main()
