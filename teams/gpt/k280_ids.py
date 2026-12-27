from k280_data import *
from concurrent.futures import ThreadPoolExecutor
q="SELECT b.main_id,b.otype,b.nbref,i.ids FROM basic AS b JOIN ids AS i ON b.oid=i.oidref WHERE 1=CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',41.57422,70.71890,0.002))"
for u in ['https://simbad.cds.unistra.fr/simbad/sim-tap/sync','https://simbad.harvard.edu/simbad/sim-tap/sync']:
    try:
        r=requests.get(u,params=dict(request='doQuery',lang='adql',format='csv',query=q),timeout=25)
        print(r.status_code,r.text[:900])
        if r.ok:
            (root/'simbad.csv').write_bytes(r.content)
            break
    except Exception as e: print(e)
for u in ['https://ui.adsabs.harvard.edu/search/q=%22280321964%22','https://ui.adsabs.harvard.edu/search/q=%224316-940-1%22']:
    try:
        r=requests.get(u,timeout=18)
        print(r.status_code,r.text[:130])
        if r.ok:(root/('ads'+u.split('%22')[1]+'.html')).write_bytes(r.content)
    except Exception as e:print(e)
