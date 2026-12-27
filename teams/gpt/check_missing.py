"""Check MAST product lists for any inventory entries returning download errors."""
from extended_inventory import cache, stars
import csv, json,requests
from xml.etree import ElementTree as ET
obs=json.loads((cache/'obs.json').read_bytes())['data']
for star in stars:
    tic=star['tic']
    with (cache/'clean'/(tic+'.errors')).open(newline='') as f:
        errors=list(csv.reader(f))
    for _,_,sector,stage,reason in errors:
        if stage!='download': continue
        row,=[o for o in obs if o['target_name']==tic and o['obs_id'].endswith('-s')
              and o['sequence_number']==int(sector) and o['t_exptime']==120]
        tid=tic.zfill(16)
        path='/'.join(tid[i:i+4] for i in range(0,16,4))
        prefix=f'tess/public/tid/s{int(sector):04d}/{path}/'
        r=requests.get('https://stpubdata.s3.us-east-1.amazonaws.com/',
                       params={'list-type':2,'prefix':prefix},timeout=30)
        r.raise_for_status()
        obj=ET.fromstring(r.content)
        assert obj.findtext('{*}IsTruncated')=='false'
        print(tic,sector,row['obsid'],[x.text for x in obj.findall('.//{*}Key')])
