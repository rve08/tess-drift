"""Direct physical-geometry fit to the four QLP SAP light curves (job 52-ds-a)."""
from __future__ import annotations
import sys, json, time, math
from pathlib import Path
import numpy as np, pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares
sys.path.insert(0, str(Path(__file__).resolve().parent))
import why_model as pm

TEAM=Path(__file__).resolve().parent
ROOT=TEAM/'cache'/'why_349202681'
# local qlp_time
sys.path.insert(0,str(ROOT/'qlp_clock'))
from qlp_time import true_time

TREF=2967.81319
P0=9.040790
E0=0.1480430526
OM0=130.5
C0=math.cos(math.radians(86.5))
R1a0=0.155
R2a0=0.060
J0=0.52
U_LD=0.50
ALPHA0=0.78


def load_tess_sap():
    rows=[]
    for p in sorted((ROOT/'tess').glob('*qlp*.fits')):
        with fits.open(p) as h:
            sec=int(h[0].header['SECTOR']); ra=float(h[0].header['RA_OBJ']); dec=float(h[0].header['DEC_OBJ'])
            d=h[1].data; t=np.asarray(d['TIME'],float); c=np.asarray(d['CADENCENO'],float); q=np.asarray(d['QUALITY'],int)
            good=np.isfinite(t)&(q==0)
            tt=np.asarray(true_time(sec,c[good],ra,dec),float)
            y=np.asarray(d['SAP_FLUX'],float)[good]; m=np.isfinite(y); tt=tt[m]; y=y[m]; y=y/np.median(y)
            te=float(np.median(np.diff(tt)))
            rows.append(dict(sector=sec,t=tt,y=y,texp=te))
    bs=pd.read_csv(TEAM/'tess_sector_own.csv'); bs=bs[bs.kind=='SAP_FLUX']
    for r in rows:
        s=bs[bs.sector==r['sector']].iloc[0]; r['sigma']=float(s.resid_sigma)
    return rows


def init_Mref(e,om_deg):
    om=math.radians(om_deg); f=math.pi/2-om
    E=2*math.atan2(math.sqrt(1-e)*math.sin(f/2),math.sqrt(1+e)*math.cos(f/2))
    return (E-e*math.sin(E))%(2*math.pi)


def unpack(x):
    # globals
    P,e,om,omdot,cref,cdot,R1a,R2a,J,Mref,alpha = x[:11]
    return P,e,om,omdot,cref,cdot,R1a,R2a,J,Mref,alpha


def pred_model(x, rows):
    P,e,om,omdot,cref,cdot,R1a,R2a,J,Mref,alpha=unpack(x)
    out=[]
    for r in rows:
        tyr=(r['t']-TREF)/365.25
        omt=np.deg2rad(om+omdot*tyr)
        ct=np.clip(cref+cdot*tyr,0,0.95)
        dp,ds=pm.depths(r['t'],P,e,omt,ct,Mref,TREF,R1a,R2a,J,U_LD,r['texp'])
        out.append(alpha*(dp+ds))
    return out


def residuals(x, rows, per_sector_baseline=True):
    vals=pred_model(x,rows)
    res=[]
    for r,v in zip(rows,vals):
        # baseline parameters appended: per sector b0,b1,b2
        j=rows.index(r)
        b0,b1,b2=x[11+3*j:14+3*j]
        dt=r['t']-r['t'].mean()
        base=b0+b1*dt+b2*dt*dt
        res.append((base-v-r['y'])/r['sigma'])
    return np.concatenate(res)


def main():
    rows=load_tess_sap()
    M0=init_Mref(E0,OM0)
    x0=np.array([P0,E0,OM0,1.9,C0,0.0,R1a0,R2a0,J0,M0,ALPHA0]+[1.0,0.0,0.0]*len(rows),float)
    # bounds
    lo=[9.039,0.03,80,-20,0.000,-0.3,0.03,0.005,0.05,M0-0.5,0.2]
    hi=[9.042,0.30,170,20,0.5,0.3,0.30,0.20,1.0,M0+0.5,1.0]
    for _ in rows: lo += [0.90,-1e-2,-1e-3]; hi += [1.10,1e-2,1e-3]
    x0=np.array(x0); lo=np.array(lo); hi=np.array(hi)
    # basic start diagnostics
    v=pred_model(x0,rows)
    for r,vv in zip(rows,v):
        print('start S',r['sector'],'ratio pred med',np.median(vv),'max',vv.max(),'n',len(vv),flush=True)
    print('start cost',np.sum(residuals(x0,rows)**2),flush=True)
    t0=time.time()
    out=least_squares(residuals,x0,args=(rows,),bounds=(lo,hi),x_scale='jac',verbose=2,max_nfev=80,ftol=1e-9,xtol=1e-9,gtol=1e-9)
    print('fit seconds',time.time()-t0,'status',out.status,out.message,'nfev',out.nfev,'cost',out.cost,'optimality',out.optimality,flush=True)
    names=['P','e','omega_deg','omega_dot_deg_yr','cosi','cosi_dot_yr','R1a','R2a','J','Mref','alpha']
    for i,n in enumerate(names): print(n,out.x[i],flush=True)
    # appoximate errors from jacobian using residual variance
    n,k=out.fun.size,len(out.x); cov=np.linalg.pinv(out.jac.T@out.jac)*(np.sum(out.fun**2)/(n-k))
    err=np.sqrt(np.maximum(np.diag(cov),0))
    for i,nm in enumerate(names+[f'b{j}' for j in range(len(rows)*3)]): print('ERR',nm,err[i],flush=True)
    # save json
    d={n:float(out.x[i]) for i,n in enumerate(names)}
    d.update({f'{n}_err':float(err[i]) for i,n in enumerate(names)})
    d['chi2']=float(np.sum(out.fun**2)); d['dof']=int(n-k); d['nfev']=int(out.nfev)
    d['sectors']=[r['sector'] for r in rows]
    for j,r in enumerate(rows): d[f'S{r["sector"]}_baseline']=[float(z) for z in out.x[11+3*j:14+3*j]]
    (TEAM/'fit_tess_physical.json').write_text(json.dumps(d,indent=2))
    np.save(TEAM/'fit_tess_physical_x.npy',out.x)
    # print residual rms per sector
    off=0
    for r in rows:
        rr=out.fun[off:off+len(r['t'])]; off+=len(r['t'])
        print('S',r['sector'],'rms/sigma',np.std(rr),'weighted mean',np.mean(rr),flush=True)

if __name__=='__main__': main()
