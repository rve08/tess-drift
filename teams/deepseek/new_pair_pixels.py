"""Pixel localisation of the 7.61168-d eclipse in the TIC 55746262 TPF cubes."""
from __future__ import annotations
import pathlib, math, json
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from scipy.signal import savgol_filter
from scipy.ndimage import gaussian_filter1d

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"new_pair"
OUT=TEAM/"new_pair_results"
P=7.61168
RA_TIC, DEC_TIC=74.904418,-60.954088   # Gaia DR4 bright source
RA_N, DEC_N=74.90410137273035,-60.95521966559662

def load_tpf(path):
    with fits.open(path) as h:
        d=h[1].data
        q=np.asarray(d["QUALITY"]).astype(np.int64)
        t=np.asarray(d["TIME"],float)
        fl=np.asarray(d["FLUX"],float)
        good=(q==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2))
        pos1=np.asarray(d["POS_CORR1"],float)
        pos2=np.asarray(d["POS_CORR2"],float)
        good &= np.isfinite(pos1)&np.isfinite(pos2)
        # also require non-zero finite flux everywhere
        w=WCS(h[2].header)
        hdr=h[2].header
        return t[good],fl[good],w,hdr,pos1[good],pos2[good]

def template_from_ap(t,ap,mask=None,phcenter=0.0):
    # high-pass one-dimensional aperture sum
    y=ap if mask is None else ap@mask.ravel()
    dt=np.median(np.diff(t)); win=int(round(.30/dt))|1; win=min(win,len(t)- (1-len(t)%2))
    if win%2==0: win-=1
    res=y-savgol_filter(y,win,3,axis=0)
    ph=(t/P)%1.0
    nb=1200; idx=np.clip((ph*nb).astype(int),0,nb-1)
    cnt=np.bincount(idx,minlength=nb); med=np.bincount(idx,weights=res,minlength=nb)/np.maximum(cnt,1)
    med[cnt<3]=np.nan; ii=np.arange(nb); ok=np.isfinite(med); med=np.interp(ii,ii[ok],med[ok],period=nb)
    sm=gaussian_filter1d(med,1.5,mode="wrap")
    return sm,res

def main():
    OUT.mkdir(exist_ok=True)
    m=pd.read_csv(CACHE/"tp_files.csv")
    # First collect residuals and a common template from all sector aperture sums.
    store=[]; aper_sums=[]
    for _,r in m.sort_values("sector").iterrows():
        t,fl,w,hdr,pos1,pos2=load_tpf(r.path)
        # raw sum over pixels with steady flux above 1% of peak (bright target PSF);
        # use a broad aperture mask to capture all light of both blended sources.
        medimg=np.median(fl,axis=0)
        # choose circular region around bright TIC within 2.5 pixels
        xp,yp=w.all_world2pix([[RA_TIC,DEC_TIC]],1)[0]
        yy,xx=np.indices(medimg.shape)
        mask=((xx+1-xp)**2+(yy+1-yp)**2)<2.5**2
        # maybe use all pixels for 1D template? mask is fine
        # residual cube via savgol per pixel
        dt=np.median(np.diff(t)); win=int(round(.30/dt))|1
        if win>=len(t): win=(len(t)//2*2-1)
        R=fl-savgol_filter(fl,win,3,axis=0,mode="interp")
        ap=fl[:,mask].sum(axis=1)
        store.append(dict(t=t,fl=fl,R=R,w=w,hdr=hdr,mask=mask,sector=int(r.sector),path=r.path,pos1=pos1,pos2=pos2))
        aper_sums.append(ap)
        print("loaded",r.sector,len(t),"pix",fl.shape,"brightpix",round(float(medimg.max()),1),flush=True)
    # Build common template from stacked aperture high-pass residuals, phase-folded.
    T=[]; Y=[]
    for s in store:
        t=s["t"]; ap=s["fl"][:,s["mask"]].sum(axis=1)
        # use same savgol baseline already in R: sum R over mask
        res=s["R"][:,s["mask"]].sum(axis=1)
        T.append(t); Y.append(res)
    t_all=np.concatenate(T); y_all=np.concatenate(Y)
    ph=(t_all/P)%1.0; nb=1200; idx=np.clip((ph*nb).astype(int),0,nb-1)
    cnt=np.bincount(idx,minlength=nb); med=np.bincount(idx,weights=y_all,minlength=nb)/np.maximum(cnt,1)
    med[cnt<3]=np.nan; ii=np.arange(nb); ok=np.isfinite(med); med=np.interp(ii,ii[ok],med[ok],period=nb)
    prof=gaussian_filter1d(med,1.5,mode="wrap")
    # template is the negative (decrement) profile, interpolate periodic
    print("profile min at",int(np.argmin(prof))/nb,"depth",-float(prof.min()),"max",float(prof.max()))
    # Use only shape within +/-0.06 phase around both dips and zero elsewhere to reduce noise?
    # full periodic profile as template (smooth); residual pixel noise regressed on it.
    def temp_at(phase):
        z=(phase%1.0)*nb
        i0=np.floor(z).astype(int)%nb; frac=z-np.floor(z)
        return -(prof[i0]*(1-frac)+prof[(i0+1)%nb]*frac)
    rows=[]; maps={}
    for s in store:
        t,fl,R,w=s["t"],s["fl"],s["R"],s["w"]
        x=(t-t.mean())/max(t.max()-t.min(),1)
        p1=(s["pos1"]-s["pos1"].mean())/max(np.std(s["pos1"]),1e-6)
        p2=(s["pos2"]-s["pos2"].mean())/max(np.std(s["pos2"]),1e-6)
        Z=temp_at((t/P)%1.0)
        X=np.column_stack([np.ones(len(t)),x,p1,p2,Z])
        # solve all pixels at once: X is nt x3, R is nt x npix
        nxpix=fl.shape[1]*fl.shape[2]
        Y=R.reshape(len(t),-1)
        coef=np.linalg.lstsq(X,Y,rcond=None)[0]  # 3 x npix
        A=coef[-1].reshape(fl.shape[1],fl.shape[2])
        # covariance of amplitude: residual variance per pixel
        pred=X@coef; rss=np.sum((Y-pred)**2,axis=0); dof=len(t)-X.shape[1]
        XtXinv=np.linalg.inv(X.T@X)
        sigA=np.sqrt(rss/max(1,dof)*XtXinv[-1,-1]).reshape(fl.shape[1],fl.shape[2])
        # expected pixel coords (1-based astropy x,y)
        xp,yp=w.all_world2pix([[RA_TIC,DEC_TIC]],1)[0]
        xn,yn=w.all_world2pix([[RA_N,DEC_N]],1)[0]
        yy,xx=np.indices(A.shape); xc=xx+1.0; yc=yy+1.0
        # local region around bright source (3 pixel radius) for centroid; weights positive signal
        reg=((xc-xp)**2+(yc-yp)**2)<3.0**2
        for method,wt in [("decrement",reg&(A<0)),("signed",reg),("sig2",reg&(A/sigA<-2)),("core",reg&(np.hypot(xc-xp,yc-yp)<1.5))]:
            ww=np.where(wt,-A,0.0)
            sw=ww.sum(); xcen=float(np.sum(ww*xc)/sw) if sw!=0 else np.nan; ycen=float(np.sum(ww*yc)/sw) if sw!=0 else np.nan
            # compare offsets in arcsec using WCS local Jacobian
            sky=w.all_pix2world([[xcen,ycen]],1)[0]
            dra=(sky[0]-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600; ddec=(sky[1]-DEC_TIC)*3600
            rows.append(dict(sector=s["sector"],method=method,totalA=float(A[reg].sum()),sum_pos=float(A[reg][A[reg]>0].sum()),
                             xcen=xcen,ycen=ycen,ra=float(sky[0]),dec=float(sky[1]),
                             off_east_arcsec=float(dra),off_north_arcsec=float(ddec),
                             off_to_neigh_arcsec=float(np.hypot(dra-(RA_N-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600,
                                                               ddec-(DEC_N-DEC_TIC)*3600)),
                             xp=xp,yp=yp,xn=xn,yn=yn))
        maps[str(s["sector"])] = dict(A=A,sigA=sigA,xp=xp,yp=yp,xn=xn,yn=yn)
        print("sector",s["sector"],"TIC px",round(float(xp),3),round(float(yp),3),"neigh",round(float(xn),3),round(float(yn),3),
              "A sum",round(float(A[reg].sum()),3),"max",round(float(A[reg].max()),3),
              "centroid+",rows[-2]["off_east_arcsec"],rows[-2]["off_north_arcsec"],flush=True)
    df=pd.DataFrame(rows); df.to_csv(OUT/"pixel_centroids.csv",index=False)
    # save amplitude maps and template for audit
    np.savez_compressed(OUT/"pixel_amplitude_maps.npz",
                        template=prof, **{f"{k}_{nm}": maps[k][nm] for k in maps for nm in ["A","sigA","xp","yp","xn","yn"]})
    print(df[["sector","method","totalA","off_east_arcsec","off_north_arcsec","off_to_neigh_arcsec"]].to_string(index=False))
    for method in ["decrement","signed","sig2","core"]:
        q=df[df.method==method]
        print("\nMEAN",method,"N",len(q),"mean off east,north",q.off_east_arcsec.mean(),q.off_north_arcsec.mean(),
              "SEM",q.off_east_arcsec.std(ddof=1)/np.sqrt(len(q)),q.off_north_arcsec.std(ddof=1)/np.sqrt(len(q)),
              "median",q.off_east_arcsec.median(),q.off_north_arcsec.median(),
              "rms scatter",q.off_east_arcsec.std(ddof=1),q.off_north_arcsec.std(ddof=1))
    print("EXPECTED neighbour offset from TIC: east", (RA_N-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600,
          "north",(DEC_N-DEC_TIC)*3600,"sep",np.hypot((RA_N-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600,(DEC_N-DEC_TIC)*3600))

if __name__=="__main__":
    main()
