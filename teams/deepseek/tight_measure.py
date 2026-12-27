"""Own TESS eclipse times for TIC 445629492 (sectors 18,58,85; repaired QLP85 time)."""
from __future__ import annotations
import pathlib,sys,math
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"tight_triple"; OUT=TEAM/"tight_triple_results"; OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(TEAM/".."/"claude"/"chat4"/"qlp_clock"))
from qlp_time import true_time

def load(r):
    with fits.open(r.path) as h:
        d=h[1].data; names=d.names; q=np.asarray(d["QUALITY"]).astype(np.int64)
        t=np.asarray(d["TIME"],float)
        if int(r.sector)==85 and r.provenance_name=="QLP":
            t=true_time(85,np.asarray(d["CADENCENO"],float),36.224596,58.154273)
        tc="PDCSAP_FLUX" if "PDCSAP_FLUX" in names else ("KSPSAP_FLUX" if "KSPSAP_FLUX" in names else "DET_FLUX")
        f=np.asarray(d[tc],float); g=(q==0)&np.isfinite(t)&np.isfinite(f)&(f>0)
        return t[g],f[g]/np.median(f[g])-1

def fit_ev(t,y,tp):
    hw=.32; m=np.abs(t-tp)<hw; tt=t[m]; yy=y[m]
    x=(tt-tp)/hw
    b0=np.median(yy[np.abs(tt-tp)>.75*hw]); D0=max(.05, b0-np.min(yy)); h0=.08
    p0=[tp,math.log(D0),math.log(h0),math.log(2.0),b0,0,0]
    lo=[tp-.08,math.log(.05),math.log(.01),math.log(1),-.05,-1,-1]
    hi=[tp+.08,math.log(.6),math.log(hw*.8),math.log(10),.05,1,1]
    def res(p):
        tc,ld,lh,ln,c0,c1,c2=p; D,h,n=np.exp(ld),np.exp(lh),np.exp(ln)
        sh=np.exp(-np.log(2)*np.abs((tt-tc)/h)**n)
        return c0+c1*x+c2*x*x-D*sh-yy
    try:
        r=least_squares(res,p0,bounds=(lo,hi),max_nfev=500)
        tc,ld,lh,ln,c0,c1,c2=r.x; D,h,n=math.exp(ld),math.exp(lh),math.exp(ln)
        rms=float(np.sqrt(np.mean(r.fun**2)))
        return tc,D,2*h*24,n,rms,len(tt),r.success
    except Exception as e:
        return None

def main():
    m=pd.read_csv(CACHE/"lc_files.csv")
    # use TESS-SPOC sector18 (sound), QLP58 (sound), repaired QLP85
    use=m[((m.sector==18)&(m.provenance_name=="TESS-SPOC"))|((m.sector.isin([58,85]))&(m.provenance_name=="QLP"))]
    rows=[]
    for _,r in use.sort_values("sector").iterrows():
        t,y=load(r); thr=-.1; ids=np.where(y<thr)[0]; grp=[]
        for i in ids:
            if not grp or t[i]-t[grp[-1][-1]]>.30: grp.append([i])
            else: grp[-1].append(i)
        # smooth/min minima groups; require at least 2 points and significant duration
        print("\nSECTOR",int(r.sector),r.provenance_name,"N",len(t),"groups",len(grp),flush=True)
        for g in grp:
            if len(g)<2: continue
            j=g[np.argmin(y[g])]; tp=float(t[j]); fit=fit_ev(t,y,tp)
            if fit is None: continue
            tc,D,fwhm_h,n,rms,ne,ok=fit
            rows.append(dict(sector=int(r.sector),provenance=r.provenance_name,tmin_guess=tp,tc=float(tc),
                             depth=float(D),fwhm_h=float(fwhm_h),nshape=float(n),rms=float(rms),N=ne,success=bool(ok)))
            print(" cand",round(tp,3),"->tc",round(float(tc),5),"D",round(float(D),3),"h",round(float(fwhm_h),2),"n",round(float(n),2),"rms",round(float(rms),4),"N",ne,flush=True)
    pd.DataFrame(rows).to_csv(OUT/"tess_events.csv",index=False)

if __name__=="__main__": main()
