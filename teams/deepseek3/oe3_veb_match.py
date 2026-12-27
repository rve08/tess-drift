import pandas as pd,numpy as np
d=pd.read_csv("cache/odd_eclipses/seven_dips/gaia/vari_eclipsing_binary.csv")
dips={"1655316649698547456":[2785.96,3649.31],"2071793203160079488":[3508.62],"6439558201924841600":[4201.55,4202.39],"3218288096622787712":[1475.43],"200346136869087616":[2917.72],"2179412645344498944":[2843.36],"5714116987015726464":[3691.96]}
tic={"1655316649698547456":"441738417","2071793203160079488":"170185718","6439558201924841600":"387107961","3218288096622787712":"176615103","200346136869087616":"187261476","2179412645344498944":"430002604","5714116987015726464":"431878376"}
for _,r in d.iterrows():
 sid=str(r.source_id); P=1/r.frequency; ph=r.derived_primary_ecl_phase; rt=r.reference_time
 print("\n",tic[sid],sid,"P",round(P,6),"ph",ph,"rt",rt)
 for td in dips[sid]:
  opts={"rt+ph*P":rt+ph*P,"rt-ph*P":rt-ph*P,"(rt-1802.5)+ph*P":rt-1802.5+ph*P,"(rt-1802.5)-ph*P":rt-1802.5-ph*P}
  for k,t0 in opts.items():
   n=(td-t0)/P; print("  dip",td,k,"n",round(n,3),"frac",round(n%1,3),end="; ")
  print()
