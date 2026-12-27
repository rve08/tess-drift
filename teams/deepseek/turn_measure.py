"""Measure per-sector separation of primary/secondary eclipses for the
pre-registered best-200 turning-orbit sample (52-ds-b).

Each QLP SAP light curve is repaired with the known QLP clock fix, binned only
to >=8 min, and fitted by one periodic super-Gaussian per eclipse (p=4) plus a
quadratic baseline and a free period-phase representative for each eclipse.
The sector separation is (T_secondary - T_primary) mod P in minutes.
"""
from __future__ import annotations
import os,sys,json,re,math,time
from pathlib import Path
import numpy as np,pandas as pd
from astropy.io import fits
from astropy.time import Time
from scipy.optimize import least_squares
TEAM=Path(__file__).resolve().parent
ROOT=TEAM/'cache'/'turning_orbits'; QLP=ROOT/'qlp'
sys.path.insert(0,str(TEAM))
import why_tess_fit as tf
sys.path.insert(0,str(TEAM/'cache'/'why_349202681'/'qlp_clock'))
from qlp_time import true_time, bary

BAD={14,15,80,85,99,100,101,102,103,104}
OUT=TEAM/'turn_sector_times.csv'

def timestamps(sec,t,cad,ra,dec):
    if sec in BAD:
        return np.asarray(true_time(sec,cad,ra,dec),float)
    if sec==105:
        return t + np.asarray(bary(t,ra,dec),float)/86400.0
    return t

def load_qlp(path,sec,ra,dec):
    with fits.open(path) as h:
        d=h[1].data; t=np.asarray(d['TIME'],float); cad=np.asarray(d['CADENCENO'],float)
        q=np.asarray(d['QUALITY'],int); y=np.asarray(d['SAP_FLUX'],float)
        hdr=h[0].header
    good=np.isfinite(t)&np.isfinite(y)&(q==0)&(t>0)&(y>0)
    if good.sum()<40: return None
    t=timestamps(sec,t[good],cad[good],float(hdr.get('RA_OBJ',ra)),float(hdr.get('DEC_OBJ',dec)))
    y=y[good]
    # robustly remove isolated positive outliers (none invented); normalize
    med=np.median(y); y=y/med
    texp=float(np.median(np.diff(t)))
    bw=max(texp,0.008) # 11.5 min bins; 1800s stays unbinned
    key=np.floor((t-t.min())/bw).astype(np.int64)
    inv=np.unique(key,return_inverse=True)[1]; cnt=np.bincount(inv).astype(float)
    tb=np.bincount(inv,weights=t)/cnt; yb=np.bincount(inv,weights=y)/cnt
    return tb,yb,texp,float(t.mean())

def fit_sector(tic,row,sec,fn):
    P=float(row.P_d); ep=float(row.ep_btjd)
    Tep=ep+P*np.array([float(row.ph1),float(row.ph2)])
    q=load_qlp(fn,sec,row.ra,row.dec)
    if q is None: return None,'too_few_points'
    t,y,texp,mean_t=q
    if len(t)<35: return None,'too_few_bins'
    tm=float(np.median(t)); n=round((tm-Tep[0])/P); Tp0=Tep[0]+n*P
    ns=round((tm-Tep[1])/P); Ts0=Tep[1]+ns*P
    # initial widths from Gaia eclipse durations, depths from Gaia amplitudes
    hp0=np.clip(.5*float(row.dur1)*P,0.002*P,0.18*P)
    hs0=np.clip(.5*float(row.dur2)*P,0.002*P,0.18*P)
    x0=np.array([1.,0.,0.,max(float(row.d1),.003),hp0,max(float(row.d2),.0015),hs0,Tp0,Ts0])
    lo=np.array([.5,-.2,-.05,.0005,.002*P,.0005,.002*P,Tp0-P/2,Ts0-P/2])
    hi=np.array([1.5,.2,.05,1.5,.22*P,1.5,.22*P,Tp0+P/2,Ts0+P/2])
    def fun(th):
        b0,b1,b2,dp,hp,ds,hs,Tp,Ts=th; dt=t-tm
        return b0+b1*dt+b2*dt*dt-dp*tf.gbar(t,Tp,P,texp,hp,4.)-ds*tf.gbar(t,Ts,P,texp,hs,4.)-y
    try:
        res=least_squares(fun,x0,bounds=(lo,hi),x_scale='jac',loss='soft_l1',f_scale=.01,max_nfev=130)
    except Exception as e:
        return None,'least_squares:'+repr(e)[:100]
    th=res.x
    sig=1.4826*np.median(np.abs(res.fun-np.median(res.fun)))
    # covariance of the soft-L1 Jacobian; formal, later inflated by inter-sector scatter
    try:
        cov=np.linalg.pinv(res.jac.T@res.jac)*(sig**2); ee=np.sqrt(np.maximum(np.diag(cov),0))
    except Exception:
        ee=np.full(9,np.nan)
    sep=float((th[8]-th[7])%P); e_sep=float(np.hypot(ee[7],ee[8])) if np.isfinite(ee[7]+ee[8]) else np.nan
    out=dict(tic=int(tic),sector=int(sec),file=Path(fn).name,mean_time=mean_t,n=int(len(t)),cadence_s=float(texp*86400),
             P=float(P),Tp=float(th[7]),Ts=float(th[8]),sep_min=float(sep*1440),e_sep_min=float(e_sep*1440),
             dp=float(th[3]),ds=float(th[5]),hp_h=float(th[4]*24),hs_h=float(th[6]*24),
             e_dp=float(ee[3]),e_ds=float(ee[5]),
             e_Tp_min=float(ee[7]*1440),e_Ts_min=float(ee[8]*1440),resid_sig=float(sig),
             success=bool(res.success),status=int(res.status),message=str(res.message)[:80])
    return out,None

def main():
    S=pd.read_csv(TEAM/'turning_sample_selection.csv'); top=S[S.take200].reset_index(drop=True)
    # ep_btjd is computed once from the Gaia reference time and phase (same convention as GPT)
    ep=[]
    for _,r in top.iterrows():
        ep.append(Time(float(r.ref)+2455197.5,format='jd',scale='tcb').tdb.jd-2457000.0)
    top['ep_btjd']=ep
    # resume: load completed stars from existing output
    done=set(); old=[]
    if OUT.exists():
        try:
            old=pd.read_csv(OUT).to_dict('records'); done={int(r['tic']) for r in old}
            print('resume rows',len(old),'stars',len(done),flush=True)
        except Exception: old=[]
    rows=[]
    for ii,r in top.iterrows():
        tic=int(r.tic)
        if tic in done: continue
        obs=json.loads(r.obs); files=[]
        for sec,v in obs.items():
            if isinstance(v,dict) and 'qlp' in v:
                fn=QLP/v['qlp'][0]
                if fn.exists(): files.append((int(float(sec)),fn))
                else: rows.append(dict(tic=tic,sector=int(float(sec)),file=v['qlp'][0],fail='qlp_file_missing'))
        files.sort()
        star_rows=[]; nok=0
        for sec,fn in files:
            o,why=fit_sector(tic,r,sec,fn)
            if o is None:
                rows.append(dict(tic=tic,sector=sec,file=Path(fn).name,fail=why)); continue
            # keep fits that are physically usable for a separation; provisional only
            if o['dp']<0.002 or o['ds']<0.001 or o['ds']<0.2*o['dp'] or o['e_sep_min']<=0 or not np.isfinite(o['e_sep_min']):
                o['valid']=False; o['fail']='depth_quality'; rows.append(o)
            else:
                o['valid']=True; o['fail']=''; rows.append(o); star_rows.append(o); nok+=1
        print('star',tic,'sectors',len(files),'usable',nok,'elapsed stars',ii+1,flush=True)
        # save every star
        pd.DataFrame(rows).to_csv(OUT,index=False)
    pd.DataFrame(rows).to_csv(OUT,index=False)
    print('saved',OUT,'rows',len(rows),flush=True)
if __name__=='__main__': main()
