from e4_get import *
from obs_stars import fetch
import obs_stars
obs_stars.C=Path('cache/noorbit')
obs_stars.O=obs_stars.C/'obs'
for i,r in enumerate(targets()):
 try:
    f=fetch('tic'+T[i]+'.json','cone',dict(ra=r['ra'],dec=r['dec'],r=15))
    m=min(json.loads(f.read_bytes())['rows'],key=lambda x:float(x['sep_arcsec']))
    print(i,m['sep_arcsec'],flush=True)
    if float(m['sep_arcsec'])>5:raise ValueError('no counterpart')
    sid=str(m['star_id'])
    (D/f'a{i}.csv').write_bytes(fetch('a'+sid+'.csv',sid+'/lc',dict(format='csv')).read_bytes())
 except Exception as e:fail(i,'asas',e)
 if r['dec']>-30:
    try:
        rsp=requests.get('https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves',params=dict(POS=f"CIRCLE {r['ra']} {r['dec']} 0.0007",FORMAT='csv'),timeout=100)
        rsp.raise_for_status();(D/f'z{i}.csv').write_bytes(rsp.content)
    except Exception as e:fail(i,'ztf',e)
