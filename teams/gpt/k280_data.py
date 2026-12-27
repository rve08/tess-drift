import r5_data as d, r3_tap as tap, requests
from concurrent.futures import ThreadPoolExecutor
tic='280321964'
sid='542114173716096000'
root=d.base/'cache'/tic
root.mkdir(exist_ok=True)
tap.folder=d.root=root
d.ids=[tic]
def mast():
    import fetch
    fetch.cache=root
    jobs=[x for x in d.inventory() if x['provenance_name']=='SPOC' and x['obs_id'].endswith('-s')]
    with ThreadPoolExecutor(3) as pool:
        for fail in pool.map(fetch.download,jobs):
            if fail:print(fail)
def query(item):
    try:
        if item.startswith('SELECT'):
            name=item.split('FROM ')[1].split()[0].split('.')[-1]
            if not (root/(name+'.csv')).exists():tap.tap(item,name,True)
            return
        dest=root/(item+'.csv')
        if dest.exists():return
        r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=sid,RELEASE='Gaia DR4',RETRIEVAL_TYPE=item,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=110)
        print(item,r.status_code,len(r.content),r.content[:75],flush=True)
        if r.ok and not r.content.startswith(b'<'):dest.write_bytes(r.content)
        else: print(r.text[800:1450])
    except Exception as e: print(item,e,flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(query,item) for item in ['EPOCH_ASTROMETRY','EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_PHOTOMETRY','EPOCH_SPECTRUM_RVS']+['SELECT * FROM gaiadr4.'+name+' WHERE source_id='+sid for name in ['gaia_source','nss_two_body_orbit','nss_acceleration_astro']]]
        mast()
