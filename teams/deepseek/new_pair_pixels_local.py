"""Local in-eclipse/out-of-eclipse difference imaging of the TIC 55746262 TPF cubes."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"/"new_pair"
OUT=TEAM/"new_pair_results"
P=7.61168
PH_PRIMARY=0.58949
PH_SECONDARY=0.08500
RA_TIC,DEC_TIC=74.904418,-60.954088
RA_N,DEC_N=74.90410137273035,-60.95521966559662

def circ_dist(a,b):
    return np.abs(((a-b+0.5)%1.0)-0.5)

def main():
    m=pd.read_csv(CACHE/"tp_files.csv")
    all_rows=[]; gamma_rows=[]; maps={}
    for _,r in m.sort_values("sector").iterrows():
        with fits.open(r.path) as h:
            d=h[1].data
            q=np.asarray(d["QUALITY"]).astype(np.int64)
            t=np.asarray(d["TIME"],float)
            fl=np.asarray(d["FLUX"],float)
            pos1=np.asarray(d["POS_CORR1"],float); pos2=np.asarray(d["POS_CORR2"],float)
            good=(q==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2))&np.isfinite(pos1)&np.isfinite(pos2)
            t=t[good]; fl=fl[good]; pos1=pos1[good]; pos2=pos2[good]
            w=WCS(h[2].header)
        ph=(t/P)%1.0
        xp,yp=w.all_world2pix([[RA_TIC,DEC_TIC]],1)[0]
        xn,yn=w.all_world2pix([[RA_N,DEC_N]],1)[0]
        yy,xx=np.indices(fl.shape[1:]); xc=xx+1.; yc=yy+1.
        reg=((xc-xp)**2+(yc-yp)**2)<3.0**2
        # collect all events whose full local window is inside this sector
        dec_sum=np.zeros(fl.shape[1:],float); dec_wsum=0.0
        event_centers=[]; event_dec=[]
        for ph0,depth_prior in [(PH_PRIMARY,1.0),(PH_SECONDARY,0.66)]:
            # enumerate cycles near middle of time range
            kmin=int(np.floor(t.min()/P))-1; kmax=int(np.ceil(t.max()/P))+1
            for k in range(kmin,kmax+1):
                tc=P*(k+ph0)
                # require full +/-0.25d around tc
                if tc-0.25<t.min()+0.01 or tc+0.25>t.max()-0.01: continue
                dt=t-tc
                inmask=(np.abs(dt)<0.041)  # ~+/-0.0054 phase, FWHM window
                outmask=(np.abs(dt)>0.080)&(np.abs(dt)<0.235)
                if inmask.sum()<10 or outmask.sum()<80: continue
                X=np.column_stack([np.ones(outmask.sum()),dt[outmask],dt[outmask]**2])
                Y=fl[outmask].reshape(outmask.sum(),-1)
                coef=np.linalg.lstsq(X,Y,rcond=None)[0]
                # evaluate baseline at in times and average residual drop
                tin=dt[inmask]; Xin=np.column_stack([np.ones(len(tin)),tin,tin**2])
                pred=Xin@coef; Yin=fl[inmask].reshape(len(tin),-1)
                dec=(pred-Yin).mean(axis=0).reshape(fl.shape[1:])
                # optionally trap gross bad pixels via median event variation later
                # expected depth prior weight
                dec_sum += depth_prior*dec
                dec_wsum += depth_prior
                event_dec.append((depth_prior,dec.copy()))
                # centroid of clipped positive decrement in local region
                ww=np.where(reg&(dec>0),dec,0.)
                if ww.sum()>0:
                    ecx=(ww*xc).sum()/ww.sum(); ecy=(ww*yc).sum()/ww.sum()
                    sky=w.all_pix2world([[ecx,ecy]],1)[0]
                    event_centers.append(dict(sector=int(r.sector),phase=ph0,tc=tc,weight=depth_prior,
                        off_east=float((sky[0]-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600),
                        off_north=float((sky[1]-DEC_TIC)*3600),amplitude=float(ww.sum())))
        A=dec_sum/dec_wsum
        # areas with rms variation across individual events (rough uncertainty image)
        E=np.array([x[1] for x in event_dec]); sigE=E.std(axis=0,ddof=1)/np.sqrt(len(E)) if len(E)>1 else E[0]*np.nan
        for method,mask in [("all",reg),("core",reg&(np.hypot(xc-xp,yc-yp)<1.5)),("positive",reg&(A>0)),("sig2",reg&(A/sigE>2))]:
            ww=np.where(mask,A,0.)
            sw=ww.sum()
            if sw<=0: xcen=ycen=np.nan; east=north=np.nan
            else:
                xcen=float((ww*xc).sum()/sw); ycen=float((ww*yc).sum()/sw)
                sky=w.all_pix2world([[xcen,ycen]],1)[0]
                east=float((sky[0]-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600); north=float((sky[1]-DEC_TIC)*3600)
            all_rows.append(dict(sector=int(r.sector),method=method,sumA=float(A[reg].sum()),sumpos=float(A[reg][A[reg]>0].sum()),
                                 xcen=xcen,ycen=ycen,off_east=east,off_north=north,nev=len(event_dec),
                                 off_to_neigh=np.hypot(east-(RA_N-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600,
                                                      north-(DEC_N-DEC_TIC)*3600)))
        gamma_rows += event_centers
        maps[str(r.sector)]=dict(A=A,sigE=sigE,xp=xp,yp=yp,xn=xn,yn=yn)
        print("sector",int(r.sector),"nev",len(event_dec),"sumA",round(float(A[reg].sum()),3),"max",round(float(A[reg].max()),3),
              "possum",round(float(A[reg][A[reg]>0].sum()),3),
              "allcent",all_rows[-4]["off_east"],all_rows[-4]["off_north"],"core",all_rows[-3]["off_east"],all_rows[-3]["off_north"],flush=True)
    df=pd.DataFrame(all_rows); df.to_csv(OUT/"pixel_centroids_local.csv",index=False)
    ev=pd.DataFrame(gamma_rows); ev.to_csv(OUT/"pixel_event_centroids_local.csv",index=False)
    np.savez_compressed(OUT/"pixel_amplitude_maps_local.npz",
        **{f"{k}_{nm}": maps[k][nm] for k in maps for nm in ["A","sigE","xp","yp","xn","yn"]})
    print(df.pivot(index="sector",columns="method",values="off_east").round(2).to_string())
    print(df.pivot(index="sector",columns="method",values="off_north").round(2).to_string())
    for method in ["all","core","positive","sig2"]:
        q=df[df.method==method].dropna(subset=["off_east","off_north"])
        print(f"\n{method} N={len(q)} mean east={q.off_east.mean():.2f}+/-{q.off_east.std(ddof=1)/np.sqrt(len(q)):.2f} "
              f"north={q.off_north.mean():.2f}+/-{q.off_north.std(ddof=1)/np.sqrt(len(q)):.2f}; "
              f"median=({q.off_east.median():.2f},{q.off_north.median():.2f}); scatter=({q.off_east.std(ddof=1):.2f},{q.off_north.std(ddof=1):.2f})")
    print("Expected neighbour offset east,north:",(RA_N-RA_TIC)*np.cos(np.deg2rad(DEC_TIC))*3600,(DEC_N-DEC_TIC)*3600)
    if len(ev):
        print("\nPer-event centroid stats:",ev.groupby('phase')[['off_east','off_north']].agg(['count','mean','std']).round(2).to_string())

if __name__=="__main__":
    main()
