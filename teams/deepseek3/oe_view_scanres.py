import pandas as pd
for f in ["scanangle_vari_eb_all.csv","scanangle_eb_join.csv"]:
    try:
        d=pd.read_csv("cache/odd_eclipses/"+f); print("==",f,d.shape,list(d.columns)); print(d.head(5).to_string()[:1500])
    except Exception as e: print(e)
import requests, io
c=requests.get("https://gea.esac.esa.int/tap-server/tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":"SELECT column_name FROM tap_schema.columns WHERE table_name='gaiadr4.nss_two_body_orbit'"},timeout=300)
cols=c.text.splitlines()
print("nss cols",len(cols)); print(cols[:80])
