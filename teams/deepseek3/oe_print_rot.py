import pandas as pd
d=pd.read_csv("cache/odd_eclipses/gaia/vari_rotation_modulation.csv")
row=d.iloc[0]
for k,v in row.items():
    if isinstance(v,float) and pd.isna(v): continue
    s=str(v)
    if len(s)>300: s=s[:300]+"..."
    print(f"{k:45s} {s}")
