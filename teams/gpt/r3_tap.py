"""Direct archive checks using ESA TAP, independently of any team export."""
from r3_fit import *
import requests
folder=base/'cache'/'r3'
folder.mkdir(exist_ok=True)
URL='https://gea.esac.esa.int/tap-server/tap/'
def tap(query,name,async_job=False):
    params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query)
    if async_job:
        r=requests.post(URL+'async',data=dict(params,PHASE='RUN'),allow_redirects=False,timeout=60)
        if 'Location' not in r.headers:raise ValueError((r.status_code,r.text[:300]))
        url=r.headers['Location']
        for _ in range(60):
            phase=requests.get(url+'/phase',timeout=40).text.strip()
            if phase=='COMPLETED':break
            if phase in ('ERROR','ABORTED'):raise ValueError(requests.get(url+'/error').text[:600])
            time.sleep(3)
        else:raise TimeoutError(name)
        r=requests.get(url+'/results/result',timeout=80)
    else:r=requests.get(URL+'sync',params=params,timeout=80)
    print(name,r.status_code,len(r.content),r.text[:235],flush=True)
    r.raise_for_status()
    if r.text.strip().startswith('<'):raise ValueError(r.text[:600])
    (folder/(name+'.csv')).write_bytes(r.content)
    return list(csv.DictReader(r.text.splitlines()))
if __name__=='__main__':
    tap("SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr4.nss%'",'tables')
    tap("SELECT column_name,unit,description FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.nss_two_body_orbit' AND column_name IN ('t_periastron','period','inclination','flags','arg_periastron','semi_major_axis')",'meta')
