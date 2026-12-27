import r5_data as d,laps_data as l,r3_tap as tap
import requests,zipfile,io
from pathlib import Path
tic='321147653';sid='3095637127870898688'
R=d.base/'cache'/'bv'
R.mkdir(exist_ok=True)
tap.folder=d.root=l.g.root=R
d.ids=[tic]
def gaia(k):
    if (R/(k+'.csv')).exists():return
    if k.startswith('EPOCH'):
        r=requests.get('https://gea.esac.esa.int/data-server/data?ID='+sid,params=dict(RELEASE='Gaia DR4',RETRIEVAL_TYPE=k,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=180)
        r.raise_for_status()
        if r.content.startswith((b'solution_id',b'source_id')):
            (R/(k+'.csv')).write_bytes(r.content)
            return
        z=zipfile.ZipFile(io.BytesIO(r.content))
        (R/(k+'.csv')).write_bytes(r.content if k=='EPOCH_SPECTRUM_RVS' else z.read(z.namelist()[0]))
    else:tap.tap('SELECT * FROM gaiadr4.'+k+' WHERE source_id='+sid,k,True)
def work(k):
    for _ in range(3):
        try:gaia(k);print(k,'ok',flush=True);return
        except Exception as e:print(k,str(e)[:160],flush=True)
if __name__=='__main__':
    with d.ThreadPoolExecutor(2) as esa,d.ThreadPoolExecutor(5) as mast:
        tasks=[esa.submit(work,x) for x in ['EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_ASTROMETRY','EPOCH_SPECTRUM_RVS','gaia_source','nss_two_body_orbit','EPOCH_PHOTOMETRY']]
        jobs=[(k,v) for k,v in l.files() if k[1] in (7,34,61,88)]
        print([k for k,v in jobs],flush=True)
        list(mast.map(l.g.task,jobs))
        print('missing',[k for k,r in jobs if not (R/r['productFilename']).exists()],flush=True)
