import pandas as pd
p="teams/claude/chat2/third_star_eclipses.csv"
try:
 d=pd.read_csv(p); print(d.shape); print(d.columns.tolist()); print(d.head(2).to_string())
 ids=[441738417,170185718,387107961,176615103,187261476,430002604,431878376]
 print(d[d.tic.isin(ids)].to_string())
except Exception as e: print("err",e)
