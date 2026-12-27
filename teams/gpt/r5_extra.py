from r5_gaia import *
from zipfile import ZipFile
from io import BytesIO
sids=['4642053159495176576','4642053159495176448','572053398603065728','572053501680175104']
def download(name,url,params=None):
    if (root/name).exists():return
    try:
        r=requests.get(url,params=params,timeout=50)
        print(name,r.status_code,len(r.content),r.content[:110],flush=True)
        if r.ok:(root/name).write_bytes(r.content)
    except Exception as e:print(str(e)[:120])
if __name__=='__main__':
    download('dwarf.txt','https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt')
    query(('schema',"SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4.%'"))
    # DataLink retrieval uses the current product names in r5_epochs.py.
