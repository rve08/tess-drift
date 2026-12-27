import requests, time
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(sql):
    r=requests.get(TAP, params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":sql}, timeout=(60,300))
    print(r.status_code, len(r.text)); print(r.text[:2000])
q("SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.vari_eclipsing_binary'")
