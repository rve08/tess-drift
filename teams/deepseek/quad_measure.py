"""Measure per-sector primary/secondary eclipse times of both pairs with a joint Fourier model.

Each TESS sector is fit as baseline (quadratic per orbit segment) + Fourier
series in P_A and P_B.  The fitted periodic waveforms separate the two
overlapping systems.  The phase centre of each primary/secondary eclipse is
obtained from the reconstructed waveform; its uncertainty is propagated from
the least-squares covariance by 600 Monte-Carlo coefficient draws.
"""
from __future__ import annotations
import json, pathlib
import numpy as np
import pandas as pd
from scipy.interpolate import CubicSpline
from quad_fourier_dev import load_choice, design, fit_one, PERIODS

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"quad_laps"
OUT=TEAM/"quad_measurements"
SETTINGS={
  (459959916,'SPOC',98):(40,60),
  (459959916,'TESS-SPOC',32):(30,50),
  (459959916,'QLP',5):(20,40),
  (95928255,'QLP',8):(20,30),
  (95928255,'QLP',35):(40,40),
  (95928255,'QLP',61):(80,60),
  (95928255,'QLP',88):(80,60),
}
CHOOSE={
 459959916:{5:("QLP",5),32:("TESS-SPOC",32),98:("SPOC",98)},
 95928255:{8:("QLP",8),35:("QLP",35),61:("QLP",61),88:("QLP",88)},
}

def parabolic_center(arr, j):
    N=len(arr)
    y0,y1,y2=arr[(j-1)%N],arr[j],arr[(j+1)%N]
    den=y0-2*y1+y2
    if den<=0: return j/N, -y1
    delta=0.5*(y0-y2)/den
    delta=float(np.clip(delta,-0.5,0.5))
    center=(j+delta)/N % 1.0
    depth=-(y1-0.25*(y0-y2)*delta)
    return float(center),float(depth)

def pair_candidates(arr, min_depth):
    N=len(arr)
    cand=[]
    for j in range(N):
        if arr[j]<=arr[(j-1)%N] and arr[j]<arr[(j+1)%N] and -arr[j]>min_depth:
            ph,dep=parabolic_center(arr,j)
            cand.append(dict(index=j,phase=ph,depth=dep))
    # merge close candidates <0.04 phase (choose deeper)
    cand.sort(key=lambda c:-c['depth'])
    unique=[]
    for c in cand:
        if all(abs(((c['phase']-q['phase']+0.5)%1)-0.5)>0.04 for q in unique):
            unique.append(c)
    return unique

def mc_centers(arr, j, basis_pair, coefpair, cov_pair, ndraw, rng):
    """Monte Carlo fits of minimum location via local quadratic to waveform."""
    N=len(arr); ph=(np.arange(N)+0.0)/N
    # local sample points +/- 0.05 phase around min using original waveform to fit noise? 
    # We perturb coefficients and evaluate local waveform on 101 points then use argmin+parabola.
    loc_ph=(j/N + np.linspace(-0.04,0.04,161))%1.0
    # local waveform basis
    # basis_pair shape (N, ncoef_pair) from caller
    surf = CubicSpline(np.r_[ph,1.0],np.r_[arr,arr[0]])
    # draw coeff covariance
    try:
        L=np.linalg.cholesky(cov_pair + 1e-30*np.eye(len(coefpair)))
    except np.linalg.LinAlgError:
        w,V=np.linalg.eigh(cov_pair); L=V@np.diag(np.sqrt(np.maximum(w,0)))
    out=[]
    # basis for local_ph specifically for pair evaluated separately later
    return loc_ph, L

def main():
    OUT.mkdir(exist_ok=True)
    m=pd.read_csv(CACHE/"chosen_files.csv")
    rng=np.random.default_rng(20261225)
    rows=[]; diag=[]; waves_out={}
    refined=json.load(open(TEAM/"cache"/"quad_periods_iter2.json"))
    for tic in [459959916,95928255]:
        PA,PB=[float(x) for x in refined[str(tic)]]
        for seq,(prov,pseq) in CHOOSE[tic].items():
            t,y,typ=load_choice(m,tic,prov,pseq)
            rowf=m[(m.tic==tic)&(m.provenance==prov)&(m.seq==seq)].iloc[0]
            KA,KB=SETTINGS[(tic,prov,seq)]
            X,groups=design(t,PA,PB,KA,KB)
            coef,res,rank,sv=np.linalg.lstsq(X,y,rcond=None)
            res=y-X@coef
            sigma2=float(np.sum(res*res)/max(1,len(y)-rank))
            # waveform on fine grid
            Ngrid=4000
            phgrid=np.arange(Ngrid)/Ngrid
            waves={}
            coef_indices={}; cov_sub={}
            # SVD-based coefficient draw covariance
            U,s,Vt=np.linalg.svd(X,full_matrices=False)
            rank=len(s); coef=Vt.T@((U.T@y)/s)
            # covariance = sigma2 * Vt.T diag(1/s^2) Vt
            for name,P,K in [('A',PA,KA),('B',PB,KB)]:
                idx=[]; basisgrid=[]
                for k in range(1,K+1):
                    ic=next(i for i,g in enumerate(groups) if g[0]==name and g[1]==k and g[2]=='c')
                    is_=next(i for i,g in enumerate(groups) if g[0]==name and g[1]==k and g[2]=='s')
                    idx += [ic,is_]
                    basisgrid.append(np.cos(2*np.pi*k*phgrid))
                    basisgrid.append(np.sin(2*np.pi*k*phgrid))
                idx=np.array(idx); B=np.column_stack(basisgrid)
                arr=B@coef[idx]
                waves[name]=arr
                coef_indices[name]=idx
                # covariance of pair coeffs from Vt
                Vsub=Vt[:,idx]  # rank x ncoef
                cov=sigma2*(Vsub.T@((Vsub)/s[:,None]**2)) if False else None
                # compute via solve: column scaling Vt[:,idx]/s -> (rank x ncoef)
                M=(Vt[:,idx]/s[:,None])
                cov=M.T@M*sigma2
                cov_sub[name]=cov
            # diagnostics
            diag.append(dict(tic=tic,sector=seq,provenance=prov,flux_type=typ,N=len(t),
                             KA=KA,KB=KB,rank=int(rank),resid_rms=float(res.std()),
                             sigma2=sigma2,time_start=float(t.min()),time_end=float(t.max()),
                             time_mid=float(np.median(t))))
            # identify minima for each pair
            for name,P,K in [('A',PA,KA),('B',PB,KB)]:
                arr=waves[name]
                # threshold slightly above noise of reconstructed waveform
                c=coef_indices[name]; cov=cov_sub[name]
                # derive noise level of waveform from covariance diagonal over phase grid?
                # use lower of depth thresholds; detect up to two significant minima
                cand=pair_candidates(arr,min_depth=0.006 if tic==459959916 else 0.012)
                # Exclude tiny noise bumps for B star2: keep local maxima? Print candidates in diagnostics
                # primary = deepest; secondary = strongest at separation >0.1
                if len(cand)==0:
                    print('NO CAND',tic,seq,name); continue
                primary=cand[0]
                second=None
                for q in cand[1:]:
                    if abs(((q['phase']-primary['phase']+0.5)%1)-0.5)>0.1:
                        second=q; break
                # significant secondary threshold
                use=[('p',primary)]
                if second is not None and second['depth']>0.015: use.append(('s',second))
                # For star1 A secondary depths .013 in qlp5 just below .015; force if two candidates strong
                if second is not None and tic==459959916 and second['depth']>0.008: use.append(('s',second))
                # if duplicated p? fix
                use=[u for iu,u in enumerate(use) if u[0] not in [v[0] for v in use[:iu]]]
                for kind,candx in use:
                    j=candx['index']; phi0=candx['phase']
                    # basis for this pair on local phase grid
                    loc_ph=(phi0+np.linspace(-0.03,0.03,121))%1.0
                    # coefficient covariance sampling
                    w_e,V_e=np.linalg.eigh(cov); w_e=np.maximum(w_e,0)
                    L=V_e@np.diag(np.sqrt(w_e))
                    # pair coefficient perturbations
                    ndraw=600
                    # evaluate waveform from coefficient draws efficiently
                    # basis pair at loc_ph: compute via coefficient indices/frequencies
                    Bl=np.zeros((len(loc_ph),len(c)))
                    for kk,k in enumerate(range(1,K+1)):
                        Bl[:,2*(k-1)]=np.cos(2*np.pi*k*loc_ph)
                        Bl[:,2*(k-1)+1]=np.sin(2*np.pi*k*loc_ph)
                    cdraw=coef[c][None,:]+rng.standard_normal((ndraw,len(c)))@L.T
                    vals=cdraw@Bl.T
                    imins=np.argmin(vals,axis=1)
                    centers=[]
                    for ix in range(ndraw):
                        jj=int(imins[ix])
                        # parabola at jj using same array
                        if jj==0 or jj==len(loc_ph)-1:
                            centers.append(loc_ph[jj]); continue
                        ylo,y0,yhi=vals[ix,jj-1],vals[ix,jj],vals[ix,jj+1]
                        den=ylo-2*y0+yhi
                        dd=0.5*(ylo-yhi)/den if den>0 else 0
                        dd=float(np.clip(dd,-.5,.5))
                        step=(loc_ph[1]-loc_ph[0])
                        centers.append(phi0+((jj+dd)-60)*step)
                    centers=np.array(centers)%1.0
                    # circular std around phi0
                    diff=((centers-phi0+0.5)%1.0)-0.5
                    perr=float(np.std(diff,ddof=1))
                    tmid=float(np.median(t))
                    ncyc=int(round(tmid/P-phi0))
                    t_obs=P*(ncyc+phi0)
                    rows.append(dict(tic=tic,pair=name,kind=kind,sector=seq,
                        provenance=prov,flux_type=typ,exptime=float(rowf.exptime),
                        npoints=len(t),phase=float(phi0),phase_err=float(perr),
                        depth=float(candx['depth']),cycle=int(ncyc),
                        time_btjd=float(t_obs),time_err_s=float(perr*P*86400),
                        resid_rms=float(res.std()),
                        note=''))
                    print('MEAS',tic,seq,name,kind,'phase',round(phi0,5),'+-',round(perr,5),
                          'depth',round(candx['depth'],4),'t',round(t_obs,4),
                          'err_s',round(perr*P*86400,1))
            # save wave arrays for plots
            for nm,a in waves.items(): waves_out[f'{tic}_{seq}_{nm}']=a
    pd.DataFrame(rows).to_csv(OUT/"sector_times.csv",index=False,float_format="%.10g")
    pd.DataFrame(diag).to_csv(OUT/"fit_diagnostics.csv",index=False,float_format="%.10g")
    np.savez_compressed(OUT/"waveforms.npz",**waves_out)
    print("WROTE",len(rows),"measurements")

if __name__=="__main__":
    main()
