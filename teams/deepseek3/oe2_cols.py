import pandas as pd
for f in ["tess_clock_stats.csv","asassn_clock_stats.csv","combined_stats.csv"]:
 d=pd.read_csv("cache/odd_eclipses/scanangle/"+f); print(f,list(d.columns))
