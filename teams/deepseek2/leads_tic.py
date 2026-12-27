from astroquery.mast import Catalogs
import pandas as pd
pd.set_option('display.width',250); pd.set_option('display.max_columns',100)
for tic in ['238878215','76748236']:
    c=Catalogs.query_criteria(catalog='TIC', ID=tic); r=c.to_pandas().iloc[0]
    print('=== TIC',tic)
    for k in ['ID','ra','dec','Tmag','GAIA','TWOMASS','ALLWISE','KIC','Vmag','Bmag','Teff','rad','mass','d','plx','e_plx','contratio','numcont','lum','logg','ebv']:
        print(' ',k,'=',r[k])
