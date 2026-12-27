import time,requests
from astroquery.mast import Catalogs
from astropy.coordinates import SkyCoord
t=time.time()
try:
 c=Catalogs.query_criteria(catalog='TIC',RA=19.252656,Dec=-16.322388,radius=0.01)
 print('dt',time.time()-t,'len',len(c)); print(c[:3])
except Exception as e: print('err',e,time.time()-t)
