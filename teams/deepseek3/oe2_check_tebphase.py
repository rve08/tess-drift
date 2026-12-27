import pandas as pd, numpy as np
d=pd.read_csv("cache/odd_eclipses/scanangle/oc_tess.csv",dtype={"tic":str})
u=pd.read_csv("cache/odd_eclipses/scanangle_sample.csv",dtype={"tic":str})
teb=pd.read_csv("cache/odd_eclipses/tesseb_matches_parsed.csv",dtype={"tic":str})
for tic in ["285339013","468997317"]:
    print(teb[teb.tic==tic].to_string(index=False))
    P=float(u[u.tic==tic].P_pair.iloc[0]); g=d[d.tic==tic]
    print(tic,"P",P,"delay phase mod1",((g.delay_s.values/86400)/P)%1)
