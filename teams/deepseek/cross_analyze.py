"""Trends and control comparison for job 3-cross-377278259 per pre-written rule."""
from __future__ import annotations
import json, pathlib
import numpy as np
import pandas as pd

TEAM=pathlib.Path(__file__).resolve().parent
MD=TEAM/"cross_377278259_measurements"
TARGET=377278259

s=pd.read_csv(MD/"sectors.csv")
boot=np.load(MD/"bootstrap_arrays.npz")

def slope_stats(t,y,err,bm):
    t=np.asarray(t,float);y=np.asarray(y,float);err=np.asarray(err,float)
    n=len(t)
    if n<2: return dict(n=n,slope=np.nan,slope_se=np.nan,slope_p=np.nan,
                         frac_pct_yr=np.nan,wslope=np.nan,wslope_se=np.nan,wslope_p=np.nan,
                         mean=np.nan)
    w=1.0/np.maximum(err,1e-12)**2
    dt=t-np.sum(w*t)/np.sum(w)
    den=np.sum(w*dt*dt)
    b=np.sum(w*dt*y)/den
    wmean=np.sum(w*y)/np.sum(w)
    # bootstrap: bm is B x n arrays of sector values
    B=bm.shape[0]
    bboot=np.einsum("bi,i->b",bm,w*dt/den)
    se=float(np.std(bboot,ddof=1))
    p=float(np.mean(bboot>=0.0))
    # also unweighted for robustness
    du=t-t.mean(); bu=np.sum(du*(y-y.mean()))/np.sum(du*du)
    bubu=np.einsum("bi,i->b",bm,du/np.sum(du*du))
    return dict(n=n,slope=float(b),slope_se=se,slope_p=p,
                frac_pct_yr=float(100*b/wmean*365.25),
                wslope=float(bu),wslope_se=float(np.std(bubu,ddof=1)),
                wslope_p=float(np.mean(bubu>=0)),
                mean=float(wmean), boot=bboot)

rows=[]
for (tic,ch),g in s.groupby(["tic","channel"]):
    g=g.sort_values("sector")
    tics=int(tic)
    for q,ycol,ecol in [("depth","depth","depth_err"),("dur_h","dur_h","dur_err_h")]:
        bm=[]
        for _,r in g.iterrows():
            key=f"{int(tic)}_{int(r.sector)}_{ch}"
            bm.append(boot[key + ("_depth" if q=="depth" else "_dur")])
        bm=np.array(bm).T
        st=slope_stats(g.tmid.values,g[ycol].values,g[ecol].values,bm)
        st.pop("boot",None)
        rows.append(dict(tic=int(tic),channel=ch,quantity=q,**st))
    # SAP crowding-corrected depth
    if ch=="sap":
        y=g.depth.values/g.crowdsap.values
        err=g.depth_err.values/g.crowdsap.values
        bm=[]
        for _,r in g.iterrows():
            arr=boot[f"{int(tic)}_{int(r.sector)}_sap_depth"]
            bm.append(arr/r.crowdsap)
        bm=np.array(bm).T
        st=slope_stats(g.tmid.values,y,err,bm); st.pop("boot",None)
        rows.append(dict(tic=int(tic),channel="sap_crowd",quantity="depth",**st))
tr=pd.DataFrame(rows); tr.to_csv(TEAM/"cross_377278259_trends.csv",index=False)

# target point values and trends
print("TARGET SECTOR VALUES")
print(s[s.tic==TARGET].sort_values(["channel","sector"]).to_string(index=False))
print("\nTARGET TRENDS")
print(tr[tr.tic==TARGET].to_string(index=False))

# control depth matching
pdc=s[s.channel=="pdcsap"].groupby("tic").agg(med_depth=("depth","median"),med_dur=("dur_h","median"),nsec=("sector","size"))
target_depth=float(pdc.loc[TARGET,"med_depth"])
lo,hi=0.5*target_depth,2.0*target_depth
matched=pdc[(pdc.med_depth>=lo)&(pdc.med_depth<=hi)&(pdc.index!=TARGET)].sort_values("med_depth")
print("\nTARGET DEPTH",target_depth,"BAND",lo,hi,"matched",len(matched))
print(matched.to_string())
matched.to_csv(TEAM/"cross_377278259_matched_controls.csv")

for ch in ["pdcsap","sap","sap_crowd"]:
  for q in ["depth","dur_h"]:
    tg=tr[(tr.tic==TARGET)&(tr.channel==ch)&(tr.quantity==q)]
    if len(tg)==0:
        continue
    tt=tg.iloc[0]
    cc=tr[(tr.channel==ch)&(tr.quantity==q)&(tr.tic.isin(matched.index))]
    if len(cc)==0: continue
    p90=np.quantile(np.abs(cc.frac_pct_yr),0.9)
    print(f"\n{ch} {q}: target F={tt.frac_pct_yr:.3f}%/yr SE? p={tt.slope_p:.4g}; control |F| range {cc.frac_pct_yr.abs().min():.2f}-{cc.frac_pct_yr.abs().max():.2f}, p90={p90:.2f}; target>p90: {abs(tt.frac_pct_yr)>p90}")
    print(cc[["tic","n","slope","slope_se","slope_p","frac_pct_yr","mean"]].sort_values("frac_pct_yr").to_string(index=False))

print("\nALL initial 12 controls (not used as matched benchmark):")
initial=[2595273,121598562,122304494,123201406,142308209,169458450,178352046,258271315,312353805,313142195,376499580,436873913]
print(tr[(tr.channel=="pdcsap")&(tr.tic.isin(initial))].pivot(index="tic",columns="quantity",values="frac_pct_yr").to_string())
