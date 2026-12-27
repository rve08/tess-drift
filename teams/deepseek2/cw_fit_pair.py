"""Fit TESS sector 19+59 r15 waves with the Roche-lobe contact model (66-ds2-a).

Uses GPT's two extracted aperture tables (permitted by job text); model is ours.
"""
from __future__ import annotations
import json, pathlib, sys, time
import numpy as np, pandas as pd
from scipy.optimize import least_squares

TEAM=pathlib.Path(__file__).resolve().parent
ROOT=TEAM.parents[1]
sys.path.insert(0,str(TEAM))
import cw_roche as cr
OUT=TEAM/'cache'/'contact_weight'; OUT.mkdir(parents=True,exist_ok=True)
P0=0.25804767; T0=1819.161
PH=np.linspace(0,1,129); KF=14

def load(col='r15'):
    arr=[]
    for s in (19,59):
        d=pd.read_csv(ROOT/'teams/gpt'/f'contact_{s}.csv')
        t=d.btjd.to_numpy(float); y=d[col].to_numpy(float)
        keep=np.isfinite(t)&np.isfinite(y)
        if s==19:
            keep &= ~((t>1818.55)&(t<1819.80))
        arr.append((s,t[keep],y[keep]))
    return arr

def fourier(S,K=KF):
    # rfft complex coefficients / n; single-sided convention y= a0 + 2Re(sum c_k exp(i2πkφ))
    c=np.fft.rfft(S[:-1])/len(S[:-1])
    return c[:K+1]

def eval_S(c,phi):
    out=np.real(c[0])*np.ones_like(phi)
    for k in range(1,len(c)):
        out += 2*np.real(c[k]*np.exp(2j*np.pi*k*phi))
    return out

def shape(q,inc,dmag):
    # detached Roche-lobe family: delta=-dmag (dmag=0 is touching critical lobes)
    v,f,oc,xl,common=cr.make_mesh(q,-dmag,nt=20,np_=40)
    S=cr.curve_mesh(v,f,q,inc,PH,delta=-dmag)
    return S, (v,f,oc,xl,common)

def linear_solve(data,S_tot):
    # S_tot array per observation after phase evaluation
    resid=[]; coefs=[]
    off=0
    for (s,t,y) in data:
        n=len(t)
        st=S_tot[off:off+n]; off+=n
        tau=(t-t.mean())/10.0
        X=np.column_stack([st,tau,tau**2,tau**3])
        co,*_=np.linalg.lstsq(X,y,rcond=None)
        resid.append(y-X@co); coefs.append(co)
    return np.concatenate(resid),coefs

def model_resid(theta,data,return_extra=False):
    q,inc,dmag,beta,dP,tconj=theta
    P=P0+dP*1e-4
    S,_=shape(q,inc,dmag)
    c=fourier(S)
    st=[]
    for s,t,y in data:
        phi=np.mod((t-tconj)/P,1.0)
        Sh=eval_S(c,phi)
        st.append(1+beta*(Sh-1))
    r,co=linear_solve(data,np.concatenate(st))
    if return_extra:
        return r,co,S,c
    return r

def report(theta,data,label,extra=None):
    r,co,S,c=model_resid(theta,data,True)
    q,inc,dmag,beta,dP,tconj=theta
    v,f,oc,xl,common=cr.make_mesh(q,-dmag,nt=20,np_=40)
    npar=6+8 # beta + 4 linear coefficients per sector (effectively first two are C_s and baseline)
    rss=float(np.sum(r*r)); n=len(r); bic=n*np.log(rss/n)+npar*np.log(n)
    rec=dict(label=label,q=float(q),incl_deg=float(inc),delta_omega=-float(dmag),beta=float(beta),
             P=float(P0+dP*1e-4),dP_param=float(dP),tconj=float(tconj),rss=rss,
             rms_counts=float(np.sqrt(rss/n)),bic=float(bic),n=int(n),npar=int(npar),
             omegaL1=float(oc),xL1=float(xl),rms_sector=[float(np.std(r[co_i[0]:(co_i[0]+len(t))])) for co_i,t in zip([(sum(len(x[1]) for x in data[:k]),) for k in range(len(data))],[x[2] for x in data])],
             coefs=[x.tolist() for x in co],
             S_range=[float(S.min()),float(S.max())],S_ptp_pct=float(100*np.ptp(S)),
             model_single_harm=[float(2*np.abs(np.fft.rfft(S[:-1]-1))[k]/len(S[:-1])*100) for k in (1,2,4,6)])
    print(label,json.dumps({k:v for k,v in rec.items() if k not in ('coefs',)}),flush=True)
    if extra is not None:
        extra.append(rec)
        (OUT/'cw_pair_fit.json').write_text(json.dumps(extra,indent=2),encoding='utf-8')
        np.savez(OUT/'cw_best_shape.npz',ph=PH,S=S,q=q,inc=inc,dmag=dmag,beta=beta)
    return rec,r

def main():
    data=load()
    out=[]
    # 1) fixed contact / non-eclipsing Gaia-like initial solution
    starts=[
      ('contact_i58',[1.0,58,0.0001,.3,0.,T0]),
      ('contact_i72',[0.9,72,0.0001,.14,0.,T0]),
      ('semi_i65',[0.8,65,.03,.2,0.,T0]),
    ]
    for lab,x0 in starts:
        t0=time.time(); r,co,S,c=model_resid(x0,data,True); print('initial',lab,'rms',np.std(r),'secs',round(time.time()-t0,2),flush=True)
    best=None
    for lab,x0 in starts:
        lo=[.15,30,0.0,.02,-15,T0-.12]; hi=[1.,90.0,.6,.8,15,T0+.12]
        x0=np.minimum(np.maximum(x0,lo),hi)
        try:
            res=least_squares(model_resid,x0,args=(data,),bounds=(lo,hi),x_scale='jac',max_nfev=160,xtol=1e-8,ftol=1e-8,verbose=0,diff_step=1e-3)
            print(lab,'success',res.success,'cost',res.cost,'nfev',res.nfev,'status',res.status,res.message,flush=True)
            rec,_=report(res.x,data,lab+'__fit',out)
            if best is None or rec['rss']<best['rss']: best=rec; bestx=res.x.copy()
        except Exception as e:
            print(lab,'FAILED',repr(e),flush=True)
            import traceback; traceback.print_exc()
    if best is not None:
        np.save(OUT/'cw_pair_best_theta.npy',bestx)
        print('BEST',best['label'],best['rss'],best['rms_counts'],flush=True)

if __name__=='__main__':
    main()
