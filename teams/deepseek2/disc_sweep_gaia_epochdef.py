import requests, time
T='https://gea.esac.esa.int/tap-server/tap/sync'
sql="SELECT column_name, description, unit FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.nss_two_body_orbit' AND column_name IN ('t_periastron','period','arg_periastron','eccentricity','reference_epoch','ref_epoch','inclination')"
for k in range(4):
    r=requests.post(T,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120)
    if r.status_code==200 and not r.text.lstrip().startswith('<'): break
    print('retry', r.status_code, r.text[:80]); time.sleep(3)
print(r.text[:5000])
