from astroquery.mast import Catalogs
import warnings; warnings.filterwarnings('ignore')
for cat in ['GALEX','ROSAT','AllWISE','2MASS']:
    try:
        r=Catalogs.query_region('287.828098 42.457335', radius='5s', catalog=cat)
        print('===',cat,len(r), getattr(r,'colnames',None)[:20] if len(r) else '')
        if len(r): print(r[:3])
    except Exception as e: print('ERR',cat,repr(e)[:200])
