import numpy as np,pandas as pd,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips")
veb=pd.read_csv(D/"gaia/vari_eclipsing_binary.csv"); Pmap={str(r.source_id):1/r.frequency for _,r in veb.iterrows()}
sid={"441738417":"1655316649698547456","170185718":"2071793203160079488","387107961":"6439558201924841600","176615103":"3218288096622787712","187261476":"200346136869087616","430002604":"2179412645344498944","431878376":"5714116987015726464"}
dips={"441738417":[2785.96,3649.31],"170185718":[3508.62],"387107961":[4201.55,4202.39],"176615103":[1475.43],"187261476":[2917.72],"430002604":[2843.36],"431878376":[3691.96]}
for tic in sid:
    P=Pmap[sid[tic]]
    ts=[];ys=[]
    for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
        z=np.load(f); t=z["t"];fl=z["flux"];q=z["quality"].astype(int); g=(q==0)&np.isfinite(fl); t=t[g];y=fl[g]/np.nanmedian(fl[g]); ts.append(t);ys.append(y)
    t=np.concatenate(ts);y=np.concatenate(ys);ph=(t/P)%1;nb=100;bi=np.minimum((ph*nb).astype(int),nb-1);cnt=np.bincount(bi,minlength=nb);prof=np.bincount(bi,weights=y,minlength=nb)/np.maximum(cnt,1)
    mn=np.median(prof[cnt>10]); 
    # top minima by depth relative median
    order=np.argsort(prof); mins=[]
    for k in order:
      if cnt[k]<10: continue
      if all(min(abs(k-j),nb-abs(k-j))>4 for j in mins): mins.append(int(k))
      if len(mins)>=6: break
    print("\n",tic,"P",round(P,5),"N",len(t),"baseline",round(mn,3),"minima",[(round((k+.5)/nb,3),round(1-prof[k]/mn,3),int(cnt[k])) for k in mins])
    for td in dips[tic]:
      phd=(td/P)%1; k=int(phd*nb); md=1-prof[k]/mn; kd=min(abs(k-j) for j in mins)
      print("  dip",td,"phase",round(phd,3),"depth_at_bin",round(md,3),"dist_to_min_bins",kd)
