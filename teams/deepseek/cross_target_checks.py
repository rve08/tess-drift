"""Trap diagnostics for TIC 377278259: crowding, camera, OOT variability and secondary."""
from __future__ import annotations
import pathlib, math
import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter1d
import cross_measure as cm

TEAM=pathlib.Path(__file__).resolve().parent
MD=TEAM/"cross_377278259_measurements"
TARGET=377278259
P=2.5221279
meta=cm.load_meta(); gm=meta[meta.tic==TARGET].sort_values("sector")
sec=pd.read_csv(MD/"sectors.csv"); tgt=sec[(sec.tic==TARGET)].copy()

def wls_slope(t,y,e):
    t=np.asarray(t,float);y=np.asarray(y,float);e=np.asarray(e,float)
    w=1/e**2; d=t-np.sum(w*t)/np.sum(w); b=np.sum(w*d*y)/np.sum(w*d*d); return b

# --- crowded / camera diagnostics from measured primary table ---
for ch in ["pdcsap","sap"]:
    g=tgt[tgt.channel==ch].sort_values("sector")
    depth=g.depth.values; dur=g.dur_h.values; crowd=g.crowdsap.values
    print(ch,"crowd corr depth",np.corrcoef(depth,crowd)[0,1],
          "dur",np.corrcoef(dur,crowd)[0,1],
          "Fdepth",wls_slope(g.tmid,depth,g.depth_err)/depth.mean()*100*365.25,
          "Fdur",wls_slope(g.tmid,dur,g.dur_err_h)/dur.mean()*100*365.25)
    for cam in sorted(g.camera.unique()):
        h=g[g.camera==cam]
        if len(h)>=3:
            print("  camera",cam,"n",len(h),"sectors",h.sector.tolist(),
                  "Fdepth",round(wls_slope(h.tmid,h.depth,h.depth_err)/h.depth.mean()*100*365.25,3),
                  "Fdur",round(wls_slope(h.tmid,h.dur_h,h.dur_err_h)/h.dur_h.mean()*100*365.25,3))
    for ccd in sorted(g.ccd.unique()):
        h=g[g.ccd==ccd]
        if len(h)>=3:
            print("  ccd",ccd,"n",len(h),"sectors",h.sector.tolist(),
                  "Fdepth",round(wls_slope(h.tmid,h.depth,h.depth_err)/h.depth.mean()*100*365.25,3),
                  "Fdur",round(wls_slope(h.tmid,h.dur_h,h.dur_err_h)/h.dur_h.mean()*100*365.25,3))

# corrected SAP depth table
g=tgt[tgt.channel=="sap"].sort_values("sector").copy()
g["depth_corr"]=g.depth/g.crowdsap; g["err_corr"]=g.depth_err/g.crowdsap
print("SAP crowd corrected",g[["sector","depth","crowdsap","depth_corr"]].to_string(index=False))

# --- Load light curves for out-of-eclipse and secondary diagnostics ---
data={}
for _,row in gm.iterrows():
    t,f,e=cm.load_channel(row.path,"PDCSAP_FLUX","PDCSAP_FLUX_ERR")
    data[int(row.sector)]=(t,f,e,t/pd.NA if False else None)

ec=pd.read_csv(MD/"eclipses.csv")
oot=[]; secrows=[]; sec_ecl=[]
for s in sorted(data):
    t,f,e,_=data[s]
    phase=(t/P)%1.0
    prof=cm.folded_profile(t,f,P)
    pp=cm.profile_properties(prof) # primary deepest
    phi_p=pp["phi"]
    # find secondary: deepest profile minimum at least 0.12 phase from primary
    ph,sm,med=prof
    dist=np.abs(((ph-phi_p+0.5)%1.0)-0.5)
    mask=dist>0.12
    # Search deeper but restrict not on primary shoulder; take global min in mask
    ksec=int(np.where(mask)[0][np.argmin(sm[mask])])
    phi_sec=float(ph[ksec])
    # local estimate of h for secondary
    ppsec=cm.profile_properties(prof,center=phi_sec,search_phase=0.05)
    hsec=ppsec["h_phase"]*P
    Wsec=float(max(0.12,3.5*hsec)); Wsec=min(Wsec,0.25*P)
    # primary fitted times for this sector/channel from eclipses table
    gp=ec[(ec.tic==TARGET)&(ec.sector==s)&(ec.channel=="pdcsap")&(ec.ok==True)]
    # mask out-of-eclipse: remove primary fit windows and secondary region
    oot_mask=np.ones(len(t),dtype=bool)
    for tc in gp.tc.to_numpy(float):
        oot_mask &= np.abs(t-tc)>Wsec*0.9  # use broad local window
    oot_mask &= np.abs(((phase-phi_sec+0.5)%1.0)-0.5)>Wsec/P*0.9
    tt=t[oot_mask]; ff=f[oot_mask]; phh=phase[oot_mask]
    # bin out-of-eclipse phase profile (100 bins) after subtracting sector median
    nb=100; idx=np.clip((phh*nb).astype(int),0,nb-1)
    bm=np.array([np.median(ff[idx==i]) if np.sum(idx==i)>5 else np.nan for i in range(nb)])
    bm=bm[np.isfinite(bm)]
    oot_ptp=float(np.ptp(bm)); oot_std=float(np.std(bm)); oot_std_raw=float(np.std(ff-np.median(ff)))
    # coherent harmonic amplitudes at orbital and half orbital frequency in OOT
    X=np.column_stack([np.ones(len(phh)),np.cos(2*np.pi*phh),np.sin(2*np.pi*phh),np.cos(4*np.pi*phh),np.sin(4*np.pi*phh)])
    beta=np.linalg.lstsq(X,ff,rcond=None)[0]
    amp1=float(np.hypot(beta[1],beta[2])); amp2=float(np.hypot(beta[3],beta[4]))
    oot.append(dict(sector=s,phi_p=phi_p,phi_sec=phi_sec,oot_ptp=oot_ptp,oot_std_bin=oot_std,
                    oot_std_raw=oot_std_raw,amp_orb=amp1,amp_halforb=amp2,
                    n_oot=int(len(tt))))
    # secondary eclipse fits using same model
    nmin=int(np.floor(t.min()/P-phi_sec))-1; nmax=int(np.ceil(t.max()/P-phi_sec))+1
    i=0
    for n in range(nmin,nmax+1):
        tp=P*(n+phi_sec)
        if tp-Wsec<t.min() or tp+Wsec>t.max(): continue
        fit=cm.fit_eclipse(t,f,tp,Wsec,hsec,P,min(0.08,0.03*P))
        i+=1
        sec_ecl.append(dict(sector=s,eclipse=i,t_pred=tp,W_d=Wsec,**fit))
print("\nOOT table")
o=pd.DataFrame(oot)
print(o.to_string(index=False))
pd.merge(o,tgt[tgt.channel=="pdcsap"][["sector","depth","dur_h"]],on="sector").to_csv(TEAM/"cross_target_oot.csv",index=False)
for col in ["oot_ptp","oot_std_bin","amp_orb","amp_halforb"]:
    print("corr",col,"depth",np.corrcoef(o[col],tgt[tgt.channel=="pdcsap"].sort_values("sector").depth)[0,1],
          "dur",np.corrcoef(o[col],tgt[tgt.channel=="pdcsap"].sort_values("sector").dur_h)[0,1])
se=pd.DataFrame(sec_ecl); se.to_csv(TEAM/"cross_target_secondary_eclipses.csv",index=False)
valid=se[se.ok==True].copy()
print("\nsecondary valid",len(valid),"of",len(se))
rows=[]
rng=np.random.default_rng(20261225)
for s,g in valid.groupby("sector"):
    n=len(g); D=g.D.values; dur=g.dur_h.values
    bd=np.array([D[rng.integers(0,n,n)].mean() for _ in range(1000)])
    bh=np.array([dur[rng.integers(0,n,n)].mean() for _ in range(1000)])
    rows.append(dict(sector=s,n=n,depth=D.mean(),depth_err=bd.std(ddof=1),dur_h=dur.mean(),dur_err_h=bh.std(ddof=1),
                     tmid=g.tc.mean(),n_exp=g.n_exp.mean()))
sr=pd.DataFrame(rows)
print(sr.to_string(index=False))
sr.to_csv(TEAM/"cross_target_secondary_sectors.csv",index=False)
if len(sr)>=3:
    for q,ecol in [("depth","depth_err"),("dur_h","dur_err_h")]:
        b=wls_slope(sr.tmid,sr[q],sr[ecol]); print("secondary",q,"frac%yr",b/sr[q].mean()*100*365.25)
