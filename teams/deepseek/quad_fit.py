"""Fit the Gaia outer-orbit timing model to our own measured eclipse times."""
from __future__ import annotations
import pathlib, json, math
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.stats import chi2

TEAM=pathlib.Path(__file__).resolve().parent
MEAS=TEAM/"quad_measurements"/"sector_times.csv"
GAIA={
 459959916:dict(P=209.31222,P_err=0.87455,e=0.20077,e_err=0.08712,
                tperi=972.81515,tperi_err=14.69837,omega=102.97644),
 95928255:dict(P=261.91487,P_err=0.81754,e=0.48506,e_err=0.07234,
               tperi=933.62939,tperi_err=4.44040,omega=32.48735),
}
TCB_TO_TDB_S=-20.0  # t_TDB = t_TCB - 20 s (rule says TCB ~20 s ahead)

def orbit_terms(t,P,e,tperi,omega_deg):
    omega=math.radians(omega_deg)
    M=2*np.pi*(t-tperi)/P
    E=M.copy()
    for _ in range(30):
        dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E)); E-=dE
        if np.max(np.abs(dE))<1e-12: break
    v=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2))
    G=(1-e*e)*np.sin(v+omega)/(1+e*np.cos(v))+e*np.sin(omega)
    Mgrav=v-M+e*np.sin(v)  # rule's M=v-l+e sin v
    return G,Mgrav

def fit_pair(q,pair,gaia,tperi_shift_s=TCB_TO_TDB_S,allow_orbit=False,boundsP=2,boundst=2):
    """Fit one pair; kinds present each get intercept; shared period."""
    q=q[q.pair==pair].sort_values(['kind','sector'])
    kinds=sorted(q.kind.unique())
    y=q.time_btjd.to_numpy(float)
    tic=int(q.tic.iloc[0])
    refined=json.load(open(TEAM/"cache"/"quad_periods_iter2.json"))
    Papprox=float(refined[str(tic)][0 if pair=='A' else 1])
    # Recompute integer cycle numbers from the physical measured times with
    # one consistent reference per kind.  This removes rounding at sector
    # edges where the eclipse happened to lie near integer phase.
    n=np.zeros(len(y),float)
    for kk in kinds:
        mk=(q.kind==kk).to_numpy()
        ref=y[mk][np.argmin(q.loc[mk,'sector'].to_numpy())]
        n[mk]=np.rint((y[mk]-ref)/Papprox)
    q=q.copy(); q['cycle_rel']=n.astype(int)
    print('debug cycles',pair,kinds,list(zip(q.kind,q.sector,n.astype(int))))
    sig=q.time_err_s.to_numpy(float)/86400.0
    P0=gaia['P']; e=gaia['e']; tperi0=gaia['tperi']+tperi_shift_s/86400.0
    om=gaia['omega']; Pe=gaia['P_err']; te=gaia['tperi_err']
    def design(Pout,tperi):
        G,M=orbit_terms(y,Pout,e,tperi,om)
        cols=[(q.kind==k).to_numpy(float) for k in kinds]
        cols += [n,G,M]
        return np.column_stack(cols),G,M
    def linfit(Pout,tperi):
        X,G,M=design(Pout,tperi)
        sw=1/sig
        coef=np.linalg.lstsq(X*sw[:,None],y*sw,rcond=None)[0]
        r=(y-X@coef)/sig
        return coef,r,G,M
    # start from Gaia fixed
    coef,r,G,M=linfit(P0,tperi0)
    # constrained d>=0 on fixed orbit: if negative refit nonnegative linear
    # use scipy lsq_linear? simple bound via least_squares on coefficients
    if coef[-1]<0:
        def res_lin(c): return (y-design(P0,tperi0)[0]@c)/sig
        lo=[-np.inf]*(len(coef)-1)+[0.0]
        hi=[np.inf]*len(coef)
        c0=coef.copy(); c0[-1]=max(0.0,c0[-1])
        rr=least_squares(res_lin,c0,bounds=(lo,hi),max_nfev=1000)
        coef=rr.x; r=res_lin(coef)
    chi_gaia=float(np.sum(r*r))
    # steady clock: no G,M terms (same intercepts+slope)
    Xs=np.column_stack([(q.kind==k).to_numpy(float) for k in kinds]+[n])
    cs=np.linalg.lstsq(Xs/sig[:,None],y/sig,rcond=None)[0]
    rs=(y-Xs@cs)/sig; chi_steady=float(np.sum(rs*rs))
    # fit orbit P,tperi within priors (Penalty: Gaussian prior inside residual)
    if allow_orbit:
        def unpack(p): return p[0],p[1]
        def res_nl(par):
            Pout,tperi=par
            X,G,M=design(Pout,tperi)
            # solve linear coefficients incl d positive via inner bounded
            def rl(c): return np.r_[(y-X@c)/sig, 0.0,0.0]  # placeholder
            # use linear solve unconstrained then enforce d>=0 by clip/refit
            c=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None)[0]
            if c[-1]<0:
                # project last coeff to0
                Xr=X[:,:-1]; c=np.r_[np.linalg.lstsq(Xr/sig[:,None],y/sig,rcond=None)[0],0.0]
            return np.r_[(y-X@c)/sig,(Pout-P0)/Pe,(tperi-tperi0)/te]
        lb=[P0-boundsP*Pe,tperi0-boundst*te]; ub=[P0+boundsP*Pe,tperi0+boundst*te]
        rr=least_squares(res_nl,[P0,tperi0],bounds=(lb,ub),max_nfev=300)
        Pout,tperi=rr.x; X,G,M=design(Pout,tperi)
        c=np.linalg.lstsq(X/sig[:,None],y/sig,rcond=None)[0]
        if c[-1]<0:
            Xr=X[:,:-1]; c=np.r_[np.linalg.lstsq(Xr/sig[:,None],y/sig,rcond=None)[0],0.0]
        r=(y-X@c)/sig; chi_nl=float(np.sum(r[:len(y)]**2))
        # chi with prior included =chi_nl+prior terms squared
        coef=c; chi_gaia=chi_nl
        Puse,tperuse=Pout,tperi
    else:
        Puse,tperuse=P0,tperi0; chi_nl=np.nan
    coef_final=coef
    # names of linear coefs
    names=[f'T_{k}' for k in kinds]+['period','s_G','d_M']
    rss=float(np.sum((y-design(Puse,tperuse)[0]@coef_final)**2))
    return dict(pair=pair,kinds=kinds,n=len(y),
                params=dict(zip(names,coef_final.tolist())),
                P_out=Puse,t_peri=tperuse,
                chi2=float(np.sum(((y-design(Puse,tperuse)[0]@coef_final)/sig)**2)),
                chi2_steady=chi_steady,chi2_fixed=float(np.sum(r*r)) if False else None,
                sigma_model_wo_G=chi_gaia-chi_steady,
                resid_s=(y-design(Puse,tperuse)[0]@coef_final)*86400,
                sig_s=sig*86400, y=y, model=(design(Puse,tperuse)[0]@coef_final),
                X=design(Puse,tperuse)[0], sigma=sig, names=names)

if __name__=="__main__":
    q=pd.read_csv(MEAS)
    for tic in [459959916,95928255]:
        print('\n======== TIC',tic)
        for pair in sorted(q[q.tic==tic].pair.unique()):
            print('\nPAIR',pair)
            for allow in [False,True]:
                r=fit_pair(q[q.tic==tic],pair,GAIA[tic],allow_orbit=allow)
                print('allow',allow,'params',{k:round(v,6) for k,v in r['params'].items()},'Pout',r['P_out'],'tperi',r['t_peri'],'chi2',round(r['chi2'],2),'steady',round(r['chi2_steady'],2),'dchi',round(r['chi2_steady']-r['chi2'],2))
            print('resid_s',np.round(r['resid_s'],1),'sig_s',np.round(r['sig_s'],1))
            # print design contributions G,M and coefficients
            coef=r['params']; print('s_A amplitude days',coef.get('s_G'),'seconds',coef.get('s_G',0)*86400,'d seconds',coef.get('d_M',0)*86400)
