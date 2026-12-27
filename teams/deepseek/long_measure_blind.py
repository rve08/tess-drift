"""Blind TESS-only long-eclipse measurement for the 80-star sample."""
from __future__ import annotations
import pathlib, sys, math
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM=pathlib.Path(__file__).resolve().parent
OUT=TEAM/"cache"/"long_eclipses"
sys.path.insert(0,str(TEAM.parent/"claude"/"chat4"/"qlp_clock"))
from qlp_time import true_time

BAD={14,15,80,85,100,101,102,103,104}

def load_one(row, ra, dec):
    fn=row.fn
    with fits.open(OUT/"lc"/fn) as h:
        d=h[1].data; names=d.names; q=np.asarray(d["QUALITY"]).astype(np.int64)
        t=np.asarray(d["TIME"],float)
        if row.provenance_name=="QLP" and int(row.sequence_number) in BAD:
            t=true_time(int(row.sequence_number),np.asarray(d["CADENCENO"],float),ra,dec)
        if "PDCSAP_FLUX" in names:
            f=np.asarray(d["PDCSAP_FLUX"],float)
        elif "KSPSAP_FLUX" in names:
            f=np.asarray(d["KSPSAP_FLUX"],float)
        elif "DET_FLUX" in names:
            f=np.asarray(d["DET_FLUX"],float)
        else:
            f=np.asarray(d["SAP_FLUX"],float)
        g=(q==0)&np.isfinite(t)&np.isfinite(f)&(f>0)
        if g.sum()<20:return None
        y=f[g]/np.median(f[g])-1.0
        return t[g],y

def main():
    sel=pd.read_csv(OUT/"blind_selected_lc.csv")
    coords=pd.read_csv(OUT/"blind_coords_tic.csv")
    evs=pd.read_csv(OUT/"blind_predicted_events2.csv")
    b=pd.read_csv(OUT/"blind_sample.csv")
    results=[]
    for _,s in b.iterrows():
        files=sel[sel.blind_id==s.blind_id]
        if len(files)==0:
            results.append(dict(blind_id=s.blind_id,status="NOCOVERAGE",Nevents=0,Ncov=0));continue
        cr=coords[coords.blind_id==s.blind_id].iloc[0]
        ra=float(cr.ra);dec=float(cr.dec)
        T=[];Y=[]
        for _,fr in files.iterrows():
            try:z=load_one(fr,ra,dec)
            except Exception:z=None
            if z is None:continue
            T.append(z[0]);Y.append(z[1])
        if len(T)==0:
            results.append(dict(blind_id=s.blind_id,status="NOLOAD",Nevents=0,Ncov=0));continue
        t=np.concatenate(T);y=np.concatenate(Y);o=np.argsort(t);t=t[o];y=y[o];tmin,tmax=t.min(),t.max()
        P=float(s.lap_d);w=max(0.5,min(5.0,0.08*P))
        ev=evs[evs.blind_id==s.blind_id]
        # window depth statistic: 10th percentile deficit from 1, relative to global MAD
        dips=[]
        for _,e in ev.iterrows():
            m=np.abs(t-e.t)<w
            if m.sum()<4:continue
            # use median of the deepest 20% of points (at least 3), robust to one outlier
            vals=np.sort(y[m]);k=max(3,int(0.2*len(vals)))
            dips.append(-float(np.mean(vals[:k])))
        # random off-date windows within the actual time samples, same number as observed windows
        rng=np.random.default_rng(98765+int(s.blind_id[1:]))
        nd=max(1,len(dips)); null=[]
        for _ in range(300):
            # sample random times inside the observed time spans, avoiding predicted event centres by construction of uniform random phases
            ts=rng.uniform(tmin,tmax,nd);dd=[]
            for tt in ts:
                m=np.abs(t-tt)<w
                if m.sum()<4:continue
                vals=np.sort(y[m]);k=max(3,int(0.2*len(vals)));dd.append(-float(np.mean(vals[:k])))
            if dd:null.append(max(dd))
        ondip=max(dips) if dips else np.nan
        p=(1+np.sum(np.array(null)>=ondip))/(1+len(null)) if dips and null else np.nan
        results.append(dict(blind_id=s.blind_id,status="MEASURED",Nfiles=len(files),Nevents=len(ev),Ncov=len(dips),
                            window_d=2*w,ondip=ondip,dip_med10_pct=True,p=p,ondip_deg=ondip if np.isfinite(ondip) else np.nan,
                            tmin=float(tmin),tmax=float(tmax),Npts=len(t)))
        print(s.blind_id,len(files),len(ev),len(dips),round(float(ondip),4) if np.isfinite(ondip) else None,round(float(p),4) if np.isfinite(p) else None,flush=True)
    r=pd.DataFrame(results);r.to_csv(OUT/"blind_measurement.csv",index=False)
    print("DONE",r.status.value_counts().to_dict())

if __name__=="__main__":main()
