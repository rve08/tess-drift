from astroquery.mast import Catalogs
import pandas as pd
pd.set_option('display.max_columns',200); pd.set_option('display.width',250)
c=Catalogs.query_criteria(catalog='TIC', ID='13968858')
print(len(c), c.colnames)
r=c.to_pandas().iloc[0]
for k in ['ID','ra','dec','Tmag','GAIA','TWOMASS','ALLWISE','KIC','Vmag','Bmag','Teff','rad','mass','d','contratio','numcont','plx','e_plx']:
    print(k,'=',r[k])
