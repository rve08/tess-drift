from astroquery.mast import Catalogs
import warnings; warnings.filterwarnings('ignore')
r=Catalogs.query_region('287.828098 42.457335', radius='5s', catalog='GALEX')
print(r.colnames)
print(r.to_pandas().T.to_string())
