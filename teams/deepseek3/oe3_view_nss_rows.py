import pandas as pd
a=pd.read_csv(r"../deepseek2/cache/triple_eclipses_gaia/nss_orbit_all.csv",dtype={"source_id":str})
ids=["1655316649698547456","2071793203160079488","6439558201924841600","3218288096622787712","200346136869087616","2179412645344498944","5714116987015726464"]
for sid,g in a[a.source_id.isin(ids)].groupby("source_id"):
 print("\n==",sid); print(g[["solution_type","subtype","period","period_error","eccentricity","eccentricity_error","arg_periastron","arg_periastron_error","t_periastron","t_periastron_error","inclination","significance"]].to_string(index=False))
