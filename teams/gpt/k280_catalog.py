from k280_data import *
from concurrent.futures import ThreadPoolExecutor
urls=[('tycho','https://vizier.cds.unistra.fr/viz-bin/asu-tsv',{'-source':'I/259/tyc2','-c':'41.57422 +70.71890','-c.rs':'10','-out.all':'1'}),
('sid','https://simbad.cds.unistra.fr/simbad/sim-id',{'Ident':'TYC 4316-940-1','output.format':'ASCII'}),
('scoo','https://simbad.cds.unistra.fr/simbad/sim-coo',{'Coord':'41.57422 +70.71890','Radius':'10','Radius.unit':'arcsec','output.format':'ASCII'}),
('sid2','https://simbad.u-strasbg.fr/simbad/sim-id',{'Ident':'TYC 4316-940-1','output.format':'ASCII'})]
def fetch(t):
    name,url,p=t
    try:
        r=requests.get(url,params=p,timeout=40)
        print(name,r.status_code,len(r.content),ascii(r.text[:125]),flush=True)
        if r.ok:(root/(name+'.txt')).write_bytes(r.content)
    except Exception as e:print(e)
with ThreadPoolExecutor(2) as pool:list(pool.map(fetch,urls))
