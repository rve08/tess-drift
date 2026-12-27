import pandas as pd
d=pd.read_csv("teams/deepseek2/triple_eclipses_gaia.csv",dtype=str)
print(d.shape,list(d.columns)); print(d.head(2).to_string()[:1500])
t=[x for x in d.columns if any(k in x.lower() for k in ["tic","pair","lap","peri","lineup","dir","stretch","gap"])]
print(t)
sel=d[d.apply(lambda r: r.astype(str).str.contains("441738417|170185718|387107961|176615103|187261476|430002604|431878376").any(),axis=1)]
print(sel[t].to_string()[:5000])
