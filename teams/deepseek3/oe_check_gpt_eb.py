import pandas as pd
eb=pd.read_csv("teams/gpt/cache/length/eb.csv")
print(eb.shape, eb.columns.tolist()); print(eb.head(3).to_string())
j=pd.read_csv("teams/deepseek3/cache/odd_eclipses/scanangle_eb_join.csv")
print("overlap with join nine:",len(set(eb.source_id)&set(j.source_id)), sorted(set(eb.source_id)&set(j.source_id)))
print("in GPT eb ruwe etc",eb[eb.source_id.isin(j.source_id)].to_string())
# how was eb.csv made? check nearby scripts
import glob
for f in glob.glob("teams/gpt/*.py"):
    s=open(f,errors="ignore").read()
    if "length/eb.csv" in s or "eb.csv" in s: print("script",f)
