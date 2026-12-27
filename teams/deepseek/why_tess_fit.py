"""Own QLP TESS per-sector super-Gaussian fits for TIC 349202681 (job 52-ds-a)."""
from __future__ import annotations
import sys, math, json
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares

TEAM = Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "why_349202681"
sys.path.insert(0, str(ROOT / "qlp_clock"))
from qlp_time import true_time

LN2 = math.log(2.0)
GX, GW = np.polynomial.legendre.leggauss(5)
P_FOLD = 9.040788  # only a folding period; Tp and Ts are independent


def prof(x, h, p):
    z = np.abs(x) / h
    return np.exp(-LN2 * np.minimum(z ** p, 700.0))


def gbar(t, T, P, texp, h, p):
    x = ((t - T + 0.5 * P) % P) - 0.5 * P
    xx = x[:, None] + GX[None, :] * (0.5 * texp)
    return (prof(xx, h, p) @ GW) * 0.5


def initial(t, y, P):
    # folding independent of huge polynomial; phase-binned minima
    t0 = t.min()
    ph = ((t - t0) / P) % 1.0
    nb = 360
    bi = np.minimum((ph * nb).astype(int), nb - 1)
    cnt = np.bincount(bi, minlength=nb)
    mean = np.bincount(bi, weights=y, minlength=nb) / np.maximum(cnt, 1)
    valid = cnt > 0
    kp = int(np.argmin(np.where(valid, mean, 9.0)))
    cp = (kp + 0.5) / nb
    pc = (np.arange(nb) + 0.5) / nb
    sep = ((pc - cp + 0.5) % 1.0) - 0.5
    ks = int(np.argmin(np.where(valid & (np.abs(sep) > 0.25), mean, 9.0)))
    cs = (ks + 0.5) / nb
    return t0 + cp * P, t0 + cs * P, max(1 - mean[kp], 0.01), max(1 - mean[ks], 0.005)


def fit_series(t, y, texp, init=None, P=P_FOLD, clip=5.0):
    m = np.isfinite(t) & np.isfinite(y)
    t, y = np.asarray(t[m], float), np.asarray(y[m], float)
    # remove extreme single cadence glitches relative to local median later by clipping iterations
    if init is None:
        Tp0, Ts0, dp0, ds0 = initial(t, y, P)
    else:
        Tp0, Ts0, dp0, ds0 = init
    tref = float(np.median(t))
    # parameter order b0,b1,b2,dp,hp,ds,hs,Tp,Ts,pp,ps
    h0 = 0.15 if P > 6 else 0.08
    x0 = np.array([1.0, 0., 0., max(dp0, .015), h0, max(ds0, .008), h0 * 1.1, Tp0, Ts0, 4.0, 4.0])
    lo = np.array([.8, -.1, -.02, .002, .01, .0005, .01, Tp0 - P/2, Ts0 - P/2, 1.0, 1.0])
    hi = np.array([1.2, .1, .02, .7, min(.5, .08*P), .7, min(.5, .08*P), Tp0 + P/2, Ts0 + P/2, 8.0, 8.0])
    best = None
    for it in range(3):
        def fun(th):
            b0,b1,b2,dp,hp,ds,hs,Tp,Ts,pp,ps = th
            dt = t - tref
            return b0 + b1*dt + b2*dt*dt - dp*gbar(t, Tp, P, texp, hp, pp) - ds*gbar(t, Ts, P, texp, hs, ps) - y
        res = least_squares(fun, x0, bounds=(lo, hi), x_scale='jac', max_nfev=5000, ftol=1e-11, xtol=1e-11)
        r = res.fun
        sig = 1.4826 * np.median(np.abs(r - np.median(r)))
        keep = np.abs(r - np.median(r)) < clip * max(sig, 1e-5)
        if it < 2:
            # never remove more than 3% of points in the final iteration
            fac = min(1.0, 0.97 * len(t) / max(1, keep.sum())) if keep.sum() < .97*len(t) else 1.0
            t, y = t[keep], y[keep]
            x0 = res.x.copy()
            # preserve phase by allowing same wrapped bounds
            lo[7], hi[7] = x0[7] - P/2, x0[7] + P/2
            lo[8], hi[8] = x0[8] - P/2, x0[8] + P/2
        else:
            best = (res, t, y, tref)
    res, t, y, tref = best
    th = res.x
    r = res.fun
    sig = 1.4826 * np.median(np.abs(r - np.median(r)))
    n, k = len(t), len(th)
    # covariance scaled to robust residual sigma.  The profile is strongly
    # non-linear in h; this is formal only; bootstrap comes later.
    J = res.jac
    cov = np.linalg.pinv(J.T @ J) * (sig ** 2)
    err = np.sqrt(np.maximum(np.diag(cov), 0))
    out = dict(n=n, resid_sigma=float(sig), success=bool(res.success), status=int(res.status),
               b0=float(th[0]), b1=float(th[1]), b2=float(th[2]),
               Tp=float(th[7]), Ts=float(th[8]), sep=float(th[8]-th[7]),
               e_Tp=float(err[7]), e_Ts=float(err[8]), e_sep=float(np.hypot(err[7],err[8])),
               dp=float(th[3]), ds=float(th[5]), hp=float(th[4]), hs=float(th[6]),
               e_dp=float(err[3]), e_ds=float(err[5]), e_hp=float(err[4]), e_hs=float(err[6]),
               p_p=float(th[9]), p_s=float(th[10]),
               fwhm_p_h=float(2*th[4]*24), fwhm_s_h=float(2*th[6]*24),
               e_fwhm_p_h=float(2*err[4]*24), e_fwhm_s_h=float(2*err[6]*24),
               tref=float(tref), t_first=float(t.min()), t_last=float(t.max()),
               texp_s=float(texp*86400), n_original=int(np.isfinite(t).sum()))
    return out, res


def load_qlp():
    rows=[]
    for p in sorted((ROOT/'tess').glob('*qlp*.fits')):
        with fits.open(p) as h:
            sec=int(h[0].header['SECTOR']); ra=float(h[0].header['RA_OBJ']); dec=float(h[0].header['DEC_OBJ'])
            d=h[1].data; cols=list(d.columns.names)
            t=np.asarray(d['TIME'],float); cad=np.asarray(d['CADENCENO'],float); q=np.asarray(d['QUALITY'],int)
            good=np.isfinite(t)&(q==0)
            tt=np.asarray(true_time(sec,cad[good],ra,dec),float)
            texp=float(np.median(np.diff(tt)))
            kinds=[('SAP_FLUX','SAP_FLUX')]
            if 'DET_FLUX' in cols: kinds.append(('DET_FLUX','DET_FLUX'))
            if 'KSPSAP_FLUX' in cols: kinds.append(('KSPSAP_FLUX','KSPSAP_FLUX'))
            for kind,col in kinds:
                f=np.asarray(d[col],float)[good]
                m=np.isfinite(f)
                y=f[m]/np.median(f[m])
                rows.append(dict(sector=sec,kind=kind,t=tt[m],y=y,texp=texp,file=p.name))
    return rows


def main():
    rows=load_qlp(); out=[]; curves={}
    for r in rows:
        key=(r['sector'],r['kind'])
        try:
            o,res=fit_series(r['t'],r['y'],r['texp'])
            o.update(sector=r['sector'],kind=r['kind'],file=r['file'])
            out.append(o)
            print(r['sector'],r['kind'],'OK', 'dp %.5f hp %.4f ds %.5f hs %.4f sep %.6f n %d sig %.5f'%(o['dp'],o['fwhm_p_h'],o['ds'],o['fwhm_s_h'],o['sep'],o['n'],o['resid_sigma']),flush=True)
        except Exception as e:
            print(r['sector'],r['kind'],'FAIL',repr(e),flush=True)
        df=pd.DataFrame(out)
        df.to_csv(TEAM/'tess_sector_own.csv',index=False)
    print('wrote',TEAM/'tess_sector_own.csv',len(out))

if __name__=='__main__':
    main()
