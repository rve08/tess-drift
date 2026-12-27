from astroquery.mast import Catalogs
import pandas as pd
pd.set_option('display.max_columns',300); pd.set_option('display.width',300)
c=Catalogs.query_criteria(catalog='TIC', ID='158631654')
print(c.colnames)
r=c.to_pandas().iloc[0]
for k in c.colnames:
    v=r[k]
    if pd.notna(v): print(k,'=',v)
