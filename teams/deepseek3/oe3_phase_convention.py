import pandas as pd,numpy as np,pathlib
D=pathlib.Path("cache/odd_eclipses/seven_dips"); veb=pd.read_csv(D/"gaia/vari_eclipsing_binary.csv")
sid={"441738417":"1655316649698547456","170185718":"2071793203160079488","387107961":"6439558201924841600","176615103":"3218288096622787712","187261476":"200346136869087616","430002604":"2179412645344498944","431878376":"5714116987015726464"}
# primary phase from profile: use previously computed minima? recompute quick from own folds (r1.5 all)
for tic in sid:
 r=veb[veb.source_id.astype(str)==sid[tic]].iloc[0]; P=1/r.frequency
 ts=[];ys=[]
 for f in sorted((D/"phot").glob(f"{tic}_s*_r1.5.npz")):
  z=np.load(f);t=z["t"];fl=z["flux"];q=z["quality"].astype(int);g=(q==0)&np.isfinite(fl);t=t[g];y=fl[g]/np.nanmedian(fl[g]);ts.append(t);ys.append(y)
 t=np.concatenate(ts);y=np.concatenate(ys); ph=(t/P)%1;nb=200;bi=np.minimum((ph*nb).astype(int),nb-1);cnt=np.bincount(bi,minlength=nb);prof=np.bincount(bi,weights=y,minlength=nb)/np.maximum(cnt,1)
 k=np.nanargmin(np.where(cnt>10,prof,np.nan)); pmin=(k+.5)/nb
 # deep minima separate top2 separation 0.2
 mins=[]
 for j in np.argsort(prof):
  if cnt[j]<10: continue
  if all(min(abs(j-q),nb-abs(j-q))>20 for q in mins): mins.append(int(j))
  if len(mins)>=2: break
 ph1=r.derived_primary_ecl_phase; ph2=r.derived_secondary_ecl_phase; rt=r.reference_time
 print("\n",tic,"P",round(P,5),"own deep mins",[(round((q+.5)/nb,3),round(float(1-prof[q]),3)) for q in mins],"VEB ph",round(ph1,3),round(ph2,3),"rt",round(rt,1))
 for base in [rt,rt-1802.5,rt+936.875]:
  phases={k:round((base/P)%1,3) for k in ["base"]}
  for nm,ph in [("p1",ph1),("p2",ph2)]:
   phases[nm+"+"]=round((ph+ (base/P)%1)%1,3); phases[nm+"-"]=round(((-ph)+(base/P)%1)%1,3)
  print("  base",round(base,2),"->",phases)
