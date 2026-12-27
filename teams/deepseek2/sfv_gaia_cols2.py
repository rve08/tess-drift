import requests, time
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql):
    r=requests.get(TAP, params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql}, timeout=(60,300))
    print(r.status_code, len(r.text)); print(r.text[:1500])
for sql in [
    "SELECT TOP 1 * FROM gaiadr4.vari_eclipsing_binary",
    "SELECT column_name, datatype FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.vari_eclipsing_binary' AND (column_name LIKE '%freq%' OR column_name LIKE '%period%' OR column_name LIKE '%derived_primary%')",
]:
    for attempt in range(4):
        try:
            r=requests.get(TAP, params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql}, timeout=(60,300))
            print('try',attempt,r.status_code,len(r.text))
            if r.status_code==200:
                print(r.text[:1500]); break
            print(r.text[:300])
        except Exception as e: print('err',e)
        time.sleep(5)
