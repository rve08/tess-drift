import time
from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord
t=time.time()
try:
 c=Catalogs.query_region(SkyCoord(19.252656,-16.322388,unit='deg'),radius=0.01,catalog='TIC')
 print('dt',time.time()-t,'len',len(c)); print(c.to_pandas()[['ID','GAIA','ra','dec','Tmag']].head() if len(c) else c)
except Exception as e: print('err',type(e),e,time.time()-t)
