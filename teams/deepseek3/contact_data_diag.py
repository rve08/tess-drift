from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
P = 0.25804628
s19 = np.genfromtxt(ROOT.parent / "gpt" / "contact_19.csv", delimiter=",", names=True)
s59 = np.genfromtxt(ROOT.parent / "gpt" / "contact_59.csv", delimiter=",", names=True)
t19, f19 = np.asarray(s19["btjd"], float), np.asarray(s19["r15"], float)
keep = ~((t19 >= 1818.55) & (t19 <= 1819.80))
t19, f19 = t19[keep], f19[keep]
t59, f59 = np.asarray(s59["btjd"], float), np.asarray(s59["r15"], float)

summary = {}
for name, t, f, expt in [("s19", t19, f19, 0.020833333), ("s59", t59, f59, 0.000555556)]:
    y=f/np.mean(f)
    tc=(t-np.mean(t))/(0.5*(t.max()-t.min()))
    ph=(t/P)%1.0
    K=12
    X=[np.ones_like(tc),tc,tc**2,tc**3]
    for k in range(1,K+1):
        w=2*np.pi*k*ph
        X += [np.cos(w),np.sin(w)]
    X=np.column_stack(X)
    c,*_=np.linalg.lstsq(X,y,rcond=None)
    res=y-X@c
    amps=[float(np.hypot(c[4+2*(k-1)],c[5+2*(k-1)])) for k in range(1,K+1)]
    # binned residuals (phase bins)
    nb=256
    edges=np.linspace(0,1,nb+1)
    ib=np.clip(np.digitize(ph,edges)-1,0,nb-1)
    bin_n=np.array([(ib==j).sum() for j in range(nb)])
    bin_res=np.array([np.mean(res[ib==j]) if bin_n[j]>0 else np.nan for j in range(nb)])
    bin_se=np.array([np.std(res[ib==j],ddof=1)/np.sqrt(bin_n[j]) if bin_n[j]>1 else np.nan for j in range(nb)])
    # also scatter of bin means about zero (should include red noise)
    print(name,"N",len(y),"rms point",np.sqrt(np.mean(res**2)),"std",np.std(res),
          "harm amps(norm units)",np.round(amps,6),
          "bin mean resid rms",np.nanstd(bin_res),"median bin se",np.nanmedian(bin_se),
          "bin time exptime phase",expt/P)
    # depths from Fourier model excluding polynomial at center time (tiny): evaluate on uniform phase
    grid=np.linspace(0,1,40000,endpoint=False)
    mg=np.full_like(grid,c[0])
    for k in range(1,K+1):
        w=2*np.pi*k*grid; mg += c[4+2*(k-1)]*np.cos(w)+c[5+2*(k-1)]*np.sin(w)
    imin=int(np.argmin(mg)); phmin=float(grid[imin])
    # opposite minimum: nearest grid point
    ph2=(phmin+0.5)%1
    im2=int(np.argmin(np.abs(grid-ph2)))
    summary[name]=dict(n=len(y),rms=float(np.sqrt(np.mean(res**2))),amps_count=amps,
        phmin=phmin,min=float(mg[imin]),opp=float(mg[im2]),max=float(mg.max()),
        bin_resid_rms=float(np.nanstd(bin_res)),bin_se_median=float(np.nanmedian(bin_se)),
        exptime_d=expt, phase_shift=phmin)
    print("  minima model normalized: primary",mg[imin],"opposite",mg[im2],"diff",mg[imin]-mg[im2],"max",mg.max(),"phmin",phmin)
(ROOT/'contact_data_diag.json').write_text(json.dumps(summary,indent=2))
