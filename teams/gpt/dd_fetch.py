import requests
from pathlib import Path
base=Path('cache/dd')
base.mkdir(exist_ok=True)
for sid,prod in [('5404908173836312448','EPOCH_PARAMETERS_RVS_SINGLE'),('5404908169530512256','EPOCH_PHOTOMETRY'),('5404908276915530112','EPOCH_PHOTOMETRY'),('5404908173817793152','EPOCH_PHOTOMETRY')]:
    p=base/(sid+'_'+prod+'.csv')
    if p.exists():continue
    r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=sid,RELEASE='Gaia DR4',RETRIEVAL_TYPE=prod,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=50)
    print(sid,r.status_code,len(r.content),r.content[:90],flush=True)
    if r.ok and b'source_id' in r.content[:500] and not r.content.startswith(b'<'):p.write_bytes(r.content)
