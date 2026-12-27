import pandas as pd,numpy as np
d=pd.read_csv("cache/odd_eclipses/seven_dips/gaia/vari_eclipsing_binary.csv")
dips={1655316649698547456:[2785.96,3649.31],2071793203160079488:[3508.62],6439558201924841600:[4201.55,4202.39],3218288096622787712:[1475.43],200346136869087616:[2917.72],2179412645344498944:[2843.36],5714116987015726464:[3691.96]}
tic={1655316649698547456:"441738417",2071793203160079488:"170185718",6439558201924841600:"387107961",3218288096622787712:"176615103",200346136869087616:"187261476",2179412645344498944:"430002604",5714116987015726464:"431878376"}
for _,r in d.iterrows():
 sid=int(r.source_id);P=1/r.frequency;base=r.reference_time-1802.5
 print("\n",tic[sid],sid,"P",round(P,5),"dur_p",r.derived_primary_ecl_duration,"dur_s",r.derived_secondary_ecl_duration)
 for td in dips[sid]:
  for label,ph,dur in [("P",r.derived_primary_ecl_phase,r.derived_primary_ecl_duration),("S",r.derived_secondary_ecl_phase,r.derived_secondary_ecl_duration)]:
   t0=base+ph*P
   n=round((td-t0)/P); dt=td-(t0+n*P); phase=dt/P
   print("  dip",td,label,"dt_days",round(dt,3),"phase_dist",round(phase,4),"dur_phase",round(dur,4),"inside?",abs(phase)<dur/2)
