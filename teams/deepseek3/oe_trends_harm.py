import pandas as pd, numpy as np
h=pd.read_csv("cache/odd_eclipses/fit_harm_results.csv")
s=pd.read_csv("cache/odd_eclipses/fit_results.csv")
def wlin(t,y,e):
    t=np.asarray(t,float);y=np.asarray(y,float);e=np.asarray(e,float); w=1/e**2
    X=np.column_stack([np.ones(len(t)),t-t.mean()]); A=X.T@(w[:,None]*X); cov=np.linalg.inv(A); b=cov@(X.T@(w*y))
    chi2=np.sum(w*(y-X@b)**2)/(len(t)-2); sc=max(1,chi2); return b[1],np.sqrt(cov[1,1]*sc),b[1]*2200/np.mean(y)*100,np.sqrt(cov[1,1]*sc)*2200/np.mean(y)*100
for ds in ["cut_r1.5","cut_r2.5","QLP","TARS"]:
    d=h[h.dataset==ds].sort_values("sector")
    # merge errors from simple? Need errors for harmonic; not saved! estimate via depth/e print? fit_harm saved e? yes in csv
    for q,ec in [("depth_p","e_depth_p"),("depth_s","e_depth_s"),("fwhm_p_h",None),("fwhm_s_h",None)]:
        if ec is None: continue
        sl,es,rel,er=wlin(d.sector.astype(float),d[q],d[ec])
        print(f"{ds:9s} {q:8s} rel2200={rel:+6.1f}% +- {er:5.1f} sig={sl/es:+5.1f} vals="+",".join(f"{v:.3f}" for v in d[q]))
