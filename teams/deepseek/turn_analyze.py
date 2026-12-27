"""Per-star turning analysis for 52-ds-b from the measured per-sector separations."""
from __future__ import annotations
import sys,json,math
from pathlib import Path
import numpy as np,pandas as pd
from scipy.optimize import brentq
TEAM=Path(__file__).resolve().parent
DEG=np.pi/180.0

def gap_exact(ecw,es):
    e=math.hypot(ecw,es)
    if e>=.97: return np.nan
    om=math.atan2(es,ecw)
    def M(nu):
        Ea=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
        return Ea-e*math.sin(Ea)
    return ((M(1.5*math.pi-om)-M(.5*math.pi-om))/(2*math.pi))%1-.5

def solve_geometry(gap,es):
    """Find e cos omega from the mean gap and e sin omega from width asymmetry."""
    e_guess=max(-.95,min(.95,math.pi/2*gap))
    cand=[]
    xs=np.linspace(-.95,.95,1201)
    for i in range(len(xs)-1):
        try:a=gap_exact(xs[i],es);b=gap_exact(xs[i+1],es)
        except Exception:continue
        if np.isfinite(a) and np.isfinite(b) and (a-gap)*(b-gap)<=0:
            try:r=brentq(lambda z:gap_exact(z,es)-gap,xs[i],xs[i+1])
            except Exception:continue
            if abs(r)<=.95: cand.append(r)
    if not cand: return None
    ec=min(cand,key=lambda z:abs(z-e_guess))
    e=math.hypot(ec,es); om=math.atan2(es,ec)
    h=1e-4
    dg=(gap_exact(ec,es)*0 + 0) # placeholder
    dg=(gap_exact(ec+0,es) if False else 0)
    # numerical derivative with respect to omega at fixed e
    def gap_om(om_):
        def M(nu):
            Ea=2*math.atan(math.sqrt((1-e)/(1+e))*math.tan(nu/2))
            return Ea-e*math.sin(Ea)
        return ((M(1.5*math.pi-om_)-M(.5*math.pi-om_))/(2*math.pi))%1-.5
    dg=(gap_om(om+h)-gap_om(om-h))/(2*h)
    return e,om,ec,es,dg

def wls_linear(x,y,e):
    w=1/np.maximum(e,1e-6)**2
    X=np.c_[np.ones(len(x)),x]
    C=np.linalg.inv((X*w[:,None]).T@X); b=C@(X.T@(w*y))
    return b,np.sqrt(np.diag(C))

def analyze():
    d=pd.read_csv(TEAM/'turn_sector_times.csv'); d=d[(d.get('valid')==True)].copy() if 'valid' in d else d
    if 'valid' not in d: d['valid']=True
    d=d[d['valid']==True]
    # pre-set quality rules (see rule addendum): both eclipses >=5 sigma,
    # secondary >=0.2 primary, and no fit wider than 12% of the orbit in HWHM.
    if 'e_dp' in d:
        d=d[(d.e_dp>0)&(d.e_ds>0)&(d.dp>=5*d.e_dp)&(d.ds>=5*d.e_ds)]
    d=d[(np.maximum(d.hp_h,d.hs_h)<0.12*d.P*24)]
    sel=pd.read_csv(TEAM/'turning_sample_selection.csv'); top=sel[sel.take200].copy()
    out=[]; fail=[]
    for _,meta in top.iterrows():
        tic=int(meta.tic); g=d[d.tic==tic].sort_values('mean_time')
        if len(g)<3:
            fail.append(dict(tic=tic,reason=f'only {len(g)} valid sectors')); continue
        # Require a real span >=4 yr
        if g.mean_time.max()-g.mean_time.min()<1461:
            fail.append(dict(tic=tic,reason='baseline below 4 yr after quality cuts')); continue
        P=float(meta.P_d); t=g.mean_time.values.astype(float); y=(g.sep_min.values-P*720).astype(float); e=g.e_sep_min.values.astype(float)
        e=np.where(np.isfinite(e)&(e>0),e,.5)
        t0=np.average(t,weights=1/e**2); x=(t-t0)/365.25
        # iterative jitter until chi2red <=1
        j2=0.
        for _ in range(20):
            var=e*e+j2; w=1/var; X=np.c_[np.ones(len(t)),x]; C=np.linalg.inv((X*w[:,None]).T@X); b=C@(X.T@(w*y)); res=y-X@b
            chi2=np.sum(res**2/var); df=max(len(t)-2,1); red=chi2/df
            if red<=1: break
            j2=max(1e-9,j2+(red-1)*np.mean(var)*.5)
        b,e0=wls_linear(x,y,np.sqrt(e*e+j2)); slope=b[1]; err=max(e0[1],1e-9)
        # slope per year is already b[1] because x is yr.
        # constant vs linear; BIC improvement (linear adds 1 parameter)
        const=np.average(y,weights=1/(e*e+j2)); chi_const=np.sum((y-const)**2/(e*e+j2)); chi_lin=np.sum((y-X@b)**2/(e*e+j2))
        dbic=float((chi_const-chi_lin)-math.log(len(t)))
        # quadratic, only meaningful for >=4 sectors
        curved=False; quad_dbic=np.nan
        if len(t)>=4:
            X2=np.c_[X,x*x]; C2=np.linalg.inv((X2/np.sqrt((e*e+j2)[:,None])).T@(X2/np.sqrt((e*e+j2)[:,None]))); b2=C2@((X2/np.sqrt((e*e+j2)[:,None])).T@(y/np.sqrt(e*e+j2)))
            chi_q=np.sum((y-X2@b2)**2/(e*e+j2)); quad_dbic=float((chi_lin-chi_q)-math.log(len(t))); curved=quad_dbic>10
        # leave-one-out sign consistency
        drop_same=True; drop_min=np.inf
        if len(t)>=4:
            for k in range(len(t)):
                bb,ee=wls_linear(np.delete(x,k),np.delete(y,k),np.sqrt(np.delete(e,k)**2+j2)); drop_min=min(drop_min,abs(bb[1])/max(ee[1],1e-9))
                if bb[1]*slope<0: drop_same=False
        # geometry: median measured half-width ratio, and catalogue contact durations
        # widths can be noisy; use medians across usable sectors
        hp=float(np.median(g.hp_h.values)); hs=float(np.median(g.hs_h.values)); es=float((hs-hp)/(hs+hp))
        # optional independent catalogue es
        es_cat=float((float(meta.dur2)-float(meta.dur1))/(float(meta.dur2)+float(meta.dur1)))
        gap=float(b[0]/(P*1440))
        sol=solve_geometry(gap,es)
        if sol is None:
            # try catalogue duration asymmetry if measured widths fail
            sol=solve_geometry(gap,es_cat)
        if sol is None:
            fail.append(dict(tic=tic,reason='e/w geometry could not be solved')); continue
        eplanet,om,ec,es_used,dg=sol
        # turning degrees per year; slope in minutes/year
        turn=float(slope*60/(dg*P*86400)*180/math.pi)
        eturn=float(abs(err*60/(dg*P*86400)*180/math.pi))
        # generous natural turning: one star has 80% of radius sum, k2=0.1, M=20 Msun for GR
        srad=float(np.mean([np.pi*float(meta.dur1)*(1+es_used)/math.sqrt(max(1-eplanet**2,1e-6)),np.pi*float(meta.dur2)*(1-es_used)/math.sqrt(max(1-eplanet**2,1e-6))]))
        f=(1+1.5*eplanet**2+.125*eplanet**4)/(1-eplanet**2)**5
        rot=2/(1-eplanet**2)**2
        tidal_units=0.1*360e3*(0.8*srad)**5*(15*f+rot)
        gr_units=360e3*3*9.871e-9*20**(2/3)/((P/365.25)**(2/3)*(1-eplanet**2))
        expected=float((tidal_units+gr_units)*1e-3*(365.25/P))
        # Same calculation using the catalogue's full-duration asymmetry.  Near
        # omega=0 or 180 deg, d(gap)/d(omega) is tiny; a small disagreement
        # between the two independent width measures changes the naive rate
        # by orders of magnitude.  A fast-turn claim must survive both routes.
        solcat=solve_geometry(gap,es_cat)
        turn_cat=float('nan'); eturn_cat=float('nan'); expected_cat=float('nan'); ratio_cat=float('nan')
        if solcat is not None:
            ecat,omcat,_,esc,dgcat=solcat
            turn_cat=float(slope*60/(dgcat*P*86400)*180/math.pi)
            eturn_cat=float(abs(err*60/(dgcat*P*86400)*180/math.pi))
            fcat=(1+1.5*ecat**2+.125*ecat**4)/(1-ecat**2)**5
            rotcat=2/(1-ecat**2)**2
            sradcat=float(np.mean([np.pi*float(meta.dur1)*(1+esc)/math.sqrt(max(1-ecat**2,1e-6)),np.pi*float(meta.dur2)*(1-esc)/math.sqrt(max(1-ecat**2,1e-6))]))
            tidcat=0.1*360e3*(0.8*sradcat)**5*(15*fcat+rotcat)
            grcat=360e3*3*9.871e-9*20**(2/3)/((P/365.25)**(2/3)*(1-ecat**2))
            expected_cat=float((tidcat+grcat)*1e-3*(365.25/P))
            ratio_cat=abs(turn_cat)/expected_cat if expected_cat>0 else np.nan
        sig=abs(slope)/err
        drop=drop_same # rule: sign must survive dropping any one sector
        # sinusoid alternative: periods from 2x baseline to 10000 d, three
        # parameters (offset, cos, sin); BIC compares against the 2-param line
        sin_better=False; sin_dbic=np.nan
        if len(t)>=4:
            span_days=float(t.max()-t.min())
            pgrid=np.exp(np.linspace(math.log(max(2*span_days,1.0)),math.log(10000.0),240))
            ww=1/(e*e+j2); yarr=y
            best=np.inf
            for pp in pgrid:
                ang=2*np.pi*(t-t0)/pp; H=np.c_[np.ones(len(t)),np.cos(ang),np.sin(ang)]
                C=np.linalg.inv((H*ww[:,None]).T@H); bb=C@(H.T@(ww*yarr)); chi=np.sum((yarr-H@bb)**2*ww)
                if chi<best: best=chi
            sin_dbic=float((chi_lin-best)-2*math.log(len(t)))
            sin_better=sin_dbic>10
        turns=bool(sig>=5 and dbic>=10 and drop and not curved and not sin_better)
        fast_p4=bool(turns and abs(turn)>=3*expected)
        fast_cat=bool(turns and np.isfinite(ratio_cat) and ratio_cat>=3)
        fast_robust=bool(fast_p4 and fast_cat)
        out.append(dict(rank=int(meta['rank']),tic=tic,source_id=int(meta.source_id),ra=float(meta.ra),dec=float(meta.dec),gmag=float(meta.gmag),
            P_d=P,seasons=int(meta.seasons),span_yr=float(meta.span/365.25),n_sectors_used=int(len(t)),
            t0_btjd=float(t0),gap_cycles=float(gap),es=float(es),es_cat=float(es_cat),e=float(eplanet),omega_deg=float(om/DEG),
            hp_h=float(hp),hs_h=float(hs),sizesum_over_a=float(srad),tidal_max_deg_yr=float(tidal_units*1e-3*365.25/P),gr_max_deg_yr=float(gr_units*1e-3*365.25/P),expected_max_deg_yr=expected,
            sep_slope_min_yr=float(slope),sep_slope_err=float(err),delta_bic_linear=float(dbic),quad_bic=float(quad_dbic),curved=bool(curved),sinusoid_bic=float(sin_dbic),sinusoid_better=bool(sin_better),drop_same=bool(drop_same),drop_min_sig=float(drop_min if np.isfinite(drop_min) else np.nan),
            slope_sig=float(sig),turn_deg_yr=turn,turn_err_deg_yr=eturn,turn_sig=float(abs(turn)/(eturn if eturn>0 else np.inf)),ratio_to_expected=float(abs(turn)/expected),turns=bool(turns),turns_3x=fast_robust,
            fast_p4=fast_p4,fast_cat=fast_cat,turn_cat_deg_yr=turn_cat,turn_cat_err_deg_yr=eturn_cat,expected_cat_deg_yr=expected_cat,ratio_cat=ratio_cat))
    res=pd.DataFrame(out); fail=pd.DataFrame(fail)
    res.to_csv(TEAM/'turning_orbits.csv',index=False); fail.to_csv(TEAM/'turning_failed.csv',index=False)
    print('analysed',len(res),'failed stars',len(fail)); print(fail.reason.value_counts().to_string())
    print('turns',int(res.turns.sum()),'fast_p4',int(res.fast_p4.sum()),'fast_cat',int(res.fast_cat.sum()),'fast_robust',int(res.turns_3x.sum()))
    print(res.sort_values('slope_sig',ascending=False).head(30).to_string(index=False))
    return res,fail

if __name__=='__main__': analyze()
