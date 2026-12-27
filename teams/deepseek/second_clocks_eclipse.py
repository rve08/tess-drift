"""Own per-sector eclipse timing for TIC 255921197 and TIC 202490797."""
from __future__ import annotations
import pathlib, json, math
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize_scalar

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"second_clocks"
OUT=TEAM/"second_clock_results"; OUT.mkdir(exist_ok=True)

CFG={
 255921197:dict(P0=1.77851967,ref_sector=58,ref_centers=[.495,.995],thr=.008),
 202490797:dict(P0=1.69627699,ref_sector=14,ref_centers=[.565],thr=.004),
}

def load_one(r):
    with fits.open(r.path) as h:
        d=h[1].data
        q=np.asarray(d["QUALITY"]); t=np.asarray(d["TIME"],float)
        f=np.asarray(d["PDCSAP_FLUX"],float)
        g=(q==0)&np.isfinite(t)&np.isfinite(f)&(f>0)
        t=t[g]; f=f[g]; med=np.median(f)
        return t, f/med-1.0, med

def fold_profile(t,y,P,nb=1000):
    ph=(t/P)%1.0; idx=np.clip((ph*nb).astype(int),0,nb-1)
    cnt=np.bincount(idx,minlength=nb).astype(float)
    sm=np.bincount(idx,weights=y,minlength=nb)/np.maximum(cnt,1)
    ok=cnt>3; ii=np.arange(nb); sm=np.interp(ii,ii[ok],sm[ok],period=nb)
    return gaussian_filter1d(sm,1.5,mode="wrap"),cnt

def initial_center(prof,start,thr):
    nb=len(prof); j=start
    # walk downhill/around plateau in both directions while below threshold
    inds=[j]
    k=(j-1)%nb
    while prof[k]<thr and k not in inds and len(inds)<nb//3: inds.append(k); k=(k-1)%nb
    k=(j+1)%nb
    while prof[k]<thr and k not in inds and len(inds)<nb//3: inds.append(k); k=(k+1)%nb
    inds=np.array(sorted(set(inds)))
    # local baseline from a surrounding annulus, avoiding the dip
    win=np.arange(j-nb//8,j+nb//8)%nb
    base=np.median(prof[win])
    wt=np.maximum(base-prof[inds],0)
    # circular mean phase relative j
    d=((inds-j+nb//2)%nb)-nb//2
    cen=(j+np.sum(wt*d)/np.sum(wt))/nb
    return float(cen%1),float(base),inds

def make_template():
    # Build one template per star from its reference sector; keep the sampled profile.
    temps={}
    for tic,cfg in CFG.items():
        m=pd.read_csv(CACHE/f"lc_files_{tic}.csv")
        rr=m[m.sector==cfg["ref_sector"]].iloc[0]
        t,y,_=load_one(rr); P=cfg["P0"]; ph=(t/P)%1.0; nb=4000
        idx=np.clip((ph*nb).astype(int),0,nb-1); cnt=np.bincount(idx,minlength=nb).astype(float)
        prof=np.bincount(idx,weights=y,minlength=nb)/np.maximum(cnt,1)
        ok=cnt>2; ii=np.arange(nb); prof=np.interp(ii,ii[ok],prof[ok],period=nb)
        prof=gaussian_filter1d(prof,2.5,mode="wrap")
        ts=[]
        for c0 in cfg["ref_centers"]:
            # center on the actual local minimum / cluster from the fine profile
            j=int(c0*nb)%nb
            # find minimum in +/- .04 phase
            kk=np.arange(j-int(.04*nb),j+int(.04*nb)+1)%nb
            j=kk[np.argmin(prof[kk])]
            cen,base,inds=initial_center(prof,j,.008 if tic==255921197 else .004)
            # template on delta grid, delta in phase (not time), +/- .095
            maxd=.095; dgrid=np.arange(-maxd,maxd+1/nb/2,1/nb)
            vals=np.interp((cen+dgrid)%1.0,np.r_[ii/nb,1.0],np.r_[prof,prof[0]])
            # subtract linear baseline fitted to wings .07<|d|<.13
            wing=(np.abs(dgrid)>.07)&(np.abs(dgrid)<.13)
            # use raw sector data in same local phase window for wing fit
            dd=((ph-cen+.5)%1)-.5
            wm=(np.abs(dd)>.075)&(np.abs(dd)<.16)
            if wm.sum()>20:
                A=np.column_stack([np.ones(wm.sum()),dd[wm]]); b=np.linalg.lstsq(A,y[wm],rcond=None)[0]
                vals=vals-(b[0]+b[1]*dgrid)
            # taper to zero at edges
            vals=vals-np.mean(vals[np.abs(dgrid)>.085])
            vals[np.abs(dgrid)>=.093]=0.0
            ts.append(dict(center=cen,delta=dgrid,value=vals))
        temps[tic]=ts
    return temps

def fit_shift(t,y,P,c0,temp):
    ph=(t/P)%1.0
    d=((ph-c0+.5)%1)-.5
    msk=np.abs(d)<.135
    dd=d[msk]; yy=y[msk]; dg=temp["delta"]; tv=temp["value"]
    # ensure data within template support; zero outside
    def rss(shift):
        u=dd-shift
        T=np.interp(u,dg,tv,left=0.0,right=0.0)
        X=np.column_stack([np.ones(len(dd)),dd,dd*dd,T])
        co=np.linalg.lstsq(X,yy,rcond=None)[0]
        r=yy-X@co
        return float(r@r),co
    res=minimize_scalar(lambda s:rss(s)[0],bounds=(-.05,.05),method="bounded",options={"xatol":2e-6})
    sh=float(res.x); r,co=rss(sh)
    # also parabola around best using several shifts? bounded Brent gives good value
    return c0+sh,sh,float(co[-1]),float(r),len(dd)

def main():
    temps=make_template()
    rows=[]; allt={}
    for tic,cfg in CFG.items():
        m=pd.read_csv(CACHE/f"lc_files_{tic}.csv")
        P0=cfg["P0"]; thr=cfg["thr"]
        for _,rr in m.sort_values("sector").iterrows():
            t,y,median_flux=load_one(rr); prof,cnt=fold_profile(t,y,P0,1000)
            # find candidate dip clusters from global/local minima
            if tic==255921197:
                jglob=int(np.argmin(prof))
                c1,_,_=initial_center(prof,jglob,thr)
                # second eclipse: minimum about 0.5 phase away
                kk=np.arange(jglob+500-80,jglob+500+81)%1000
                j2=kk[np.argmin(prof[kk])]
                c2,_,_=initial_center(prof,j2,thr)
                cands=[c1,c2]
                # order by which template shape was built from ref_centers: primary template is ref .211
                # use closer to .211 in reference? P0 drift moves both a lot, so retain separate
                # labels by later series association using continuity from first sector.
            else:
                jglob=int(np.argmin(prof)); c1,_,_=initial_center(prof,jglob,thr); cands=[c1]
            # initial_center may be off for flat-bottom; template fit only +/- .025;
            # for star2 use wider fallback if covariance poor
            tmid=float(np.median(t))
            for q,cand in enumerate(cands):
                temp=temps[tic][q if q<len(temps[tic]) else 0]
                # For star1, choose the template (primary/secondary) by closest depth/shape:
                # try both templates and keep the best rss/depth match.
                tries=[]
                for it,tp in enumerate(temps[tic]):
                    cen,sh,amp,rss,nd=fit_shift(t,y,P0,cand,tp)
                    tries.append((rss,it,cen,sh,amp,nd))
                rss,it,cen,sh,amp,nd=min(tries,key=lambda z:z[0])
                ncyc=int(round(tmid/P0-cen))
                tobs=P0*(ncyc+cen)
                rows.append(dict(tic=tic,sector=int(rr.sector),dip=q+1,phase=float(cen),shift=float(sh),
                                 template=it,amplitude=float(amp),rss=float(rss),ndata=nd,
                                 cycle=ncyc,time_btjd=float(tobs),tmid=tmid,
                                 P0=P0))
                print(tic,int(rr.sector),'dip',q+1,'phase',round(cen,5),'sh',round(sh,5),
                      'tmpl',it,'amp',round(amp,4),'rss',round(rss,5),'nd',nd,flush=True)
        allt[tic]=None
    df=pd.DataFrame(rows); df.to_csv(OUT/"eclipse_sector_centers.csv",index=False)

if __name__=="__main__":
    main()
