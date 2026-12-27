import pandas as pd,numpy as np
d=pd.read_csv("cache/odd_eclipses/seven_dips/gaia/vari_eclipsing_binary.csv")
dips={"1655316649698547456":[2785.96,3649.31],"2071793203160079488":[3508.62],"6439558201924841600":[4201.55,4202.39],"3218288096622787712":[1475.43],"200346136869087616":[2917.72],"2179412645344498944":[2843.36],"5714116987015726464":[3691.96]}
for _,r in d.iterrows():
 sid=str(r.source_id);P=1/r.frequency; rt=r.reference_time
 print("\n",sid,"P",round(P,5),"rt",round(rt,2),"ph1",round(r.derived_primary_ecl_phase,3),"ph2",round(r.derived_secondary_ecl_phase,3))
 for td in dips[sid]:
  best=[]
  for base in [rt,rt-1802.5,rt+936.875]:
   for ph in [r.derived_primary_ecl_phase,r.derived_secondary_ecl_phase,0,0.5]:
    for sgn in [1,-1]:
     t0=base+sgn*ph*P; n=(td-t0)/P; dist=abs(n-round(n))*P
     best.append((dist,base-rt,sgn,ph,n-round(n)))
  best.sort()
  print(" dip",td,"best 3",[(round(x[0],3), "base+%g"%x[1],x[2],"ph%.3f"%x[3],"frac%+.3f"%x[4]) for x in best[:3]])
