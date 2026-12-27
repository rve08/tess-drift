import pandas as pd
h=pd.read_csv("cache/odd_eclipses/fit_harm_results.csv")
print(h[["dataset","sector","success","rms","depth_p","depth_s"]].to_string(index=False))
r=pd.read_csv("cache/odd_eclipses/fit_rot_results.csv")
print(r[["dataset","sector","success","rms"]].to_string(index=False))
