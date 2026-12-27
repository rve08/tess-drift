from laps_data import *
import requests,zipfile,io
f=root/'g.zip'
if not f.exists():
    r=requests.get('https://gea.esac.esa.int/data-server/data?ID='+','.join(stars[t]['gaia_dr4'] for t in ids),params=dict(RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY',FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=160)
    r.raise_for_status()
    f.write_bytes(r.content)
z=zipfile.ZipFile(f)
for tic in ids:
    name=next(x for x in z.namelist() if stars[tic]['gaia_dr4'] in x)
    (root/(tic+'.csv')).write_bytes(z.read(name))
    print(tic,name,len(z.read(name)))
