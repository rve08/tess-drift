import time
from astroquery.mast import Catalogs
t=time.time(); c=Catalogs.query_criteria(catalog='TIC',GAIA='2454553610433787520'); print('time',time.time()-t,'rows',len(c)); print(c.to_pandas()[['ID','GAIA','ra','dec','Tmag']].head() if len(c) else 'none')
