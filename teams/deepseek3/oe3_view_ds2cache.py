import pandas as pd
a=pd.read_csv("teams/deepseek2/cache/triple_eclipses_gaia/nss_orbit_all.csv",dtype={"source_id":str})
print(a.shape,list(a.columns)); ids=["1655316649698547456","2071793203160079488","6439558201924841600","3218288096622787712","200346136869087616","2179412645344498944","5714116987015726464"]
print(a[a.source_id.isin(ids)].to_string()[:5000])
b=pd.read_csv("teams/deepseek2/cache/triple_eclipses_gaia/gaia_dates_1554.csv",dtype=str)
print("\ndates cols",list(b.columns),b.shape)
print(b[b.apply(lambda r: r.astype(str).str.contains("441738417|170185718|387107961|176615103|187261476|430002604|431878376").any(),axis=1)].to_string()[:5000])
u=pd.read_csv("teams/deepseek2/cache/triple_eclipses_gaia/unsearched_1554.csv",dtype=str)
print("\nunsearched cols",list(u.columns),u.shape)
print(u[u.apply(lambda r: r.astype(str).str.contains("441738417|170185718|387107961|176615103|187261476|430002604|431878376").any(),axis=1)].to_string()[:3000])
